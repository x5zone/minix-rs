"""cli — wf5 的全部命令：next / round / done / status / author / audit / selftest。

主对话的循环只有三步：看 `next`，按它说的修并提交，按它说的开一轮或宣布完成。
引擎自己派发、自己接受报告、自己写证据；主对话不写报告、不转述提示、不结清 finding。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import secrets
import subprocess
import sys
import time
from pathlib import Path

from . import (accept, artifact, config, dispatch, gates, gitview, prompt, report,
               session, status, table)


def _gv(root: Path | None = None) -> gitview.GitView:
    return gitview.GitView(root or config.root())


def _print(obj) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=1, default=str))


# ---------------------------------------------------------------------------
# status / next
# ---------------------------------------------------------------------------
def cmd_status(args) -> int:
    units = table.units_for(args.doc)
    states = status.doc_state(args.doc, config.root(), units)
    rows = []
    for k, st in states.items():
        rows.append({
            "unit": k, "status": st.status, "rounds": len(st.rounds),
            "counter": st.counter,
            "open": sorted(f.id for f in st.findings.values() if f.state == "open"),
            "fixed": sorted(f.id for f in st.findings.values() if f.state == "fixed"),
            "open_p3": sorted(f.id for f in st.findings.values()
                              if f.state == "open" and not f.blocking),
            "next": st.next.get("action"), "reason": st.next.get("reason", ""),
            "gates_missing": st.missing_gates, "gates_failed": st.failed_gates,
            "errors": st.errors, "code_delta": st.code_delta,
        })
    if args.json:
        _print(rows)
    else:
        for r in rows:
            flag = "!" if r["status"] in ("needs_author", "evidence_broken") else " "
            delta = r.get("code_delta") or {}
            mark = (f"  代码 +{delta['added']}/-{delta['deleted']}（{delta['files']} 文件）"
                    if delta else "")
            print(f"{flag}{r['unit']:<14} {r['status']:<18} 轮 {r['rounds']:>2}  计数 {r['counter']}  "
                  f"下一步 {r['next']:<8} {r['reason'][:70]}{mark}")
    return 0


def cmd_next(args) -> int:
    if args.unit:
        st = status.unit_state(args.doc, args.unit)
        out = {"unit": st.unit, "status": st.status, **st.next}
    else:
        out = status.doc_next(args.doc)
    _print(out)
    return 0


# ---------------------------------------------------------------------------
# round
# ---------------------------------------------------------------------------
def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _save_plan(rdir: Path, plan_obj: dict) -> None:
    (rdir / "plan.json").write_text(json.dumps(plan_obj, ensure_ascii=False, indent=1),
                                    encoding="utf-8")


def _round_dir(doc: str, unit: str, round_id: str, root: Path) -> Path:
    return root / config.RUNS_DIR / doc / unit / round_id


def _rel(path: Path, root: Path) -> str:
    return str(path.relative_to(root)).replace("\\", "/")


def _make_role_plan(*, doc: str, unit: table.Unit, role: table.Role, round_id: str,
                    n: int, gv: gitview.GitView, rdir: Path, st, units: dict,
                    model: str, notes: str) -> tuple[dict, dict]:
    """生成一个角色的派发号、任务说明、引子与 read_shas。返回 (job, plan)。"""
    disp = dispatch.mint(doc, unit.key, n, role.name)
    report_rel = config.report_path(doc, unit.key, n, role.name)
    text, read = prompt.build_round(doc=doc, unit=unit, role=role, round_id=round_id,
                                    dispatch=disp, gv=gv, rdir=rdir, st=st,
                                    units=units, notes=notes, out_rel=report_rel)
    prompt_path = rdir / f"{role.name}.prompt.md"
    prompt_path.write_text(text, encoding="utf-8")
    prompt_rel = _rel(prompt_path, gv.root)
    out_rel = report_rel
    (gv.root / out_rel).parent.mkdir(parents=True, exist_ok=True)
    boot = dispatch.bootstrap(doc, unit.key, role.name, round_id, disp, prompt_rel, out_rel)
    (rdir / f"{role.name}.bootstrap.txt").write_text(boot, encoding="utf-8")
    read_shas = {}
    for path, _label in read:
        fp = gv.root / path
        if fp.is_file():
            read_shas[path] = _sha(fp)
    head = gv.head()
    plan = {"doc": doc, "unit": unit.key, "role": role.name, "round_id": round_id,
            "dispatch": disp, "head": head, "rules": status.rules_hash(gv),
            "run_dir": str(rdir),
            "upstream": {ik: artifact.content_sig(gv, units[ik], head)
                         for ik in unit.inputs if ik in units},
            "read_shas": read_shas, "prompt_rel": prompt_rel, "out_rel": out_rel,
            "bootstrap": boot, "corrections": [], "reads": {},
            "model": model,
            "positions": [p.id for p in artifact.at(gv, doc, unit, head).positions]}
    job = {"role": role.name, "model": model, "session": disp,
           "message": boot, "log": str(rdir / f"{role.name}.run0.log")}
    return job, plan


def _check_role(plan: dict, gv: gitview.GitView, pre_state, units: dict) -> list[str]:
    out = gv.root / plan["out_rel"]
    text = out.read_text(encoding="utf-8") if out.is_file() else ""
    try:
        sess = session.load(plan["dispatch"])
    except session.HarnessError as exc:
        return [str(exc)]
    if sess is None:
        return ["会话库里查无该会话（评审进程没有起来？）"]
    return accept.check(plan, text, sess, gv, pre_state, units)


NO_CORRECT_MARKERS = ("与本轮指定模型不一致", "写了报告以外的文件", "shell 里出现写文件动作",
                      "首条 user 消息", "会话早于本轮派发", "会话号与引擎派发的号不一致",
                      "报告不是用 Write/Edit 写出来的", "评审进程超时")


def _accept_with_corrections(plan: dict, gv: gitview.GitView, pre_state, units: dict,
                             model: str, timeout: float) -> list[str]:
    errs: list[str] = []
    for attempt in range(config.RETRY_MAX + 1):
        if attempt == 0 and plan.get("last_rc") == 124:
            errs = ["评审进程超时（rc=124）"]
        else:
            errs = _check_role(plan, gv, pre_state, units)
        if not errs:
            return []
        # 身份/模型/越界一类问题：纠错消息改不了，直接换新会话（计划 §3）
        if any(m in e for e in errs for m in NO_CORRECT_MARKERS):
            return errs
        if attempt == config.RETRY_MAX:
            break
        corr = dispatch.correction(errs)
        plan["corrections"].append(corr)
        (gv.root / plan["prompt_rel"]).parent.joinpath(
            f"{plan['role']}.correction{attempt + 1}.txt").write_text(corr, encoding="utf-8")
        res = dispatch.run_one(
            model, plan["dispatch"], corr, gv.root, timeout=timeout,
            log_path=Path(plan["run_dir"]) / f"{plan['role']}.correction{attempt + 1}.log")
        plan["last_rc"] = res["rc"]
        if res["rc"] == 124:
            return errs + ["纠错消息超时"]
    return errs


def _handoff(doc: str, unit: str, reason: str, details, gv: gitview.GitView) -> None:
    if isinstance(details, dict):
        details = [f"{k}: {'；'.join(str(x)[:1500] for x in v[:4])}"
                   for k, v in list(details.items())[:20]]
    rec = {"doc": doc, "unit": unit, "reason": reason,
           "details": [str(x)[:2000] for x in list(details)[:30]],
           "commit": gv.head(), "at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    p = gv.root / config.handoff_path(doc, unit)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    subprocess.run(["git", "add", _rel(p, gv.root)], cwd=gv.root, check=True)
    subprocess.run(["git", "commit", "-q", "--no-verify", "-m", f"wf5(handoff): {doc} {unit}"],
                   cwd=gv.root, check=True)


def cmd_round(args) -> int:
    doc, key = args.doc, args.unit
    root = config.root()
    gv = _gv(root)
    units = table.units_for(doc)
    unit = units[key]
    st = status.unit_state(doc, key, root, gv, units)
    if st.errors:
        print("拒绝：证据损坏，先处理：\n  " + "\n  ".join(st.errors[:10]))
        return 2
    if st.status == "done":
        print("拒绝：这个单元已经完成。")
        return 2
    if st.next["action"] not in ("round",):
        print(f"拒绝：下一步是 {st.next['action']}：{st.next.get('reason', '')}")
        return 2
    if any(f.state == "open" for f in st.findings.values()):
        print("拒绝：还有未修的 finding，先修再开轮。")
        return 2
    if not st.upstream_ready:
        print("拒绝：上游单元还没有完成。")
        return 2
    if len(st.rounds) >= config.ROUNDS_MAX:
        print(f"拒绝：轮数已到预算 {config.ROUNDS_MAX}。")
        return 2
    dirty = gv.dirty()
    if dirty:
        print("拒绝：工作区不干净（评审读的必须是已提交的内容）：")
        for p in dirty[:10]:
            print("  " + p)
        return 2
    print("跑每轮之前的门……")
    cres = gates.run(doc, key, only_fast=True, root=root)
    bad = {k: v for k, v in cres.items() if v != 0}
    if bad:
        print("门没过，不派发：" + ", ".join(f"{k}(rc={v})" for k, v in bad.items()))
        return 2
    model = args.model or config.DEFAULT_MODEL
    if not str(model).strip():
        print("拒绝：--model 不能为空。")
        return 2
    # 思考深度：显式 --variant 优先；否则按 config.THINKING_VARIANTS 依次探测，
    # 不可用（opencode 报 Variant unavailable）就换下一个。模型选择器里已带 # 则跳过。
    cands = [args.variant] if args.variant else list(config.THINKING_VARIANTS)
    cands = [v for v in cands if v and "#" not in model]
    if cands:
        picked = ""
        for c in cands:
            r = dispatch.run_one(dispatch.with_variant(model, c),
                                 f"ses_wf5probe{secrets.token_hex(6)}",
                                 "只回复：ok", root, timeout=min(180, args.timeout))
            if dispatch.variant_unavailable(r["rc"], r["stdout"], r["stderr"]):
                print(f"思考深度 {c} 不可用，换下一个。")
                continue
            picked = c
            break
        if not picked:
            print("拒绝：指定的思考深度都不可用。")
            return 2
        model = dispatch.with_variant(model, picked)
        print(f"思考深度：{picked}")
    n = len(st.rounds) + 1
    round_id = f"r{n:02d}-{secrets.token_hex(4)}"
    rdir = _round_dir(doc, key, round_id, root)
    rdir.mkdir(parents=True, exist_ok=True)
    plans: dict[str, dict] = {}
    jobs = []
    for role in unit.roles:
        job, plan = _make_role_plan(doc=doc, unit=unit, role=role, round_id=round_id,
                                    n=n, gv=gv, rdir=rdir, st=st, units=units,
                                    model=model, notes=args.notes or "")
        plans[role.name] = plan
        jobs.append(job)
    upstream = {ik: artifact.content_sig(gv, units[ik], "HEAD")
                for ik in unit.inputs if ik in units}
    plan_obj = {"round_id": round_id, "doc": doc, "unit": key, "head": gv.head(),
                "rules": status.rules_hash(gv), "model": model,
                "created_ms": int(time.time() * 1000),
                "upstream": upstream, "roles": plans}
    _save_plan(rdir, plan_obj)
    print(f"派发 {round_id}：{len(jobs)} 个角色，模型 {model}")
    failed: dict[str, list[str]] = {}
    for generation in range(2):
        if generation > 0:
            jobs = []
            for role_name, errs in list(failed.items()):
                role = next(r for r in unit.roles if r.name == role_name)
                job, plan = _make_role_plan(doc=doc, unit=unit, role=role,
                                            round_id=round_id, n=n, gv=gv, rdir=rdir,
                                            st=st, units=units, model=model,
                                            notes=args.notes or "")
                job["log"] = str(rdir / f"{role.name}.run{generation}.log")
                plans[role_name] = plan
                jobs.append(job)
            if not jobs:
                break
        results = dispatch.run_parallel(jobs, gv.root, timeout=args.timeout)
        rc_by_role = {r.get("role", ""): r.get("rc") for r in results}
        failed = {}
        for role_name, plan in plans.items():
            plan["last_rc"] = rc_by_role.get(role_name)
            errs = _accept_with_corrections(plan, gv, st, units, model, args.timeout)
            if errs:
                failed[role_name] = errs
        plan_obj["roles"] = plans
        (rdir / "plan.json").write_text(json.dumps(plan_obj, ensure_ascii=False, indent=1),
                                        encoding="utf-8")
        if not failed:
            break
    if failed:
        details: dict[str, list[str]] = {}
        for role_name, errs in failed.items():
            plan = plans[role_name]
            bad = gv.root / plan["out_rel"]
            text = bad.read_text(encoding="utf-8", errors="replace") if bad.is_file() else ""
            details[role_name] = list(errs) + (["原文（前 1500 字）：" + text[:1500]] if text else [])
            if bad.is_file():
                bad.replace(Path(plan["run_dir"]) / f"{role_name}.rejected.md")
        _handoff(doc, key, "评审者产不出合格报告", details, gv)
        print("移交：有角色始终产不出合格报告。")
        for role_name, errs in failed.items():
            print(f"[{role_name}] " + "；".join(errs[:5]))
        return 2
    # 写头部、写本轮 plan（入库）、提交
    allowed = {plan["out_rel"] for plan in plans.values()}
    extra = [p for p in gv.dirty() if p not in allowed]
    if extra:
        for plan in plans.values():
            bad = gv.root / plan["out_rel"]
            if bad.is_file():
                bad.replace(Path(plan["run_dir"]) / f"{plan['role']}.rejected.md")
        _handoff(doc, key, "评审者写了报告以外的文件", extra, gv)
        print("移交：工作区多出报告以外的改动：\n  " + "\n  ".join(extra[:10]))
        return 2
    for role_name, plan in plans.items():
        path = gv.root / plan["out_rel"]
        text = path.read_text(encoding="utf-8")
        _h, body = report.split_header(text)
        try:
            sess = session.load(plan["dispatch"])
            plan["reads"] = accept.receipts(plan, sess, gv, units) if sess else {}
        except session.HarnessError:
            plan["reads"] = {}
        path.write_text(accept.write_header(plan, body), encoding="utf-8")
    plan_obj["roles"] = plans
    evidence_plan = gv.root / config.plan_path(doc, key, n)
    evidence_plan.write_text(json.dumps(plan_obj, ensure_ascii=False, indent=1),
                             encoding="utf-8")
    subprocess.run(["git", "add", *[plan["out_rel"] for plan in plans.values()],
                    _rel(evidence_plan, gv.root)], cwd=gv.root, check=True)
    subprocess.run(["git", "commit", "-q", "--no-verify", "-m",
                    f"wf5(review): {doc} {key} {round_id}"],
                   cwd=gv.root, check=True)
    gv2 = gitview.GitView(root)
    after = status.unit_state(doc, key, root, gv2, units)
    summary = {"round": round_id, "accepted": sorted(plans),
               "findings": [{"id": f.id, "level": f.level, "location": f.location,
                             "by": f.by, "state": f.state} for f in after.findings.values()],
               "counter": after.counter, "next": after.next}
    _print(summary)
    return 0


# ---------------------------------------------------------------------------
# done
# ---------------------------------------------------------------------------
def _load_evidence_plan(gv: gitview.GitView, doc: str, unit: str, rid: str,
                        dispatch: str, head: str) -> dict | None:
    """从 git 的 HEAD 里读那一轮的 plan，并确认它就是该派发的那一份。"""
    m = re.match(r"r(\d{2})", rid)
    if not m:
        return None
    p = config.plan_path(doc, unit, int(m.group(1)))
    text = gv.show(head, p)
    if text is None:
        return None
    try:
        obj = json.loads(text)
    except json.JSONDecodeError:
        return None
    if not isinstance(obj, dict):
        return None
    if not str(obj.get("round_id", "")).startswith(rid):
        return None
    roles = obj.get("roles")
    if not isinstance(roles, dict):
        return None
    if not any(isinstance(r, dict) and r.get("dispatch") == dispatch
               for r in roles.values()):
        return None
    return obj


def cmd_gates(args) -> int:
    """只跑门并更新门记录，不宣布完成：门失败/过期后的恢复入口。"""
    doc, key = args.doc, args.unit
    root = config.root()
    gv = _gv(root)
    units = table.units_for(doc)
    st = status.unit_state(doc, key, root, gv, units)
    if st.errors:
        print("拒绝：证据损坏：" + "；".join(st.errors[:5]))
        return 2
    if gv.dirty():
        print("拒绝：工作区不干净。")
        return 2
    print("跑全部门（含慢门）……")
    cres = gates.run(doc, key, only_fast=False, root=root)
    bad = {k: v for k, v in cres.items() if v != 0}
    if bad:
        print("门没过：" + ", ".join(f"{k}(rc={v})" for k, v in bad.items()))
        return 2
    st2 = status.unit_state(doc, key, root, gv, units)
    print(f"门已更新；下一步是 {st2.next['action']}：{st2.next.get('reason', '')}")
    return 0


def cmd_done(args) -> int:
    doc, key = args.doc, args.unit
    root = config.root()
    gv = _gv(root)
    units = table.units_for(doc)
    st = status.unit_state(doc, key, root, gv, units)
    if st.errors:
        print("拒绝：证据损坏：" + "；".join(st.errors[:5]))
        return 2
    already = st.status == "done"
    if not already and st.next["action"] not in ("done", "gates"):
        print(f"拒绝：下一步是 {st.next['action']}：{st.next.get('reason', '')}")
        return 2
    if gv.dirty():
        print("拒绝：工作区不干净。")
        return 2
    # 作者记录在线复核：每条 waive/edit 的消息号与摘要串
    author, aerrs = status.load_author(gv, doc, gv.head())
    for rec in author:
        target = (str(rec.get("finding") or "") if rec.get("act") == "waive"
                  else str(rec.get("edit") or rec.get("commit") or "")[:7])
        why = _author_msg(str(rec.get("mid", "")), str(rec.get("digest", "")), target,
                          str(rec.get("act") or ""))
        if why:
            print(f"拒绝：作者记录不能核验（{rec.get('act')}）：{why}")
            return 2
    # 在线重做出处核验：最近两轮
    tail = st.rounds[-config.CLEAN_ROUNDS_NEEDED:]
    failures: list[str] = []
    for r in tail:
        for role_name, header in r.headers.items():
            rid = header.get("round", "")
            path = config.report_path(doc, key, r.n, role_name)
            text = gv.show("HEAD", path) or ""
            h, body = report.split_header(text)
            if h is None:
                failures.append(f"{rid}/{role_name}: 报告没有合法头部")
                continue
            if hashlib.sha256(body.encode("utf-8")).hexdigest() != header.get("body_sha"):
                failures.append(f"{rid}/{role_name}: 正文与头部 body_sha 不符")
                continue
            plan_obj = _load_evidence_plan(gv, doc, key, rid, header.get("dispatch", ""),
                                           gv.head())
            if plan_obj is None:
                failures.append(f"{rid}/{role_name}: 找不到入库的本轮 plan")
                continue
            plan = dict(plan_obj["roles"].get(role_name) or {})
            plan.setdefault("created_ms", plan_obj.get("created_ms"))
            plan.setdefault("model", plan_obj.get("model"))
            if not plan.get("dispatch"):
                failures.append(f"{rid}/{role_name}: 运行记录里没有这个角色的派发")
                continue
            try:
                sess = session.load(header.get("dispatch", ""))
            except session.HarnessError as exc:
                failures.append(f"{rid}/{role_name}: {exc}")
                continue
            if sess is None:
                failures.append(f"{rid}/{role_name}: 会话库里查无 {header.get('dispatch')}")
                continue
            failures += [f"{rid}/{role_name}: {x}"
                         for x in accept.check_provenance(plan, body, sess, gv, units)]
    if failures:
        print("拒绝：出处核验不过：\n  " + "\n  ".join(failures[:20]))
        return 2
    print("跑全部门（含慢门）……")
    cres = gates.run(doc, key, only_fast=False, root=root)
    bad = {k: v for k, v in cres.items() if v != 0}
    if bad:
        print("门没过，不宣布完成：" + ", ".join(f"{k}(rc={v})" for k, v in bad.items()))
        return 2
    st2 = status.unit_state(doc, key, root, gv, units)
    if st2.next["action"] != "done":
        print("拒绝：门跑完之后状态变了：" + st2.next.get("reason", ""))
        return 2
    if already:
        print("这个单元已经完成；出处与门复核通过。")
        return 0
    rec = {"commit": gv.head(), "unit": key, "rounds": len(st2.rounds),
           "counter": st2.counter, "rules": st2.rules, "upstream": st2.upstream,
           "gates": cres, "findings": {f.id: f.closed_by for f in st2.findings.values()},
           "at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    if st2.code_delta:
        rec["code_delta"] = st2.code_delta
    p = gv.root / config.done_path(doc, key)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    subprocess.run(["git", "add", _rel(p, gv.root)], cwd=gv.root, check=True)
    subprocess.run(["git", "commit", "-q", "--no-verify", "-m", f"wf5(done): {doc} {key}"],
                   cwd=gv.root, check=True)
    if st2.code_delta:
        d = st2.code_delta
        print(f"完成：{key}（{len(st2.rounds)} 轮，连续 {st2.counter} 轮干净；"
              f"自 {d['since']} 起 os/ 改动 +{d['added']}/-{d['deleted']}，{d['files']} 个文件）")
    else:
        print(f"完成：{key}（{len(st2.rounds)} 轮，连续 {st2.counter} 轮干净）")
    return 0


# ---------------------------------------------------------------------------
# author
# ---------------------------------------------------------------------------
_NEG_AUTH = re.compile(r"不要|不用|不予|无需|不必|取消|撤回|撤销|拒绝|不得|不该|勿|别")
_AFFIRM_AUTH = {
    "waive": re.compile(r"豁免|同意|批准|放行|准予"),
    "edit": re.compile(r"登记|编辑|采纳|记录|认可"),
}


def _negated_before(text: str, pos: int) -> bool:
    """紧邻 pos 的 6 个字符里有没有否定词。

    只看紧邻，是为了区分「别豁免 F-…」（否定）和「批准 F-…，别拖了」（肯定）。
    """
    return bool(_NEG_AUTH.search(text[max(0, pos - 6):pos]))


def _outside_quotes(text: str, pos: int) -> bool:
    start = text.rfind("\n", 0, pos) + 1
    prefix = text[start:pos]
    if prefix.lstrip().startswith(">"):
        return False
    return (prefix.count('"') % 2 == 0 and prefix.count("「") <= prefix.count("」")
            and prefix.count("“") <= prefix.count("”")
            and prefix.count("‘") <= prefix.count("’")
            and prefix.count("『") <= prefix.count("』")
            and prefix.count("`") % 2 == 0)


def _authorized_target(text: str, target: str, action: str) -> bool:
    """点名对象要出现在肯定语境里，且同一窗口有授权动词。

    「F-… 不要豁免」「引用一段旧话里的 F-…」都不算（第 3 轮 P1）。
    """
    pat = _AFFIRM_AUTH.get(action)
    for m in re.finditer(re.escape(target), text):
        if not _outside_quotes(text, m.start()):
            continue
        if _negated_before(text, m.start()):
            continue
        if pat is not None:
            window_start = max(0, m.start() - 60)
            window = text[window_start:min(len(text), m.end() + 60)]
            verbs = list(pat.finditer(window))
            if not any(not _negated_before(text, window_start + v.start()) for v in verbs):
                continue
        return True
    return False


def _author_msg(mid: str, digest: str, must_contain: str = "",
                action: str = "") -> str:
    msg = session.user_message(mid)
    if not msg:
        return "消息号在会话库里查无：" + mid
    if msg.get("is_subagent") or msg.get("synthetic"):
        return "这条消息不是作者发给主对话的（子代理或合成消息）"
    d = digest.strip()
    text = msg.get("text") or ""
    if len(d) < 8 or d not in text:
        return "消息正文里没有这次操作的摘要串"
    if must_contain and must_contain not in text:
        return f"消息正文里没有点名这次操作的对象（{must_contain}）"
    if must_contain and not _authorized_target(text, must_contain, action):
        return "点名对象只出现在否定或引用语境里，不构成授权"
    # 否定语境不算授权（「不要豁免」「取消这次编辑」）
    for m in re.finditer(re.escape(d), text):
        before = text[max(0, m.start() - 4):m.start()]
        if re.search(r"(?:不要|不用|无需|不必|取消|撤回|撤销|别)$", before):
            return "摘要串出现在否定语境里（不要/取消/撤回…）"
    return ""


def _append_author(doc: str, rec: dict, gv: gitview.GitView) -> None:
    p = gv.root / config.author_path(doc)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    subprocess.run(["git", "add", _rel(p, gv.root)], cwd=gv.root, check=True)
    subprocess.run(["git", "commit", "-q", "--no-verify", "-m",
                    f"wf5(author): {rec['act']} {rec.get('finding') or rec.get('edit')}"],
                   cwd=gv.root, check=True)


def cmd_author(args) -> int:
    gv = _gv()
    target = args.finding if args.action == "waive" else args.commit[:7]
    why = _author_msg(args.mid, args.digest, target, args.action)
    if why:
        print("拒绝：" + why)
        return 2
    if args.action == "waive":
        found = None
        for st in status.doc_state(args.doc, config.root()).values():
            if args.finding in st.findings:
                found = st.findings[args.finding]
                break
        if found is None:
            print("拒绝：没有这条 finding：" + args.finding)
            return 2
        if found.state == "closed":
            print("这条 finding 已经结清了。")
            return 0
        rec = {"act": "waive", "finding": args.finding, "mid": args.mid,
               "digest": args.digest, "commit": gv.head(),
               "at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
        _append_author(args.doc, rec, gv)
        print("已登记作者豁免：" + args.finding)
        return 0
    # edit
    r = subprocess.run(["git", "cat-file", "-e", args.commit + "^{commit}"],
                       cwd=gv.root, capture_output=True)
    if r.returncode != 0:
        print("拒绝：这个提交不存在：" + args.commit)
        return 2
    if not gv.is_ancestor(args.commit, gv.head()):
        print("拒绝：这个提交不是 HEAD 的祖先")
        return 2
    paths = gv.changed_paths(args.commit)
    if not any(p.startswith("rewrite-notes/") or p.startswith("os/") for p in paths):
        print("拒绝：这次提交没有改文档或代码：" + ", ".join(paths[:5]))
        return 2
    # `commit` 放被登记的那次编辑（status 用它判断豁免）；登记时的 HEAD 另存 `head`。
    rec = {"act": "edit", "edit": args.commit, "mid": args.mid, "digest": args.digest,
           "commit": args.commit, "head": gv.head(),
           "at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    _append_author(args.doc, rec, gv)
    print("已登记作者编辑：" + args.commit[:12])
    return 0


# ---------------------------------------------------------------------------
# audit / selftest
# ---------------------------------------------------------------------------
def cmd_audit(args) -> int:
    gv = _gv()
    units = table.units_for(args.doc)
    keys = [args.unit] if args.unit else list(units)
    failures: list[str] = []
    head = gv.head()
    author, aerrs = status.load_author(gv, args.doc, head)
    failures += [f"author: {e}" for e in aerrs]
    for rec in author:
        target = (str(rec.get("finding") or "") if rec.get("act") == "waive"
                  else str(rec.get("edit") or rec.get("commit") or "")[:7])
        why = _author_msg(str(rec.get("mid", "")), str(rec.get("digest", "")), target,
                          str(rec.get("act") or ""))
        if why:
            failures.append(f"author/{rec.get('act')}: {why}")
    for key in keys:
        unit = units[key]
        rounds, errs, _warns = status.load_rounds(gv, args.doc, unit, head)
        failures += [f"{key}: {e}" for e in errs]
        for r in rounds:
            for role_name, header in r.headers.items():
                rid = header.get("round", "")
                text = gv.show("HEAD", config.report_path(args.doc, key, r.n, role_name)) or ""
                h, body = report.split_header(text)
                if h is None or h.get("body_sha") != hashlib.sha256(
                        body.encode("utf-8")).hexdigest():
                    failures.append(f"{key}/{rid}/{role_name}: 头部或正文哈希不符")
                    continue
                plan_obj = _load_evidence_plan(gv, args.doc, key, rid,
                                               header.get("dispatch", ""), head)
                if plan_obj is None:
                    failures.append(f"{key}/{rid}/{role_name}: 找不到入库的本轮 plan")
                    continue
                plan = dict(plan_obj["roles"].get(role_name) or {})
                plan.setdefault("created_ms", plan_obj.get("created_ms"))
                if not plan.get("dispatch"):
                    failures.append(f"{key}/{rid}/{role_name}: 运行记录里没有这个角色的派发")
                    continue
                try:
                    sess = session.load(header.get("dispatch", ""))
                except session.HarnessError as exc:
                    failures.append(f"{key}/{rid}/{role_name}: {exc}")
                    continue
                if sess is None:
                    failures.append(f"{key}/{rid}/{role_name}: 会话查无")
                    continue
                failures += [f"{key}/{rid}/{role_name}: {x}"
                             for x in accept.check_provenance(plan, body, sess, gv, units)]
    if failures:
        print(f"审计不过：{len(failures)} 条")
        for x in failures[:30]:
            print("  " + x)
        return 1
    print("审计通过：每份报告都能对回它的会话与读回执。")
    return 0


def cmd_selftest(args) -> int:
    r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s",
                        "tools/wf5/tests", "-t", ".", "-q"], cwd=config.root())
    if r.returncode != 0:
        return r.returncode
    print("单元测试通过；开始运行各门工具的自测（坏样本由工具自己维护）……")
    units = table.units_for(args.doc or "01-stage-kernel/01-boot-shim-bootstrap")
    tools: list[list[str]] = []
    seen: set[str] = set()
    for unit in units.values():
        for g in unit.gates:
            if g.internal or len(g.argv) < 2:
                continue
            tool = g.argv[1]
            if tool in seen or not (config.root() / tool).is_file():
                continue
            seen.add(tool)
            argv = ([sys.executable, tool, "--self-test"] if tool.endswith(".py")
                    else ["bash", tool, "--self-test"])
            tools.append(argv)
    bad = 0
    for argv in tools:
        try:
            rc = subprocess.run(argv, cwd=config.root(), capture_output=True,
                                timeout=300).returncode
        except subprocess.TimeoutExpired:
            rc = 124
        if rc != 0:
            print("工具自测没过：" + " ".join(argv[1:]))
            bad += 1
    print(f"工具自测：{len(tools)} 个工具，{bad} 个没过")
    return 1 if bad else 0


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="wf5", description="一个计数器，一种轮。")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("status", help="整篇的状态表")
    p.add_argument("--doc", required=True)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("next", help="下一步做什么")
    p.add_argument("--doc", required=True)
    p.add_argument("--unit")
    p.set_defaults(func=cmd_next)

    p = sub.add_parser("round", help="跑快门、派发一轮、接受报告、入库")
    p.add_argument("--doc", required=True)
    p.add_argument("--unit", required=True)
    p.add_argument("--model")
    p.add_argument("--variant", help="思考深度（high/max/…）；不填则按 config 依次尝试")
    p.add_argument("--notes", default="")
    p.add_argument("--timeout", type=float, default=3600)
    p.set_defaults(func=cmd_round)

    p = sub.add_parser("gates", help="只跑全部门并更新门记录（不宣布完成）")
    p.add_argument("--doc", required=True)
    p.add_argument("--unit", required=True)
    p.set_defaults(func=cmd_gates)

    p = sub.add_parser("done", help="核验出处、跑全部门、写完成记录")
    p.add_argument("--doc", required=True)
    p.add_argument("--unit", required=True)
    p.set_defaults(func=cmd_done)

    p = sub.add_parser("author", help="作者豁免 / 登记作者自己的编辑")
    p.add_argument("action", choices=("waive", "edit"))
    p.add_argument("--doc", required=True)
    p.add_argument("--finding", default="")
    p.add_argument("--commit", default="")
    p.add_argument("--mid", required=True)
    p.add_argument("--digest", required=True)
    p.set_defaults(func=cmd_author)

    p = sub.add_parser("audit", help="重做全部报告的出处核验")
    p.add_argument("--doc", required=True)
    p.add_argument("--unit")
    p.set_defaults(func=cmd_audit)

    p = sub.add_parser("selftest", help="单元测试与门的坏样本自检")
    p.add_argument("--doc")
    p.set_defaults(func=cmd_selftest)
    return ap


def main(argv: list[str] | None = None) -> int:
    ap = build_parser()
    args = ap.parse_args(argv)
    return args.func(args)
