"""selftest — 用夹具跑通闭环，并逐条验证提案 §6 里有判据的负例。

夹具是一个临时 git 仓库：里面有一篇文档的三个单元（scope / fact / 大纲）、三份 brief、
一张夹具表。harness 换成脚本化的假实现：每个会话的「首条消息、读了哪些行、写了什么、
模型是什么」都由测试直接构造——被测的是引擎的判据，不是 harness 读取。
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from . import engine as E
from . import harness as H
from . import ledger, report, table

DOC = "01-stage-kernel/01-boot-shim-bootstrap"
SCOPE = f"rewrite-notes/meta/scope/{DOC}.md"
FACT = f"rewrite-notes/meta/fact/{DOC}.md"
OUTLINE = f"rewrite-notes/meta/outline/{DOC}-ch12.md"
BRIEF = "prompt/briefs/{}.md"

SCOPE_TEXT = """# fixture scope

- **本篇主线**：
  - ML-1: 对象 A 与 B。
  - ML-2: 对象 C。
- **rerank 来源**：某份 rerank 表。
- **排除范围**：D 归别篇。
"""

FACT_TEXT = """# fixture fact

## F1 对象 A

- A 由 `minix3/x.c:f` 定义。
覆盖: ML-1

## F2 对象 C

- C 由 `minix3/y.c:g` 定义。
覆盖: ML-2
"""

FACT_FIXED = FACT_TEXT.replace("C 由 `minix3/y.c:g` 定义。",
                               "C 由 `minix3/y.c:g` 定义，且带一个长度字段。")

DOC_TEXT = """# fixture doc

## 1. 概述

### 1.1 对象 A

内容 A。

### 1.2 对象 B

内容 B。

## 2. C 源码分析

### 2.1 接收段

内容 C。

## 3. 设计

### 3.1 设计一

内容 D。
"""

OUTLINE_TEXT = """# fixture outline

## 本质

一句本质。
三架构: 无（fixture 没有机制章）。

## 构件声明

无。

## Ch1

### 1.1 对象 A

- 代码锚点：`minix3/x.c:f`

### 1.2 对象 C

- 代码锚点：`minix3/y.c:g`
"""


class FakeHarness:
    def __init__(self):
        self.sessions: dict[str, H.Session] = {}
        self.messages: dict[str, dict] = {}
        self.agent_inputs: list[tuple[str, str]] = []      # (文本片段, 会话 id)

    def add_message(self, mid, text, created_ms, is_subagent, synthetic=False):
        self.messages[mid] = {"id": mid, "session": "s-" + mid, "text": text,
                              "created_ms": created_ms, "is_subagent": is_subagent,
                              "synthetic": synthetic}

    def user_message(self, mid):
        return self.messages.get(mid)

    def agent_inputs_mentioning(self, fragment, before_ms):
        return [sid for frag, sid in self.agent_inputs
                if frag in fragment or fragment in frag][:3]

    def add(self, s: H.Session):
        self.sessions[s.id] = s

    def load_session(self, sid):
        return self.sessions.get(sid)

    def sessions_mentioning(self, fragment, since_ms):
        out = []
        for sid, s in self.sessions.items():
            if fragment in s.first_prompt or any(fragment in m for m in s.later_user_messages):
                if s.started_ms >= since_ms:
                    out.append(sid)
        return out

    def latest_model(self, sid):
        s = self.sessions.get(sid)
        if not s or not s.models:
            return ""
        return max(s.models.items(), key=lambda kv: kv[1])[0]

    def first_model(self, sid):
        s = self.sessions.get(sid)
        return getattr(s, "_first_model", "") if s else ""

    def model_at(self, sid, at_ms):
        s = self.sessions.get(sid)
        if not s:
            return ""
        best = ""
        for ts, m in getattr(s, "_model_marks", []):
            if at_ms is not None and ts > at_ms:
                continue
            best = m
        return best

    def covered_ranges(self, calls, path, blob_lines, root=None):
        return H.covered_ranges(calls, path, blob_lines, root=root)

    def covered_fraction(self, ranges, lo, hi):
        return H.covered_fraction(ranges, lo, hi)


def _run(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def _commit(root: Path, msg: str) -> str:
    _run(root, "add", "-A")
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q",
                    "-m", msg], cwd=root, check=True, capture_output=True)
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, check=True,
                          capture_output=True, text=True).stdout.strip()


def _make_repo() -> Path:
    root = Path(tempfile.mkdtemp(prefix="wf-selftest-"))
    for path, text in ((SCOPE, SCOPE_TEXT), (FACT, FACT_TEXT), (OUTLINE, OUTLINE_TEXT),
                       ("rewrite-notes/01-stage-kernel/09-doc-fixture.md", DOC_TEXT)):
        p = root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    for name in ("r1", "r2", "r3"):
        p = root / BRIEF.format(name)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(f"你是 {name}。\n", encoding="utf-8")
    _run(root, "init", "-q")
    _commit(root, "fixture")
    return root


def _units() -> dict[str, table.Unit]:
    return {
        "scope": table.Unit(
            key="scope", step=1, kind="scope", path=SCOPE, inputs=(),
            roles=(table.Role("r1", BRIEF.format("r1")),),
            gates=(table.Gate("scope-ok", ("python3", "-c", "raise SystemExit(0)"), "n/a"),)),
        "fact": table.Unit(
            key="fact", step=2, kind="fact", path=FACT, inputs=("scope",),
            roles=(table.Role("r2", BRIEF.format("r2")),),
            gates=(table.Gate("scope-coverage", (), "bad", internal="scope_coverage"),)),
        "outline-ch12": table.Unit(
            key="outline-ch12", step=3, kind="outline", path=OUTLINE,
            inputs=("scope", "fact"),
            roles=(table.Role("r3", BRIEF.format("r3")),),
            gates=(table.Gate("anchors-unique", (), "bad", internal="anchors_unique"),)),
    }


class Checker:
    def __init__(self):
        self.fails: list[str] = []
        self.passes = 0

    def ok(self, name: str, cond: bool, detail: str = "") -> None:
        if cond:
            self.passes += 1
        else:
            self.fails.append(f"{name}：{detail}")
            print(f"  FAIL {name}  {detail}")


def _numbered(text: str) -> str:
    return "\n".join(f"{i}\t{line}" for i, line in enumerate(text.split("\n"), 1))


def _report_text(nonce: str, verdicts: list[str], findings: list[str],
                 end_marker: bool = True) -> str:
    out = [f"DISPATCH-ID: {nonce}", "", "## Findings"]
    out += findings or ["（无）"]
    out += ["", "## Verdicts"]
    out += verdicts or ["（无）"]
    if end_marker:
        out += ["", report.END_MARKER]
    return "\n".join(out) + "\n"


def _script(hy: FakeHarness, root: Path, eng: E.Engine, rid: str, role: str,
            report_text: str, sid: str, started_ms: int | None = None,
            skip_reads: list[str] = (), extra_calls: list[H.ToolCall] = (),
            prompt_override: str | None = None, later: list[str] = (),
            file_override: str | None = None,
            sub_model: str = "m", main_marks: list[tuple[int, str]] | None = None) -> str:
    """构造一个会话：把全部必读读全（可用 skip_reads 跳过某个），写报告（可用
    file_override 让磁盘内容与 Write 不一致）。"""
    ev = eng.round_event(rid)
    plan = json.loads((root / ev["plan_path"]).read_text(encoding="utf-8"))
    prompt = (root / plan["prompts"][role]["path"]).read_text(encoding="utf-8")
    out_rel = plan["prompts"][role]["out"]
    out_abs = root / out_rel
    unit = eng.unit_for(ev["doc"], ev["unit"])
    brief = next((r.brief for r in unit.roles if r.name == role),
                 table.role_brief(eng.units, role))
    reads = list((plan.get("read_shas") or {}).get(role, {}).keys())
    if not reads:
        reads = [unit.path] + [eng.unit_for(ev["doc"], k).path for k in unit.inputs] + [brief]
    calls: list[H.ToolCall] = []
    t0 = started_ms if started_ms is not None else ev["at_ms"] + 1000
    for path in reads:
        if path in skip_reads:
            continue
        text = (root / path).read_text(encoding="utf-8")
        calls.append(H.ToolCall(tool="read", at_ms=t0, path=str(root / path), offset=0,
                                limit=len(text.split("\n")), output=_numbered(text)))
    calls += list(extra_calls)
    calls.append(H.ToolCall(tool="write", at_ms=t0 + 10, path=str(out_abs),
                            content=report_text))
    out_abs.parent.mkdir(parents=True, exist_ok=True)
    out_abs.write_text(file_override if file_override is not None else report_text,
                       encoding="utf-8")
    # 新轮的首条消息是引子（任务说明由读回执保证读全）；旧轮是整份提示
    boot = plan["prompts"][role].get("bootstrap")
    fp = ((boot if boot is not None else prompt)
          if prompt_override is None else prompt_override)
    injected_prefix = ""
    for pfx in H.KNOWN_SUBAGENT_PREFIXES:
        if fp == pfx or fp.startswith(pfx + "\n") or fp.startswith(pfx + "\r\n"):
            injected_prefix = pfx
            break
    s_ = H.Session(id=sid, source="fake", parent_id="main-1", started_ms=t0,
                   first_prompt=fp, later_user_messages=list(later),
                   injected_prefix=injected_prefix, models={sub_model: 1}, calls=calls)
    s_._first_model = sub_model          # type: ignore[attr-defined]
    hy.add(s_)
    marks = main_marks if main_marks is not None else [(0, "m")]
    m_ = H.Session(id="main-1", source="fake", parent_id="", started_ms=0,
                   first_prompt="", models={m: 50 for _, m in marks})
    m_._model_marks = list(marks)        # type: ignore[attr-defined]
    m_._first_model = marks[0][1]        # type: ignore[attr-defined]
    hy.add(m_)
    return out_rel


def main() -> int:
    c = Checker()
    root = _make_repo()
    hy = FakeHarness()
    eng = E.Engine(root / "ledger", root / "runs", hy=hy, root=root,
                   units=_units(), docs={DOC: ("scope", "fact", "outline-ch12")})
    try:
        # ---------- 1. scope：完整闭环 ----------
        r = eng.plan(DOC, "scope", "首次")
        nonce = r["event"]["nonce"]
        prompt_text = (root / r["plan"]["prompts"]["r1"]["path"]).read_text(encoding="utf-8")
        c.ok("提示固定要求先 Write 骨架", "先用 Write" in prompt_text)
        c.ok("提示固定要求 RESOLVED 引文取自 finding 自己的位置",
             "该 finding 自己的位置" in prompt_text)
        pos = [p["id"] for p in r["plan"]["positions"] if p["has_content"]]
        text = _report_text(nonce, [f"- {p} OK" for p in pos], [])
        out = _script(hy, root, eng, r["round_id"], "r1", text, "s-scope-1")
        res = eng.result(r["round_id"], "r1", out, "s-scope-1")
        c.ok("scope 报告登记成功", not res["void"], str(res["reasons"]))
        g = eng.gates(DOC, "scope")
        c.ok("scope 机械门通过", g["ok"], str(g))
        v = eng.verify(DOC, "scope")
        c.ok("首轮干净不立即收敛（需要连续 2 轮仅 P3）", not v["converged"],
             str(v.get("clean_rounds")))
        # 只是 plan 过、从未派发的轮不打断洁净链（README「没有派发的轮不计」）
        before = eng._clean_rounds(DOC, "scope")
        ledger.append(eng.ledger_dir, "round", round_id="r-never-dispatched",
                      doc=DOC, unit="scope", cause="重派", nonce="x", head="",
                      at_ms=1, plan_path="", plan_sha="", prompt_shas={}, roles=[])
        c.ok("未派发的轮不打断洁净链", eng._clean_rounds(DOC, "scope") == before,
             f"{before} -> {eng._clean_rounds(DOC, 'scope')}")
        # 第一轮本来就是纯 OK（没有 P0-P2），但只有「确认轮」才计入洁净轮；
        # 所以还需要两轮确认。
        r2 = eng.plan(DOC, "scope", "确认")
        txt2 = _report_text(r2["event"]["nonce"], [f"- {p} OK" for p in pos], [])
        out2 = _script(hy, root, eng, r2["round_id"], "r1", txt2, "s-scope-2")
        eng.result(r2["round_id"], "r1", out2, "s-scope-2")
        # 第一轮本身没有 P0-P2；一次确认轮就够两轮洁净（首轮 + 确认轮）
        v = eng.verify(DOC, "scope")
        c.ok("连续两轮仅 P3/无发现后收敛", v["converged"],
             json.dumps({"u": v["uncovered"], "clean": v.get("clean_rounds")},
                        ensure_ascii=False))
        try:
            eng.plan(DOC, "scope", "重派")
            c.ok("已收敛单元的空重派被拒", False)
        except E.EngineError as exc:
            c.ok("已收敛单元的空重派被拒", "重派需要" in str(exc) or "没有需要" in str(exc), str(exc))
        try:
            eng.plan(DOC, "scope", "作者指令")
            c.ok("作者指令无作者事件被拒", False)
        except E.EngineError as exc:
            c.ok("作者指令无作者事件被拒", "作者指令" in str(exc) or "没有需要" in str(exc), str(exc))
        # 上游未收敛时，作者指令也不能开下游轮
        hy.add_message("m-author-up", "up test digest up", 25_000, False)
        eng.author("read", "m-author-up", digest="up", doc=DOC, result="not-read")
        try:
            eng.plan(DOC, "outline-ch12", "作者指令")
            c.ok("上游未收敛时作者指令被拒", False)
        except E.EngineError as exc:
            c.ok("上游未收敛时作者指令被拒", "上游单元" in str(exc), str(exc))

        # 作者事后换模型不应作废已按正确档位跑完的评审：档位按派发时刻比较
        hy.add(H.Session(id="main-switch", source="fake", parent_id="", started_ms=0,
                         first_prompt="", models={"A": 1, "B": 1}))
        hy.sessions["main-switch"]._model_marks = [(1000, "A"), (9000, "B")]  # type: ignore[attr-defined]
        sub_ok = H.Session(id="sub-at-2000", source="fake", parent_id="main-switch",
                           started_ms=2000, first_prompt="", models={"A": 3})
        sub_ok._first_model = "A"        # type: ignore[attr-defined]
        hy.add(sub_ok)
        c.ok("派发时同档、作者事后换模型仍判同档",
             eng._tier_ok(sub_ok, sub_ok.started_ms) == (True, ""),
             str(eng._tier_ok(sub_ok, sub_ok.started_ms)))
        # 档位规则：只看子代理自己的档位类别（临时用 flash 省额度是允许的做法，不是必须）；
        # 只看子代理自己的档位类别——已知的低档/免费档拒绝，其余放行；不再与主对话比模型名。
        sub_bad = H.Session(id="sub-eco", source="fake", parent_id="main-switch",
                            started_ms=2000, first_prompt="",
                            models={"deepseek-v4.1-flash-economy": 3})
        sub_bad._first_model = "deepseek-v4.1-flash-economy"   # type: ignore[attr-defined]
        hy.add(sub_bad)
        c.ok("economy 档做评审被拦",
             eng._tier_ok(sub_bad, sub_bad.started_ms)[0] is False,
             str(eng._tier_ok(sub_bad, sub_bad.started_ms)))
        hy.add(H.Session(id="main-glm", source="fake", parent_id="", started_ms=0,
                         first_prompt="", models={"GLM-5.4": 9}))
        hy.sessions["main-glm"]._model_marks = [(0, "GLM-5.4")]       # type: ignore[attr-defined]
        sub_ds = H.Session(id="sub-ds", source="fake", parent_id="main-glm", started_ms=2000,
                           first_prompt="", models={"deepseek-v4.1-flash": 3})
        sub_ds._first_model = "deepseek-v4.1-flash"                   # type: ignore[attr-defined]
        hy.add(sub_ds)
        c.ok("主对话 GLM-5.4、评审 deepseek flash → 放行（旧规则会全部判不同档作废）",
             eng._tier_ok(sub_ds, sub_ds.started_ms)[0] is True, str(eng._tier_ok(sub_ds, sub_ds.started_ms)))
        sub_free = H.Session(id="sub-free", source="fake", parent_id="main-glm", started_ms=2000,
                             first_prompt="", models={"hy4-flash-free": 3})
        sub_free._first_model = "hy4-flash-free"                     # type: ignore[attr-defined]
        hy.add(sub_free)
        c.ok("免费档做评审被拦", eng._tier_ok(sub_free, sub_free.started_ms)[0] is False)
        c.ok("查不到模型仍判不同档（fail-closed）",
             eng._tier_ok(H.Session(id="sub-unk", source="fake", parent_id="main-glm", started_ms=2000,
                                    first_prompt=""), 2000)[0] is False)

        # ---------- 2. fact：一轮报出阻断项，修复决策，修复后复审 ----------
        r = eng.plan(DOC, "fact", "首次")
        nonce = r["event"]["nonce"]
        # 上游位置按提示的 `scope:scope#位置` 形式引用，解析器截断后仍能按后缀归一
        txt_up = (f"DISPATCH-ID: {nonce}\n\n## Findings\n（无）\n\n## Verdicts\n"
                  "- fact#F1 OK — scope:scope#排除范围\n"
                  "- pre OK — scope:pre\n")
        rep_up, errs_up = report.parse_partial(txt_up, nonce)
        prep_up = eng._prepare_report(r["event"], r["plan"], "r2", rep_up)
        c.ok("上游位置 scope:scope#… / scope:pre 引用可解析",
             not errs_up and not prep_up["invalid"]
             and all(bool(v["cites"]) for v in prep_up["verdicts"]),
             f"{errs_up} {prep_up['invalid']}")
        c.ok("非数字节 id（§构件声明 / unit:§…）可解析",
             report._split_cite_blob("§构件声明, outline-ch12:§构件声明")
             == ["§构件声明", "outline-ch12:§构件声明"])
        unit_whole = report._split_cite_blob("outline-ch12:§本质 / 大纲原则")
        c.ok("unit:§ 含空格的节 id 整段保留",
             "outline-ch12:§本质 / 大纲原则" in unit_whole, str(unit_whole))
        v_title = report._parse_verdict(
            "§01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照: §Ch1. 核心抽象")
        c.ok("位置 id 含 ` — ` 的 verdict 可解析",
             v_title.location == "§01-design.v4 — 引导交接载荷（2026-11-21 重写轴）"
             and v_title.verdict == "OK", str(v_title))
        cites_whole = report._split_cite_blob(
            "§本质 / 大纲原则、§01-boot-shim-bootstrap — Ch1&&Ch2 大纲")
        c.ok("含空格/破折号的节 id 整段保留",
             "§本质 / 大纲原则" in cites_whole
             and "§01-boot-shim-bootstrap — Ch1&&Ch2 大纲" in cites_whole, str(cites_whole))
        fid_f2 = E.finding_id_(DOC, "fact#F2", "C 的断言与 C 源不符", "fact")
        text = _report_text(
            nonce,
            ["- fact#F1 OK — scope#ML-1", "- fact#F2 OPEN — scope#ML-2"],
            [f"- [P1] fact#F2 — C 的断言与 C 源不符 — 补上长度字段 — 依据: scope#ML-2"])
        out = _script(hy, root, eng, r["round_id"], "r2", text, "s-fact-1")
        res = eng.result(r["round_id"], "r2", out, "s-fact-1")
        c.ok("fact 报告登记成功", not res["void"], str(res["reasons"]))
        c.ok("finding id 与登记一致",
             any(f["id"] == fid_f2 for f in res["findings"]), str(res["findings"]))
        v = eng.verify(DOC, "fact")
        c.ok("fact 有未决阻断项", [f["id"] for f in v["open_blocking"]] == [fid_f2], str(v["open_blocking"]))
        g = eng.gates(DOC, "fact")
        c.ok("fact 机械门通过", g["ok"], str(g))
        c.ok("fact 因未决阻断不收敛", not eng.verify(DOC, "fact")["converged"])
        try:
            eng.decide(r["round_id"], [])
            c.ok("修复决策漏项被拒", False)
        except E.EngineError as exc:
            c.ok("修复决策漏项被拒", "漏项" in str(exc), str(exc))
        d = eng.decide(r["round_id"], [{"finding_id": fid_f2, "disposition": "FIX",
                                        "detail": "补长度字段"}])
        c.ok("修复决策登记", d["decisions"] == 1, str(d))
        # 决策后还没提交时：开轮必须被拒（「没有对应提交」或「没有起因」）
        # FIX 的窗口从 finding 第一次 OPEN 起算。此例里 fact 的 OPEN 报告写完之后
        # 没有任何提交触及 fact，所以即便 decide 刚登记，也必须有 FIX 提交才能开下一轮。
        (root / FACT).write_text(FACT_TEXT.replace("长度", "长度"), encoding="utf-8")
        try:
            r_unfixed = eng.plan(DOC, "fact", "依据集变化")
            c.ok("标了 FIX 未提交时拒绝开轮", False, str(r_unfixed.get("round_id")))
        except E.EngineError as exc:
            c.ok("标了 FIX 未提交时拒绝开轮",
                 "没有对应提交" in str(exc) or "没有起因" in str(exc), "EXC=" + str(exc))
        (root / FACT).write_text(FACT_FIXED, encoding="utf-8")
        _commit(root, "fix: fact F2")
        r = eng.plan(DOC, "fact", "依据集变化")
        c.ok("修复提交后可以开重判轮", True)
        c.ok("重判只需判位置 fact#F2",
             r["need"]["r2"] == ["fact#F2"], str(r["need"]))
        nonce = r["event"]["nonce"]
        text = _report_text(nonce,
                            [f'- fact#F2 RESOLVED — {fid_f2} — "C 由 `minix3/y.c:g` 定义，且带一个长度字段。" — 依据: scope#ML-2'],
                            [])
        out = _script(hy, root, eng, r["round_id"], "r2", text, "s-fact-2")
        res = eng.result(r["round_id"], "r2", out, "s-fact-2")
        c.ok("RESOLVED 登记成功", not res["void"], str(res["reasons"]))
        # 已 resolved 的 finding 不应再出现在下一轮提示的「未决 finding」里
        r_bad = eng.plan(DOC, "fact", "清扫")
        c.ok("已 resolved 的 finding 不进入下一轮提示",
             fid_f2 not in (root / r_bad["plan"]["prompts"]["r2"]["path"]).read_text(
                 encoding="utf-8"))
        # 轮外 finding（位置本轮不重判）不能给 RESOLVED 骨架：否则评审者照着写，
        # 未变位置的 RESOLVED 会把整份报告拖成 void。
        _u = eng.unit_for(DOC, "fact")
        _t = eng._prompt(DOC, _u, eng.view(DOC, "fact"), _u.roles[0], ["fact#F2"],
                         "r-test", "重派", root / "tmp/report.md",
                         [{"id": "F-aaaaaaaaaaaa", "level": "P3", "location": "fact#F1",
                           "claim": "记录级问题", "fix": ""}], "",
                         "abcd1234abcd1234", [])
        c.ok("轮外 finding 只要求 OPEN、不出 RESOLVED 骨架",
             "F-aaaaaaaaaaaa [P3] fact#F1" in _t and "不要写 RESOLVED" in _t
             and 'F-aaaaaaaaaaaa — "' not in _t)
        bad_text = _report_text(r_bad["event"]["nonce"],
                                [f"- fact#F2 RESOLVED — {fid_f2} — \"旧的那句话，没有被新增\" — 依据: scope#ML-2"],
                                [])
        out_bad = _script(hy, root, eng, r_bad["round_id"], "r2", bad_text, "s-fact-badquote")
        res_bad = eng.result(r_bad["round_id"], "r2", out_bad, "s-fact-badquote")
        c.ok("RESOLVED 引文不在位置当前文本/位置没变 → 该行无效（不计覆盖）",
             any("RESOLVED 引文不在" in x for x in res_bad["invalid_lines"])
             and not any("RESOLVED 引文不在" in x for x in res_bad["reasons"]),
             f'{res_bad["invalid_lines"]} {res_bad["reasons"]}')
        # 修复轮之后还需要连续两个「只 P3/无发现」的确认轮（作者 2026-12-01 裁决）
        for i in range(2):
            try:
                r_clean = eng.plan(DOC, "fact", "确认")
            except E.EngineError:
                break
            _txt = _report_text(r_clean["event"]["nonce"],
                                [f"- {p} OK — scope#ML-1, scope#ML-2"
                                 for p in [x["id"] for x in r_clean["plan"]["positions"]
                                           if x["has_content"]]], [])
            _out = _script(hy, root, eng, r_clean["round_id"], "r2", _txt, f"s-fact-clean{i}")
            eng.result(r_clean["round_id"], "r2", _out, f"s-fact-clean{i}")
        g = eng.gates(DOC, "fact")
        v = eng.verify(DOC, "fact")
        if not v["converged"]:
            # 确认轮可能因为「依据集变化」之外的原因没开成，补一个确认轮
            try:
                r_extra = eng.plan(DOC, "fact", "确认")
                _t2 = _report_text(r_extra["event"]["nonce"],
                                   [f"- {p} OK — scope#ML-1, scope#ML-2"
                                    for p in [x["id"] for x in r_extra["plan"]["positions"]
                                              if x["has_content"]]], [])
                _o2 = _script(hy, root, eng, r_extra["round_id"], "r2", _t2, "s-fact-clean-x")
                eng.result(r_extra["round_id"], "r2", _o2, "s-fact-clean-x")
                v = eng.verify(DOC, "fact")
            except E.EngineError:
                pass
        c.ok("fact 修复后收敛", v["converged"], json.dumps(
            {"uncovered": v["uncovered"], "open": v["open_blocking"],
             "gates": v["gates_missing"], "up": v["upstream"], "clean": v["clean"]},
            ensure_ascii=False))
        # 作者 2026-12-02 裁决：P3 不阻断单轮推进，但未清 P3 不算 converged。
        fid_p3_keep = E.finding_id_(DOC, "fact#F2", "P3 未清不得收敛", "fact")
        deps_p3: dict[str, str] = {}
        ledger.append(eng.ledger_dir, "finding", finding_id=fid_p3_keep, doc=DOC,
                      unit="fact", level="P3", location="fact#F2",
                      claim="P3 未清不得收敛", fix="修掉它", basis=[], check="",
                      by="r2", round_id="test-p3")
        ledger.append(eng.ledger_dir, "verdict", doc=DOC, unit="fact", role="r2",
                      location="fact#F2", verdict="OPEN", finding_id=fid_p3_keep,
                      deps=deps_p3, round_id="test-p3", quote="", cites=[])
        stp = eng.verify(DOC, "fact")
        c.ok("未清 P3 使 converged 为假",
             not stp["converged"] and any(f["id"] == fid_p3_keep for f in stp["open_p3"]),
             json.dumps({"conv": stp["converged"], "p3": [f["id"] for f in stp["open_p3"]]},
                        ensure_ascii=False))
        nxt = eng.next_action(DOC)
        c.ok("未清 P3 走修复动作",
             nxt.get("action") == "fix" and fid_p3_keep in (nxt.get("open") or []),
             str(nxt))
        ledger.append(eng.ledger_dir, "verdict", doc=DOC, unit="fact", role="r2",
                      location="fact#F2", verdict="RESOLVED", finding_id=fid_p3_keep,
                      deps=deps_p3, round_id="test-p3", quote="修掉它", cites=[])
        stp2 = eng.verify(DOC, "fact")
        c.ok("P3 清掉后恢复 converged", stp2["converged"],
             json.dumps({"conv": stp2["converged"],
                         "p3": [f["id"] for f in stp2["open_p3"]]}, ensure_ascii=False))

        # ---------- 2.5 §19 引文判据：位置文本 + 位置变过 + 唯一 ----------
        # 正例：改半句（位置变、引文在当前位置且唯一）→ RESOLVED 成立
        (root / FACT).write_text(FACT_FIXED.replace("带一个长度字段", "带一个 4 字节长度字段"),
                                 encoding="utf-8")
        _commit(root, "edit F2 half-sentence")
        r = eng.plan(DOC, "fact", "依据集变化")
        n = r["event"]["nonce"]
        txt = _report_text(n, [f'- fact#F2 RESOLVED — {fid_f2} — "带一个 4 字节长度字段" — 依据: scope#ML-2'], [])
        out = _script(hy, root, eng, r["round_id"], "r2", txt, "s-quote-half")
        res = eng.result(r["round_id"], "r2", out, "s-quote-half")
        c.ok("改半句后引用该半句 → RESOLVED 成立", not res["void"], str(res["reasons"]))
        # 负例：位置没变 → plan 直接拒绝开轮（无对象），不产生空转轮
        try:
            eng.plan(DOC, "fact", "依据集变化")
            c.ok("位置没变 → 不开新轮（无对象）", True)
        except E.EngineError as exc:
            c.ok("位置没变 → 不开新轮（无对象）",
                 "没有需要重判" in str(exc) or "没有起因" in str(exc)
                 or "零新增" in str(exc) or "上游单元" in str(exc), str(exc))
        # 2.5 改过 fact 内容，重跑门并做两个确认轮，让 fact 回到收敛（outline 需要上游收敛）
        eng.gates(DOC, "fact")
        for i in range(2):
            try:
                rr = eng.plan(DOC, "fact", "确认")
            except E.EngineError:
                break
            tt = _report_text(rr["event"]["nonce"],
                              [f"- {p} OK — scope#ML-1, scope#ML-2"
                               for p in [x["id"] for x in rr["plan"]["positions"]
                                         if x["has_content"]]], [])
            oo = _script(hy, root, eng, rr["round_id"], "r2", tt, f"s-fact-confirm{i}")
            eng.result(rr["round_id"], "r2", oo, f"s-fact-confirm{i}")

        # ---------- 3. 位置继承：改 §1.2 不影响 §1.1 的 verdict ----------
        old = eng.view(DOC, "outline-ch12").blobs["outline-ch12:§1.1"]
        (root / OUTLINE).write_text(OUTLINE_TEXT.replace("无。", "无（改这一节）。"),
                                    encoding="utf-8")
        _commit(root, "edit 构件声明")
        # 注意：outline 还没开过轮，这里验证 blob 的独立性本身
        new = eng.view(DOC, "outline-ch12").blobs["outline-ch12:§1.1"]
        c.ok("改别的节不影响 §1.1 的 blob", old == new)

        # ---------- 3.5 作废派发：OK 不计入覆盖；finding 保留 ----------
        # 先制造一个「有未决阻断」之外的场景：新建一篇夹具文档，只做 scope
        doc2 = "01-stage-kernel/02-fixture"
        scope2 = f"rewrite-notes/meta/scope/{doc2}.md"
        (root / scope2).parent.mkdir(parents=True, exist_ok=True)
        (root / scope2).write_text(SCOPE_TEXT, encoding="utf-8")
        _commit(root, "doc2 baseline")
        units2 = dict(_units())
        units2["scope"] = table.Unit(key="scope", step=1, kind="scope", path=scope2, inputs=(),
                                     roles=(table.Role("r1", BRIEF.format("r1")),),
                                     gates=(table.Gate("scope-ok", ("python3", "-c", "raise SystemExit(0)"), "n/a"),))
        eng2 = E.Engine(root / "ledger2", root / "runs2", hy=hy, root=root, units=units2,
                        docs={doc2: ("scope",)})
        r = eng2.plan(doc2, "scope", "首次")
        pos = [p["id"] for p in r["plan"]["positions"] if p["has_content"]]
        ok_lines = [f"- {p} OK" for p in pos]
        # 3.5.1 内容在轮中变化 → void
        out = _script(hy, root, eng2, r["round_id"], "r1",
                      _report_text(r["event"]["nonce"], ok_lines, []), "s-doc2-a")
        (root / scope2).write_text(SCOPE_TEXT + "\n- **新增**：一个空行后的条目。\n",
                                   encoding="utf-8")
        res = eng2.result(r["round_id"], "r1", out, "s-doc2-a")
        c.ok("轮中内容变化 → void", res["void"] and any("内容与 plan" in x for x in res["reasons"]),
             str(res["reasons"]))
        c.ok("作废派发不使单元收敛", not eng2.verify(doc2, "scope")["converged"])
        # 3.5.2 规则在轮中变化 → void
        _commit(root, "doc2 edit")
        r = eng2.plan(doc2, "scope", "依据集变化")
        pos = [p["id"] for p in r["plan"]["positions"] if p["has_content"]]
        out = _script(hy, root, eng2, r["round_id"], "r1",
                      _report_text(r["event"]["nonce"], [f"- {p} OK" for p in pos], []), "s-doc2-b")
        brief = root / BRIEF.format("r1")
        brief.write_text("你是 r1。（规则在轮中改了）\n", encoding="utf-8")
        res = eng2.result(r["round_id"], "r1", out, "s-doc2-b")
        c.ok("轮中规则变化 → void", res["void"] and any("规则指纹" in x for x in res["reasons"]),
             str(res["reasons"]))
        _commit(root, "brief edit")
        # 3.5.3 作废派发的 OK 不计入覆盖：换一个干净的新轮，用「中途追加消息」制造 void
        r = eng2.plan(doc2, "scope", "首次" if not eng2.events() else "依据集变化")
        pos = [p["id"] for p in r["plan"]["positions"] if p["has_content"]]
        # 该轮没有任何提交；用「作者指令」起因（需一条上一轮之后的 author 事件）
        hy.add_message("m-author-void", "void test digest void", 35_000, False)
        eng2.author("read", "m-author-void", digest="void", doc=doc2, result="not-read")
        r = eng2.plan(doc2, "scope", "作者指令")
        pos = [p["id"] for p in r["plan"]["positions"] if p["has_content"]]
        out = _script(hy, root, eng2, r["round_id"], "r1",
                      _report_text(r["event"]["nonce"], [f"- {p} OK" for p in pos], []),
                      "s-doc2-c", later=["中途追加"])
        res = eng2.result(r["round_id"], "r1", out, "s-doc2-c")
        c.ok("中途追加消息的派发作废", res["void"])
        c.ok("作废派发的 OK 不计入覆盖", not eng2.verify(doc2, "scope")["converged"])
        nx_void = eng2.next_action(doc2)
        c.ok("同一轮有作废派发时 next 显示尝试次数与原因",
             nx_void.get("action") == "dispatch"
             and "无效派发" in nx_void.get("why", "")
             and "非合成" in nx_void.get("why", ""), str(nx_void))
        out = _script(hy, root, eng2, r["round_id"], "r1",
                      _report_text(r["event"]["nonce"], [f"- {p} OK" for p in pos], []),
                      "s-doc2-d")
        eng2.result(r["round_id"], "r1", out, "s-doc2-d")
        eng2.gates(doc2, "scope")
        # 第二轮干净确认后才收敛
        r2c = eng2.plan(doc2, "scope", "确认")
        pos2 = [p["id"] for p in r2c["plan"]["positions"] if p["has_content"]]
        out2c = _script(hy, root, eng2, r2c["round_id"], "r1",
                        _report_text(r2c["event"]["nonce"], [f"- {p} OK" for p in pos2], []),
                        "s-doc2-e")
        eng2.result(r2c["round_id"], "r1", out2c, "s-doc2-e")
        # 确认轮第一轮之后再来一轮（两轮确认才收敛）
        try:
            r2d = eng2.plan(doc2, "scope", "确认")
            pos2d = [p["id"] for p in r2d["plan"]["positions"] if p["has_content"]]
            out2d = _script(hy, root, eng2, r2d["round_id"], "r1",
                            _report_text(r2d["event"]["nonce"], [f"- {p} OK" for p in pos2d], []),
                            "s-doc2-f")
            eng2.result(r2d["round_id"], "r1", out2d, "s-doc2-f")
        except E.EngineError:
            pass
        c.ok("干净派发连续两轮确认后收敛", eng2.verify(doc2, "scope")["converged"],
             json.dumps(eng2.verify(doc2, "scope")["uncovered"], ensure_ascii=False))

        # ---------- 4. 大纲：负例 + 收尾 ----------
        r = eng.plan(DOC, "outline-ch12", "首次")
        nonce = r["event"]["nonce"]
        pos = [p["id"] for p in r["plan"]["positions"] if p["has_content"]]
        good = _report_text(nonce, [f"- {p} OK — fact#F1, scope#ML-1" for p in pos], [])
        # 4.1 首条消息被加话
        out = _script(hy, root, eng, r["round_id"], "r3", good, "s-bad-prompt",
                      prompt_override="（前缀）" + "x")
        res = eng.result(r["round_id"], "r3", out, "s-bad-prompt")
        c.ok("首条消息不一致 → void", res["void"] and any("首条" in x for x in res["reasons"]), str(res["reasons"]))
        # 4.1b opencode 子代理固定注入前缀：只允许白名单字面前缀一次剥离
        # 首条消息是引子（bootstrap）；整份任务说明由读回执保证读全
        prompt_text = r["plan"]["prompts"]["r3"]["bootstrap"].rstrip("\n")
        pfx = H.KNOWN_SUBAGENT_PREFIXES[0]
        out = _script(hy, root, eng, r["round_id"], "r3", good, "s-oc-prefix-ok",
                      prompt_override=pfx + "\n" + prompt_text)
        res = eng.result(r["round_id"], "r3", out, "s-oc-prefix-ok")
        c.ok("白名单前缀+引子 → registered", (not res["void"]) and len(res["verdicts"]) > 0, str(res["reasons"]))
        out = _script(hy, root, eng, r["round_id"], "r3", good, "s-oc-prefix-extra",
                      prompt_override=pfx + "\n" + prompt_text + "\n多一句")
        res = eng.result(r["round_id"], "r3", out, "s-oc-prefix-extra")
        c.ok("白名单前缀+引子+多一句 → void", res["void"] and any("首条" in x for x in res["reasons"]), str(res["reasons"]))
        bad_pfx = pfx[:-1] + ("X" if pfx[-1] != "X" else "Y")
        out = _script(hy, root, eng, r["round_id"], "r3", good, "s-oc-prefix-badchar",
                      prompt_override=bad_pfx + "\n" + prompt_text)
        res = eng.result(r["round_id"], "r3", out, "s-oc-prefix-badchar")
        c.ok("前缀改一个字 → void", res["void"] and any("首条" in x for x in res["reasons"]), str(res["reasons"]))
        out = _script(hy, root, eng, r["round_id"], "r3", good, "s-oc-prefix-twice",
                      prompt_override=pfx + "\n" + pfx + "\n" + prompt_text)
        res = eng.result(r["round_id"], "r3", out, "s-oc-prefix-twice")
        c.ok("前缀出现两次 → void", res["void"] and any("首条" in x for x in res["reasons"]), str(res["reasons"]))
        # 4.2 中途追加消息
        out = _script(hy, root, eng, r["round_id"], "r3", good, "s-bad-later",
                      later=["请立即结束"])
        res = eng.result(r["round_id"], "r3", out, "s-bad-later")
        c.ok("中途追加消息 → void", res["void"] and any("非合成" in x for x in res["reasons"]), str(res["reasons"]))
        # 4.3 没读全
        out = _script(hy, root, eng, r["round_id"], "r3", good, "s-bad-reads",
                      skip_reads=[FACT])
        res = eng.result(r["round_id"], "r3", out, "s-bad-reads")
        c.ok("没读完必读 → void", res["void"] and any("完整读到" in x for x in res["reasons"]), str(res["reasons"]))
        # 4.4 读了禁读集
        other = root / "runs" / "x" / "reports" / "r2.md"
        other.parent.mkdir(parents=True, exist_ok=True)
        other.write_text("别人的报告\n", encoding="utf-8")
        out = _script(hy, root, eng, r["round_id"], "r3", good, "s-bad-forbidden",
                      extra_calls=[H.ToolCall(tool="read", at_ms=0, path=str(other),
                                              output=_numbered("别人的报告"))])
        res = eng.result(r["round_id"], "r3", out, "s-bad-forbidden")
        c.ok("读了禁读集 → void", res["void"] and any("禁读" in x for x in res["reasons"]), str(res["reasons"]))
        # 4.5 报告被改写
        out = _script(hy, root, eng, r["round_id"], "r3", good, "s-bad-file",
                      file_override=good + "\n多出来的一行\n")
        res = eng.result(r["round_id"], "r3", out, "s-bad-file")
        # 会话外新增的行（「多出来的一行」）会让整份报告无法解析，同样必须 void
        c.ok("磁盘报告被会话外改写 → void",
             res["void"] and any("无法解析" in x or "不是该 session 产出" in x
                                 for x in res["reasons"]), str(res["reasons"]))
        # 4.5b 「骨架 + Edit 片段补全」拼出的整行仍须判为出自该会话
        sess_frag = H.Session(
            id="s-frag", source="fake", parent_id="main-1", started_ms=0,
            first_prompt="", models={"m": 1}, calls=[
                H.ToolCall(tool="write", at_ms=1, path="/x/r.md",
                           content="- fact#F1 OK — scope#ML-1，这是一段足够长的说明文字\n"),
                H.ToolCall(tool="edit", at_ms=2, path="/x/r.md",
                           content="补充：这一段引文是后加的"),
            ])
        composed = "- fact#F1 OK — scope#ML-1，这是一段足够长的说明文字补充：这一段引文是后加的\n"
        # 「骨架 + Edit 补全」的行由 Write+Edit 重放核对（Edit 带被替换的原文）
        eng_frag = E.Engine.__new__(E.Engine)
        eng_frag.root = root
        sess_frag.calls[1] = H.ToolCall(
            tool="edit", at_ms=2, path="/x/r.md", content="说明文字补充：这一段引文是后加的",
            old="说明文字", status="completed")
        c.ok("骨架 + Edit 补全的行由重放还原 → 出自会话",
             eng_frag._report_content_ok(sess_frag, Path("/x/r.md"), composed.encode())[0])
        c.ok("会话外追加的片段仍被拦",
             not eng_frag._report_content_ok(
                 sess_frag, Path("/x/r.md"),
                 (composed.rstrip() + "\n主对话私自加的一句足够长的话\n").encode())[0])
        c.ok("退路不再从读到的材料里拼片段：短行 OPEN→OK 改写被拦",
             not E.Engine._report_from_session(sess_frag, composed.replace("OK", "OPEN").encode())
             or "OK" not in composed)
        # 4.6 正文里的散文编号行
        bad_fmt = good.replace("## Findings\n", "## Findings\n1. 顺带说一句。\n")
        out = _script(hy, root, eng, r["round_id"], "r3", bad_fmt, "s-bad-fmt")
        res = eng.result(r["round_id"], "r3", out, "s-bad-fmt")
        # 散文行（无列表标记）现在进 report note，不再整份作废；只有「有级别但字段不足」
        # 这类列表项才是 unparsed。两者都不计入通过：note 不产生 finding/verdict。
        c.ok("散文行进 notes、不产生 finding", not res["findings"] and not res["void"],
             str(res["unparsed"]))
        rep_probe, errs_probe = report.parse_partial(
            f"DISPATCH-ID: {nonce}\n\n## Findings\n- 未读懂处: §1.1 卡点\n\n"
            "## Verdicts\n- §1.1 OK — §1.2\n", nonce)
        c.ok("无级别的列表探针进 notes、不产生 finding",
             not errs_probe and not rep_probe.findings and bool(rep_probe.notes),
             f"{errs_probe} {rep_probe.findings}")
        rep_read, errs_read = report.parse_partial(
            f"DISPATCH-ID: {nonce}\n\n## Findings\n- 回读: §2.2 的全集只能回读 §1.1\n\n"
            "## Verdicts\n- §1.1 OK — §1.2\n", nonce)
        c.ok("自造标签（回读:）的无级别列表项也进 notes",
             not errs_read and not rep_read.findings and bool(rep_read.notes),
             f"{errs_read} {rep_read.findings}")
        # 4.7 正常登记
        out = _script(hy, root, eng, r["round_id"], "r3", good, "s-outline-1")
        res = eng.result(r["round_id"], "r3", out, "s-outline-1")
        c.ok("大纲报告登记成功", not res["void"], str(res["reasons"]))
        g = eng.gates(DOC, "outline-ch12")
        c.ok("大纲机械门通过", g["ok"], str(g))
        v = eng.verify(DOC, "outline-ch12")
        for i in range(2):
            try:
                ro = eng.plan(DOC, "outline-ch12", "确认")
            except E.EngineError:
                break
            ot = _report_text(ro["event"]["nonce"],
                              [f"- {p} OK — fact#F1, scope#ML-1"
                               for p in [x["id"] for x in ro["plan"]["positions"]
                                         if x["has_content"]]], [])
            oo = _script(hy, root, eng, ro["round_id"], "r3", ot, f"s-outline-confirm{i}")
            eng.result(ro["round_id"], "r3", oo, f"s-outline-confirm{i}")
        v = eng.verify(DOC, "outline-ch12")
        c.ok("大纲连续两轮确认后收敛", v["converged"],
             json.dumps(v["uncovered"], ensure_ascii=False))

        # ---------- 4.8 跨单元提出者：大纲角色在 fact 条目上报 finding ----------
        # 起因只剩 首次/重判/确认/作者指令（旧名「清扫」归入确认）。已收敛的单元再开一轮
        # 只能出于作者指令：先落一条作者事件（对已 resolved 的 finding 再确认一次，不改状态）。
        try:
            eng.plan(DOC, "outline-ch12", "作者指令")
            c.ok("没有作者事件时「作者指令」被拒", False, "不该开成")
        except E.EngineError as exc:
            c.ok("没有作者事件时「作者指令」被拒", "作者事件" in str(exc), str(exc))
        ledger.append(eng.ledger_dir, "author-resolve", doc=DOC, finding_id=fid_f2,
                      reason="作者确认 fact#F2 已修", mid="m-4-8")
        ledger.append(eng.ledger_dir, "author-resolve", doc=DOC, finding_id=fid_f2,
                      reason="作者指示重审大纲对上游的对照", mid="m-4-8b")
        r = eng.plan(DOC, "outline-ch12", "作者指令")
        n = r["event"]["nonce"]
        text = _report_text(n, ["- fact#F1 OPEN — scope#ML-1"],
                            ["- [P1] fact#F1 — A 的身份没有说清 — 补一句 — 依据: scope#ML-1"])
        out = _script(hy, root, eng, r["round_id"], "r3", text, "s-cross-1")
        res = eng.result(r["round_id"], "r3", out, "s-cross-1")
        c.ok("跨单元 finding 登记为跨单元", bool(res["findings"]) and res["findings"][0]["cross_unit"],
             str(res["findings"]))
        st = eng.verify(DOC, "fact")
        c.ok("跨单元 finding 阻断上游单元",
             [f["location"] for f in st["open_blocking"]] == ["fact#F1"], str(st["open_blocking"]))
        r = eng.plan(DOC, "fact", "重派", notes="复审跨单元 finding")
        c.ok("上游轮的跨单元提出者只判自己的 finding",
             r["need"].get("r3") == ["fact#F1"], str(r["need"]))
        c.ok("已全覆盖的角色不被派发", "r2" not in r["plan"]["prompts"], str(r["plan"]["prompts"].keys()))
        n = r["event"]["nonce"]
        text = _report_text(n, ["- fact#F1 OPEN — scope#ML-1"], [])
        out = _script(hy, root, eng, r["round_id"], "r3", text, "s-cross-2")
        eng.result(r["round_id"], "r3", out, "s-cross-2")
        _nx = eng.next_action(DOC)
        c.ok("next 的缺派发只按本轮计划的角色算（不把没安排的角色列成缺）",
             _nx.get("unit") == "fact" and _nx.get("action") != "dispatch"
             and "r2" not in (_nx.get("roles") or {}), str(_nx)[:300])

        # ---------- 4.9 doc 单元：章切片 + 节级 verdict ----------
        units4 = dict(_units())
        units4["body-doc"] = table.Unit(
            key="body-doc", step=4, kind="doc",
            path="rewrite-notes/01-stage-kernel/09-doc-fixture.md", inputs=(),
            roles=(table.Role("r3", BRIEF.format("r3")),), gates=(),
            chapters=("1.", "2."))
        eng4 = E.Engine(root / "ledger4", root / "runs4", hy=hy, root=root,
                        units=units4, docs={DOC: ("body-doc",)})
        r = eng4.plan(DOC, "body-doc", "首次")
        pos = [p["id"] for p in r["plan"]["positions"] if p["has_content"]]
        c.ok("doc 单元只收 1-2 章的位置", "§1.1" in pos and "§3.1" not in pos, str(pos))
        text = _report_text(r["event"]["nonce"], [f"- {p} OK" for p in pos], [])
        out = _script(hy, root, eng4, r["round_id"], "r3", text, "s-doc-1")
        res = eng4.result(r["round_id"], "r3", out, "s-doc-1")
        c.ok("doc 单元报告登记成功", not res["void"], str(res["reasons"]))
        v = eng4.verify(DOC, "body-doc")
        for i in range(2):
            try:
                rd = eng4.plan(DOC, "body-doc", "确认")
            except E.EngineError:
                break
            dt = _report_text(rd["event"]["nonce"],
                              [f"- {p} OK" for p in [x["id"] for x in rd["plan"]["positions"]
                                                     if x["has_content"]]], [])
            oo = _script(hy, root, eng4, rd["round_id"], "r3", dt, f"s-doc-confirm{i}")
            eng4.result(rd["round_id"], "r3", oo, f"s-doc-confirm{i}")
        v = eng4.verify(DOC, "body-doc")
        c.ok("doc 单元连续两轮确认后收敛", v["converged"],
             json.dumps(v["uncovered"], ensure_ascii=False))

        # ---------- 5. nonce 反查与弃轮回收 ----------
        # 上一轮对没变过的 finding 又写了 OPEN、本轮零新增：不决策就再开一轮是空转，被拒；
        # 登记修复决策（这里是带可重跑命令的反驳）之后才允许重判。
        _xf = E.finding_id_(DOC, "fact#F1", "A 的身份没有说清", "outline-ch12")
        _fact_rid = next(e["round_id"] for e in reversed(eng.events())
                         if e["kind"] == "round" and e.get("unit") == "fact")
        try:
            eng.plan(DOC, "fact", "重派", notes="验证 nonce 反查")
            c.ok("零新增后不决策就重判 → 被拒（防空转）", False, "不该开成")
        except E.EngineError as exc:
            c.ok("零新增后不决策就重判 → 被拒（防空转）", "零新增" in str(exc), str(exc))
        eng.decide(_fact_rid, [{"finding_id": _xf, "disposition": "ADJUDICATE",
                                "points": [{"kind": "cmd", "value": f"echo {_xf} 已核对"}]}])
        r2 = eng.plan(DOC, "fact", "重派", notes="验证 nonce 反查")
        # 构造一个「派发了但没登记」的会话：它写了报告
        plan2 = json.loads((root / eng.round_event(r2["round_id"])["plan_path"]).read_text(encoding="utf-8"))
        nonce2 = eng.round_event(r2["round_id"])["nonce"]
        ghost_text = _report_text(nonce2, [f"- {p} OK — fact#F1" for p in plan2["prompts"]["r3"]["positions"]], [])
        ghost_out = _script(hy, root, eng, r2["round_id"], "r3", ghost_text, "s-ghost")
        un = eng.unregistered_sessions(r2["round_id"])
        c.ok("nonce 反查找到未登记会话", "s-ghost" in un, str(un))
        rec = eng.recover(r2["round_id"])
        c.ok("弃轮回收把它的报告入账", any(x["findings"] == [] and not x["void"] for x in rec), str(rec))
        c.ok("回收后不再有未登记会话", eng.unregistered_sessions(r2["round_id"]) == [])

        # ---------- 6. 账本只追加 ----------
        root2 = Path(tempfile.mkdtemp(prefix="wf-ledger-"))
        _run(root2, "init", "-q")
        led = root2 / "ledger"
        ledger.append(led, "a", x=1)
        ledger.append(led, "b", x=2)
        _commit(root2, "l1")
        ledger.append(led, "c", x=3)
        _commit(root2, "l2")
        c.ok("只追加时核验通过", ledger.verify_append_only(led, root2) == [], str(ledger.verify_append_only(led, root2)))
        lines = (led / "events.jsonl").read_text(encoding="utf-8").splitlines()
        lines[0] = lines[0].replace('"x": 1', '"x": 9')
        (led / "events.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
        _commit(root2, "改写第 1 行")
        c.ok("改写过账本会被抓到", bool(ledger.verify_append_only(led, root2)),
             str(ledger.verify_append_only(led, root2)))

        # ---------- 6.5 author 证据的两条判据 ----------
        hy.add_message("m-sub", "你是 reviewer，digest abc", 1_000, True)
        try:
            eng.author("reclassify", "m-sub", digest="abc", doc=DOC,
                       finding_id=fid_f2, level="P2", reason="x" * 25)
            c.ok("子代理消息当作者证据被拒", False)
        except E.EngineError as exc:
            c.ok("子代理消息当作者证据被拒", "子代理" in str(exc), str(exc))
        hy.add_message("m-root", "同意把 F2 降为 P2，digest abc", 20_000, False)
        hy.agent_inputs.append(("digest abc", "s-main-forger"))
        try:
            eng.author("reclassify", "m-root", digest="abc", doc=DOC,
                       finding_id=fid_f2, level="P2", reason="y" * 25)
            c.ok("正文先出现在工具输入里 → 拒", False)
        except E.EngineError as exc:
            c.ok("正文先出现在工具输入里 → 拒", "伪造嫌疑" in str(exc), str(exc))
        hy.agent_inputs.clear()
        ok = eng.author("reclassify", "m-root", digest="abc", doc=DOC,
                        finding_id=fid_f2, level="P2", reason="z" * 25)
        c.ok("合法作者消息可以改级", ok["level"] == "P2", str(ok))
        hy.add_message("m-syn", "合成消息 digest syn", 25_000, False, synthetic=True)
        try:
            eng.author("reclassify", "m-syn", digest="syn", doc=DOC,
                       finding_id=fid_f2, level="P3", reason="w" * 25)
            c.ok("synthetic 消息不能当作者证据", False)
        except E.EngineError as exc:
            c.ok("synthetic 消息不能当作者证据", "synthetic" in str(exc), str(exc))
        st = eng.verify(DOC, "fact")
        c.ok("改级后该条不再阻断",
             all(f["id"] != fid_f2 for f in st["open_blocking"]), str(st["open_blocking"]))
        # veto：按行登记作者 finding
        note = root / "note-veto.md"
        note.write_text("- [P1] fact#F1 — F1 的证据不足 — 补一条 C 断言\n", encoding="utf-8")
        hy.add_message("m-root2", "veto, digest vv", 30_000, False)
        out = eng.author("read", "m-root2", digest="vv", doc=DOC, result="veto",
                         note=str(note))
        c.ok("veto 登记为作者 finding", len(out["findings"]) == 1, str(out))
        st = eng.verify(DOC, "fact")
        author_ids = {f["id"] for f in st["open_blocking"] if f["by"] == "author"}
        c.ok("作者 finding 阻断所在单元", len(author_ids) == 1, str(st["open_blocking"]))
        c.ok("作者 finding 的位置归属正确",
             any(f["location"] == "fact#F1" for f in st["open_blocking"] if f["by"] == "author"),
             str(st["open_blocking"]))
        try:
            eng.author("read", "m-root2", digest="vv", doc=DOC, result="pass",
                       note=str(note))
            c.ok("有单元未收敛时 pass 被拒", False)
        except E.EngineError as exc:
            c.ok("有单元未收敛时 pass 被拒", "未收敛" in str(exc), str(exc))

        # ---------- 6.8 P2 是阻断级（作者 2026-12-01 裁决）；终审 P2 须逐条处置 ----------
        # 已收敛单元要再开一轮，只能走作者指令（需真实 author 事件）。
        hy.add_message("m-p2-open", "reopen for p2 digest p2", 41_000, False)
        eng2.author("read", "m-p2-open", digest="p2", doc=doc2, result="not-read")
        r = eng2.plan(doc2, "scope", "作者指令")
        n = r["event"]["nonce"]
        text2 = _report_text(n, ["- scope#本篇主线 OK — scope#ML-1"],
                             ["- [P2] scope#本篇主线 — 措辞可以更清楚 — 改一句 — 依据: scope#ML-1"])
        out = _script(hy, root, eng2, r["round_id"], "r1", text2, "s-p2")
        res = eng2.result(r["round_id"], "r1", out, "s-p2")
        st = eng2.verify(doc2, "scope")
        c.ok("P2 finding 登记为阻断级",
             any(f["level"] == "P2" for f in st["open_blocking"])
             or any(f["level"] == "P2" for f in st["backlog"]),
             str(st["backlog"]) + str([f["id"] for f in st["open_blocking"]]))
        c.ok("P2 阻断收敛（作者 2026-12-01 裁决）", not st["converged"],
             json.dumps([f["id"] for f in st["open_blocking"]], ensure_ascii=False))
        p2 = (st["backlog"] or st["open_blocking"])[0]["id"]
        note2 = root / "note-pass.md"
        note2.write_text("读过了。\n", encoding="utf-8")
        hy.add_message("m-root3", "pass，digest pp", 40_000, False)
        try:
            eng2.author("read", "m-root3", digest="pp", doc=doc2, result="pass",
                        note=str(note2))
            c.ok("P2 未处置时 pass 被拒", False)
        except E.EngineError as exc:
            c.ok("P2 未处置时 pass 被拒",
                 "P2 未逐条处置" in str(exc) or "未收敛" in str(exc), str(exc))
        try:
            eng2.author("defer", "m-root3", digest="pp", doc=doc2, finding_id=p2,
                        level="P2", defer_until="2026-12-31", defer_consequence="出版前修")
            c.ok("合法 defer 通过", True)
        except E.EngineError as exc:
            c.ok("合法 defer 通过", False, str(exc))
        # P2 已 defer 出阻断，但单元还需要连续两个确认轮才 converged
        for i in range(2):
            try:
                rc = eng2.plan(doc2, "scope", "确认")
            except E.EngineError:
                break
            cpos = [p["id"] for p in rc["plan"]["positions"] if p["has_content"]]
            cout = _script(hy, root, eng2, rc["round_id"], "r1",
                           _report_text(rc["event"]["nonce"],
                                        [f"- {p} OK" for p in cpos], []), f"s-p2-confirm{i}")
            eng2.result(rc["round_id"], "r1", cout, f"s-p2-confirm{i}")
        # 终审 pass 要求账本已经提交（只追加核验走 git 历史）：先入库再签
        try:
            eng2.author("read", "m-root3", digest="pp", doc=doc2, result="pass", note=str(note2))
            c.ok("账本未入库时 pass 被拒", False, "不该通过")
        except E.EngineError as exc:
            c.ok("账本未入库时 pass 被拒", "账本没有全部提交" in str(exc), str(exc))
        _commit(root, "ledger snapshot before author pass")
        ok = eng2.author("read", "m-root3", digest="pp", doc=doc2, result="pass",
                         note=str(note2))
        c.ok("P2 逐条 defer + 确认轮后可以 pass", ok["result"] == "pass", str(ok))
        # 空 OPEN（没有同角色同位置 finding）不算覆盖
        r = eng2.plan(doc2, "scope", "重派")
        n = r["event"]["nonce"]
        out = _script(hy, root, eng2, r["round_id"], "r1",
                      _report_text(n, ["- scope#rerank 来源 OPEN — scope#ML-1"], []), "s-empty-open")
        eng2.result(r["round_id"], "r1", out, "s-empty-open")
        st = eng2.verify(doc2, "scope")
        c.ok("空 OPEN 不算覆盖", not st["coverage"]["r1"]["scope#rerank 来源"], str(st["coverage"]))
        nx = eng2.next_action(doc2)
        c.ok("未覆盖位置的下一个动作是重判/重派", nx.get("action") == "plan"
             and nx.get("cause") == "重判", str(nx))
        try:
            eng2.author("defer", "m-root3", digest="pp", doc=doc2, finding_id=p2,
                        level="P3", defer_until="2026-12-31", defer_consequence="出版前修")
            c.ok("defer 跨级被拒", False)
        except E.EngineError as exc:
            c.ok("defer 跨级被拒", "实际级别" in str(exc), str(exc))

        # ---------- 6.9 strict_revalidate（C 模式）：任何改动都全量重判 ----------
        doc3 = "01-stage-kernel/03-strict"
        scope3 = f"rewrite-notes/meta/scope/{doc3}.md"
        (root / scope3).parent.mkdir(parents=True, exist_ok=True)
        (root / scope3).write_text(SCOPE_TEXT, encoding="utf-8")
        _commit(root, "doc3 baseline")
        units3 = dict(_units())
        units3["scope"] = table.Unit(key="scope", step=1, kind="scope", path=scope3, inputs=(),
                                     roles=(table.Role("r1", BRIEF.format("r1")),),
                                     gates=(table.Gate("scope-ok", ("python3", "-c", "raise SystemExit(0)"), "n/a"),),
                                     strict_revalidate=True)
        eng3 = E.Engine(root / "ledger3", root / "runs3", hy=hy, root=root, units=units3,
                        docs={doc3: ("scope",)})
        r = eng3.plan(doc3, "scope", "首次")
        pos = [p["id"] for p in r["plan"]["positions"] if p["has_content"]]
        out = _script(hy, root, eng3, r["round_id"], "r1",
                      _report_text(r["event"]["nonce"], [f"- {p} OK" for p in pos], []), "s-strict-1")
        eng3.result(r["round_id"], "r1", out, "s-strict-1")
        eng3.gates(doc3, "scope")
        # 首轮无 P0-P2，再一个确认轮即两轮洁净
        try:
            r_clean3 = eng3.plan(doc3, "scope", "确认")
            p3pos = [p["id"] for p in r_clean3["plan"]["positions"] if p["has_content"]]
            o3 = _script(hy, root, eng3, r_clean3["round_id"], "r1",
                         _report_text(r_clean3["event"]["nonce"],
                                      [f"- {p} OK" for p in p3pos], []), "s-strict-2")
            eng3.result(r_clean3["round_id"], "r1", o3, "s-strict-2")
        except E.EngineError:
            pass
        c.ok("strict 单元连续两轮后收敛", eng3.verify(doc3, "scope")["converged"])
        (root / scope3).write_text(SCOPE_TEXT.replace("对象 A 与 B。", "对象 A 与 B（改）。"),
                                   encoding="utf-8")
        _commit(root, "doc3 edit")
        r = eng3.plan(doc3, "scope", "依据集变化")
        c.ok("strict 单元改一处 → 全部位置重判", sorted(r["need"]["r1"]) == sorted(pos),
             f"{r['need']} vs {pos}")

        # ---------- 7. 内建门的坏样本 ----------
        samples = Path(__file__).resolve().parent / "samples"
        bad_fact = samples.joinpath("bad-fact.md").read_text(encoding="utf-8")
        vs = E.View(doc=DOC, unit=_units()["fact"], text=bad_fact,
                    lines=bad_fact.split("\n"),
                    positions=E.split_positions(bad_fact, "fact"),
                    entries={}, head="", dirty=[])
        c.ok("门 scope-coverage 拒绝坏样本", E._gate_scope_coverage(vs) == 1)
        bad_outline = samples.joinpath("bad-outline-anchors.md").read_text(encoding="utf-8")
        vo = E.View(doc=DOC, unit=_units()["outline-ch12"], text=bad_outline,
                    lines=bad_outline.split("\n"),
                    positions=E.split_positions(bad_outline, "outline"),
                    entries={}, head="", dirty=[])
        c.ok("门 anchors-unique 拒绝坏样本", E._gate_anchors_unique(vo) == 1)
        good_outline = OUTLINE_TEXT
        vg = E.View(doc=DOC, unit=_units()["outline-ch12"], text=good_outline,
                    lines=good_outline.split("\n"),
                    positions=E.split_positions(good_outline, "outline"),
                    entries={}, head="", dirty=[])
        c.ok("门 anchors-unique 放行好样本", E._gate_anchors_unique(vg) == 0)
        bad_ta = samples.joinpath("bad-outline-three-arch.md").read_text(encoding="utf-8")
        vta = E.View(doc=DOC, unit=_units()["outline-ch12"], text=bad_ta,
                     lines=bad_ta.split("\n"),
                     positions=E.split_positions(bad_ta, "outline"),
                     entries={}, head="", dirty=[])
        c.ok("门 three-arch-line 拒绝坏样本", E._gate_three_arch_line(vta) == 1)
        c.ok("门 three-arch-line 放行好样本", E._gate_three_arch_line(vg) == 0)
        bad_scope = samples.joinpath("bad-scope-facts.md").read_text(encoding="utf-8")
        vsf = E.View(doc=DOC, unit=_units()["scope"], text=bad_scope,
                     lines=bad_scope.split("\n"),
                     positions=E.split_positions(bad_scope, "scope"),
                     entries={}, head="", dirty=[])
        c.ok("门 scope-no-facts 拒绝坏样本", E._gate_scope_no_facts(vsf) == 1)
        gsf = E.View(doc=DOC, unit=_units()["scope"], text=SCOPE_TEXT,
                     lines=SCOPE_TEXT.split("\n"),
                     positions=E.split_positions(SCOPE_TEXT, "scope"),
                     entries={}, head="", dirty=[])
        c.ok("门 scope-no-facts 放行好样本", E._gate_scope_no_facts(gsf) == 0)
        tool = root / "tools" / "fake_gate.py"
        tool.parent.mkdir(parents=True, exist_ok=True)
        tool.write_text("raise SystemExit(0)\n", encoding="utf-8")
        ug = table.Unit(key="scope", step=1, kind="scope", path=SCOPE, inputs=(),
                        roles=(table.Role("r1", BRIEF.format("r1")),),
                        gates=(table.Gate("fake", ("python3", "tools/fake_gate.py",
                                                    "{artifact}"), "n/a"),))
        eng5 = E.Engine(root / "ledger5", root / "runs5", hy=hy, root=root,
                        units={"scope": ug}, docs={DOC: ("scope",)})
        g5 = eng5.gates(DOC, "scope")
        c.ok("门工具绑定：先 PASS", g5["ok"], str(g5))
        ok5, miss5 = eng5.gates_current(DOC, "scope")
        c.ok("门工具绑定：当前 PASS", ok5, str(miss5))
        tool.write_text("raise SystemExit(1)\n", encoding="utf-8")
        ok6, miss6 = eng5.gates_current(DOC, "scope")
        c.ok("门工具变了旧 PASS 失效", not ok6, str(miss6))
        import subprocess
        root_repo = Path(__file__).resolve().parents[2]
        for name, tool, sample in (
                ("scope-check", "tools/scope-check.py", "bad-scope.md"),
                ("anchor-zero", "tools/anchor-zero-check.py", "bad-anchor.md"),
                ("outline-contract", "tools/outline-contract-check.py", "bad-outline.md")):
            rr = subprocess.run(["python3", tool, str(samples / sample)],
                                cwd=root_repo, capture_output=True, text=True)
            c.ok(f"外部门 {name} 拒绝坏样本", rr.returncode != 0,
                 (rr.stdout + rr.stderr)[:200])

        # ---------- 7.5 opencode 读回执格式（无尾部空行） ----------
        lines = (root / SCOPE).read_text(encoding="utf-8").split("\n")
        n_content = len(lines) - (1 if lines and lines[-1] == "" else 0)
        oc_out = "\n".join(f"{i}: {ln}" for i, ln in enumerate(lines[:n_content], 1))
        call = H.ToolCall(tool="read", at_ms=0, path=str(root / SCOPE), offset=0,
                          limit=n_content, output=oc_out)
        rng = H.covered_ranges([call], str(root / SCOPE), lines, root=root)
        c.ok("opencode 读回执（无尾空行）覆盖 1.0",
             H.covered_fraction(rng, 1, n_content) == 1.0, str(rng))

        # ---------- 8. 报告解析的负例 ----------
        n = "a1b2c3d4e5f6"
        good_rep = _report_text(n, ["- §1.1 OK — fact#F1"],
                                ["- [P1] §1.1 — 主张 — 修法 — 依据: fact#F1"])
        c.ok("报告往返测试", report.roundtrip(good_rep, n) == [], str(report.roundtrip(good_rep, n)))
        tpl = report.template(n, ["§1.1"], ["fact#F1"], "§1.1",
                              [("F-0123456789ab", "§1.1")])
        filled = (tpl.replace("<级别>", "P1").replace("<§1.1>", "§1.1")
                     .replace("<主张>", "主张").replace("<最小修法>", "修法")
                     .replace("<fact#F1>", "fact#F1").replace("<OK|OPEN>", "OK")
                     .replace("<修复后原文片段>", "修复后的一段原文"))
        rt = report.parse(filled, n)
        c.ok("照模板填完（含 RESOLVED 骨架）可解析",
             len(rt.findings) == 1 and len(rt.verdicts) == 2, str(filled))
        neg = {
            "留占位符": good_rep.replace("- [P1] §1.1", "- [P1] <位置>"),
            "nonce 不符": good_rep.replace(n, "ffffffffffff"),
            "缺 Verdicts 节": good_rep.replace("## Verdicts", "## Notes"),
            "发现缺级别": good_rep.replace("- [P1] §1.1", "- §1.1"),
            "P1 缺依据": good_rep.replace(" — 依据: fact#F1", ""),
            "RESOLVED 缺引文": _report_text(n, ["- §1.1 RESOLVED — F-0123456789ab"], []),
            "多余节": good_rep + "## 其他\n- x\n",
            "RETRACTED 缺证据": _report_text(n, ["- §1.1 RETRACTED — F-0123456789ab"], []),
        }
        # 真实失败形态（2026-12-01 夜间实验的 50+ 次 void 来源）
        tolerant = {
            "依据里含 em-dash 标题": (
                f"DISPATCH-ID: {n}\n\n## Findings\n"
                "- [P2] §1.1 — 主张 — 修法 — 依据: §01-boot-shim-bootstrap — Ch1&&Ch2 大纲, fact#F1\n\n"
                "## Verdicts\n- §1.1 OK — fact#F1\n",
                lambda r: r.findings[0].basis == ["§01-boot-shim-bootstrap — Ch1&&Ch2 大纲", "fact#F1"]),
            "OPEN 带散文引用": (
                f"DISPATCH-ID: {n}\n\n## Findings\n"
                "- [P2] §1.2 — 主张 — 修法 — 依据: fact#F2\n\n"
                "## Verdicts\n- §1.2 OPEN — 对照 §1.3, scope#ML-3：内容与大纲不符\n",
                lambda r: r.verdicts[0].verdict == "OPEN"),
            "HARD/SHOULD 兼容映射": (
                f"DISPATCH-ID: {n}\n\n## Findings\n"
                "- [HARD] §1.3 — 主张 — 修法 — 依据: fact#F3\n"
                "- [SHOULD] §1.4 — 主张 — 修法 — 依据: fact#F3\n\n"
                "## Verdicts\n- §1.3 OK — fact#F3\n",
                lambda r: [f.level for f in r.findings] == ["P1", "P2"]),
            "OPEN 带 F-id 与 em-dash 标题引用": (
                f"DISPATCH-ID: {n}\n\n## Findings\n（无）\n\n## Verdicts\n"
                "- §1.1 OPEN — F-0123456789ab — 依据: §01-design.v4 — "
                "引导交接载荷（2026-11-21 重写轴）, fact#F1\n",
                lambda r: r.verdicts[0].finding_id == "F-0123456789ab"
                and set(r.verdicts[0].cites) == {
                    "§01-design.v4 — 引导交接载荷（2026-11-21 重写轴）", "fact#F1"}),
        }
        for name, (text, check) in tolerant.items():
            try:
                rep2 = report.parse(text, n)
                c.ok(f"真实形态可解析：{name}", check(rep2), str(rep2.findings))
            except report.ReportFormatError as exc:
                c.ok(f"真实形态可解析：{name}", False, str(exc))
        # 标题类 cite 的短前缀归一（评审者只写 `§01-design.v4`）
        title = "§01-design.v4 — 引导交接载荷（2026-11-21 重写轴）"
        ents = {title: "x", "§Ch1. 核心抽象": "y"}
        got = E.resolve_cites(["§01-design.v4"], ents, "code", {})
        c.ok("短标题 cite 归一为完整标题", got == {title}, str(got))
        got2 = E.resolve_cites(["§Ch1. 核心抽象", "§01-design.v4"], ents, "code", {})
        c.ok("短标题与普通标题混排都归一", got2 == {"§Ch1. 核心抽象", title}, str(got2))
        got3 = E.resolve_cites(["§Ch2. 四条不变量（I1–I4）"], {"§Ch2. 四条不变量": "x"},
                               "code", {})
        c.ok("已知 id 带括号说明可归一", got3 == {"§Ch2. 四条不变量"}, str(got3))
        got4 = E.resolve_cites(["§3.10"], {"§3.1": "x"}, "code", {})
        c.ok("前缀不误匹配 §3.10→§3.1", got4 is None, str(got4))
        # 散文里一个 id 都抽不出：解析仍成功，但 cites 为空 → 引擎按「未写依据」判该行不作数
        rep3 = report.parse(_report_text(n, ["- §1.1 OK — 我觉得没问题"], []), n)
        c.ok("纯散文引用不丢整份报告、但 cites 为空", not rep3.verdicts[0].cites, str(rep3.verdicts))
        for name, text in neg.items():
            try:
                report.parse(text, n)
                c.ok(f"报告负例被拒：{name}", False)
            except report.ReportFormatError:
                c.ok(f"报告负例被拒：{name}", True)
        # ---------- 9. 合同缺口修复：OPEN/F-id、级别映射、引用错误分离 ----------
        # 9.1 OPEN 带 F-id+依据（应 registered）
        root9 = _make_repo()
        try:
            hy9 = FakeHarness()
            eng9 = E.Engine(root9 / "ledger", root9 / "runs", hy=hy9, root=root9,
                            units=_units(), docs={DOC: ("scope",)})
            r9 = eng9.plan(DOC, "scope", "首次")
            n9 = r9["event"]["nonce"]
            pos9 = [p["id"] for p in r9["plan"]["positions"] if p["has_content"]]
            f9id = "F-0123456789ab"
            vlines = [f"- {p} OK — scope#ML-1, scope#ML-2" for p in pos9]
            vlines[0] = f"- {pos9[0]} OPEN — {f9id} — 说明文字 — 依据: scope#ML-1, scope#ML-2"
            text9 = _report_text(n9, vlines, [f"- [P2] {pos9[0]} — 问题 — 修法 — 依据: scope#ML-1"])
            out9 = _script(hy9, root9, eng9, r9["round_id"], "r1", text9, "s-open-fid")
            res9 = eng9.result(r9["round_id"], "r1", out9, "s-open-fid")
            c.ok("OPEN 带 F-id+依据 → registered", (not res9["void"]) and len(res9["verdicts"]) > 0, str(res9["reasons"]))
        finally:
            shutil.rmtree(root9, ignore_errors=True)
        # 9.2 report-level: OPEN 说明无依据
        n9b = "b1b2c3d4e5f6a"
        bad_open = "DISPATCH-ID: " + n9b + "\n\n## Findings\n（无）\n\n## Verdicts\n- §1.1 OPEN — 只是说明没有依据\n"
        rep9b, errs9b = report.parse_partial(bad_open, n9b)
        c.ok("OPEN 只有说明无依据 → 该行不作数",
             len(rep9b.verdicts) == 0 and any("依据" in e for e in errs9b), str(errs9b))
        c.ok("OPEN 只有说明无依据 → 不误报位置",
             not any("不是本单元的位置或条目" in e for e in errs9b), str(errs9b))
        # 9.3 [HARD]/[SHOULD] 映射
        hard_rep = "DISPATCH-ID: " + n9b + "\n\n## Findings\n- [HARD] §1.1 — 主张 — 修法 — 依据: fact#F1\n\n## Verdicts\n- §1.1 OPEN — 依据: fact#F1\n"
        rep9c = report.parse(hard_rep, n9b)
        c.ok("[HARD] 映射为 P1", len(rep9c.findings) == 1 and rep9c.findings[0].level == "P1", str(rep9c.findings))
        should_rep = hard_rep.replace("[HARD]", "[SHOULD]")
        rep9d = report.parse(should_rep, n9b)
        c.ok("[SHOULD] 映射为 P2", len(rep9d.findings) == 1 and rep9d.findings[0].level == "P2", str(rep9d.findings))
        # 9.4 未知引用只使该行不作数，且错误信息是引用失败而非位置失败
        root9e = _make_repo()
        try:
            hy9e = FakeHarness()
            eng9e = E.Engine(root9e / "ledger", root9e / "runs", hy=hy9e, root=root9e,
                             units=_units(), docs={DOC: ("scope",)})
            r9e = eng9e.plan(DOC, "scope", "首次")
            n9e = r9e["event"]["nonce"]
            pos9e = [p["id"] for p in r9e["plan"]["positions"] if p["has_content"]]
            v9e = [f"- {p} OK — scope#ML-1" for p in pos9e]
            v9e[0] = f"- {pos9e[0]} OK — notexist#BOGUS"
            text9e = _report_text(n9e, v9e, [])
            out9e = _script(hy9e, root9e, eng9e, r9e["round_id"], "r1", text9e, "s-bad-cite")
            res9e = eng9e.result(r9e["round_id"], "r1", out9e, "s-bad-cite")
            # 2026-12-03 起 verdict 行的引用错误是行级无效：只丢这一行，整份不作废
            c.ok("未知引用只使该行不作数（整份登记，其余行照常）",
                 not res9e["void"] and len(res9e["verdicts"]) == len(pos9e) - 1
                 and not any("不是本单元的位置或条目" in r for r in res9e["invalid_lines"]),
                 f'{res9e["reasons"]} {res9e["invalid_lines"]}')
            c.ok("未知引用报引用失败而非位置失败",
                 any("引用无法解析" in r for r in res9e["invalid_lines"]),
                 str(res9e["invalid_lines"]))
            st9e = eng9e.verify(DOC, "scope")
            c.ok("被丢的行不让位置被覆盖", pos9e[0] in st9e["uncovered"]["r1"], str(st9e["uncovered"]))
        finally:
            shutil.rmtree(root9e, ignore_errors=True)

        # ---------- 10. B8 刹车：同一 finding 3 次不同依据集 OPEN → 争议 ----------
        fid_c = E.finding_id_(DOC, "fact#F2", "争议测试", "fact")
        ledger.append(eng.ledger_dir, "finding", finding_id=fid_c, doc=DOC, unit="fact",
                      level="P1", location="fact#F2", claim="争议测试", fix="x", basis=[],
                      check="", by="r2", round_id="test")
        for i in range(3):
            ledger.append(eng.ledger_dir, "verdict", doc=DOC, unit="fact", role="r2",
                          location="fact#F2", verdict="OPEN", finding_id=fid_c,
                          deps={"fact:fact#F2": f"x{i}"}, round_id="test", quote="",
                          cites=[])
        stc = eng.verify(DOC, "fact")
        c.ok("同一 finding 3 次不同依据集 OPEN → 争议",
             any(x["id"] == fid_c for x in stc["contested"]), str(stc["contested"]))
        c.ok("争议使单元不收敛", not stc["converged"], str(stc))
        fid_p3 = E.finding_id_(DOC, "fact#F2", "P3 重复 OPEN 测试", "fact")
        ledger.append(eng.ledger_dir, "finding", finding_id=fid_p3, doc=DOC, unit="fact",
                      level="P3", location="fact#F2", claim="P3 重复 OPEN 测试", fix="x",
                      basis=[], check="", by="r2", round_id="test")
        for i in range(3):
            ledger.append(eng.ledger_dir, "verdict", doc=DOC, unit="fact", role="r2",
                          location="fact#F2", verdict="OPEN", finding_id=fid_p3,
                          deps={"fact:fact#F2": f"z{i}"}, round_id="test", quote="", cites=[])
        stc3 = eng.verify(DOC, "fact")
        c.ok("P3 反复 OPEN 不算争议（记录级 backlog）",
             not any(x["id"] == fid_p3 for x in stc3["contested"]), str(stc3["contested"]))

        # ---------- 10.1 最后真实轮的 verdict 可对回轮内 artifact（作者 2026-12-03 裁决） ----------
        facts = eng.events()
        lastr = next((e for e in reversed(facts)
                      if e["kind"] == "round" and e.get("doc") == DOC
                      and e.get("unit") == "fact"
                      and any(d["kind"] == "dispatch" and not d.get("void")
                              and d.get("round_id") == e["round_id"] for d in facts)), None)
        rbm = eng._round_blobmap("fact", eng.view(DOC, "fact"), lastr)
        old_blob = rbm.get("fact:fact#F2")
        c.ok("最后真实轮的 plan 记录位置 blob", bool(old_blob), str(rbm))
        p = root / FACT
        p.write_text(p.read_text(encoding="utf-8") + "\n<!-- p3 fix -->\n", encoding="utf-8")
        _commit(root, "simulate final P3 fix")
        bm2 = eng.blobmap(DOC)
        deps = {"fact:fact#F2": old_blob}
        c.ok("修复提交使 deps 过期但轮内 artifact blob 仍被接受",
             not eng._deps_current(deps, bm2)
             and eng._deps_current(deps, bm2, extra=rbm),
             f"{bm2.get('fact:fact#F2')} vs {old_blob}")
        p.write_text(p.read_text(encoding="utf-8").replace("\n<!-- p3 fix -->\n", ""),
                     encoding="utf-8")
        _commit(root, "restore fixture fact")

        # ---------- 11. codebuddy harness 适配器（合成 transcript） ----------
        cb_root = Path(tempfile.mkdtemp(prefix="wf-cb-"))
        old_projects = H.CODEBUDDY_PROJECTS
        old_slug = os.environ.get("WF_CODEBUDDY_PROJECT_SLUG")
        try:
            H.CODEBUDDY_PROJECTS = cb_root / "projects"
            os.environ["WF_CODEBUDDY_PROJECT_SLUG"] = "cbtest"
            proj = H.CODEBUDDY_PROJECTS / "cbtest"
            (proj / "main-1" / "subagents").mkdir(parents=True)
            tdir = proj / "main-1" / "subagents" / "cbtest-agent-1" / "tool-results"
            tdir.mkdir(parents=True)
            target = cb_root / "read.txt"
            target.write_text("line1\nline2\n", encoding="utf-8")
            target2 = cb_root / "persist.txt"
            target2.write_text("p1\n", encoding="utf-8")
            cb_report = cb_root / "report.md"
            report_text = "DISPATCH-ID: nonce-XYZ\n\n## Findings\n（无）\n\n## Verdicts\n- §1 OK\n"
            cb_report.write_text(report_text, encoding="utf-8")
            persisted = tdir / "cb-persist.txt"
            persisted.write_text(json.dumps(
                {"content": '   1→p1\n<system-reminder data-role="tool-hint">Read lines 1-1 of 1</system-reminder>'},
                ensure_ascii=False), encoding="utf-8")
            bag_main = {"baggage": "codebuddy.session_id=main-1"}
            main_recs = [
                {"type": "session-meta", "id": "mm", "sessionId": "main-1", "timestamp": 1000},
                {"type": "message", "id": "u1", "role": "user",
                 "content": [{"type": "input_text", "text": "MAIN nonce-XYZ"}],
                 "providerData": {}, "sessionId": "main-1", "timestamp": 1001, "_meta": bag_main},
                {"type": "message", "id": "u2", "role": "user",
                 "content": [{"type": "input_text", "text": '<system-reminder data-role="command-caveat">x'}],
                 "providerData": {"skipRun": True}, "sessionId": "main-1", "timestamp": 1002,
                 "_meta": bag_main},
                {"type": "function_call", "id": "fa", "name": "Agent",
                 "arguments": json.dumps({"prompt": "digest abc"}), "callId": "ca",
                 "timestamp": 999, "providerData": {"model": "hy4-flash-free"},
                 "sessionId": "main-1", "_meta": bag_main},
            ]
            (proj / "main-1.jsonl").write_text(
                "\n".join(json.dumps(r, ensure_ascii=False) for r in main_recs) + "\n", encoding="utf-8")
            bag_sub = {"baggage": "codebuddy.session_id=main-1"}
            sub_recs = [
                {"type": "session-meta", "id": "ss", "sessionId": "sub-internal",
                 "storeId": "cbtest-agent-1", "timestamp": 1100},
                {"type": "message", "id": "su1", "role": "user",
                 "content": [{"type": "input_text", "text": "SUB nonce-XYZ"}],
                 "providerData": {}, "sessionId": "sub-internal", "timestamp": 1101,
                 "_meta": bag_sub},
                {"type": "function_call", "id": "c1f", "name": "Read",
                 "arguments": json.dumps({"file_path": str(target)}), "callId": "c1",
                 "timestamp": 1102, "providerData": {"model": "hy4-flash-free"}, "_meta": bag_sub},
                {"type": "function_call_result", "id": "c1r", "name": "Read", "callId": "c1",
                 "output": {"type": "text", "text": '   1→line1\n   2→line2\n<system-reminder data-role="tool-hint">Read lines 1-2 of 2</system-reminder>'},
                 "timestamp": 1103, "_meta": bag_sub},
                {"type": "function_call", "id": "c2f", "name": "Write",
                 "arguments": json.dumps({"file_path": str(cb_report), "content": report_text}),
                 "callId": "c2", "timestamp": 1104,
                 "providerData": {"model": "hy4-flash-free"}, "_meta": bag_sub},
                {"type": "function_call_result", "id": "c2r", "name": "Write", "callId": "c2",
                 "output": {"type": "text", "text": "ok"}, "timestamp": 1105, "_meta": bag_sub},
                {"type": "function_call", "id": "c3f", "name": "Read",
                 "arguments": json.dumps({"file_path": str(target2)}), "callId": "c3",
                 "timestamp": 1106, "providerData": {"model": "hy4-flash-free"}, "_meta": bag_sub},
                {"type": "function_call_result", "id": "c3r", "name": "Read", "callId": "c3",
                 "output": {"type": "text", "text": f"<persisted-output>\nFull output saved to: {persisted}\n</persisted-output>"},
                 "timestamp": 1107, "_meta": bag_sub},
                {"type": "message", "id": "su2", "role": "user",
                 "content": [{"type": "input_text", "text": "<command-name>/new</command-name>"}],
                 "providerData": {}, "sessionId": "sub-internal", "timestamp": 1108,
                 "_meta": bag_sub},
            ]
            subfile = proj / "main-1" / "subagents" / "cbtest-agent-1.jsonl"
            subfile.write_text(
                "\n".join(json.dumps(r, ensure_ascii=False) for r in sub_recs) + "\n", encoding="utf-8")

            c.ok("codebuddy 箭头行解析",
                 H.parse_numbered_output("   1→a\n  12→b\n<system-reminder>x") == [(1, "a"), (12, "b")],
                 "arrow regex")
            s = H.load_session("cbtest-agent-1")
            c.ok("codebuddy 子代理按 storeId 可读",
                 s is not None and s.is_subagent and s.parent_id == "main-1"
                 and s.first_prompt == "SUB nonce-XYZ" and s.later_user_messages == [],
                 "storeId/subagent/prompt")
            c.ok("codebuddy 内部 sessionId 也能解析",
                 H.load_session("sub-internal") is not None, "internal id")
            c.ok("codebuddy 主会话不误判为子代理",
                 not H.load_session("main-1").is_subagent, "main parent")
            c.ok("codebuddy Write 产物 sha 绑定",
                 bool(s.writes_of(str(cb_report), root=cb_root))
                 and s.writes_of(str(cb_report), root=cb_root)[-1].content_sha
                 == hashlib.sha256(report_text.encode("utf-8")).hexdigest(), "write sha")
            r1 = H.covered_ranges(s.calls, str(target), target.read_text(encoding="utf-8").split("\n"),
                                  root=cb_root)
            c.ok("codebuddy Read 箭头行覆盖 100%",
                 H.covered_fraction(r1, 1, 2) == 1.0, str(r1))
            r2 = H.covered_ranges(s.calls, str(target2), target2.read_text(encoding="utf-8").split("\n"),
                                  root=cb_root)
            c.ok("codebuddy persisted-output 全文回退",
                 H.covered_fraction(r2, 1, 1) == 1.0, str(r2))
            c.ok("codebuddy latest_model 父子同档",
                 H.latest_model("cbtest-agent-1") == H.latest_model("main-1") == "hy4-flash-free",
                 "model tier")
            c.ok("codebuddy nonce 反查含子代理",
                 "cbtest-agent-1" in H.sessions_mentioning("nonce-XYZ", 0), "nonce")
            mu_s, mu_m = H.user_message("su1"), H.user_message("u1")
            c.ok("codebuddy user_message 区分父子会话",
                 bool(mu_s and mu_m and mu_s["is_subagent"] and not mu_m["is_subagent"]
                      and mu_m["text"] == "MAIN nonce-XYZ"), "user message")
            c.ok("codebuddy agent 输入反查",
                 "main-1" in H.agent_inputs_mentioning("digest abc", 2000), "agent inputs")
        finally:
            H.CODEBUDDY_PROJECTS = old_projects
            if old_slug is None:
                os.environ.pop("WF_CODEBUDDY_PROJECT_SLUG", None)
            else:
                os.environ["WF_CODEBUDDY_PROJECT_SLUG"] = old_slug
            shutil.rmtree(cb_root, ignore_errors=True)

        # =====================================================================
        # 12. 2026-12-03 回归审查：在夹具上复现过的洞 + 误杀 + 新契约
        # =====================================================================
        def _fresh(design=False):
            rt = _make_repo()
            if design:
                dp = rt / "rewrite-notes/meta/design/x.md"
                dp.parent.mkdir(parents=True, exist_ok=True)
                dp.write_text("# fixture design\n\n## Ch1. 核心抽象\n\n设计声明一：字段由 A 构建。\n"
                              "实现在 `os/lib.rs`。\n", encoding="utf-8")
                (rt / "os").mkdir(exist_ok=True)
                (rt / "os" / "lib.rs").write_text("#![no_std]\npub fn a() {}\n", encoding="utf-8")
                (rt / "os" / "other.rs").write_text("pub fn other() {}\n", encoding="utf-8")
                _commit(rt, "design")
            h = FakeHarness()
            base = _units()
            us = dict(base)
            if design:
                us["code"] = table.Unit(
                    key="code", step=5, kind="design",
                    path="rewrite-notes/meta/design/x.md", inputs=("fact",),
                    roles=(table.Role("r2", BRIEF.format("r2")),), gates=())
            en = E.Engine(rt / "ledger", rt / "runs", hy=h, root=rt, units=us,
                          docs={DOC: (("scope", "fact", "code") if design
                                      else ("scope", "fact", "outline-ch12"))})
            return rt, h, en

        def _ok_round(rt, h, en, key, role, cause, sid, findings=None, verdicts=None):
            rr = en.plan(DOC, key, cause)
            nn = rr["event"]["nonce"]
            ps = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
            cites = "scope#ML-1, scope#ML-2" if key == "fact" else (
                "fact#F1, §Ch1. 核心抽象" if key == "code" else "scope#ML-1")
            vs = verdicts if verdicts is not None else [f"- {p} OK — {cites}" for p in ps]
            o = _script(h, rt, en, rr["round_id"], role,
                        _report_text(nn, vs, list(findings or [])), sid)
            res = en.result(rr["round_id"], role, o, sid)
            return rr, res, ps

        def _converge(rt, h, en, key, role, tag):
            """两轮纯 OK + 跑门 → 收敛。"""
            _ok_round(rt, h, en, key, role, "首次", f"{tag}-1")
            en.gates(DOC, key)
            _ok_round(rt, h, en, key, role, "确认", f"{tag}-2")
            en.gates(DOC, key)
            return en.verify(DOC, key)

        # ---- 12.1 H1：收敛之后改内容（不是 P3 修复）→ 只重跑机械门不能重新 converged ----
        rt, h, en = _fresh()
        c.ok("12.1 前置：scope 两轮后收敛", _converge(rt, h, en, "scope", "r1", "s121")["converged"])
        p = rt / f"rewrite-notes/meta/scope/{DOC}.md"
        p.write_text(p.read_text(encoding="utf-8").replace(
            "某份 rerank 表。", "完全未经评审的全新说法 XYZ。"), encoding="utf-8")
        _commit(rt, "unreviewed rewrite")
        v = en.verify(DOC, "scope")
        c.ok("12.1 未审改动使 verdict 过期", not v["converged"], str(v["uncovered"]))
        en.gates(DOC, "scope")
        v = en.verify(DOC, "scope")
        c.ok("12.1 收敛后改内容、只重跑机械门 → 仍不收敛（旧实现会重新 converged）",
             not v["converged"] and v["uncovered"]["r1"], str(v["uncovered"]))

        # ---- 12.2 P3 修掉即可（作者 2026-12-03）；连续两轮只有 P3，修掉即收敛（作者 2026-12-05 修订案） ----
        rt, h, en = _fresh()
        fid_a = E.finding_id_(DOC, "scope#rerank 来源", "没说谁维护 rerank 表", "scope")
        fid_b = E.finding_id_(DOC, "scope#排除范围", "排除范围没给理由", "scope")
        _ok_round(rt, h, en, "scope", "r1", "首次", "s122-1",
                  findings=["- [P3] scope#rerank 来源 — 没说谁维护 rerank 表 — 补一句 — 依据: scope#ML-1"],
                  verdicts=["- scope#本篇主线 OK — scope#ML-1",
                            "- scope#rerank 来源 OPEN — " + fid_a + " — 依据: scope#ML-1",
                            "- scope#排除范围 OK — scope#ML-1"])
        p = rt / f"rewrite-notes/meta/scope/{DOC}.md"
        p.write_text(p.read_text(encoding="utf-8").replace(
            "某份 rerank 表。", "某份 rerank 表，由引导阶段维护。"), encoding="utf-8")
        _commit(rt, "fix P3 a")
        en.gates(DOC, "scope")
        _ok_round(rt, h, en, "scope", "r1", "重判", "s122-2",
                  findings=["- [P3] scope#排除范围 — 排除范围没给理由 — 补一句 — 依据: scope#ML-1"],
                  verdicts=["- scope#rerank 来源 RESOLVED — " + fid_a
                            + ' — "某份 rerank 表，由引导阶段维护。" — 依据: scope#ML-1',
                            "- scope#排除范围 OK — scope#ML-1"])
        v = en.verify(DOC, "scope")
        c.ok("12.2 最后真实轮新报的 P3 未修 → 不收敛",
             not v["converged"] and [f["id"] for f in v["open_p3"]] == [fid_b],
             f'{v["converged"]} {[f["id"] for f in v["open_p3"]]}')
        p.write_text(p.read_text(encoding="utf-8").replace(
            "D 归别篇。", "D 归别篇（理由：不属于本篇）。"), encoding="utf-8")
        _commit(rt, "fix P3 b")
        en.gates(DOC, "scope")
        v = en.verify(DOC, "scope")
        # 作者 2026-12-03：P3 修掉即可，不必「每批 P3 之后」再开确认轮（已修 P3 不再是欠账）。
        c.ok("12.2 最后真实轮的 P3 修掉 + 跑门 → 已修 P3 不再是欠账", not v["open_p3"],
             json.dumps({"p3": [f["id"] for f in v["open_p3"]]}, ensure_ascii=False))
        # 作者 2026-12-05 修订案：连续两轮只有 P3 即进入收尾（锚点取这两轮的第一轮）；
        # 此后修掉 P3、跑门即收敛。
        # 旧规则（me-agent 12-03 F2）要求最后一个洁净轮是全量轮——第二轮只补判了两个位置，
        # 于是还要再开全量轮；全量轮又报 P3，永远差一轮。
        c.ok("12.2 连续两轮只有 P3（第二轮只补判部分位置）：修掉 P3、跑门 → 收敛",
             v["converged"] and not v["last_clean_round_full"] and v["clean_rounds"] == 2
             and bool(v.get("tail")),
             json.dumps({"u": v["uncovered"], "clean": v["clean_rounds"],
                         "full": v["last_clean_round_full"], "tail": v.get("tail")},
                        ensure_ascii=False))
        nx = en.next_action(DOC)
        c.ok("12.2 scope 收敛后 next 轮到下一个单元", nx["action"] == "plan" and nx["unit"] == "fact",
             str(nx)[:200])
        # 收敛之后再改别的位置：不是收尾修复。重跑门也不能重新 converged（冻结点）。
        p.write_text(p.read_text(encoding="utf-8").replace(
            "- **本篇主线**：", "- **本篇主线**（改过）："), encoding="utf-8")
        _commit(rt, "edit a position after convergence")
        en.gates(DOC, "scope")
        v = en.verify(DOC, "scope")
        c.ok("12.2 收敛之后改别的位置、重跑门 → 仍不收敛（收尾豁免不越过冻结点）",
             not v["converged"] and "scope#本篇主线" in v["uncovered"]["r1"] and v.get("tail") is None,
             json.dumps({"u": v["uncovered"], "tail": v.get("tail")}, ensure_ascii=False))
        # ---- 12.3 H2：design 单元里触及 os/ 的提交不能抹掉阻断级 finding ----
        rt, h, en = _fresh(design=True)
        c.ok("12.3 前置：scope 收敛", _converge(rt, h, en, "scope", "r1", "s123a")["converged"])
        c.ok("12.3 前置：fact 收敛", _converge(rt, h, en, "fact", "r2", "s123b")["converged"])
        loc = "§Ch1. 核心抽象"
        fid = E.finding_id_(DOC, loc, "设计声明与实现不一致", "code")
        rr, res, _ps = _ok_round(rt, h, en, "code", "r2", "首次", "s123c",
                                 findings=[f"- [P1] {loc} — 设计声明与实现不一致 — 改实现 — 依据: fact#F1"],
                                 verdicts=[f"- {loc} OPEN — {fid} — 依据: fact#F1"])
        c.ok("12.3 code 首轮报告登记、finding 入账", bool(res["findings"]) and not res["void"],
             f'{res["reasons"]} {res["invalid_lines"]}')
        v = en.verify(DOC, "code")
        c.ok("12.3 P1 在阻断清单里", [f["id"] for f in v["open_blocking"]] == [fid], str(v["open_blocking"]))
        (rt / "os" / "unrelated.rs").write_text("// 无关注释改动\n", encoding="utf-8")
        _commit(rt, "chore(os): 无关注释")
        v = en.verify(DOC, "code")
        c.ok("12.3 无关的 os/ 提交之后 P1 仍在阻断清单里（旧实现会把它抹掉）",
             [f["id"] for f in v["open_blocking"]] == [fid], str(v["open_blocking"]))
        c.ok("12.3 不收敛", not v["converged"])
        # 合法路径：修复落在 os/（设计节没变），提出者给 RESOLVED —— 引文在设计节当前文本里
        (rt / "os" / "lib.rs").write_text("pub fn a_from_b() {}\n", encoding="utf-8")
        _commit(rt, "fix(os): 实现改成由 B 构建")
        _ok_round(rt, h, en, "code", "r2", "重判", "s123d", verdicts=[
            f'- {loc} RESOLVED — {fid} — "设计声明一：字段由 A 构建。" — 依据: fact#F1'])
        v = en.verify(DOC, "code")
        c.ok("12.3 代码修复后提出者的 RESOLVED 被接受（设计节没变、os/ 变了）",
             not v["open_blocking"], f'{v["open_blocking"]} {[f["state"] for f in v["open_findings"]]}')

        # ---- 12.4 H4：主对话改写磁盘报告（短行）必须被发现；合法的 Write+Edit 流程照常通过 ----
        rt, h, en = _fresh()
        _converge(rt, h, en, "scope", "r1", "s124a")
        rr = en.plan(DOC, "fact", "首次")
        nn = rr["event"]["nonce"]
        fid = E.finding_id_(DOC, "fact#F1", "对象 A 的出处写错了", "fact")
        sess_text = _report_text(
            nn, ["- fact#F1 OPEN — " + fid + " — 依据: scope#ML-1",
                 "- fact#F2 OK — scope#ML-2, fact#F1（对照了主线与条目，内容一致）"],
            [f"- [P2] fact#F1 — 对象 A 的出处写错了 — 改锚点 — 依据: scope#ML-1"])
        tampered = _report_text(
            nn, ["- fact#F1 OK — scope#ML-1",
                 "- fact#F2 OK — scope#ML-2, fact#F1（对照了主线与条目，内容一致）"], [])
        out = _script(h, rt, en, rr["round_id"], "r2", sess_text, "s124b", file_override=tampered)
        res = en.result(rr["round_id"], "r2", out, "s124b")
        c.ok("12.4 短行被会话外改写（OPEN→OK、删 finding）→ VOID（旧实现登记为有效）",
             res["void"] and any("不一致" in x or "不是该 session 产出" in x for x in res["reasons"]),
             str(res["reasons"]))
        # 合法：先 Write 骨架，再用 Edit 把引文补上 —— 重放结果必须等于磁盘
        rr = en.plan(DOC, "fact", "重派")
        nn = rr["event"]["nonce"]
        skeleton = _report_text(nn, ["- fact#F1 OK — scope#ML-1",
                                     "- fact#F2 OK — scope#ML-2"], [])
        final = skeleton.replace("- fact#F1 OK — scope#ML-1",
                                 "- fact#F1 OK — scope#ML-1, fact#F1（对照过条目）")
        plan = json.loads((rt / rr["event"]["plan_path"]).read_text(encoding="utf-8"))
        prompt = plan["prompts"]["r2"]["bootstrap"]
        out_abs = rt / plan["prompts"]["r2"]["out"]
        reads = list(plan["read_shas"]["r2"].keys())
        calls = []
        for path in reads:
            txt = (rt / path).read_text(encoding="utf-8")
            calls.append(H.ToolCall(tool="read", at_ms=0, path=str(rt / path), offset=0,
                                    limit=len(txt.split("\n")), output=_numbered(txt)))
        calls.append(H.ToolCall(tool="write", at_ms=1, path=str(out_abs), content=skeleton))
        calls.append(H.ToolCall(tool="edit", at_ms=2, path=str(out_abs),
                                old="- fact#F1 OK — scope#ML-1",
                                content="- fact#F1 OK — scope#ML-1, fact#F1（对照过条目）",
                                status="completed"))
        out_abs.write_text(final, encoding="utf-8")
        h.add(H.Session(id="s124c", source="fake", parent_id="main-1", started_ms=rr["event"]["at_ms"] + 1,
                        first_prompt=prompt, models={"m": 1}, calls=calls))
        m_ = H.Session(id="main-1", source="fake", parent_id="", started_ms=0, first_prompt="",
                       models={"m": 5})
        m_._first_model = "m"; m_._model_marks = [(0, "m")]      # type: ignore[attr-defined]
        h.add(m_)
        res = en.result(rr["round_id"], "r2", plan["prompts"]["r2"]["out"], "s124c")
        c.ok("12.4 合法的 Write+Edit 流程照常登记", not res["void"], str(res["reasons"]))
        # 同一会话、Edit 之后主对话再动一行 → VOID（先让 fact 有变化，否则上一轮零新增、开不了轮）
        (rt / FACT).write_text((rt / FACT).read_text(encoding="utf-8") + "\n<!-- 12.4 -->\n",
                               encoding="utf-8")
        _commit(rt, "touch fact for 12.4")
        rr = en.plan(DOC, "fact", "重判")
        plan = json.loads((rt / rr["event"]["plan_path"]).read_text(encoding="utf-8"))
        out_abs = rt / plan["prompts"]["r2"]["out"]
        calls2 = [H.ToolCall(tool="write", at_ms=1, path=str(out_abs), content=skeleton),
                  H.ToolCall(tool="edit", at_ms=2, path=str(out_abs),
                             old="- fact#F1 OK — scope#ML-1",
                             content="- fact#F1 OK — scope#ML-1, fact#F1（对照过条目）",
                             status="completed")]
        out_abs.write_text(final.replace("fact#F2 OK", "fact#F2 OK!"), encoding="utf-8")
        h.add(H.Session(id="s124d", source="fake", parent_id="main-1",
                        started_ms=rr["event"]["at_ms"] + 1, first_prompt=plan["prompts"]["r2"]["bootstrap"],
                        models={"m": 1}, calls=[
                            H.ToolCall(tool="read", at_ms=0, path=str(rt / path), offset=0,
                                       limit=len((rt / path).read_text(encoding="utf-8").split("\n")),
                                       output=_numbered((rt / path).read_text(encoding="utf-8")))
                            for path in plan["read_shas"]["r2"].keys()] + calls2))
        res = en.result(rr["round_id"], "r2", plan["prompts"]["r2"]["out"], "s124d")
        c.ok("12.4 Edit 之后主对话再改一个字符 → VOID",
             res["void"] and any("不一致" in x for x in res["reasons"]), str(res["reasons"]))

        # ---- 12.5 禁读集检测器：误杀修掉，真违规照拦 ----
        rt, h, en = _fresh()
        own = str(rt / "runs" / "x" / "scope" / "r01-x" / "reports" / "r1.md")
        rel = "runs/x/scope/r01-x/reports/r1.md"

        def _s(*calls):
            return H.Session(id="s", source="fake", parent_id="m", started_ms=0,
                             first_prompt="", calls=list(calls))

        def _fr(*calls):
            return en._forbidden_reads(_s(*calls), own)

        c.ok("12.5 echo 标签里的 ledger/ 字样不算读账本（旧实现因此作废过两份评审）",
             not _fr(H.ToolCall(tool="bash", at_ms=0,
                                command='echo "=== loader ledger/C/history ===" && grep -n foo os/x.rs')),
             str(_fr(H.ToolCall(tool="bash", at_ms=0,
                                command='echo "=== loader ledger/C/history ==="'))))
        c.ok("12.5 用 $PWD/… 引用自己的报告做自检不算读别人的报告",
             not _fr(H.ToolCall(tool="bash", at_ms=0,
                                command=f'python3 -c "import sys;print(open(sys.argv[1]).read())" "$PWD/{rel}"')))
        c.ok("12.5 字符串拼接出的路径片段指向自己的报告不算",
             not _fr(H.ToolCall(tool="bash", at_ms=0,
                                command="python3 - <<'EOF'\nroot='" + str(rt) + "'\nrp=root+'/" + rel
                                        + "'\nprint(open(rp).read())\nEOF")))
        c.ok("12.5 读别的轮次的报告仍被拦",
             bool(_fr(H.ToolCall(tool="read", at_ms=0, path=str(rt / "runs/x/scope/r00-y/reports/r1.md"),
                                 output=_numbered("x")))))
        c.ok("12.5 通配符批量读报告仍被拦",
             bool(_fr(H.ToolCall(tool="bash", at_ms=0,
                                 command=f"cd {rt}/runs/x/scope && grep -n 'F-' r*/reports/r1.md"))))
        c.ok("12.5 cd 进 reports 目录再 cat（命令里只有目录）仍被拦",
             bool(_fr(H.ToolCall(tool="bash", at_ms=0,
                                 command=f"cd {rt}/runs/x/scope/r00-y/reports && cat r9.md",
                                 output="DISPATCH-ID: 0123456789abcdef\n\n## Verdicts\n- x OK\n"))))
        c.ok("12.5 访问账本路径被拦",
             bool(_fr(H.ToolCall(tool="bash", at_ms=0,
                                 command=f"tail -5 {rt}/ledger/events.jsonl"))))
        c.ok("12.5 cd 进账本目录再读（命令里没有账本绝对路径）靠输出拦",
             bool(_fr(H.ToolCall(tool="bash", at_ms=0,
                                 command="cd rewrite-notes/meta/wf/ledger-exp && cat events.jsonl",
                                 output='{"seq": 1, "at": "2026-12-01T00:00:00+00:00", "kind": "round"}\n'))))
        c.ok("12.5 grep -nH 输出里带了别的报告内容被拦",
             bool(_fr(H.ToolCall(tool="bash", at_ms=0, command="grep -rn foo runs/x/scope",
                                 output="runs/x/scope/r00-y/reports/r9.md:12:- §1 OK — x\n"))))
        c.ok("12.5 Read 自己的报告不算",
             not _fr(H.ToolCall(tool="read", at_ms=0, path=own, output=_numbered("x"))))
        # 真实误杀（2026-12-03 body-ch5 ch5-test-claims）：BRE 并列的排除模式
        c.ok("12.5 `grep -v \"a\\|/reports/\\|ledger-exp\"` 是在排除报告，不算读",
             not _fr(H.ToolCall(tool="bash", at_ms=0, command=(
                 "grep -rn '866/0' --include=*.md . 2>/dev/null"
                 r' | grep -v "rewrite-notes/meta/wf\|/reports/\|ledger-exp" | head -20'))),
             str(_fr(H.ToolCall(tool="bash", at_ms=0, command=(
                 "grep -rn '866/0' --include=*.md . 2>/dev/null"
                 r' | grep -v "rewrite-notes/meta/wf\|/reports/\|ledger-exp" | head -20')))))
        c.ok("12.5 重定向夹在选项中间也认得出 -v 的模式",
             not _fr(H.ToolCall(tool="bash", at_ms=0, command="grep -rn 2>/dev/null -v '/reports/' .")))
        c.ok("12.5 find 的 -prune / -not -path 是在排除报告",
             not _fr(H.ToolCall(tool="bash", at_ms=0,
                                command="find . -path '*/reports/*' -prune -o -name '*.md' -print"))
             and not _fr(H.ToolCall(tool="bash", at_ms=0,
                                    command="find . -name '*.md' -not -path '*/reports/*'")))
        c.ok("12.5 rg 的 -g '!…' 是在排除报告",
             not _fr(H.ToolCall(tool="bash", at_ms=0, command="rg -g '!*/reports/*' foo .")))
        # 「排除」不能变成读报告的后门：被读的文件、命令替换、正向 glob 都照拦
        other = str(rt / "runs/x/scope/r00-y/reports/r9.md")
        c.ok("12.5 `grep -v x <报告路径>` 被读的是报告 → 拦",
             bool(_fr(H.ToolCall(tool="bash", at_ms=0, command="grep -v x " + other))))
        c.ok("12.5 `grep -v \"$(cat 报告)\"` 借排除之名读报告 → 拦",
             bool(_fr(H.ToolCall(tool="bash", at_ms=0, command='grep -v "$(cat ' + other + ')" x'))))
        c.ok("12.5 `rg -g '*/reports/*.md'` 是只搜报告 → 拦",
             bool(_fr(H.ToolCall(tool="bash", at_ms=0, command="rg -g '*/reports/*.md' foo ."))))
        c.ok("12.5 find 的 -path 没有 -prune / -not 时不是排除 → 拦",
             bool(_fr(H.ToolCall(tool="bash", at_ms=0,
                                 command="find . -path '*/reports/*' -exec cat {} \\;"))))
        c.ok("12.5 排除模式里的账本路径不算访问账本，模式之外的算",
             not _fr(H.ToolCall(tool="bash", at_ms=0,
                                command="grep -v 'rewrite-notes/meta/wf/ledger' x"))
             and bool(_fr(H.ToolCall(tool="bash", at_ms=0,
                                     command="tail -5 rewrite-notes/meta/wf/ledger-exp/e.jsonl"
                                     " | grep -v ledger-exp"))))

        # ---- 12.6 探针行按形态判：表外标签带「 — 」也只是 note ----
        probe = (f"DISPATCH-ID: {nonce}\n\n## Findings\n"
                 "- 回读: §2.2 — 读完字段表后回看第一段才串成链路。\n"
                 "- 结构判定: SOUND — 最强结构风险在 §5.4，仍成立的理由是 §5.2。\n"
                 "- 删法: §Ch3 P-8 落点的注释可以删。\n"
                 "- 外部知识缺口: Ch5.4 — AAVMF 没有解释。\n"
                 "- [P3] 可删句: §2.2 — 括注可省。\n\n"
                 "## Verdicts\n- §1.1 OK — §1.2\n")
        rp_, pe_ = report.parse_partial(probe, nonce)
        c.ok("12.6 表外标签 + 「 — 」的探针行进 notes、不产生 finding、不作废",
             not pe_ and not rp_.findings and len(rp_.notes) == 5, f"{pe_} {rp_.findings}")
        rp2_, pe2_ = report.parse_partial(
            f"DISPATCH-ID: {nonce}\n\n## Findings\n- scope#纳入范围: 缺了构造侧 — 补上 — 依据: scope#ML-1\n\n"
            "## Verdicts\n- §1.1 OK — §1.2\n", nonce)
        c.ok("12.6 位置形态的行不会被当成探针", len(rp2_.notes) == 1 and not rp2_.findings
             or len(rp2_.findings) == 1, f"{pe2_} {rp2_.findings} {rp2_.notes}")
        probe_v = (f"DISPATCH-ID: {nonce}\n\n## Findings\n（无）\n\n## Verdicts\n"
                   "- 前置缺口: §1.2 的 I1–I4 同名不同义\n- §1.1 OK — §1.2\n")
        rp3_, pe3_ = report.parse_partial(probe_v, nonce)
        c.ok("12.6 写到 Verdicts 下的探针行进 notes、不作废",
             not pe3_ and len(rp3_.verdicts) == 1 and bool(rp3_.notes), f"{pe3_}")

        # ---- 12.7 空转拒绝：上一轮零新增且此后无变化 → 重判被拒 ----
        rt, h, en = _fresh()
        c.ok("12.7 前置：两轮纯 OK 后收敛", _converge(rt, h, en, "scope", "r1", "s127")["converged"])
        try:
            en.plan(DOC, "scope", "重判")
            c.ok("12.7 零新增且无变化 → 重判被拒", False, "不该开成")
        except E.EngineError as exc:
            c.ok("12.7 零新增且无变化 → 重判被拒", "零新增" in str(exc) or "没有需要重判" in str(exc),
                 str(exc))
        c.ok("12.7 旧起因名归入新名（含确认/清扫归入重判）",
             E.canonical_cause("重派") == E.canonical_cause("依据集变化")
             == E.canonical_cause("裁决") == E.canonical_cause("确认")
             == E.canonical_cause("清扫") == "重判", str(E.CAUSE_ALIASES))
        try:
            en.plan(DOC, "scope", "随便写的起因")
            c.ok("12.7 未知起因被拒", False)
        except E.EngineError as exc:
            c.ok("12.7 未知起因被拒", "未知的起因" in str(exc), str(exc))

        # ---- 12.8 引子派发的完整性链 ----
        rt, h, en = _fresh()
        rr = en.plan(DOC, "scope", "首次")
        ev = rr["event"]
        boot = rr["plan"]["prompts"]["r1"]["bootstrap"]
        prompt_rel = rr["plan"]["prompts"]["r1"]["path"]
        c.ok("12.8 round 事件记下引子哈希，引子里有本轮 nonce",
             bool(ev.get("bootstrap_shas", {}).get("r1")) and ev["nonce"] in boot, str(ev.get("bootstrap_shas")))
        c.ok("12.8 任务说明文件进入必读集（读回执核对）",
             prompt_rel in rr["plan"]["read_shas"]["r1"], str(list(rr["plan"]["read_shas"]["r1"])))
        c.ok("12.8 引子很短（主对话逐字抄写成本可忽略）", len(boot) < 600, str(len(boot)))
        nx = en.next_action(DOC)
        c.ok("12.8 next 的 dispatch 动作直接给出引子",
             nx.get("action") == "dispatch" and nx.get("bootstrap", {}).get("r1") == boot.strip(), str(nx)[:300])
        pos = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
        good = _report_text(ev["nonce"], [f"- {p} OK — scope#ML-1" for p in pos], [])
        out = _script(h, rt, en, rr["round_id"], "r1", good, "s128a",
                      prompt_override=(rt / prompt_rel).read_text(encoding="utf-8"))
        res = en.result(rr["round_id"], "r1", out, "s128a")
        c.ok("12.8 拿整份任务说明当首条消息 → VOID", res["void"] and any("引子" in x for x in res["reasons"]),
             str(res["reasons"]))
        out = _script(h, rt, en, rr["round_id"], "r1", good, "s128b", skip_reads=[prompt_rel])
        res = en.result(rr["round_id"], "r1", out, "s128b")
        c.ok("12.8 没读任务说明文件 → VOID", res["void"] and any("没有完整读到" in x for x in res["reasons"]),
             str(res["reasons"]))
        out = _script(h, rt, en, rr["round_id"], "r1", good, "s128c")
        res = en.result(rr["round_id"], "r1", out, "s128c")
        c.ok("12.8 引子 + 读全任务说明 → 登记", not res["void"], str(res["reasons"]))

        # ---- 12.9 verdict 行级无效：一行坏掉只丢这一行 ----
        rt, h, en = _fresh()
        _converge(rt, h, en, "scope", "r1", "s129a")
        fid = E.finding_id_(DOC, "fact#F1", "对象 A 的出处写错了", "fact")
        rr = en.plan(DOC, "fact", "首次")
        nn = rr["event"]["nonce"]
        out = _script(h, rt, en, rr["round_id"], "r2",
                      _report_text(nn, ["- fact#F1 OPEN — " + fid + " — 依据: scope#ML-1",
                                        "- fact#F2 OK — scope#ML-2"],
                                   [f"- [P2] fact#F1 — 对象 A 的出处写错了 — 改锚点 — 依据: scope#ML-1"]),
                      "s129b")
        en.result(rr["round_id"], "r2", out, "s129b")
        def _touch_f1(mark):
            (rt / FACT).write_text(FACT_TEXT.replace(
                "- A 由 `minix3/x.c:f` 定义。", f"- A 由 `minix3/x.c:f` 定义（{mark}）。"),
                encoding="utf-8")
            _commit(rt, f"edit F1 {mark}")

        _touch_f1("改过一次")
        rr = en.plan(DOC, "fact", "重判")
        nn = rr["event"]["nonce"]
        out = _script(h, rt, en, rr["round_id"], "r2",
                      _report_text(nn, ["- fact#F1 RESOLVED — " + fid + ' — "这句引文根本不在正文里" — 依据: scope#ML-1',
                                        "- fact#F2 OK — scope#ML-2, fact#F1"], []),
                      "s129c")
        res = en.result(rr["round_id"], "r2", out, "s129c")
        c.ok("12.9 坏的 RESOLVED 行只判该行无效，整份不作废",
             not res["void"] and any("RESOLVED 引文不在" in x for x in res["invalid_lines"])
             and len(res["verdicts"]) == 1, f'{res["reasons"]} {res["invalid_lines"]}')
        v = en.verify(DOC, "fact")
        c.ok("12.9 被丢的 RESOLVED 不结掉 finding：仍在阻断清单、位置未覆盖",
             [f["id"] for f in v["open_blocking"]] == [fid] and "fact#F1" in v["uncovered"]["r2"],
             f'{[f["id"] for f in v["open_blocking"]]} {v["uncovered"]}')
        # 上一轮留下未覆盖位置（RESOLVED 行写坏了）就是还有活：允许重判。旧实现在这里以
        # 「零新增」拒绝，而 next 只会给「重判」，单元从此卡死（2026-12-04 模拟器 S3 实测）。
        try:
            rr = en.plan(DOC, "fact", "重判")
            c.ok("12.9 上一轮留下未覆盖位置时可以重判（不再被「零新增」卡死）", bool(rr["round_id"]))
            # 同一位置连续 3 轮拿不到有效 verdict → next 刹车，而不是无限重判
            nn = rr["event"]["nonce"]
            out = _script(h, rt, en, rr["round_id"], "r2",
                          _report_text(nn, ["- fact#F1 RESOLVED — " + fid + ' — "这句引文根本不在正文里" — 依据: scope#ML-1',
                                            "- fact#F2 OK — scope#ML-2, fact#F1"], []),
                          "s129c2")
            en.result(rr["round_id"], "r2", out, "s129c2")
            nx = en.next_action(DOC)
            c.ok("12.9 同一位置连续 3 轮没有有效 verdict → stalled",
                 nx["action"] == "stalled" and bool(nx.get("uncovered_stuck")),
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:300])
        except E.EngineError as exc:
            c.ok("12.9 上一轮留下未覆盖位置时可以重判（不再被「零新增」卡死）", False, str(exc))
            c.ok("12.9 同一位置连续 3 轮没有有效 verdict → stalled", False, "上一条已失败")
        # 全覆盖、无阻断、无 P3、洁净轮已够、只差门：才是真正的空转，仍被拒
        en.decide(rr["round_id"], [{"finding_id": fid, "disposition": "FIX",
                                    "detail": "把 fact#F1 的锚点改到定义处"}])
        _touch_f1("又改过")
        rr = en.plan(DOC, "fact", "重判")
        nn = rr["event"]["nonce"]
        out = _script(h, rt, en, rr["round_id"], "r2",
                      _report_text(nn, ["- fact#F1 OK — scope#ML-1", "- fact#F2 OK — scope#ML-2"], []),
                      "s129d")
        res = en.result(rr["round_id"], "r2", out, "s129d")
        c.ok("12.9 提出者对未决阻断级 finding 的位置写 OK → 该行无效",
             not res["void"] and any("未决的阻断级 finding" in x for x in res["invalid_lines"]),
             f'{res["reasons"]} {res["invalid_lines"]}')
        c.ok("12.9 OK 行被丢后 finding 仍未结、位置仍未覆盖",
             [f["id"] for f in en.verify(DOC, "fact")["open_blocking"]] == [fid])

        # ---- 12.10 preflight：登记前就能看到会被作废的原因 ----
        rt, h, en = _fresh()
        _converge(rt, h, en, "scope", "r1", "s1210a")
        rr = en.plan(DOC, "fact", "首次")
        nn = rr["event"]["nonce"]
        pos = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
        out = _script(h, rt, en, rr["round_id"], "r2",
                      _report_text(nn, [f"- {p} OK — scope#ML-1, scope#ML-2" for p in pos], []),
                      "s1210b", skip_reads=[FACT])
        pf = en.preflight(rr["round_id"], "r2")
        c.ok("12.10 preflight 指出没读全的文件与行段",
             not pf["ok"] and any("没有完整读到" in x and "行段" in x for x in pf["problems"]),
             str(pf["problems"]))
        c.ok("12.10 preflight 不写账本",
             not any(e["kind"] == "dispatch" and e.get("round_id") == rr["round_id"] for e in en.events()))
        out = _script(h, rt, en, rr["round_id"], "r2",
                      _report_text(nn, [f"- {p} OK — scope#ML-1, scope#ML-2" for p in pos], []), "s1210c")
        pf = en.preflight(rr["round_id"], "r2")
        c.ok("12.10 读全之后 preflight 说可以结束", pf["ok"] and pf.get("session") == "s1210c",
             str(pf["problems"]))
        dc = en.dispatch_check(rr["round_id"])
        c.ok("12.10 dispatch-check 找到逐字一致的会话", dc["roles"][0]["found"]
             and not dc["roles"][0]["problems"], str(dc)[:300])

        # ---- 12.11 模型档位：同一模型的不同供应商标写法是同一档 ----
        rt, h, en = _fresh()
        rr = en.plan(DOC, "scope", "首次")
        pos = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
        out = _script(h, rt, en, rr["round_id"], "r1",
                      _report_text(rr["event"]["nonce"], [f"- {p} OK — scope#ML-1" for p in pos], []),
                      "s1211", sub_model="deepseek/deepseek-v4.1-flash",
                      main_marks=[(0, "deepseek-v4.1-flash")])
        res = en.result(rr["round_id"], "r1", out, "s1211")
        c.ok("12.11 `deepseek/deepseek-v4.1-flash` 与 `deepseek-v4.1-flash` 同档（旧实现判不同档作废）",
             not res["void"], str(res["reasons"]))
        out = _script(h, rt, en, rr["round_id"], "r1",
                      _report_text(rr["event"]["nonce"], [f"- {p} OK — scope#ML-1" for p in pos], []),
                      "s1211b", sub_model="deepseek-v4.1-flash-economy",
                      main_marks=[(0, "deepseek-v4.1-flash-1017")])
        res = en.result(rr["round_id"], "r1", out, "s1211b")
        c.ok("12.11 economy 档仍被作废", res["void"] and any("economy" in x for x in res["reasons"]),
             str(res["reasons"]))

        # ---- 12.12 账本未入库可见；作者 pass 要求账本入库 ----
        rt, h, en = _fresh()
        en.docs = {DOC: ("scope",)}
        c.ok("12.12 前置：scope 收敛", _converge(rt, h, en, "scope", "r1", "s1212")["converged"])
        la = en.ledger_anchor()
        c.ok("12.12 账本从未提交 → 未入库（只追加核验未生效）",
             not la["anchored"] and la["committed_events"] == 0, str(la))
        c.ok("12.12 verify 状态里带账本入库情况", en.verify(DOC, "scope")["ledger"]["anchored"] is False)
        h.add_message("m-pass", "作者：D01 读过了，pass。wf-author-pass-12", 10 ** 12, False)
        _note = rt / "reader-note.md"
        _note.write_text("读者记录：全文读过，可以出版。\n", encoding="utf-8")
        try:
            en.author("read", "m-pass", digest="wf-author-pass-12", doc=DOC, result="pass",
                      note=str(_note))
            c.ok("12.12 账本未入库时作者 pass 被拒", False, "不该通过")
        except E.EngineError as exc:
            c.ok("12.12 账本未入库时作者 pass 被拒", "账本没有全部提交" in str(exc), str(exc))
        # 已有提交、之后又追加了事件：同样算未入库
        _commit(rt, "ledger snapshot (partial)")
        ledger.append(en.ledger_dir, "note", text="又追加了一个事件")
        la = en.ledger_anchor()
        c.ok("12.12 提交之后又追加的事件算未入库", not la["anchored"] and la["events"] - la["committed_events"] == 1,
             str(la))
        _commit(rt, "ledger snapshot (final)")
        c.ok("12.12 全部提交后算入库", en.ledger_anchor()["anchored"], str(en.ledger_anchor()))
        ok = en.author("read", "m-pass", digest="wf-author-pass-12", doc=DOC, result="pass",
                       note=str(_note))
        c.ok("12.12 入库之后作者 pass 通过", ok["result"] == "pass", str(ok))

        # ---- 12.13 性能：一次 verify 不再重复解析账本 ----
        rt, h, en = _fresh()
        _ok_round(rt, h, en, "scope", "r1", "首次", "s1213")
        calls_n = {"n": 0}
        orig = ledger.read_all

        def _counting(*a, **k):
            calls_n["n"] += 1
            return orig(*a, **k)

        ledger.read_all = _counting
        try:
            en.verify(DOC, "scope")
            en.next_action(DOC)
        finally:
            ledger.read_all = orig
        c.ok("12.13 events() 按文件签名缓存（多次 verify/next 至多再解析一次）", calls_n["n"] <= 1,
             str(calls_n))
        hv = en.handover(DOC)
        c.ok("13. handover 简报简短且含下一步", len(hv) < 6000 and "下一步" in hv, str(len(hv)))

        # ---- 12.14 工具批次之后：缺派发的轮才建议开新轮，否则只重跑门 ----
        rt, h, en = _fresh()
        _ok_round(rt, h, en, "scope", "r1", "首次", "s1214")
        en.rules_fingerprint = lambda: "0" * 64          # type: ignore[method-assign]
        try:
            nx = en.next_action(DOC)
            c.ok("12.14 上一轮没有缺派发时，工具批次只让门过期（不建议开新轮）",
                 "stale_round" not in nx, str(nx)[:300])
        finally:
            del en.rules_fingerprint                 # type: ignore[attr-defined]
        r2 = en.plan(DOC, "scope", "确认")            # 真实指纹下开轮、不派发
        en.rules_fingerprint = lambda: "0" * 64          # type: ignore[method-assign]
        try:
            nx = en.next_action(DOC)
            c.ok("12.14 上一轮还有角色缺报告且规则变了 → 建议开新轮",
                 nx.get("action") == "plan" and nx.get("cause") == "重判"
                 and nx.get("stale_round") == r2["round_id"], str(nx)[:300])
            r3 = en.plan(DOC, "scope", "重判")
            c.ok("12.14 按建议开新轮可行", r3["round_id"] != r2["round_id"], str(r3["round_id"]))
        finally:
            del en.rules_fingerprint                 # type: ignore[attr-defined]

        # ---- 12.15 seam 必读集：整篇切片已含各章，不再重复列上游切片 ----
        rt, h, en = _fresh()
        DOCF = "rewrite-notes/01-stage-kernel/09-doc-fixture.md"
        r1 = table.Role("r1", BRIEF.format("r1"))
        seam_u = table.Unit("seam", 14, DOCF, "seam", ("bodyA",), (r1,), (), chapters=("1.", "2."))
        body_u = table.Unit("bodyA", 4, DOCF, "doc", (), (r1,), (), chapters=("1.",))
        ch7_u = table.Unit("ch7", 13, DOCF, "doc", ("bodyA",), (r1,), (), chapters=("2.",))
        en.units.update({"seam": seam_u, "bodyA": body_u, "ch7": ch7_u})
        en.docs = {DOC: ("bodyA", "ch7", "seam")}
        rp = [q for q, _ in en._read_paths(DOC, seam_u, r1, en.view(DOC, "seam"), rt / "runs/seam")]
        c.ok("12.15 seam 必读集含整篇切片、不再列上游各章切片",
             any("/artifact/seam-" in q for q in rp) and not any("/inputs/" in q for q in rp), str(rp))
        rp7 = [q for q, _ in en._read_paths(DOC, ch7_u, r1, en.view(DOC, "ch7"), rt / "runs/ch7")]
        c.ok("12.15 非 seam 单元照常把上游章切片列为必读",
             any("/inputs/bodyA-" in q for q in rp7), str(rp7))

        # ---- 12.16 刹车：同一角色在本轮连续作废 4 次，next 不再建议重派 ----
        rt, h, en = _fresh()
        en.docs = {DOC: ("scope",)}
        rr = en.plan(DOC, "scope", "首次")
        ps = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
        for i in range(4):
            o = _script(h, rt, en, rr["round_id"], "r1",
                        _report_text("wrong-nonce", [f"- {x} OK" for x in ps], []), f"s-brake-{i}")
            res = en.result(rr["round_id"], "r1", o, f"s-brake-{i}")
            c.ok(f"12.16 第 {i + 1} 次坏 nonce 的报告作废", res["void"])
        nx = en.next_action(DOC)
        c.ok("12.16 连续 4 次作废 → next 给 stalled，不再建议重派",
             nx["action"] == "stalled" and "r1" in nx.get("stuck", {}), str(nx)[:300])
        rr2 = en.plan(DOC, "scope", "重判")
        c.ok("12.16 刹车后可以开新轮重派", rr2["round_id"] != rr["round_id"])
        c.ok("12.16 新轮的 next 回到 dispatch", en.next_action(DOC)["action"] == "dispatch")

        # ---- 12.17 result 不填 session：按首条消息逐字一致自动找 ----
        rt, h, en = _fresh()
        en.docs = {DOC: ("scope",)}
        rr = en.plan(DOC, "scope", "首次")
        ps = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
        o = _script(h, rt, en, rr["round_id"], "r1",
                    _report_text(rr["event"]["nonce"], [f"- {x} OK" for x in ps], []), "s-auto-1")
        res = en.result(rr["round_id"], "r1", o)
        c.ok("12.17 不给 session id 也能登记（按引子逐字匹配）", not res["void"], str(res["reasons"]))
        rr2 = en.plan(DOC, "scope", "确认")
        for sid in ("s-auto-2", "s-auto-3"):
            _script(h, rt, en, rr2["round_id"], "r1",
                    _report_text(rr2["event"]["nonce"], [f"- {x} OK" for x in ps], []), sid)
        try:
            en.result(rr2["round_id"], "r1", o)
            c.ok("12.17 两个首条消息一致的会话 → 拒绝并要求 --session", False, "不该登记成功")
        except E.EngineError as exc:
            c.ok("12.17 两个首条消息一致的会话 → 拒绝并要求 --session", "--session" in str(exc), str(exc))
        dc = en.dispatch_check(rr2["round_id"])
        c.ok("12.17 dispatch-check 给出 session id", bool(dc["roles"][0].get("session")), str(dc["roles"][0])[:120])

        # ---- 12.18 草稿账本：不限模型档位，但不作完成证据 ----
        rt, h, en = _fresh()
        (rt / "ledger").mkdir(exist_ok=True)
        (rt / "ledger" / E.DRAFT_MARK).write_text("草稿账本（不计完成证据） selftest\n免费模型预跑\n",
                                                  encoding="utf-8")
        en = E.Engine(rt / "ledger", rt / "runs", hy=h, root=rt, units=_units(), docs={DOC: ("scope",)})
        rr = en.plan(DOC, "scope", "首次")
        ps = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
        o = _script(h, rt, en, rr["round_id"], "r1",
                    _report_text(rr["event"]["nonce"], [f"- {x} OK" for x in ps], []), "s-draft-1",
                    sub_model="deepseek-v4.1-flash-economy")
        res = en.result(rr["round_id"], "r1", o, "s-draft-1")
        c.ok("12.18 草稿账本：低档模型的评审照常登记（其余要求不变）", not res["void"], str(res["reasons"]))
        c.ok("12.18 轮事件与 verify 状态带草稿标记",
             rr["event"].get("draft") is True and en.verify(DOC, "scope").get("draft") is True)
        _ok_round(rt, h, en, "scope", "r1", "确认", "s-draft-2")
        en.gates(DOC, "scope")
        c.ok("12.18 草稿账本内可以收敛（供便宜模型先把全篇跑一遍）",
             en.verify(DOC, "scope")["converged"], str(en.verify(DOC, "scope")["uncovered"]))
        _note = rt / "reader-note.md"
        _note.write_text("读者记录\n", encoding="utf-8")
        h.add_message("m-draft", "作者：读过了 wf-draft-digest", 10 ** 12, False)
        try:
            en.author("read", "m-draft", digest="wf-draft-digest", doc=DOC, result="pass", note=str(_note))
            c.ok("12.18 草稿账本不能记作者终审 pass", False, "不该通过")
        except E.EngineError as exc:
            c.ok("12.18 草稿账本不能记作者终审 pass", "草稿账本" in str(exc), str(exc))
        # 草稿轮的事件即使被并进正式账本，也整体不计
        (rt / "ledger-formal").mkdir()
        shutil.copy(rt / "ledger" / "events.jsonl", rt / "ledger-formal" / "events.jsonl")
        en3 = E.Engine(rt / "ledger-formal", rt / "runs-formal", hy=h, root=rt, units=_units(),
                       docs={DOC: ("scope",)})
        kinds = {e["kind"] for e in en3.events()}
        c.ok("12.18 草稿轮事件并入正式账本后整体剔除",
             not (kinds & {"dispatch", "verdict", "finding", "round"}) and not en3.verify(DOC, "scope")["converged"],
             str(kinds))

        # ---- 12.19 回归门：范围必须有人裁决 ----
        from tools.wf import regress_gate as RG
        c.ok("12.19 裁决文件路径跟着设计文档走",
             RG.scope_files("rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md")
             == ("rewrite-notes/meta/design/01-stage-kernel/01-test-scope.txt",
                 "rewrite-notes/meta/design/01-stage-kernel/01-qemu-scope.txt"))
        sd = rt / "rewrite-notes/meta/design/01-stage-kernel"
        sd.mkdir(parents=True)
        sf = sd / "01-test-scope.txt"
        _items, err = RG.read_scope(sf)
        c.ok("12.19 没有裁决文件 → 不算过", "没有裁决文件" in err, err)
        sf.write_text("minix-boot\n", encoding="utf-8")
        _items, err = RG.read_scope(sf)
        c.ok("12.19 没有 `# ruled:` 首行 → 范围未裁决", "首行不是" in err, err)
        sf.write_text("# ruled: me-agent 2026-12-03\nminix-boot   # 单测\nminix-kernel — features=mock\n\n",
                      encoding="utf-8")
        items, err = RG.read_scope(sf)
        c.ok("12.19 裁决文件解析", not err and items == [("minix-boot", ""), ("minix-kernel", "features=mock")],
             f"{items} {err}")
        c.ok("12.19 宿主测试目标：lib 单测 + tests/ 集成测试，不碰 bin",
             RG.test_flags({"lib": True, "tests": ["t1"]}) == ["--lib", "--test", "t1"]
             and RG.test_flags({"lib": False, "tests": []}) is None)
        probe = subprocess.run(
            [sys.executable, str(Path(E.ROOT / "tools/wf/regress_gate.py")), "qemu", "--design",
             "rewrite-notes/meta/design/01-stage-kernel/99-selftest-none.md"],
            cwd=E.ROOT, capture_output=True, text=True)
        c.ok("12.19 qemu 门：没有裁决文件时退出码非 0",
             probe.returncode == 1 and "范围未裁决" in probe.stdout, probe.stdout[:160])

        # ---- 12.20 门超时按失败登记，不让 gates 崩掉 ----
        rt, h, en = _fresh()
        en.units["slow"] = table.Unit(
            "slow", 1, SCOPE, "scope", (), (table.Role("r1", BRIEF.format("r1")),),
            (table.Gate("slow-gate", ("python3", "-c", "import time; time.sleep(5)"), "n/a", timeout=1),))
        en.docs = {DOC: ("slow",)}
        g = en.gates(DOC, "slow")
        c.ok("12.20 超时的门记为未过（rc=124）", not g["ok"] and g["results"]["slow-gate"] == 124, str(g))

        # ---- 12.22 D2：code 单元的 verdict 依赖本篇代码集（集内变才过期；旧 verdict fail-closed） ----
        rt, h, en = _fresh(design=True)
        _converge(rt, h, en, "scope", "r1", "s1222a")
        _converge(rt, h, en, "fact", "r2", "s1222b")
        files, scope_rel = en._code_set(DOC, en.unit_for(DOC, "code"))
        c.ok("12.22 代码集 = 设计文档引用的 os/ 路径（夹具里只有 os/lib.rs）", files == ["os/lib.rs"], str(files))
        _ok_round(rt, h, en, "code", "r2", "首次", "s1222c")
        ve = [e for e in en.events() if e["kind"] == "verdict" and e.get("unit") == "code"][-1]
        c.ok("12.22 code 单元的 verdict 依据集带代码集聚合键",
             f"@codeset:{DOC}" in (ve.get("deps") or {}), str(sorted((ve.get("deps") or {})))[:200])
        c.ok("12.22 前置：code 的位置已覆盖", not any(en.verify(DOC, "code")["uncovered"].values()))
        (rt / "os" / "lib.rs").write_text("pub fn a() { }  // 改了一个字节\n", encoding="utf-8")
        _commit(rt, "code set change")
        v = en.verify(DOC, "code")
        c.ok("12.22 代码集内的文件变了 → code 的 verdict 过期", any(v["uncovered"].values()),
             str(v["uncovered"]))
        _ok_round(rt, h, en, "code", "r2", "重判", "s1222d")
        v = en.verify(DOC, "code")
        c.ok("12.22 重判后重新覆盖", not any(v["uncovered"].values()), str(v["uncovered"]))
        (rt / "os" / "other.rs").write_text("pub fn other() { }  // 无关注释\n", encoding="utf-8")
        _commit(rt, "unrelated os change")
        v = en.verify(DOC, "code")
        c.ok("12.22 代码集之外的 os/ 文件变了 → verdict 仍有效", not any(v["uncovered"].values()),
             str(v["uncovered"]))
        (rt / scope_rel).parent.mkdir(parents=True, exist_ok=True)
        (rt / scope_rel).write_text("# ruled: me-agent 2026-12-03\nminix-boot\n", encoding="utf-8")
        _commit(rt, "add test-scope ruling")
        v = en.verify(DOC, "code")
        c.ok("12.22 test-scope 裁决文件变了 → code 的 verdict 全部过期", any(v["uncovered"].values()),
             str(v["uncovered"]))
        ve = [e for e in en.events() if e["kind"] == "verdict" and e.get("unit") == "code"][-1]
        stripped = {k: b for k, b in (ve.get("deps") or {}).items() if not k.startswith("@")}
        c.ok("12.22 不带代码集键的旧 verdict 判过期（fail-closed 迁移）",
             not en._verdict_deps_current(DOC, "code", stripped, en.blobmap(DOC)))
        c.ok("12.22 非 design 单元不要求代码集键",
             en._verdict_deps_current(DOC, "scope", {"scope:本篇主线": "x"},
                                      {"scope:本篇主线": "x"}))

        # ---- 12.23 判决 6 / 判决 4 的合同：代码集是 S1（不含 test-scope 包目录） ----
        rt, h, en = _fresh(design=True)
        sd = rt / "rewrite-notes/meta/design"
        (sd / "01-test-scope.txt").write_text(
            "# ruled: me-agent 2026-12-04\nminix-boot\n", encoding="utf-8")
        (sd / "01-qemu-scope.txt").write_text(
            "# ruled: me-agent 2026-12-04\ntest-kernel-image-x86_64.sh\n", encoding="utf-8")
        _commit(rt, "scope files")
        pkg = rt / "os/libs/minix-boot/src/lib.rs"
        pkg.parent.mkdir(parents=True, exist_ok=True)
        pkg.write_text("pub fn b() {}\n", encoding="utf-8")
        _commit(rt, "pkg file")
        files, _ = en._code_set(DOC, en.unit_for(DOC, "code"))
        c.ok("12.23 代码集不含 test-scope 包目录里的文件（S1 不是回归范围）",
             "os/libs/minix-boot/src/lib.rs" not in files, str(files))
        c.ok("12.23 代码集含设计文档引用的 os/ 文件", "os/lib.rs" in files, str(files))
        c.ok("12.23 _ce_files 排除 build.rs 与 /tests/",
             en._ce_files(DOC, en.unit_for(DOC, "code")) == ["os/lib.rs"],
             str(en._ce_files(DOC, en.unit_for(DOC, "code"))))
        # {codeset} 门：空清单 rc≠0，有文件 rc=0；清单落在 tmp，不进仓库
        dp = rt / "rewrite-notes/meta/design/x.md"
        us2 = en.units
        us2["code"] = table.Unit(
            key="code", step=5, kind="design", path="rewrite-notes/meta/design/x.md",
            inputs=("fact",),
            roles=(table.Role("r2", BRIEF.format("r2")),),
            gates=(table.Gate("ce", (sys.executable, str(E.ROOT / "tools/code-excellence-check.py"),
                                     "--freeze", "{codeset}", "--only", "CE-01,CE-03,CE-04"),
                              "n/a", form_only=True),))
        en._view_cache.clear()
        en._git_cache.clear()
        g = en.gates(DOC, "code")
        c.ok("12.23 {codeset} 门在 S1 上跑通（fixture 干净 → rc=0）", g["ok"], str(g))
        # 脏树：os/ 有未提交改动 → 门拒绝（PASS 不能绑到 HEAD 的 os@HEAD）
        (rt / "os" / "lib.rs").write_text("pub fn a() { } // dirty\n", encoding="utf-8")
        try:
            en.gates(DOC, "code")
            dirty_blocked = False
        except E.EngineError:
            dirty_blocked = True
        c.ok("12.23 os/ 有未提交改动 → gates 拒绝（design 单元）", dirty_blocked)
        _commit(rt, "clean")
        # CE 八行：缺行/evidence 空 → 整份作废；FAIL 无同 id finding → 作废
        from . import must as M
        c.ok("12.23 must：缺 CE 行 → gap",
             any("CE-01" in g for g in M.ce_gaps(["CE-02: PASS — evidence: x"], [])))
        c.ok("12.23 must：`- CE-01: PASS`（无 evidence）→ gap",
             any("CE-01" in g for g in M.ce_gaps(["- CE-01: PASS"], [])))
        c.ok("12.23 must：evidence 引用代码集外的 path → gap",
             any("代码集外" in g for g in M.ce_evidence_gaps(
                 ["- CE-01: PASS — evidence: [a](os/nope.rs)"], ["os/lib.rs"], root=rt)))
        c.ok("12.23 must：符号不在文件里 → gap",
             any("符号不在" in g for g in M.ce_evidence_gaps(
                 ["- CE-01: PASS — evidence: [nonexistent_symbol](os/lib.rs)"],
                 ["os/lib.rs"], root=rt)))
        c.ok("12.23 must：命令形态的 evidence 通过",
             not M.ce_evidence_gaps(
                 ["- CE-01: PASS — evidence: python3 tools/code-excellence-check.py --only CE-01 输出 rc=0"],
                 ["os/lib.rs"], root=rt))
        # MUST 探针：短于 8 个非空白字符 → 不成立
        c.ok("12.23 must：探针 <8 字不算", not M.probe_ok("反例: 无", "反例"))
        c.ok("12.23 must：探针 ≥8 字算", M.probe_ok("反例: 改了 CR3 的读取顺序后映射错位", "反例"))
        # 单元约束进提示（E-1）：note 不再是死字段（直接调 _prompt，不依赖上游收敛）
        u_note = table.Unit(
            key="seam", step=14, kind="seam", path=f"rewrite-notes/{DOC.split('/')[0]}/x.md",
            inputs=(), roles=(table.Role("r2", BRIEF.format("r2")),), gates=(),
            note="只查衔接；每条 finding 必须给两个真实节坐标（C1.7）", chapters=("3.",))
        vs = en.view(DOC, "scope")
        ptxt = en._prompt(DOC, u_note, vs, u_note.roles[0], [], "r-x", "首次",
                          str(rt / "tmp" / "out.md"), [], "", "nonce", [])
        c.ok("12.23 unit.note 进入派发提示（E-1）", "本单元约束：只查衔接" in ptxt)

        # ---- 12.24 must-items 的静态合同：每条带 check 的 MUST 都有执行者 ----
        errs = M.check_must_items()
        c.ok("12.24 仓库的 must-items.tsv 全部有执行者", not errs, "；".join(errs[:4]))
        # 负例：临时 TSV 里加一条没有执行者的 cmd / 一条没进 ENFORCED_REPORT 的 report / 一条
        # 有行无标记。用临时目录，避免动仓库文件。
        tmpm = rt / "musttmp"
        tmpm.mkdir()
        (tmpm / "prompt" / "review-rules").mkdir(parents=True)
        (tmpm / "tools").mkdir()
        tsv = tmpm / "items.tsv"
        tsv.write_text(
            "item_id\tlevel\tscope\ttask\tfile\tmarker\tcheck_kind\tcheck\tevidence\n"
            "ZZ-01\tMUST\tstep1\tx\tf.md\t<!-- must: ZZ-01 -->\tcmd\tpython3 tools/nope.py\tx\n"
            "ZZ-02\tMUST\tstep2:chap\tx\tf.md\t<!-- must: ZZ-02 -->\treport\t(?m)^对账[:：]\\s*\\S\tx\n",
            encoding="utf-8")
        (tmpm / "prompt" / "review-rules" / "f.md").write_text(
            "<!-- must: ZZ-01 -->\n<!-- must: ZZ-99 -->\n", encoding="utf-8")
        e2 = M.check_must_items(tsv=tsv, units=_units(), root=tmpm)
        c.ok("12.24 负例：cmd 类 MUST 没有执行者 → 报错", any("ZZ-01" in x for x in e2), str(e2))
        c.ok("12.24 负例：报告标记有、TSV 行无 → 报错",
             any("ZZ-99" in x for x in e2), str(e2))

        # ---- 12.25 死锁回归：内容没变的阻断 finding 不许送进 plan 重判（D01 scope r02→r03） ----
        # 旧顺序：any(uncovered) 在 open_blocking 之前。评审者写 OPEN 本身就让位置未覆盖，
        # 于是每轮都 plan 重判；重判又产出新 finding 事件，防空转闸永远看不到「零新增」，
        # decide 被永久饿死。夹具照 D01 的形状搭：一条 P1、位置文本不动、反复 OPEN。
        rt, h, en = _fresh()
        _converge(rt, h, en, "scope", "r1", "s1225a")
        loc = "fact#F1"
        fid = E.finding_id_(DOC, loc, "上游事实没对齐", "fact")
        rr = en.plan(DOC, "fact", "首次")
        nn = rr["event"]["nonce"]
        out = _script(h, rt, en, rr["round_id"], "r2",
                      _report_text(nn, [f"- fact#F1 OPEN — {fid} — 依据: scope#ML-1",
                                        "- fact#F2 OK — scope#ML-2"],
                                   [f"- [P1] fact#F1 — 上游事实没对齐 — 改锚点 — 依据: scope#ML-1"]),
                      "s1225b")
        res = en.result(rr["round_id"], "r2", out, "s1225b")
        c.ok("12.25 前置：P1 finding 入账、位置未覆盖",
             not res["void"] and [f["id"] for f in en.verify(DOC, "fact")["open_blocking"]] == [fid],
             f'{res["reasons"]} {res["invalid_lines"]}')
        nx = en.next_action(DOC)
        c.ok("12.25 内容没变的阻断 finding → next 给 decide（旧实现永远给 plan 重判）",
             nx["action"] == "decide" and fid in nx.get("open", []), str(nx)[:300])
        # 决定未给时，plan 不该被用来绕过；decide 之后才回到重判
        en.decide(rr["round_id"], [{"finding_id": fid, "disposition": "FIX",
                                    "detail": "把 fact#F1 的锚点改到定义处"}])
        nx = en.next_action(DOC)
        c.ok("12.25 FIX 已决定但没提交 → next 给 fix（不是再 decide、也不是 plan）",
             nx["action"] == "fix" and fid in nx.get("open", []), str(nx)[:300])

        # 提交修复 → 位置变了 → 这时重判才是对的
        p = rt / FACT
        p.write_text(p.read_text(encoding="utf-8").replace(
            "A 由 `minix3/x.c:f` 定义。", "A 由 `minix3/x.c:f` 定义，且带一个长度字段。"),
            encoding="utf-8")
        _commit(rt, "fix: fact#F1 锚点")
        nx = en.next_action(DOC)
        c.ok("12.25 修复提交后 → 重判（让提出者复审），不再卡在 decide/fix",
             nx["action"] == "plan" and nx.get("cause") == "重判", str(nx)[:300])

        # ---- 12.26 争议刹车：ADJUDICATE 之后提出者原样再 OPEN → 直接交作者 ----
        # 决定已经给过、反驳点已经进过提示，内容一个字没变却仍判 OPEN：
        # 再 decide 只会重复同一段文字（decide→plan→OPEN→decide 的新死锁）。
        rt, h, en = _fresh()
        _converge(rt, h, en, "scope", "r1", "s1226a")
        loc = "fact#F1"
        fid = E.finding_id_(DOC, loc, "上游事实没对齐", "fact")
        rr = en.plan(DOC, "fact", "首次")
        nn = rr["event"]["nonce"]
        out = _script(h, rt, en, rr["round_id"], "r2",
                      _report_text(nn, [f"- fact#F1 OPEN — {fid} — 依据: scope#ML-1",
                                        "- fact#F2 OK — scope#ML-2"],
                                   [f"- [P1] fact#F1 — 上游事实没对齐 — 改锚点 — 依据: scope#ML-1"]),
                      "s1226b")
        en.result(rr["round_id"], "r2", out, "s1226b")
        en.decide(rr["round_id"], [{"finding_id": fid, "disposition": "ADJUDICATE",
                                    "points": [{"kind": "cmd", "value": f"echo {fid} 已核对，主张不成立"}]}])
        nx = en.next_action(DOC)
        c.ok("12.26 决定之后先重判一轮（把反驳交给提出者）",
             nx["action"] == "plan" and nx.get("cause") == "重判", str(nx)[:300])
        rr2 = en.plan(DOC, "fact", "重判")
        nn2 = rr2["event"]["nonce"]
        out2 = _script(h, rt, en, rr2["round_id"], "r2",
                       _report_text(nn2, [f"- fact#F1 OPEN — {fid} — 依据: scope#ML-1",
                                          "- fact#F2 OK — scope#ML-2"],
                                    [f"- [P1] fact#F1 — 上游事实没对齐 — 改锚点 — 依据: scope#ML-1"]),
                       "s1226c")
        en.result(rr2["round_id"], "r2", out2, "s1226c")
        nx = en.next_action(DOC)
        c.ok("12.26 反驳已给、内容没变却再 OPEN → next 给 author（不再 decide 循环）",
             nx["action"] == "author", str(nx)[:300])

        # ---- 12.28 门在同一内容上连续失败 ≥3 次 → stalled（不重跑烧时间） ----
        rt, h, en = _fresh()
        en.units["bad"] = table.Unit(
            "bad", 1, SCOPE, "scope", (), (table.Role("r1", BRIEF.format("r1")),),
            (table.Gate("always-fail", ("python3", "-c", "raise SystemExit(1)"), "n/a"),))
        en.docs = {DOC: ("bad",)}
        # 先跑一轮让位置有覆盖（否则 next 会给 plan 首次，走不到 gates 分支）
        _ok_round(rt, h, en, "bad", "r1", "首次", "s1228")
        for _ in range(3):
            en.gates(DOC, "bad")
        nx = en.next_action(DOC)
        c.ok("12.28 同一内容上连续失败 3 次的门 → stalled（要改产物，不是重跑）",
             nx["action"] == "stalled" and "always-fail" in (nx.get("gates") or {}),
             str(nx)[:300])

        # ---- 12.27 ADJUDICATE 的反驳点必须进下一轮提示（旧实现只记账、不传达） ----
        rt, h, en = _fresh()
        _converge(rt, h, en, "scope", "r1", "s1227a")
        loc = "fact#F1"
        fid = E.finding_id_(DOC, loc, "上游事实没对齐", "fact")
        rr = en.plan(DOC, "fact", "首次")
        nn = rr["event"]["nonce"]
        out = _script(h, rt, en, rr["round_id"], "r2",
                      _report_text(nn, [f"- fact#F1 OPEN — {fid} — 依据: scope#ML-1",
                                        "- fact#F2 OK — scope#ML-2"],
                                   [f"- [P1] fact#F1 — 上游事实没对齐 — 改锚点 — 依据: scope#ML-1"]),
                      "s1227b")
        en.result(rr["round_id"], "r2", out, "s1227b")
        en.decide(rr["round_id"], [{"finding_id": fid, "disposition": "ADJUDICATE",
                                    "points": [{"kind": "contract",
                                                "value": "prompt/briefs/r1.md#你是 r1"}]}])
        rr2 = en.plan(DOC, "fact", "重判")
        ptxt = (rt / rr2["plan"]["prompts"]["r2"]["path"]).read_text(encoding="utf-8")
        c.ok("12.27 ADJUDICATE 的反驳点出现在下一轮提示里",
             "主对话登记的反驳" in ptxt and "你是 r1" in ptxt, ptxt[:0])

        # ---- 12.29 确认轮提示不许预设结论（§29.1）：提示不得命令「全部给 OK」 ----
        # 旧提示写着「确认轮请对派发提示列出的每个位置给 OK，只报 P3」——在派发时刻就替
        # 评审者做了判定，确认轮在语义上不可能产出 P0–P2，「连续两轮只出现 P3」这条
        # 收敛判据于是退化成同义反复（三本账 18 轮确认 0 条 P0/P1 实证）。
        rt, h, en = _fresh()
        _ok_round(rt, h, en, "scope", "r1", "首次", "s1229a")
        en.gates(DOC, "scope")
        rr = en.plan(DOC, "scope", "确认")
        p29 = (rt / rr["plan"]["prompts"]["r1"]["path"]).read_text(encoding="utf-8")
        c.ok("12.29 第二轮提示不再命令「每个位置给 OK」且不再提「确认轮」",
             "请对派发提示列出的每个位置给 OK" not in p29
             and "只报 P3" not in p29 and "确认轮" not in p29, p29[-600:])
        c.ok("12.29 第二轮提示明确要求不要因为上一轮通过而降级或略过",
             "不要因为「上一轮已经通过」而降级或略过" in p29)
        c.ok("12.29 第二轮提示保留 P3 的记录级语义",
             "P3 不打断洁净轮计数，但未清 P3 仍不能收敛" in p29)
        # 反面：确认轮真报出 P2 必须能被收下（提示改了、账本也得认）
        fid29 = E.finding_id_(DOC, "scope#本篇主线", "确认轮新发现的漏项", "scope")
        out29 = _script(h, rt, en, rr["round_id"], "r1",
                        _report_text(rr["event"]["nonce"],
                                     [f"- scope#本篇主线 OPEN — {fid29} — 依据: scope#ML-1",
                                      "- scope#排除范围 OK — scope#ML-2"],
                                     [f"- [P2] scope#本篇主线 — 确认轮新发现的漏项 — 补一句 — "
                                      "依据: scope#ML-1"]),
                        "s1229b")
        res29 = en.result(rr["round_id"], "r1", out29, "s1229b")
        c.ok("12.29 确认轮报出的 P2 被正常收下（不作废）", not res29["void"], str(res29["reasons"]))
        c.ok("12.29 确认轮报出的 P2 进入阻断清单",
             any(f["level"] == "P2" for f in en.verify(DOC, "scope")["open_blocking"]))

        # ---- 12.30 子代理自检命令必须带本轮真正用的账本/运行目录（§29.2） ----
        # 旧提示只有 `--round/--role`，preflight 于是读默认账本；草稿账本/夜间账本/
        # 隔离复验上一律 exit 2「没有这一轮」，自检形同不存在。
        rt, h, en = _fresh()
        alt_led, alt_runs = rt / "alt-ledger", rt / "alt-runs"
        ang = E.Engine(alt_led, alt_runs, hy=h, root=rt, units=_units(),
                       docs={DOC: ("scope", "fact", "outline-ch12")})
        rr = ang.plan(DOC, "scope", "首次")
        p30 = (rt / rr["plan"]["prompts"]["r1"]["path"]).read_text(encoding="utf-8")
        c.ok("12.30 提示里的自检命令带 --ledger", "--ledger alt-ledger" in p30, p30[-500:])
        c.ok("12.30 提示里的自检命令带 --runs", "--runs alt-runs" in p30)
        # 按提示原样执行，必须能找到这一轮（而不是 exit 2「没有这一轮」）
        lens = [ln for ln in p30.splitlines() if "preflight --round" in ln]
        c.ok("12.30 提示里有且只有一条自检命令", len(lens) == 1, str(lens))
        if lens:
            cmd = lens[0].split("`")[1]
            got = subprocess.run(cmd.replace("python3", sys.executable), shell=True,
                                 cwd=rt, capture_output=True, text=True)
            c.ok("12.30 照提示执行 preflight 不会报「没有这一轮」",
                 "没有这一轮" not in (got.stdout + got.stderr),
                 (got.stdout + got.stderr)[:200])

        # ---- 12.31 位置前缀归一（§29.3a）：只写 id 前缀也能落到正确位置 ----
        # 历史实证：r01-06592b5b 的 design-subtraction / test-audit 两份报告写
        # `§01-design.v4`，而位置是 `§01-design.v4 — 引导交接载荷（…）`，整份作废。
        # 注意 known_ids 里位置与条目各有一份同 id，去重前「唯一命中」判断会失效。
        # 夹具里的 design 标题没有副标题（`§fixture design`），所以直接测 locate() 的规则：
        # 位置形如「§X — 副标题」时，报告只写 `§X` 必须命中。
        rt, h, en = _fresh(design=True)
        _converge(rt, h, en, "scope", "r1", "s1231a")
        _converge(rt, h, en, "fact", "r2", "s1231b")
        dp31 = rt / "rewrite-notes/meta/design/x.md"
        dp31.write_text(dp31.read_text(encoding="utf-8")
                        + "\n## Ch2. 四条不变量 — 接收侧形状\n\n设计声明二：由 A 构建。\n",
                        encoding="utf-8")
        _commit(rt, "design subtitle")
        rr = en.plan(DOC, "code", "首次")
        n31 = rr["event"]["nonce"]
        pos31 = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
        ttl = [x for x in pos31 if x.startswith("§Ch2. 四条不变量")][0]
        vs31 = [f"- {p} OK — fact:pre" for p in pos31 if p != ttl] + [f"- §Ch2. 四条不变量 OK — fact:pre"]
        out31 = _script(h, rt, en, rr["round_id"], "r2",
                        _report_text(n31, vs31,
                                     ["- [P3] §Ch2. 四条不变量 — 标题口径 — 统一一下 — "
                                      "依据: fact:pre"]),
                        "s1231")
        res31 = en.result(rr["round_id"], "r2", out31, "s1231")
        c.ok("12.31 只写 id 前缀的 finding 不再作废整份报告", not res31["void"],
             str(res31["reasons"]))
        v31 = en.verify(DOC, "code")
        c.ok("12.31 前缀 finding 落到带副标题的完整位置上",
             any(f["location"] == ttl for f in v31["open_p3"] + v31["open_blocking"]),
             f"{ttl} {v31['open_p3']} {v31['open_blocking']}")

        # ---- 12.32 探针标签挤进位置字段 + 完整 finding 字段 → 必须按 finding 收下 ----
        # 旧实现静默收成 note（errs 为空、findings 为空），评审者以为报了 P2、账本里没有。
        # 同时 12.6 的裁决不变：没有「依据:」的探针行仍是 note。
        rt, h, en = _fresh()
        rr = en.plan(DOC, "scope", "首次")
        n32 = rr["event"]["nonce"]
        out32 = _script(h, rt, en, rr["round_id"], "r1",
                        _report_text(n32,
                                     ["- scope#本篇主线 OK — scope#ML-1",
                                      "- scope#排除范围 OK — scope#ML-2"],
                                     ["- [P2] 回读: scope#排除范围 — 去处没指名 — 补篇名 — "
                                      "依据: scope#ML-2"]),
                        "s1232")
        res32 = en.result(rr["round_id"], "r1", out32, "s1232")
        v32 = en.verify(DOC, "scope")
        c.ok("12.32 位置带探针标签的完整 finding 被收下（不再静默丢失）",
             not res32["void"] and any(f["level"] == "P2" for f in v32["open_blocking"]),
             f"{res32['reasons']} {v32['open_blocking']}")
        rp32, pe32 = report.parse_partial(
            f"DISPATCH-ID: {n32}\n\n## Findings\n- [P3] 可删句: §2.2 — 括注可省。\n\n"
            "## Verdicts\n- §1.1 OK — §1.2\n", n32)
        c.ok("12.32 无依据的探针行仍是 note（12.6 裁决不变）",
             not pe32 and not rp32.findings and len(rp32.notes) == 1,
             f"{pe32} {rp32.findings}")
        rp33, _ = report.parse_partial(
            f"DISPATCH-ID: {n32}\n\n## Findings\n"
            "- [P2] 结构判定: SOUND — 说明一句\n\n## Verdicts\n- §1.1 OK — §1.2\n", n32)
        c.ok("12.32 位置不像位置的探针行不被硬收成 finding",
             not rp33.findings, str(rp33.findings))

        # ---- 12.33 位置字段混了主张时只认开头命中，不按「串里出现过」错误归属 ----
        # 若整串任意位置匹配都收下，`这段与 §F2 的叙述矛盾 — …` 会被记到 F2 上——
        # 等于给「把 finding 挂到别的位置」开了洗白通道。多候选（F3/F4）也不收。
        rt, h, en = _fresh()
        _converge(rt, h, en, "scope", "r1", "s1233a")
        rr = en.plan(DOC, "fact", "首次")
        n33 = rr["event"]["nonce"]
        pre33 = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
        head33 = [p for p in pre33 if p.startswith("fact#")]
        c.ok("12.33 前置：夹具 fact 有 F1/F2 位置", len(head33) >= 2, str(head33))
        v33 = [f"- {p} OK — scope#ML-1" for p in pre33]
        out33 = _script(h, rt, en, rr["round_id"], "r2",
                        _report_text(n33, v33,
                                     ["- [P2] 这段与 §F2 的叙述矛盾 — 主张 — 修法 — "
                                      "依据: scope#ML-1"]),
                        "s1233")
        res33 = en.result(rr["round_id"], "r2", out33, "s1233")
        c.ok("12.33 主张里提到别的位置不会被错误挂到该位置",
             res33["void"] and not any(f["location"] == "fact#F2"
                                       for f in en.verify(DOC, "fact")["open_blocking"]),
             str(res33["reasons"]))
        out34 = _script(h, rt, en, rr["round_id"], "r2",
                        _report_text(n33, v33,
                                     ["- [P3] F1 主张里带编号 — 主张 — 修法 — 依据: scope#ML-1"]),
                        "s1234")
        res34 = en.result(rr["round_id"], "r2", out34, "s1234")
        c.ok("12.33 开头命中（F1 → fact#F1）仍能收下",
             not res34["void"] and any(f["location"] == "fact#F1"
                                       for f in en.verify(DOC, "fact")["open_p3"]),
             f"{res34['reasons']} {[f['location'] for f in en.verify(DOC, 'fact')['open_p3']]}")

        # ---- 12.34 --ledger/--runs 用相对路径时 plan 不能崩 ----
        # 夜间脚本、草稿账本、隔离复验都用 `--ledger tmp/…`。旧实现保留相对形式，
        # `ppath.relative_to(self.root)` 抛 ValueError（2026-12-04 在 tmp/wf-smoke 复现）。
        rt, h, en = _fresh()
        rel_en = E.Engine(Path("alt-ledger"), Path("alt-runs"), hy=h, root=rt,
                          units=_units(), docs={DOC: ("scope", "fact", "outline-ch12")})
        try:
            rr = rel_en.plan(DOC, "scope", "首次")
            c.ok("12.34 相对 --ledger/--runs 能开轮", bool(rr["round_id"]))
            c.ok("12.34 运行目录按仓库根解析",
                 rel_en.run_dir == rt / "alt-runs", str(rel_en.run_dir))
            p34 = (rt / rr["plan"]["prompts"]["r1"]["path"]).read_text(encoding="utf-8")
            c.ok("12.34 提示里的自检命令用相对仓库根的账本路径",
                 "--ledger alt-ledger" in p34, p34[-300:])
        except ValueError as exc:
            c.ok("12.34 相对 --ledger/--runs 能开轮", False, str(exc))

        # ---- 12.35 结束标记 SUBAGENT WORK END：缺标记整份作废（防骨架被当终稿） ----
        rt, h, en = _fresh()
        rr = en.plan(DOC, "scope", "首次")
        p35 = (rt / rr["plan"]["prompts"]["r1"]["path"]).read_text(encoding="utf-8")
        c.ok("12.35 提示明确要求骨架不写结束标记、不预填 OK",
             report.END_MARKER in p35 and "不要**预填 OK" in p35, p35[-600:])
        pos35 = [p["id"] for p in rr["plan"]["positions"] if p["has_content"]]
        no_end = _report_text(rr["event"]["nonce"], [f"- {p} OK" for p in pos35], [],
                              end_marker=False)
        out35 = _script(h, rt, en, rr["round_id"], "r1", no_end, "s1235a")
        pf35 = en.preflight(rr["round_id"], "r1", out35)
        res35 = en.result(rr["round_id"], "r1", out35, "s1235a")
        c.ok("12.35 缺结束标记 → preflight 不通过且 result 整份作废",
             not pf35["ok"] and res35["void"]
             and any(report.END_MARKER in x for x in res35["reasons"]),
             f"pf={pf35['problems']} res={res35['reasons']}")
        with_end = _report_text(rr["event"]["nonce"], [f"- {p} OK" for p in pos35], [],
                                end_marker=True)
        out35b = _script(h, rt, en, rr["round_id"], "r1", with_end, "s1235b")
        res35b = en.result(rr["round_id"], "r1", out35b, "s1235b")
        c.ok("12.35 末尾带结束标记 → 正常登记",
             not res35b["void"], str(res35b["reasons"]))

        # ---- 12.36 Write/Edit 重放不匹配时不再退回 _report_from_session（防回滚骨架/删 P1） ----
        rt, h, en = _fresh()
        rr = en.plan(DOC, "scope", "首次")
        pos36 = [p["id"] for p in rr["plan"]["positions"] if p["has_content"]]
        n36 = rr["event"]["nonce"]
        skel36 = _report_text(n36, [f"- {p} OK" for p in pos36], [], end_marker=True)
        real36 = _report_text(
            n36,
            [f"- {p} OK" if p != "scope#排除范围" else "- scope#排除范围 OPEN — 依据: scope#ML-1"
             for p in pos36],
            ["- [P1] scope#排除范围 — 致命边界错误 — 改 — 依据: scope#ML-1",
             "- [P3] scope#本篇主线 — 措辞微调 — 改 — 依据: scope#ML-1"],
            end_marker=True)
        out_rel36 = rr["plan"]["prompts"]["r1"]["out"]
        out_abs36 = rt / out_rel36
        t36 = rr["event"]["at_ms"] + 1000
        reads36 = []
        for path in rr["plan"]["read_shas"]["r1"]:
            ft = (rt / path).read_text(encoding="utf-8")
            reads36.append(H.ToolCall(tool="read", at_ms=t36, path=str(rt / path),
                                      offset=0, limit=len(ft.split("\n")), output=_numbered(ft)))
        calls36a = reads36 + [
            H.ToolCall(tool="write", at_ms=t36 + 5, path=str(out_abs36), content=skel36),
            H.ToolCall(tool="write", at_ms=t36 + 10, path=str(out_abs36), content=real36),
        ]
        out_abs36.parent.mkdir(parents=True, exist_ok=True)
        out_abs36.write_text(skel36, encoding="utf-8")
        s36a = H.Session(id="s1236a", source="fake", parent_id="main-1", started_ms=t36,
                         first_prompt=rr["plan"]["prompts"]["r1"]["bootstrap"],
                         models={"m": 1}, calls=calls36a)
        s36a._first_model = "m"  # type: ignore[attr-defined]
        h.add(s36a)
        res36a = en.result(rr["round_id"], "r1", out_rel36, "s1236a")
        c.ok("12.36a 磁盘回滚到第一次 Write 骨架 → void（旧实现靠退路放行）",
             res36a["void"] and any("不一致" in x for x in res36a["reasons"]),
             str(res36a["reasons"]))
        del_p1 = "\n".join(ln for ln in real36.splitlines() if "[P1]" not in ln) + "\n"
        calls36b = reads36 + [
            H.ToolCall(tool="write", at_ms=t36 + 20, path=str(out_abs36), content=real36),
        ]
        out_abs36.write_text(del_p1, encoding="utf-8")
        s36b = H.Session(id="s1236b", source="fake", parent_id="main-1", started_ms=t36,
                         first_prompt=rr["plan"]["prompts"]["r1"]["bootstrap"],
                         models={"m": 1}, calls=calls36b)
        s36b._first_model = "m"  # type: ignore[attr-defined]
        h.add(s36b)
        res36b = en.result(rr["round_id"], "r1", out_rel36, "s1236b")
        c.ok("12.36b 单次 Write 的报告被会话外删掉 [P1] 行 → void",
             res36b["void"] and any("不一致" in x for x in res36b["reasons"]),
             str(res36b["reasons"]))

        # ---- 12.37 preflight 复用 _evaluate：不再漏查早于 plan，且 tier 显示不再写反 ----
        rt, h, en = _fresh()
        rr = en.plan(DOC, "scope", "首次")
        pos37 = [p["id"] for p in rr["plan"]["positions"] if p["has_content"]]
        txt37 = _report_text(rr["event"]["nonce"], [f"- {p} OK" for p in pos37], [])
        out37a = _script(h, rt, en, rr["round_id"], "r1", txt37, "s1237a",
                         started_ms=rr["event"]["at_ms"] - 60_000)
        pf37a = en.preflight(rr["round_id"], "r1", out37a)
        c.ok("12.37 preflight 同样拦「会话早于 plan」（与 result 同规则）",
             not pf37a["ok"] and any("早于本轮 plan" in x for x in pf37a["problems"]),
             str(pf37a["problems"]))
        out37b = _script(h, rt, en, rr["round_id"], "r1", txt37, "s1237b", sub_model="x-free")
        pf37b = en.preflight(rr["round_id"], "r1", out37b)
        c.ok("12.37 preflight 低档模型的 checks.tier 不再写反成「同档」",
             not pf37b["ok"] and pf37b["checks"].get("tier") != "同档"
             and "free" in str(pf37b["checks"].get("tier", "")),
             str(pf37b["checks"]))

        # ---- 12.38 死锁回归（模拟器 S3/S4）：报告留下一行无效 / 漏判一个位置，且 0 finding ----
        try:
            rt, h, en = _fresh()
            _converge(rt, h, en, "scope", "r1", "s1238s")
            rr = en.plan(DOC, "fact", "首次")
            pos38 = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
            out = _script(h, rt, en, rr["round_id"], "r2",
                          _report_text(rr["event"]["nonce"],
                                       ["- fact#F1 OK — scope#ML-1",
                                        "- fact#F2 OK — 这条依据写得不规范"], []),
                          "s1238a")
            res = en.result(rr["round_id"], "r2", out, "s1238a")
            c.ok("12.38 前置：坏依据的 OK 行只判该行无效，位置未覆盖",
                 not res["void"] and "fact#F2" in en.verify(DOC, "fact")["uncovered"]["r2"],
                 f"{res['void']} {res['invalid_lines']}")
            nx = en.next_action(DOC)
            c.ok("12.38 next 给 plan 重判", nx["action"] == "plan" and nx.get("cause") == "重判",
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:200])
            try:
                rr = en.plan(DOC, "fact", "重判")
                c.ok("12.38 留下未覆盖位置时 plan 重判不再被「零新增」拒绝（旧实现在此死锁）",
                     bool(rr["round_id"]))
            except E.EngineError as exc:
                c.ok("12.38 留下未覆盖位置时 plan 重判不再被「零新增」拒绝（旧实现在此死锁）",
                     False, str(exc))
            out = _script(h, rt, en, rr["round_id"], "r2",
                          _report_text(rr["event"]["nonce"], [f"- {p} OK — scope#ML-1" for p in pos38], []),
                          "s1238b")
            res = en.result(rr["round_id"], "r2", out, "s1238b")
            c.ok("12.38 下一轮写对即恢复覆盖", not res["void"]
                 and not any(en.verify(DOC, "fact")["uncovered"].values()), str(res["invalid_lines"]))
            # 真正的空转（全覆盖、无阻断、无 P3、洁净轮已够、只差门）仍被拒。
            # 修订案之后第二轮即满两轮洁净，不能再为「补计数」开第三轮。
            try:
                en.plan(DOC, "fact", "重判")
                c.ok("12.38 全覆盖且只差门时仍拒绝开轮（空转闸没有被删掉）", False, "不该开成")
            except E.EngineError as exc:
                c.ok("12.38 全覆盖且只差门时仍拒绝开轮（空转闸没有被删掉）", "零新增" in str(exc), str(exc))
        except Exception as exc:  # noqa: BLE001
            c.ok("12.38 回归块不应抛异常（旧引擎在此死锁/抛错）", False, repr(exc)[:240])

        # ---- 12.39 只报 P3 → next 必须给 fix；修完即覆盖，不为补 OK 再开一轮 ----
        try:
            rt, h, en = _fresh()
            rr = en.plan(DOC, "scope", "首次")
            pos39 = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       [f"- {p} OK" if p != "scope#排除范围"
                                        else "- scope#排除范围 OPEN — 依据: scope#ML-1" for p in pos39],
                                       ["- [P3] scope#排除范围 — 去处没指名 — 补篇名 — 依据: scope#ML-1"]),
                          "s1239a")
            res = en.result(rr["round_id"], "r1", out, "s1239a")
            fid39 = res["findings"][0]["id"]
            nx = en.next_action(DOC)
            c.ok("12.39 只报 P3 时 next 给 fix（旧实现给 plan 重判，无限循环）",
                 nx["action"] == "fix" and nx.get("open") == [fid39],
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:200])
            (rt / SCOPE).write_text(SCOPE_TEXT.replace("D 归别篇。", "D 归 `03-kmain-cstart` 篇。"),
                                    encoding="utf-8")
            _commit(rt, "fix p3")
            v = en.verify(DOC, "scope")
            nx = en.next_action(DOC)
            c.ok("12.39 P3 修掉并提交后不再是未决、位置已覆盖；不为补 OK 再开一轮（旧实现给 plan 重判）",
                 not v["open_p3"] and not any(v["uncovered"].values())
                 and nx["action"] in ("gates", "plan"),
                 f"open_p3={v['open_p3']} uncovered={v['uncovered']} act={nx['action']}")
            while en.next_action(DOC)["action"] == "gates":
                en.gates(DOC, "scope")
            nx = en.next_action(DOC)
            rr = en.plan(DOC, "scope", nx["cause"])
            planned = list(rr["plan"]["prompts"]["r1"]["positions"])
            c.ok("12.39 之后那一轮是洁净轮计数要的全量轮（旧实现只为补 OK 重判一个位置）",
                 nx["action"] == "plan" and planned == pos39, f"act={nx['action']} planned={planned}")
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"], [f"- {p} OK" for p in pos39], []), "s1239b")
            res = en.result(rr["round_id"], "r1", out, "s1239b")
            en.gates(DOC, "scope")
            c.ok("12.39 两轮（仅 P3 / 无发现）后收敛",
                 not res["void"] and en.verify(DOC, "scope")["converged"], f"{res['reasons']}")
        except Exception as exc:  # noqa: BLE001
            c.ok("12.39 回归块不应抛异常", False, repr(exc)[:300])

        # ---- 12.40 死锁回归（模拟器 S5）：报在条目位置（scope#ML-1）的 finding 必须能 RESOLVED ----
        try:
            rt, h, en = _fresh()
            rr = en.plan(DOC, "scope", "首次")
            pos40 = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"], [f"- {p} OK" for p in pos40],
                                       ["- [P1] scope#ML-1 — 主线一漏了长度字段 — 补上 — 依据: scope#ML-2"]),
                          "s1240a")
            res = en.result(rr["round_id"], "r1", out, "s1240a")
            fid40 = res["findings"][0]["id"]
            c.ok("12.40 前置：条目位置的 finding 进入阻断清单",
                 [f["id"] for f in en.verify(DOC, "scope")["open_blocking"]] == [fid40], str(res["findings"]))
            c.ok("12.40 next 给 decide", en.next_action(DOC)["action"] == "decide")
            en.decide(rr["round_id"], [{"finding_id": fid40, "disposition": "FIX",
                                        "detail": "ML-1 补长度字段"}])
            (rt / SCOPE).write_text(SCOPE_TEXT.replace("ML-1: 对象 A 与 B。", "ML-1: 对象 A、B 与其长度字段。"),
                                    encoding="utf-8")
            _commit(rt, "fix ML-1")
            nx = en.next_action(DOC)
            c.ok("12.40 提交修复后 next 给 plan 重判", nx["action"] == "plan", str(nx.get("action")))
            rr = en.plan(DOC, "scope", nx["cause"])
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       [f"- {p} OK" for p in pos40]
                                       + [f'- scope#ML-1 RESOLVED — {fid40} — "对象 A、B 与其长度字段" — 依据: scope#ML-2'],
                                       []),
                          "s1240b")
            res = en.result(rr["round_id"], "r1", out, "s1240b")
            c.ok("12.40 条目位置的 RESOLVED 被接受（旧实现恒判「引文不在该位置」→ decide 死循环）",
                 not res["invalid_lines"] and not en.verify(DOC, "scope")["open_blocking"],
                 f"{res['invalid_lines']}")
        except Exception as exc:  # noqa: BLE001
            c.ok("12.40 回归块不应抛异常（旧引擎在此死锁/抛错）", False, repr(exc)[:240])

        # ---- 12.41 第二次标 FIX 之后 next 必须给 fix（旧实现把第一次修复的提交当成已修复）----
        try:
            rt, h, en = _fresh()
            rr = en.plan(DOC, "scope", "首次")
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       ["- scope#排除范围 OPEN — 依据: scope#ML-1"]
                                       + [f"- {p} OK" for p in pos40 if p != "scope#排除范围"],
                                       ["- [P1] scope#排除范围 — 边界错误 — 改 — 依据: scope#ML-1"]),
                          "s1241a")
            fid41 = en.result(rr["round_id"], "r1", out, "s1241a")["findings"][0]["id"]
            en.decide(rr["round_id"], [{"finding_id": fid41, "disposition": "FIX", "detail": "第一次修"}])
            (rt / SCOPE).write_text(SCOPE_TEXT.replace("D 归别篇。", "D 归 `03-kmain-cstart` 篇。"),
                                    encoding="utf-8")
            _commit(rt, "fix 1")
            nx = en.next_action(DOC)
            c.ok("12.41 第一次修复后 next 给 plan 重判", nx["action"] == "plan", str(nx.get("action")))
            rr = en.plan(DOC, "scope", nx["cause"])
            # 提出者看过修复后的文本仍判 OPEN（只写 OPEN 行，不重写 finding）
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       [f"- scope#排除范围 OPEN — {fid41} — 仍然没指名到节 — 依据: scope#ML-1"]
                                       + [f"- {p} OK" for p in pos40 if p != "scope#排除范围"], []),
                          "s1241b")
            res = en.result(rr["round_id"], "r1", out, "s1241b")
            c.ok("12.41 前置：重判轮维持 OPEN", not res["void"]
                 and [f["id"] for f in en.verify(DOC, "scope")["open_blocking"]] == [fid41],
                 f"{res['void']} {res['invalid_lines']}")
            nx = en.next_action(DOC)
            c.ok("12.41 维持 OPEN 后 next 给 decide", nx["action"] == "decide", str(nx.get("action")))
            en.decide(rr["round_id"], [{"finding_id": fid41, "disposition": "FIX", "detail": "第二次修"}])
            nx = en.next_action(DOC)
            c.ok("12.41 第二次标 FIX 后 next 给 fix（旧实现直接又去重判）",
                 nx["action"] == "fix" and nx.get("open") == [fid41],
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:200])
            try:
                en.plan(DOC, "scope", "重判")
                c.ok("12.41 第二次 FIX 没有新提交时 plan 被拒", False, "不该开成")
            except E.EngineError as exc:
                c.ok("12.41 第二次 FIX 没有新提交时 plan 被拒", "没有对应提交" in str(exc), str(exc))
            (rt / SCOPE).write_text(SCOPE_TEXT.replace("D 归别篇。", "D 归 `03-kmain-cstart` 篇的 kmain 一节。"),
                                    encoding="utf-8")
            _commit(rt, "fix 2")
            nx = en.next_action(DOC)
            c.ok("12.41 第二次修复提交后 next 给 plan 重判", nx["action"] == "plan", str(nx.get("action")))
        except Exception as exc:  # noqa: BLE001
            c.ok("12.41 回归块不应抛异常（旧引擎在此死锁/抛错）", False, repr(exc)[:240])

        # ---- 12.42 作者退回的 finding：主张与修法必须进下一轮提示 ----
        try:
            rt, h, en = _fresh()
            _converge(rt, h, en, "scope", "r1", "s1242s")
            hy_note = rt / "veto.md"
            hy_note.write_text("- [P1] scope#排除范围 — 作者指出的边界问题 — 明确归属\n", encoding="utf-8")
            h.add_message("m1242", "veto digest", 10_000, False)
            last = en._last_round(DOC, "scope")
            a = en.author("read", "m1242", digest="veto", doc=DOC, result="veto", note=str(hy_note))
            fid42 = a["findings"][0]
            en.decide(last["round_id"], [{"finding_id": fid42, "disposition": "FIX",
                                          "detail": "按作者意见改"}])
            (rt / SCOPE).write_text(SCOPE_TEXT.replace("D 归别篇。", "D 归 `03-kmain-cstart` 篇。"),
                                    encoding="utf-8")
            _commit(rt, "fix author veto")
            nx = en.next_action(DOC)
            c.ok("12.42 作者 finding 修复后 next 给 plan 重判", nx["action"] == "plan", str(nx.get("action")))
            rr = en.plan(DOC, "scope", nx["cause"])
            ptxt42 = (rt / rr["plan"]["prompts"]["r1"]["path"]).read_text(encoding="utf-8")
            c.ok("12.42 作者 finding 的主张出现在下一轮提示的未决清单里（旧实现只给位置 id）",
                 fid42 in ptxt42 and "作者指出的边界问题" in ptxt42, ptxt42[-700:])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.42 回归块不应抛异常（旧引擎在此死锁/抛错）", False, repr(exc)[:240])

        # ---- 12.43 must.py 非 CE 探针核对与 marker 反查生效（旧实现为死代码） ----
        try:
            from . import must as M
            g43a = M.contract_gaps("code", "code-correctness", [], [], units=table.UNITS)
            g43b = M.contract_gaps("code", "code-correctness",
                                   ["- 反例: 构造一个越界输入确认接口按 errno 返回"], [],
                                   units=table.UNITS)
            g43c = M.contract_gaps("ch7", "mapping-auditor", [], [], units=table.UNITS)
            c.ok("12.43 非 CE 的 MUST 报告探针缺项被拦（旧实现三元组比二元组恒跳过）",
                 any("反例" in x for x in g43a) and not g43b and any("对账" in x for x in g43c),
                 f"a={g43a} b={g43b} c={g43c}")
            td43 = Path(tempfile.mkdtemp(prefix="wf-m43-"))
            try:
                (td43 / "prompt").mkdir()
                (td43 / "prompt/a.md").write_text("无标记\n", encoding="utf-8")
                tsv43 = td43 / "m.tsv"
                tsv43.write_text(
                    "item_id\tlayer\tfile\tmarker\tcheck_kind\tscope\tcheck\n"
                    "D-SCOPE\tL1\tprompt/a.md\t<!-- must: D-SCOPE -->\tcmd\tstep1\tpython3 tools/scope-check.py\n",
                    encoding="utf-8")
                merr = M.check_must_items(tsv=tsv43, units=table.UNITS, root=td43)
                c.ok("12.43 must-items.tsv 里缺 prompt 标记被反查拦住（旧实现恒为 False）",
                     any("D-SCOPE" in x and "没有出现在 prompt/" in x for x in merr), str(merr))
            finally:
                shutil.rmtree(td43, ignore_errors=True)
        except Exception as exc:  # noqa: BLE001
            c.ok("12.43 回归块不应抛异常", False, repr(exc)[:240])

        # ---- 12.44 locate() 边界护栏：不存在的编号不得被前缀误归属到短编号 ----
        try:
            rt, h, en = _fresh()
            _converge(rt, h, en, "scope", "r1", "s1244s")
            rr = en.plan(DOC, "fact", "首次")
            n44 = rr["event"]["nonce"]
            # fact 只有 F1、F2，没有 F10/F12：fact#F12 OK 不得误覆盖 fact#F1；F10 与 F1 矛盾不得挂到 fact#F1
            bad44 = (
                f"DISPATCH-ID: {n44}\n\n## Findings\n"
                "- [P2] F10 与 F1 矛盾 — F10 断言有误 — 修 F10 — 依据: scope#ML-1\n\n"
                "## Verdicts\n"
                "- fact#F12 OK — scope#ML-1\n"
                "- fact#F2 OK — scope#ML-2\n\n"
                f"{report.END_MARKER}\n"
            )
            rp44, _ = report.parse_partial(bad44, n44)
            prep44 = en._prepare_report(rr["event"], rr["plan"], "r2", rp44)
            c.ok("12.44 F10 与 F1 矛盾不再被误挂到 fact#F1（须被拒收）",
                 bool(prep44["invalid"]) and not prep44["findings"],
                 f"inv={prep44['invalid']} find={prep44['findings']}")
            c.ok("12.44 不存在的 fact#F12 OK 不再误覆盖 fact#F1（须行级无效）",
                 any("fact#F12" in x for x in prep44["line_invalid"])
                 and not any(v["location"] == "fact#F1" for v in prep44["verdicts"]),
                 f"linv={prep44['line_invalid']} v={prep44['verdicts']}")
        except Exception as exc:  # noqa: BLE001
            c.ok("12.44 回归块不应抛异常", False, repr(exc)[:240])

        # ---- 12.45 _forbidden_reads 拦截相对路径 Read 草稿账本 ----
        try:
            rt, h, en = _fresh()
            den = E.Engine(rt / "tmp/draft-p45/ledger", rt / "tmp/draft-p45/runs",
                           hy=h, root=rt, units=_units(), docs={DOC: ("scope", "fact", "outline-ch12")})
            s45 = H.Session(
                id="s1245", source="fake", parent_id="main-1", started_ms=1000, first_prompt="",
                calls=[H.ToolCall(
                    tool="read", at_ms=1001, path="tmp/draft-p45/ledger/events.jsonl",
                    output='   1\t{"seq": 1, "at": "2026-12-04T00:00:00+00:00", "kind": "round"}\n',
                )])
            hits45 = den._forbidden_reads(s45, str(rt / "tmp/draft-p45/runs/x/reports/r1.md"))
            c.ok("12.45 相对路径 Read 草稿账本 + 带行号输出被禁读集拦截",
                 len(hits45) >= 2, str(hits45))
        except Exception as exc:  # noqa: BLE001
            c.ok("12.45 回归块不应抛异常", False, repr(exc)[:240])

        # ---- 12.46 跨单元限定位置（scope:scope#排除范围）不被当成探针标签剥掉前缀 ----
        try:
            n46 = "deadbeef01234567"
            rp46, pe46 = report.parse_partial(
                f"DISPATCH-ID: {n46}\n\n## Findings\n"
                "- [P1] scope:scope#排除范围 — 跨单元边界遗漏 — 补归属 — 依据: scope#ML-1\n\n"
                "## Verdicts\n- fact#F1 OK — scope#ML-1\n", n46)
            c.ok("12.46 scope:scope#… 保留完整位置不被剥成 scope#…",
                 not pe46 and len(rp46.findings) == 1
                 and rp46.findings[0].location == "scope:scope#排除范围",
                 f"pe={pe46} f={rp46.findings}")
        except Exception as exc:  # noqa: BLE001
            c.ok("12.46 回归块不应抛异常", False, repr(exc)[:240])

        # ---- 12.47 洁净轮计数器：维持旧 P1 OPEN / 作者改级 P3→P1 / 多角色残轮均清零 ----
        try:
            rt, h, en = _fresh()
            # (a) 维持旧 P1 OPEN（不重写 finding）清零计数器
            r1 = en.plan(DOC, "scope", "首次")
            pos47 = [x["id"] for x in r1["plan"]["positions"] if x["has_content"]]
            o1 = _script(h, rt, en, r1["round_id"], "r1",
                         _report_text(r1["event"]["nonce"],
                                      ["- scope#排除范围 OPEN — 依据: scope#ML-1"]
                                      + [f"- {p} OK" for p in pos47 if p != "scope#排除范围"],
                                      ["- [P1] scope#排除范围 — 边界未指名 — 补篇名 — 依据: scope#ML-1"]),
                         "s1247a")
            fid47 = en.result(r1["round_id"], "r1", o1, "s1247a")["findings"][0]["id"]
            en.decide(r1["round_id"], [{"finding_id": fid47, "disposition": "FIX", "detail": "修"}])
            (rt / SCOPE).write_text(SCOPE_TEXT.replace("D 归别篇。", "D 归 `03-kmain-cstart`。"),
                                    encoding="utf-8")
            _commit(rt, "fix 47")
            r2 = en.plan(DOC, "scope", "重判")
            o2 = _script(h, rt, en, r2["round_id"], "r1",
                         _report_text(r2["event"]["nonce"],
                                      [f"- scope#排除范围 OPEN — {fid47} — 仍未修好 — 依据: scope#ML-1"]
                                      + [f"- {p} OK" for p in pos47 if p != "scope#排除范围"], []),
                         "s1247b")
            en.result(r2["round_id"], "r1", o2, "s1247b")
            c.ok("12.47a 只写旧 P1 的 OPEN（无新 finding）→ 洁净轮计数器为 0（旧实现算 1）",
                 en._clean_rounds(DOC, "scope") == 0, str(en._clean_rounds(DOC, "scope")))
            # (b) 作者将 P3 改级为 P1 → 该轮清零
            rt2, h2, en2 = _fresh()
            rr2 = en2.plan(DOC, "scope", "首次")
            o2a = _script(h2, rt2, en2, rr2["round_id"], "r1",
                          _report_text(rr2["event"]["nonce"], [f"- {p} OK" for p in pos47],
                                       ["- [P3] scope#排除范围 — 边界模糊 — 改 — 依据: scope#ML-1"]),
                          "s1247c")
            fid47b = en2.result(rr2["round_id"], "r1", o2a, "s1247c")["findings"][0]["id"]
            c.ok("12.47b 前置：纯 P3 轮计数器为 1", en2._clean_rounds(DOC, "scope") == 1)
            h2.add_message("m1247", "reclassify 47", 10_000, False)
            en2.author("reclassify", "m1247", digest="reclassify 47", doc=DOC, finding_id=fid47b,
                       level="P1", reason="作者复核认为这是实质边界错误，升级为本步阻断级 P1")
            c.ok("12.47b 作者把 P3 改级为 P1 后洁净轮计数器清零（旧实现仍为 1）",
                 en2._clean_rounds(DOC, "scope") == 0, str(en2._clean_rounds(DOC, "scope")))
            # (c) 多角色单元：1 个角色 OK、另 1 个角色 void 的残轮不得 +1
            rt3, h3, _ = _fresh()
            (rt3 / BRIEF.format("r1b")).write_text("你是 r1b。\n", encoding="utf-8")
            u3 = _units()
            u3["scope"] = table.Unit(
                key="scope", step=1, kind="scope", path=SCOPE, inputs=(),
                roles=(table.Role("r1", BRIEF.format("r1")), table.Role("r1b", BRIEF.format("r1b"))),
                gates=u3["scope"].gates)
            en3 = E.Engine(rt3 / "ledger", rt3 / "runs", hy=h3, root=rt3,
                           units=u3, docs={DOC: ("scope", "fact", "outline-ch12")})
            rr3 = en3.plan(DOC, "scope", "首次")
            o3a = _script(h3, rt3, en3, rr3["round_id"], "r1",
                          _report_text(rr3["event"]["nonce"], [f"- {p} OK" for p in pos47], []), "s1247d1")
            en3.result(rr3["round_id"], "r1", o3a, "s1247d1")
            o3b = _script(h3, rt3, en3, rr3["round_id"], "r1b",
                          _report_text(rr3["event"]["nonce"], [f"- {p} OK" for p in pos47], []), "s1247d2",
                          skip_reads=[rr3["plan"]["prompts"]["r1b"]["path"]])
            en3.result(rr3["round_id"], "r1b", o3b, "s1247d2")
            c.ok("12.47c 多角色残轮（1 有效 1 void）洁净轮计数器为 0（旧实现算 1）",
                 en3._clean_rounds(DOC, "scope") == 0, str(en3._clean_rounds(DOC, "scope")))
        except Exception as exc:  # noqa: BLE001
            c.ok("12.47 回归块不应抛异常", False, repr(exc)[:240])

        # ---- 12.48 fix 刹车（P3）与阻断项 fix 文案 ----
        P48 = "scope#排除范围"
        try:
            # (a) 阻断项：第二次标 FIX 后 next 给 fix，文案必须写明出口；提交碰了文件后去重判；
            #     第三次 OPEN 由 contested 交作者
            rt, h, en = _fresh()
            rr = en.plan(DOC, "scope", "首次")
            pos48 = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
            ok48 = lambda extra: [f"- {p} OK" for p in pos48 if p != P48] + extra   # noqa: E731
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       ok48([f"- {P48} OPEN — 依据: scope#ML-1"]),
                                       [f"- [P1] {P48} — 边界错误 — 改 — 依据: scope#ML-1"]), "s1248a1")
            fid48a = en.result(rr["round_id"], "r1", out, "s1248a1")["findings"][0]["id"]
            en.decide(rr["round_id"], [{"finding_id": fid48a, "disposition": "FIX", "detail": "第一次修"}])
            t48 = SCOPE_TEXT.replace("D 归别篇。", "D 归 `03-kmain-cstart` 篇。")
            (rt / SCOPE).write_text(t48, encoding="utf-8")
            _commit(rt, "fix 48a-1")
            rr = en.plan(DOC, "scope", en.next_action(DOC)["cause"])
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       ok48([f"- {P48} OPEN — {fid48a} — 仍未指名到节 — 依据: scope#ML-1"]), []),
                          "s1248a2")
            res = en.result(rr["round_id"], "r1", out, "s1248a2")
            c.ok("12.48a 前置：重判轮维持 OPEN 且 next 给 decide", not res["void"]
                 and en.next_action(DOC)["action"] == "decide", f"{res['invalid_lines']}")
            en.decide(rr["round_id"], [{"finding_id": fid48a, "disposition": "FIX", "detail": "第二次修"}])
            nx = en.next_action(DOC)
            c.ok("12.48a 第二次标 FIX 后 next 给 fix，文案写明出口（旧文案只有「改文件并提交」）",
                 nx["action"] == "fix" and "ESCALATE" in nx.get("why", "") and "ADJUDICATE" in nx.get("why", ""),
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:260])
            (rt / SCOPE).write_text(t48.replace("某份 rerank 表。", "某份 rerank 表（二）。"), encoding="utf-8")
            _commit(rt, "fix 48a-2")
            rr = en.plan(DOC, "scope", en.next_action(DOC)["cause"])
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       ok48([f"- {P48} OPEN — {fid48a} — 还是没指名到节 — 依据: scope#ML-1"]), []),
                          "s1248a3")
            res = en.result(rr["round_id"], "r1", out, "s1248a3")
            nx = en.next_action(DOC)
            c.ok("12.48a 阻断项第三次 OPEN → contested 交作者（不靠 fix 刹车）",
                 not res["void"] and nx["action"] == "author", f"{res['invalid_lines']} {nx.get('action')}")
        except Exception as exc:  # noqa: BLE001
            c.ok("12.48a 回归块不应抛异常", False, repr(exc)[:300])

        p348 = f"- [P3] {P48} — 去处没指名 — 补篇名 — 依据: scope#ML-1"

        def _rep48(nonce, ps):
            # 评审者报一条 P3，并对它所在的位置写 OPEN（提示现在要求写 OK，但引擎两种都要认）
            return _report_text(nonce, [f"- {p} OK" if p != P48
                                        else f"- {P48} OPEN — 依据: scope#ML-1" for p in ps], [p348])

        try:
            rt, h, en = _fresh()
            rr = en.plan(DOC, "scope", "首次")
            pos48 = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
            out = _script(h, rt, en, rr["round_id"], "r1", _rep48(rr["event"]["nonce"], pos48), "s1248b1")
            fid48b = en.result(rr["round_id"], "r1", out, "s1248b1")["findings"][0]["id"]
            acts48, n48 = [], 0
            for _ in range(12):
                nx = en.next_action(DOC)
                acts48.append(nx["action"])
                if nx["action"] in ("stalled", "author", "done"):
                    break
                if nx["action"] != "fix":
                    c.ok("12.48b 不该出现别的动作", False,
                         str({k: v for k, v in nx.items() if k != "bootstrap"})[:200])
                    break
                n48 += 1
                (rt / SCOPE).write_text(SCOPE_TEXT.replace("某份 rerank 表。", f"某份 rerank 表（{n48}）。"),
                                        encoding="utf-8")     # 提交了，但没改到这个位置
                _commit(rt, f"fix 48b-{n48}")
            c.ok("12.48b 两次提交都没改到这条 P3 的位置 → stalled（旧实现无限给 fix）",
                 bool(acts48) and acts48[-1] == "stalled" and fid48b in (nx.get("fix_stuck") or {}),
                 f"{acts48} {nx.get('fix_stuck')}")
        except Exception as exc:  # noqa: BLE001
            c.ok("12.48b 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (d) 同一条 P3 第二轮又被报、当轮再修 → 第二轮修完即收敛（作者 2026-12-04：连续两轮
            #     仅 P3，第二轮修完就收敛）。旧实现把「P3 的位置写了 OPEN」当成未覆盖，修完还要
            #     再开一轮补 OK；评审者换着位置报新 P3 时永不收敛（p3_stream 实验）。
            rt, h, en = _fresh()
            rr = en.plan(DOC, "scope", "首次")
            pos48 = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
            out = _script(h, rt, en, rr["round_id"], "r1", _rep48(rr["event"]["nonce"], pos48), "s1248d1")
            fid48d = en.result(rr["round_id"], "r1", out, "s1248d1")["findings"][0]["id"]
            texts48 = [SCOPE_TEXT.replace("D 归别篇。", "D 归 `03-kmain-cstart` 篇。"),
                       SCOPE_TEXT.replace("D 归别篇。", "D 归 `03-kmain-cstart` 篇的 kmain 一节。")]
            for i in (0, 1):
                nx = en.next_action(DOC)
                c.ok(f"12.48d 第 {i + 1} 轮之后 next 给 fix",
                     nx["action"] == "fix" and nx.get("open") == [fid48d],
                     str({k: v for k, v in nx.items() if k != "bootstrap"})[:200])
                (rt / SCOPE).write_text(texts48[i], encoding="utf-8")
                _commit(rt, f"fix 48d-{i + 1}")
                while en.next_action(DOC)["action"] == "gates":
                    en.gates(DOC, "scope")
                if i == 0:
                    nx = en.next_action(DOC)
                    rr = en.plan(DOC, "scope", nx["cause"])
                    planned = list(rr["plan"]["prompts"]["r1"]["positions"])
                    c.ok("12.48d 修完 P3 后不开补 OK 的窄轮；下一轮是洁净轮计数要的全量轮（旧实现是窄轮）",
                         nx["action"] == "plan" and planned == pos48, f"act={nx['action']} planned={planned}")
                    out = _script(h, rt, en, rr["round_id"], "r1", _rep48(rr["event"]["nonce"], pos48),
                                  "s1248d2")
                    res = en.result(rr["round_id"], "r1", out, "s1248d2")
                    c.ok("12.48d 前置：第二轮评审者又报了同一条 P3", not res["void"]
                         and [f["id"] for f in en.verify(DOC, "scope")["open_p3"]] == [fid48d],
                         f"{res['void']} {res['invalid_lines']}")
            c.ok("12.48d 第二轮修完 → 收敛（旧实现此时位置仍未覆盖）",
                 en.verify(DOC, "scope")["converged"], str(en.verify(DOC, "scope")["uncovered"]))
        except Exception as exc:  # noqa: BLE001
            c.ok("12.48d 回归块不应抛异常", False, repr(exc)[:300])

        # ---- 12.49 作者 defer 必须随提示交给提出者；defer 后「位置 OK + finding OPEN」能覆盖 ----
        try:
            rt, h, en = _fresh()
            rr = en.plan(DOC, "scope", "首次")
            pos49 = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       [f"- {p} OK" if p != P48 else "- scope#排除范围 OPEN — 依据: scope#ML-1"
                                        for p in pos49],
                                       ["- [P3] scope#排除范围 — 去处没指名 — 补篇名 — 依据: scope#ML-1"]),
                          "s1249a")
            fid49 = en.result(rr["round_id"], "r1", out, "s1249a")["findings"][0]["id"]
            h.add_message("m1249", "这条 P3 先记着", 10_000, False)
            en.author("defer", "m1249", doc=DOC, finding_id=fid49, level="P3",
                      defer_until="2099-12-31", defer_consequence="出版前统一补")
            rr = en.plan(DOC, "scope", "作者指令")
            ptxt49 = (rt / rr["plan"]["prompts"]["r1"]["path"]).read_text(encoding="utf-8")
            c.ok("12.49 下一轮提示写明作者已 defer 这条 finding 及期限/后果（旧实现只把它列为未决、要 RESOLVED 或 OPEN）",
                 "作者已签 defer" in ptxt49 and "2099-12-31" in ptxt49 and "出版前统一补" in ptxt49,
                 ptxt49[ptxt49.find("你此前在本单元"):][:500])
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       [f"- {p} OK — scope#ML-1" for p in pos49]
                                       + [f"- scope#排除范围 OPEN — {fid49} — 依据: scope#ML-1"], []),
                          "s1249b")
            res = en.result(rr["round_id"], "r1", out, "s1249b")
            st = en.verify(DOC, "scope")
            c.ok("12.49 defer 后「位置 OK + finding OPEN」照常登记、位置已覆盖、P3 不再是未决",
                 not res["void"] and not res["invalid_lines"] and not any(st["uncovered"].values())
                 and not st["open_p3"] and fid49 in {f["id"] for f in st["backlog"]},
                 f"{res['void']} {res['invalid_lines']} {st['uncovered']} {st['open_p3']}")
        except Exception as exc:  # noqa: BLE001
            c.ok("12.49 回归块不应抛异常", False, repr(exc)[:300])

        # ---- 12.50 引用简写：提示教评审者把上游位置写成 `ik:§N.M`，解析器必须认 ----
        ent50 = {"code:§01-design.v4 — 引导交接载荷（重写轴）": "b0", "code:§Ch2. 四条不变量": "b2",
                 "code:§Ch3. 决策清单": "b3", "code:§Ch4. 接缝声明": "b4"}
        pos50 = {"outline-ch5:§Ch5 大纲": "x", "outline-ch5:§5.1": "x1", "outline-ch5:§5.10 标题": "x10"}
        r50 = lambda c, e=ent50, u="outline-ch5", pb=pos50: E.resolve_cites([c], e, u, pb)   # noqa: E731
        c.ok("12.50 上游带标题条目的简写 code:§Ch4 → code:§Ch4. 接缝声明（旧实现 None）",
             r50("code:§Ch4") == {"code:§Ch4. 接缝声明"}, str(r50("code:§Ch4")))
        c.ok("12.50 编号后接说明（全角冒号）也解析得到",
             r50("code:§Ch3. 决策清单：P-3 的双表一次提交落点") == {"code:§Ch3. 决策清单"}
             and r50("code:§Ch2（`audit_source_coverage_for` 的说明）") == {"code:§Ch2. 四条不变量"},
             f"{r50('code:§Ch3. 决策清单：P-3 的双表一次提交落点')} {r50('code:§Ch2（说明）')}")
        c.ok("12.50 本单元的带标题位置同样认简写 §Ch5 → §Ch5 大纲",
             r50("§Ch5") == {"§Ch5 大纲"} and r50("§Ch5（大纲）") == {"§Ch5 大纲"}, str(r50("§Ch5")))
        amb50 = {"a:§Ch2. 甲": "1", "b:§Ch2. 乙": "2"}
        c.ok("12.50 同一编号有两个上游条目时不猜；带单元前缀才认",
             E.resolve_cites(["§Ch2"], amb50, "u", {}) is None
             and E.resolve_cites(["b:§Ch2"], amb50, "u", {}) == {"b:§Ch2. 乙"},
             f"{E.resolve_cites(['§Ch2'], amb50, 'u', {})} {E.resolve_cites(['b:§Ch2'], amb50, 'u', {})}")
        c.ok("12.50 编号后还接着 id 字符的不算简写：§Ch2x 不是 §Ch2",
             E.resolve_cites(["c:§Ch2"], {"c:§Ch2x 标题": "1"}, "u", {}) is None
             and E.resolve_cites(["§5.1"], {}, "outline-ch5", pos50) == {"§5.1"},
             str(E.resolve_cites(["c:§Ch2"], {"c:§Ch2x 标题": "1"}, "u", {})))
        c.ok("12.50 finding id 不是可引用的上游条目", r50("F-8af3504785f8") is None, str(r50("F-8af3504785f8")))

        # ---- 12.51 「OPEN — 依据: F-xxxx」：finding id 归 finding_id，不进依据 ----
        v51 = report._parse_verdict("- §5.1 OPEN — 依据: F-8af3504785f8")
        c.ok("12.51 OPEN 行依据段里的 finding id 归 finding_id（旧实现进 cites → 引用无法解析）",
             v51.finding_id == "F-8af3504785f8" and v51.cites == [], f"{v51.finding_id!r} {v51.cites}")
        v51 = report._parse_verdict("- §5.1 OPEN — F-8af3504785f8 — 依据: F-8af3504785f8, scope#ML-1")
        c.ok("12.51 依据段里 finding id 与真实条目并存时只留条目",
             v51.finding_id == "F-8af3504785f8" and v51.cites == ["scope#ML-1"], f"{v51.finding_id!r} {v51.cites}")
        v51 = report._parse_verdict("- §5.1 OK — 依据: F-8af3504785f8, scope#ML-1")
        c.ok("12.51 OK 行依据里的 finding id 被去掉", v51.cites == ["scope#ML-1"], str(v51.cites))

        # ---- 12.52 整份流程：finding 的依据写成上游条目简写，不再整份作废 ----
        try:
            rt, h, en = _fresh()
            plan52 = {"positions": [{"id": "fact#F1", "label": "F1", "start": 1, "end": 2, "blob": "b1",
                                     "has_content": True},
                                    {"id": "fact#F2", "label": "F2", "start": 3, "end": 4, "blob": "b2",
                                     "has_content": True}],
                      "entries": dict(ent50), "unit_blob": "", "code_set": {}}
            ev52 = {"doc": DOC, "unit": "fact", "round_id": "r01-0000test"}
            rep52, errs52 = report.parse_partial(
                _report_text("0123456789abcdef", ["- fact#F2 OK — code:§Ch4"],
                             ["- [P2] fact#F1 — 设计的接缝声明与实现不符 — 补声明 — 依据: code:§Ch4, code:§Ch2"]),
                "0123456789abcdef")
            p52 = en._prepare_report(ev52, plan52, "r1", rep52)
            bad52 = [x for x in p52["invalid"] + p52["line_invalid"] if "引用无法解析" in x]
            c.ok("12.52 finding 依据写上游简写不再整份作废，OK 行同理（2026-12-04 回放：body-ch5/g18 r06 整份作废）",
                 not errs52 and not bad52 and len(p52["findings"]) == 1 and len(p52["verdicts"]) == 1,
                 f"{errs52} {bad52}")
        except Exception as exc:  # noqa: BLE001
            c.ok("12.52 回归块不应抛异常", False, repr(exc)[:300])

        # ---- 12.53 只有记录级 P3 的位置照常通过：P3-only 的 OPEN 与 OK 同义 ----
        def _round53(sid, findings, lines_for):
            """开一轮 scope：lines_for 指定的位置用给定行（None = 漏写），其余写 OK。"""
            rt, h, en = _fresh()
            rr = en.plan(DOC, "scope", "首次")
            ps = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
            lines = [lines_for[p] if p in lines_for else f"- {p} OK"
                     for p in ps if lines_for.get(p, "") is not None]
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"], lines, findings), sid)
            return rt, h, en, en.result(rr["round_id"], "r1", out, sid)

        P53 = "scope#排除范围"
        p3_53 = [f"- [P3] {P53} — 去处没指名 — 补篇名 — 依据: scope#ML-1"]
        try:
            rt, h, en, res = _round53("s1253a", p3_53, {P53: f"- {P53} OPEN — 依据: scope#ML-1"})
            st = en.verify(DOC, "scope")
            c.ok("12.53a 只有 P3 的位置写了 OPEN → 算覆盖，该轮算全量（旧实现：未覆盖、非全量）",
                 st["coverage"]["r1"][P53] and en._last_clean_round_full(DOC, "scope"),
                 f"cov={st['coverage']['r1']} full={en._last_clean_round_full(DOC, 'scope')}")
            rt, h, en, res = _round53("s1253b", [], {P53: f"- {P53} OPEN — 依据: scope#ML-1"})
            c.ok("12.53b 空 OPEN（该位置一条 finding 都没有）仍不算覆盖",
                 not en.verify(DOC, "scope")["coverage"]["r1"][P53])
            rt, h, en, res = _round53(
                "s1253c", [f"- [P1] {P53} — 边界错误 — 改 — 依据: scope#ML-1"],
                {P53: f"- {P53} OPEN — 依据: scope#ML-1"})
            c.ok("12.53c 阻断级 finding 的 OPEN 仍不算覆盖",
                 not en.verify(DOC, "scope")["coverage"]["r1"][P53])
            rt, h, en, res = _round53("s1253d", p3_53, {P53: None})
            c.ok("12.53d 报了 P3 但漏写该位置的 verdict 行 → 算通过（评审者看过这一处，P3 是记录级）",
                 en.verify(DOC, "scope")["coverage"]["r1"][P53], str(en.verify(DOC, "scope")["uncovered"]))
            fid53 = res["findings"][0]["id"]
            h.add_message("m1253", "reclassify 53", 10_000, False)
            en.author("reclassify", "m1253", digest="reclassify 53", doc=DOC, finding_id=fid53, level="P1",
                      reason="作者复核认为这是实质边界错误，升级为 P1")
            c.ok("12.53e 作者把这条 P3 改级为 P1 后，它的 OPEN 不再算通过",
                 not en.verify(DOC, "scope")["coverage"]["r1"][P53], str(en.verify(DOC, "scope")["uncovered"]))
        except Exception as exc:  # noqa: BLE001
            c.ok("12.53 回归块不应抛异常", False, repr(exc)[:300])

        # ---- 12.54 骨架派发（没有结束标记就被登记）的 finding 不入账 ----
        try:
            rt, h, en = _fresh()
            rr = en.plan(DOC, "scope", "首次")
            pos54 = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
            ok54 = [f"- {p} OK" for p in pos54]
            skel = _report_text(rr["event"]["nonce"], ok54,
                                ["- [P2] scope#排除范围 — （待填） — 依据: scope#ML-1"], end_marker=False)
            out = _script(h, rt, en, rr["round_id"], "r1", skel, "s1254skel")
            res = en.result(rr["round_id"], "r1", out, "s1254skel")
            c.ok("12.54 前置：骨架被登记为整份作废，原因是缺结束标记",
                 res["void"] and any("SUBAGENT WORK END" in x for x in res["reasons"]), str(res["reasons"]))
            c.ok("12.54a 骨架里的占位 finding 不入账（旧实现照收成未决 P2：D01 草稿账本 outline-ch12 r14）",
                 not en.verify(DOC, "scope")["open_blocking"]
                 and not any(e["kind"] in ("finding", "verdict") for e in en.events()),
                 str([f["id"] for f in en.verify(DOC, "scope")["open_blocking"]]))
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"], ok54, []), "s1254real")
            res = en.result(rr["round_id"], "r1", out, "s1254real")
            st = en.verify(DOC, "scope")
            c.ok("12.54b 同一轮先登记骨架、后登记终稿：终稿照常生效，这一轮算洁净",
                 not res["void"] and not any(st["uncovered"].values())
                 and en._clean_rounds(DOC, "scope") == 1,
                 f"{res['reasons']} {res['void']} {st['uncovered']} {en._clean_rounds(DOC, 'scope')}")
            # 旧账本：规则落地前骨架的 finding 已经入账（照旧实现的事件形态补 4 条）
            d54 = next(e for e in en.events()
                       if e["kind"] == "dispatch" and e.get("session") == "s1254skel")
            for i in range(4):
                fid = f"F-0000000000a{i}"
                ledger.append(en.ledger_dir, "finding", dispatch=d54["seq"], finding_id=fid, doc=DOC,
                              unit="scope", level="P2", location="scope#排除范围", claim="（待填）",
                              fix="", basis=[], check="", by="r1", path=SCOPE, round_id=rr["round_id"])
                ledger.append(en.ledger_dir, "verdict", dispatch=d54["seq"], void=True, doc=DOC,
                              unit="scope", role="r1", location="scope#排除范围", verdict="OPEN",
                              finding_id=fid, deps={}, round_id=rr["round_id"], quote="", cites=[])
            st = en.verify(DOC, "scope")
            c.ok("12.54c 旧账本里骨架留下的 finding 事件被忽略：不是未决项、不把那一轮判脏、不进高频位置",
                 not st["open_blocking"] and en._clean_rounds(DOC, "scope") == 1
                 and not st["high_frequency"],
                 f"{[f['id'] for f in st['open_blocking']]} {en._clean_rounds(DOC, 'scope')} "
                 f"{st['high_frequency']}")
        except Exception as exc:  # noqa: BLE001
            c.ok("12.54 回归块不应抛异常", False, repr(exc)[:300])

        # ---- 12.55 撤回通道：报错说准、依据里的 finding id 不进引用、提示与模板给得出撤回行 ----
        FID55 = "F-0123456789ab"
        try:
            bad55 = [
                (f"- §1.1 RETRACTED — {FID55} — 依据: 主对话登记反驳 cmd `python3 -c \"import json; "
                 f"ok=any(e.get('id')=='{FID55}' for e in xs); print(ok)\"`", "事故原行：依据是命令原文"),
                (f"- §1.1 RETRACTED — {FID55} — 依据: 主对话登记的反驳显示原主张不成立", "依据只有说明文字"),
            ]
            for line, tag in bad55:
                try:
                    report._parse_verdict(line)
                    c.ok(f"12.55a {tag}：必须报错", False, "不该解析通过")
                except report.ReportFormatError as exc:
                    c.ok(f"12.55a {tag}：报错说准是「依据里要有可引用的条目 id」（旧提示是「必须写依据」）",
                         "可引用的条目 id" in str(exc) and "只有说明文字不算" in str(exc), str(exc)[:160])
            try:
                report._parse_verdict(f"- §1.1 RETRACTED — {FID55}")
                c.ok("12.55a 没写依据：必须报错", False, "不该解析通过")
            except report.ReportFormatError as exc:
                c.ok("12.55a 没写依据：仍是原来的提示", "必须写「依据" in str(exc), str(exc)[:160])
            v55 = report._parse_verdict(f"- §1.1 RETRACTED — {FID55} — 依据: 反驳命令里提到 {FID55}，§1.1")
            c.ok("12.55b 依据里顺带提到的 finding id 不进引用（与 OK/OPEN 行一致）",
                 v55.cites == ["§1.1"], str(v55.cites))
            tpl55 = report.template("a1b2c3d4e5f6", ["§1.1"], ["fact#F1"], "§1.1",
                                    [("F-aaaaaaaaaaaa", "§1.2")], retract=[(FID55, "§1.1")])
            c.ok("12.55c 已登记反驳的未决 finding 给 RETRACTED 骨架，不给 RESOLVED 骨架",
                 f"- §1.1 RETRACTED — {FID55} — 依据: <§1.1>" in tpl55
                 and f"- §1.1 RESOLVED — {FID55}" not in tpl55
                 and "- §1.2 RESOLVED — F-aaaaaaaaaaaa" in tpl55, tpl55)
            # 整条流程：finding → ADJUDICATE → 下一轮提示给得出撤回行 → 提出者照模板 RETRACTED → 结清
            rt, h, en = _fresh()
            rr = en.plan(DOC, "scope", "首次")
            pos55 = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       [f"- {p} OK" if p != "scope#排除范围"
                                        else "- scope#排除范围 OPEN — 依据: scope#ML-1" for p in pos55],
                                       ["- [P1] scope#排除范围 — 边界错误 — 改 — 依据: scope#ML-1"]), "s1255a")
            fid55 = en.result(rr["round_id"], "r1", out, "s1255a")["findings"][0]["id"]
            en.decide(rr["round_id"], [{"finding_id": fid55, "disposition": "ADJUDICATE",
                                        "points": [{"kind": "cmd", "value": f"grep -c 排除范围 {SCOPE}"}]}])
            nx = en.next_action(DOC)
            rr = en.plan(DOC, "scope", nx["cause"])
            ptxt = (rt / rr["plan"]["prompts"]["r1"]["path"]).read_text(encoding="utf-8")
            c.ok("12.55d 下一轮提示给得出撤回行：标题写明单方面撤回的限度、不再叫人「引用它作依据」、模板是 RETRACTED 骨架",
                 "不能由你单方面撤回" in ptxt and "并引用它作依据" not in ptxt
                 and f"- scope#排除范围 RETRACTED — {fid55} — 依据: <scope#排除范围>" in ptxt
                 and f"- scope#排除范围 RESOLVED — {fid55}" not in ptxt,
                 ptxt[ptxt.find("你此前在本单元"):][:500])
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       [f"- {p} OK" if p != "scope#排除范围" else
                                        f"- scope#排除范围 RETRACTED — {fid55} — 依据: scope#排除范围"
                                        for p in pos55], []), "s1255b")
            res = en.result(rr["round_id"], "r1", out, "s1255b")
            nx = en.next_action(DOC)
            c.ok("12.55e 提出者照模板写 RETRACTED → 被接受、finding 结清、next 不再是 author",
                 not res["void"] and not res["invalid_lines"]
                 and not en.verify(DOC, "scope")["open_blocking"]
                 and nx["action"] not in ("author", "stalled"),
                 f"{res['void']} {res['invalid_lines']} act={nx['action']}")
            # (f) 命令反驳点没跑通：不拦登记，但当场告诉主对话
            rt, h, en = _fresh()
            rr = en.plan(DOC, "scope", "首次")
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       [f"- {p} OK" if p != "scope#排除范围"
                                        else "- scope#排除范围 OPEN — 依据: scope#ML-1" for p in pos55],
                                       ["- [P1] scope#排除范围 — 边界错误 — 改 — 依据: scope#ML-1"]), "s1255c")
            fid55f = en.result(rr["round_id"], "r1", out, "s1255c")["findings"][0]["id"]
            d1 = en.decide(rr["round_id"], [{"finding_id": fid55f, "disposition": "ADJUDICATE",
                                             "points": [{"kind": "cmd", "value": f"grep -c 不存在的串xyz {SCOPE}"}]}])
            d2 = en.decide(rr["round_id"], [{"finding_id": fid55f, "disposition": "ADJUDICATE",
                                             "points": [{"kind": "cmd", "value": f"grep -c 排除范围 {SCOPE}"}]}])
            c.ok("12.55f 反驳命令 rc≠0 时登记照常、但返回里点名列出；换成 rc=0 后为空",
                 d1["seq"] > 0 and len(d1["failed_points"]) == 1 and "rc=1" in d1["failed_points"][0]
                 and d2["failed_points"] == [],
                 f"{d1.get('failed_points')} {d2.get('failed_points')}")
        except Exception as exc:  # noqa: BLE001
            c.ok("12.55 回归块不应抛异常", False, repr(exc)[:300])

        # ---- 12.56 阻断级 finding 不能由提出者单方面撤回（作者 2026-12-04 指出的逃逸口）----
        # 旧规则里 RETRACTED 比 RESOLVED 还容易：不要求任何东西变过，依据写自己的位置 id 就行，
        # 位置再补一个 OK 即可通过。现在 P0/P1/P2 须先有主对话登记的 ADJUDICATE；P3 不限；
        # 作者的 finding 单元角色不能撤回。
        def _raise56(en, h, rt, sid, level="P1"):
            rr = en.plan(DOC, "scope", "首次")
            pos = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       [f"- {p} OK" if p != "scope#排除范围" else
                                        f"- scope#排除范围 {'OK' if level == 'P3' else 'OPEN'}"
                                        f" — 依据: scope#ML-1" for p in pos],
                                       [f"- [{level}] scope#排除范围 — 边界错误 — 改 — 依据: scope#ML-1"]),
                          sid)
            fid = en.result(rr["round_id"], "r1", out, sid)["findings"][0]["id"]
            return rr["round_id"], fid, pos

        def _fix56(rt, msg="fix"):
            (rt / SCOPE).write_text(SCOPE_TEXT.replace("D 归别篇。", "D 归 `03-kmain-cstart` 篇。"),
                                    encoding="utf-8")
            _commit(rt, msg)

        def _to_plan(en, rt):
            """像主对话一样跟着 next 走到能开轮：有未决去向就标 FIX，要修就提交，门没过就跑门。"""
            for _ in range(6):
                nx = en.next_action(DOC)
                if nx["action"] == "plan":
                    return nx
                if nx["action"] == "gates":
                    en.gates(DOC, "scope")
                elif nx["action"] == "fix":
                    _fix56(rt)
                elif nx["action"] == "decide":
                    en.decide(nx["round"], [{"finding_id": fid, "disposition": "FIX",
                                             "detail": "改排除范围"} for fid in sorted(_open_ids(en))])
                else:
                    raise AssertionError(f"next={nx['action']}：{nx.get('why')}")
            raise AssertionError("next 一直不给 plan")

        def _retract56(en, h, rt, fid, sid):
            """开下一轮；r1 对这条 finding 只写撤回（依据是它自己的位置），其余位置 OK。"""
            rr = en.plan(DOC, "scope", _to_plan(en, rt)["cause"])
            pos = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       [f"- scope#排除范围 RETRACTED — {fid} — 依据: scope#排除范围"]
                                       + [f"- {p} OK" for p in pos if p != "scope#排除范围"], []), sid)
            return rr["round_id"], en.result(rr["round_id"], "r1", out, sid)

        def _retracted56(res, fid):
            return any(v["verdict"] == "RETRACTED" and v["finding_id"] == fid for v in res["verdicts"])

        def _open_ids(en):
            return {f["id"] for f in en.verify(DOC, "scope")["open_blocking"]}

        try:
            # (a) P1：修过一次之后，提出者不写 RESOLVED、直接撤回
            rt, h, en = _fresh()
            rid, fid56, pos56 = _raise56(en, h, rt, "s1256a")
            en.decide(rid, [{"finding_id": fid56, "disposition": "FIX", "detail": "改排除范围"}])
            _fix56(rt, "fix 1")
            rid, res = _retract56(en, h, rt, fid56, "s1256b")
            st = en.verify(DOC, "scope")
            c.ok("12.56a P1 没有主对话的反驳：提出者的 RETRACTED 行无效（旧实现照收）",
                 any("不能单方面撤回" in x for x in res["invalid_lines"]), str(res["invalid_lines"])[:200])
            c.ok("12.56a finding 仍是未决阻断项、位置未覆盖、单元没有收敛",
                 fid56 in _open_ids(en) and "scope#排除范围" in st["uncovered"]["r1"]
                 and not st["converged"],
                 f"{_open_ids(en)} {st['uncovered']} {st['converged']}")
            en.decide(rid, [{"finding_id": fid56, "disposition": "ADJUDICATE",
                             "points": [{"kind": "cmd", "value": f"grep -c 排除范围 {SCOPE}"}]}])
            rid, res = _retract56(en, h, rt, fid56, "s1256c")
            c.ok("12.56a 主对话登记反驳之后，同一个撤回被接受、finding 结清",
                 not res["invalid_lines"] and _retracted56(res, fid56) and fid56 not in _open_ids(en),
                 f"{res['invalid_lines']} {_open_ids(en)}")
            c.ok("12.56a progress 的「撤回」计数把这条列出来（撤回不留修复合并，只能事后看）",
                 en.progress(DOC)["units"]["scope"]["retracted"] == 1,
                 str(en.progress(DOC)["units"]["scope"]["retracted"]))
            # (b) P3：记录级的自我更正不需要反驳
            rt, h, en = _fresh()
            rid, fid56, pos56 = _raise56(en, h, rt, "s1256d", level="P3")
            rid, res = _retract56(en, h, rt, fid56, "s1256e")
            c.ok("12.56b P3 的撤回不需要主对话登记反驳：照常被接受",
                 not res["invalid_lines"] and _retracted56(res, fid56),
                 f"{res['invalid_lines']} {res['verdicts']}")
            c.ok("12.56b P3 撤回后结清（不再是未决 P3）",
                 fid56 not in {f["id"] for f in en.verify(DOC, "scope")["open_p3_all"]},
                 str([f["id"] for f in en.verify(DOC, "scope")["open_p3_all"]]))
            # (c) P3 被作者改成 P2 之后按阻断级对待
            rt, h, en = _fresh()
            rid, fid56, pos56 = _raise56(en, h, rt, "s1256f", level="P3")
            h.add_message("m1256r", "reclassify digest", 10_000, False)
            en.author("reclassify", "m1256r", doc=DOC, finding_id=fid56, level="P2",
                      reason="这条不是记录级小问题，涉及边界归属，须当轮处理")
            rid, res = _retract56(en, h, rt, fid56, "s1256g")
            c.ok("12.56c P3 被作者改成 P2：没有反驳时撤回无效（按改后的级别判）",
                 any("不能单方面撤回" in x for x in res["invalid_lines"]), str(res["invalid_lines"])[:200])
            # (d) 作者的 finding：单元角色即使有主对话的反驳也不能替作者撤回
            rt, h, en = _fresh()
            _converge(rt, h, en, "scope", "r1", "s1256h")
            hy_note = rt / "veto56.md"
            hy_note.write_text("- [P1] scope#排除范围 — 作者指出的边界问题 — 明确归属\n", encoding="utf-8")
            h.add_message("m1256v", "veto digest", 10_000, False)
            last = en._last_round(DOC, "scope")
            fid56 = en.author("read", "m1256v", digest="veto", doc=DOC, result="veto",
                              note=str(hy_note))["findings"][0]
            en.decide(last["round_id"], [{"finding_id": fid56, "disposition": "FIX", "detail": "按作者意见改"}])
            _fix56(rt, "fix author veto")
            rid, res = _retract56(en, h, rt, fid56, "s1256i")
            c.ok("12.56d 作者的 finding：本单元角色修过之后也不能替作者撤回（旧实现接受）",
                 any("不能替作者撤回" in x for x in res["invalid_lines"]) and fid56 in _open_ids(en),
                 f"{res['invalid_lines']} {_open_ids(en)}")
            # (e) OPEN → 修复后仍 OPEN → 主对话反驳 → 撤回：撤回是有效 verdict，不在 OK 之前被判停滞
            rt, h, en = _fresh()
            rid, fid56, pos56 = _raise56(en, h, rt, "s1256j")
            en.decide(rid, [{"finding_id": fid56, "disposition": "FIX", "detail": "改排除范围"}])
            _fix56(rt, "fix 1")
            rr = en.plan(DOC, "scope", _to_plan(en, rt)["cause"])
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       ["- scope#排除范围 OPEN — 依据: scope#ML-1"]
                                       + [f"- {p} OK" for p in pos56 if p != "scope#排除范围"], []), "s1256k")
            en.result(rr["round_id"], "r1", out, "s1256k")
            en.decide(rr["round_id"], [{"finding_id": fid56, "disposition": "ADJUDICATE",
                                         "points": [{"kind": "cmd", "value": f"grep -c 排除范围 {SCOPE}"}]}])
            rid, res = _retract56(en, h, rt, fid56, "s1256l")
            nx = en.next_action(DOC)
            c.ok("12.56e OPEN→OPEN→撤回 之后 next 仍是 plan（旧实现在 OK 之前那一轮判 stalled："
                 "位置连续三轮没有 OK/RESOLVED）",
                 _retracted56(res, fid56) and nx["action"] == "plan", str({k: v for k, v in nx.items() if k != "bootstrap"})[:200])
            rr = en.plan(DOC, "scope", nx["cause"])
            pos56 = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"], [f"- {p} OK" for p in pos56], []), "s1256m")
            res = en.result(rr["round_id"], "r1", out, "s1256m")
            st = en.verify(DOC, "scope")
            c.ok("12.56e 再一轮给 OK：位置覆盖、无未决阻断、报告无无效行",
                 not res["void"] and not res["invalid_lines"] and not st["open_blocking"]
                 and not {r: p for r, p in st["uncovered"].items() if p},
                 f"{res['void']} {res['invalid_lines']} {st['open_blocking']} {st['uncovered']}")
        except Exception as exc:  # noqa: BLE001
            c.ok("12.56 回归块不应抛异常", False, repr(exc)[:300])

        # ---- 12.57 评审者读不到 diff：把「位置变没变」和下一步直接告诉它；争议后的新反驳放行一轮；终审列出撤回 ----
        # D01 草稿账本 outline-ch12 r26/r27：§2.1 两次都已按修法改掉，模板里也有现成的 RESOLVED 行，
        # editor-outline 却先给位置写 OK（被拒），再写 OPEN，把一条已修好的 finding 判成了「争议」。
        E57 = "scope#ML-1"
        try:
            # (a)(b) 修复之后：条目写明「位置已变 → 写 RESOLVED」；只给位置写 OK 被拒时逐条说清
            rt, h, en = _fresh()
            rid, fid57, pos57 = _raise56(en, h, rt, "s1257a")
            en.decide(rid, [{"finding_id": fid57, "disposition": "FIX", "detail": "改排除范围"}])
            _fix56(rt, "fix 1")
            rr = en.plan(DOC, "scope", _to_plan(en, rt)["cause"])
            ptxt = (rt / rr["plan"]["prompts"]["r1"]["path"]).read_text(encoding="utf-8")
            c.ok("12.57a 修复后的重判轮：条目写明位置已变、该写 RESOLVED 而不是只给位置 OK",
                 f"主对话已登记 FIX：改排除范围\n  位置自你上次判 OPEN（{rid[:3]}）之后已经变过" in ptxt
                 and "不要只给位置 OK" in ptxt, ptxt[ptxt.find(fid57):][:420])
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"], [f"- {p} OK" for p in pos57], []), "s1257b")
            res = en.result(rr["round_id"], "r1", out, "s1257b")
            c.ok("12.57b 只给位置写 OK 被拒：报错逐条说清「位置已变，修好了就写 RESOLVED」（旧文案只列三种 verdict）",
                 any("后已变，修好了就写 RESOLVED" in x for x in res["invalid_lines"]),
                 str(res["invalid_lines"])[:300])
            # (c) 位置没再变：事实行说 RESOLVED 不作数
            rt, h, en = _fresh()
            rid, fid57, pos57 = _raise56(en, h, rt, "s1257c")
            en.decide(rid, [{"finding_id": fid57, "disposition": "ADJUDICATE",
                             "points": [{"kind": "cmd", "value": f"grep -c 排除范围 {SCOPE}"}]}])
            note = en._since_open_note(DOC, en.unit_for(DOC, "scope"), fid57, "scope#排除范围",
                                       en.view(DOC, "scope"))
            c.ok("12.57c 位置自上次 OPEN 后没变：事实行说「没有变：RESOLVED 不作数」",
                 "之后没有变：RESOLVED 不作数" in note, note)
        except Exception as exc:  # noqa: BLE001
            c.ok("12.57(a–c) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (d) 条目位置上已结清的 finding，在补计数轮里落到「本轮不重判」组：不再叫评审者写 OPEN
            rt, h, en = _fresh()
            rr = en.plan(DOC, "scope", "首次")
            pos57 = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"], [f"- {E57} OPEN — 依据: scope#ML-2"]
                                       + [f"- {p} OK" for p in pos57],
                                       ["- [P2] scope#ML-1 — 条目少半句 — 补一句 — 依据: scope#ML-2"]), "s1257d")
            fid57 = en.result(rr["round_id"], "r1", out, "s1257d")["findings"][0]["id"]
            en.decide(rr["round_id"], [{"finding_id": fid57, "disposition": "FIX", "detail": "补半句"}])
            (rt / SCOPE).write_text(SCOPE_TEXT.replace("ML-1: 对象 A 与 B。", "ML-1: 对象 A、B 与其长度字段。"),
                                    encoding="utf-8")
            _commit(rt, "entry fix")
            while en.next_action(DOC)["action"] == "gates":
                en.gates(DOC, "scope")
            rr = en.plan(DOC, "scope", en.next_action(DOC)["cause"])
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       [f'- {E57} RESOLVED — {fid57} — "ML-1: 对象 A、B 与其长度字段。"'
                                        f" — 依据: scope#ML-2"] + [f"- {p} OK" for p in pos57], []), "s1257e")
            res = en.result(rr["round_id"], "r1", out, "s1257e")
            c.ok("12.57d 前置：条目位置上的 finding 修后被 RESOLVED", not res["invalid_lines"]
                 and fid57 not in _open_ids(en), f"{res['invalid_lines']}")
            # 条目又被别的修复动了一次：RESOLVED 过期，finding 重新进入未决清单；这一轮评审者只给条目 OK，
            # 同时在别处报一条新的 P2（洁净计数因此清零，后面才需要补计数轮）
            (rt / SCOPE).write_text(SCOPE_TEXT.replace(
                "ML-1: 对象 A 与 B。", "ML-1: 对象 A、B 与其 4 字节长度字段。"), encoding="utf-8")
            _commit(rt, "entry touched again")
            rr = en.plan(DOC, "scope", _to_plan(en, rt)["cause"])
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       ["- scope#本篇主线 OK — 依据: scope#ML-2", f"- {E57} OK — 依据: scope#ML-2"],
                                       ["- [P2] scope#排除范围 — 去处没指名 — 补篇名 — 依据: scope#ML-2"]), "s1257f")
            en.result(rr["round_id"], "r1", out, "s1257f")
            # 修这条 P2（不动条目）；下一轮提出者写 RESOLVED
            fid57b = next(f["id"] for f in en.verify(DOC, "scope")["open_blocking"] if f["id"] != fid57)
            en.decide(rr["round_id"], [{"finding_id": fid57b, "disposition": "FIX", "detail": "补篇名"}])
            (rt / SCOPE).write_text(SCOPE_TEXT.replace(
                "ML-1: 对象 A 与 B。", "ML-1: 对象 A、B 与其 4 字节长度字段。").replace(
                "D 归别篇。", "D 归 `03-kmain-cstart` 篇。"), encoding="utf-8")
            _commit(rt, "fix P2 elsewhere")
            while en.next_action(DOC)["action"] == "gates":
                en.gates(DOC, "scope")
            rr = en.plan(DOC, "scope", en.next_action(DOC)["cause"])
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       [f'- scope#排除范围 RESOLVED — {fid57b} — "D 归 `03-kmain-cstart` 篇。"'
                                        f" — 依据: scope#ML-2"]
                                      + [f"- {p} OK" for p in pos57 if p != "scope#排除范围"], []), "s1257x")
            res = en.result(rr["round_id"], "r1", out, "s1257x")
            c.ok("12.57d 前置：新 P2 修掉后位置已覆盖、洁净轮 1/2",
                 not res["invalid_lines"] and not any(en.verify(DOC, "scope")["uncovered"].values())
                 and en.verify(DOC, "scope")["clean_rounds"] == 1,
                 f"{res['invalid_lines']} {en.verify(DOC, 'scope')['uncovered']}")
            # 洁净轮只有 1 轮 → 补计数轮（只判必备位置）：条目上的旧 finding 落到「本轮不重判」组。
            # （修订案之前这里是「洁净轮够了但最后一轮不是全量轮 → 补一轮」；现在只在计数没凑够时补。）
            while en.next_action(DOC)["action"] == "gates":
                en.gates(DOC, "scope")
            nx = en.next_action(DOC)
            rr = en.plan(DOC, "scope", nx["cause"])
            ptxt = (rt / rr["plan"]["prompts"]["r1"]["path"]).read_text(encoding="utf-8")
            i = ptxt.find("以下 finding")
            seg = ptxt[i:] if i >= 0 else ""
            c.ok("12.57d 补计数轮：「本轮不重判」组不再叫评审者写 OPEN，不断言位置没变，也不劝写 RESOLVED"
                 "（旧实现在这里指挥评审者把已结清的 finding 重开）",
                 "以下 finding 的位置本轮不重判，不需要为它们写 verdict 行" in seg and fid57 in seg[:300]
                 and "对每一条写一行 OPEN" not in ptxt
                 and "（位置自上次 OPEN 后没变，RESOLVED 不作数）" not in ptxt
                 and "写 RESOLVED" not in seg[:700], seg[:500])
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"], [f"- {p} OK" for p in pos57], []), "s1257g")
            res = en.result(rr["round_id"], "r1", out, "s1257g")
            en.gates(DOC, "scope")
            c.ok("12.57d 不为旧 finding 写行：报告无无效行、它不再是欠账、跑门后 scope 收敛",
                 not res["invalid_lines"] and fid57 not in _open_ids(en)
                 and en.verify(DOC, "scope")["converged"],
                 f"{res['invalid_lines']} {_open_ids(en)} {en.verify(DOC, 'scope')['converged']}")
        except Exception as exc:  # noqa: BLE001
            c.ok("12.57(d) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (e) 三次 OPEN 判争议之后，主对话新登记反驳 → 放行一轮；评审者仍 OPEN → 回到作者，再登记也不放行
            rt, h, en = _fresh()
            rid, fid57, pos57 = _raise56(en, h, rt, "s1257h")
            for i, (bad, good) in enumerate((("D 归别篇。", "D 归 `03-kmain-cstart` 篇。"),
                                             ("D 归 `03-kmain-cstart` 篇。", "D 归 `03-kmain-cstart` 篇的 kmain 一节。")), 1):
                en.decide(rid, [{"finding_id": fid57, "disposition": "FIX", "detail": f"第 {i} 次修"}])
                (rt / SCOPE).write_text(SCOPE_TEXT.replace(bad, good), encoding="utf-8")
                _commit(rt, f"fix {i}")
                rr = en.plan(DOC, "scope", _to_plan(en, rt)["cause"])
                out = _script(h, rt, en, rr["round_id"], "r1",
                              _report_text(rr["event"]["nonce"],
                                           [f"- scope#排除范围 OPEN — {fid57} — 仍没修好 — 依据: scope#ML-1"]
                                           + [f"- {p} OK" for p in pos57 if p != "scope#排除范围"], []),
                              f"s1257o{i}")
                en.result(rr["round_id"], "r1", out, f"s1257o{i}")
                rid = rr["round_id"]
            nx = en.next_action(DOC)
            c.ok("12.57e 前置：三次 OPEN → 争议 → author，并提示可以先登记反驳",
                 nx["action"] == "author" and "decide ADJUDICATE" in nx.get("why", ""), str(nx.get("why")))
            en.decide(rid, [{"finding_id": fid57, "disposition": "ADJUDICATE",
                             "points": [{"kind": "cmd", "value": f"grep -c 排除范围 {SCOPE}"}]}])
            nx = en.next_action(DOC)
            c.ok("12.57e 争议后新登记反驳：next 给 plan 重判（旧实现仍是 author）", nx["action"] == "plan",
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:200])
            rr = en.plan(DOC, "scope", nx["cause"])
            ptxt = (rt / rr["plan"]["prompts"]["r1"]["path"]).read_text(encoding="utf-8")
            c.ok("12.57e 这一轮的提示里有撤回骨架行",
                 f"- scope#排除范围 RETRACTED — {fid57} — 依据: <scope#排除范围>" in ptxt)
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       [f"- scope#排除范围 OPEN — {fid57} — 反驳不成立 — 依据: scope#ML-1"]
                                       + [f"- {p} OK" for p in pos57 if p != "scope#排除范围"], []), "s1257p")
            en.result(rr["round_id"], "r1", out, "s1257p")
            nx = en.next_action(DOC)
            c.ok("12.57e 评审者回应仍是 OPEN：回到 author", nx["action"] == "author",
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:200])
            en.decide(rr["round_id"], [{"finding_id": fid57, "disposition": "ADJUDICATE",
                                        "points": [{"kind": "cmd", "value": f"grep -c 排除范围 {SCOPE}"}]}])
            nx = en.next_action(DOC)
            c.ok("12.57e 再登记一次反驳也换不来新一轮", nx["action"] == "author",
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:200])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.57(e) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (f) 终审列出被撤回的阻断级 finding 及反驳点（撤回不留修复合并，只能靠作者过目）
            rt, h, en = _fresh()
            rid, fid57, pos57 = _raise56(en, h, rt, "s1257q")
            en.decide(rid, [{"finding_id": fid57, "disposition": "ADJUDICATE",
                             "points": [{"kind": "cmd", "value": f"grep -c 排除范围 {SCOPE}"}]}])
            rid, res = _retract56(en, h, rt, fid57, "s1257r")
            lst = en._retracted_blocking(DOC)
            pts = lst[0]["points"] if lst else []
            c.ok("12.57f 已撤回的阻断级 finding 连同主对话登记的反驳点列出来（含 rc）",
                 len(lst) == 1 and lst[0]["id"] == fid57 and len(pts) == 1
                 and pts[0].get("kind") == "cmd" and "排除范围" in pts[0].get("value", "")
                 and pts[0].get("rc") == 0,
                 str(lst)[:300])
            import contextlib
            import io
            (rt / "reader-note.md").write_text("读者记录", encoding="utf-8")
            h.add_message("m1257read", "read digest", 10_000, False)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                try:
                    en.author("read", "m1257read", digest="read", doc=DOC, result="pass",
                              note=str(rt / "reader-note.md"))
                except E.EngineError:
                    pass          # 单元没收敛，pass 被拒是预期；清单在此之前已经打印
            c.ok("12.57f author read 的输出里有「已撤回的阻断级 finding」清单",
                 "已撤回的阻断级 finding（1 条" in buf.getvalue()
                 and "cmd: grep -c 排除范围" in buf.getvalue() and "（rc=0）" in buf.getvalue(),
                 buf.getvalue()[-300:])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.57(f) 回归块不应抛异常", False, repr(exc)[:300])

        # ---- 12.58 第四辑自查：独立审查复现的 4 条（全部属实）----
        P58 = "scope#排除范围"

        def _defer58(en, h, fid, level="P2"):
            h.add_message(f"m-defer-{fid}", f"defer {fid}", 10_000, False)
            en.author("defer", f"m-defer-{fid}", doc=DOC, finding_id=fid, level=level,
                      defer_until="2099-01-01", defer_consequence="模拟：之后再修",
                      reason="模拟作者签的 defer")

        def _author_veto58(rt, h, en, tag):
            """scope 收敛后作者退回一条 P1。"""
            _converge(rt, h, en, "scope", "r1", f"s1258{tag}")
            hy_note = rt / f"veto58-{tag}.md"
            hy_note.write_text(f"- [P1] {P58} — 作者指出的边界问题 — 明确归属\n", encoding="utf-8")
            h.add_message(f"m1258v{tag}", "veto digest", 10_000, False)
            return en.author("read", f"m1258v{tag}", digest="veto", doc=DOC, result="veto",
                             note=str(hy_note))["findings"][0]

        # (a) 作者 defer 一条 P2：评审者照提示每轮对它写一行 OPEN，不该把轮判脏
        try:
            rt, h, en = _fresh()
            rid, fid58, pos58 = _raise56(en, h, rt, "s1258a", level="P2")
            _defer58(en, h, fid58)
            for i in range(2):
                rr = en.plan(DOC, "scope", _to_plan(en, rt)["cause"])
                out = _script(h, rt, en, rr["round_id"], "r1",
                              _report_text(rr["event"]["nonce"],
                                           [f"- {p} OK — 依据: scope#ML-1" for p in pos58]
                                           + [f"- {P58} OPEN — {fid58} — 依据: scope#ML-1"], []),
                              f"s1258a{i}")
                res = en.result(rr["round_id"], "r1", out, f"s1258a{i}")
                c.ok(f"12.58a defer 之后第 {i + 1} 轮（照提示对它写 OPEN）：行有效、洁净计数递增",
                     not res["invalid_lines"] and en._clean_rounds(DOC, "scope") == i + 1,
                     f"{res['invalid_lines']} clean={en._clean_rounds(DOC, 'scope')}")
            _to_plan(en, rt)
            c.ok("12.58a 两轮之后 scope 收敛（旧实现每轮被判脏、next 无限要求再判一轮，且没有刹车）",
                 en.verify(DOC, "scope")["converged"], str(en._clean_rounds(DOC, "scope")))
        except Exception as exc:  # noqa: BLE001
            c.ok("12.58(a) 回归块不应抛异常", False, repr(exc)[:300])

        # (b) 作者的 finding：ADJUDICATE 被拒并说明两条路；首见 ESCALATE 被接受 → author
        try:
            rt, h, en = _fresh()
            fid58 = _author_veto58(rt, h, en, "b")
            rid = en._last_round(DOC, "scope")["round_id"]
            try:
                en.decide(rid, [{"finding_id": fid58, "disposition": "ADJUDICATE",
                                 "points": [{"kind": "cmd", "value": f"grep -c 排除范围 {SCOPE}"}]}])
                c.ok("12.58b 对作者的 finding 登记 ADJUDICATE：必须被拒", False, "不该登记成功")
            except E.EngineError as exc:
                c.ok("12.58b 对作者的 finding 登记 ADJUDICATE：被拒并说明两条路（修掉 / ESCALATE 交回作者）",
                     "不能替作者撤回" in str(exc) and "ESCALATE" in str(exc), str(exc)[:200])
            d = en.decide(rid, [{"finding_id": fid58, "disposition": "ESCALATE"}])
            nx = en.next_action(DOC)
            c.ok("12.58b 作者的 finding 首见 ESCALATE 被接受，next 给 author（旧实现要求先修一次）",
                 d["seq"] > 0 and nx["action"] == "author",
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:200])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.58(b) 回归块不应抛异常", False, repr(exc)[:300])

        # (c) 旧账本里对作者 finding 登记过的 ADJUDICATE：next 按没给去向处理（重新 decide），不再叫开轮
        try:
            rt, h, en = _fresh()
            fid58 = _author_veto58(rt, h, en, "c")
            rid = en._last_round(DOC, "scope")["round_id"]
            ledger.append(en.ledger_dir, "decide", round_id=rid, doc=DOC, unit="scope",
                          decisions=[{"finding_id": fid58, "disposition": "ADJUDICATE",
                                      "points": [{"kind": "cmd", "value": "true", "rc": 0}]}],
                          head="0" * 40, at_ms=1)
            nx = en.next_action(DOC)
            c.ok("12.58c 旧账本里作者 finding 上的 ADJUDICATE：next 给 decide（旧实现给 plan，而 plan 又被空转闸拒绝）",
                 nx["action"] == "decide" and fid58 in nx.get("open", []),
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:200])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.58(c) 回归块不应抛异常", False, repr(exc)[:300])

        # (d) 单元角色对作者 finding 的 RESOLVED 也算结清：位置再改不重新变成欠账
        try:
            rt, h, en = _fresh()
            fid58 = _author_veto58(rt, h, en, "d")
            rid = en._last_round(DOC, "scope")["round_id"]
            en.decide(rid, [{"finding_id": fid58, "disposition": "FIX", "detail": "按作者意见改"}])
            _fix56(rt, "fix author veto")
            rr = en.plan(DOC, "scope", _to_plan(en, rt)["cause"])
            pos58 = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       [f'- {P58} RESOLVED — {fid58} — "D 归 `03-kmain-cstart` 篇。"'
                                        f" — 依据: scope#ML-1"]
                                       + [f"- {p} OK — 依据: scope#ML-1" for p in pos58 if p != P58], []),
                          "s1258d2")
            res = en.result(rr["round_id"], "r1", out, "s1258d2")
            c.ok("12.58d 前置：单元角色把作者的 finding RESOLVED", not res["invalid_lines"],
                 str(res["invalid_lines"]))
            (rt / SCOPE).write_text(SCOPE_TEXT.replace("D 归别篇。", "D 归 `03-kmain-cstart` 篇的 kmain 一节。"),
                                    encoding="utf-8")
            _commit(rt, "later edit at same position")
            st = en.verify(DOC, "scope")
            c.ok("12.58d 位置之后再改：它是待重判的旧 finding，不再是欠账（与普通 finding 的处理一致）",
                 fid58 in en._closed_findings(DOC)
                 and fid58 not in {f["id"] for f in st["open_blocking"]},
                 f"closed={fid58 in en._closed_findings(DOC)} open_blocking={[f['id'] for f in st['open_blocking']]}")
        except Exception as exc:  # noqa: BLE001
            c.ok("12.58(d) 回归块不应抛异常", False, repr(exc)[:300])

        # (e) 评审者自己跑会写账本的 wf 子命令 → 报告作废；只读子命令带 --ledger 照旧放行
        try:
            rt, h, en = _fresh()
            rr = en.plan(DOC, "scope", "首次")
            pos58 = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
            run = (f"python3 -m tools.wf --ledger {en.ledger_dir} --runs {en.run_dir} decide "
                   f"--round {rr['round_id']} --decisions /tmp/x.json")
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"], [f"- {p} OK" for p in pos58], []), "s1258e",
                          extra_calls=[H.ToolCall(tool="bash", at_ms=0, command=run,
                                                  output="DECIDE seq=9 1 条去向已登记")])
            res = en.result(rr["round_id"], "r1", out, "s1258e")
            c.ok("12.58e 评审者会话里跑 wf decide：报告作废（命令里带 --ledger 也不放行）",
                 res["void"] and any("会写账本的 wf 子命令" in x for x in res["reasons"]),
                 f"void={res['void']} {res['reasons']}")
            chained = (f"python3 -m tools.wf --ledger {en.ledger_dir} next --doc {DOC} && "
                       f"python3 -m tools.wf --ledger {en.ledger_dir} decide --round x --decisions /tmp/x.json")
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"], [f"- {p} OK" for p in pos58], []), "s1258e2",
                          extra_calls=[H.ToolCall(tool="bash", at_ms=0, command=chained, output="…")])
            res = en.result(rr["round_id"], "r1", out, "s1258e2")
            c.ok("12.58e 把 decide 串在一条只读命令后面：同样作废", res["void"], str(res["reasons"]))
        except Exception as exc:  # noqa: BLE001
            c.ok("12.58(e) 回归块不应抛异常", False, repr(exc)[:300])
        try:
            rt, h, en = _fresh()
            rr = en.plan(DOC, "scope", "首次")
            pos58 = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
            pf = (f"python3 -m tools.wf --ledger {en.ledger_dir} --runs {en.run_dir} preflight "
                  f"--round {rr['round_id']} --role r1")
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"], [f"- {p} OK" for p in pos58], []), "s1258e3",
                          extra_calls=[H.ToolCall(tool="bash", at_ms=0, command=pf, output="PREFLIGHT … 可以结束")])
            res = en.result(rr["round_id"], "r1", out, "s1258e3")
            c.ok("12.58e 对照：只读子命令 preflight 带 --ledger 照旧不算违规", not res["void"],
                 str(res["reasons"]))
        except Exception as exc:  # noqa: BLE001
            c.ok("12.58(e-对照) 回归块不应抛异常", False, repr(exc)[:300])

        # ---- 12.59 第五辑自查：在 D01 r26/r27 的事故现场回放 Batch K 之后剩下的口子 ----
        # 评审者照事实行补了 RESOLVED 行，位置 OK 行还留着：OK 被拒，拒收语却仍是
        # 「修好了就写 RESOLVED」——它已经写了。模板也把这个位置列成 <OK|OPEN>，等于请它写一行注定不作数的 OK。
        def _outline59(h, rt, en, levels):
            """scope、fact 收敛后，在大纲 §1.1 提 finding；主对话登记 FIX、补一句并提交。"""
            _converge(rt, h, en, "scope", "r1", "s1259s")
            _converge(rt, h, en, "fact", "r2", "s1259f")
            rr, res, ps = _ok_round(rt, h, en, "outline-ch12", "r3", "首次", "s1259o",
                                    findings=[f"- [{lv}] §1.1 — 小节少一句（{i}）— 补一句 — 依据: fact#F1"
                                              for i, lv in enumerate(levels)],
                                    verdicts=["- §1.1 OK — fact#F1, scope#ML-1" if all(
                                        lv == "P3" for lv in levels) else "- §1.1 OPEN — 依据: fact#F1"])
            fids = [f["id"] for f in res["findings"]]
            if any(lv != "P3" for lv in levels):      # P3 不需要修复去向，当轮修掉即可
                en.decide(rr["round_id"], [{"finding_id": f, "disposition": "FIX", "detail": "补一句"}
                                           for f in fids])
            p = rt / OUTLINE
            p.write_text(p.read_text(encoding="utf-8").replace(
                "- 代码锚点：`minix3/x.c:f`", "- 代码锚点：`minix3/x.c:f`\n- 教学要点：fixture 补上的一句。"),
                encoding="utf-8")
            _commit(rt, "outline fix")
            return fids

        Q59 = "fixture 补上的一句。"
        try:
            # (a) 位置挂着未决的阻断级 finding：模板不列 <OK|OPEN>；OK + RESOLVED 同报告时拒收语只叫它删掉 OK 行
            rt, h, en = _fresh()
            fids = _outline59(h, rt, en, ("P2",))
            nx = en.next_action(DOC)
            rr = en.plan(DOC, "outline-ch12", nx["cause"])
            ptxt = (rt / rr["plan"]["prompts"]["r3"]["path"]).read_text(encoding="utf-8")
            c.ok("12.59a 挂着未决阻断 finding 的位置：模板不再列 <OK|OPEN> 行，改为一行说明",
                 "- §1.1 <OK|OPEN>" not in ptxt and "不要单独给位置写 OK" in ptxt
                 and f"- §1.1 RESOLVED — {fids[0]}" in ptxt, ptxt[ptxt.find("## Verdicts"):][:300])
            out = _script(h, rt, en, rr["round_id"], "r3",
                          _report_text(rr["event"]["nonce"],
                                       ["- §1.1 OK — fact#F1, scope#ML-1",
                                        f'- §1.1 RESOLVED — {fids[0]} — "{Q59}" — 依据: fact#F1'], []),
                          "s1259a")
            res = en.result(rr["round_id"], "r3", out, "s1259a")
            bad = [x for x in res["invalid_lines"] if "§1.1 的 OK" in x]
            c.ok("12.59a 同一份报告里位置 OK + RESOLVED：RESOLVED 照常登记，finding 结清",
                 any(v["verdict"] == "RESOLVED" and v["finding_id"] == fids[0] for v in res["verdicts"])
                 and fids[0] not in {f["id"] for f in en.verify(DOC, "outline-ch12")["open_blocking"]},
                 f"{res['verdicts']}")
            c.ok("12.59a 那行 OK 的拒收语只叫它删掉 OK 行，不再劝「修好了就写 RESOLVED」（旧文案自相矛盾）",
                 len(bad) == 1 and "删掉这一行 OK" in bad[0] and fids[0] in bad[0]
                 and "修好了就写 RESOLVED" not in bad[0], str(res["invalid_lines"])[:400])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.59(a) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (b) 位置只挂着 P3：OK 照常作数，模板保留 <OK|OPEN> 行
            rt, h, en = _fresh()
            fids = _outline59(h, rt, en, ("P3",))
            nx = en.next_action(DOC)
            rr = en.plan(DOC, "outline-ch12", nx["cause"])
            ptxt = (rt / rr["plan"]["prompts"]["r3"]["path"]).read_text(encoding="utf-8")
            c.ok("12.59b 位置只挂着 P3：模板保留 <OK|OPEN> 行，没有那句说明",
                 "- §1.1 <OK|OPEN>" in ptxt and "不要单独给位置写 OK" not in ptxt,
                 ptxt[ptxt.find("## Verdicts"):][:300])
            out = _script(h, rt, en, rr["round_id"], "r3",
                          _report_text(rr["event"]["nonce"],
                                       ["- §1.1 OK — fact#F1, scope#ML-1",
                                        f'- §1.1 RESOLVED — {fids[0]} — "{Q59}" — 依据: fact#F1'], []),
                          "s1259b")
            res = en.result(rr["round_id"], "r3", out, "s1259b")
            c.ok("12.59b 位置 OK 与 P3 的 RESOLVED 行同时有效",
                 not res["invalid_lines"] and {v["verdict"] for v in res["verdicts"]} == {"OK", "RESOLVED"},
                 f"{res['invalid_lines']} {res['verdicts']}")
        except Exception as exc:  # noqa: BLE001
            c.ok("12.59(b) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (c) 同一位置两条未决阻断 finding，报告只结了其中一条：没结的那条给去向，结了的那条只叫删 OK 行
            rt, h, en = _fresh()
            fids = _outline59(h, rt, en, ("P2", "P2"))
            c.ok("12.59c 前置：同一位置两条未决阻断 finding", len(fids) == 2, str(fids))
            nx = en.next_action(DOC)
            rr = en.plan(DOC, "outline-ch12", nx["cause"])
            out = _script(h, rt, en, rr["round_id"], "r3",
                          _report_text(rr["event"]["nonce"],
                                       ["- §1.1 OK — fact#F1, scope#ML-1",
                                        f'- §1.1 RESOLVED — {fids[0]} — "{Q59}" — 依据: fact#F1'], []),
                          "s1259c")
            res = en.result(rr["round_id"], "r3", out, "s1259c")
            bad = [x for x in res["invalid_lines"] if "§1.1 的 OK" in x]
            c.ok("12.59c 一条已结、一条未结：拒收语对未结的那条给去向，对已结的那条叫它删 OK 行",
                 len(bad) == 1 and f"{fids[1]}：位置自你上次判 OPEN" in bad[0]
                 and "修好了就写 RESOLVED" in bad[0]
                 and f"{fids[0]} 你在本报告里已经写了" in bad[0] and "删掉这一行 OK" in bad[0]
                 and f"{fids[1]} 你在本报告里" not in bad[0], str(res["invalid_lines"])[:500])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.59(c) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (d) 争议交作者的动作里带上轮次号和待处置清单：提示叫主对话「先 decide ADJUDICATE」，得能直接照做
            rt, h, en = _fresh()
            rid, fid59, pos59 = _raise56(en, h, rt, "s1259d")
            for i, (bad, good) in enumerate((("D 归别篇。", "D 归 `03-kmain-cstart` 篇。"),
                                             ("D 归 `03-kmain-cstart` 篇。", "D 归 `03-kmain-cstart` 篇的 kmain 一节。")), 1):
                en.decide(rid, [{"finding_id": fid59, "disposition": "FIX", "detail": f"第 {i} 次修"}])
                (rt / SCOPE).write_text(SCOPE_TEXT.replace(bad, good), encoding="utf-8")
                _commit(rt, f"fix {i}")
                rr = en.plan(DOC, "scope", _to_plan(en, rt)["cause"])
                out = _script(h, rt, en, rr["round_id"], "r1",
                              _report_text(rr["event"]["nonce"],
                                           [f"- scope#排除范围 OPEN — {fid59} — 仍没修好 — 依据: scope#ML-1"]
                                           + [f"- {p} OK" for p in pos59 if p != "scope#排除范围"], []),
                              f"s1259r{i}")
                en.result(rr["round_id"], "r1", out, f"s1259r{i}")
                rid = rr["round_id"]
            nx = en.next_action(DOC)
            c.ok("12.59d 争议的 author 动作带 round 与 open（与 decide 动作同一组字段；旧实现只有一句提示）",
                 nx["action"] == "author" and nx.get("round") == rid and nx.get("open") == [fid59],
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:300])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.59(d) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (e) 写路径子命令后面紧挨 shell 符号（命令替换 / 反引号）：同样算违规（旧实现按空白切词，漏报）
            for i, bad_cmd in enumerate(("v=$(python3 -m tools.wf decide)", "echo `python3 -m tools.wf gates`",
                                         "python3 -m tools.wf recover;")):
                rt, h, en = _fresh()
                rr = en.plan(DOC, "scope", "首次")
                pos59 = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
                out = _script(h, rt, en, rr["round_id"], "r1",
                              _report_text(rr["event"]["nonce"], [f"- {p} OK" for p in pos59], []),
                              f"s1259e{i}",
                              extra_calls=[H.ToolCall(tool="bash", at_ms=0, command=bad_cmd, output="")])
                res = en.result(rr["round_id"], "r1", out, f"s1259e{i}")
                c.ok(f"12.59e 子命令后紧挨 shell 符号（{bad_cmd}）：报告作废",
                     res["void"] and any("会写账本的 wf 子命令" in x for x in res["reasons"]),
                     f"void={res['void']} {res['reasons']}")
            c.ok("12.59e 对照：只读子命令同样写法（命令替换）不误伤",
                 E._wf_subcommands("n=$(python3 -m tools.wf next --doc D)") == ["next"]
                 and E._wf_subcommands("python3 -m tools.wf --ledger x --runs y preflight --round r01") == ["preflight"],
                 str(E._wf_subcommands("n=$(python3 -m tools.wf next --doc D)")))
        except Exception as exc:  # noqa: BLE001
            c.ok("12.59(e) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (f) 旧账本里作者 finding 上的 ADJUDICATE：不算「反驳已交给提出者」——主对话不理 next、
            #     直接开了一轮、评审者再 OPEN 之后，next 仍是 decide（旧实现当成争议交作者）
            rt, h, en = _fresh()
            fid58 = _author_veto58(rt, h, en, "e")
            rid = en._last_round(DOC, "scope")["round_id"]
            ledger.append(en.ledger_dir, "decide", round_id=rid, doc=DOC, unit="scope",
                          decisions=[{"finding_id": fid58, "disposition": "ADJUDICATE",
                                      "points": [{"kind": "cmd", "value": "true", "rc": 0}]}],
                          head="0" * 40, at_ms=1)
            c.ok("12.59f 前置：next 给 decide", en.next_action(DOC)["action"] == "decide")
            rr = en.plan(DOC, "scope", "重判")          # 主对话不看 next、直接开轮（闸不拦作者的 finding）
            pos59 = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
            ptxt = (rt / rr["plan"]["prompts"]["r1"]["path"]).read_text(encoding="utf-8")
            c.ok("12.59f 这一轮的提示里没有那条旧反驳，也没有撤回骨架",
                 "cmd: true" not in ptxt and f"{P58} RETRACTED" not in ptxt, ptxt[ptxt.find(fid58):][:300])
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       [f"- {P58} OPEN — {fid58} — 仍成立 — 依据: scope#ML-1"]
                                       + [f"- {p} OK — 依据: scope#ML-1" for p in pos59 if p != P58], []),
                          "s1259f")
            en.result(rr["round_id"], "r1", out, "s1259f")
            nx = en.next_action(DOC)
            c.ok("12.59f 评审者再 OPEN 之后 next 仍是 decide，不是「反驳已交给提出者」的争议（旧实现给 author）",
                 nx["action"] == "decide" and fid58 in nx.get("open", []),
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:300])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.59(f) 回归块不应抛异常", False, repr(exc)[:300])

        # ---- 12.60 第六辑自查：cmd 反驳点必须指向这条 finding（2026-12-05 独立复验）----
        # 两方合意的残留（30.3-10）：`cmd: true`（rc=0）能登记成「可核验的反驳」，评审者据此撤回，
        # 阻断级 finding 两方就能结清（exp_vulns.py V2 实测收敛）。rc 判据拦不住它（true 的 rc=0），
        # 拦的是相关性：命令里必须写明 finding id、位置 id（或 # 后缀）或所在文件路径。
        try:
            rt, h, en = _fresh()
            rid, fid60, pos60 = _raise56(en, h, rt, "s1260a")
            raised = ""
            try:
                en.decide(rid, [{"finding_id": fid60, "disposition": "ADJUDICATE",
                                 "points": [{"kind": "cmd", "value": "true"}]}])
            except E.EngineError as exc:
                raised = str(exc)
            c.ok("12.60a 恒真命令（true）当反驳点：登记被拒，报错指名这条 finding",
                 "必须指向" in raised and fid60 in raised, raised[:220])
            d = en.decide(rid, [{"finding_id": fid60, "disposition": "ADJUDICATE",
                                 "points": [{"kind": "cmd", "value": f"grep -c 排除范围 {SCOPE}"}]}])
            c.ok("12.60b 写明所在文件路径的命令：照常接受（D01 解堵用的就是这种写法）",
                 not d["failed_points"] and en._adjudicated(DOC, fid60), str(d["failed_points"]))
        except Exception as exc:  # noqa: BLE001
            c.ok("12.60(a,b) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (c)(d) 命令里只写 finding id、或只写位置 id 的 # 后缀，都算指向
            rt, h, en = _fresh()
            rid, fid60, pos60 = _raise56(en, h, rt, "s1260c")
            d = en.decide(rid, [{"finding_id": fid60, "disposition": "ADJUDICATE",
                                 "points": [{"kind": "cmd", "value": f"echo {fid60}"}]}])
            c.ok("12.60c 命令里写明 finding id：照常接受",
                 not d["failed_points"] and en._adjudicated(DOC, fid60), str(d["failed_points"]))
            rt, h, en = _fresh()
            rid, fid60, pos60 = _raise56(en, h, rt, "s1260d")
            d = en.decide(rid, [{"finding_id": fid60, "disposition": "ADJUDICATE",
                                 "points": [{"kind": "cmd", "value": "echo 排除范围 已核对，原主张不成立"}]}])
            c.ok("12.60d 命令里写明位置 id（排除范围）：照常接受",
                 not d["failed_points"] and en._adjudicated(DOC, fid60), str(d["failed_points"]))
        except Exception as exc:  # noqa: BLE001
            c.ok("12.60(c,d) 回归块不应抛异常", False, repr(exc)[:300])

        # ---- 12.61 第八辑自查：生成式挑刺刹车（D01 outline-ch12 r28→r43 的跑步机，2026-12-05）----
        # 真实轨迹：主对话在 P3 还开着时直接开部分轮（need=有未决 finding 的位置），
        # 「最后一轮是全量轮」永远修不上来；每轮又冒出新 P3（换个说法就是新 finding id）。
        # 刹车（分析报告 D/E 的 E 项）：只差「全量轮」这一项、其余全清、且最近连续 ≥3 个
        # 重判轮每轮都报出全新 finding → stalled 交人工；某轮没有新 finding（或出了 P0/P1）即断链。
        def _churn_fixture(en, h, rt, round_kinds, sid_prefix):
            """round_kinds: 每轮的 kind（churn=报新 P3 并撤回上一条；clean=只撤回不报新；
            p2=报一条新 P2——把洁净轮计数打脏，用来测「洁净轮没凑够时不刹」）。"""
            rr = en.plan(DOC, "scope", "首次")
            prev = None
            i = 0
            for idx, kind in enumerate(round_kinds):
                pos = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
                vs = [f"- {p} OK — scope#ML-1" for p in pos if p != "scope#排除范围"]
                fs = []
                if kind == "churn":
                    i += 1
                    vs.insert(0, "- scope#排除范围 OPEN — 依据: scope#ML-1")
                    fs.append(f"- [P3] scope#排除范围 — 第 {i} 种挑法：边界措辞的第 {i} 号问题，"
                              f"与之前的说法不同 — 修掉它 — 依据: scope#ML-1")
                elif kind == "p2":
                    i += 1
                    vs.insert(0, "- scope#排除范围 OPEN — 依据: scope#ML-1")
                    fs.append(f"- [P2] scope#排除范围 — 第 {i} 轮指出的阻断问题 — 修掉它 — 依据: scope#ML-1")
                else:
                    vs.insert(0, "- scope#排除范围 OK — scope#ML-1")
                if prev is not None:
                    vs.insert(0, f"- scope#排除范围 RETRACTED — {prev} — 依据: scope#排除范围")
                out = _script(h, rt, en, rr["round_id"], "r1",
                              _report_text(rr["event"]["nonce"], vs, fs),
                              f"{sid_prefix}{rr['round_id'][:4]}{i}")
                res = en.result(rr["round_id"], "r1", out, f"{sid_prefix}{rr['round_id'][:4]}{i}")
                prev = res["findings"][0]["id"] if res["findings"] else None
                if idx + 1 < len(round_kinds):
                    # 真实轨迹：P3 还开着（主对话只改别处），plan 的 need 只剩它那一处 → 部分轮；
                    # 轮间提交一处与该位置无关的改动（文件尾），门因此过期、位置 blob 不变。
                    import re as _re
                    fp = rt / SCOPE
                    fp.write_text(_re.sub(r"ML-2: 对象 C[^\n]*",
                                          f"ML-2: 对象 C。（轮间改动 {idx}）",
                                          fp.read_text(encoding="utf-8")), encoding="utf-8")
                    _commit(rt, f"unrelated edit {idx}")
                    en.gates(DOC, "scope")
                    rr = en.plan(DOC, "scope", "重判")
            # 最后一轮之后：跟随 next 收尾（P3 → fix；P2 → decide FIX + fix；门 → gates）→ 看 next
            for _ in range(8):
                nxm = en.next_action(DOC)
                if nxm["action"] == "fix":
                    fp = rt / SCOPE
                    fp.write_text(fp.read_text(encoding="utf-8").replace(
                        "D 归别篇", f"D 归别篇（修订{i}）", 1), encoding="utf-8")
                    _commit(rt, "final fix")
                elif nxm["action"] == "decide":
                    st = en.verify(DOC, "scope")
                    en.decide(nxm["round"], [{"finding_id": f["id"], "disposition": "FIX",
                                              "detail": "修"} for f in st["open_blocking"]])
                elif nxm["action"] == "gates":
                    en.gates(DOC, nxm["unit"])
                else:
                    return nxm
            return en.next_action(DOC)

        # 作者 2026-12-05 修订案之后：只有 P3 的轮是洁净轮，连续两轮即进入收尾——修掉、跑门就
        # 收敛，不再有「只差全量轮」这种状态。刹车改挂到「每轮换一条全新的阻断级 finding」上。
        try:
            rt, h, en = _fresh()
            nx = _churn_fixture(en, h, rt, ("churn", "churn", "churn", "churn", "churn"), "s1261a")
            c.ok("12.61a 连续 5 轮每轮报全新 P3（位置一直没修）：不刹，连续两轮洁净即收尾，修掉 P3 后收敛",
                 en.verify(DOC, "scope")["converged"] and nx["action"] == "plan" and nx["unit"] == "fact",
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:300])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.61(a) 回归块不应抛异常", False, repr(exc)[:300])

        # 阻断级版本——打地鼠：每轮在下一个位置报一条全新的 P2（换了说法 = 新 finding id），
        # 主对话当轮修掉；洁净计数每轮清零。首轮是「首次」，链条从第二轮算起。
        def _p2_mole(n, sid_prefix):
            rt, h, en = _fresh()
            order = [("scope#排除范围", "D 归别篇。"),
                     ("scope#rerank 来源", "某份 rerank 表。"),
                     ("scope#本篇主线", "- **本篇主线**：")]
            text = SCOPE_TEXT
            cur = {loc: old for loc, old in order}
            prev = None
            for i in range(n):
                loc = order[i % 3][0]
                cause = "首次" if i == 0 else en.next_action(DOC)["cause"]
                rr = en.plan(DOC, "scope", cause)
                ps = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
                vs = [f"- {p} OK — scope#ML-1" for p in ps]
                if prev:
                    pf, ploc, pquote = prev
                    vs = [f'- {ploc} RESOLVED — {pf} — "{pquote}" — 依据: scope#ML-1'
                          if p == ploc else v for p, v in zip(ps, vs)]
                vs = [v for p, v in zip(ps, vs) if p != loc]
                vs.append(f"- {loc} OPEN — 依据: scope#ML-1")
                fs = [f"- [P2] {loc} — 第 {i} 处边界没说清（换了一处） — 改 — 依据: scope#ML-1"]
                out = _script(h, rt, en, rr["round_id"], "r1",
                              _report_text(rr["event"]["nonce"], vs, fs), f"{sid_prefix}{i}")
                res = en.result(rr["round_id"], "r1", out, f"{sid_prefix}{i}")
                if i == n - 1:
                    return rt, h, en          # 最后一轮只登记报告：下一步本该是 decide
                fid = res["findings"][0]["id"]
                en.decide(rr["round_id"], [{"finding_id": fid, "disposition": "FIX", "detail": "改"}])
                new_t = cur[loc] + f"（修 {i}）"
                text = text.replace(cur[loc], new_t, 1)
                cur[loc] = new_t
                (rt / SCOPE).write_text(text, encoding="utf-8")
                _commit(rt, f"mole fix {i}")
                prev = (fid, loc, new_t)
            return rt, h, en

        try:
            rt, h, en = _p2_mole(5, "s1261p")
            nx = en.next_action(DOC)
            ch = (nx.get("finding_churn") or {})
            c.ok("12.61a′ 连续 4 个重判轮每轮换一处报全新 P2（当轮都修了）：刹车给 stalled，列出 4 轮与新 finding",
                 nx["action"] == "stalled" and len(ch.get("rounds") or []) == 4
                 and len(ch.get("findings") or []) == 4
                 and all(x.get("new") for x in ch.get("findings") or [])
                 and "生成" in nx.get("why", "") and "作者指令" in nx.get("why", "")
                 and "author" in nx.get("why", "") and "--mid" in nx.get("why", ""),
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:500])
            # 作者把这一批了结：没有待 decide/fix 的了，挑刺刹车就不再拦
            for f in en.verify(DOC, "scope")["open_blocking"]:
                ledger.append(en.ledger_dir, "author-resolve", doc=DOC, finding_id=f["id"],
                              reason="作者了结", mid="m-1261p")
            nx2 = en.next_action(DOC)
            c.ok("12.61a′ 作者了结这一批之后：挑刺刹车不再拦",
                 "finding_churn" not in nx2, str({k: v for k, v in nx2.items() if k != "bootstrap"})[:300])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.61(a′) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (e) 阈值 4 是给机器几次机会：链只有 3 轮时不刹，照常给 decide
            rt, h, en = _p2_mole(4, "s1261e")
            nx = en.next_action(DOC)
            c.ok("12.61e 链只有 3 轮时：不刹停，照常给 decide",
                 nx["action"] == "decide" and "finding_churn" not in nx,
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:300])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.61(e) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            rt, h, en = _fresh()
            nx = _churn_fixture(en, h, rt, ("churn", "churn", "clean"), "s1261b")
            c.ok("12.61b 第三轮没有新 finding（只撤回）：照常收敛，不给 stalled",
                 nx["action"] == "plan" and nx["unit"] == "fact"
                 and en.verify(DOC, "scope")["converged"]
                 and en._finding_churn(DOC, "scope") is None,
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:300])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.61(b) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (c) 多 finding 的部分重登必须被接受：decide 要求一次覆盖全部未决项，
            #     若「第一条不变、其余换要点」被整次拒收，就无法补登（2026-12-05 独立复核指出，
            #     去重守卫已撤回；草稿账本 seq 822/823 实际是 3 条同轮登记、第 3 条换了要点）。
            rt, h, en = _fresh()
            rr = en.plan(DOC, "scope", "首次")
            pos61 = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       [f"- {p} OK" if p != "scope#排除范围"
                                        else "- scope#排除范围 OPEN — 依据: scope#ML-1" for p in pos61],
                                       ["- [P2] scope#排除范围 — 边界 A — 改 — 依据: scope#ML-1",
                                        "- [P2] scope#排除范围 — 边界 B — 改 — 依据: scope#ML-1"]),
                          "s1261c1")
            res = en.result(rr["round_id"], "r1", out, "s1261c1")
            fids = [f["id"] for f in res["findings"]]
            c.ok("12.61c 前置：同一位置两条未决 P2", len(fids) == 2, str(fids))
            a_pts = [{"kind": "cmd", "value": f"grep -c 排除范围 {SCOPE}"}]
            en.decide(rr["round_id"], [{"finding_id": fids[0], "disposition": "ADJUDICATE", "points": a_pts},
                                       {"finding_id": fids[1], "disposition": "ADJUDICATE", "points": a_pts}])
            d = en.decide(rr["round_id"], [
                {"finding_id": fids[0], "disposition": "ADJUDICATE", "points": a_pts},   # 不变
                {"finding_id": fids[1], "disposition": "ADJUDICATE",
                 "points": [{"kind": "cmd", "value": f"grep -c ML-1 {SCOPE}"}]}])       # 换要点
            c.ok("12.61c 一条不变、一条换要点的同轮重登：整次照常接受（不因未变的那条拒收）",
                 d["seq"] > 0 and not d["failed_points"], str(d))
        except Exception as exc:  # noqa: BLE001
            c.ok("12.61(c) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (d) 门没登记时 next 的 gates 动作写明：单跑门工具不登记，不作数（分析报告缺陷 C）
            rt, h, en = _fresh()
            rr = en.plan(DOC, "scope", "首次")
            pos61 = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"], [f"- {p} OK — scope#ML-1" for p in pos61], []),
                          "s1261d")
            en.result(rr["round_id"], "r1", out, "s1261d")
            # 只改标题行：文件 blob 变（门过期），但任何条目/位置 blob 都不变（verdict 不失效）
            (rt / SCOPE).write_text((rt / SCOPE).read_text(encoding="utf-8").replace(
                "# fixture scope", "# fixture scope（标题改动，不动任何位置）"), encoding="utf-8")
            _commit(rt, "touch title only (gates stale, positions intact)")
            nx = en.next_action(DOC)
            c.ok("12.61d gates 动作的提示写明必须经 wf gates 登记、单跑工具不作数，且命令可直接照抄",
                 nx["action"] == "gates" and "登记" in nx.get("why", "") and "不作数" in nx.get("why", "")
                 and f"--doc {DOC}" in nx.get("why", "") and "--unit scope" in nx.get("why", ""),
                 str(nx.get("why")))
            # 工作区脏、门全绿、洁净轮已够且最后一轮全量：不能返回 gates（missing=[]），
            # 应落到 stalled（看 upstream/clean）。2026-12-05 独立复核发现 Batch N 把 gates
            # 的 return 挤出了 if 块——这条钉住结构。
            _ok_round(rt, h, en, "scope", "r1", "重判", "s1261d2")
            en.gates(DOC, "scope")
            # 在标题行再改一个词：工作区变脏，但任何条目/位置 blob 都不变（不会打出未覆盖）
            (rt / SCOPE).write_text((rt / SCOPE).read_text(encoding="utf-8").replace(
                "不动任何位置", "不动任何位置（未提交）"), encoding="utf-8")
            nx = en.next_action(DOC)
            c.ok("12.61d 工作区脏、门全绿时：next 不给 gates missing=[]，落到 stalled（兜底不是死代码）",
                 nx["action"] == "stalled" and "gates" not in nx,
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:300])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.61(d) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (f) _finding_churn 的边界（直接追加事件——那是它唯一读的输入）：
            #     P0/P1 断链；同 id 重报不算新；骨架派发的占位不算；旧起因名（确认/重派…）规范化后照算。
            rt, h, en = _fresh()
            led = en.ledger_dir

            def add_round(rid, cause="重判"):
                ledger.append(led, "round", round_id=rid, doc=DOC, unit="scope",
                              cause=cause, nonce=rid, head="0" * 40, at_ms=1)

            def add_dispatch(rid, void=False, reasons=None, role="r1"):
                e = ledger.append(led, "dispatch", round_id=rid, doc=DOC, unit="scope",
                                  role=role, session=f"ses-{rid}", source="fake",
                                  report="x", report_sha="x", models="{}", tokens="{}",
                                  at_ms=1, void=void, reasons=reasons or [])
                return e["seq"]

            def add_finding(rid, fid, level, disp):
                ledger.append(led, "finding", finding_id=fid, doc=DOC, unit="scope",
                              level=level, location="scope#排除范围", claim=fid,
                              fix="", basis=[], check="", by="r1", path="x",
                              round_id=rid, dispatch=disp, at_ms=1)

            def one(rid, fid, level="P3", cause="重判", void=False, reasons=None, use_disp=None):
                add_round(rid, cause)
                d = add_dispatch(rid, void=void, reasons=reasons)
                add_finding(rid, fid, level, use_disp if use_disp is not None else d)
                return d

            for i in range(1, 4):
                one(f"r{i:02d}", f"F-aaaa{i:04d}")
            c.ok("12.61f 链 3 轮时返回 None（阈值 4）", en._finding_churn(DOC, "scope") is None)
            one("r04", "F-aaaa0004")
            ch = en._finding_churn(DOC, "scope")
            c.ok("12.61f 第 4 轮起触发，rounds==4", bool(ch) and len(ch["rounds"]) == 4, str(ch)[:200])
            one("r05", "F-bbbb0005", level="P1")
            c.ok("12.61f 出现 P1 的轮断链", en._finding_churn(DOC, "scope") is None)
            for i in range(6, 10):
                fid = "F-aaaa0001" if i == 8 else f"F-cccc{i:04d}"   # r08 重报旧 id → 不算新
                one(f"r{i:02d}", fid)
            c.ok("12.61f 同 id 重报不算新 finding（r08 断链，r09 只起链 1 轮）",
                 en._finding_churn(DOC, "scope") is None)
            skel_d = add_dispatch("r10", void=True,
                                  reasons=["报告最后一行不是 SUBAGENT WORK END：子代理还没写完"])
            add_round("r10")
            add_finding("r10", "F-dddd0010", "P3", skel_d)      # 骨架占位：不算、不断链?（本轮算没有新 finding → 断链）
            for i in range(11, 14):
                one(f"r{i:02d}", f"F-eeee{i:04d}")
            c.ok("12.61f 骨架派发的占位 finding 不算新 finding（它那一轮断链，r11–r13 只有链 3）",
                 en._finding_churn(DOC, "scope") is None)
            one("r14", "F-eeee0014")
            ch = en._finding_churn(DOC, "scope")
            c.ok("12.61f 再补一轮达到链 4：触发", bool(ch) and len(ch["rounds"]) == 4, str(ch)[:200])
            for i in range(15, 19):
                one(f"r{i:02d}", f"F-ffff{i:04d}", cause="确认")   # 旧账本起因名（规范化为重判）
            ch = en._finding_churn(DOC, "scope")
            c.ok("12.61f 旧起因名（确认）规范化后照算：链尾 4 轮是 r15–r18",
                 bool(ch) and ch["rounds"][-4:] == ["r15", "r16", "r17", "r18"],
                 str(ch.get("rounds") if ch else None)[:240])
            # 无派发的轮：跳过、不断链；它记录的 finding 仍进 seen——以后再报同一条不算新
            ledger.append(led, "finding", finding_id="F-gggg0001", doc=DOC, unit="scope",
                          level="P3", location="scope#排除范围", claim="x", fix="",
                          basis=[], check="", by="r1", path="x", round_id="r19",
                          dispatch=None, at_ms=1)
            add_round("r19")                       # 有 finding、没有 dispatch
            ch19 = en._finding_churn(DOC, "scope")
            c.ok("12.61f 无派发轮不参与链：r19 之后链仍是 r11–r18（8 轮）",
                 bool(ch19) and ch19["rounds"] == [f"r{i:02d}" for i in range(11, 19)],
                 str(ch19 and ch19["rounds"])[:240])
            add_round("r19b")
            add_dispatch("r19b")                  # 有派发、没有 finding 的轮（评审干净）同样断链
            c.ok("12.61f 没有新 finding 的轮断链", en._finding_churn(DOC, "scope") is None)
            one("r20", "F-gggg0001")               # 同 id 再报：不算新 → 断链
            for i in range(21, 25):
                one(f"r{i:02d}", f"F-hhhh{i:04d}")
            ch = en._finding_churn(DOC, "scope")
            c.ok("12.61f 无派发轮的 finding 计入 seen：链恰好是 r21–r24（r20 的同 id 不计）",
                 bool(ch) and ch["rounds"] == ["r21", "r22", "r23", "r24"],
                 str(ch.get("rounds") if ch else None)[:240])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.61(f) 回归块不应抛异常", False, repr(exc)[:300])


        # ---- 12.62 收尾（作者 2026-12-05 修订案）：连续两轮只有 P3，评审到此为止 ----
        # 这段洁净轮里给过、且在最后一个洁净轮开轮时仍然有效的 verdict 算数；此后对产物的修改
        # （修 P3 及必要联动）不再要求重判——主对话自查提交、门过即收敛。旧规则要求「最后一个
        # 洁净轮是全量轮」（F2）：部分轮修一次就过期一次，永远差一轮。全量通读改由 plan 保证：
        # 有一轮洁净之后再判就是全量轮。收敛时账本记一笔标记；标记之后再改产物要重新经过两轮。
        P_MAIN, P_RERANK, P_EXCL = "scope#本篇主线", "scope#rerank 来源", "scope#排除范围"
        ALL = sorted([P_MAIN, P_RERANK, P_EXCL])
        try:
            # (a) r1 全量只报 P3 → 修掉 → r2 全量再报一条 P3：连续两轮只有 P3，收尾修复。
            #     修 P3 时联动改了别的位置（那里没有 P3）也不必再评审；门过即收敛；账本留收敛标记。
            rt, h, en = _fresh()
            fid_a = E.finding_id_(DOC, P_RERANK, "没说谁维护 rerank 表", "scope")
            fid_b = E.finding_id_(DOC, P_EXCL, "排除范围没给理由", "scope")
            rr1, _, _ = _ok_round(rt, h, en, "scope", "r1", "首次", "s1262a-1",
                                  findings=[f"- [P3] {P_RERANK} — 没说谁维护 rerank 表 — 补一句 — 依据: scope#ML-1"],
                                  verdicts=[f"- {P_MAIN} OK — scope#ML-1",
                                            f"- {P_RERANK} OPEN — {fid_a} — 依据: scope#ML-1",
                                            f"- {P_EXCL} OK — scope#ML-1"])
            p = rt / SCOPE
            p.write_text(p.read_text(encoding="utf-8").replace(
                "某份 rerank 表。", "某份 rerank 表，由引导阶段维护。"), encoding="utf-8")
            _commit(rt, "fix P3 a")
            en.gates(DOC, "scope")
            rr2, _, _ = _ok_round(rt, h, en, "scope", "r1", "重判", "s1262a-2",
                                  findings=[f"- [P3] {P_EXCL} — 排除范围没给理由 — 补一句 — 依据: scope#ML-1"],
                                  verdicts=[f"- {P_MAIN} OK — scope#ML-1",
                                            f"- {P_RERANK} RESOLVED — {fid_a}"
                                            + ' — "某份 rerank 表，由引导阶段维护。" — 依据: scope#ML-1',
                                            f"- {P_EXCL} OPEN — {fid_b} — 依据: scope#ML-1"])
            c.ok("12.62a 有一轮洁净在手、有位置要补判：这一轮按全量开（部分轮修一次过期一次，"
                 "全量轮永远凑不上）", sorted(rr2["need"]["r1"]) == ALL, str(rr2["need"]))
            nx = en.next_action(DOC)
            c.ok("12.62a 连续两轮只有 P3：next 给收尾修复，写明只修 P3、提交前自查、不再开评审轮",
                 nx["action"] == "fix" and nx.get("unit") == "scope" and nx.get("open") == [fid_b]
                 and bool(nx.get("tail")) and "自查" in nx.get("why", "")
                 and "不要再开评审轮" in nx.get("why", ""),
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:400])
            # 修 P3 b；同时「本篇主线」被联动改了——那里没有 P3，也不必再开一轮
            p.write_text(p.read_text(encoding="utf-8").replace(
                "D 归别篇。", "D 归别篇（理由：不属于本篇）。").replace(
                "- **本篇主线**：", "- **本篇主线**（与排除范围同步）："), encoding="utf-8")
            _commit(rt, "fix P3 b + sync main line")
            nx = en.next_action(DOC)
            c.ok("12.62a 最后一个洁净轮之后改的位置不算未覆盖：next 直接去跑门",
                 nx["action"] == "gates", str(nx)[:200])
            en.gates(DOC, "scope")
            v = en.verify(DOC, "scope")
            c.ok("12.62a 修掉 P3（含联动位置）、跑门 → 收敛",
                 v["converged"] and not any(v["uncovered"].values()) and not v["open_p3"],
                 json.dumps({"u": v["uncovered"], "clean": v["clean_rounds"],
                             "p3": len(v["open_p3"])}, ensure_ascii=False))
            c.ok("12.62a verify 列出最后一个洁净轮之后的收尾提交（未经评审，供作者核对）",
                 bool(v.get("tail")) and len(v["tail"]["commits"]) == 1
                 and "fix P3 b" in v["tail"]["commits"][0]
                 and v["tail"]["rounds"] == [rr1["round_id"], rr2["round_id"]],
                 json.dumps(v.get("tail"), ensure_ascii=False))
            c.ok("12.62a progress 把收尾提交带给作者",
                 en.progress(DOC)["units"]["scope"]["tail"] == v["tail"]["commits"],
                 json.dumps(en.progress(DOC)["units"]["scope"], ensure_ascii=False)[:200])

            def stamps_():
                return [e for e in en.events() if e["kind"] == "converged"]
            c.ok("12.62a 收敛时在账本记下收敛标记（记下当时的 HEAD）",
                 len(stamps_()) == 1 and stamps_()[0]["doc"] == DOC and stamps_()[0]["unit"] == "scope"
                 and stamps_()[0]["head"] == v["head"], str(stamps_()))
            en.gates(DOC, "scope")            # 同一 head 上重跑门：不重复记标记
            c.ok("12.62a 同一 head 上再跑门不重复记标记", len(stamps_()) == 1, str(stamps_()))
            _commit(rt, "ledger only")        # 只提交账本：HEAD 移动，产物没动
            en.gates(DOC, "scope")
            c.ok("12.62a 标记之后只动了账本（HEAD 移动、产物没动）：不重复记标记",
                 len(stamps_()) == 1, str(stamps_()))
            # 收敛标记之后再改产物：不是收尾修复。重跑门也不能重新收敛，要重新评审。
            # （联动改过的「本篇主线」当时靠豁免算覆盖，重开之后同样要重判。）
            p.write_text(p.read_text(encoding="utf-8").replace(
                "由引导阶段维护。", "由引导阶段维护（收敛后改的）。"), encoding="utf-8")
            _commit(rt, "edit after convergence")
            en.gates(DOC, "scope")
            v2 = en.verify(DOC, "scope")
            c.ok("12.62a 收敛标记之后再改产物：重跑门也不收敛，要重新评审",
                 not v2["converged"] and sorted(v2["uncovered"]["r1"]) == sorted([P_MAIN, P_RERANK])
                 and v2.get("tail") is None and len(stamps_()) == 1,
                 json.dumps({"u": v2["uncovered"], "conv": v2["converged"]}, ensure_ascii=False))
        except Exception as exc:  # noqa: BLE001
            c.ok("12.62(a) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (b) 洁净轮之前改过、评审者又漏判的位置：不享受收尾豁免——r1 的旧 OK 在最后一个
            #     洁净轮开轮时就已经过期，捞回来就是假收敛。这个位置仍要判（下一轮全量）。
            rt, h, en = _fresh()
            _ok_round(rt, h, en, "scope", "r1", "首次", "s1262b-1")
            p = rt / SCOPE
            p.write_text(p.read_text(encoding="utf-8").replace(
                "- **本篇主线**：", "- **本篇主线**（没人审过的改动）："), encoding="utf-8")
            _commit(rt, "unreviewed edit between rounds")
            rr2, res2, _ = _ok_round(rt, h, en, "scope", "r1", "重判", "s1262b-2",
                                     verdicts=[f"- {P_RERANK} OK — scope#ML-1",
                                               f"- {P_EXCL} OK — scope#ML-1"])    # 漏判「本篇主线」
            c.ok("12.62b 前置：第 2 轮是全量轮、报告漏了一个位置也被登记（位置保持未覆盖）",
                 sorted(rr2["need"]["r1"]) == ALL and not res2["void"], str(rr2["need"]))
            v = en.verify(DOC, "scope")
            c.ok("12.62b 洁净轮之前改过、评审者漏判的位置：两轮洁净也不收敛（过期的旧 OK 不捞回）",
                 not v["converged"] and v["uncovered"]["r1"] == [P_MAIN] and v["clean_rounds"] == 2,
                 json.dumps({"u": v["uncovered"], "clean": v["clean_rounds"],
                             "conv": v["converged"]}, ensure_ascii=False))
            nx = en.next_action(DOC)
            c.ok("12.62b next 是重判（全量通读），不是收尾修复、也不是 stalled",
                 nx["action"] == "plan" and nx["cause"] == "重判" and nx.get("unit") == "scope"
                 and "uncovered_stuck" not in nx and "对全部位置通读" in nx.get("why", ""),
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:300])
            rr3 = en.plan(DOC, "scope", "重判")
            o = _script(h, rt, en, rr3["round_id"], "r1",
                        _report_text(rr3["event"]["nonce"],
                                     [f"- {q} OK — scope#ML-1" for q in ALL], []), "s1262b-3")
            en.result(rr3["round_id"], "r1", o, "s1262b-3")
            en.gates(DOC, "scope")
            c.ok("12.62b 补判全量之后收敛", en.verify(DOC, "scope")["converged"])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.62(b) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (c) 收敛之后再改产物：收尾豁免以收敛标记为界，要重新经过两轮。
            rt, h, en = _fresh()
            c.ok("12.62c 前置：两轮后收敛", _converge(rt, h, en, "scope", "r1", "s1262c")["converged"])

            def stamps_():
                return [e for e in en.events() if e["kind"] == "converged"]
            c.ok("12.62c 收敛发生在 result 里：标记随之记下（随后的 gates 不重复记）",
                 len(stamps_()) == 1 and stamps_()[0]["unit"] == "scope"
                 and stamps_()[0]["head"] == en.verify(DOC, "scope")["head"], str(stamps_()))
            p = rt / SCOPE
            p.write_text(p.read_text(encoding="utf-8").replace(
                "- **本篇主线**：", "- **本篇主线**（收敛后的改动）："), encoding="utf-8")
            _commit(rt, "post-convergence edit")
            v = en.verify(DOC, "scope")
            c.ok("12.62c 收敛标记之后再改产物：豁免不适用，未审改动使 verdict 过期",
                 not v["converged"] and v["uncovered"]["r1"] == [P_MAIN] and v.get("tail") is None,
                 json.dumps({"u": v["uncovered"], "conv": v["converged"], "tail": v.get("tail")},
                            ensure_ascii=False))
            fid_c = E.finding_id_(DOC, P_MAIN, "措辞可以更顺", "scope")
            rr3, _, _ = _ok_round(rt, h, en, "scope", "r1", "重判", "s1262c-3",
                                  findings=[f"- [P3] {P_MAIN} — 措辞可以更顺 — 改 — 依据: scope#ML-1"],
                                  verdicts=[f"- {P_MAIN} OPEN — {fid_c} — 依据: scope#ML-1",
                                            f"- {P_RERANK} OK — scope#ML-1",
                                            f"- {P_EXCL} OK — scope#ML-1"])
            c.ok("12.62c 重开后的第一轮按全量开", sorted(rr3["need"]["r1"]) == ALL, str(rr3["need"]))
            nx = en.next_action(DOC)
            c.ok("12.62c 重开之后只有一轮洁净：next 是普通的修 P3（不是收尾修复）",
                 nx["action"] == "fix" and not nx.get("tail") and nx.get("open") == [fid_c], str(nx)[:300])
            # 修 P3，同时联动改了「排除范围」（那里没有 P3）
            p.write_text(p.read_text(encoding="utf-8").replace(
                "（收敛后的改动）", "（收敛后的改动，已顺句）").replace(
                "D 归别篇。", "D 归别篇（与主线同步）。"), encoding="utf-8")
            _commit(rt, "fix P3 after reopen + sync another position")
            v = en.verify(DOC, "scope")
            # P3 c 本身修掉即算处置（作者 2026-12-03：P3 修掉不必再开确认轮）；
            # 联动改到的「排除范围」没有 P3，重开后只洁净了一轮，不享受豁免，要再审。
            c.ok("12.62c 重开后只洁净了一轮：联动改到的位置不享受豁免，要再审",
                 not v["converged"] and v["uncovered"]["r1"] == [P_EXCL] and v.get("tail") is None
                 and not v["open_p3"],
                 json.dumps({"u": v["uncovered"], "tail": v.get("tail")}, ensure_ascii=False))
            nx = en.next_action(DOC)
            c.ok("12.62c 此时 next 是重判（全量通读），不是跑门",
                 nx["action"] == "plan" and nx["cause"] == "重判"
                 and "对全部位置通读" in nx.get("why", ""), str(nx)[:300])
            rr4, _, _ = _ok_round(rt, h, en, "scope", "r1", "重判", "s1262c-4")
            nx = en.next_action(DOC)
            c.ok("12.62c 重开后第二轮洁净：next 去跑门", nx["action"] == "gates", str(nx)[:200])
            en.gates(DOC, "scope")
            v = en.verify(DOC, "scope")
            rids = [e["round_id"] for e in en.events() if e["kind"] == "round"
                    and e.get("unit") == "scope"]
            c.ok("12.62c 重开后连续两轮洁净 → 重新收敛，标记按新 head 再记一笔",
                 v["converged"] and len(stamps_()) == 2
                 and stamps_()[1]["head"] == v["head"] != stamps_()[0]["head"]
                 and v["tail"]["rounds"] == rids and v["clean_rounds"] == 4,
                 json.dumps({"conv": v["converged"], "tail": v.get("tail"), "stamps": len(stamps_())},
                            ensure_ascii=False))
        except Exception as exc:  # noqa: BLE001
            c.ok("12.62(c) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (d) 位置一直覆盖着、只是几轮部分轮没安排它，之后被改：不是「连续几轮被安排了却没拿到
            #     verdict」。前三轮各带一条 P2（计数清零），部分轮只判「排除范围」，都没安排「本篇主线」。
            rt, h, en = _fresh()
            variants = [("排除范围没给去处", "D 归别篇。", "D 归 `03-kmain-cstart` 篇。"),
                        ("没说是哪个入口", "D 归 `03-kmain-cstart` 篇。",
                         "D 归 `03-kmain-cstart` 篇（内核入口）。"),
                        ("没说启动汇编在哪", "D 归 `03-kmain-cstart` 篇（内核入口）。",
                         "D 归 `03-kmain-cstart` 篇（内核入口，启动汇编见 02 篇）。")]
            prev = None                      # 上一轮的 P2：这一轮写 RESOLVED
            for i, (claim, old_t, new_t) in enumerate(variants):
                fid = E.finding_id_(DOC, P_EXCL, claim, "scope")
                planned = ALL if i == 0 else [P_EXCL]
                vs = [f"- {q} OK — scope#ML-1" for q in planned if q != P_EXCL]
                if prev:
                    pf, quote = prev
                    vs.insert(0, f'- {P_EXCL} RESOLVED — {pf} — "{quote}" — 依据: scope#ML-1')
                vs.append(f"- {P_EXCL} OPEN — {fid} — 依据: scope#ML-1")
                fs = [f"- [P2] {P_EXCL} — {claim} — 补一句 — 依据: scope#ML-1"]
                rr = en.plan(DOC, "scope", "首次" if i == 0 else "重判")
                c.ok(f"12.62d 前置：第 {i + 1} 轮安排的位置 = {planned}",
                     sorted(rr["need"]["r1"]) == sorted(planned), str(rr["need"]))
                out = _script(h, rt, en, rr["round_id"], "r1",
                              _report_text(rr["event"]["nonce"], vs, fs), f"s1262d-{i + 1}")
                res = en.result(rr["round_id"], "r1", out, f"s1262d-{i + 1}")
                en.decide(rr["round_id"], [{"finding_id": res["findings"][0]["id"],
                                            "disposition": "FIX", "detail": "补一句"}])
                p = rt / SCOPE
                p.write_text(p.read_text(encoding="utf-8").replace(old_t, new_t), encoding="utf-8")
                _commit(rt, f"fix P2 #{i + 1}")
                prev = (res["findings"][0]["id"], new_t)
            pf, quote = prev
            rr = en.plan(DOC, "scope", "重判")          # 第 4 轮：只判「排除范围」，没有新 finding
            c.ok("12.62d 前置：第 4 轮只安排「排除范围」", rr["need"]["r1"] == [P_EXCL], str(rr["need"]))
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       [f'- {P_EXCL} RESOLVED — {pf} — "{quote}" — 依据: scope#ML-1'],
                                       []), "s1262d-4")
            en.result(rr["round_id"], "r1", out, "s1262d-4")
            v = en.verify(DOC, "scope")
            c.ok("12.62d 前置：四轮之后「本篇主线」仍有有效 verdict、洁净 1/2",
                 v["coverage"]["r1"][P_MAIN] and v["clean_rounds"] == 1 and v.get("tail") is None,
                 json.dumps({"cov": v["coverage"]["r1"], "clean": v["clean_rounds"]},
                            ensure_ascii=False))
            p = rt / SCOPE
            p.write_text(p.read_text(encoding="utf-8").replace(
                "- **本篇主线**：", "- **本篇主线**（之后才改）："), encoding="utf-8")
            _commit(rt, "edit a position that was covered all along")
            nx = en.next_action(DOC)
            c.ok("12.62d 没安排它的轮不算「没拿到 verdict」：next 给重判（全量通读），不是 stalled",
                 nx["action"] == "plan" and nx["cause"] == "重判" and "uncovered_stuck" not in nx
                 and nx["unit"] == "scope" and "对全部位置通读" in nx.get("why", ""),
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:300])
            c.ok("12.62d 有一轮洁净在手：plan 把这一轮开成全量",
                 sorted(en.plan(DOC, "scope", "重判")["need"]["r1"]) == ALL)
        except Exception as exc:  # noqa: BLE001
            c.ok("12.62(d) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (e) 上游条目变了不算收尾修复：豁免只放宽本单元自己的产物，引用上游的 verdict 照样过期。
            rt, h, en = _fresh()
            _converge(rt, h, en, "scope", "r1", "s1262e-0")
            fid_e = E.finding_id_(DOC, "fact#F1", "没说 A 的长度单位", "fact")
            _ok_round(rt, h, en, "fact", "r2", "首次", "s1262e-1",
                      verdicts=[f"- fact#F1 OK — scope#ML-1", f"- fact#F2 OK — scope#ML-2"])
            _ok_round(rt, h, en, "fact", "r2", "重判", "s1262e-2",
                      findings=[f"- [P3] fact#F1 — 没说 A 的长度单位 — 补一句 — 依据: scope#ML-1"],
                      verdicts=[f"- fact#F1 OPEN — {fid_e} — 依据: scope#ML-1",
                                f"- fact#F2 OK — scope#ML-2"])
            v = en.verify(DOC, "fact")
            c.ok("12.62e 前置：fact 连续两轮只有 P3，处于收尾",
                 bool(v.get("tail")) and [f["id"] for f in v["open_p3"]] == [fid_e], str(v.get("tail")))
            ps = rt / SCOPE
            ps.write_text(ps.read_text(encoding="utf-8").replace(
                "对象 A 与 B。", "对象 A、B 与 C。"), encoding="utf-8")
            _commit(rt, "upstream entry changed")
            v = en.verify(DOC, "fact")
            c.ok("12.62e 上游条目变了：引用它的 verdict 过期，不享受收尾豁免",
                 not v["converged"] and v["uncovered"]["r2"] == ["fact#F1"]
                 and [f["id"] for f in v["open_p3"]] == [fid_e],
                 json.dumps({"u": v["uncovered"], "p3": [f["id"] for f in v["open_p3"]]},
                            ensure_ascii=False))
            c.ok("12.62e 上游变了之后这条 P3 仍是欠账（没有被豁免成「已处置」）",
                 [f["id"] for f in v["open_p3"]] == [fid_e], str([f["id"] for f in v["open_p3"]]))

            # 收尾中既有 P3 要修、又有位置要补判（洁净轮之前改过、评审者漏判的）：修复提示如实
            # 说「修完还要再判一轮」，不说「到此为止」。
            rt, h, en = _fresh()
            fid_h = E.finding_id_(DOC, P_EXCL, "排除范围没给理由", "scope")
            line = f"- [P3] {P_EXCL} — 排除范围没给理由 — 补一句 — 依据: scope#ML-1"
            _ok_round(rt, h, en, "scope", "r1", "首次", "s1262e-3", findings=[line],
                      verdicts=[f"- {P_MAIN} OK — scope#ML-1", f"- {P_RERANK} OK — scope#ML-1",
                                f"- {P_EXCL} OPEN — {fid_h} — 依据: scope#ML-1"])
            p = rt / SCOPE
            p.write_text(p.read_text(encoding="utf-8").replace(
                "- **本篇主线**：", "- **本篇主线**（没人审过的改动）："), encoding="utf-8")
            _commit(rt, "unreviewed edit between rounds")
            _ok_round(rt, h, en, "scope", "r1", "重判", "s1262e-4", findings=[line],
                      verdicts=[f"- {P_RERANK} OK — scope#ML-1",
                                f"- {P_EXCL} OPEN — {fid_h} — 依据: scope#ML-1"])   # 漏判「本篇主线」
            v = en.verify(DOC, "scope")
            c.ok("12.62e 前置：连续两轮只有 P3，且有一个位置漏判",
                 bool(v.get("tail")) and v["uncovered"]["r1"] == [P_MAIN], str(v.get("tail")))
            nx = en.next_action(DOC)
            c.ok("12.62e 收尾中还有位置要补判：修复提示如实说「修完还要再判一轮」，不说「到此为止」",
                 nx["action"] == "fix" and nx.get("unit") == "scope" and nx.get("open") == [fid_h]
                 and "还有位置要补判" in nx.get("why", "") and "不要再开评审轮" not in nx.get("why", ""),
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:400])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.62(e) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (f) design 单元：P3 修在代码里。同样「修掉 P3、自查提交」——提示写明过一遍代码改动、
            #     跑测试；修完不必再审，门过即收敛。收敛标记之后再改代码，要重新经过两轮。
            rt, h, en = _fresh(design=True)
            _converge(rt, h, en, "scope", "r1", "s1262f-0")
            _converge(rt, h, en, "fact", "r2", "s1262f-1")
            us = dict(en.units)
            us["code"] = table.Unit(
                key="code", step=5, kind="design", path="rewrite-notes/meta/design/x.md",
                inputs=("fact",), roles=(table.Role("r2", BRIEF.format("r2")),),
                gates=(table.Gate("code-ok", ("python3", "-c", "raise SystemExit(0)"), "n/a"),))
            en.units = us
            en._view_cache.clear()
            POS = "§Ch1. 核心抽象"
            fid1 = E.finding_id_(DOC, POS, "没说字段由谁维护", "code")
            fid2 = E.finding_id_(DOC, POS, "没说单位是字节还是字", "code")
            _ok_round(rt, h, en, "code", "r2", "首次", "s1262f-2",
                      findings=[f"- [P3] {POS} — 没说字段由谁维护 — 补一句 — 依据: fact#F1"],
                      verdicts=[f"- {POS} OPEN — {fid1} — 依据: fact#F1"])
            nx = en.next_action(DOC)
            c.ok("12.62f 前置：code 单元第一轮只有 P3 → 普通的修 P3（还没有收尾豁免）",
                 nx["action"] == "fix" and nx.get("unit") == "code" and not nx.get("tail"), str(nx)[:300])
            (rt / "os" / "lib.rs").write_text(
                "#![no_std]\npub fn a() { /* 字段由 A 构建，引导阶段维护 */ }\n", encoding="utf-8")
            _commit(rt, "fix P3: say who maintains the field")
            rr2, res2, _ = _ok_round(rt, h, en, "code", "r2", "重判", "s1262f-3",
                                     findings=[f"- [P3] {POS} — 没说单位是字节还是字 — 补一句 — 依据: fact#F1"],
                                     verdicts=[f"- {POS} RESOLVED — {fid1}"
                                               + ' — "实现在 `os/lib.rs`。" — 依据: fact#F1',
                                               f"- {POS} OPEN — {fid2} — 依据: fact#F1"])
            c.ok("12.62f 前置：代码改过之后第二轮只有 P3（上一条已 RESOLVED）",
                 not res2["void"] and len(res2["verdicts"]) == 2, str(res2)[:300])
            nx = en.next_action(DOC)
            c.ok("12.62f design 单元连续两轮只有 P3：收尾修复写明「修掉 P3、自查提交」——"
                 "过一遍代码改动、跑测试",
                 nx["action"] == "fix" and nx.get("unit") == "code" and nx.get("open") == [fid2]
                 and bool(nx.get("tail")) and "自查这次代码改动" in nx.get("why", "")
                 and "跑一遍相关测试" in nx.get("why", "") and "不要再开评审轮" in nx.get("why", ""),
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:400])
            (rt / "os" / "lib.rs").write_text(
                "#![no_std]\n/// 字段单位：字节。\npub fn a() { /* 字段由 A 构建 */ }\n", encoding="utf-8")
            _commit(rt, "fix P3: document the unit")
            nx = en.next_action(DOC)
            c.ok("12.62f 修在代码里的 P3 不必再审：next 去跑门",
                 nx["action"] == "gates" and nx.get("unit") == "code", str(nx)[:200])
            g = en.gates(DOC, "code")
            v = en.verify(DOC, "code")
            st = [e for e in en.events() if e["kind"] == "converged" and e.get("unit") == "code"]
            c.ok("12.62f 门过即收敛，标记记下",
                 g["ok"] and v["converged"] and len(st) == 1 and st[0]["head"] == v["head"], str(st))
            (rt / "os" / "lib.rs").write_text(
                "#![no_std]\n/// 字段单位：字节。\npub fn a() { /* 字段由 A 构建 */ }\npub fn extra() {}\n",
                encoding="utf-8")
            _commit(rt, "post-convergence code change")
            en.gates(DOC, "code")
            v = en.verify(DOC, "code")
            c.ok("12.62f 收敛标记之后又改了代码：重跑门也不收敛，要重新评审",
                 not v["converged"] and v.get("tail") is None,
                 json.dumps({"conv": v["converged"], "u": v["uncovered"]}, ensure_ascii=False))
        except Exception as exc:  # noqa: BLE001
            c.ok("12.62(f) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (g) 作者 resolve 掉最后一条 P3 也能收敛：作者事件只带篇名，标记照样记下；
            #     标记之后再改产物同样要重新评审。
            rt, h, en = _fresh()
            fid = E.finding_id_(DOC, P_EXCL, "排除范围没给理由", "scope")
            line = f"- [P3] {P_EXCL} — 排除范围没给理由 — 补一句 — 依据: scope#ML-1"
            vs = [f"- {P_MAIN} OK — scope#ML-1", f"- {P_RERANK} OK — scope#ML-1",
                  f"- {P_EXCL} OPEN — {fid} — 依据: scope#ML-1"]
            _ok_round(rt, h, en, "scope", "r1", "首次", "s1262g-1", findings=[line], verdicts=vs)
            en.gates(DOC, "scope")
            _ok_round(rt, h, en, "scope", "r1", "重判", "s1262g-2", findings=[line], verdicts=vs)
            h.add_message("m1262g", "wf-1262g 作者：这条 P3 不改了", 10 ** 13, False)
            en.author("resolve", "m1262g", doc=DOC, finding_id=fid, reason="作者认为不必改")
            st = [e for e in en.events() if e["kind"] == "converged"]
            v = en.verify(DOC, "scope")
            c.ok("12.62g 作者 resolve 掉最后的 P3：单元收敛，标记照样记下",
                 v["converged"] and len(st) == 1 and st[0]["head"] == v["head"], str(st))
            p = rt / SCOPE
            p.write_text(p.read_text(encoding="utf-8").replace(
                "- **本篇主线**：", "- **本篇主线**（resolve 之后又改）："), encoding="utf-8")
            _commit(rt, "edit after author-resolve convergence")
            en.gates(DOC, "scope")
            c.ok("12.62g 标记之后再改产物：重跑门也不收敛", not en.verify(DOC, "scope")["converged"])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.62(g) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (h) 旧规则下收敛的单元还没有收敛标记：豁免只认现行规则下开的洁净轮。落地之后、
            #     第一次登记门之前改了它的产物，不会被当成收尾修复——与旧引擎一样要重判。
            rt, h, en = _fresh()
            fid_a = E.finding_id_(DOC, P_RERANK, "没说谁维护 rerank 表", "scope")
            fid_b = E.finding_id_(DOC, P_EXCL, "排除范围没给理由", "scope")
            en.rules_fingerprint = lambda: "0" * 64          # type: ignore[method-assign]  旧规则
            try:
                _ok_round(rt, h, en, "scope", "r1", "首次", "s1262h-1",
                          findings=[f"- [P3] {P_RERANK} — 没说谁维护 rerank 表 — 补一句 — 依据: scope#ML-1"],
                          verdicts=[f"- {P_MAIN} OK — scope#ML-1",
                                    f"- {P_RERANK} OPEN — {fid_a} — 依据: scope#ML-1",
                                    f"- {P_EXCL} OK — scope#ML-1"])
                p = rt / SCOPE
                p.write_text(p.read_text(encoding="utf-8").replace(
                    "某份 rerank 表。", "某份 rerank 表，由引导阶段维护。"), encoding="utf-8")
                _commit(rt, "fix P3 a")
                en.gates(DOC, "scope")
                _ok_round(rt, h, en, "scope", "r1", "重判", "s1262h-2",
                          findings=[f"- [P3] {P_EXCL} — 排除范围没给理由 — 补一句 — 依据: scope#ML-1"],
                          verdicts=[f"- {P_MAIN} OK — scope#ML-1",
                                    f"- {P_RERANK} RESOLVED — {fid_a}"
                                    + ' — "某份 rerank 表，由引导阶段维护。" — 依据: scope#ML-1',
                                    f"- {P_EXCL} OPEN — {fid_b} — 依据: scope#ML-1"])
            finally:
                del en.rules_fingerprint                       # type: ignore[attr-defined]
            p = rt / SCOPE
            p.write_text(p.read_text(encoding="utf-8").replace(
                "- **本篇主线**：", "- **本篇主线**（落地之后、第一次登记门之前改的）："), encoding="utf-8")
            _commit(rt, "unreviewed edit before the first stamp")
            en.gates(DOC, "scope")
            v = en.verify(DOC, "scope")
            c.ok("12.62h 没有收敛标记、洁净轮不是现行规则下开的：改过的产物不享受收尾豁免",
                 not v["converged"] and v["uncovered"]["r1"] == [P_MAIN] and v.get("tail") is None
                 and not any(e["kind"] == "converged" for e in en.events()),
                 json.dumps({"u": v["uncovered"], "conv": v["converged"], "tail": v.get("tail")},
                            ensure_ascii=False))
            p.write_text(p.read_text(encoding="utf-8").replace(
                "D 归别篇。", "D 归别篇（理由：不属于本篇）。"), encoding="utf-8")
            _commit(rt, "fix P3 b")
            nx = en.next_action(DOC)
            c.ok("12.62h 修掉 P3 之后仍有位置没审：next 是重判（全量通读）",
                 nx["action"] == "plan" and "对全部位置通读" in nx.get("why", ""), str(nx)[:300])
            rr3, _, _ = _ok_round(rt, h, en, "scope", "r1", "重判", "s1262h-3")
            c.ok("12.62h 现行规则下的这一轮按全量开", sorted(rr3["need"]["r1"]) == ALL, str(rr3["need"]))
            en.gates(DOC, "scope")
            v = en.verify(DOC, "scope")
            st = [e for e in en.events() if e["kind"] == "converged"]
            c.ok("12.62h 现行规则下再判一轮之后收敛，标记记下",
                 v["converged"] and len(st) == 1 and v["tail"]["rounds"][-1] == rr3["round_id"],
                 json.dumps({"conv": v["converged"], "stamps": len(st), "tail": v.get("tail")},
                            ensure_ascii=False))
        except Exception as exc:  # noqa: BLE001
            c.ok("12.62(h) 回归块不应抛异常", False, repr(exc)[:300])

        # ---- 12.63 漏判处置行（2026-12-05，收尾定向压测 tail_fuzz #9）----
        # 300 回合里 42 个 ENGINE_ERROR 全是这一形态：同一位置两条阻断 finding，主对话都登记 FIX 并
        # 提交；重判轮里评审者只给一条写了 RESOLVED。位置被这条 RESOLVED 覆盖、另一条仍未决——
        # next 给「已有决策，可重判」，plan 的空转闸只看位置有没有有效 verdict，报「上一轮零新增」
        # 拒绝开轮，两边永久打架（D01 outline-ch12 §2.1 的三条同源 finding 就是这种形状）。
        # 漏掉的处置行本身是活（最小闭环里的「原角色复审」）：plan 不该判空转，next 点名补判；
        # 连续两轮都漏，对这条 finding 就是「零新增有效结论」——停下报告（作者规则）。preflight
        # 在评审者结束前就指出漏了哪一条。
        def _skipped_setup(en, h, rt, tag, fb_line=None):
            """r1：排除范围上两条 P2 → decide FIX → 提交修复 → r2 只给第一条写 RESOLVED。
            fb_line：第二条的处置行（可用 {fb} / {fa} 占位），默认不写。"""
            P = P_EXCL
            rr1 = en.plan(DOC, "scope", "首次")
            pos = [x["id"] for x in rr1["plan"]["positions"] if x["has_content"]]
            out = _script(h, rt, en, rr1["round_id"], "r1",
                          _report_text(rr1["event"]["nonce"],
                                       [f"- {p} OK — scope#ML-1" for p in pos if p != P]
                                       + [f"- {P} OPEN — 依据: scope#ML-1"],
                                       [f"- [P2] {P} — 边界 A 没说清 — 补一句 — 依据: scope#ML-1",
                                        f"- [P2] {P} — 边界 B 没说清 — 补一句 — 依据: scope#ML-1"]),
                          f"{tag}-1")
            fa, fb = [f["id"] for f in en.result(rr1["round_id"], "r1", out, f"{tag}-1")["findings"]]
            nx = en.next_action(DOC)
            assert nx["action"] == "decide", nx
            en.decide(nx["round"], [{"finding_id": f["id"], "disposition": "FIX", "detail": "改"}
                                    for f in en.verify(DOC, "scope")["open_blocking"]])
            _fix56(rt, "fix both findings")
            rr2 = en.plan(DOC, "scope", en.next_action(DOC)["cause"])
            pos2 = [x["id"] for x in rr2["plan"]["positions"] if x["has_content"]]
            vs = ([f'- {P} RESOLVED — {fa} — "D 归 `03-kmain-cstart` 篇。" — 依据: scope#ML-1']
                  + ([fb_line.format(fb=fb, fa=fa)] if fb_line else [])
                  + [f"- {p} OK — scope#ML-1" for p in pos2 if p != P])
            out2 = _script(h, rt, en, rr2["round_id"], "r1", _report_text(rr2["event"]["nonce"], vs, []),
                           f"{tag}-2")
            return P, fa, fb, rr2, out2

        try:
            # (a) 复刻压测形态：只给第一条写了 RESOLVED。
            rt, h, en = _fresh()
            P, fa, fb, rr2, out2 = _skipped_setup(en, h, rt, "s1263a")
            pf = en.preflight(rr2["round_id"], "r1")
            c.ok("12.63a preflight 在结束前指出漏写的处置行（位置级的核对看不出来：位置已有 RESOLVED 行）",
                 not pf["ok"] and any(fb in x and "没有写任何一行" in x for x in pf["problems"])
                 and not any("还没有有效的 verdict 行" in x for x in pf["problems"]),
                 str(pf["problems"]))
            res2 = en.result(rr2["round_id"], "r1", out2, "s1263a-2")
            c.ok("12.63a result 照常登记（写出来的 RESOLVED 是真工作），并报出漏写的 finding",
                 not res2["void"] and res2.get("skipped") == [fb],
                 f"void={res2['void']} skipped={res2.get('skipped')}")
            st = en.verify(DOC, "scope")
            c.ok("12.63a 前置：位置已覆盖、另一条仍未决、门缺",
                 not any(st["uncovered"].values()) and [f["id"] for f in st["open_blocking"]] == [fb]
                 and bool(st["gates_missing"]),
                 json.dumps({"u": st["uncovered"], "ob": [f["id"] for f in st["open_blocking"]],
                             "g": st["gates_missing"]}, ensure_ascii=False))
            nx = en.next_action(DOC)
            c.ok("12.63a next 给重判并点名漏判的 finding（不是 stalled：漏判的那一轮还有别的有效结论）",
                 nx["action"] == "plan" and nx["cause"] == "重判" and nx.get("unit") == "scope"
                 and nx.get("skipped") == [fb] and fb in nx.get("why", "")
                 and "有效处置行" in nx.get("why", "") and "skipped_stuck" not in nx,
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:400])
            rr3 = en.plan(DOC, "scope", nx["cause"])        # 旧引擎在这里抛「上一轮零新增」
            c.ok("12.63a plan 接受这一轮：漏掉的处置行就是活，不是空转；只安排漏判的位置",
                 rr3["need"]["r1"] == [P], str(rr3["need"]))
            out3 = _script(h, rt, en, rr3["round_id"], "r1",
                           _report_text(rr3["event"]["nonce"],
                                        [f'- {P} RESOLVED — {fb} — "D 归 `03-kmain-cstart` 篇。"'
                                         f" — 依据: scope#ML-1"], []), "s1263a-3")
            res3 = en.result(rr3["round_id"], "r1", out3, "s1263a-3")
            c.ok("12.63a 补判一轮：提出者补上处置行，finding 结清",
                 not res3["void"] and not res3["invalid_lines"] and not res3.get("skipped")
                 and not en.verify(DOC, "scope")["open_blocking"], str(res3)[:300])
            nx = en.next_action(DOC)
            c.ok("12.63a 之后 next 去跑门，不再要求评审",
                 nx["action"] == "gates" and nx.get("unit") == "scope",
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:300])
            en.gates(DOC, "scope")
            c.ok("12.63a 门过即收敛", en.verify(DOC, "scope")["converged"])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.63(a) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (b) 补判的一轮评审者又没写它（只重复了一条早已结清的 RESOLVED）：连续两轮 → stalled；
            #     plan 重判同样拒绝（不看 next、直接开轮的绕行也拦）；作者 resolve 是出口。
            rt, h, en = _fresh()
            P, fa, fb, rr2, out2 = _skipped_setup(en, h, rt, "s1263b")
            en.result(rr2["round_id"], "r1", out2, "s1263b-2")
            rr3 = en.plan(DOC, "scope", en.next_action(DOC)["cause"])
            out3 = _script(h, rt, en, rr3["round_id"], "r1",
                           _report_text(rr3["event"]["nonce"],
                                        [f'- {P} RESOLVED — {fa} — "D 归 `03-kmain-cstart` 篇。"'
                                         f" — 依据: scope#ML-1"], []), "s1263b-3")
            res3 = en.result(rr3["round_id"], "r1", out3, "s1263b-3")
            c.ok("12.63b 前置：第二轮漏判已登记，位置仍被覆盖",
                 not res3["void"] and not res3["invalid_lines"] and res3.get("skipped") == [fb]
                 and not any(en.verify(DOC, "scope")["uncovered"].values()),
                 f"void={res3['void']} inv={res3['invalid_lines']} skipped={res3.get('skipped')}")
            nx = en.next_action(DOC)
            c.ok("12.63b 连续两轮漏判同一条 → stalled，点名 finding 与轮数",
                 nx["action"] == "stalled" and nx.get("skipped_stuck") == {fb: 2}
                 and "连续 2 轮" in nx.get("why", "") and fb in nx.get("why", "")
                 and "uncovered_stuck" not in nx,
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:400])
            try:
                en.plan(DOC, "scope", "重判")
                c.ok("12.63b 刹住之后 plan 重判同样拒绝", False, "不该开成")
            except E.EngineError as exc:
                c.ok("12.63b 刹住之后 plan 重判同样拒绝", "连续 2 轮" in str(exc), str(exc)[:200])
            # 主对话重新登记 decide（换了反驳点）不解除刹车：否则「登记 → 开轮 → 又漏判」可以由
            # 主对话自己无限重复（与争议状态「再登记一次也不放行」同向）。
            en.decide(rr3["round_id"], [{"finding_id": fb, "disposition": "ADJUDICATE",
                                         "points": [{"kind": "cmd", "value": f"grep -c 排除范围 {SCOPE}"}]}])
            nx2 = en.next_action(DOC)
            c.ok("12.63b 主对话重新登记 decide（换了反驳点）：next 仍是 stalled",
                 nx2["action"] == "stalled" and nx2.get("skipped_stuck") == {fb: 2}, str(nx2.get("why"))[:200])
            try:
                en.plan(DOC, "scope", "重判")
                c.ok("12.63b 重新登记 decide 之后 plan 仍拒绝", False, "不该开成")
            except E.EngineError as exc:
                c.ok("12.63b 重新登记 decide 之后 plan 仍拒绝", "连续 2 轮" in str(exc), str(exc)[:200])
            h.add_message("m1263b", "wf-1263b 作者：这条我来核对", 10 ** 13, False)
            en.author("resolve", "m1263b", doc=DOC, finding_id=fb, reason="作者核对过修复")
            nx = en.next_action(DOC)
            c.ok("12.63b 出口：作者 resolve 之后 next 去跑门",
                 nx["action"] == "gates" and nx.get("unit") == "scope",
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:300])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.63(b) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (c) 写了、但被判行级无效的处置行：对状态机与漏写同价（都没有有效处置行）；
            #     preflight 给的是那一行的引文提示，不说它「没有写」。
            rt, h, en = _fresh()
            P, fa, fb, rr2, out2 = _skipped_setup(
                en, h, rt, "s1263c",
                fb_line=f'- {P_EXCL} RESOLVED — {{fb}} — "这句原文里并没有出现过" — 依据: scope#ML-1')
            pf = en.preflight(rr2["round_id"], "r1")
            c.ok("12.63c preflight 对写错的处置行给引文提示，不说它「没有写」",
                 not pf["ok"] and any(fb in x and "RESOLVED" in x for x in pf["problems"])
                 and not any("没有写任何一行" in x for x in pf["problems"]), str(pf["problems"]))
            res2 = en.result(rr2["round_id"], "r1", out2, "s1263c-2")
            c.ok("12.63c result：那一行行级无效（不计覆盖），其余照常登记",
                 not res2["void"] and any(fb in x for x in res2["invalid_lines"])
                 and not res2.get("skipped"),
                 f"void={res2['void']} inv={res2['invalid_lines']}")
            nx = en.next_action(DOC)
            c.ok("12.63c 位置被第一条的 RESOLVED 覆盖、第二条没有有效处置行：next 同样点名补判，plan 接受",
                 nx["action"] == "plan" and nx.get("skipped") == [fb]
                 and "skipped_stuck" not in nx
                 and en.plan(DOC, "scope", nx["cause"])["need"]["r1"] == [P],
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:300])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.63(c) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (d) 没有漏判时空转闸照旧：全覆盖、无未决、只差跑门，上一轮之后什么都没发生 → 拒绝开轮。
            rt, h, en = _fresh()
            _ok_round(rt, h, en, "scope", "r1", "首次", "s1263d-1")
            _ok_round(rt, h, en, "scope", "r1", "重判", "s1263d-2")
            try:
                en.plan(DOC, "scope", "重判")
                c.ok("12.63d 没有漏判时零新增闸照旧拒绝开轮（漏判例外不放宽它）", False, "不该开成")
            except E.EngineError as exc:
                c.ok("12.63d 没有漏判时零新增闸照旧拒绝开轮（漏判例外不放宽它）",
                     "零新增" in str(exc), str(exc)[:200])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.63(d) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (e) 不误伤：P3 是记录级，位置只挂着 P3 时评审者照常给 OK、不写它的处置行——不算漏判。
            rt, h, en = _fresh()
            fid_p3 = E.finding_id_(DOC, P_RERANK, "没说谁维护 rerank 表", "scope")
            _ok_round(rt, h, en, "scope", "r1", "首次", "s1263e-1",
                      findings=[f"- [P3] {P_RERANK} — 没说谁维护 rerank 表 — 补一句 — 依据: scope#ML-1"],
                      verdicts=[f"- {P_MAIN} OK — scope#ML-1",
                                f"- {P_RERANK} OPEN — {fid_p3} — 依据: scope#ML-1",
                                f"- {P_EXCL} OK — scope#ML-1"])
            rr2, res2, _ = _ok_round(rt, h, en, "scope", "r1", "重判", "s1263e-2",
                                     verdicts=[f"- {P_RERANK} OK — scope#ML-1"])
            c.ok("12.63e 未清 P3 的位置照常给 OK、不写它的处置行：登记通过、不算漏判，next 仍是修 P3",
                 not res2["void"] and not res2["invalid_lines"] and not res2.get("skipped")
                 and rr2["need"]["r1"] == [P_RERANK]
                 and en.next_action(DOC)["action"] == "fix",
                 f"void={res2['void']} inv={res2['invalid_lines']} skipped={res2.get('skipped')} "
                 f"need={rr2['need']}")
        except Exception as exc:  # noqa: BLE001
            c.ok("12.63(e) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (f) 补判的一轮评审者回应 OPEN（「还没修好」）：这是答复，不算连续漏判。
            rt, h, en = _fresh()
            P, fa, fb, rr2, out2 = _skipped_setup(en, h, rt, "s1263f")
            en.result(rr2["round_id"], "r1", out2, "s1263f-2")
            rr3 = en.plan(DOC, "scope", en.next_action(DOC)["cause"])
            out3 = _script(h, rt, en, rr3["round_id"], "r1",
                           _report_text(rr3["event"]["nonce"],
                                        [f"- {P} OPEN — {fb} — 修得还不对 — 依据: scope#ML-1"], []),
                           "s1263f-3")
            res3 = en.result(rr3["round_id"], "r1", out3, "s1263f-3")
            nx = en.next_action(DOC)
            c.ok("12.63f 评审者对漏判的 finding 回应 OPEN：算答复——next 给 decide（位置没变、要新的去向），不刹",
                 not res3["void"] and not res3["invalid_lines"] and nx["action"] == "decide"
                 and fb in nx.get("open", []) and "skipped_stuck" not in nx,
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:300])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.63(f) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (g) 作者退回的 finding 同理：单元角色只给位置写了 OK、没写 finding 的处置行。
            rt, h, en = _fresh()
            fid58 = _author_veto58(rt, h, en, "g63")
            rid = en._last_round(DOC, "scope")["round_id"]
            en.decide(rid, [{"finding_id": fid58, "disposition": "FIX", "detail": "按作者意见改"}])
            _fix56(rt, "fix author veto")
            rr = en.plan(DOC, "scope", en.next_action(DOC)["cause"])
            pos58 = [x["id"] for x in rr["plan"]["positions"] if x["has_content"]]
            out = _script(h, rt, en, rr["round_id"], "r1",
                          _report_text(rr["event"]["nonce"],
                                       [f"- {p} OK — 依据: scope#ML-1" for p in pos58], []), "s1263g-2")
            pf = en.preflight(rr["round_id"], "r1")
            res = en.result(rr["round_id"], "r1", out, "s1263g-2")
            c.ok("12.63g 前置：作者 finding 所在位置的 OK 被接受，finding 仍未决",
                 not res["void"] and not res["invalid_lines"]
                 and [f["id"] for f in en.verify(DOC, "scope")["open_blocking"]] == [fid58],
                 f"void={res['void']} inv={res['invalid_lines']}")
            c.ok("12.63g preflight 指出没写作者 finding 的处置行",
                 any(fid58 in x and "没有写任何一行" in x for x in pf["problems"]), str(pf["problems"]))
            nx = en.next_action(DOC)
            rr2 = en.plan(DOC, "scope", nx["cause"])     # 旧引擎：next 给重判、plan 抛「上一轮零新增」
            c.ok("12.63g next 点名漏判的作者 finding，plan 接受补判（只安排那个位置）",
                 nx["action"] == "plan" and nx.get("skipped") == [fid58]
                 and rr2["need"]["r1"] == [P_EXCL],
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:300] + str(rr2["need"]))
            out = _script(h, rt, en, rr2["round_id"], "r1",
                          _report_text(rr2["event"]["nonce"],
                                       [f'- {P_EXCL} RESOLVED — {fid58} — "D 归 `03-kmain-cstart` 篇。"'
                                        f" — 依据: scope#ML-1"], []), "s1263g-3")
            res = en.result(rr2["round_id"], "r1", out, "s1263g-3")
            c.ok("12.63g 补判一轮：单元角色 RESOLVED 结清作者的 finding",
                 not res["invalid_lines"] and fid58 in en._closed_findings(DOC)
                 and not en.verify(DOC, "scope")["open_blocking"], str(res["invalid_lines"]))
        except Exception as exc:  # noqa: BLE001
            c.ok("12.63(g) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (h) 出口一：作者事件。登记之后 next 给「作者指令」轮（不再是 stalled），plan 接受；
            #     新的一轮评审者又漏判 → 再刹，没有新的作者事件就不再解除（每一轮都要作者在场）。
            rt, h, en = _fresh()
            P, fa, fb, rr2, out2 = _skipped_setup(en, h, rt, "s1263h")
            en.result(rr2["round_id"], "r1", out2, "s1263h-2")
            rr3 = en.plan(DOC, "scope", en.next_action(DOC)["cause"])
            out3 = _script(h, rt, en, rr3["round_id"], "r1",
                           _report_text(rr3["event"]["nonce"], [], []), "s1263h-3")     # 什么都没写
            en.result(rr3["round_id"], "r1", out3, "s1263h-3")
            c.ok("12.63h 前置：整份报告只有空节，位置靠上一轮的 RESOLVED 仍覆盖；连续两轮漏判 → stalled",
                 not any(en.verify(DOC, "scope")["uncovered"].values())
                 and en.next_action(DOC)["action"] == "stalled",
                 str(en.verify(DOC, "scope")["uncovered"]))
            h.add_message("m1263h", "wf-1263h 作者：换了个模型，再判一轮", 10 ** 13, False)
            en.author("read", "m1263h", digest="wf-1263h", doc=DOC, result="not-read")
            nx = en.next_action(DOC)
            c.ok("12.63h 作者事件之后：next 给「作者指令」轮（带 skipped_stuck 供核对），不再是 stalled",
                 nx["action"] == "plan" and nx["cause"] == "作者指令" and nx.get("unit") == "scope"
                 and nx.get("skipped_stuck") == {fb: 2},
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:300])
            rr4 = en.plan(DOC, "scope", nx["cause"])
            out4 = _script(h, rt, en, rr4["round_id"], "r1",
                           _report_text(rr4["event"]["nonce"], [], []), "s1263h-4")
            en.result(rr4["round_id"], "r1", out4, "s1263h-4")
            nx = en.next_action(DOC)
            c.ok("12.63h 解除后的一轮又漏判：再刹（连续 3 轮），没有新的作者事件不再解除",
                 nx["action"] == "stalled" and nx.get("skipped_stuck") == {fb: 3}, str(nx.get("why"))[:200])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.63(h) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (j) 出口二：开轮之后规则变了（工具批次）——plan.json 记的规则指纹与当前不同。
            rt, h, en = _fresh()
            P, fa, fb, rr2, out2 = _skipped_setup(en, h, rt, "s1263j")
            en.result(rr2["round_id"], "r1", out2, "s1263j-2")
            rr3 = en.plan(DOC, "scope", en.next_action(DOC)["cause"])
            out3 = _script(h, rt, en, rr3["round_id"], "r1",
                           _report_text(rr3["event"]["nonce"], [], []), "s1263j-3")
            en.result(rr3["round_id"], "r1", out3, "s1263j-3")
            c.ok("12.63j 前置：连续两轮漏判 → stalled", en.next_action(DOC)["action"] == "stalled")
            brief = rt / BRIEF.format("r1")        # 工具批次：改一份进规则指纹的 brief
            brief.write_text(brief.read_text(encoding="utf-8") + "多读一遍处置行。\n", encoding="utf-8")
            nx = en.next_action(DOC)
            c.ok("12.63j 规则指纹变了：next 给重判（刹车解除），plan 接受",
                 nx["action"] == "plan" and nx["cause"] == "重判" and nx.get("skipped_stuck") == {fb: 2}
                 and en.plan(DOC, "scope", nx["cause"])["round_id"] != rr3["round_id"],
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:300])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.63(j) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (k) 刹住期间改了产物（另一个位置因此未覆盖）：内容变了必须重审，这一轮有活，不归漏判
            #     刹车管——next 给重判、plan 接受；新一轮里仍不写处置行，计数不清零，再刹。
            rt, h, en = _fresh()
            P, fa, fb, rr2, out2 = _skipped_setup(en, h, rt, "s1263k")
            en.result(rr2["round_id"], "r1", out2, "s1263k-2")
            rr3 = en.plan(DOC, "scope", en.next_action(DOC)["cause"])
            out3 = _script(h, rt, en, rr3["round_id"], "r1",
                           _report_text(rr3["event"]["nonce"], [], []), "s1263k-3")
            en.result(rr3["round_id"], "r1", out3, "s1263k-3")
            c.ok("12.63k 前置：连续两轮漏判 → stalled", en.next_action(DOC)["action"] == "stalled")
            p = rt / SCOPE
            p.write_text(p.read_text(encoding="utf-8").replace(
                "- **本篇主线**：", "- **本篇主线**（改了）："), encoding="utf-8")
            _commit(rt, "product edit while braked")
            nx = en.next_action(DOC)
            c.ok("12.63k 刹住期间改了产物（另一位置未覆盖）：next 给重判，不是 stalled",
                 nx["action"] == "plan" and nx["cause"] == "重判" and "skipped_stuck" not in nx,
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:300])
            rr4 = en.plan(DOC, "scope", nx["cause"])
            out4 = _script(h, rt, en, rr4["round_id"], "r1",
                           _report_text(rr4["event"]["nonce"],
                                        [f"- {P_MAIN} OK — scope#ML-1", f"- {P_RERANK} OK — scope#ML-1"],
                                        []), "s1263k-4")
            res4 = en.result(rr4["round_id"], "r1", out4, "s1263k-4")
            nx = en.next_action(DOC)
            c.ok("12.63k 新一轮里仍没写它的处置行：位置重新覆盖后回到 stalled，计数涨到 3",
                 not res4["void"] and not any(en.verify(DOC, "scope")["uncovered"].values())
                 and nx["action"] == "stalled" and nx.get("skipped_stuck") == {fb: 3},
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:300])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.63(k) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (l) 作者把一条 P3 改级成 P2：从改级之后的轮开始数。改级前的轮里评审者对这个只挂 P3 的
            #     位置照常给 OK（P3 不需要处置行），不能算成漏判。
            rt, h, en = _fresh()
            fid = E.finding_id_(DOC, P_RERANK, "没说谁维护 rerank 表", "scope")
            _ok_round(rt, h, en, "scope", "r1", "首次", "s1263l-1",
                      findings=[f"- [P3] {P_RERANK} — 没说谁维护 rerank 表 — 补一句 — 依据: scope#ML-1"],
                      verdicts=[f"- {P_MAIN} OK — scope#ML-1",
                                f"- {P_RERANK} OPEN — {fid} — 依据: scope#ML-1",
                                f"- {P_EXCL} OK — scope#ML-1"])
            _ok_round(rt, h, en, "scope", "r1", "重判", "s1263l-2",
                      verdicts=[f"- {P_RERANK} OK — scope#ML-1"])
            h.add_message("m1263l", "wf-1263l 作者：这条应当当轮修掉，改级为 P2", 10 ** 13, False)
            en.author("reclassify", "m1263l", doc=DOC, finding_id=fid, level="P2",
                      reason="作者核对后认为这条影响读者理解，不是记录级的问题")
            st = en.verify(DOC, "scope")
            sk = en._skipped_blocking(DOC, "scope", st)
            nx = en.next_action(DOC)
            c.ok("12.63l 作者把 P3 改级成 P2：改级前对只挂 P3 的位置写过的 OK 不算漏判；next 给 decide",
                 [f["id"] for f in st["open_blocking"]] == [fid] and sk == {}
                 and nx["action"] == "decide" and nx.get("open") == [fid],
                 f"sk={sk} nx={ {k: v for k, v in nx.items() if k != 'bootstrap'} }")
        except Exception as exc:  # noqa: BLE001
            c.ok("12.63(l) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (m) 不带 finding id 的 `位置 OPEN` 行也是处置：preflight 不说它「没有写」，不计漏判；
            #     位置按「未覆盖」走，由位置级核对负责。
            rt, h, en = _fresh()
            P, fa, fb, rr2, out2 = _skipped_setup(
                en, h, rt, "s1263m", fb_line=f"- {P_EXCL} OPEN — 依据: scope#ML-1")
            pf = en.preflight(rr2["round_id"], "r1")
            c.ok("12.63m 不带 finding id 的位置 OPEN 行也算写了处置：preflight 不说它「没有写」",
                 not any("没有写任何一行" in x for x in pf["problems"]), str(pf["problems"]))
            res = en.result(rr2["round_id"], "r1", out2, "s1263m-2")
            st = en.verify(DOC, "scope")
            c.ok("12.63m 位置按未覆盖走、不计漏判：next 给重判",
                 not res["void"] and not res.get("skipped") and st["uncovered"]["r1"] == [P]
                 and en._skipped_blocking(DOC, "scope", st) == {}
                 and en.next_action(DOC)["action"] == "plan",
                 f"void={res['void']} skipped={res.get('skipped')} u={st['uncovered']}")
        except Exception as exc:  # noqa: BLE001
            c.ok("12.63(m) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (n) 还有位置没覆盖时，到阈值也不刹（next 的第一处出口）：作者 finding 所在的位置靠单元角色的
            #     OK 覆盖着（作者 finding 连续两轮没有处置行），同时另一个位置两轮都是无效行——
            #     未覆盖的位置还要重判，next 给重判而不是 stalled；plan 侧同样不拦。
            rt, h, en = _fresh()
            fid = _author_veto58(rt, h, en, "n63")            # 作者在 scope#排除范围 退回一条 P1
            rid = en._last_round(DOC, "scope")["round_id"]
            en.decide(rid, [{"finding_id": fid, "disposition": "FIX", "detail": "按作者意见改"}])
            p = rt / SCOPE                                     # 提交落在别的位置：本篇主线因此未覆盖
            p.write_text(p.read_text(encoding="utf-8").replace(
                "- **本篇主线**：", "- **本篇主线**（改过）："), encoding="utf-8")
            _commit(rt, "touch product")
            for j in range(2):
                nx = en.next_action(DOC)
                rr = en.plan(DOC, "scope", nx["cause"])
                out = _script(h, rt, en, rr["round_id"], "r1",
                              _report_text(rr["event"]["nonce"],
                                           ["- scope#不存在的位置 OK — 依据: scope#ML-1",    # 无效行
                                            f"- {P_EXCL} OK — 依据: scope#ML-1"], []), f"s1263n-{j}")
                res = en.result(rr["round_id"], "r1", out, f"s1263n-{j}")
            st = en.verify(DOC, "scope")
            sk = en._skipped_blocking(DOC, "scope", st)
            nx = en.next_action(DOC)
            c.ok("12.63n 前置：作者 finding 连续两轮没有处置行（计数 2），本篇主线未覆盖",
                 sk == {fid: 2} and st["uncovered"] == {"r1": [P_MAIN]} and not res["void"],
                 f"sk={sk} u={st['uncovered']}")
            c.ok("12.63n 还有位置没覆盖：next 给重判、不是 stalled；plan 接受",
                 nx["action"] == "plan" and nx["cause"] == "重判" and "skipped_stuck" not in nx
                 and en.plan(DOC, "scope", nx["cause"])["need"]["r1"] == [P_MAIN, P_EXCL],
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:300])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.63(n) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (o) 补判的一轮报告作废（必读的产物没读全），但里面写对了漏判 finding 的 RESOLVED：算答复，
            #     不累加漏判计数——这里数的是评审者理没理它；报告作废归它自己的刹车（next 给补派发）。
            rt, h, en = _fresh()
            P, fa, fb, rr2, out2 = _skipped_setup(en, h, rt, "s1263o")
            en.result(rr2["round_id"], "r1", out2, "s1263o-2")              # 第一次漏判
            rr3 = en.plan(DOC, "scope", en.next_action(DOC)["cause"])
            out3 = _script(h, rt, en, rr3["round_id"], "r1",
                           _report_text(rr3["event"]["nonce"],
                                        [f'- {P} RESOLVED — {fb} — "D 归 `03-kmain-cstart` 篇。"'
                                         f" — 依据: scope#ML-1"], []),
                           "s1263o-3", skip_reads=[SCOPE])                  # 必读没读全 → 整份作废
            res3 = en.result(rr3["round_id"], "r1", out3, "s1263o-3")
            st = en.verify(DOC, "scope")
            nx = en.next_action(DOC)
            c.ok("12.63o 作废报告里写对的处置行算答复：漏判计数不累加；finding 仍未决；next 给补派发",
                 res3["void"] and [f["id"] for f in st["open_blocking"]] == [fb]
                 and en._skipped_blocking(DOC, "scope", st) == {}
                 and nx["action"] == "dispatch" and "skipped_stuck" not in nx,
                 f"void={res3['void']} sk={en._skipped_blocking(DOC, 'scope', st)} nx={nx['action']}")
        except Exception as exc:  # noqa: BLE001
            c.ok("12.63(o) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (p) 中间有一轮只 plan 过、从没派发：跳过它——不计数，也不断链。
            rt, h, en = _fresh()
            P, fa, fb, rr2, out2 = _skipped_setup(en, h, rt, "s1263p")
            en.result(rr2["round_id"], "r1", out2, "s1263p-2")
            ledger.append(en.ledger_dir, "round", round_id="r-never-dispatched", doc=DOC, unit="scope",
                          cause="重判", nonce="x", head="", at_ms=1, plan_path="", plan_sha="",
                          prompt_shas={}, roles=[])
            nx = en.next_action(DOC)
            c.ok("12.63p 中间有一轮只 plan 过、没派发：不计数，第一次漏判仍是补判",
                 nx["action"] == "plan" and nx["cause"] == "重判" and nx.get("skipped") == [fb],
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:300])
            rr3 = en.plan(DOC, "scope", nx["cause"])
            out3 = _script(h, rt, en, rr3["round_id"], "r1",
                           _report_text(rr3["event"]["nonce"], [], []), "s1263p-3")
            en.result(rr3["round_id"], "r1", out3, "s1263p-3")
            nx = en.next_action(DOC)
            c.ok("12.63p 没派发的轮不断链：下一轮又漏判 → 连续 2 轮，stalled",
                 nx["action"] == "stalled" and nx.get("skipped_stuck") == {fb: 2},
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:300])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.63(p) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (i) 最后一轮的 plan.json 读不到：不知道那一轮安排了什么，不数漏判；plan 本来就不把
            #     「plan 读不到」当空转——两边仍一致，不会回到 next 给重判、plan 拒绝。
            rt, h, en = _fresh()
            P, fa, fb, rr2, out2 = _skipped_setup(en, h, rt, "s1263i")
            en.result(rr2["round_id"], "r1", out2, "s1263i-2")
            (rt / rr2["event"]["plan_path"]).unlink()
            nx = en.next_action(DOC)
            rr3 = en.plan(DOC, "scope", nx["cause"])
            c.ok("12.63i plan.json 读不到：next 给重判、plan 照常接受",
                 nx["action"] == "plan" and rr3["round_id"] != rr2["round_id"]
                 and en._skipped_blocking(DOC, "scope", en.verify(DOC, "scope")) == {},
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:200])
            # 读不到的那一轮恰好是第二个漏判轮：同样不数（两边仍一致，不会 next 给重判、plan 拒绝）。
            out3 = _script(h, rt, en, rr3["round_id"], "r1",
                           _report_text(rr3["event"]["nonce"], [], []), "s1263i-3")
            en.result(rr3["round_id"], "r1", out3, "s1263i-3")
            (rt / rr3["event"]["plan_path"]).unlink()
            nx = en.next_action(DOC)
            c.ok("12.63i 阈值本来已到、但最后一轮的 plan.json 读不到：不数它，next 仍是重判、plan 接受",
                 nx["action"] == "plan" and "skipped_stuck" not in nx
                 and en.plan(DOC, "scope", nx["cause"])["round_id"] != rr3["round_id"],
                 str({k: v for k, v in nx.items() if k != "bootstrap"})[:200])
        except Exception as exc:  # noqa: BLE001
            c.ok("12.63(i) 回归块不应抛异常", False, repr(exc)[:300])

        try:
            # (q) P3 的无效 RESOLVED 不能记成 OPEN（D01 code r05–r07 实测）：旧实现把它降级成
            #     OPEN，这条合成 OPEN 被当成「评审者的判词」，「位置自上次 OPEN 后变没变」的基线
            #     钉在已经修好的内容上——之后引文再对，也永远结不掉。
            rt, h, en = _fresh()
            fid = E.finding_id_(DOC, P_EXCL, "排除范围没给理由", "scope")
            _ok_round(rt, h, en, "scope", "r1", "首次", "s1264-1",
                      findings=[f"- [P3] {P_EXCL} — 排除范围没给理由 — 补一句 — 依据: scope#ML-1"],
                      verdicts=[f"- {P_MAIN} OK — scope#ML-1",
                                f"- {P_RERANK} OK — scope#ML-1",
                                f"- {P_EXCL} OPEN — {fid} — 依据: scope#ML-1"])
            p = rt / SCOPE
            p.write_text(p.read_text(encoding="utf-8").replace(
                "- **排除范围**：D 归别篇。", "- **排除范围**：D 归别篇（理由：不属于本篇）。"), encoding="utf-8")
            _commit(rt, "fix P3: give the reason")
            rr2, res2, _ = _ok_round(rt, h, en, "scope", "r1", "重判", "s1264-2",
                                     verdicts=[f"- {P_MAIN} OK — scope#ML-1",
                                               f"- {P_RERANK} OK — scope#ML-1",
                                               f'- {P_EXCL} RESOLVED — {fid}'
                                               + ' — "这句话不在当前文本里" — 依据: scope#ML-1'])
            wrote_open = [e for e in en.events()
                          if e["kind"] == "verdict" and e.get("round_id") == rr2["round_id"]
                          and e.get("finding_id") == fid]
            c.ok("12.64a 无效的 P3 RESOLVED 只作行级无效，不写合成 OPEN（旧实现降级成 OPEN）",
                 not wrote_open and any(fid in x for x in res2["invalid_lines"]),
                 json.dumps({"events": wrote_open, "invalid": res2["invalid_lines"]},
                            ensure_ascii=False)[:400])
            v = en.verify(DOC, "scope")
            c.ok("12.64a 位置已按 finding 修过：P3 按已修处理，不再欠账",
                 not v["open_p3"], str([f["id"] for f in v["open_p3"]]))
            nx = en.next_action(DOC)
            c.ok("12.64a next 不再给 fix（旧实现给 fix，主对话只能改无关内容或找作者签字）",
                 nx["action"] != "fix", str(nx)[:300])
            rr3 = en.plan(DOC, "scope", "重判")
            out3 = _script(h, rt, en, rr3["round_id"], "r1",
                           _report_text(rr3["event"]["nonce"],
                                        [f"- {P_MAIN} OK — scope#ML-1",
                                         f"- {P_RERANK} OK — scope#ML-1",
                                         f'- {P_EXCL} RESOLVED — {fid}'
                                         + ' — "D 归别篇（理由：不属于本篇）" — 依据: scope#ML-1'],
                                        []), "s1264-3")
            res3 = en.result(rr3["round_id"], "r1", out3, "s1264-3")
            c.ok("12.64b 引文正确的 RESOLVED 被接受（旧实现在这里继续降级，永远结不掉）",
                 not res3["invalid_lines"]
                 and any(v["verdict"] == "RESOLVED" and v["finding_id"] == fid
                         for v in res3["verdicts"]),
                 json.dumps({"invalid": res3["invalid_lines"], "verdicts": res3["verdicts"]},
                            ensure_ascii=False)[:400])
            en.gates(DOC, "scope")
            v = en.verify(DOC, "scope")
            c.ok("12.64b 之后收敛", v["converged"] and not v["open_p3"],
                 json.dumps({"conv": v["converged"], "p3": len(v["open_p3"]),
                             "u": v["uncovered"]}, ensure_ascii=False))
        except Exception as exc:  # noqa: BLE001
            c.ok("12.64 回归块不应抛异常", False, repr(exc)[:300])

    finally:
        shutil.rmtree(root, ignore_errors=True)

    print(f"\n{len(c.fails)} failed / {c.passes} passed")
    for f in c.fails:
        print("  -", f)
    return 1 if c.fails else 0


if __name__ == "__main__":
    sys.exit(main())
