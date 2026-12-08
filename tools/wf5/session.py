"""session — opencode 会话库的只读适配（wf5 只依赖 opencode）。

回答四个问题，答案全部来自会话库自己的记录，不采信报告自报：
  · 这个会话被要求做什么   → first_prompt / later_user_messages
  · 它实际读到了什么、写了什么 → calls（Read 的行号输出、Write/Edit 的入参）
  · 它跑在哪个模型上         → message_models（逐条 assistant 消息的 model）
  · 作者说过什么             → user_message（author 命令的 mid 核验）

zcode 库只在作者消息核验时读（作者在 zcode harness 里打字）。
全部只读打开。
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path

def oc_db() -> Path:
    return Path(os.environ.get(
        "WF_OPENCODE_DB", str(Path.home() / ".local/share/opencode/opencode.db")))


def zc_db() -> Path:
    return Path(os.environ.get("WF_ZCODE_DB", str(Path.home() / ".zcode/cli/db/db.sqlite")))

KNOWN_SUBAGENT_PREFIXES = ("You are a subagent spawned by another session.",)


class HarnessError(RuntimeError):
    """会话库不可读：按「回执不可核验」处理，不得当作通过。"""


@dataclass(frozen=True)
class ToolCall:
    tool: str
    at_ms: int
    path: str | None = None
    offset: int | None = None
    limit: int | None = None
    command: str | None = None
    pattern: str | None = None
    content: str | None = None
    output: str = ""
    truncated: bool = False
    old: str | None = None
    replace_all: bool = False
    status: str | None = None
    # opencode 的 shell 工具可以带 `workdir`；相对路径的写目标要按它解析。
    workdir: str | None = None


@dataclass
class Session:
    id: str
    parent_id: str
    started_ms: int
    first_prompt: str
    later_user_messages: list[str] = field(default_factory=list)
    injected_prefix: str = ""
    calls: list[ToolCall] = field(default_factory=list)
    tokens_in: int = 0
    tokens_out: int = 0
    models: dict[str, int] = field(default_factory=dict)
    source: str = "opencode"

    @property
    def is_subagent(self) -> bool:
        return bool(self.parent_id)

    def report_ops(self, path: str, root=None) -> list[ToolCall]:
        base = str(root) if root else os.getcwd()

        def _real(p: str) -> str:
            return os.path.realpath(p if os.path.isabs(p) else os.path.join(base, p))

        want = _real(path)
        return [c for c in self.calls if c.tool in ("write", "edit") and c.path
                and _real(c.path) == want]


def _ro(path: Path) -> sqlite3.Connection:
    if not path.is_file():
        raise HarnessError(f"会话库不存在：{path}")
    return sqlite3.connect(f"file:{path}?mode=ro", uri=True)


def _loads(raw) -> dict:
    try:
        v = json.loads(raw) if isinstance(raw, str) else raw
        return v if isinstance(v, dict) else {}
    except Exception:
        return {}


def _oc_tool(md: dict, inp: dict) -> str:
    if "content" in inp and (inp.get("path") or inp.get("file_path")):
        return "write"
    if "oldString" in inp or "old_string" in inp:
        return "edit"
    if inp.get("path") or inp.get("file_path"):
        return "read"
    if inp.get("command"):
        return "bash"
    if inp.get("pattern") is not None and not inp.get("path"):
        return "glob" if md.get("matches") is not None and "count" not in md else "grep"
    if md.get("matches") is not None:
        return "grep"
    return "other"


def load(session_id: str) -> Session | None:
    """opencode 会话。库里查无返回 None；库不可读抛 HarnessError。"""
    if not oc_db().is_file():
        raise HarnessError(f"opencode 会话库不存在：{oc_db()}")
    con = _ro(oc_db())
    try:
        row = con.execute(
            "SELECT id, parent_id, time_created, model, tokens_input, tokens_output "
            "FROM session_v2 WHERE id = ?", (session_id,)).fetchone()
        if not row:
            try:
                legacy = con.execute("SELECT id FROM session WHERE id = ?",
                                     (session_id,)).fetchone()
            except sqlite3.OperationalError:
                legacy = None
            if not legacy:
                return None
            return _load_legacy(con, session_id)
        sid, parent, created, model, tin, tout = row
        msgs = con.execute(
            "SELECT type, data, seq FROM session_message WHERE session_id = ? ORDER BY seq",
            (sid,)).fetchall()
        prompts = [_loads(d).get("text", "") for t, d, _ in msgs if t == "user"]
        prompts = [p for p in prompts if p]
        injected = ""
        if prompts:
            for pfx in KNOWN_SUBAGENT_PREFIXES:
                if prompts[0].startswith(pfx):
                    injected = pfx
                    break
        calls: list[ToolCall] = []
        for (pdata,) in con.execute(
                "SELECT data FROM session_part WHERE session_id = ? "
                "ORDER BY time_created, ordinal", (sid,)):
            p = _loads(pdata)
            if p.get("type") != "tool":
                continue
            st = p.get("state") or {}
            inp = st.get("input") if isinstance(st.get("input"), dict) else {}
            md = st.get("metadata") if isinstance(st.get("metadata"), dict) else {}
            c = st.get("content")
            if isinstance(c, list):
                out = "\n".join(str(x.get("text", "")) for x in c if isinstance(x, dict))
            else:
                out = c if isinstance(c, str) else ""
            calls.append(ToolCall(
                tool=_oc_tool(md, inp), at_ms=int(p.get("time_created") or 0),
                path=inp.get("path") or inp.get("file_path"),
                offset=inp.get("offset"), limit=inp.get("limit"),
                command=inp.get("command"),
                pattern=inp.get("pattern"),
                content=inp.get("content") or inp.get("newString") or inp.get("new_string"),
                output=out, truncated=bool(md.get("truncated")),
                old=inp.get("oldString") or inp.get("old_string"),
                replace_all=bool(inp.get("replaceAll") or inp.get("replace_all")),
                status=st.get("status"),
                workdir=inp.get("workdir") or inp.get("cwd")))
        s = Session(id=sid, parent_id=parent or "", started_ms=int(created or 0),
                    first_prompt=prompts[0] if prompts else "",
                    later_user_messages=prompts[1:], injected_prefix=injected,
                    calls=calls, tokens_in=int(tin or 0), tokens_out=int(tout or 0))
        m = _loads(model)
        name = m.get("id") if m else (model if isinstance(model, str) else "")
        if name:
            s.models[str(name)] = 1
        return s
    finally:
        con.close()


def _load_legacy(con: sqlite3.Connection, session_id: str) -> Session | None:
    row = con.execute(
        "SELECT parent_id, time_created FROM session WHERE id = ?", (session_id,)).fetchone()
    if not row:
        return None
    parent, created = row
    msgs = con.execute(
        "SELECT id, data FROM message WHERE session_id = ? ORDER BY time_created",
        (session_id,)).fetchall()
    prompts: list[str] = []
    for mid, mdata in msgs:
        if _loads(mdata).get("role") != "user":
            continue
        texts = [str(_loads(p).get("text", "")) for (p,) in con.execute(
            "SELECT data FROM part WHERE message_id = ? ORDER BY time_created", (mid,))
            if _loads(p).get("type") == "text"]
        if texts:
            prompts.append("\n".join(texts))
    calls: list[ToolCall] = []
    for mid, _ in msgs:
        for (pdata,) in con.execute(
                "SELECT data FROM part WHERE message_id = ? ORDER BY time_created", (mid,)):
            p = _loads(pdata)
            if p.get("type") != "tool":
                continue
            st = p.get("state") or {}
            inp = st.get("input") if isinstance(st.get("input"), dict) else {}
            name = str(p.get("tool") or st.get("tool") or "").lower()
            if "content" in inp and (inp.get("path") or inp.get("file_path")):
                name = "write"
            # `todowrite` 只写会话内的待办列表，没有文件/命令通道，归为 note；
            # 认不出的名字（含 `task`/`subagent`/`execute`）仍然落到 `other` 被拒。
            calls.append(ToolCall(
                tool={"read": "read", "write": "write", "edit": "edit", "bash": "bash",
                      "grep": "grep", "glob": "glob", "todowrite": "note"}.get(name, "other"),
                at_ms=0, path=inp.get("file_path") or inp.get("path"),
                offset=inp.get("offset"), limit=inp.get("limit"),
                command=inp.get("command"), content=inp.get("content"),
                output=st.get("output") if isinstance(st.get("output"), str) else "",
                workdir=inp.get("workdir") or inp.get("cwd")))
    return Session(id=session_id, parent_id=parent or "", started_ms=int(created or 0),
                   first_prompt=prompts[0] if prompts else "",
                   later_user_messages=prompts[1:], calls=calls, source="opencode-legacy")


_DIRECT_MODELS = ("parent_id", "started")


def message_models(session_id: str) -> list[dict]:
    """逐条 assistant 消息的 (model, 用量)。会话行里的 model 只是最近一次的。"""
    con = _ro(oc_db())
    try:
        out: list[dict] = []
        for type_, data, created in con.execute(
                "SELECT type, data, time_created FROM session_message "
                "WHERE session_id = ? ORDER BY seq", (session_id,)):
            if type_ != "assistant":
                continue
            d = _loads(data)
            m = d.get("model") or {}
            name = ""
            variant = ""
            if isinstance(m, dict) and m.get("id"):
                name = f"{m.get('providerID', '')}/{m.get('id')}".strip("/")
                variant = str(m.get("variant") or "")
            elif isinstance(m, str):
                name = m
            tok = d.get("tokens") or {}
            out.append({"model": name, "variant": variant,
                        "created_ms": int(created or 0),
                        "tokens_in": int(tok.get("input") or 0),
                        "tokens_out": int(tok.get("output") or 0)})
        if not out:
            try:
                rows = con.execute(
                    "SELECT data, time_created FROM message WHERE session_id = ? "
                    "ORDER BY time_created", (session_id,)).fetchall()
            except sqlite3.OperationalError:
                rows = []
            for data, created in rows:
                d = _loads(data)
                if d.get("role") != "assistant":
                    continue
                m = d.get("model") or d.get("modelID") or ""
                name = m if isinstance(m, str) else ""
                tok = d.get("tokens") or {}
                out.append({"model": name, "created_ms": int(created or 0),
                            "tokens_in": int(tok.get("input") or 0),
                            "tokens_out": int(tok.get("output") or 0)})
        return out
    finally:
        con.close()


# ---------------------------------------------------------------------------
# 行号输出与读回执
# ---------------------------------------------------------------------------
_ZCODE_LINE = re.compile(r"^\s*(\d+)\t(.*)$")
_OC_LINE = re.compile(r"^(\d+): ?(.*)$")


def parse_numbered_output(text: str) -> list[tuple[int, str]]:
    out: list[tuple[int, str]] = []
    for raw in text.splitlines():
        m = _ZCODE_LINE.match(raw) or _OC_LINE.match(raw)
        if m:
            out.append((int(m.group(1)), m.group(2)))
    return out


# 只读命令的形式要认全：`sed -n '1,100p' f`（范围带引号是最常见的写法）、
# `head -100 f`（省略 -n）、`tail -20 f`。判不全就会把「确实读完了」报成 0 覆盖。
_BASH_READ = re.compile(
    r"^\s*(?:cat\s+(?P<cat>\S+)|sed\s+-n\s+[\'\"]?(?P<a>\d+)\s*,\s*(?P<b>\d+)p[\'\"]?\s+(?P<sed>\S+)"
    r"|head\s+(?:-n\s*|-)(?P<hn>\d+)\s+(?P<head>\S+)"
    r"|tail\s+(?:-n\s*|-)(?P<tn>\d+)\s+(?P<tail>\S+))\s*$")


def covered_ranges(calls: list[ToolCall], path: str, blob_lines: list[str],
                   root=None) -> list[tuple[int, int]]:
    """这个会话对 path 的读覆盖（行区间合并后）。

    Read 工具的输出可能只含几行（`offset/limit`）：必须按**实际出现的行号**计覆盖，
    不能取首尾当整段——只读第 1 行与第 N 行会被误算成 100%（实测）。"""
    base = str(root) if root else os.getcwd()

    def _real(p: str) -> str:
        return os.path.realpath(p if os.path.isabs(p) else os.path.join(base, p))

    want = _real(path)
    ranges: list[tuple[int, int]] = []
    for c in calls:
        if not c.path or _real(c.path) != want:
            if c.tool != "bash":
                continue
        if c.tool == "read":
            pairs = parse_numbered_output(c.output)
            if not pairs:
                continue
            ok = all(n - 1 < len(blob_lines) and text == blob_lines[n - 1]
                     for n, text in pairs)
            if not ok:
                continue
            for n, _text in pairs:
                ranges.append((n, n))
        elif c.tool == "bash" and c.command:
            m = _BASH_READ.match(c.command.strip())
            if not m:
                continue
            target = m.group("cat") or m.group("sed") or m.group("head") or m.group("tail")
            if not target:
                continue
            cands = {_real(target)}
            for b in (base, os.getcwd()):
                cands.add(os.path.realpath(os.path.join(b, target)))
            if want not in cands:
                continue
            out_lines = c.output.splitlines()
            if m.group("sed"):
                a, b = int(m.group("a")), int(m.group("b"))
                if out_lines == blob_lines[a - 1:b]:
                    ranges.append((a, min(b, len(blob_lines))))
            elif m.group("cat"):
                if out_lines == blob_lines or out_lines == blob_lines[:-1]:
                    ranges.append((1, len(blob_lines)))
            else:
                if not out_lines:
                    continue
                for start in range(0, len(blob_lines) - len(out_lines) + 1):
                    if blob_lines[start:start + len(out_lines)] == out_lines:
                        ranges.append((start + 1, start + len(out_lines)))
                        break
    return _merge(ranges)


def _merge(ranges: list[tuple[int, int]]) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    for a, b in sorted(ranges):
        if out and a <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def covered_fraction(ranges: list[tuple[int, int]], lo: int, hi: int) -> float:
    if hi < lo:
        return 1.0
    got = sum(max(0, min(b, hi) - max(a, lo) + 1) for a, b in ranges)
    return got / (hi - lo + 1)


def uncovered_ranges(ranges: list[tuple[int, int]], lo: int, hi: int) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    cur = lo
    for a, b in sorted(ranges):
        if b < cur:
            continue
        if a > cur:
            out.append((cur, min(a - 1, hi)))
        cur = max(cur, b + 1)
        if cur > hi:
            break
    if cur <= hi:
        out.append((cur, hi))
    return out


def format_ranges(ranges: list[tuple[int, int]], limit: int = 6) -> str:
    parts = [f"{a}" if a == b else f"{a}–{b}" for a, b in ranges[:limit]]
    if len(ranges) > limit:
        parts.append(f"…（共 {len(ranges)} 段）")
    return "、".join(parts) or "无"


def strip_injected_prefix(sess: Session) -> str:
    actual = sess.first_prompt.strip()
    pfx = (sess.injected_prefix or "").strip()
    if pfx and actual.startswith(pfx):
        rest = actual.removeprefix(pfx)
        rest = rest[2:] if rest.startswith("\r\n") else rest[1:] if rest.startswith("\n") else rest
        return rest.strip()
    return actual


# ---------------------------------------------------------------------------
# 作者消息核验
# ---------------------------------------------------------------------------
def user_message(message_id: str) -> dict | None:
    mid = str(message_id or "").strip()
    if not mid:
        return None
    if zc_db().is_file():
        con = _ro(zc_db())
        try:
            row = con.execute(
                "SELECT session_id, time_created, data FROM message WHERE id = ?",
                (mid,)).fetchone()
            if row and _loads(row[2]).get("role") == "user":
                md = _loads(row[2])
                texts = [str(_loads(p).get("text", "")) for (p,) in con.execute(
                    "SELECT data FROM part WHERE message_id = ? ORDER BY sequence, time_created",
                    (mid,)) if _loads(p).get("type") == "text"]
                sess = con.execute("SELECT parent_id FROM session WHERE id = ?",
                                   (row[0],)).fetchone()
                return {"id": mid, "session": row[0], "text": "\n".join(texts),
                        "created_ms": int(row[1] or 0),
                        "is_subagent": bool(sess and sess[0]),
                        "synthetic": bool(md.get("synthetic"))}
        finally:
            con.close()
    return None
