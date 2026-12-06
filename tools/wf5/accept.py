"""accept — 一份报告能不能当证据：六件事全过，才写头部、入库。

六件事（与 prompt/WORKFLOW-V5-PLAN.md §2.2 一一对应）：
  1. 会话由引擎创建：会话号等于派发号；首条 user 消息与引子逐字一致；
     首条之后的消息只能是引擎发出的纠错消息。
  2. 每条有实际用量的回复，模型就是本轮派发指定的那个（逐条读，不采信会话行）。
  3. 必读文件按行计 100% 读到，且读到的内容等于本轮 plan 记下的哈希。
  4. 报告由该会话的 Write/Edit 写成：按时间重放，结果必须等于磁盘内容（没有兜底）。
  5. 没有读禁读集（别的报告、作者记录、历史元数据）；没有写报告路径以外的文件（含 shell 写）。
  6. 格式通过；每条位置有 verdict；引文、引用、发现行、MUST 探针都成立。

plan 是这一轮的事实：它必须与报告头、报告路径、轮次号一致；入库后按「只读」核对。
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path

from . import artifact, config, gitview, must, report, session, table

_SHA40 = re.compile(r"[0-9a-f]{40}")
_WRITE_REDIR = re.compile(
    r"(?:^|[\s;|&(]|\d|&)>{1,2}\s*(\"[^\"]*\"|'[^']*'|[^\s;|&)]+)")
_WRITE_TEE = re.compile(r"\btee\s+(?:-a\s+)?(\"[^\"]*\"|'[^']*'|[^\s;|&)]+)")
_WRITE_SHELL = re.compile(
    r"\bsed\s+-i\b|\b(?:cp|mv|install|truncate|dd|touch|ln|chmod|wget|rm|rmdir)\b|"
    r"\bperl\b[^|;&]*\s-[A-Za-z]*i(?:\s|$|\.)|\bgit\s+(?:checkout|restore|reset|clean)\b|"
    r"\bcurl\b[^|;&]*-o\b|\bfind\b[^|;&]*-delete\b|"
    r"\bpython[0-9.]*\b[^|;&]*(?:open\s*\([^)]*['\"][wa]|\bwrite_text\b|"
    r"\bwrite_bytes\b|\bos\.(?:open|remove|rename|link|symlink|makedirs|mkdir|"
    r"unlink|replace)\b|\bshutil\.|\bsubprocess\.)|"
    # `python -c "import os; ..."`：分号会让上面的 [^|;&]* 提前停下；整句再扫一遍写动作。
    r"\bpython[0-9.]*\b[^\n]*(?:open\s*\([^)]*['\"][wa]|\bwrite_text\b|\bwrite_bytes\b|"
    r"\bos\.(?:open|remove|rename|link|symlink|makedirs|mkdir|unlink|replace)\b|"
    r"\bshutil\.|\bsubprocess\.)|\bopen\s*\([^)]*['\"][wa]b?['\"]")


def check(plan: dict, text: str, sess: session.Session, gv: gitview.GitView,
          pre_state, units: dict[str, table.Unit]) -> list[str]:
    """完整接受检查：出处 + 内容 + 语义。返回不接受的理由；空表 = 接受。"""
    reasons, _reads = _basic(plan, sess, gv, units, allow_temp_missing=False)
    if not report.has_end_marker(text):
        reasons.append(f"报告最后一行不是 {report.END_MARKER}：子代理没写完（或漏了结束标记）")
    rep, errs = report.parse_body(text)
    reasons += errs
    ok, why = report_from_session(sess, text.encode("utf-8"), plan["out_rel"], gv.root)
    if not ok:
        reasons.append(why)
    reasons += _semantics(plan, rep, gv, pre_state, units)
    return reasons


def check_provenance(plan: dict, text: str, sess: session.Session,
                     gv: gitview.GitView, units: dict[str, table.Unit]) -> list[str]:
    """只核出处（done / audit 用）：会话、模型、读回执、写边界、报告由该会话写成。

    tmp 下的提示与切片不入库：它们在本轮之后可能被清掉，核不到就跳过（并记一条说明），
    不把「干净克隆里没有 tmp」当成伪造。
    """
    reasons, _reads = _basic(plan, sess, gv, units, allow_temp_missing=True)
    ok, why = report_from_session(sess, text.encode("utf-8"), plan["out_rel"], gv.root)
    if not ok:
        reasons.append(why)
    return reasons


def receipts(plan: dict, sess: session.Session, gv: gitview.GitView,
             units: dict[str, table.Unit]) -> dict[str, float]:
    """这一轮的读回执覆盖率（写进报告头，供长期复核）。"""
    _reasons, reads = _basic(plan, sess, gv, units, allow_temp_missing=True)
    return reads


def _norm_path(t: str) -> str:
    t = (t or "").replace("\\", "/")
    t = re.sub(r"/{2,}", "/", t)
    t = re.sub(r"(?:^|/)\./", "/", t)
    parts: list[str] = []
    for seg in t.split("/"):
        if seg == "..":
            if parts:
                parts.pop()
        elif seg not in ("", "."):
            parts.append(seg)
    return "/".join(parts)


def _expected_reads(plan: dict, role: str, unit: table.Unit,
                    units: dict[str, table.Unit], gv: gitview.GitView) -> list[str]:
    """引擎重新派生这一轮的必读集（不信任 plan 自报）。

    必读集必须与 `prompt.build_read_paths` 同构：任务说明、职责 brief、L0 与单元规则、
    被审内容（doc/seam 是本章切片的精确路径）、上游产物（同样是切片）、单元追加材料、
    design-review 的代码集。切片路径按内容哈希精确派生；不能用 basename 前缀冒充
    （第 3 轮 P1：假 tmp 切片名绕过必读集）。
    """
    out: list[str] = []
    prompt_rel = str(plan.get("prompt_rel") or "")
    if prompt_rel:
        out.append(prompt_rel)
    head = plan.get("head", "")
    doc = plan.get("doc", "")
    rdir = str(Path(prompt_rel).parent) if prompt_rel else ""

    role_obj = next((r for r in unit.roles if r.name == role), None)
    for rel in ([role_obj.brief] if role_obj is not None else []):
        if gv.show(head, rel) is not None or (gv.root / rel).is_file():
            out.append(rel)
    for rel in list(config.COMMON_RULES) + list(config.UNIT_RULES.get(unit.kind, ())):
        # 与 prompt.build_read_paths 同构：文件不存在（旧夹具/裁剪树）时不要求读。
        if gv.show(head, rel) is not None or (gv.root / rel).is_file():
            out.append(rel)

    if unit.kind in ("doc", "seam") and unit.chapters:
        art = artifact.at(gv, doc, unit, head) if head else None
        if art is not None and rdir:
            text = artifact.chapter_slice(unit, art.text)
            h = hashlib.sha256(text.encode("utf-8")).hexdigest()[:8]
            out.append(f"{rdir}/artifact/{unit.key}-{h}.md")
    else:
        out.append(unit.path)

    for ik in unit.inputs:
        iu = units.get(ik)
        if iu is None:
            continue
        if iu.kind in ("doc", "seam") and iu.chapters:
            iart = artifact.at(gv, doc, iu, head) if head else None
            if iart is not None and rdir:
                text = artifact.chapter_slice(iu, iart.text)
                h = hashlib.sha256(text.encode("utf-8")).hexdigest()[:8]
                out.append(f"{rdir}/inputs/{ik}-{h}.md")
            else:
                out.append(iu.path)
        else:
            out.append(iu.path)

    for x in unit.extra_reads:
        if gv.show(head, x) is not None or (gv.root / x).is_file():
            out.append(x)
    if unit.kind == "design":
        from . import codeset
        out += codeset.code_set(gv, doc, unit)
    return list(dict.fromkeys(out))


def _read_covered(path: str, unit: table.Unit, reads: dict[str, str]) -> bool:
    """必读的一个文件是否被读回执精确覆盖。

    doc/seam 的章切片与上游切片在 plan 的 read_shas 里是精确路径；不再接受
    「本单元名前缀的任意 tmp 文件」这种兜底（第 3 轮 P1）。
    """
    return path in reads


def _plan_gaps(plan: dict) -> list[str]:
    """plan 自身的形状与它和报告路径/轮次的绑定。"""
    errs: list[str] = []
    for k in ("doc", "unit", "role", "round_id", "dispatch", "head", "rules",
              "upstream", "out_rel", "prompt_rel", "model", "bootstrap", "read_shas"):
        if k not in plan or plan[k] in (None, ""):
            errs.append(f"plan 缺 {k}")
    if errs:
        return errs
    m = re.fullmatch(r"r(\d{2})-.+", str(plan["round_id"]))
    if not m:
        return ["plan 的 round_id 形状不对（应 rNN-…）"]
    if not _SHA40.fullmatch(str(plan["head"])):
        errs.append("plan 的 head 不是 40 位 sha")
    n = int(m.group(1))
    want = config.report_path(plan["doc"], plan["unit"], n, plan["role"])
    if plan["out_rel"] != want:
        errs.append(f"plan 的 out_rel 不是本轮的正式报告路径（应为 {want}）")
    if not plan.get("read_shas"):
        errs.append("plan 的 read_shas 为空")
    return errs


def _test_audit_shell_ok(cmd: str, root) -> bool:
    """test-audit 的变异副本只能写 tmp/；实现文件本身只读。"""
    import shlex
    tmp_root = os.path.realpath(os.path.join(str(root), "tmp"))
    if "tmp/" not in cmd:
        return False
    try:
        toks = shlex.split(cmd)
    except ValueError:
        return False

    def under(p: str) -> bool:
        real = os.path.realpath(p if os.path.isabs(p)
                                else os.path.join(str(root), p))
        return real == tmp_root or real.startswith(tmp_root + os.sep)

    for i, t in enumerate(toks):
        rest = toks[i + 1:]
        if t in ("cp", "install"):
            args = [a for a in rest if not a.startswith("-")]
            if not args or not under(args[-1]):
                return False
        elif t == "mv":
            args = [a for a in rest if not a.startswith("-")]
            if len(args) < 2 or not all(under(a) for a in args[:2]):
                return False
        elif t in ("sed", "perl"):
            has_i = any(a.startswith("-i") or
                        (a.startswith("-") and "i" in a[1:]) for a in rest)
            if has_i:
                files = [a for a in rest if not a.startswith("-")
                         and not a.startswith(("s/", "s#", "'s/"))]
                if not files or not under(files[-1]):
                    return False
        elif t in ("touch", "rm", "rmdir", "mkdir", "chmod", "ln", "truncate", "dd"):
            args = [a for a in rest if not a.startswith("-")]
            if not args or not all(under(a) for a in args):
                return False
        elif t in ("git",):
            return False
        elif t.startswith("python"):
            code = " ".join(rest)
            if ("write_text" in code or "write_bytes" in code or "open(" in code) and "tmp/" not in code:
                return False
            if any(f"'{x}/" in code or f'"{x}/' in code
                   for x in ("os", "rewrite-notes", "prompt", "tools", "minix3")):
                if "tmp/" not in code:
                    return False
    return True


def _basic(plan: dict, sess: session.Session, gv: gitview.GitView,
           units: dict[str, table.Unit], allow_temp_missing: bool
           ) -> tuple[list[str], dict[str, float]]:
    """出处检查：会话、首条消息、模型、读回执、写边界、禁读。"""
    reasons: list[str] = list(_plan_gaps(plan))
    reads: dict[str, float] = {}
    unit = units.get(plan.get("unit", ""))
    if unit is not None:
        missing = [p for p in _expected_reads(plan, plan.get("role", ""), unit, units, gv)
                   if not _read_covered(p, unit, plan.get("read_shas") or {})]
        if missing:
            reasons.append("必读集缺了引擎要求的文件：" + ", ".join(missing[:8]))
    else:
        reasons.append("plan 的单元不在单元表里")
    if sess is None:
        return reasons + ["会话库里查无该会话"], reads
    if sess.id != plan.get("dispatch"):
        reasons.append("会话号与引擎派发的号不一致")
    # 不要求有 parent_id：`opencode run` 起的会话是顶层会话（探针实测 parent_id 为空）。
    if sess.started_ms and plan.get("created_ms") and sess.started_ms < plan["created_ms"] - 5000:
        reasons.append("会话早于本轮派发")
    first = session.strip_injected_prefix(sess)
    if first != str(plan.get("bootstrap", "")).strip():
        reasons.append("首条 user 消息与引擎发出的引子不一致")
    allowed = [c.strip() for c in plan.get("corrections") or []]
    later = [m.strip() for m in sess.later_user_messages]
    if later != allowed:
        reasons.append(f"首条之后有 {len(later)} 条非引擎消息（当前允许 {len(allowed)} 条纠错）")
    want_model = str(plan.get("model") or "").split("#", 1)[0].strip()
    bad_models = []
    for m in session.message_models(sess.id):
        if not (m["tokens_in"] or m["tokens_out"]):
            continue
        got = str(m["model"] or "").split("#", 1)[0]
        if not want_model or got != want_model:
            bad_models.append(m["model"] or "(空)")
    if bad_models:
        reasons.append("模型与本轮指定不一致：回复用了 "
                       + ", ".join(sorted(set(bad_models)))
                       + f"；本轮指定 {want_model or '(未记录)'}")
    # 读回执：按行覆盖 100%，内容等于 plan 记下的内容（优先用本轮 commit 里的 blob）。
    temp_prefix = config.RUNS_DIR.rstrip("/") + "/"
    for path, want in (plan.get("read_shas") or {}).items():
        fp = gv.root / path
        data = fp.read_bytes() if fp.is_file() else b""
        cur_ok = bool(want) and hashlib.sha256(data).hexdigest() == want
        if not cur_ok:
            blob = gv.show(plan.get("head", ""), path) if plan.get("head") else None
            if blob is not None and hashlib.sha256(blob.encode("utf-8")).hexdigest() == want:
                data = blob.encode("utf-8")
                cur_ok = True
        if not cur_ok:
            if not fp.is_file():
                if allow_temp_missing and path.startswith(temp_prefix):
                    continue                      # 运行目录不入库：跳过，不做伪造处理
                reasons.append(f"必读文件不存在：{path}")
            else:
                reasons.append(f"{path} 在本轮开始后变了（内容与 plan 不符）")
            continue
        lines = data.decode("utf-8", errors="replace").split("\n")
        n = len(lines) - (1 if lines and lines[-1] == "" else 0)
        ranges = session.covered_ranges(sess.calls, path, lines, gv.root)
        frac = session.covered_fraction(ranges, 1, max(1, n))
        reads[path] = round(frac, 3)
        if frac < 1.0:
            gaps = session.uncovered_ranges(ranges, 1, max(1, n))
            reasons.append(f"没有完整读到 {path}（覆盖 {frac:.1%}；没读到的行段："
                           + session.format_ranges(gaps) + "）")
    # 写边界：Write/Edit 只能写报告；shell 里出现写文件动作一律拒收
    out_abs = os.path.realpath(gv.root / plan.get("out_rel", ""))
    test_audit = plan.get("role") == "test-audit"
    tmp_root = os.path.realpath(gv.root / "tmp") + os.sep
    for c in sess.calls:
        if c.tool in ("write", "edit"):
            if not c.path:
                reasons.append("写工具调用没有路径")
                continue
            real = os.path.realpath(c.path if os.path.isabs(c.path)
                                    else str(gv.root / c.path))
            if real != out_abs and not (test_audit and real.startswith(tmp_root)):
                reasons.append("写了报告以外的文件：" + str(c.path)[-100:])
        elif c.tool == "bash" and c.command:
            cmd = c.command
            targets = [t.strip().strip("'\"") for t in _WRITE_REDIR.findall(cmd)]
            targets += [t.strip().strip("'\"") for t in _WRITE_TEE.findall(cmd)]
            bad = [t for t in targets
                   if t not in ("/dev/null", "/dev/stderr", "/dev/stdout", "&1", "&2")]
            if bad or _WRITE_SHELL.search(cmd):
                if test_audit and _test_audit_shell_ok(cmd, gv.root):
                    continue
                reasons.append("shell 里出现写文件动作：" + cmd[:100])
    reasons += _forbidden(sess, plan, gv)
    return reasons, reads


def _strip_exclusions(cmd: str) -> str:
    """去掉属于「排除写法」的参数（`grep -v X`、`rg -g '!X'`），其余照常扫描。"""
    cmd = re.sub(r"\bgrep\b[^|;&]*?\s-[a-zA-Z]*v[a-zA-Z]*\s+(\"[^\"]*\"|'[^']*'|\S+)", " ", cmd)
    cmd = re.sub(r"\brg\b[^|;&]*?-g\s+(\"[^\"]*\"|'[^']*'|\S+)", " ", cmd)
    return cmd


def _forbidden(sess: session.Session, plan: dict, gv: gitview.GitView) -> list[str]:
    """禁读集：别的报告、作者记录、旧账本、历史元数据。自己的报告输出路径不算。"""
    hits: list[str] = []
    own = os.path.realpath(str(gv.root / plan.get("out_rel", "")))
    own_rel = str(plan.get("out_rel") or "")
    abs_patterns = [os.path.realpath(gv.root / p) for p in config.FORBIDDEN_PATTERNS
                    if not p.startswith("/")]
    rel_patterns = list(config.FORBIDDEN_PATTERNS)

    def _blocked(real: str) -> bool:
        if real == own:
            return False
        if "/reports/" in real:
            return True
        return any(real == f or real.startswith(f.rstrip("/") + "/") for f in abs_patterns)

    for c in sess.calls:
        if c.tool in ("read", "grep", "glob") and c.path:
            real = os.path.realpath(c.path if os.path.isabs(c.path)
                                    else str(gv.root / c.path))
            if _blocked(real):
                hits.append("读取了禁读文件：" + str(c.path)[-90:])
        pattern = (c.pattern or "") if c.tool in ("grep", "glob") else ""
        if pattern:
            norm = _norm_path(pattern)
            if any(p.rstrip("/") in norm for p in rel_patterns):
                hits.append("grep/glob 的模式里带了禁读路径：" + pattern[:80])
        if c.tool == "bash" and c.command:
            cmd = _strip_exclusions(c.command)
            norm = _norm_path(cmd)
            for p in rel_patterns:
                if p.rstrip("/") not in norm:
                    continue
                if own_rel and own_rel in norm and p.rstrip("/") == config.EVIDENCE_DIR:
                    continue
                hits.append("访问了禁读路径：" + cmd[:100])
                break
            if "cd " in cmd and any(x in norm for x in
                                   ("meta/wf", "meta/review", "meta/coordination",
                                    "meta/db", "reports")):
                hits.append("cd 到禁读目录附近：" + cmd[:100])
    return hits

def _semantics(plan: dict, rep: report.Report, gv: gitview.GitView,
               pre_state, units: dict[str, table.Unit]) -> list[str]:
    doc, key = plan["doc"], plan["unit"]
    unit = units[key]
    role = plan["role"]
    res = artifact.Resolver(gv, doc, unit, plan["head"], units)
    errs: list[str] = []

    def canon_of(loc) -> str:
        return loc[2].id if loc[0] == unit.key else f"{loc[0]}:{loc[2].id}"

    pending_block = {(f.by, f.location) for f in pre_state.findings.values()
                     if f.level in report.BLOCKING and f.state in ("open", "fixed")}
    new_ids = {report.finding_id(doc, key, int(plan["round_id"][1:3]), role, f.location,
                                 f.claim, f.level) for f in rep.findings}
    new_block_canon: set[str] = set()
    for f in rep.findings:
        if f.level not in report.BLOCKING:
            continue
        loc = res.resolve(f.location)
        if loc is not None:
            new_block_canon.add(canon_of(loc))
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
        bad = [c for c in f.basis if not artifact.resolve_cite(res, c)]
        if bad:
            errs.append(f"发现的引用无法解析（{f.location}）：{', '.join(bad)[:80]}")
        if seam and not two_coords(" ".join([f.claim, f.fix] + f.basis)):
            errs.append(f"接缝发现缺两个真实节坐标（§N.M / ChN.M）：{f.claim[:60]}")
        findings_out.append({"level": f.level, "location": canon_of(loc), "claim": f.claim,
                             "fix": f.fix, "basis": f.basis, "check": f.check})
    covered: set[str] = set()
    for v in rep.verdicts:
        loc = res.resolve(v.location)
        if loc is None:
            errs.append(f"verdict 的位置 {v.location} 不是本单元或上游的真实位置")
            continue
        canon = canon_of(loc)
        if loc[0] == unit.key:
            covered.add(loc[2].id)
        bad = [c for c in v.cites if not artifact.resolve_cite(res, c)]
        if bad:
            errs.append(f"verdict 的引用无法解析（{v.location}）：{', '.join(bad)[:80]}")
        if seam and v.verdict in ("OK", "OPEN") and not two_coords(" ".join(v.cites)):
            errs.append(f"接缝 verdict 的「依据」必须给两个真实节坐标：{v.location}")
        if v.verdict == "OK":
            if unit.inputs and not v.cites:
                errs.append(f"{canon} 的 OK 没有写它对照了哪些上游条目")
            if (role, canon) in pending_block:
                errs.append(f"{canon} 的 OK 不作数：你在该位置有未结的阻断 finding")
            continue
        if v.verdict == "OPEN":
            if not v.finding_id:
                if canon in new_block_canon:
                    continue
                cands = [f for f in pre_state.findings.values()
                         if f.by == role and f.location == canon and f.blocking
                         and f.state in ("open", "fixed")]
                if len(cands) == 1:
                    continue          # 唯一一条未结阻断项：裸 OPEN 视为对它维持
                errs.append(f"{canon} 的 OPEN 没有对应的 finding（问题必须写成 finding 行）")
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
            errs.append(f"{v.finding_id} 还没有真正改动该位置的 `Refs: {v.finding_id}` 提交")
            continue
        if canon != f.location:
            errs.append(f"RESOLVED 的位置 {canon} 与 finding 的位置 {f.location} 不一致")
            continue
        if not artifact.quote_ok(loc[1], loc[2], v.quote):
            errs.append(f"{v.finding_id} 的 RESOLVED 引文不在 {canon} 的当前文本里，"
                        "或不唯一（至少 8 个非空白字符）")
            continue
        from . import status as status_mod
        qn, why_q = status_mod.quote_new(gv, doc, unit, f.location,
                                         f.last_open_commit, plan["head"], v.quote, units)
        if not qn:
            errs.append(f"{v.finding_id} 的 RESOLVED 不算数：{why_q}")
            continue
    # 报了阻断级 finding 的位置，同一份报告里必须有 OPEN 行（旧引擎的质量判据）
    opened_locs: set[str] = set()
    for v in rep.verdicts:
        if v.verdict != "OPEN":
            continue
        loc = res.resolve(v.location)
        if loc is not None:
            opened_locs.add(canon_of(loc))
    missing_open = [canon for canon in new_block_canon if canon not in opened_locs]
    if missing_open:
        errs.append("这些位置有阻断级 finding 却没有 OPEN 行：" + ", ".join(sorted(missing_open)))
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
# 报告出处：重放该会话的 Write/Edit，结果必须等于磁盘（没有兜底）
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
    if final is None:
        return False, ("报告不是用 Write/Edit 写出来的（没有 Write 记录）："
                       "不接受 shell 或外部改写")
    if _norm_ws(final) != _norm_ws(text):
        return False, "报告内容与该会话的 Write/Edit 结果不一致（磁盘上的报告有会话之外的改动）"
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
