"""accept — 一份报告能不能当证据：六件事全过，才写头部、入库。

六件事（与 prompt/WORKFLOW-V5-PLAN.md §2.2 一一对应）：
  1. 会话由引擎创建：会话号等于派发号；首条 user 消息与引子逐字一致；
     首条之后的消息只能是引擎发出的纠错消息。
  2. 每条有实际用量的回复，模型都在白名单里（逐条读，不采信会话行）。
  3. 必读文件按行计 100% 读到，且读到的内容等于本轮 plan 记下的哈希。
  4. 报告由该会话的 Write/Edit 写成：按时间重放，结果等于磁盘内容。
  5. 没有读禁读集（别的报告、作者记录）；没有写报告路径以外的文件。
  6. 格式通过；每条位置有 verdict；引文、引用、发现行、MUST 探针都成立。
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path

from . import artifact, config, gitview, must, report, session, table


def check(plan: dict, text: str, sess: session.Session, gv: gitview.GitView,
          pre_state, units: dict[str, table.Unit]) -> list[str]:
    """完整接受检查：出处 + 内容 + 语义。返回不接受的理由；空表 = 接受。"""
    reasons = _basic(plan, sess, gv)
    rep, errs = report.parse_body(text)
    reasons += errs
    ok, why = report_from_session(sess, text.encode("utf-8"), plan["out_rel"], gv.root)
    if not ok:
        reasons.append(why)
    reasons += _semantics(plan, rep, gv, pre_state, units)
    return reasons


def check_provenance(plan: dict, text: str, sess: session.Session,
                     gv: gitview.GitView) -> list[str]:
    """只核出处（done / audit 用）：会话、模型、读回执、写边界、报告由该会话写成。"""
    reasons = _basic(plan, sess, gv)
    ok, why = report_from_session(sess, text.encode("utf-8"), plan["out_rel"], gv.root)
    if not ok:
        reasons.append(why)
    return reasons


def _basic(plan: dict, sess: session.Session, gv: gitview.GitView) -> list[str]:
    """出处检查：会话、首条消息、模型、读回执、写边界、禁读。"""
    reasons: list[str] = []
    if sess is None:
        return ["会话库里查无该会话"]
    if sess.id != plan["dispatch"]:
        reasons.append("会话号与引擎派发的号不一致")
    # 不要求有 parent_id：`opencode run` 起的会话是顶层会话（探针实测 parent_id 为空）。
    # 「由引擎创建」由「会话号等于引擎生成的派发号 + 首条消息逐字一致 + 会话晚于本轮」证明。
    if sess.started_ms and plan.get("created_ms") and sess.started_ms < plan["created_ms"] - 5000:
        reasons.append("会话早于本轮派发")
    first = session.strip_injected_prefix(sess)
    if first != plan["bootstrap"].strip():
        reasons.append("首条 user 消息与引擎发出的引子不一致")
    allowed = [c.strip() for c in plan.get("corrections") or []]
    later = [m.strip() for m in sess.later_user_messages]
    if later != allowed:
        reasons.append(f"首条之后有 {len(later)} 条非引擎消息（当前允许 {len(allowed)} 条纠错）")
    allow_models = set(plan.get("model_allowlist") or ())
    bad_models = []
    for m in session.message_models(sess.id):
        if (m["tokens_in"] or m["tokens_out"]) and m["model"] not in allow_models:
            bad_models.append(m["model"] or "(空)")
    if bad_models:
        reasons.append("用了白名单外的模型：" + ", ".join(sorted(set(bad_models))))
    # 读回执：按行覆盖 100%，且读到的内容等于 plan 记下的内容
    for path, want in (plan.get("read_shas") or {}).items():
        fp = gv.root / path
        if not fp.is_file():
            reasons.append(f"必读文件不存在：{path}")
            continue
        data = fp.read_bytes()
        if want and hashlib.sha256(data).hexdigest() != want:
            reasons.append(f"{path} 在本轮开始后变了（内容与 plan 不符）")
            continue
        lines = data.decode("utf-8", errors="replace").split("\n")
        n = len(lines) - (1 if lines and lines[-1] == "" else 0)
        ranges = session.covered_ranges(sess.calls, path, lines, gv.root)
        frac = session.covered_fraction(ranges, 1, max(1, n))
        if frac < 1.0:
            gaps = session.uncovered_ranges(ranges, 1, max(1, n))
            reasons.append(f"没有完整读到 {path}（覆盖 {frac:.1%}；没读到的行段："
                           + session.format_ranges(gaps) + "）")
    # 写边界：只允许写报告文件
    out_abs = os.path.realpath(gv.root / plan["out_rel"])
    for c in sess.calls:
        if c.tool in ("write", "edit"):
            if not c.path:
                reasons.append("写工具调用没有路径")
                continue
            real = os.path.realpath(c.path if os.path.isabs(c.path)
                                    else str(gv.root / c.path))
            if real != out_abs:
                reasons.append("写了报告以外的文件：" + str(c.path)[-100:])
    reasons += _forbidden(sess, plan, gv)
    return reasons


def _forbidden(sess: session.Session, plan: dict, gv: gitview.GitView) -> list[str]:
    """禁读集：别的报告、作者记录。自己的报告输出路径不算。"""
    hits: list[str] = []
    own = os.path.realpath(str(gv.root / plan["out_rel"]))
    ev_dir = os.path.join(config.EVIDENCE_DIR, "")
    for c in sess.calls:
        blob = " ".join(x for x in (c.path or "", c.command or "") if x)
        if not blob:
            continue
        # 放宽 grep -v / rg -g '!…' 这类排除写法：它们在「排除」证据目录
        for m in re.finditer(r"(?<![\w.-])(rewrite-notes/meta/wf5/\S*|/\S*reports/\S*)",
                             blob.replace("\\", "/")):
            tok = m.group(1).rstrip("'\",;:)]}")
            if not tok:
                continue
            real = os.path.realpath(tok if os.path.isabs(tok) else str(gv.root / tok))
            if real == own:
                continue
            if tok.startswith(ev_dir) or "/reports/" in tok or tok.startswith(ev_dir.rstrip("/")):
                if "grep -v" in (c.command or "") or "rg -g" in (c.command or ""):
                    continue
                hits.append("访问了禁读路径：" + tok[-90:])
        if c.tool in ("read", "grep", "glob") and c.path:
            real = os.path.realpath(c.path if os.path.isabs(c.path)
                                    else str(gv.root / c.path))
            if real != own and (real.startswith(os.path.realpath(config.EVIDENCE_DIR))
                                or "/reports/" in real):
                hits.append("读取了禁读文件：" + str(c.path)[-90:])
    return hits


def _semantics(plan: dict, rep: report.Report, gv: gitview.GitView,
               pre_state, units: dict[str, table.Unit]) -> list[str]:
    doc, key = plan["doc"], plan["unit"]
    unit = units[key]
    role = plan["role"]
    res = artifact.Resolver(gv, doc, unit, plan["head"], units)
    errs: list[str] = []
    pending_block = {(f.by, f.location) for f in pre_state.findings.values()
                     if f.level in report.BLOCKING and f.state in ("open", "fixed")}
    new_ids = {report.finding_id(doc, key, int(plan["round_id"][1:3]), role, f.claim)
               for f in rep.findings}
    new_block_locs = {(f.location) for f in rep.findings if f.level in report.BLOCKING}
    findings_out: list[dict] = []
    seam = unit.kind == "seam"

    def two_coords(text: str) -> bool:
        art_ids = {pid for _, _, pid in res.candidates()} if res else set()
        found = re.findall(r"(?:§|Ch)(\d+(?:\.\d+)?)", text)
        good = {f"§{x}" for x in found if f"§{x}" in art_ids}
        return len(good) >= 2

    for f in rep.findings:
        loc = res.resolve(f.location)
        if loc is None:
            errs.append(f"发现的位置 {f.location} 不是本单元或上游的真实位置")
            continue
        loc_unit, loc_art, loc_pos = loc
        bad = [c for c in f.basis if not artifact.resolve_cite(res, c)]
        if bad:
            errs.append(f"发现的引用无法解析（{f.location}）：{', '.join(bad)[:80]}")
        if seam and not two_coords(" ".join([f.claim, f.fix] + f.basis)):
            errs.append(f"接缝发现缺两个真实节坐标（§N.M / ChN.M）：{f.claim[:60]}")
        findings_out.append({"level": f.level, "location": loc_pos.id, "claim": f.claim,
                             "fix": f.fix, "basis": f.basis, "check": f.check})
    covered: set[str] = set()
    for v in rep.verdicts:
        loc = res.resolve(v.location)
        if loc is None:
            errs.append(f"verdict 的位置 {v.location} 不是本单元或上游的真实位置")
            continue
        loc_unit, loc_art, loc_pos = loc
        loc_id = loc_pos.id
        if loc_unit == unit.key:
            covered.add(loc_id)
        bad = [c for c in v.cites if not artifact.resolve_cite(res, c)]
        if bad:
            errs.append(f"verdict 的引用无法解析（{v.location}）：{', '.join(bad)[:80]}")
        if seam and v.verdict in ("OK", "OPEN") and not two_coords(" ".join(v.cites)):
            errs.append(f"接缝 verdict 的「依据」必须给两个真实节坐标：{v.location}")
        if v.verdict == "OK":
            if (role, loc_id) in pending_block:
                errs.append(f"{loc_id} 的 OK 不作数：你在该位置有未结的阻断 finding")
            continue
        if v.verdict == "OPEN":
            if not v.finding_id:
                if loc_id not in new_block_locs:
                    errs.append(f"{loc_id} 的 OPEN 没有对应的 finding（问题必须写成 finding 行）")
                continue
            f = pre_state.findings.get(v.finding_id)
            if f is None:
                if v.finding_id in new_ids:
                    continue          # 本轮刚报的 finding：位置用 OPEN 标出，正常
                errs.append(f"OPEN 引用的 {v.finding_id} 不存在")
            elif f.by != role:
                errs.append(f"OPEN 只能由提出者（{f.by}）做出")
            elif f.state == "closed":
                errs.append(f"{v.finding_id} 已经结清，不要再写 OPEN；新问题写新 finding")
            continue
        # RESOLVED
        f = pre_state.findings.get(v.finding_id)
        if f is None:
            errs.append(f"RESOLVED 引用的 {v.finding_id} 不存在")
            continue
        if f.by != role:
            errs.append(f"RESOLVED 只能由提出者（{f.by}）做出")
            continue
        if not f.blocking:
            errs.append(f"{v.finding_id} 是 P3，由 `P3:` 提交结清，不要写 RESOLVED")
            continue
        if not f.fix_commit:
            errs.append(f"{v.finding_id} 还没有 `Refs: {v.finding_id}` 的修复提交")
            continue
        if loc_id != f.location:
            errs.append(f"RESOLVED 的位置 {loc_id} 与 finding 的位置 {f.location} 不一致")
            continue
        if not artifact.quote_ok(loc_art, loc_pos, v.quote):
            errs.append(f"{v.finding_id} 的 RESOLVED 引文不在 {loc_id} 的当前文本里，"
                        "或不唯一（至少 8 个非空白字符）")
            continue
    if res.own is not None:
        missing = [p.id for p in res.own.positions if p.id not in covered]
        if missing:
            errs.append("缺 verdict 的位置：" + ", ".join(missing))
    mentioned = {v.finding_id for v in rep.verdicts if v.finding_id}
    skipped = [f.id for f in pre_state.findings.values()
               if f.by == role and f.state == "fixed" and f.id not in mentioned]
    if skipped:
        errs.append("已修复的 finding 缺处置行（RESOLVED 或 OPEN）：" + ", ".join(skipped))
    codeset = None
    if unit.kind == "design":
        from . import codeset as csm
        codeset = csm.code_set(gv, doc, unit)
    errs += must.contract_gaps(key, role, rep.notes, findings_out, units=units,
                               codeset=codeset, root=gv.root)
    return errs


# ---------------------------------------------------------------------------
# 报告出处：重放该会话的 Write/Edit，结果必须等于磁盘
# ---------------------------------------------------------------------------
def _norm_ws(text: str) -> str:
    return re.sub(r"[ \t\r\f\v]+", " ", text).strip()


def replay_ops(ops) -> str | None:
    writes = [i for i, c in enumerate(ops) if c.tool == "write"]
    if not writes:
        return None
    start = writes[-1]
    cur = ops[start].content or ""
    rest = [c for c in ops[start + 1:]
            if c.tool == "edit" and c.status in (None, "completed")]
    budget = [20000]

    def go(text: str, rem: list):
        if not rem:
            return text
        if budget[0] <= 0:
            return None
        for k, c in enumerate(rem):
            if not c.old or c.old not in text:
                continue
            budget[0] -= 1
            got = go(text.replace(c.old, c.content or "", -1 if c.replace_all else 1),
                     rem[:k] + rem[k + 1:])
            if got is not None:
                return got
        return None

    return go(cur, rest)


def report_from_session(sess: session.Session, report_bytes: bytes, out_rel: str,
                        root) -> tuple[bool, str]:
    text = report_bytes.decode("utf-8", errors="replace")
    ops = sess.report_ops(str(Path(out_rel)), root=root)
    final = replay_ops(ops)
    if final is not None and _norm_ws(final) == _norm_ws(text):
        return True, ""
    own_lines: set[str] = set()
    kept: set[str] = set()
    for c in sess.calls:
        src = c.content if c.tool in ("write", "edit") else (
            c.command if c.tool == "bash" else None)
        if not src:
            continue
        ls = {x.strip() for x in src.splitlines() if x.strip()}
        own_lines |= ls
        if c.tool in ("write", "edit"):
            kept |= ls
    lines = [ln.strip() for ln in text.splitlines()
             if ln.strip() and ln.strip() not in ("## Findings", "## Verdicts", "## Probes")]
    if not lines:
        return False, "报告是空的"
    for ln in lines:
        if ln not in own_lines:
            return False, "报告有内容行不出自该会话（磁盘上的报告有会话之外的改动）"
    for c in sess.calls:
        if c.tool == "edit" and c.old:
            for ln in c.old.splitlines():
                ln = ln.strip()
                if len(ln) >= 12 and ln in lines and ln not in kept:
                    return False, "报告里出现了该会话用 Edit 删掉的行（磁盘上的报告有会话之外的改动）"
    return True, ""


def write_header(plan: dict, body: str) -> str:
    header = {
        "commit": plan["head"],
        "unit": plan["unit"],
        "role": plan["role"],
        "round": "r%02d" % int(plan["round_id"][1:3]),
        "dispatch": plan["dispatch"],
        "rules": plan["rules"],
        "upstream": plan["upstream"],
        "reads": plan.get("reads") or {},
        "body_sha": hashlib.sha256(body.encode("utf-8")).hexdigest(),
    }
    return report.render_header(header) + body
