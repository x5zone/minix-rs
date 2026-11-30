#!/usr/bin/env python3
"""harness-transcript.py — 从真实 harness 用量库生成派发 transcript。

真值来源：~/.zcode/cli/db/db.sqlite 的 turn_usage 表
(session_id / input_tokens / output_tokens / started_at / completed_at)。
不编造 token 数字：查不到就 rc=2 并如实报「token 不可用」。

用法：
  python3 tools/harness-transcript.py --session <subagent-session-id> \
      --plan <plan.json> --out <transcript.md> [--role <role>]
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

DB = Path.home() / ".zcode/cli/db/db.sqlite"
OPENCODE_DB = Path.home() / ".local/share/opencode/opencode.db"


def candidates(session_id: str) -> list[str]:
    out = [session_id]
    if session_id.startswith("ses_"):
        out.append("sess_" + session_id[4:])
        out.append("session_" + session_id[4:])
    elif session_id.startswith("sess_"):
        out.append("ses_" + session_id[5:])
        out.append("session_" + session_id[5:])
    return list(dict.fromkeys(out))


def query_opencode(session_id: str) -> dict | None:
    """harness subagent 的 session 记在 opencode.db 的 session_v2。"""
    if not OPENCODE_DB.is_file():
        return None
    con = sqlite3.connect(f"file:{OPENCODE_DB}?mode=ro", uri=True)
    try:
        row = con.execute(
            "SELECT tokens_input, tokens_output, time_created, time_updated, agent "
            "FROM session_v2 WHERE id = ?", (session_id,)).fetchone()
        if not row:
            return None
        tin, tout, created, updated, agent = row
        if not (tin or tout):
            return None
        return {"db_session_id": session_id, "turns": 1, "tin": tin or 0,
                "tout": tout or 0, "started_at": created, "completed_at": updated,
                "source": "opencode.db/session_v2", "agent": agent or ""}
    finally:
        con.close()


def query_write_parts(session_id: str) -> list[dict]:
    """opencode 运行时库里该 subagent 用 Write 写出的文件（真数据，非自报）。

    只用于给 transcript 补上报告正文，使 report 指纹可在 transcript 中对账；
    内容直接来自 session_part.state.input，不重新生成、不改写。
    """
    if not OPENCODE_DB.is_file():
        return []
    out: list[dict] = []
    con = sqlite3.connect(f"file:{OPENCODE_DB}?mode=ro", uri=True)
    try:
        for (data,) in con.execute(
                "SELECT data FROM session_part WHERE session_id = ?", (session_id,)).fetchall():
            try:
                j = json.loads(data)
            except Exception:
                continue
            if j.get("type") != "tool" or str(j.get("name", "")).lower() != "write":
                continue
            inp = (j.get("state") or {}).get("input") or {}
            path = str(inp.get("path", "") or "")
            content = inp.get("content")
            if path and isinstance(content, str):
                out.append({"path": path, "content": content})
    except Exception:
        return out
    finally:
        con.close()
    return out


def query(session_id: str) -> dict | None:
    # 先查 harness subagent（opencode.db），那里有本夜真派发的 token。
    hit = query_opencode(session_id)
    if hit:
        return hit
    if not DB.is_file():
        return None
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        for sid in candidates(session_id):
            row = con.execute(
                "SELECT COUNT(*), COALESCE(SUM(input_tokens),0), "
                "COALESCE(SUM(output_tokens),0), MIN(started_at), MAX(completed_at) "
                "FROM turn_usage WHERE session_id = ?", (sid,)).fetchone()
            if row and row[0] > 0:
                return {"db_session_id": sid, "turns": row[0], "tin": row[1],
                        "tout": row[2], "started_at": row[3], "completed_at": row[4],
                        "source": "zcode.db/turn_usage", "agent": ""}
        return None
    finally:
        con.close()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--session", required=True)
    ap.add_argument("--plan", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--role", default="")
    args = ap.parse_args()

    plan_path = Path(args.plan)
    if not plan_path.is_file():
        print(f"transcript: ⛔ 缺 plan.json：{plan_path}", file=sys.stderr)
        return 2
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    usage = query(args.session)
    if usage is None:
        print(f"transcript: ⛔ token 不可用：db 中查不到 session {args.session}；"
              f"不编数字", file=sys.stderr)
        return 2
    if usage["tin"] + usage["tout"] == 0:
        print(f"transcript: ⛔ token 全 0（session {usage['db_session_id']}）；"
              f"不编数字", file=sys.stderr)
        return 2

    def iso(ms):
        try:
            return datetime.fromtimestamp(int(ms) / 1000, timezone.utc).isoformat(timespec="seconds")
        except Exception:
            return str(ms)

    body = "\n".join([
        "# harness transcript（真数据，来自 turn_usage）",
        f"SESSION: {args.session}",
        f"DB-SESSION: {usage['db_session_id']}",
        f"SOURCE: {usage['source']}",
        f"ROLE: {args.role}" if args.role else "ROLE: -",
        f"PLAN-SHA: {plan.get('plan_sha','')}",
        f"TURNS: {usage['turns']}",
        f"TOKENS-IN: {usage['tin']}",
        f"TOKENS-OUT: {usage['tout']}",
        f"STARTED: {iso(usage['started_at'])}",
        f"COMPLETED: {iso(usage['completed_at'])}",
        "",
        "本 transcript 由 tools/harness-transcript.py 按 session_id 从真实用量库"
        "（opencode.db/session_v2 或 zcode.db/turn_usage）读取，token 数字为真实记录，非自报。",
    ])
    for w in query_write_parts(args.session):
        body += (f"\n## WRITE {w['path']}\n\n{w['content']}\n")
    body += "\n"
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(body, encoding="utf-8")
    print(f"TRANSCRIPT {out} session={usage['db_session_id']} "
          f"tokens={usage['tin']}/{usage['tout']} turns={usage['turns']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
