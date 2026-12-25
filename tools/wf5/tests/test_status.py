"""纯函数状态机的场景测试：T1–T20（T21 在 test_prompt.py）。

每个测试搭一个真 git 的临时仓库，摆出「第几轮报了什么、修了没有、有没有提交」，
然后断言 status 算出来的 finding 状态、计数器与下一步。
"""
from __future__ import annotations

import json
import unittest
from unittest import mock

from tools.wf5 import artifact, config, report, status, table
from tools.wf5.gitview import GitView
from tools.wf5.tests import fixture

DOC = fixture.DOC
POS = ("§1", "§1.1", "§2", "§2.1")


def ok_verdicts(except_loc: str = "", fid: str = "") -> list[str]:
    out = []
    for p in POS:
        if p == except_loc:
            out.append(f"- {p} OPEN — {fid}")
        else:
            out.append(f"- {p} OK — §1.1")
    return out


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = fixture.Repo()
        self.addCleanup(self.repo.close)
        self.units = fixture.seed(self.repo)
        self.u = self.units["body"]
        self.gv = GitView(self.repo.root)
        self.head = self.gv.head()

    def st(self, key: str = "body"):
        # 复用同一个 GitView：夹具里反复算状态时，git 读取与解析的缓存能省一个数量级
        return status.unit_state(DOC, key, root=self.repo.root, units=self.units,
                                 gv=self.gv)

    def body_round(self, n: int, findings=None, verdicts=None, rules=None) -> str:
        head = GitView(self.repo.root).head()
        self.repo.write_report(DOC, self.u, n, "editor", head, findings=findings,
                               verdicts=verdicts or ok_verdicts(), rules=rules)
        return self.repo.commit(f"r{n:02d} report")

    def edit_body(self, new: str, msg: str) -> str:
        self.repo.write("rewrite-notes/t.md", new)
        return self.repo.commit(msg)


class T1FixedNotDone(Base):
    def test_fix_without_confirmation_is_not_done(self):
        claim = "事实错误"
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P1")
        self.body_round(1, findings=[("P1", "§1.1", claim, "§1.1")],
                        verdicts=ok_verdicts("§1.1", fid))
        st = self.st()
        self.assertEqual(st.next["action"], "fix")
        self.edit_body(fixture.BODY_TEXT.replace("正文甲。", "正文甲（修）。"), f"Refs: {fid}")
        st = self.st()
        f = st.findings[fid]
        self.assertEqual(f.state, "fixed")
        self.assertEqual(st.next["action"], "round")
        self.assertNotEqual(st.next["action"], "done")


class T2NoTrailer(Base):
    def test_commit_without_trailer_leaves_finding_open(self):
        claim = "事实错误"
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P1")
        self.body_round(1, findings=[("P1", "§1.1", claim, "§1.1")],
                        verdicts=ok_verdicts("§1.1", fid))
        self.edit_body(fixture.BODY_TEXT.replace("正文甲。", "正文甲（修）。"), "普通提交")
        st = self.st()
        self.assertEqual(st.findings[fid].state, "open")
        self.assertEqual(st.next["action"], "fix")


class T3HandwrittenReport(Base):
    def test_report_without_engine_header_is_not_evidence(self):
        head = GitView(self.repo.root).head()
        rel = config.report_path(DOC, "body", 1, "editor")
        self.repo.write(rel, "## Findings\n（无）\n## Verdicts\n" + "\n".join(ok_verdicts())
                        + "\n## Probes\n- 回读: 无。\n")
        self.repo.commit("手写报告")
        st = self.st()
        self.assertTrue(st.errors)
        self.assertNotEqual(st.status, "done")


class T4BadQuote(Base):
    def test_resolved_quote_not_in_text_does_not_close(self):
        claim = "事实错误"
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P1")
        self.body_round(1, findings=[("P1", "§1.1", claim, "§1.1")],
                        verdicts=ok_verdicts("§1.1", fid))
        self.edit_body(fixture.BODY_TEXT.replace("正文甲。", "正文甲（修）。"), f"Refs: {fid}")
        head = GitView(self.repo.root).head()
        verdicts = [f'- §1.1 RESOLVED — {fid} — "这段原文根本不存在的内容"']
        verdicts += ["- §1 OK — §1.1", "- §2 OK — §1.1", "- §2.1 OK — §1.1"]
        self.repo.write_report(DOC, self.u, 2, "editor", head, verdicts=verdicts)
        self.repo.commit("r02 report")
        st = self.st()
        self.assertEqual(st.findings[fid].state, "fixed")
        self.assertTrue(st.rounds[1].line_invalid)
        self.assertNotEqual(st.next["action"], "done")


class T5P3OpenBlocksDone(Base):
    def test_open_p3_is_not_done_even_with_two_clean_rounds(self):
        self.body_round(1, findings=[("P3", "§1.1", "措辞", "§1.1")])
        self.body_round(2)
        st = self.st()
        self.assertEqual(st.counter, 2)
        self.assertEqual(st.next["action"], "fix")


class T6BlockingResets(Base):
    def test_blocking_round_resets_counter(self):
        self.body_round(1)
        self.assertEqual(self.st().counter, 1)
        claim = "事实错误"
        fid = report.finding_id(DOC, "body", 2, "editor", "§1.1", claim, "P2")
        self.body_round(2, findings=[("P2", "§1.1", claim, "§1.1")],
                        verdicts=ok_verdicts("§1.1", fid))
        self.assertEqual(self.st().counter, 0)


class T7NormalCommitResets(Base):
    def test_substantive_commit_between_rounds_resets(self):
        self.body_round(1)
        self.edit_body(fixture.BODY_TEXT.replace("正文乙。", "正文乙（改）。"), "普通改动")
        self.body_round(2)
        self.assertEqual(self.st().counter, 1)


class T8P3CommitDoesNotReset(Base):
    def test_only_p3_fix_between_rounds_keeps_counter(self):
        claim = "措辞"
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P3")
        self.body_round(1, findings=[("P3", "§1.1", claim, "§1.1")])
        self.edit_body(fixture.BODY_TEXT.replace("正文甲。", "正文甲（改）。"), f"P3: {fid}")
        st = self.st()
        self.assertEqual(st.findings[fid].state, "closed")
        self.assertEqual(st.counter, 1)
        self.body_round(2)
        st = self.st()
        self.assertEqual(st.counter, 2)
        self.assertEqual(st.next["action"], "done")


class T8bDesignP3CodeCommitDoesNotReset(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = fixture.Repo()
        self.addCleanup(self.repo.close)
        fixture.seed(self.repo)
        self.units = fixture.units()
        role = table.Role("editor", "prompt/briefs/editor.md")
        self.u = table.Unit("design", 5, "rewrite-notes/meta/design/t.md",
                            "design", (), (role,), ())
        self.units["design"] = self.u
        self.repo.write("rewrite-notes/meta/design/t.md",
                        "# Design\n\n## Ch1. 核心抽象\n\n正文甲。\n")
        self.repo.write("os/a.rs", "pub fn a() {}\n")
        self.repo.commit("design seed")
        self.gv = GitView(self.repo.root)

    def st(self):
        return status.unit_state(DOC, "design", root=self.repo.root,
                                 units=self.units, gv=self.gv)

    def _verdicts(self, loc: str) -> list[str]:
        head = GitView(self.repo.root).head()
        art = artifact.at(self.gv, DOC, self.u, head)
        ids = [p.id for p in art.positions]
        return [f"- {p} OK — {ids[0]}" if p != loc else f"- {p} OPEN — {{fid}}"
                for p in ids]

    def test_design_p3_code_commit_keeps_counter(self):
        head = GitView(self.repo.root).head()
        loc = "§Ch1. 核心抽象"
        claim = "措辞"
        fid = report.finding_id(DOC, "design", 1, "editor", loc, claim, "P3")
        verdicts = [v.replace("{fid}", fid) for v in self._verdicts(loc)]
        self.repo.write_report(DOC, self.u, 1, "editor", head,
                               findings=[("P3", loc, claim, loc)],
                               verdicts=verdicts)
        self.repo.commit("r01 report")
        self.repo.write("os/a.rs", "pub fn a() { let _ = 1; }\n")
        self.repo.commit(f"P3: {fid}")
        st = self.st()
        self.assertEqual(st.findings[fid].state, "closed")
        self.assertEqual(st.counter, 1)
        self.assertEqual(st.next["action"], "round")
        head = GitView(self.repo.root).head()
        self.repo.write_report(DOC, self.u, 2, "editor", head,
                               verdicts=[f"- {p} OK — §Design" for p in
                                         [x.id for x in artifact.at(self.gv, DOC, self.u, head).positions]])
        self.repo.commit("r02 report")
        st = self.st()
        self.assertEqual(st.counter, 2)
        self.assertEqual(st.next["action"], "done")


class T9TwoCleanRoundsDone(Base):
    def test_two_clean_rounds_reach_done_action(self):
        self.body_round(1)
        self.body_round(2)
        st = self.st()
        self.assertEqual(st.counter, 2)
        self.assertEqual(st.next["action"], "done")
        self.assertTrue(st.gates_green)


class T10OversizedP3(Base):
    def test_oversized_p3_commit_is_substantive_and_does_not_close(self):
        claim = "措辞"
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P3")
        self.body_round(1, findings=[("P3", "§1.1", claim, "§1.1")])
        big = fixture.BODY_TEXT.replace("正文甲。", "正文甲。\n" + "\n".join(
            f"新增行{i}。" for i in range(1, 12)))
        self.edit_body(big, f"P3: {fid}")
        st = self.st()
        self.assertEqual(st.findings[fid].state, "open")
        self.assertEqual(st.counter, 0)


class T14NeedsAuthorAfterThreeOpens(Base):
    def test_three_open_rounds_need_author(self):
        claim = "反复出现"
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P1")
        self.body_round(1, findings=[("P1", "§1.1", claim, "§1.1")],
                        verdicts=ok_verdicts("§1.1", fid))
        for n in (2, 3):
            self.edit_body(fixture.BODY_TEXT.replace("正文甲。", f"正文甲（第{n}次）。"),
                           f"Refs: {fid}")
            self.body_round(n, verdicts=ok_verdicts("§1.1", fid))
        st = self.st()
        self.assertEqual(st.status, "needs_author")
        self.assertEqual(st.next["action"], "author")


class T15RoundsExhausted(Base):
    def test_rounds_max_hands_off(self):
        with mock.patch.object(config, "ROUNDS_MAX", 3):
            self.body_round(1, findings=[("P1", "§1.1", "问题一", "§1.1")],
                            verdicts=ok_verdicts("§1.1", report.finding_id(DOC, "body", 1, "editor", "§1.1", "问题一", "P1")))
            self.body_round(2, findings=[("P1", "§1.1", "问题二", "§1.1")],
                            verdicts=ok_verdicts("§1.1", report.finding_id(DOC, "body", 2, "editor", "§1.1", "问题二", "P1")))
            self.body_round(3, findings=[("P1", "§1.1", "问题三", "§1.1")],
                            verdicts=ok_verdicts("§1.1", report.finding_id(DOC, "body", 3, "editor", "§1.1", "问题三", "P1")))
            st = self.st()
            self.assertEqual(st.status, "handed_off")
            self.assertEqual(st.next["action"], "handoff")


class T16DoneThenChanged(Base):
    def _done(self) -> None:
        for n in (1, 2):
            self.body_round(n)
        c = GitView(self.repo.root).head()
        self.repo.done(DOC, self.u, c)
        self.repo.commit("done")

    def test_after_done_commit_changes_status(self):
        self._done()
        self.assertEqual(self.st().status, "done")
        self.edit_body(fixture.BODY_TEXT.replace("正文乙。", "正文乙（改）。"), "完成后改动")
        self.assertEqual(self.st().status, "changed_after_done")

    def test_author_edit_does_not_break_done(self):
        self._done()
        sha = self.edit_body(fixture.BODY_TEXT.replace("正文乙。", "正文乙（作者改）。"),
                             "作者改句子")
        self.repo.author(DOC, [{"act": "edit", "commit": sha, "mid": "m1", "digest": "作者读时改了句子"}])
        self.repo.commit("author record")
        self.assertEqual(self.st().status, "done")


class T17RulesAndUpstream(Base):
    def test_rules_change_resets_then_one_new_round(self):
        self.body_round(1)
        self.repo.write("prompt/review-rules/L0.md", "# L0\n规则改了。\n")
        self.repo.commit("改规则")
        self.body_round(2, rules=self.repo.rules())
        self.assertEqual(self.st().counter, 1)

    def test_upstream_change_resets_then_one_new_round(self):
        gv = GitView(self.repo.root)
        up1 = artifact.content_sig(gv, self.units["outline"], "HEAD")
        self.repo.write_report(DOC, self.u, 1, "editor", gv.head(), verdicts=ok_verdicts(),
                               upstream={"outline": up1})
        self.repo.commit("r01 report")
        self.repo.write("rewrite-notes/meta/outline/t.md",
                        fixture.OUTLINE_TEXT.replace("讲什么：交接。", "讲什么：交接（改）。"))
        self.repo.commit("改上游")
        gv = GitView(self.repo.root)
        up2 = artifact.content_sig(gv, self.units["outline"], "HEAD")
        self.repo.write_report(DOC, self.u, 2, "editor", gv.head(), verdicts=ok_verdicts(),
                               upstream={"outline": up2})
        self.repo.commit("r02 report")
        self.assertEqual(self.st().counter, 1)


class T19PathIndependence(Base):
    def test_two_clones_agree(self):
        import subprocess
        import tempfile
        self.body_round(1)
        other = tempfile.mkdtemp(prefix="wf5-clone-")
        subprocess.run(["git", "clone", "-q", str(self.repo.root), other], check=True)
        try:
            a = self.st()
            b = status.unit_state(DOC, "body", root=other, units=source_units())
            self.assertEqual((a.status, a.counter, len(a.rounds), a.next["action"]),
                             (b.status, b.counter, len(b.rounds), b.next["action"]))
        finally:
            import shutil
            shutil.rmtree(other, ignore_errors=True)


def source_units():
    return fixture.units()


class T20ZeroFindingRounds(Base):
    def test_zero_finding_rounds_complete(self):
        self.body_round(1)
        self.body_round(2)
        st = self.st()
        self.assertEqual(st.next["action"], "done")
        self.assertEqual(st.findings, {})


class TamperTest(Base):
    def test_body_sha_mismatch_is_broken_evidence(self):
        self.body_round(1)
        rel = config.report_path(DOC, "body", 1, "editor")
        p = self.repo.root / rel
        p.write_text(p.read_text(encoding="utf-8").replace(
            "- §2.1 OK — §1.1", "- §2.1 OPEN — F-000000000000"), encoding="utf-8")
        self.repo.commit("改证据")
        self.assertEqual(self.st().status, "evidence_broken")


class T10P3Whitespace(Base):
    """P3 主张是空格类时，纯空白变更必须能结清；阻断项的同款提交仍要拒。"""

    def _p3(self, claim: str) -> str:
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P3")
        self.body_round(1, findings=[("P3", "§1.1", claim, "§1.1")])
        return fid

    def test_p3_whitespace_claim_accepts_whitespace_only_commit(self):
        fid = self._p3("`kinfo` 与「不再」之间缺一个空格")
        self.repo.write("rewrite-notes/t.md", fixture.BODY_TEXT.replace("正文甲。", "正文甲 。"))
        self.repo.commit(f"P3: {fid}")
        st = self.st()
        self.assertEqual(st.findings[fid].state, "closed")
        self.assertEqual(st.counter, 1)

    def test_p3_whitespace_at_counter_two_stays_two(self):
        # 死锁复现：counter 到 2 之后，空格类 P3 结不清会让 next 永远停在 fix。
        fid = self._p3("正文甲后缺一个空格")
        self.repo.write("rewrite-notes/t.md", fixture.BODY_TEXT.replace("正文甲。", "正文甲 。"))
        self.repo.commit(f"P3: {fid}")
        st = self.st()
        self.assertNotEqual(st.next["action"], "fix")

    def test_p3_wording_claim_still_rejects_whitespace_only(self):
        fid = self._p3("措辞不清，应改得更直白")
        self.repo.write("rewrite-notes/t.md", fixture.BODY_TEXT.replace("正文甲。", "正文甲 。"))
        self.repo.commit(f"P3: {fid}")
        self.assertEqual(self.st().findings[fid].state, "open")

    def test_p3_zero_width_space_is_not_whitespace(self):
        fid = self._p3("缺一个空格")
        self.repo.write("rewrite-notes/t.md",
                        fixture.BODY_TEXT.replace("正文甲。", "正文甲\u200b。"))
        self.repo.commit(f"P3: {fid}")
        self.assertEqual(self.st().findings[fid].state, "open")

    def test_blocking_whitespace_claim_still_rejected(self):
        # 阻断项的「加空格 + Refs」假修复必须继续被拒（不动 _fix_commit 的 allow_ws）。
        claim = "这里有空格问题但仍是事实错误"
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P1")
        self.body_round(1, findings=[("P1", "§1.1", claim, "§1.1")],
                        verdicts=ok_verdicts("§1.1", fid))
        self.repo.write("rewrite-notes/t.md", fixture.BODY_TEXT.replace("正文甲。", "正文甲 。"))
        self.repo.commit(f"Refs: {fid}")
        st = self.st()
        self.assertNotEqual(st.findings[fid].state, "fixed")
        self.assertEqual(st.counter, 0)


class T13AuthorTargetsOnlyForOpen(Base):
    """`targets_three_rounds` 只看仍成立的 finding。

    实测：一条 P2 修好后（state=fixed，open_rounds=3）仍被算进
    `_author_targets`，整个单元被判 needs_author，而 round 本来就能推进
    （confirm_fixed）。这会把「已修待确认」误报成「要作者裁决」。
    """

    def test_fixed_finding_with_many_open_rounds_is_not_author_work(self):
        from tools.wf5 import status
        st = status.FindingState(
            id="F-0123456789ab", level="P2", location="§1.1", claim="c",
            fix="", basis=[], by="editor", first_round=1, state="fixed",
            closed_by="", closed_round=0, last_open_round=3,
            last_open_commit="", open_rounds=3, fix_commit="abc")
        self.assertEqual(status._author_targets({st.id: st}), [])

    def test_open_finding_with_many_open_rounds_is_author_work(self):
        from tools.wf5 import status
        st = status.FindingState(
            id="F-0123456789ab", level="P2", location="§1.1", claim="c",
            fix="", basis=[], by="editor", first_round=1, state="open",
            closed_by="", closed_round=0, last_open_round=3,
            last_open_commit="", open_rounds=3, fix_commit="")
        self.assertEqual(status._author_targets({st.id: st}), [st.id])


class SeamRepair(Base):
    """seam 跨章修复：合法 seam-repair 不重开上游；seam 需最终稿 fresh 评审。"""

    def setUp(self) -> None:
        super().setUp()
        self.units = fixture.seed(self.repo)
        editor = table.Role("editor", "prompt/briefs/editor.md")
        self.units["body"] = table.Unit("body", 4, "rewrite-notes/t.md", "doc",
                                        ("outline",), (editor,), (), chapters=("1.",))
        self.units["ch7"] = table.Unit("ch7", 13, "rewrite-notes/t.md", "doc",
                                       ("body",), (editor,), (), chapters=("2.",))
        self.units["code"] = table.Unit("code", 5, "rewrite-notes/meta/design/t.md",
                                        "design", ("body",), (editor,), ())
        self.units["seam"] = table.Unit("seam", 14, "rewrite-notes/t.md", "seam",
                                        ("body", "code", "ch7"),
                                        tuple(table._role(r) for r in table.ROLE6),
                                        (), chapters=("1.", "2."))
        self.repo.write("rewrite-notes/meta/design/t.md",
                        "# Design\n\n## Ch1. 核心抽象\n\n设计正文。\n")
        self.repo.write("os/x.rs", "pub fn x() {}\n")
        self.repo.commit("design artifact")
        self.gv = GitView(self.repo.root)
        for key in ("body", "code", "ch7"):
            self._finish_clean(self.units[key])

    def st(self, key: str = "body"):
        gv = GitView(self.repo.root)
        return status.unit_state(DOC, key, root=self.repo.root, units=self.units, gv=gv)

    def _round(self, unit: table.Unit, n: int, findings=None, verdicts=None,
               head: str | None = None) -> str:
        gv = GitView(self.repo.root)
        head = head or gv.head()
        upstream = status.upstream_sigs(gv, DOC, unit, head, self.units)
        art = artifact.at(gv, DOC, unit, head)
        pos = [p.id for p in art.positions] if art else []
        plans = {}
        for role in [r.name for r in unit.roles]:
            fnds = (findings or {}).get(role, [])
            verds = (verdicts or {}).get(role)
            if verds is None:
                verds = [f"- {pid} OK — {pid}" for pid in pos]
            rel = self.repo.write_report(DOC, unit, n, role, head,
                                         findings=fnds, verdicts=verds,
                                         rules=self.repo.rules(), upstream=upstream)
            plans[role] = {"dispatch": "ses_test", "out_rel": rel, "head": head,
                           "read_shas": {}, "positions": pos,
                           "prompt_rel": "tmp/test.prompt.md",
                           "model": "opencode-go/hy4-flash", "bootstrap": "test",
                           "corrections": []}
        ppath = config.plan_path(DOC, unit.key, n)
        plan = json.loads((self.repo.root / ppath).read_text(encoding="utf-8"))
        plan["roles"] = plans
        self.repo.write(ppath, json.dumps(plan, ensure_ascii=False, indent=1))
        return self.repo.commit(f"{unit.key} r{n:02d} report")

    def _write_done(self, unit: table.Unit) -> None:
        st = self.st(unit.key)
        assert st.next["action"] == "done", (unit.key, st.next,
                                              st.rounds[-1].line_invalid if st.rounds else None)
        gv = GitView(self.repo.root)
        rec = {"commit": gv.head(), "unit": unit.key, "rounds": len(st.rounds),
               "counter": st.counter, "rules": st.rules, "upstream": st.upstream,
               "gates": {}, "gates_unit": []}
        p = self.repo.root / config.done_path(DOC, unit.key)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
        self.repo.commit(f"done {unit.key}")

    def _finish_clean(self, unit: table.Unit) -> None:
        for n in (1, 2):
            self._round(unit, n)
        self._write_done(unit)

    def _seam_round1(self) -> str:
        claim = "跨章引用不一致"
        fid = report.finding_id(DOC, "seam", 1, "editor", "§1", claim, "P2")
        self._round(self.units["seam"], 1,
                    findings={"editor": [("P2", "§1", claim, "§1")]},
                    verdicts={"editor": [f"- §1 OPEN — {fid}", "- §2 OK — §2"]})
        return fid

    def _seam_repair(self, fid: str, text: str | None = None, msg: str | None = None) -> str:
        new = text or fixture.BODY_TEXT.replace("正文甲。", "正文甲（seam 修）。").replace(
            "正文乙。", "正文乙（seam 修）。")
        self.repo.write("rewrite-notes/t.md", new)
        return self.repo.commit(msg or f"Seam repair\n\nRefs: {fid}\nSeam-Repair: {fid}")

    def test_valid_seam_repair_keeps_upstream_done_and_forces_seam_round(self):
        fid = self._seam_round1()
        old_sig = artifact.content_sig(GitView(self.repo.root), self.units["body"], "HEAD")
        self._seam_repair(fid)
        self.assertEqual(self.st("body").status, "done")
        self.assertEqual(self.st("code").status, "done")
        self.assertEqual(self.st("ch7").status, "done")
        gv = GitView(self.repo.root)
        self.assertEqual(
            status.effective_content_sig(gv, DOC, self.units["body"], "HEAD", self.units),
            old_sig)
        seam = self.st("seam")
        self.assertNotEqual(seam.status, "done")
        self.assertEqual(seam.next["action"], "round")
        self.assertEqual(seam.findings[fid].state, "fixed")
        self.assertEqual(seam.counter, 0)

    def test_ordinary_doc_edit_still_reopens_upstream(self):
        self._seam_round1()
        self.repo.write("rewrite-notes/t.md",
                        fixture.BODY_TEXT.replace("正文甲。", "正文甲（普通改）。"))
        self.repo.commit("ordinary edit")
        self.assertEqual(self.st("body").status, "changed_after_done")

    def test_fake_seam_repair_finding_still_reopens(self):
        self._seam_round1()
        fake = "F-000000000000"
        self._seam_repair(fake)
        self.assertEqual(self.st("body").status, "changed_after_done")

    def test_seam_repair_without_seam_round_is_not_exempt(self):
        fake = "F-000000000000"
        self._seam_repair(fake)
        self.assertEqual(self.st("body").status, "changed_after_done")

    def test_seam_repair_touching_code_is_not_exempt(self):
        fid = self._seam_round1()
        self.repo.write("rewrite-notes/t.md",
                        fixture.BODY_TEXT.replace("正文甲。", "正文甲（修）。"))
        self.repo.write("os/x.rs", "pub fn x() { let _ = 1; }\n")
        self.repo.commit(f"Seam repair\n\nRefs: {fid}\nSeam-Repair: {fid}")
        self.assertEqual(self.st("body").status, "changed_after_done")
        self.assertEqual(self.st("code").status, "changed_after_done")

    def test_seam_repair_touching_design_doc_is_not_exempt(self):
        fid = self._seam_round1()
        self.repo.write("rewrite-notes/t.md",
                        fixture.BODY_TEXT.replace("正文甲。", "正文甲（修）。"))
        self.repo.write("rewrite-notes/meta/design/t.md",
                        "# Design\n\n## Ch1. 核心抽象\n\n设计正文（改）。\n")
        self.repo.commit(f"Seam repair\n\nRefs: {fid}\nSeam-Repair: {fid}")
        self.assertEqual(self.st("body").status, "changed_after_done")
        self.assertEqual(self.st("code").status, "changed_after_done")

    def test_seam_fresh_round_blocking_finding_prevents_done(self):
        fid = self._seam_round1()
        self._seam_repair(fid)
        claim = "最终稿仍有跨章问题"
        fid2 = report.finding_id(DOC, "seam", 2, "editor", "§2", claim, "P2")
        self._round(self.units["seam"], 2,
                    findings={"editor": [("P2", "§2", claim, "§2")]},
                    verdicts={"editor": ["- §1 OK — §1", f"- §2 OPEN — {fid2}"]})
        seam = self.st("seam")
        self.assertNotEqual(seam.status, "done")
        self.assertEqual(seam.next["action"], "fix")
        self.assertEqual(seam.findings[fid2].state, "open")

    def test_old_clean_rounds_do_not_cover_seam_repair(self):
        claim = "措辞"
        fid = report.finding_id(DOC, "seam", 1, "editor", "§1", claim, "P3")
        self._round(self.units["seam"], 1,
                    findings={"editor": [("P3", "§1", claim, "§1")]},
                    verdicts={"editor": [f"- §1 OPEN — {fid}", "- §2 OK — §2"]})
        gv = GitView(self.repo.root)
        self.repo.author(DOC, [{"act": "waive-editorial", "finding": fid,
                                "mid": "m1", "digest": "测试豁免编辑类 finding",
                                "commit": gv.head(), "at": "2026-01-01T00:00:00+0000"}])
        self.repo.commit("author waive")
        self._round(self.units["seam"], 2)
        self._write_done(self.units["seam"])
        self.assertEqual(self.st("seam").status, "done")
        self._seam_repair(fid, text=fixture.BODY_TEXT.replace("正文甲。", "正文甲（再修）。"))
        seam = self.st("seam")
        self.assertNotEqual(seam.status, "done")
        self.assertEqual(seam.next["action"], "round")


if __name__ == "__main__":
    unittest.main()


class T7RetiredLocationResolved(Base):
    """标题改名让 finding 的原位置退役：在新标题上写 RESOLVED 必须能结清。

    accept._semantics 自 ca8da7788b 起就允许（`_location_retired`），但
    status.simulate 仍按「位置必须与 finding 一致」硬拒——报告的引文、改
    动、Refs 提交全成立，状态机却把 finding 留在 open、counter 归零，
    最终把已收敛的单元推到 rounds_exhausted（D01 code r32–r34 实测）。
    """

    def test_resolved_at_renamed_heading_closes_the_finding(self):
        claim = "标题命中禁用词「入口」，应改名"
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P1")
        self.body_round(1, findings=[("P1", "§1.1", claim, "§1")],
                        verdicts=ok_verdicts("§1.1", fid))
        before = GitView(self.repo.root).head()
        # 编号标题改成非编号标题：位置 id 从 §1.1 变成 §起点，原位置退役。
        renamed = fixture.BODY_TEXT.replace("### 1.1 入口", "### 起点")
        renamed = renamed.replace("正文甲。", "正文甲（修）。这是改名后的当前正文")
        self.edit_body(renamed, f"Refs: {fid}")
        head = GitView(self.repo.root).head()
        self.assertTrue(status._location_retired(
            self.gv, DOC, self.u, before, head, "§1.1", self.units))
        # 新位置写 RESOLVED，引文取新位置的当前文本。
        verdicts = [
            '- §起点 RESOLVED — ' + fid +  ' — "正文甲（修）。这是改名后的当前正文"',
            "- §1 OK — §1.1",
            "- §2 OK — §1.1",
            "- §2.1 OK — §1.1",
        ]
        self.repo.write_report(DOC, self.u, 2, "editor", head, verdicts=verdicts)
        self.repo.commit("r02 report RESOLVED at renamed heading")
        st = self.st()
        self.assertEqual(st.findings[fid].state, "closed", st.rounds[1].line_invalid)
        self.assertEqual(st.rounds[1].line_invalid, [])
