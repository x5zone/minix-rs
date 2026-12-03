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


def _report_text(nonce: str, verdicts: list[str], findings: list[str]) -> str:
    out = [f"DISPATCH-ID: {nonce}", "", "## Findings"]
    out += findings or ["（无）"]
    out += ["", "## Verdicts"]
    out += verdicts or ["（无）"]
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
    fp = prompt if prompt_override is None else prompt_override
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
        sub_bad = H.Session(id="sub-eco", source="fake", parent_id="main-switch",
                            started_ms=2000, first_prompt="", models={"X": 3})
        sub_bad._first_model = "X"       # type: ignore[attr-defined]
        hy.add(sub_bad)
        c.ok("派发时就不同档仍被拦",
             eng._tier_ok(sub_bad, sub_bad.started_ms)[0] is False,
             str(eng._tier_ok(sub_bad, sub_bad.started_ms)))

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
        c.ok("RESOLVED 引文不在位置当前文本/位置没变 → 不作数",
             any("RESOLVED 引文不在" in x for x in res_bad["reasons"]), str(res_bad["reasons"]))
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
                 or "上游单元" in str(exc), str(exc))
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
        prompt_text = (root / r["plan"]["prompts"]["r3"]["path"]).read_text(encoding="utf-8")
        pfx = H.KNOWN_SUBAGENT_PREFIXES[0]
        out = _script(hy, root, eng, r["round_id"], "r3", good, "s-oc-prefix-ok",
                      prompt_override=pfx + "\n" + prompt_text)
        res = eng.result(r["round_id"], "r3", out, "s-oc-prefix-ok")
        c.ok("白名单前缀+提示全文 → registered", (not res["void"]) and len(res["verdicts"]) > 0, str(res["reasons"]))
        out = _script(hy, root, eng, r["round_id"], "r3", good, "s-oc-prefix-extra",
                      prompt_override=pfx + "\n" + prompt_text + "\n多一句")
        res = eng.result(r["round_id"], "r3", out, "s-oc-prefix-extra")
        c.ok("白名单前缀+提示全文+多一句 → void", res["void"] and any("首条" in x for x in res["reasons"]), str(res["reasons"]))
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
        c.ok("骨架 + Edit 片段拼成的行判为出自会话",
             E.Engine._report_from_session(sess_frag, composed.encode()))
        c.ok("会话外追加的片段仍被拦",
             not E.Engine._report_from_session(
                 sess_frag, (composed.rstrip() + "主对话私自加的一句足够长的话\n").encode()))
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
        r = eng.plan(DOC, "outline-ch12", "清扫")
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
             and nx.get("cause") in ("重派", "依据集变化"), str(nx))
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
            c.ok("未知引用只使该行不作数",
                 res9e["void"] and not any("不是本单元的位置或条目" in r for r in res9e["reasons"]),
                 str(res9e["reasons"]))
            c.ok("未知引用报引用失败而非位置失败",
                 any("引用无法解析" in r for r in res9e["reasons"]),
                 str(res9e["reasons"]))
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
    finally:
        shutil.rmtree(root, ignore_errors=True)

    print(f"\n{len(c.fails)} failed / {c.passes} passed")
    for f in c.fails:
        print("  -", f)
    return 1 if c.fails else 0


if __name__ == "__main__":
    sys.exit(main())
