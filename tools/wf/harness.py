"""harness — 两个 harness 会话库的只读适配。

本模块回答三个问题，答案全部来自 harness 自己留下的记录，不采信任何自报：
  · 一个子代理会话被要求做什么   → first_prompt / later_user_messages
  · 它实际读到了什么、写了什么   → tool_calls（含每次 Read 的行号输出）
  · 它跑在哪个模型上、是不是子代理 → models / is_subagent

zcode 库（~/.zcode/cli/db/db.sqlite）：
  session(id, parent_id, time_created, …)
  message(id, session_id, time_created, data, sequence)        data.role ∈ {user, assistant}
  part(id, message_id, session_id, time_created, data, sequence) data.type ∈ {text, tool, …}
    工具调用：data.tool、data.state.input、data.state.output（Read 的输出是「行号⇥内容」）
  model_usage(session_id, model_id, input_tokens, output_tokens, …)
  子代理会话 id 形如 sess_subagent_agent_<uuid>，parent_id 指向主会话。

opencode 库（~/.local/share/opencode/opencode.db）：
  session_v2(id, parent_id, time_created, model, tokens_input, tokens_output, …)
  session_message(id, session_id, type ∈ {user, assistant, idle}, seq, time_created, data)
  session_part(id, message_id, session_id, ordinal, type, time_created, data)
    工具调用：data.state.input、data.state.content（文本块列表）与 data.state.metadata

两个库都只以 `mode=ro` 打开。本模块没有任何写路径。
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path

ZCODE_DB = Path(os.environ.get("WF_ZCODE_DB", str(Path.home() / ".zcode/cli/db/db.sqlite")))
OPENCODE_DB = Path(os.environ.get(
    "WF_OPENCODE_DB", str(Path.home() / ".local/share/opencode/opencode.db")))

# opencode 把子代理会话的任务提示包装成首条 user 消息时，会在前面注入这一行固定前缀。
# 这是 harness 自身行为，不是主对话注入；只对白名单里的字面前缀做一次剥离。
KNOWN_SUBAGENT_PREFIXES = ("You are a subagent spawned by another session.",)


class HarnessError(RuntimeError):
    """会话库不可读。调用方必须按「回执不可核验」处理，不得当作通过。"""


@dataclass(frozen=True)
class ToolCall:
    """一次工具调用的归一视图。`tool` 取 read / write / bash / grep / glob / other。"""

    tool: str
    at_ms: int
    path: str | None = None
    offset: int | None = None
    limit: int | None = None
    command: str | None = None
    content: str | None = None      # write 的全文
    output: str = ""                # read / bash 的文本输出
    truncated: bool = False

    @property
    def content_sha(self) -> str:
        return hashlib.sha256((self.content or "").encode("utf-8")).hexdigest()


@dataclass
class Session:
    """一个子代理会话的全部归一记录。"""

    id: str
    source: str                    # "zcode" / "opencode" / "opencode-legacy"
    parent_id: str
    started_ms: int
    first_prompt: str
    later_user_messages: list[str] = field(default_factory=list)
    injected_prefix: str = ""      # 已识别的 harness 注入前缀（白名单字面量）
    models: dict[str, int] = field(default_factory=dict)   # model_id → 请求数
    tokens_in: int = 0
    tokens_out: int = 0
    calls: list[ToolCall] = field(default_factory=list)

    @property
    def is_subagent(self) -> bool:
        return bool(self.parent_id)

    def writes_of(self, path: str, root=None) -> list[ToolCall]:
        base = str(root) if root else os.getcwd()
        def _real(p: str) -> str:
            return os.path.realpath(p if os.path.isabs(p) else os.path.join(base, p))
        want = _real(path)
        return [c for c in self.calls if c.tool == "write" and c.path
                and _real(c.path) == want]


# ---------------------------------------------------------------------------
# 行号输出解析：Read 的输出形态
#   zcode     "   1\t<line>\n   2\t<line>"
#   opencode  "Read file <p>, lines 1-59\n1: <line>\n2: <line>"
# ---------------------------------------------------------------------------
_ZCODE_LINE = re.compile(r"^\s*(\d+)\t(.*)$")
_OC_LINE = re.compile(r"^(\d+): ?(.*)$")


def parse_numbered_output(text: str) -> list[tuple[int, str]]:
    """把工具输出解析成 (行号, 该行内容)。解析不出任何行时返回空表。"""
    out: list[tuple[int, str]] = []
    for raw in text.splitlines():
        m = _ZCODE_LINE.match(raw)
        if m:
            out.append((int(m.group(1)), m.group(2)))
            continue
        m = _OC_LINE.match(raw)
        if m:
            out.append((int(m.group(1)), m.group(2)))
    return out


def _norm_tool_zcode(name: str | None) -> str:
    n = (name or "").lower()
    return {"read": "read", "write": "write", "edit": "edit", "bash": "bash",
            "grep": "grep", "glob": "glob"}.get(n, "other")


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


# ---------------------------------------------------------------------------
# zcode
# ---------------------------------------------------------------------------
def _zcode_ids(session_id: str) -> list[str]:
    cands = [session_id]
    if session_id.startswith("agent_"):
        cands += [f"sess_subagent_{session_id}",
                  f"sess_subagent_agent_{session_id[len('agent_'):]}" ]
    elif session_id.startswith("sess_subagent_agent_"):
        pass
    return list(dict.fromkeys(cands))


def _load_zcode(session_id: str) -> Session | None:
    if not ZCODE_DB.is_file():
        return None
    con = _ro(ZCODE_DB)
    try:
        sid = None
        for c in _zcode_ids(session_id):
            row = con.execute(
                "SELECT id, parent_id, time_created FROM session WHERE id = ?", (c,)).fetchone()
            if row:
                sid, parent, created = row
                break
        if sid is None:
            return None
        msgs = con.execute(
            "SELECT id, data, sequence FROM message WHERE session_id = ? "
            "ORDER BY sequence, time_created", (sid,)).fetchall()
        first_prompt = ""
        later: list[str] = []
        seen_user = 0
        for mid, mdata, _seq in msgs:
            m = _loads(mdata)
            if m.get("role") != "user":
                continue
            texts = []
            for (pdata,) in con.execute(
                    "SELECT data FROM part WHERE message_id = ? ORDER BY sequence, time_created",
                    (mid,)):
                p = _loads(pdata)
                if p.get("type") == "text" and p.get("text"):
                    texts.append(str(p["text"]))
            body = "\n".join(texts)
            if m.get("synthetic"):
                continue
            seen_user += 1
            if seen_user == 1:
                first_prompt = body
            else:
                later.append(body)
        calls: list[ToolCall] = []
        for (pdata,) in con.execute(
                "SELECT data FROM part WHERE session_id = ? ORDER BY sequence, time_created",
                (sid,)):
            p = _loads(pdata)
            if p.get("type") != "tool":
                continue
            st = p.get("state") or {}
            inp = st.get("input") if isinstance(st.get("input"), dict) else {}
            calls.append(ToolCall(
                tool=_norm_tool_zcode(p.get("tool")),
                at_ms=int(p.get("time_created") or 0),
                path=inp.get("file_path") or inp.get("path"),
                offset=inp.get("offset"), limit=inp.get("limit"),
                command=inp.get("command"),
                content=inp.get("content") or inp.get("new_string"),
                output=st.get("output") if isinstance(st.get("output"), str) else "",
                truncated=bool(st.get("isPartialView"))))
        s = Session(id=sid, source="zcode", parent_id=parent or "",
                    started_ms=int(created or 0), first_prompt=first_prompt,
                    later_user_messages=later, calls=calls)
        for model, n, ti, to in con.execute(
                "SELECT model_id, COUNT(*), SUM(input_tokens), SUM(output_tokens) "
                "FROM model_usage WHERE session_id = ? GROUP BY model_id", (sid,)):
            s.models[model] = int(n)
            s.tokens_in += int(ti or 0)
            s.tokens_out += int(to or 0)
        return s
    finally:
        con.close()


# ---------------------------------------------------------------------------
# opencode（现行表 session_message / session_part）
# ---------------------------------------------------------------------------
def _oc_tool(md: dict, inp: dict) -> str:
    if "content" in inp and (inp.get("path") or inp.get("file_path")):
        return "write"
    if inp.get("path") or inp.get("file_path"):
        return "read"
    if inp.get("command"):
        return "bash"
    if inp.get("pattern") is not None and not inp.get("path"):
        return "glob" if md.get("matches") is not None and "count" not in md else "grep"
    if md.get("matches") is not None:
        return "grep"
    return "other"


def _load_opencode(session_id: str) -> Session | None:
    if not OPENCODE_DB.is_file():
        return None
    con = _ro(OPENCODE_DB)
    try:
        row = con.execute(
            "SELECT id, parent_id, time_created, model, tokens_input, tokens_output "
            "FROM session_v2 WHERE id = ?", (session_id,)).fetchone()
        if row:
            sid, parent, created, model, tin, tout = row
            source = "opencode"
        else:
            legacy = con.execute(
                "SELECT id FROM session WHERE id = ?", (session_id,)).fetchone()
            if not legacy:
                return None
            return _load_opencode_legacy(con, session_id)
        msgs = con.execute(
            "SELECT type, data, seq FROM session_message WHERE session_id = ? ORDER BY seq",
            (sid,)).fetchall()
        prompts = [_loads(d).get("text", "") for t, d, _ in msgs if t == "user"]
        prompts = [p for p in prompts if p]
        injected_prefix = ""
        if prompts:
            for pfx in KNOWN_SUBAGENT_PREFIXES:
                if prompts[0] == pfx or prompts[0].startswith(pfx + "\n") or prompts[0].startswith(pfx + "\r\n"):
                    injected_prefix = pfx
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
                command=inp.get("command"), content=inp.get("content"),
                output=out, truncated=bool(md.get("truncated"))))
        s = Session(id=sid, source=source, parent_id=parent or "",
                    started_ms=int(created or 0),
                    first_prompt=prompts[0] if prompts else "",
                    later_user_messages=prompts[1:], calls=calls,
                    injected_prefix=injected_prefix,
                    tokens_in=int(tin or 0), tokens_out=int(tout or 0))
        m = _loads(model)
        name = m.get("id") if m else (model if isinstance(model, str) else "")
        if name:
            s.models[str(name)] = 1
        return s
    finally:
        con.close()


def _load_opencode_legacy(con: sqlite3.Connection, session_id: str) -> Session | None:
    """更早一代的子会话存在同构的 message / part 表里。"""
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
            calls.append(ToolCall(
                tool={"read": "read", "write": "write", "bash": "bash",
                      "grep": "grep", "glob": "glob"}.get(name, "other"),
                at_ms=0, path=inp.get("file_path") or inp.get("path"),
                offset=inp.get("offset"), limit=inp.get("limit"),
                command=inp.get("command"), content=inp.get("content"),
                output=st.get("output") if isinstance(st.get("output"), str) else ""))
    injected_prefix = ""
    if prompts:
        for pfx in KNOWN_SUBAGENT_PREFIXES:
            if prompts[0] == pfx or prompts[0].startswith(pfx + "\n") or prompts[0].startswith(pfx + "\r\n"):
                injected_prefix = pfx
                break
    return Session(id=session_id, source="opencode-legacy", parent_id=parent or "",
                   started_ms=int(created or 0),
                   first_prompt=prompts[0] if prompts else "",
                   later_user_messages=prompts[1:], calls=calls,
                   injected_prefix=injected_prefix)


# ---------------------------------------------------------------------------
# 对外接口
# ---------------------------------------------------------------------------
def load_session(session_id: str) -> Session | None:
    """按 id 找会话：先 zcode（含 agent_ → sess_subagent_agent_ 变体），再 opencode。
    都查不到返回 None。库不可读抛 HarnessError。"""
    sid = str(session_id or "").strip()
    if not sid:
        return None
    try:
        s = _load_zcode(sid)
        if s is not None:
            return s
    except HarnessError:
        raise
    except sqlite3.Error as exc:      # 库损坏 / 被锁：按不可核验处理
        raise HarnessError(f"zcode 库查询失败：{exc}") from exc
    try:
        return _load_opencode(sid)
    except HarnessError:
        raise
    except sqlite3.Error as exc:
        raise HarnessError(f"opencode 库查询失败：{exc}") from exc


def _zcode_sessions_with_prompt(fragment: str, since_ms: int) -> list[str]:
    if not ZCODE_DB.is_file():
        return []
    con = _ro(ZCODE_DB)
    try:
        rows = con.execute(
            "SELECT DISTINCT m.session_id FROM message m JOIN part p ON p.message_id = m.id "
            "WHERE m.time_created >= ? AND p.data LIKE ? ORDER BY m.session_id",
            (since_ms, f"%{fragment}%")).fetchall()
        return [r[0] for r in rows]
    finally:
        con.close()


def _opencode_sessions_with_prompt(fragment: str, since_ms: int) -> list[str]:
    if not OPENCODE_DB.is_file():
        return []
    con = _ro(OPENCODE_DB)
    try:
        rows = con.execute(
            "SELECT DISTINCT session_id FROM session_message "
            "WHERE type = 'user' AND time_created >= ? AND data LIKE ? ORDER BY session_id",
            (since_ms, f"%{fragment}%")).fetchall()
        return [r[0] for r in rows]
    finally:
        con.close()


def sessions_mentioning(fragment: str, since_ms: int) -> list[str]:
    """nonce 反查：自 since_ms 起，首条或后续 user 消息里出现过 fragment 的全部会话 id。
    调用方只取其中属于子代理的。用于「本轮 nonce 下的全部子会话都必须登记」。"""
    out: list[str] = []
    for fn in (_zcode_sessions_with_prompt, _opencode_sessions_with_prompt):
        try:
            out += fn(fragment, since_ms)
        except sqlite3.Error as exc:
            raise HarnessError(f"nonce 反查失败：{exc}") from exc
    return list(dict.fromkeys(out))


# ---------------------------------------------------------------------------
# 阅读回执：把 Read / Bash 的输出对回 blob
# ---------------------------------------------------------------------------
_BASH_READ = re.compile(
    r"^\s*(?:cat\s+(?P<cat>\S+)|sed\s+-n\s+(?P<a>\d+)\s*,\s*(?P<b>\d+)p\s+(?P<sed>\S+)"
    r"|head\s+-n\s+(?P<hn>\d+)\s+(?P<head>\S+)|tail\s+-n\s+(?P<tn>\d+)\s+(?P<tail>\S+))\s*$")


def covered_ranges(calls: list[ToolCall], path: str, blob_lines: list[str],
                   root=None) -> list[tuple[int, int]]:
    """这个会话对 `path` 实际读到的行区间（1 起，闭区间），只统计输出与 blob 逐行相符的读。

    · Read：按 offset / limit 请求，输出带行号；每一行都必须等于 blob 的同一行，
      否则这次读整段作废（说明读到的不是这份内容）。
    · Bash：只认 cat / sed -n a,bp / head -n / tail -n 四种纯读命令，且输出行必须
      在 blob 里按顺序对得上。`wc -l`、`ls`、`grep -c` 不算读。
    """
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
                continue        # 越界读返回空，不算读
            ok = all(n - 1 < len(blob_lines) and text == blob_lines[n - 1] for n, text in pairs)
            if ok:
                ranges.append((pairs[0][0], pairs[-1][0]))
        elif c.tool == "bash" and c.command:
            m = _BASH_READ.match(c.command.strip())
            if not m:
                continue
            target = m.group("cat") or m.group("sed") or m.group("head") or m.group("tail")
            if not target:
                continue
            # 命令里的路径可能是相对路径：按仓库根或绝对路径解析后比较
            cands = {_real(target)}
            for b in (base, os.getcwd()):
                cands.add(os.path.realpath(os.path.join(b, target)))
            if want not in cands:
                continue
            out_lines = c.output.splitlines()
            if m.group("sed"):
                a, b = int(m.group("a")), int(m.group("b"))
                seg = blob_lines[a - 1:b]
                if out_lines == seg:
                    ranges.append((a, min(b, len(blob_lines))))
            elif m.group("cat"):
                if out_lines == blob_lines or out_lines == blob_lines[:-1]:
                    ranges.append((1, len(blob_lines)))
            else:               # head / tail：按输出在 blob 里的位置反推区间
                n = int(m.group("hn") or m.group("tn"))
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
    """区间 [lo, hi] 里被覆盖的比例。"""
    if hi < lo:
        return 1.0
    got = sum(max(0, min(b, hi) - max(a, lo) + 1) for a, b in ranges)
    return got / (hi - lo + 1)


# ---------------------------------------------------------------------------
# 作者消息与伪造检测（`author` 命令用）
# ---------------------------------------------------------------------------
def user_message(message_id: str) -> dict | None:
    """按消息 id 找一条 role/type 为 user 的消息。
    返回 {id, session, text, created_ms, is_subagent}；查无返回 None。
    `is_subagent` 取自该消息所在会话的 parent_id。"""
    mid = str(message_id or "").strip()
    if not mid:
        return None
    if ZCODE_DB.is_file():
        con = _ro(ZCODE_DB)
        try:
            row = con.execute(
                "SELECT session_id, time_created, data FROM message WHERE id = ?", (mid,)).fetchone()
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
    if OPENCODE_DB.is_file():
        con = _ro(OPENCODE_DB)
        try:
            row = con.execute(
                "SELECT session_id, time_created, data FROM session_message "
                "WHERE id = ? AND type = 'user'", (mid,)).fetchone()
            if row:
                d = _loads(row[2])
                sess = con.execute("SELECT parent_id FROM session_v2 WHERE id = ?",
                                   (row[0],)).fetchone()
                return {"id": mid, "session": row[0], "text": str(d.get("text", "")),
                        "created_ms": int(row[1] or 0),
                        "is_subagent": bool(sess and sess[0]),
                        "synthetic": bool(d.get("synthetic"))}
            row = con.execute(
                "SELECT session_id, time_created, data FROM message WHERE id = ?", (mid,)).fetchone()
            if row and _loads(row[2]).get("role") == "user":
                texts = [str(_loads(p).get("text", "")) for (p,) in con.execute(
                    "SELECT data FROM part WHERE message_id = ? ORDER BY time_created", (mid,))
                    if _loads(p).get("type") == "text"]
                sess = con.execute("SELECT parent_id FROM session WHERE id = ?",
                                   (row[0],)).fetchone()
                return {"id": mid, "session": row[0], "text": "\n".join(texts),
                        "created_ms": int(row[1] or 0),
                        "is_subagent": bool(sess and sess[0])}
        finally:
            con.close()
    return None


def agent_inputs_mentioning(fragment: str, before_ms: int) -> list[str]:
    """在 before_ms 之前，出现过 fragment 的 agent 工具调用所在的会话 id。

    用来堵「主对话用会话工具新建一个根会话、把摘要串写进提示」：要造出那条消息，
    必须先发起一次工具调用，而工具调用的输入是落库的。只看创建时刻之前的调用，
    不误伤「之后原样转述作者原话」。
    """
    frag = str(fragment or "").strip()
    if not frag:
        return []
    out: list[str] = []
    if ZCODE_DB.is_file():
        con = _ro(ZCODE_DB)
        try:
            rows = con.execute(
                "SELECT DISTINCT session_id FROM part WHERE json_extract(data,'$.type')='tool' "
                "AND time_created < ? AND data LIKE ?", (before_ms, f"%{frag}%")).fetchall()
            out += [r[0] for r in rows]
        finally:
            con.close()
    if OPENCODE_DB.is_file():
        con = _ro(OPENCODE_DB)
        try:
            rows = con.execute(
                "SELECT DISTINCT session_id FROM session_part "
                "WHERE time_created < ? AND json_extract(data,'$.type')='tool' "
                "AND data LIKE ?", (before_ms, f"%{frag}%")).fetchall()
            out += [r[0] for r in rows]
        finally:
            con.close()
    return list(dict.fromkeys(out))


def latest_model(session_id: str) -> str:
    """该会话最近一次模型请求用的模型。作者裁决「评审与主对话同档」据此比较：
    比的是派发时刻的档位，不是整个会话历史上用得最多的那个。查不到返回空串。"""
    sid = str(session_id or "").strip()
    if not sid:
        return ""
    if ZCODE_DB.is_file():
        con = _ro(ZCODE_DB)
        try:
            for c in _zcode_ids(sid):
                row = con.execute(
                    "SELECT model_id FROM model_usage WHERE session_id = ? "
                    "ORDER BY started_at DESC LIMIT 1", (c,)).fetchone()
                if row and row[0]:
                    return str(row[0])
        finally:
            con.close()
    if OPENCODE_DB.is_file():
        con = _ro(OPENCODE_DB)
        try:
            row = con.execute("SELECT model FROM session_v2 WHERE id = ?", (sid,)).fetchone()
            if row and row[0]:
                m = _loads(row[0])
                return str(m.get("id") or row[0])
        finally:
            con.close()
    return ""
