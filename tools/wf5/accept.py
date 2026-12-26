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

from . import (artifact, codeset, config, gitview, must, positions, prompt,
               report, sandbox, session, shellparse, table)

_SHA40 = re.compile(r"[0-9a-f]{40}")
MISSING_VERDICTS_MARK = "缺 verdict 的位置"
# 事实锚点的可见形式 `[symbol](path)`：范围校验只看链接目标与可见符号名。
_ANCHOR_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")

# 工具面白名单：只有这几种工具的动作能被机械核对。其余工具（`execute`/Code Mode、
# `subagent`、`other`）是未经检查的读写通道——`execute` 可以调 `automation.create`
# 在轮次之后跑命令，`subagent` 起的子会话有完整 shell（实测会话库里有这两种记录）。
# 认不出的工具一律拒收：宁可整轮失败，也不能留一条看不见的路。
KNOWN_TOOLS = {"read", "grep", "glob", "write", "edit", "bash",
               # 会话内待办列表：没有文件/命令通道，不改变工作区。
               "note"}
def check(plan: dict, text: str, sess: session.Session, gv: gitview.GitView,
          pre_state, units: dict[str, table.Unit]) -> list[str]:
    """完整接受检查：出处 + 内容 + 语义。返回不接受的理由；空表 = 接受。"""
    reasons, _reads = _basic(plan, sess, gv, units, allow_temp_missing=False)
    if not report.has_end_marker(text):
        reasons.append(f"报告最后一行不是 {report.END_MARKER}：子代理没写完（或漏了结束标记）")
    rep, errs = report.parse_body(text)
    reasons += errs
    reasons += _risk_coverage_gaps(plan, rep, gv, units)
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


def _expected_reads(plan: dict, unit: table.Unit, role: str,
                    units: dict[str, table.Unit], gv: gitview.GitView) -> list[str]:
    """引擎重新派生必读集（不信任 plan 自报）；与 `prompt.read_plan` 同一份派生。"""
    prompt_rel = str(plan.get("prompt_rel") or "")
    if not prompt_rel:
        return []
    rdir = str(Path(prompt_rel).parent)
    role_obj = next((r for r in unit.roles if r.name == role), None)
    brief = role_obj.brief if role_obj is not None else ""
    paths = [p for p, _l, _t in prompt.read_plan(
        plan.get("doc", ""), unit, brief, gv, plan.get("head", ""), rdir, units)]
    out = [x for x in paths if x]
    if unit.kind == "design":
        out += codeset.code_set(gv, plan.get("doc", ""), unit, plan.get("head", "HEAD"))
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
    m = re.fullmatch(r"r(\d{2,3})-.+", str(plan["round_id"]))
    if not m:
        return ["plan 的 round_id 形状不对（应 rNN-…）"]
    if not _SHA40.fullmatch(str(plan["head"])):
        errs.append("plan 的 head 不是 40 位 sha")
    n = int(m.group(1))
    # 新记录写收货路径；旧记录（历史证据）写证据路径。两种都指向同一份报告。
    want = {config.intake_path(plan["doc"], plan["unit"], n, plan["role"]),
            config.report_path(plan["doc"], plan["unit"], n, plan["role"])}
    if plan["out_rel"] not in want:
        errs.append("plan 的 out_rel 不是本轮的报告路径（收货路径或证据路径）")
    if not plan.get("read_shas"):
        errs.append("plan 的 read_shas 为空")
    return errs


def _basic(plan: dict, sess: session.Session, gv: gitview.GitView,
           units: dict[str, table.Unit], allow_temp_missing: bool
           ) -> tuple[list[str], dict[str, float]]:
    """出处检查：会话、首条消息、模型、读回执、写边界、禁读。"""
    reasons: list[str] = list(_plan_gaps(plan))
    reads: dict[str, float] = {}
    unit = units.get(plan.get("unit", ""))
    if unit is not None:
        missing = [p for p in _expected_reads(plan, unit, plan.get("role", ""), units, gv)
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
    want = str(plan.get("model") or "").strip()
    want_model, _, want_variant = want.partition("#")
    want_model = want_model.strip()
    bad_models = []
    bad_variants = []
    replies = 0
    for m in session.message_models(sess.id):
        # 每条 assistant 回复都要核模型。旧实现跳过「没有 token 用量」的回复，
        # 于是插一条 model=evil/model、tokens=0 的回复就能绕过模型核验（实测 0 报错）。
        if not str(m.get("model") or "").strip():
            continue
        replies += 1
        got = str(m["model"] or "").split("#", 1)[0]
        if not want_model or got != want_model:
            bad_models.append(m["model"] or "(空)")
            continue
        # 指定了思考深度就核对；没指定不核对（各模型默认档不同）。
        if want_variant and str(m.get("variant") or "") != want_variant:
            bad_variants.append(str(m.get("variant") or "(空)"))
    if replies == 0:
        # 一条带模型名的 assistant 回复都没有：无法证明这一轮真的跑过模型。
        reasons.append("会话里没有可核对的模型回复（无法确认这一轮真跑过）")
    if bad_models:
        reasons.append("模型与本轮指定不一致：回复用了 "
                       + ", ".join(sorted(set(bad_models)))
                       + f"；本轮指定 {want_model or '(未记录)'}")
    if bad_variants:
        reasons.append("思考深度与本轮指定不一致：回复的 variant 是 "
                       + ", ".join(sorted(set(bad_variants)))
                       + f"；本轮指定 {want_variant}")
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
    # 写边界：Write/Edit 只能写报告；shell 里出现写文件动作一律拒收。
    # 判定走 shellparse（结构化命令位 + 重定向 + 命令替换），不认得的程序按「会写」
    # 处理（fail-closed）。沙箱已经把仓库挂成只读，这里是第二道：它抓的是「报告以外
    # 的写入意图」，沙箱抓的是「真的写进去了」。
    out_abs = os.path.realpath(gv.root / plan.get("out_rel", ""))
    test_audit = plan.get("role") == "test-audit"
    tmp_root = os.path.realpath(gv.root / "tmp") + os.sep
    # 「能落地」与沙箱共用一份派生：派发给它绑 --bind，这里按同一份清单判越界。
    # 判据：写目标落在允许区（本报告 + 本轮运行目录）→ 放过；落在可写但不属于
    # 本角色的区（他人报告、opencode 会话库）→ 拒；别处根本写不进去（EROFS）→
    # 静态层不重复拒，沙箱已经挡住了。
    run_dir = plan.get("run_dir") or ""
    landable = sandbox.writable_areas(
        root=gv.root,
        out_dir=Path(run_dir) if run_dir else None,
        run_dir=Path(run_dir) if run_dir else None,
        role=plan.get("role", ""),
    ) + sandbox.session_writable_dirs()
    allowed = [Path(out_abs)] + ([Path(run_dir)] if run_dir else [])
    for c in sess.calls:
        # 未执行的调用（opencode status=error）没有产生任何读写：D01 code r16
        # 的 deepseek 把 write 的 path 写成 password，工具直接报错，旧实现却
        # 按 tool=other 把整轮判成「未核对的读写通道」。真正执行的调用仍逐条
        # 按 tool 名检查，安全边界不变。
        if c.status == "error":
            continue
        if c.tool in ("write", "edit"):
            if not c.path:
                reasons.append("写工具调用没有路径")
                continue
            real = os.path.realpath(c.path if os.path.isabs(c.path)
                                    else str(gv.root / c.path))
            if (not any(real == str(a) or real.startswith(str(a) + os.sep)
                        for a in allowed)
                    and not (test_audit and real.startswith(tmp_root))):
                reasons.append("写了报告以外的文件：" + str(c.path)[-100:])
        elif c.tool == "bash" and c.command:
            bad, why = _shell_write_violation(c.command, gv.root, test_audit,
                                              c.workdir, landable, allowed)
            if bad:
                reasons.append("shell 里出现写文件动作：" + (why or c.command)[:140])
        elif c.tool not in KNOWN_TOOLS:
            # 未知工具（execute / subagent / other）：写读边界完全不适用，只能拒。
            reasons.append(f"用了无法核对动作的工具（{c.tool}）：只接受 "
                           + "、".join(sorted(KNOWN_TOOLS)))
    reasons += _forbidden(sess, plan, gv)
    return reasons, reads


def _relative_lands_in_tmp(cmd: str, root, workdir: str | None) -> bool:
    """`../x`、`$PWD/../x` 这类相对写法是否全部落在 tmp/ 下。

    基准是 opencode 给的 `workdir`（没有就取仓库根，两个都认）。判据是词法展开：
    每个含 `../` 的词换成绝对路径后必须在 tmp/ 之下；只要有一个不在（或一个都
    没有）就返回 False，落回 fail-closed 的「可能写到 tmp 之外」。
    """
    tmp_root = os.path.realpath(os.path.join(str(root), "tmp")) + os.sep
    base = os.path.realpath(str(workdir or root))
    saw = False
    for tok in cmd.replace('"', " ").replace("'", " ").split():
        if "../" not in tok:
            continue
        saw = True
        word = tok.replace("${PWD}", base).replace("$PWD", base)
        if os.path.isabs(word):
            real = os.path.normpath(word)
        else:
            real = os.path.normpath(os.path.join(base, word))
        if not (real == tmp_root.rstrip("/") or real.startswith(tmp_root)):
            return False
    return saw


def _under_dirs(target: str, base: str, dirs: list[Path]) -> bool:
    """写目标是否落在给定目录里。相对路径按调用时的 cwd 展开；含变量算不出，返回 False。"""
    if "$" in target:
        return False
    real = os.path.realpath(shellparse.resolve_target(str(target), base))
    for d in dirs:
        dr = os.path.realpath(str(d))
        if real == dr or real.startswith(dr + os.sep):
            return True
    return False


def _local_var_paths(cmd: str) -> dict[str, str]:
    """收集同一段 shell 里 `X=…`/`declare X=…`/`X+=…` 的赋值（只取字面量右值）。

    评审者常写 `D=<运行目录>; … > $D/a.txt`：目标里带变量，静态层算不出落点。
    这里只认**同一段命令里出现过字面量赋值**的变量，把 `$D`/`${D}` 代换成右值后
    再按可落地集合判。右值本身带变量（`D=$RUN/x`）就不认，仍按 fail-closed。
    """
    out: dict[str, str] = {}
    assign = re.compile(
        r"(?:^|[;&|\n(])\s*(?:declare(?:\s+-\w+)*|local|export|readonly|typeset)?\s*"
        r"([A-Za-z_][A-Za-z0-9_]*)=(\"[^\"]*\"|'[^']*'|[^\s;&|()<>]+)")
    for m in assign.finditer(cmd):
        name, val = m.group(1), m.group(2)
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
            val = val[1:-1]
        if "$" in val or "`" in val:
            continue                       # 右值也是变量：算不出，不认
        out[name] = val
    return out


def _expand_local_vars(target: str, table: dict[str, str]) -> str:
    """把已收集到的局部变量代换进目标；仍有未代换的变量则原样返回。"""
    if not table:
        return target

    def repl(m: re.Match[str]) -> str:
        name = m.group(1) or m.group(2)
        return table.get(name, m.group(0))

    return re.sub(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}|\$([A-Za-z_][A-Za-z0-9_]*)", repl, target)


def _shell_write_violation(cmd: str, root, test_audit: bool,
                           workdir: str | None = None,
                           landable: list[Path] | None = None,
                           allowed: list[Path] | None = None) -> tuple[bool, str]:
    """这条 shell 是不是写了「能落地且不该写」的地方。返回 (违规, 理由)。

    沙箱才是真边界：`--ro-bind / /` 下只有 `landable` 里的目录可写。因此静态层的
    判据是「能不能落地」而不是「像不像写」——
      · 落在 `allowed`（本报告 + 本轮运行目录）→ 放过；
      · 落在可写区但不是本角色的（他人报告、opencode 会话库）→ 拒；
      · 落在别处（例如 `/tmp/x`、仓库源码）→ 写本来就 EROFS，放过，沙箱已经挡住；
      · 含未展开变量、目标算不出 → fail-closed（test-audit 的变量 tmp 路径例外）。

    `landable` 由 `sandbox.writable_areas()` + `session_writable_dirs()` 给出，
    与派发时的 `--bind` 同源；`workdir` 是 opencode 记录的调用时 cwd，相对目标按它展开。
    """
    parsed = shellparse.parse(cmd)
    if not parsed.ok:
        return True, "shell 解析失败（按可能写处理）：" + (parsed.reason or cmd)
    # heredoc 正文是 stdin 里的代码：对解释器命令要查写 API
    # （`python3 - <<EOF` + `open(...,'w')` 会把正文摘掉，只看命令位会漏）。
    interpreters = {c.program for c in parsed.commands if c.program in shellparse._INTERPRETERS}
    if interpreters:
        for body in parsed.heredocs:
            if (any(tok in body for tok in shellparse._CODE_WRITE_TOKENS)
                    or shellparse._OPEN_WRITE_RE.search(body)):
                return True, "heredoc 里的代码有写动作"
    base = os.path.realpath(str(workdir or root))
    if landable is None:
        landable = sandbox.writable_areas(root=Path(root), out_dir=None,
                                          run_dir=None, role="") + sandbox.session_writable_dirs()
    allowed = list(allowed or [])
    local_vars = _local_var_paths(cmd)

    def judge(target: str, why: str) -> tuple[bool, str]:
        if "$" in target:
            expanded = _expand_local_vars(target, local_vars)
            if "$" not in expanded:
                target = expanded            # 同一段命令里的字面量赋值：代换后再判
        if "$" in target:
            # test-audit 的任务说明让它在 `$AUDIT/tmp` 一类变量路径里干活；
            # 其他角色或没带 tmp 的变量算不出落点，fail-closed。
            if test_audit and "tmp" in cmd:
                return False, ""
            return True, why + "（写目标含未展开变量）"
        if _under_dirs(target, base, allowed):
            return False, ""
        if _under_dirs(target, base, landable):
            return True, why
        return False, ""                    # 沙箱挡得住，静态层不重复拒

    for target in parsed.redirects:
        if target in ("/dev/null", "/dev/stderr", "/dev/stdout", "&1", "&2"):
            continue
        bad, why = judge(target, f"重定向写入 {target}")
        if bad:
            return True, why
    for c in parsed.commands:
        writes, targets, why = shellparse.command_writes(c)
        if not writes:
            continue
        if test_audit and c.program == "git":
            return True, "test-audit 不能跑 git"
        if not targets:
            if not test_audit:
                return True, why or c.raw
            # 目标算不出来（cargo test/build、cp -r 之类）：允许，但命令里必须能看出
            # 它落在 tmp/ 下。旧的判定要求字面量 `tmp/`，而引擎自己的任务说明教的就是
            # `TMPDIR=$PWD/../tmp ... --target-dir ../target`（cwd 在实验副本的 os/ 里）
            # ——D01 code r17 的 test-audit 因此 11 条命令全被误杀。
            if ("tmp/" in cmd or "TMPDIR=" in cmd
                    or _relative_lands_in_tmp(cmd, root, workdir)):
                continue
            return True, f"{c.program} 可能写到 tmp 之外"
        for t in targets:
            bad, reason = judge(t, why or f"{c.program} 写到 {t}")
            if bad:
                return True, reason
    return False, ""


def _strip_exclusions(cmd: str) -> str:
    """去掉属于「排除写法」的参数（`grep -v X`、`rg -g '!X'`、`--glob '!X'`）。

    同一条命令可以带多个排除参数，而且 `--glob` 也可能写成 `!` 前缀的单独一项；
    旧的单次替换只摘掉第一个，剩下的 `!rewrite-notes/meta/wf5/**` 仍留着，于是
    「明确排除禁读目录」的只读扫描被判成「访问禁读路径」（D01 code r19 实测）。
    这里把所有 `-g`/`--glob` 的 `!` 参数整条摘干净，其余照常扫描。
    """
    cmd = re.sub(r"\bgrep\b[^|;&]*?\s-[a-zA-Z]*v[a-zA-Z]*\s+(\"[^\"]*\"|'[^']*'|\S+)", " ", cmd)
    # `-g` / `--glob` 后面跟一个以 `!` 开头的模式（引号可有可无）。
    pat = re.compile(r"\s(?:-g|--glob)(?:=|\s+)(\"!\S*\"|'!\S*'|!\S*)")
    prev = None
    while prev != cmd:
        prev = cmd
        cmd = pat.sub(" ", cmd)
    return cmd


_FIND_PATTERN = re.compile(
    r"(?<!\S)(?:-name|-iname|-path|-ipath|-regex|-iregex)\s+"
    r"(\"[^\"]*\"|'[^']*'|\S+)")


def _strip_find_patterns(cmd: str) -> str:
    """去掉 `find` 的匹配模式参数；它们是模式，不是路径操作数。

    `find . -name '*qemu-scope*' -not -path './rewrite-notes/meta/wf5/*'`
    明确排除禁读目录，旧的字面扫描把 `-path` 模式当成读取并拒收（r80 实测）。
    起始路径仍保留，所以 `find rewrite-notes/meta/wf5 ...` 照样命中。
    """
    return _FIND_PATTERN.sub(" ", cmd)


def _forbidden(sess: session.Session, plan: dict, gv: gitview.GitView) -> list[str]:
    """禁读集：别的报告、作者记录、旧账本、历史元数据。自己的报告输出路径不算。

    路径按**路径段边界**比：`rewrite-notes/meta/wf/` 不能命中 `rewrite-notes/meta/wf5/…`
    （去斜杠后做子串匹配时它是前缀，实测让评审者读自己的报告被判「访问禁读路径」）。
    自己的报告整份豁免：读它只是为了重写时核对格式。
    """
    hits: list[str] = []
    own = os.path.realpath(str(gv.root / plan.get("out_rel", "")))
    own_rel = str(plan.get("out_rel") or "")
    abs_patterns = [os.path.realpath(gv.root / p.rstrip("/")) for p in config.FORBIDDEN_PATTERNS
                    if not p.startswith("/")]
    rel_patterns = [p.rstrip("/") for p in config.FORBIDDEN_PATTERNS]

    def _blocked(real: str) -> bool:
        if real == own:
            return False
        if own_rel and real == os.path.realpath(gv.root / own_rel):
            return False
        if "/reports/" in real:
            return True
        return any(real == f or real.startswith(f + "/") for f in abs_patterns)

    def _path_hits(norm: str) -> str:
        """归一化路径里有没有出现禁读目录（按段边界）。

        `rewrite-notes/meta/wf/` 与 `rewrite-notes/meta/wf5/…` 是不同的目录：
        前者只有完整出现一个路径段才算命中。"""
        for p in rel_patterns:
            if norm == p or norm.startswith(p + "/") or f"{p}/" in norm or f"/{p}/" in norm:
                return p
            if norm.endswith("/" + p):
                return p
        return ""

    for c in sess.calls:
        if c.tool in ("read", "grep", "glob") and c.path:
            real = os.path.realpath(c.path if os.path.isabs(c.path)
                                    else str(gv.root / c.path))
            if _blocked(real):
                hits.append("读取了禁读文件：" + str(c.path)[-90:])
        pattern = (c.pattern or "") if c.tool in ("grep", "glob") else ""
        if pattern:
            norm = _norm_path(pattern)
            if _path_hits(norm):
                hits.append("grep/glob 的模式里带了禁读路径：" + pattern[:80])
        if c.tool == "bash" and c.command:
            cmd = _strip_find_patterns(_strip_exclusions(c.command))
            # git 管道能从提交里取出别人的报告内容，不必写出路径：
            # `git log -p --all`、`git show <sha>:<path>`、`git cat-file -p <sha>`。
            # 这些命令按「读了历史元数据」处理（沙箱也会把证据目录遮掉，这是第二道）。
            if _git_plumbing_reads(cmd):
                hits.append("用 git 管道读历史内容：" + cmd[:90])
                continue
            if _session_db_read(cmd):
                hits.append("读会话库/作者库：" + cmd[:90])
                continue
            norm = _norm_path(cmd)
            p = _path_hits(norm)
            if p and not (own_rel and own_rel in norm
                          and not _path_hits(norm.replace(own_rel, ""))):
                hits.append("访问了禁读路径：" + cmd[:100])
                continue
            # `cd <禁读目录> && cat x` 一类：路径拆开写时字面扫描看不到。
            # 按命令顺序维护 cwd，把每个像路径的操作数解析成绝对路径再判。
            for h in _forbidden_follow_cd(cmd, os.path.realpath(str(gv.root)), _blocked):
                hits.append(h)
    return hits


# git 管道能按 sha 取出内容，不必写路径：`git show <sha>`、`git show <sha>:<path>`、
# `git cat-file -p <sha>`、`git log -p`、`git log --all`（会列出所有分支上的报告）。
# 一律按「读了历史元数据」处理（沙箱也把证据目录遮掉，这是第二道）。
_GIT_PLUMBING = re.compile(
    r"\bgit\s+(?:-C\s+\S+\s+)?(?:"
    r"log\s+(?:-p|--patch|-u|--all|--graph)|"
    r"show\s+\S|"
    r"cat-file|"
    r"diff\s+\S|"
    r"archive|"
    r"rev-list\s+--objects|"
    r"format-patch)")


# 会话库/作者库本身也是证据：读它就能看到别的会话的原始记录与作者消息。
_SESSION_DB = re.compile(r"(?:opencode|db)\.sqlite|opencode\.db|\.local/share/opencode")


def _session_db_read(cmd: str) -> bool:
    return bool(_SESSION_DB.search(cmd or ""))


def _git_plumbing_reads(cmd: str) -> bool:
    """这条命令是不是在用 git 管道取历史/对象内容（可以绕过路径字面检查）。"""
    return bool(_GIT_PLUMBING.search(cmd or ""))


def _forbidden_follow_cd(cmd: str, root, blocked) -> list[str]:
    """按 `cd` 更新虚拟 cwd，检查每条命令的路径操作数是不是落在禁读目录里。"""
    hits: list[str] = []
    cwd = str(root)
    for c in shellparse.parse(cmd).commands:
        prog = c.program
        if prog in ("cd", "pushd"):
            ops = c.operands()
            if ops:
                cwd = shellparse.resolve_target(ops[0], cwd)
            continue
        for a in c.operands():
            if not ("/" in a or a in (".", "..") or a.startswith("~")):
                continue
            real = shellparse.resolve_target(a, cwd)
            if blocked(real):
                hits.append("访问了禁读路径（cd 后相对路径）：" + a[:80])
                return hits
    return hits

def _risk_coverage_gaps(plan: dict, rep: report.Report, gv: gitview.GitView,
                        units: dict[str, table.Unit]) -> list[str]:
    """test-audit 的 Probes 覆盖表必须出现引擎预铺的每个 R-id。"""
    unit = units.get(plan.get("unit", ""))
    if unit is None or unit.kind != "design" or plan.get("role") != "test-audit":
        return []
    rows = prompt.risk_register_lines(plan["doc"], unit, gv)
    want = {m.group(0) for row in rows if (m := re.match(r"R-\d+", row))}
    if not want:
        return []
    text = "\n".join(rep.notes)
    got = set(re.findall(r"覆盖表[:：]\s*条目[=＝]\s*(R-\d+)", text))
    missing = sorted(want - got)
    if missing:
        return ["test-audit 的风险覆盖表漏了条目：" + ", ".join(missing[:12])]
    return []


def _semantics(plan: dict, rep: report.Report, gv: gitview.GitView,
               pre_state, units: dict[str, table.Unit]) -> list[str]:
    doc, key = plan["doc"], plan["unit"]
    unit = units[key]
    role = plan["role"]
    granularity = "fine" if plan.get("position_granularity") == "fine" else "coarse"
    res = artifact.Resolver(gv, doc, unit, plan["head"], units, granularity)
    errs: list[str] = []

    def canon_of(loc) -> str:
        return loc[2].id if loc[0] == unit.key else f"{loc[0]}:{loc[2].id}"

    pending_block = {(f.by, f.location) for f in pre_state.findings.values()
                     if f.level in report.BLOCKING and f.state in ("open", "fixed")}
    new_ids = {report.finding_id(doc, key, int(plan["round_id"][1:].split("-", 1)[0]), role, f.location,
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

    scope_foreign = codeset.scope_foreign(gv.root, unit.path) if unit.kind == "design" else {}

    def scope_violation(text: str) -> str | None:
        """finding 是否点了范围文件里**显式归他篇**（`!` 行）的符号。

        只认 `!` 行：范围内外不作硬判（`A::b`、测试名这类写法会误伤），
        其余越界只靠任务说明与 brief 提示。
        """
        if not scope_foreign:
            return None
        for symbol, path in _ANCHOR_LINK.findall(text):
            q = path[2:] if path.startswith("./") else path
            if q not in scope_foreign:
                continue
            if symbol and symbol in scope_foreign[q]:
                return f"{q} 的 {symbol} 已裁决归他篇"
        return None

    for f in rep.findings:
        loc = res.resolve(f.location)
        if loc is None:
            errs.append(f"发现的位置 {f.location} 不是本单元或上游的真实位置")
            continue
        sv = scope_violation(" ".join([f.claim, f.fix] + f.basis))
        if sv:
            errs.append(f"发现越界（{f.location}）：{sv}；范围外问题写成 note")
            continue
        bad = [c for c in f.basis if not artifact.resolve_cite(res, c)]
        if bad:
            errs.append(f"发现的引用无法解析（{f.location}）：{', '.join(bad)[:80]}")
        if seam and not two_coords(" ".join([f.claim, f.fix] + f.basis)):
            errs.append(f"接缝发现缺两个真实节坐标（§N.M / ChN.M）：{f.claim[:60]}")
        findings_out.append({"level": f.level, "location": canon_of(loc), "claim": f.claim,
                             "fix": f.fix, "basis": f.basis, "check": f.check})
    covered: set[str] = set()
    verdicts_iter: list[report.VerdictLine] = []
    own_ids = [p.id for p in res.own.positions] if res.own is not None else []
    for v in rep.verdicts:
        if granularity == "fine" and v.verdict == "OK":
            exp = positions.expand_ok_locations(v.location, own_ids)
            if exp is not None:
                verdicts_iter.extend(
                    report.VerdictLine(pid, "OK", list(v.cites)) for pid in exp)
                continue
        verdicts_iter.append(v)
    for v in verdicts_iter:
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
        # finding 的位置可能已经退役（改名/合并）：这时 RESOLVED 写当前的本单元
        # 位置即可，判定靠 fix_commit 已经确认「这条 finding 被真实修过」。
        from . import status as status_mod_loc
        retired = status_mod_loc._location_retired(
            gv, plan["doc"], unit, f.last_open_commit, plan["head"], f.location, units)
        if canon != f.location and not retired:
            errs.append(f"RESOLVED 的位置 {canon} 与 finding 的位置 {f.location} 不一致")
            continue
        if retired and loc[0] != unit.key:
            errs.append(f"RESOLVED 的位置 {canon} 不在本单元（{unit.key}）内")
            continue
        if not artifact.quote_ok(loc[1], loc[2], v.quote):
            errs.append(f"{v.finding_id} 的 RESOLVED 引文不在 {canon} 的当前文本里，"
                        "或不唯一（至少 8 个非空白字符）")
            continue
        from . import status as status_mod
        if retired:
            # 位置已退役：没有「同位置前后文本」可比，但 fix_commit 已确认改动
            # 真实发生过；引文只要求出现在当前（新）位置的文本里。
            qn, why_q = True, ""
        else:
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
    plan.pop("missing_verdicts", None)
    if res.own is not None:
        missing = [p.id for p in res.own.positions if p.id not in covered]
        if missing:
            # 入库硬门始终要求 100% 位置覆盖（不放宽）。细粒度轮额外把缺失列表写进
            # plan["missing_verdicts"]，供 cli 识别后用定点补漏消息只问缺失行（§16.5 条件二），
            # 而不是把「只缺行、无其它错」的报告当整份废稿重来；补到 100% 覆盖才会通过本检查。
            plan["missing_verdicts"] = missing
            errs.append(MISSING_VERDICTS_MARK + "：" + ", ".join(missing))
    mentioned = {v.finding_id for v in rep.verdicts if v.finding_id}
    skipped = [f.id for f in pre_state.findings.values()
               if f.by == role and f.state == "fixed" and f.id not in mentioned]
    if skipped:
        errs.append("已修复的 finding 缺处置行（RESOLVED 或 OPEN）：" + ", ".join(skipped))
    code_files = None
    if unit.kind == "design":
        code_files = codeset.code_set(gv, doc, unit)
    errs += must.contract_gaps(key, role, rep.notes, findings_out, units=units,
                               codeset=code_files, root=gv.root)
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
        "round": "r%02d" % int(plan["round_id"][1:].split("-", 1)[0]),
        "dispatch": plan["dispatch"],
        "rules": plan["rules"],
        "upstream": plan["upstream"],
        "reads": plan.get("reads") or {},
        "body_sha": hashlib.sha256(body.encode("utf-8")).hexdigest(),
    }
    if plan.get("position_granularity") == "fine":
        header["position_granularity"] = "fine"
    return report.render_header(header) + body
