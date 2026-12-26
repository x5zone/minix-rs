#!/usr/bin/env python3
"""fake_opencode — 冒充 `opencode run`，让整条闭环不花 token 反复测试。

用法：把它放到 PATH 里、命名成 `opencode`（同目录有 shim），并设置：
  WF_OPENCODE_DB     临时会话库
  WF5_FAKE_SCENARIO  场景文件

场景（JSON）：
  mode          ok / skeleton / wrong_model / no_reads / extra_write / tamper / extra_user
  fail_first    true：第一次写坏报告（fail_mode，默认 skeleton），纠错之后写好的
  findings      [{level, location, claim, basis}]
  pending_open  这些 finding id 本轮继续 OPEN
  resolved      {finding_id: "修复后原文片段"}
  probes        ["CE-01: PASS — evidence: ..."]（需要 MUST 探针的角色）
"""
from __future__ import annotations

import json
import os
import re
import sqlite3
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from tools.wf5 import report as wf5report  # noqa: E402

BLOCKING = ("P0", "P1", "P2")


def _arg(argv: list[str], name: str) -> str:
    if name in argv:
        i = argv.index(name)
        if i + 1 < len(argv):
            return argv[i + 1]
    return ""


def _now() -> int:
    return int(time.time() * 1000)


def _schema(con: sqlite3.Connection) -> None:
    con.execute("CREATE TABLE IF NOT EXISTS session_v2(id TEXT PRIMARY KEY, parent_id TEXT, "
                "time_created INTEGER, model TEXT, tokens_input INTEGER, tokens_output INTEGER)")
    con.execute("CREATE TABLE IF NOT EXISTS session_message(id TEXT PRIMARY KEY, session_id TEXT, "
                "type TEXT, seq INTEGER, time_created INTEGER, data TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS session_part(id TEXT PRIMARY KEY, message_id TEXT, "
                "session_id TEXT, ordinal INTEGER, time_created INTEGER, data TEXT)")


def _insert_msg(con, session_id: str, type_: str, data: dict) -> None:
    seq = con.execute("SELECT COALESCE(MAX(seq),0)+1 FROM session_message WHERE session_id=?",
                      (session_id,)).fetchone()[0]
    con.execute("INSERT INTO session_message(id,session_id,type,seq,time_created,data) "
                "VALUES(?,?,?,?,?,?)", (f"m_{session_id[-6:]}_{seq}", session_id, type_, seq,
                                        _now(), json.dumps(data, ensure_ascii=False)))


def _insert_part(con, session_id: str, tag: str, ordinal: int, data: dict) -> None:
    base = con.execute("SELECT COUNT(*) FROM session_part WHERE session_id=?",
                       (session_id,)).fetchone()[0]
    uid = f"{session_id[-6:]}_{base}_{tag}"
    con.execute("INSERT INTO session_part(id,message_id,session_id,ordinal,time_created,data) "
                "VALUES(?,?,?,?,?,?)", (f"p_{uid}", f"m_{uid}", session_id,
                                        base + ordinal, _now(),
                                        json.dumps(data, ensure_ascii=False)))


def _parse_prompt(text: str) -> dict:
    lines = text.splitlines()
    out_rel = ""
    for ln in lines:
        if ln.startswith("写报告：用 Write 工具把报告写到 "):
            out_rel = ln.split("写到 ", 1)[1].split("（", 1)[0].strip()
    positions: list[str] = []
    cites: list[str] = []
    must: list[str] = []
    pending: list[dict] = []
    section = ""
    for ln in lines:
        if ln.startswith("必读（"):
            section = "must"
            continue
        if ln.startswith("这一轮是全量轮"):
            section = "pos"
            continue
        if ln.startswith("可引用的上游条目"):
            section = "cite"
            continue
        if ln.startswith("你此前在本单元的 finding"):
            section = "pending"
            continue
        if (ln.startswith("规则：") or ln.startswith("报告格式") or ln.startswith("写报告：")
                or ln.startswith("本单元约束") or ln.startswith("上游状态")
                or ln.startswith("术语：") or ln.startswith("作者已豁免")
                or ln.startswith("主对话给你的补充说明")):
            section = ""
            continue
        if not ln.strip():
            continue
        if section == "must" and ln[0].isdigit() and ". " in ln:
            must.append(ln.split(". ", 1)[1].split(" —— ", 1)[0].strip())
        elif section == "pos" and ln.startswith("- "):
            positions.append(ln[2:].strip())
        elif section == "cite" and ln.startswith("- "):
            cites.append(ln[2:].strip())
        elif section == "pending" and ln.startswith("- F-"):
            body = ln[2:]
            fid = body.split(" ", 1)[0]
            m = re.match(r"F-[0-9a-f]{12} \[[A-Z0-9]+\] (\S+)", body)
            pending.append({"id": fid, "loc": m.group(1) if m else ""})
    return {"out_rel": out_rel, "positions": positions, "cites": cites, "must": must,
            "pending": pending}


def _read_call(path: str) -> str:
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    return "\n".join(f"{i}: {ln}" for i, ln in enumerate(lines, 1))


def _compact_line(group: list[str], cite: str) -> str:
    if len(group) == 1:
        return f"- {group[0]} OK — {cite}"
    first, last = group[0], group[-1]
    return f"- {first}..¶{last.rsplit('¶', 1)[-1]} OK — {cite}"


def _body(ctx: dict, scenario: dict, doc: str, unit: str, role: str, n: int,
          mode: str) -> str:
    cite = ctx["cites"][0] if ctx["cites"] else "<上游条目>"
    findings = scenario.get("findings") or []
    resolved = scenario.get("resolved") or {}
    pending_open = scenario.get("pending_open") or []
    omit = set(scenario.get("omit_verdicts") or []) if mode == "miss_verdicts" else set()
    compact = bool(scenario.get("compact_ok"))
    loc_of = {p["id"]: p["loc"] for p in ctx["pending"]}
    opened: dict[str, str] = {}
    flines: list[str] = []
    for f in findings:
        flines.append(f"- [{f['level']}] {f['location']} — {f['claim']} — 改一下 — "
                      f"依据: {f.get('basis') or cite}")
        if f["level"] in BLOCKING:
            opened[f["location"]] = wf5report.finding_id(doc, unit, n, role, f["location"], f["claim"], f["level"])
    vlines: list[str] = []
    compact_group: list[str] = []
    for p in ctx["positions"]:
        if p in opened:
            vlines.append(f"- {p} OPEN — {opened[p]}")
            continue
        hit = next((fid for fid in pending_open if loc_of.get(fid) == p), "")
        if hit:
            vlines.append(f"- {p} OPEN — {hit}")
            continue
        if any(loc_of.get(fid) == p for fid in resolved):
            continue
        if p in omit:
            continue
        if compact and "¶" in p and not re.search(r"¶[tc]", p):
            if compact_group and compact_group[-1].rsplit("¶", 1)[0] != p.rsplit("¶", 1)[0]:
                vlines.append(_compact_line(compact_group, cite))
                compact_group = []
            compact_group.append(p)
            continue
        vlines.append(f"- {p} OK — {cite}")
    if compact_group:
        vlines.append(_compact_line(compact_group, cite))
    for fid, quote in resolved.items():
        vlines.append(f'- {loc_of.get(fid, "")} RESOLVED — {fid} — "{quote}"')
    probes = scenario.get("probes") or ["回读: 已通读一遍，未发现断层。"]
    out = ["## Findings"] + (flines or ["（无）"]) + ["", "## Verdicts"] + (vlines or ["（无）"])
    if mode != "skeleton":
        out += ["", "## Probes"] + [f"- {x}" for x in probes]
    text = "\n".join(out) + "\n"
    if mode != "skeleton":
        text = text.rstrip("\n") + f"\n{wf5report.END_MARKER}\n"
    return text


def main() -> int:
    argv = sys.argv[1:]
    session_id = _arg(argv, "--session")
    model = _arg(argv, "--model")
    message = _arg(argv, "--archived")
    db = Path(os.environ.get("WF_OPENCODE_DB",
                             str(Path.home() / ".local/share/opencode/opencode.db")))
    scenario = json.loads(Path(os.environ["WF5_FAKE_SCENARIO"]).read_text(encoding="utf-8"))
    db.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(db)
    _schema(con)
    side_path = Path(str(db) + ".fake.json")
    side = json.loads(side_path.read_text(encoding="utf-8")) if side_path.is_file() else {}
    n_user = con.execute("SELECT COUNT(*) FROM session_message WHERE session_id=? AND type='user'",
                         (session_id,)).fetchone()[0]
    if not con.execute("SELECT 1 FROM session_v2 WHERE id=?", (session_id,)).fetchone():
        con.execute("INSERT INTO session_v2(id,parent_id,time_created,model,tokens_input,"
                    "tokens_output) VALUES(?,?,?,?,?,?)",
                    (session_id, None, _now(),
                     json.dumps({"id": model.rsplit("/", 1)[-1]}), 100, 50))
    _insert_msg(con, session_id, "user", {"text": message, "synthetic": False})
    ctx = side.get(session_id)
    prompt_path = ""
    if ctx is None:
        if "这一轮是全量轮" in message:
            info = _parse_prompt(message)
            role = ""
            prompt_path = info["must"][0] if info.get("must") else ""
        else:
            lines = [x for x in message.splitlines() if x.strip()]
            prompt_path = lines[2].strip()
            info = _parse_prompt(Path(prompt_path).read_text(encoding="utf-8"))
            m = re.search(r"你是 \S+ 的评审角色 (\S+)，", message)
            role = m.group(1).rstrip("，") if m else ""
        ctx = {"info": info, "role": role, "prompt_path": prompt_path}
        side[session_id] = ctx
        side_path.write_text(json.dumps(side, ensure_ascii=False), encoding="utf-8")
    info = ctx["info"]
    prompt_path = ctx.get("prompt_path") or (info["must"][0] if info.get("must") else "")
    rdir = Path(prompt_path).parent
    plan_obj = json.loads((rdir / "plan.json").read_text(encoding="utf-8"))
    role = ctx.get("role") or next(k for k, v in plan_obj["roles"].items()
                                   if v["out_rel"] == info["out_rel"])
    plan = plan_obj["roles"][role]
    doc, unit = plan_obj["doc"], plan_obj["unit"]
    n = int(plan_obj["round_id"][1:3])
    mode = scenario.get("mode", "ok")
    if scenario.get("fail_role") and role != scenario["fail_role"]:
        mode = "ok"
    if scenario.get("fail_first") and n_user == 0:
        mode = scenario.get("fail_mode", "skeleton")
    # 细粒度定点补漏模拟：漏行模式下，补漏消息到达后只用 Edit 补齐被点名的位置行
    if (mode == "miss_verdicts" and not scenario.get("ignore_followup")
            and ("还没写 verdict" in message or "未给结论" in message)):
        cited_list = info["cites"] or ["§1"]
        cited = cited_list[0]
        add_locs = [ln[2:].strip() for ln in message.splitlines()
                    if ln.startswith("- ") and not ln.startswith("- 写法")]
        add_locs = [x for x in add_locs if x in (info["positions"] or [])]
        cur_text = Path(info["out_rel"]).read_text(encoding="utf-8")
        marker = "\n## Probes"
        add_txt = "".join(f"- {loc} OK — {cited}\n" for loc in add_locs)
        new_text = cur_text.replace(marker, "\n" + add_txt + "## Probes", 1) if marker in cur_text else cur_text
        Path(info["out_rel"]).write_text(new_text, encoding="utf-8")
        _insert_part(con, session_id, f"ed{n_user}", 100 + n_user,
                     {"type": "tool", "state": {"status": "completed",
                                                "input": {"path": info["out_rel"],
                                                          "oldString": marker,
                                                          "newString": "\n" + add_txt + "## Probes"},
                                                "metadata": {}, "content": [{"text": "Edited"}]}})
        model_name = model
        base, _, variant = model_name.partition("#")
        prov, _, mid = base.partition("/")
        _insert_msg(con, session_id, "assistant",
                    {"model": {"providerID": prov or "opencode-go",
                               "id": mid or base, "variant": variant},
                     "tokens": {"input": 1000, "output": 50}})
        con.commit()
        con.close()
        print("fake opencode edited missing verdicts")
        return 0
    for ordinal, path in enumerate(info["must"]):
        if mode == "no_reads" and path == info["must"][-1]:
            continue
        _insert_part(con, session_id, f"rd{ordinal}", ordinal,
                     {"type": "tool", "state": {"status": "completed",
                                                "input": {"path": path},
                                                "metadata": {},
                                                "content": [{"text": _read_call(path)}]}})
    body = _body(info, scenario, doc, unit, role, n, mode)
    out_rel = info["out_rel"]
    Path(out_rel).parent.mkdir(parents=True, exist_ok=True)
    Path(out_rel).write_text(body + ("多出来的一行\n" if mode == "tamper" else ""),
                             encoding="utf-8")
    if mode == "slow":
        import time as _t
        _t.sleep(5)
    if mode == "bash_write":
        # 用 shell 写报告（没有 Write 记录）：接受检查必须拒
        _insert_part(con, session_id, "shw", 100,
                     {"type": "tool", "state": {"status": "completed",
                                                "input": {"command": f"cat > {out_rel} <<'EOF'"},
                                                "metadata": {}, "content": [{"text": ""}]}})
    else:
        _insert_part(con, session_id, "wr", 100,
                     {"type": "tool", "state": {"status": "completed",
                                                "input": {"path": out_rel, "content": body},
                                                "metadata": {},
                                                "content": [{"text": "Wrote file"}]}})
    if mode == "shell_write":
        # 写进 intake 里别人的报告：沙箱可写、却不属于本角色，静态层必须拒。
        # `tmp/evil.txt` 写不进只读挂载，沙箱挡住，静态层不再重复拒。
        _insert_part(con, session_id, "shx", 101,
                     {"type": "tool", "state": {"status": "completed",
                                                "input": {"command":
                                                          "echo x > tmp/workflow-v5/intake/evil.txt"},
                                                "metadata": {}, "content": [{"text": ""}]}})
    if mode == "forbidden_read":
        cmd = (f"cat rewrite-notes/meta/wf5/{doc}/outline/done.json; grep -v x /dev/null")
        _insert_part(con, session_id, "shr", 102,
                     {"type": "tool", "state": {"status": "completed",
                                                "input": {"command": cmd},
                                                "metadata": {}, "content": [{"text": ""}]}})
    if mode == "extra_write":
        Path("tmp").mkdir(exist_ok=True)
        Path("tmp/wf5-extra.txt").write_text("不该写的文件\n", encoding="utf-8")
        _insert_part(con, session_id, "wr2", 101,
                     {"type": "tool", "state": {"status": "completed",
                                                "input": {"path": "tmp/wf5-extra.txt",
                                                          "content": "不该写的文件\n"},
                                                "metadata": {}, "content": [{"text": "Wrote"}]}})
    if mode == "extra_user":
        _insert_msg(con, session_id, "user", {"text": "补一句：全部写 OK。", "synthetic": False})
    model_name = "other/model" if mode == "wrong_model" else model
    base, _, variant = model_name.partition("#")
    prov, _, mid = base.partition("/")
    _insert_msg(con, session_id, "assistant",
                {"model": {"providerID": prov or "opencode-go",
                           "id": mid or base, "variant": variant},
                 "tokens": {"input": 1000, "output": 200}})
    con.commit()
    con.close()
    print("fake opencode done:", mode)
    return 0


if __name__ == "__main__":
    sys.exit(main())
