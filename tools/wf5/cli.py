"""cli — wf5 的全部命令：next / round / done / status / author / audit / selftest。

主对话的循环只有三步：看 `next`，按它说的修并提交，按它说的开一轮或宣布完成。
引擎自己派发、自己接受报告、自己写证据；主对话不写报告、不转述提示、不结清 finding。
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import time
from pathlib import Path

from . import (accept, artifact, config, dispatch, gates, gitview, prompt, report,
               sandbox, session, status, table)


def _gv(root: Path | None = None) -> gitview.GitView:
    return gitview.GitView(root or config.root())


def _print(obj) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=1, default=str))


# ---------------------------------------------------------------------------
# status / next
# ---------------------------------------------------------------------------
def _fmt_round_models(rm: dict) -> str:
    """单轮模型的可读摘要：全角色一致时只写模型名，混用时标出差异角色。"""
    top = str(rm.get("model") or "")
    roles = rm.get("roles") or {}
    distinct = {str(v) for v in roles.values() if v}
    if len(distinct) <= 1 and (not distinct or not top or next(iter(distinct)) == top):
        return top or (next(iter(distinct)) if distinct else "(未记录)")
    diff = ", ".join(f"{k}={v}" for k, v in sorted(roles.items()) if v and v != top)
    base = top or next(iter(distinct))
    return f"{base}（混用：{diff}）" if diff else base


def cmd_status(args) -> int:
    units = table.units_for(args.doc)
    root = config.root()
    only_unit = getattr(args, "unit", None)
    if only_unit:
        if only_unit not in units:
            print(f"拒绝：没有这个单元：{only_unit}")
            return 2
        states = {only_unit: status.unit_state(args.doc, only_unit, root, units=units,
                                               include_code_delta=False)}
    else:
        states = status.doc_state(args.doc, root, units)
    rows = []
    for k, st in states.items():
        round_models = [
            {"round": r.n, "model": r.model, "roles": dict(r.role_models)}
            for r in st.rounds
        ]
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
            "round_models": round_models,
            "clean_round_models": list(st.clean_round_models),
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
            if r["clean_round_models"]:
                clean_s = ", ".join(
                    f"r{x['round']:02d}={_fmt_round_models(x)}"
                    for x in r["clean_round_models"]
                )
                print(f"    干净轮模型：{clean_s}")
            if r["round_models"]:
                all_s = ", ".join(
                    f"r{x['round']:02d}={_fmt_round_models(x)}"
                    for x in r["round_models"][-6:]
                )
                prefix = "…" if len(r["round_models"]) > 6 else ""
                print(f"    各轮模型：{prefix}{all_s}")
    return 0


def cmd_next(args) -> int:
    if args.unit:
        st = status.unit_state(args.doc, args.unit, include_code_delta=False)
        out = {"unit": st.unit, "status": st.status, **st.next}
    else:
        out = status.doc_next(args.doc)
    _print(out)
    return 0


# 细粒度模式漏 verdict 的定点补漏预算（与整份报告纠错预算分开，不挤占普通纠错次数；
# 只有补齐 100% 覆盖才入库，预算耗尽仍缺行则判本轮失败重派，绝不放行残缺报告）。
MISSING_VERDICTS_FOLLOWUP_MAX = 8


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


def _find_reusable_round(*, root: Path, doc: str, unit: str, n: int,
                         rules: str, upstream: dict, content: str):
    """同一 (doc, unit, n, head, rules, upstream, model) 的未入库 run 目录。

    失败轮次里已验收的角色报告仍然有效；重启 `wf5 round` 时复用它们，
    只补派缺失/失败的角色，避免“一个角色失败 → 四份 token 全废”。
    已入库的轮次 head 已经前进，因此不会被这里匹配。
    """
    base = root / config.RUNS_DIR / doc / unit
    for rdir in sorted(base.glob(f"r{n:02d}-*")):
        plan_file = rdir / "plan.json"
        if not plan_file.is_file():
            continue
        try:
            obj = json.loads(plan_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if obj.get("round_id") != rdir.name:
            continue
        # Model is deliberately not part of the key: a failed role may be
        # retried with another model while the accepted roles keep their
        # original sessions and reports.
        if (obj.get("content"), obj.get("rules"), obj.get("upstream")) \
                == (content, rules, upstream):
            return rdir, obj
    return None, None


class _RoundLock:
    """进程内的 round 锁；对象释放时关闭 fd（测试同一进程里连续调用也能解锁）。"""

    def __init__(self, fd: int):
        self.fd = fd

    def close(self) -> None:
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None

    def __del__(self):
        self.close()


def _acquire_round_lock(root: Path, doc: str, unit: str):
    """同一单元只允许一个活跃 round；锁随进程/对象释放。"""
    lock_dir = root / config.RUNS_DIR / doc / unit
    lock_dir.mkdir(parents=True, exist_ok=True)
    fd = os.open(lock_dir / ".round.lock", os.O_CREAT | os.O_RDWR, 0o644)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        os.close(fd)
        return None
    return _RoundLock(fd)


def _rel(path: Path, root: Path) -> str:
    return str(path.relative_to(root)).replace("\\", "/")


# test-audit 的源码副本要排除的目录：全是 .gitignore 里的构建产物/历史实验目录。
# 事故（2026-12-07）：os/target 42 GB 被 `cp -r os` 一起复制，一天写满 WSL 虚拟盘。
AUDIT_COPY_EXCLUDES = ("target", "target_smp", "tmp", ".dockercargo", ".cargo-shared")


def _git_head_short(root: Path) -> str:
    try:
        out = subprocess.run(["git", "-C", str(root), "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True, timeout=30)
        return out.stdout.strip() or "unknown"
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def _prepare_audit_workspace(root: Path, audit_rel: str) -> None:
    """引擎自己把 os/ 的可写副本铺好，评审者不用（也不该）自己复制。

    幂等（按 `.src-head` 标记）：同一 HEAD 下重复调用直接复用，评审者的改动
    （变异实验）因此能在重派/纠错之间保留；HEAD 变了就重铺，避免拿旧快照评新代码。
    用 rsync --exclude 而不是 `cp -r`：源码净重 32 MB，带 target 是 43 GB。
    """
    audit = root / audit_rel
    stamp = audit / ".src-head"
    head = _git_head_short(root)
    # 源码变了就重铺：副本是快照，评审者改的是它，不能拿旧快照评新代码。
    if (audit / "os" / "Cargo.toml").is_file() and stamp.is_file() \
            and stamp.read_text(encoding="utf-8").strip() == head:
        return
    if audit.is_dir():
        shutil.rmtree(audit, ignore_errors=True)
    audit.mkdir(parents=True, exist_ok=True)
    (audit / "tmp").mkdir(exist_ok=True)
    args = ["rsync", "-a"] + [f"--exclude={x}" for x in AUDIT_COPY_EXCLUDES]
    args += [f"{root}/os/", f"{audit}/os/"]
    # rsync 不可用时退回 cp，但逐项排除（Linux 上 rsync 是常见依赖，
    # 引擎不把它变成硬要求：退回路径只慢，不会放大体积）。
    try:
        subprocess.run(args, check=True, capture_output=True, timeout=600)
    except FileNotFoundError:
        # rsync 不在：退回 cp，但立刻删掉排除项，体积仍然只有源码量级。
        subprocess.run(["cp", "-r", f"{root}/os", f"{audit}/os"], check=True,
                       capture_output=True)
        for name in AUDIT_COPY_EXCLUDES:
            shutil.rmtree(audit / "os" / name, ignore_errors=True)
    except (OSError, subprocess.SubprocessError) as exc:
        # 其它失败（超时、非零退出）直接抛：静默退回 cp 会再复制 43 GB，
        # 正是这次事故要防的路径。
        raise RuntimeError(f"准备 test-audit 副本失败：{exc}") from exc
    stamp.write_text(head + "\n", encoding="utf-8")


def _make_role_plan(*, doc: str, unit: table.Unit, role: table.Role, round_id: str,
                    n: int, gv: gitview.GitView, rdir: Path, st, units: dict,
                    model: str, notes: str, head: str | None = None,
                    up_states: dict | None = None,
                    ce_lines: list[str] | None = None,
                    scope_lines: list[str] | None = None,
                    granularity: str = "") -> tuple[dict, dict]:
    """生成一个角色的派发号、任务说明、引子与 read_shas。返回 (job, plan)。

    评审者把报告写到**收货目录**（`tmp/.../intake/<篇>/<单元>/rNN-role.md`），不是证据树：
    证据由引擎在验收通过后自己写入，评审进程对证据树没有写权限。这也是沙箱的前提——
    仓库只读时，可写的只有收货目录与（test-audit 的）实验目录。"""
    disp = dispatch.mint(doc, unit.key, n, role.name)
    out_rel = config.intake_path(doc, unit.key, n, role.name)
    # 按 round 固定，不按会话：同一轮的重派/纠错复用同一块实验目录。
    # 按会话命名会在每次重试时新建一份（实测一次 round 留了两份 1.3 GB 拷贝），
    # 而实验目录只是评审者的草稿区，不需要按会话隔离。
    audit_dir = (f"{config.RUNS_DIR}/{doc}/{unit.key}/{round_id}/audit"
                 if role.name == "test-audit" else "")
    if audit_dir:
        # 引擎自己把可写副本铺好：评审者拿到的就是一份现成的 os/，
        # 不需要也不该执行 `cp -r os`（那条会把 42 GB 的 target 一起复制）。
        _prepare_audit_workspace(gv.root, audit_dir)
    head = head or gv.head()
    gran = granularity or ("fine" if unit.fine_positions else "coarse")
    text, read = prompt.build_round(doc=doc, unit=unit, role=role, round_id=round_id,
                                    dispatch=disp, gv=gv, rdir=rdir, st=st,
                                    units=units, notes=notes, out_rel=out_rel,
                                    audit_dir=audit_dir, up_states=up_states,
                                    ce_lines=ce_lines, scope_lines=scope_lines,
                                    head=head, granularity=gran)
    prompt_path = rdir / f"{role.name}.prompt.md"
    prompt_path.write_text(text, encoding="utf-8")
    prompt_rel = _rel(prompt_path, gv.root)
    (gv.root / out_rel).parent.mkdir(parents=True, exist_ok=True)
    boot = dispatch.bootstrap(doc, unit.key, role.name, round_id, disp, prompt_rel, out_rel)
    (rdir / f"{role.name}.bootstrap.txt").write_text(boot, encoding="utf-8")
    read_shas = {}
    for path, _label in read:
        fp = gv.root / path
        if fp.is_file():
            read_shas[path] = _sha(fp)
    art = artifact.at(gv, doc, unit, head, gran)
    plan = {"doc": doc, "unit": unit.key, "role": role.name, "round_id": round_id,
            "dispatch": disp, "head": head, "rules": status.rules_hash(gv, head=head),
            "run_dir": str(rdir),
            "upstream": status.upstream_sigs(gv, doc, unit, head, units),
            "read_shas": read_shas, "prompt_rel": prompt_rel, "out_rel": out_rel,
            "bootstrap": boot, "corrections": [], "reads": {},
            "model": model,
            "position_granularity": gran,
            "positions": [p.id for p in (art.positions if art else [])]}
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


# 这些错误纠错消息改不了（模型/身份/真实越界/超时）：直接换新会话，不要浪费一次纠错。
# shell 写与未知工具不在这里：沙箱把仓库挂成只读，误用一次工具不等于报告无效，
# 先给一次可照抄的纠错；两次仍不改才换会话。每条都必须是 accept.py 里实际用到的
# 措辞；对不上就会变成「发两次纠错再判失败」。
NO_CORRECT_MARKERS = (
    "模型与本轮指定不一致",          # accept._basic
    "思考深度与本轮指定不一致",      # accept._basic
    "会话里没有可核对的模型回复",    # accept._basic
    "写了报告以外的文件",            # accept._basic（真实落地）
    "首条 user 消息",                # accept._basic
    "会话早于本轮派发",              # accept._basic
    "会话号与引擎派发的号不一致",    # accept._basic
    "报告不是用 Write/Edit 写出来的",  # accept.report_from_session
    "评审进程超时",
)


def _only_missing_verdicts(plan: dict, errs: list[str]) -> bool:
    """错误集里是否只剩「缺 verdict 的位置」这一类（细粒度模式可定点补漏，不整份重写）。"""
    return bool(errs) and all(e.startswith(accept.MISSING_VERDICTS_MARK + "：") for e in errs)


def _send_followup(plan: dict, gv: gitview.GitView, model: str, corr: str,
                   tag: str, timeout: float) -> int:
    """发送一条引擎纠错/补漏消息并记入 plan['corrections']（保持出处核验自洽）。"""
    plan["corrections"].append(corr)
    corr_dir = (gv.root / plan["prompt_rel"]).parent
    corr_dir.joinpath(f"{plan['role']}.{tag}.txt").write_text(corr, encoding="utf-8")
    res = dispatch.run_one(
        model, plan["dispatch"], corr, gv.root, timeout=timeout,
        log_path=Path(plan["run_dir"]) / f"{plan['role']}.{tag}.log",
        out_dir=Path(plan["run_dir"]), role=plan["role"],
        run_dir=Path(plan["run_dir"]))
    plan["last_rc"] = res["rc"]
    return res["rc"]


def _accept_with_corrections(plan: dict, gv: gitview.GitView, pre_state, units: dict,
                             model: str, timeout: float) -> list[str]:
    """验收一份报告并做必要纠错。

    硬约束：只有 `errs == []`（含 100% 位置覆盖）才返回成功，绝不把漏 verdict 的报告放行入库。
    细粒度轮（§16.5 条件二）的容错只体现在**纠错方式**上：当报告唯一的缺陷是部分位置漏 verdict 时，
    不整份拒收、不消耗普通纠错预算，而是循环发送「定点补漏」消息（只让模型 Edit 补齐缺失行），
    直到 100% 补齐才通过；专用补漏预算耗尽仍不补齐则返回失败，交外层换会话/换模型重派。
    """
    errs: list[str] = []
    fine = plan.get("position_granularity") == "fine"
    fup_seq = 0
    corr_seq = 0

    def try_missing_followups(cur_errs: list[str]) -> tuple[list[str], bool]:
        nonlocal fup_seq
        for _ in range(MISSING_VERDICTS_FOLLOWUP_MAX):
            if not (fine and _only_missing_verdicts(plan, cur_errs)):
                return cur_errs, False
            missing = list(plan.get("missing_verdicts") or [])
            fup_seq += 1
            msg = dispatch.missing_verdicts_followup(missing, plan.get("out_rel", ""))
            rc = _send_followup(plan, gv, model, msg, f"missing-followup{fup_seq}", timeout)
            if rc == 124:
                return cur_errs + [f"缺 verdict 的定点补漏超时（第 {fup_seq} 轮）"], False
            cur_errs = _check_role(plan, gv, pre_state, units)
            if not cur_errs:
                return [], True
        return cur_errs, False

    for attempt in range(config.RETRY_MAX + 1):
        if attempt == 0 and plan.get("last_rc") == 124:
            errs = ["评审进程超时（rc=124）"]
        else:
            errs = _check_role(plan, gv, pre_state, units)
        errs, ok = try_missing_followups(errs)
        if ok:
            return []
        # 身份/模型/越界一类问题：纠错消息改不了，直接换新会话（计划 §3）
        if any(m in e for e in errs for m in NO_CORRECT_MARKERS):
            return errs
        if attempt == config.RETRY_MAX:
            break
        corr = dispatch.correction(errs)
        corr_seq += 1
        rc = _send_followup(plan, gv, model, corr, f"correction{corr_seq}", timeout)
        if rc == 124:
            return errs + ["纠错消息超时"]
    return errs


def _handoff(doc: str, unit: str, reason: str, details, gv: gitview.GitView,
             attempt: bool = False) -> None:
    """记一次移交。

    `attempt=True`（评审者产不出合格报告）写的是**尝试记录**：它不是终态，
    下一轮照常可以再开；只有轮数用尽才是真移交。旧实现把两种情况都写成
    `handoff.json`、让单元永远 `handed_off`，D02 的 code 单元就是这样卡死的。"""
    if isinstance(details, dict):
        details = [f"{k}: {'；'.join(str(x)[:1500] for x in v[:4])}"
                   for k, v in list(details.items())[:20]]
    rec = {"doc": doc, "unit": unit, "reason": reason,
           "details": [str(x)[:2000] for x in list(details)[:30]],
           "commit": gv.head(), "at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    rel = (config.attempt_path(doc, unit) if attempt
           else config.handoff_path(doc, unit))
    p = gv.root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if attempt:
        # attempts.jsonl 是追加日志：一行一条。写成多行 pretty JSON 会让第二次
        # 追加之后整个文件不是合法 JSONL（实测踩过）。
        with p.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    else:
        p.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    subprocess.run(["git", "add", _rel(p, gv.root)], cwd=gv.root, check=True)
    kind = "attempt" if attempt else "handoff"
    subprocess.run(["git", "commit", "-q", "--no-verify", "-m",
                    f"wf5({kind}): {doc} {unit}"],
                   cwd=gv.root, check=True)


def _round_shared_context(doc: str, key: str, unit: table.Unit, root: Path,
                          gv: gitview.GitView, st: status.UnitState,
                          units: dict, head: str) -> dict:
    """一轮里全部角色共享的上游状态、CE 表与范围行：每轮只算一次。"""
    memo: dict[str, status.UnitState] = {key: st}
    up_states = {ik: status.unit_state(doc, ik, root, gv, units, memo,
                                       include_code_delta=False)
                 for ik in unit.inputs if ik in units}
    return {
        "up_states": up_states,
        "ce_lines": prompt.ce_result_lines(doc, unit, gv) if unit.kind == "design" else [],
        "scope_lines": prompt.scope_result_lines(unit, gv) if unit.kind == "design" else [],
    }


def cmd_round(args) -> int:
    doc, key = args.doc, args.unit
    root = config.root()
    gv = _gv(root)
    units = table.units_for(doc)
    unit = units[key]
    st = status.unit_state(doc, key, root, gv, units, include_code_delta=False)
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
    lock = _acquire_round_lock(root, doc, key)
    if lock is None:
        print("拒绝：同一单元已有活跃 round（等它退出，或先停掉卡死的会话）。")
        return 2
    dirty = gv.dirty()
    if dirty:
        print("拒绝：工作区不干净（评审读的必须是已提交的内容）：")
        for p in dirty[:10]:
            print("  " + p)
        return 2
    sb_ok, sb_why = sandbox.canary(root)
    if not sb_ok:
        if os.environ.get("WF5_NO_SANDBOX"):
            # 测试模式（fixture 的假仓库不在真实路径上）。生产环境不设这个变量。
            print("警告：沙箱被 WF5_NO_SANDBOX 关掉，本轮的写边界只剩事后检查。")
        else:
            print("拒绝派发：沙箱不可用，写边界只剩启发式就不算证据——" + sb_why)
            return 2
    print("跑每轮之前的门……")
    cres = gates.run(doc, key, only_fast=True, root=root, gv=gv, st=st)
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
        if picked:
            model = dispatch.with_variant(model, picked)
            print(f"思考深度：{picked}")
        elif args.variant:
            # 显式指定却不可用：这是配置错误，拒绝。
            print(f"拒绝：指定的思考深度 {args.variant} 在这个模型上不可用。")
            return 2
        else:
            # 自动探测全不可用：该模型没有变体档（免费模型常见），用裸模型。
            print("思考深度：该模型不支持变体，用默认档。")
    n = len(st.rounds) + 1
    head = gv.head()
    rules_now = status.rules_hash(gv, head=head)
    upstream = status.upstream_sigs(gv, doc, unit, head, units)
    content = artifact.content_sig(gv, unit, head)
    shared = _round_shared_context(doc, key, unit, root, gv, st, units, head)
    granularity = (getattr(args, "granularity", None)
                   or ("fine" if unit.fine_positions else "coarse"))
    rdir, reused = _find_reusable_round(root=root, doc=doc, unit=key, n=n,
                                        rules=rules_now, upstream=upstream,
                                        content=content)
    reused_ok: set[str] = set()
    if reused is None:
        round_id = f"r{n:02d}-{secrets.token_hex(4)}"
        rdir = _round_dir(doc, key, round_id, root)
        rdir.mkdir(parents=True, exist_ok=True)
        plans: dict[str, dict] = {}
        jobs = []
        for role in unit.roles:
            job, plan = _make_role_plan(doc=doc, unit=unit, role=role, round_id=round_id,
                                        n=n, gv=gv, rdir=rdir, st=st, units=units,
                                        model=model, notes=args.notes or "", head=head,
                                        granularity=granularity, **shared)
            plans[role.name] = plan
            jobs.append(job)
        plan_obj = {"round_id": round_id, "doc": doc, "unit": key, "head": head,
                    "content": content, "rules": rules_now, "model": model,
                    "position_granularity": granularity,
                    "created_ms": int(time.time() * 1000),
                    "upstream": upstream, "roles": plans}
        _save_plan(rdir, plan_obj)
        print(f"派发 {round_id}：{len(jobs)} 个角色，模型 {model}")
    else:
        round_id = str(reused["round_id"])
        plan_obj = reused
        gran_same = plan_obj.get("position_granularity", "coarse") == granularity
        plan_obj["position_granularity"] = granularity
        plans = dict(reused.get("roles") or {}) if gran_same else {}
        jobs = []
        for role in unit.roles:
            plan = plans.get(role.name)
            if gran_same and plan is not None and not _check_role(plan, gv, st, units):
                reused_ok.add(role.name)
                continue
            job, plan = _make_role_plan(doc=doc, unit=unit, role=role,
                                        round_id=round_id, n=n, gv=gv, rdir=rdir,
                                        st=st, units=units, model=model,
                                        notes=args.notes or "",
                                        head=str(plan_obj.get("head") or head),
                                        granularity=granularity, **shared)
            log_n = 1 if (rdir / f"{role.name}.run0.log").exists() else 0
            job["log"] = str(rdir / f"{role.name}.run{log_n}.log")
            plans[role.name] = plan
            jobs.append(job)
        plan_obj["roles"] = plans
        _save_plan(rdir, plan_obj)
        print(f"复用 {round_id}：已接受 {len(reused_ok)} 个角色，"
              f"补派 {len(jobs)} 个，模型 {model}")
    failed: dict[str, list[str]] = {}
    for generation in range(2):
        if generation > 0:
            jobs = []
            for role_name, errs in list(failed.items()):
                role = next(r for r in unit.roles if r.name == role_name)
                job, plan = _make_role_plan(doc=doc, unit=unit, role=role,
                                            round_id=round_id, n=n, gv=gv, rdir=rdir,
                                            st=st, units=units, model=model,
                                            notes=args.notes or "",
                                            head=str(plan_obj.get("head") or head),
                                            granularity=granularity, **shared)
                job["log"] = str(rdir / f"{role.name}.run{generation}.log")
                plans[role_name] = plan
                jobs.append(job)
            if not jobs:
                break
        rc_by_role = {}
        if jobs:
            results = dispatch.run_parallel(jobs, gv.root, timeout=args.timeout,
                                           out_dir=rdir, run_dir=rdir)
            rc_by_role = {r.get("role", ""): r.get("rc") for r in results}
        failed = {}
        skip = reused_ok if generation == 0 else set()
        for role_name, plan in plans.items():
            if role_name in skip:
                continue
            plan["last_rc"] = rc_by_role.get(role_name)
            errs = _accept_with_corrections(plan, gv, st, units, model, args.timeout)
            if errs:
                failed[role_name] = errs
        plan_obj["roles"] = plans
        (rdir / "plan.json").write_text(json.dumps(plan_obj, ensure_ascii=False, indent=1),
                                        encoding="utf-8")
        if not failed:
            break
    # 某个角色（不是整轮）在纠错/换会话后仍失败时，允许只对它换模型重试一次。
    # 已接受角色的报告、会话与模型都不动；失败角色用旧 head 生成新计划，
    # 因此同一轮的证据 commit 仍一致。
    fallback = str(getattr(args, "fallback_model", "") or "").strip()
    if failed and fallback and fallback.partition("#")[0] != model.partition("#")[0]:
        fb_jobs = []
        for role_name in list(failed):
            role = next(r for r in unit.roles if r.name == role_name)
            job, plan = _make_role_plan(doc=doc, unit=unit, role=role,
                                        round_id=round_id, n=n, gv=gv, rdir=rdir,
                                        st=st, units=units, model=fallback,
                                        notes=args.notes or "",
                                        head=str(plan_obj.get("head") or head),
                                        granularity=granularity, **shared)
            job["log"] = str(rdir / f"{role.name}.run2.log")
            plans[role_name] = plan
            fb_jobs.append(job)
        print("换备用模型重试失败角色：" + ", ".join(sorted(failed))
              + f"（{fallback}）")
        results = dispatch.run_parallel(fb_jobs, gv.root, timeout=args.timeout,
                                       out_dir=rdir, run_dir=rdir)
        rc_by_role = {r.get("role", ""): r.get("rc") for r in results}
        still: dict[str, list[str]] = {}
        for role_name in list(failed):
            plan = plans[role_name]
            plan["last_rc"] = rc_by_role.get(role_name)
            errs = _accept_with_corrections(plan, gv, st, units, fallback, args.timeout)
            if errs:
                still[role_name] = errs
        plan_obj["roles"] = plans
        (rdir / "plan.json").write_text(
            json.dumps(plan_obj, ensure_ascii=False, indent=1), encoding="utf-8")
        failed = still
    if failed:
        details: dict[str, list[str]] = {}
        for role_name, errs in failed.items():
            plan = plans[role_name]
            bad = gv.root / plan["out_rel"]
            text = bad.read_text(encoding="utf-8", errors="replace") if bad.is_file() else ""
            details[role_name] = list(errs) + (["原文（前 1500 字）：" + text[:1500]] if text else [])
            if bad.is_file():
                bad.replace(Path(plan["run_dir"]) / f"{role_name}.rejected.md")
        _handoff(doc, key, "评审者产不出合格报告", details, gv, attempt=True)
        print("移交：有角色始终产不出合格报告。")
        for role_name, errs in failed.items():
            print(f"[{role_name}] " + "；".join(errs[:5]))
        return 2
    # 工作区不许有其他改动：沙箱把仓库挂成只读，这一条现在应当恒成立；
    # 不成立说明沙箱没生效——那是环境故障，照样拒收并留尝试记录。
    allowed = {plan["out_rel"] for plan in plans.values()}
    intake_abs = {str((gv.root / r).resolve()) for r in allowed}
    extra = [p for p in gv.dirty()
             if str((gv.root / p).resolve()) not in intake_abs and p not in allowed]
    if extra:
        for plan in plans.values():
            bad = gv.root / plan["out_rel"]
            if bad.is_file():
                bad.replace(Path(plan["run_dir"]) / f"{plan['role']}.rejected.md")
        _handoff(doc, key, "评审者写了报告以外的文件", extra, gv, attempt=True)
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
        # 引擎自己把报告写进证据树：评审进程只写收货目录。
        ev_rel = config.report_path(doc, key, n, role_name)
        ev_path = gv.root / ev_rel
        ev_path.parent.mkdir(parents=True, exist_ok=True)
        ev_path.write_text(accept.write_header(plan, body), encoding="utf-8")
        path.unlink()
    plan_obj["roles"] = plans
    evidence_plan = gv.root / config.plan_path(doc, key, n)
    evidence_plan.write_text(json.dumps(plan_obj, ensure_ascii=False, indent=1),
                             encoding="utf-8")
    subprocess.run(["git", "add", *[config.report_path(doc, key, n, r) for r in plans],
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
    m = re.match(r"r(\d{2,3})", rid)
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
    st = status.unit_state(doc, key, root, gv, units, include_code_delta=False)
    if st.errors:
        print("拒绝：证据损坏：" + "；".join(st.errors[:5]))
        return 2
    if gv.dirty():
        print("拒绝：工作区不干净。")
        return 2
    print("跑全部门（含慢门）……")
    cres = gates.run(doc, key, only_fast=False, root=root, gv=gv, st=st)
    bad = {k: v for k, v in cres.items() if v != 0}
    if bad:
        print("门没过：" + ", ".join(f"{k}(rc={v})" for k, v in bad.items()))
        return 2
    st2 = status.unit_state(doc, key, root, gitview.GitView(root), units,
                            include_code_delta=False)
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
    # 被丢弃/改写的轮：`git reset --hard` 把一轮报过阻断的提交丢掉、`git commit --amend`
    # 把阻断轮改成干净轮，都能让计数器回到旧值或直接到 2（实测）。证据树不可变拦不住
    # 这两种操作——它们不动文件，动历史。查法不依赖审计日志：找 reflog 里仍可达、
    # 但不在 HEAD 历史里的 `wf5(review):` 提交，只要有就拒绝并交作者。
    rewritten = status.rewritten_rounds(gv, st)
    if rewritten:
        print("拒绝：这些轮次被丢弃后重做或被改写："
              + ", ".join(rewritten[:5])
              + "。请交作者处理；不要用改写已入库轮次的方式重跑评审。")
        return 2
    if gv.dirty():
        print("拒绝：工作区不干净。")
        return 2
    # 作者记录在线复核：每条 waive/edit 的消息号与摘要串
    author, aerrs = status.load_author(gv, doc, gv.head())
    for rec in author:
        why = _check_author_record(rec)
        if why:
            print(f"拒绝：作者记录不能核验（{rec.get('act')}）：{why}")
            return 2
    # 在线重做出处核验：**全部轮次**。
    # 旧实现只核最近两轮（`tail = st.rounds[-2:]`），伪造者只要让最后两轮是真的、
    # 早轮写成自编报告 + 自编 plan，就能拿到 done——离线检查拦「改了又改」，
    # 拦不住「一开始就编好」。全量核验的成本是读会话库 N×角色次，可接受。
    tail = st.rounds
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
    cres = gates.run(doc, key, only_fast=False, root=root, gv=gv, st=st)
    bad = {k: v for k, v in cres.items() if v != 0}
    if bad:
        print("门没过，不宣布完成：" + ", ".join(f"{k}(rc={v})" for k, v in bad.items()))
        return 2
    st2 = status.unit_state(doc, key, root, gitview.GitView(root), units)
    if st2.next["action"] != "done":
        print("拒绝：门跑完之后状态变了：" + st2.next.get("reason", ""))
        return 2
    if already:
        print("这个单元已经完成；出处与门复核通过。")
        return 0
    rec = {"commit": gv.head(), "unit": key, "rounds": len(st2.rounds),
           "counter": st2.counter, "rules": st2.rules, "upstream": st2.upstream,
           "gates": cres,
           "findings": {f.id: f.closed_by for f in st2.findings.values()},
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
# 授权只认**整行精确的肯定式**，不解释自然语言：
#   waive：去掉首尾空白后恰好是 `豁免 F-<12hex>` 或 `批准豁免 F-<12hex>`
#   edit ：去掉首尾空白后恰好是 `登记 <短 sha>` 或 `登记作者编辑 <短 sha>`
# 旧实现按句内关键词判断（否定词表 + ±60 窗口 + 引号计数），14 条语句里 6 条
# 否定的说法被当成授权：不同意/不批准/反对/驳回…的豁免请求/…我没有同意/
# 上一轮同意过这一轮不行/如果门全绿了就豁免。补词表补不完——否定、条件、疑问、
# 引用是自然语言的全部空间，而授权只有一种形状。作者多写一行，换掉一整类误判。
_AUTH_LINE_WAIVE = re.compile(r"^(?:批准)?豁免\s*(F-[0-9a-f]{12})$")
_AUTH_LINE_EDIT = re.compile(r"^登记(?:作者编辑)?\s*([0-9a-f]{7,12})$")

# 作者 2026-12-15 授权：body-ch34 及后续文档单元的纯编辑类 P3 可批量豁免。
# 作者 2026-12-26 裁决（§15.3）：waive-editorial 只收 P3，不再按词表豁免 P2
# （P2 词表含「说明/读者/统一/口径」等常见词，曾把页表级数、对齐事实错误等真 P2 一并豁免）。
# 注意：这只约束新的 `waive-editorial` 命令；状态机重放与 `_check_author_record`
# 仍原样认可历史 `author.jsonl` 里已登记的 `waive-editorial` 记录（含历史 P2）。
EDITORIAL_WAIVER_UNITS = ("outline-ch34", "body-ch34", "outline-ch5", "body-ch5",
                          "outline-ch6", "body-ch6", "ch7", "seam")


def _authorized_target(text: str, target: str, action: str) -> bool:
    """作者消息里有一行恰好是授权语句，且点名对象就是这次操作的对象。

    整行匹配（strip 之后）天然拒掉：否定句、条件句、疑问句、引用、以及
    「豁免 F-… 和 F-…」这类一行多个对象的写法（必须一条一条批）。"""
    pat = _AUTH_LINE_WAIVE if action == "waive" else _AUTH_LINE_EDIT
    for raw in (text or "").splitlines():
        m = pat.match(raw.strip())
        if m and m.group(1) == target:
            return True
    return False


def _author_msg_editorial(mid: str, digest: str) -> str:
    """编辑类批量豁免：只认作者消息里明确的「授权豁免…纯编辑类」。"""
    text = _message_text(mid)
    if text is None:
        return "消息号在会话库里查无：" + mid
    d = digest.strip()
    if len(d) < 8 or d not in text:
        return "消息正文里没有这次操作的摘要串"
    if "授权豁免" not in text or "编辑类" not in text:
        return "消息正文不是编辑类豁免授权（需要同时出现「授权豁免」与「编辑类」）"
    return ""


def _author_msg(mid: str, digest: str, must_contain: str = "",
                action: str = "") -> str:
    """作者消息核验：消息真实、是作者本人发的、正文含摘要串、含整行授权语句。"""
    msg = session.user_message(mid)
    if not msg:
        return "消息号在会话库里查无：" + mid
    if msg.get("is_subagent") or msg.get("synthetic"):
        return "这条消息不是作者发给主对话的（子代理或合成消息）"
    d = digest.strip()
    text = msg.get("text") or ""
    if len(d) < 8 or d not in text:
        return "消息正文里没有这次操作的摘要串"
    if not must_contain:
        return "内部错误：没有点名对象"
    if must_contain not in text:
        return f"消息正文里没有点名这次操作的对象（{must_contain}）"
    if not _authorized_target(text, must_contain, action):
        hint = ("豁免 <F-id>" if action == "waive" else "登记 <短 sha>")
        return (f"消息里没有一行独立的授权语句（请另起一行、只写「{hint}」；"
                "否定、条件、引用都不算授权）")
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


def _append_author_many(doc: str, recs: list[dict], gv: gitview.GitView) -> None:
    p = gv.root / config.author_path(doc)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        for rec in recs:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    subprocess.run(["git", "add", _rel(p, gv.root)], cwd=gv.root, check=True)
    subprocess.run(["git", "commit", "-q", "--no-verify", "-m",
                    f"wf5(author): waive-editorial {len(recs)} findings"],
                   cwd=gv.root, check=True)


def cmd_author(args) -> int:
    gv = _gv()
    if args.action == "waive-editorial":
        why = _author_msg_editorial(args.mid, args.digest)
        if why:
            print("拒绝：" + why)
            return 2
        sts = status.doc_state(args.doc, config.root(), include_code_delta=False)
        recs = []
        for key in EDITORIAL_WAIVER_UNITS:
            st = sts.get(key)
            if st is None:
                continue
            for f in st.findings.values():
                if f.state in ("open", "fixed") and f.level == "P3":
                    recs.append({"act": "waive-editorial", "finding": f.id,
                                 "mid": args.mid, "digest": args.digest,
                                 "commit": gv.head(),
                                 "at": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
        if not recs:
            print("没有需要登记的编辑类 P3。")
            return 0
        _append_author_many(args.doc, recs, gv)
        print(f"已登记编辑类豁免：{len(recs)} 条")
        return 0
    target = args.finding if args.action == "waive" else args.commit[:7]
    why = _author_msg(args.mid, args.digest, target, args.action)
    if why:
        print("拒绝：" + why)
        return 2
    if args.action == "waive":
        found = None
        for st in status.doc_state(args.doc, config.root(), include_code_delta=False).values():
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
    paths = gv.changed_paths(args.commit, merge_diff=True)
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
# unhandoff：作者的显式恢复（移交是终态，但作者能推翻它，且必须留痕）
# ---------------------------------------------------------------------------
def cmd_unhandoff(args) -> int:
    """作者确认继续：在 handoff.json 旁边写一条恢复记录，状态重新按证据算。

    移交（轮数用尽）仍是终态——这条命令不删除任何证据，只在 `author.jsonl` 追加
    `{"act": "resume", ...}`；恢复之后若证据本身已收敛，`next` 会给 done/gates，
    否则给 round。作者消息同样要整行精确：`恢复 <单元名>`（或 `继续 <单元名>`）。"""
    doc, key = args.doc, args.unit
    root = config.root()
    gv = _gv(root)
    # 只有「真的在移交状态」才需要恢复。轮数用尽（`rounds_exhausted`）与
    # 收敛晚于预算（`late_convergence`）都不会写 handoff.json，但它们同样是作者
    # 才能解除的状态——以前这条命令只认 handoff.json，于是这两种情况永远没有出口
    # （对抗评审的 reproducer：13 轮收敛后 done 永远拒绝）。
    hrel = config.handoff_path(doc, key)
    st = status.unit_state(doc, key, root, gv)
    needs = (gv.show("HEAD", hrel) is not None
             or st.next.get("code") in ("rounds_exhausted", "late_convergence")
             or st.status == "handed_off"
             or len(st.rounds) >= config.ROUNDS_MAX)
    if not needs:
        print("拒绝：这个单元不在移交状态，不需要恢复。")
        return 2
    line = f"恢复 {key}"
    text = _message_text(args.mid)
    if text is None:
        print("拒绝：消息号在会话库里查无：" + args.mid)
        return 2
    if not any(raw.strip() == line for raw in text.splitlines()):
        print(f'拒绝：作者消息里没有一行独立的「{line}」（整行精确，别的写法不算）。')
        return 2
    rec = {"act": "resume", "unit": key, "mid": args.mid, "digest": line,
           "commit": gv.head(), "at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    _append_author(doc, rec, gv)
    print(f"已恢复：{key}。下一步按证据重算（再看 `wf5 next --doc {doc} --unit {key}`）。")
    return 0


def _check_author_record(rec: dict) -> str:
    """在线核验一条作者记录；空串 = 通过。

    resume 的「摘要串」就是「恢复 <单元>」那一行本身（不是防重放的随机串）：
    直接核这一行，不去套 waive/edit 的 digest 规则。"""
    act = str(rec.get("act") or "")
    mid = str(rec.get("mid", ""))
    if act == "waive-editorial":
        return _author_msg_editorial(mid, str(rec.get("digest", "")))
    if act == "resume":
        text = _message_text(mid)
        if text is None:
            return "消息号在会话库里查无：" + mid
        line = str(rec.get("digest") or f"恢复 {rec.get('unit', '')}").strip()
        if not any(raw.strip() == line for raw in text.splitlines()):
            return f"消息里没有一行独立的「{line}」"
        return ""
    target = (str(rec.get("finding") or "") if act == "waive"
              else str(rec.get("edit") or rec.get("commit") or "")[:7])
    return _author_msg(mid, str(rec.get("digest", "")), target, act)


def _message_text(mid: str) -> str | None:
    msg = session.user_message(mid)
    if not msg:
        return None
    if msg.get("is_subagent") or msg.get("synthetic"):
        return None
    return msg.get("text") or ""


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
        why = _check_author_record(rec)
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

    p = sub.add_parser("status", help="整篇或单单元的状态表（含每轮与干净轮模型）")
    p.add_argument("--doc", required=True)
    p.add_argument("--unit")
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
    p.add_argument("--granularity", choices=("coarse", "fine"), default=None,
                   help="位置粒度：fine 按函数/段落/表行切细，coarse 按节；默认按篇级开关")
    p.add_argument("--fallback-model",
                   help="某角色两次纠错仍失败时，只对该角色换此模型重试一次")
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
    p.add_argument("action", choices=("waive", "edit", "waive-editorial"))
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

    p = sub.add_parser("unhandoff", help="作者显式恢复一个已移交的单元（留痕）")
    p.add_argument("--doc", required=True)
    p.add_argument("--unit", required=True)
    p.add_argument("--mid", required=True, help="作者消息号（消息里要有一行「恢复 <单元>」）")
    p.set_defaults(func=cmd_unhandoff)

    p = sub.add_parser("selftest", help="单元测试与门的坏样本自检")
    p.add_argument("--doc")
    p.set_defaults(func=cmd_selftest)
    return ap


def main(argv: list[str] | None = None) -> int:
    ap = build_parser()
    args = ap.parse_args(argv)
    return args.func(args)
