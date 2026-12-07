"""第 1 轮对抗评审发现的回归测试（A1–A13、B 轮的证据信任边界）。

每条都对应一个已复现的缺陷；测试名里带评审编号，便于对照报告。
"""
from __future__ import annotations

import hashlib
import json
import unittest
from unittest import mock

from tools.wf5 import config, report, status
from tools.wf5.gitview import GitView
from tools.wf5.tests import fixture
from tools.wf5.tests.test_status import Base, ok_verdicts

DOC = fixture.DOC


def ids_of(st) -> dict[str, status.FindingState]:
    return st.findings


class A1EmptyRefs(Base):
    def test_empty_refs_does_not_fix(self):
        claim = "事实错误"
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P1")
        self.body_round(1, findings=[("P1", "§1.1", claim, "§1.1")],
                        verdicts=ok_verdicts("§1.1", fid))
        self.repo.commit(f"Refs: {fid}")            # 空提交：整棵树没变
        verdicts = [f'- §1.1 RESOLVED — {fid} — "正文甲。"',
                    "- §1 OK — §1", "- §2 OK — §1", "- §2.1 OK — §1"]
        self.body_round(2, verdicts=verdicts)
        st = self.st()
        self.assertNotEqual(st.findings[fid].state, "closed")
        self.assertEqual(st.counter, 0)
        self.assertNotEqual(st.next["action"], "done")


class A2SameClaimTwoLocations(Base):
    def test_same_claim_two_locations_both_kept(self):
        claim = "缺少锚点"
        self.body_round(1, findings=[("P3", "§1.1", claim, "§1"),
                                     ("P1", "§2.1", claim, "§1")],
                        verdicts=["- §1 OK — §1", "- §1.1 OK — §1",
                                  "- §2 OK — §1", "- §2.1 OPEN — "
                                  + report.finding_id(DOC, "body", 1, "editor",
                                                      "§2.1", claim, "P1")])
        st = self.st()
        self.assertEqual(len(st.findings), 2)
        self.assertTrue(any(f.level == "P1" and f.location == "§2.1"
                            for f in st.findings.values()))
        self.assertEqual(st.counter, 0)


class A3BranchNameHeader(Base):
    def test_branch_name_commit_is_broken_evidence(self):
        self.repo.write_report(DOC, self.u, 1, "editor", "master", verdicts=ok_verdicts())
        self.repo.commit("r01 report")
        st = self.st()
        self.assertEqual(st.status, "evidence_broken")
        self.assertTrue(any("40 位 sha" in e for e in st.errors))


class A4ReportLaundering(Base):
    def test_rewritten_report_is_broken_evidence(self):
        claim = "事实错误"
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P1")
        self.body_round(1, findings=[("P1", "§1.1", claim, "§1")],
                        verdicts=ok_verdicts("§1.1", fid))
        rel = config.report_path(DOC, "body", 1, "editor")
        p = self.repo.root / rel
        text = p.read_text(encoding="utf-8")
        header, body = report.split_header(text)
        kept = [ln for ln in body.splitlines() if not ln.startswith(f"- [P1] §1.1")]
        body = "\n".join(kept).replace(f"- §1.1 OPEN — {fid}", "- §1.1 OK — §1") + "\n"
        header["body_sha"] = hashlib.sha256(body.encode("utf-8")).hexdigest()
        p.write_text(report.render_header(header) + body, encoding="utf-8")
        self.repo.commit("洗掉一条 finding")
        st = self.st()
        self.assertEqual(st.status, "evidence_broken")
        self.assertTrue(any("被改过" in e for e in st.errors))


class A5AuthorRecordShape(Base):
    def test_author_record_without_mid_is_broken(self):
        head = GitView(self.repo.root).head()
        self.repo.author(DOC, [{"act": "waive", "finding": "F-000000000000",
                                "commit": head}])
        self.repo.commit("手写作者记录")
        st = self.st()
        self.assertEqual(st.status, "evidence_broken")
        self.assertTrue(any("消息号" in e for e in st.errors))


class A6P3BudgetAndLocation(Base):
    def test_p3_commit_must_touch_each_location(self):
        c1, c2 = "措辞一", "措辞二"
        f1 = report.finding_id(DOC, "body", 1, "editor", "§1.1", c1, "P3")
        f2 = report.finding_id(DOC, "body", 1, "editor", "§2.1", c2, "P3")
        self.body_round(1, findings=[("P3", "§1.1", c1, "§1"),
                                     ("P3", "§2.1", c2, "§1")])
        # 只改 §1.1，却引用两条 P3：不算 P3 提交，也不结清任何一条
        self.repo.write("rewrite-notes/t.md",
                        fixture.BODY_TEXT.replace("正文甲。", "正文甲（改）。"))
        self.repo.commit(f"P3: {f1}, {f2}")
        st = self.st()
        self.assertEqual(st.findings[f1].state, "open")
        self.assertEqual(st.findings[f2].state, "open")
        self.assertEqual(st.counter, 0)
        # 两处都改，行数在 6×2 以内：两条都结清
        self.repo.write("rewrite-notes/t.md",
                        fixture.BODY_TEXT.replace("正文甲。", "正文甲（再改）。")
                        .replace("正文乙。", "正文乙（改）。"))
        self.repo.commit(f"P3: {f1}, {f2}")
        st = self.st()
        self.assertEqual(st.findings[f1].state, "closed")
        self.assertEqual(st.findings[f2].state, "closed")
        # 上一条「改在别处」的 P3 提交是实质改动，计数器因此为 0；再跑干净轮才会涨
        self.assertEqual(st.counter, 0)


class A7CrossUnitLocation(Base):
    def test_qualified_upstream_location_is_not_shadowed(self):
        claim = "上游大纲的问题"
        fid = report.finding_id(DOC, "body", 1, "editor", "outline:§1.1", claim, "P1")
        self.body_round(1, findings=[("P1", "outline:§1.1", claim, "§1")],
                        verdicts=[f"- outline:§1.1 OPEN — {fid}"] + ok_verdicts())
        st = self.st()
        self.assertEqual(st.findings[fid].location, "outline:§1.1")
        # 改本地正文不能修上游位置
        self.repo.write("rewrite-notes/t.md",
                        fixture.BODY_TEXT.replace("正文甲。", "正文甲（改）。"))
        self.repo.commit(f"Refs: {fid}")
        self.assertEqual(self.st().findings[fid].state, "open")
        # 改上游才行；提出者在下一轮用上游原文确认
        self.repo.write("rewrite-notes/meta/outline/t.md",
                        fixture.OUTLINE_TEXT.replace("讲什么：引导。", "讲什么：引导（修）。"))
        self.repo.commit(f"Refs: {fid}")
        verdicts = [f'- outline:§1.1 RESOLVED — {fid} — "讲什么：引导（修）"']
        verdicts += ["- §1 OK — §1", "- §1.1 OK — §1", "- §2 OK — §1", "- §2.1 OK — §1"]
        self.body_round(2, verdicts=verdicts)
        st = self.st()
        self.assertEqual(st.findings[fid].state, "closed")


class A8DoneStale(Base):
    def test_rules_change_does_not_reopen_done(self):
        for n in (1, 2):
            self.body_round(n)
        c = GitView(self.repo.root).head()
        self.repo.done(DOC, self.u, c)
        self.repo.commit("done")
        self.assertEqual(self.st().status, "done")
        self.repo.write("prompt/review-rules/L0.md", "# L0\n规则改了。\n")
        self.repo.commit("改规则")
        self.assertEqual(self.st().status, "done")

    def _real_done(self) -> None:
        for n in (1, 2):
            self.body_round(n)
        c = GitView(self.repo.root).head()
        self.repo.done(DOC, self.u, c)
        self.repo.commit("done")

    def test_new_p0_report_after_done_reopens(self):
        self._real_done()
        self.assertEqual(self.st().status, "done")
        claim = "done 之后的新问题"
        fid = report.finding_id(DOC, "body", 3, "editor", "§1.1", claim, "P0")
        self.body_round(3, findings=[("P0", "§1.1", claim, "§1")],
                        verdicts=ok_verdicts("§1.1", fid))
        st = self.st()
        self.assertEqual(st.status, "changed_after_done")

    def test_forged_done_without_rounds_is_not_done(self):
        head = GitView(self.repo.root).head()
        self.repo.write(config.done_path(DOC, "body"),
                        json.dumps({"commit": head, "unit": "body", "rounds": 0,
                                    "counter": 0, "rules": self.repo.rules(),
                                    "upstream": {}, "gates": {}}))
        self.repo.commit("手写 done")
        self.assertNotEqual(self.st().status, "done")


class A9RoundsBoundary(Base):
    def test_exactly_max_rounds_can_converge(self):
        with mock.patch.object(config, "ROUNDS_MAX", 2):
            self.body_round(1)
            self.body_round(2)
            st = self.st()
            self.assertEqual(st.next["action"], "done")
            self.assertNotEqual(st.status, "handed_off")


class A10UnknownRoleReport(Base):
    def test_unknown_role_report_is_ignored(self):
        self.repo.write(f"{config.evidence_dir(DOC, 'body')}/r01-stranger.md",
                        "## Findings\n（无）\n## Verdicts\n（无）\n## Probes\n（无）\n")
        self.repo.commit("多余的报告")
        st = self.st()
        self.assertEqual(st.errors, [])
        self.assertTrue(st.warnings)


class A11BareOpen(Base):
    def test_bare_open_counts_for_the_only_blocker(self):
        claim = "问题"
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P1")
        self.body_round(1, findings=[("P1", "§1.1", claim, "§1")],
                        verdicts=ok_verdicts("§1.1", fid))
        self.repo.write("rewrite-notes/t.md",
                        fixture.BODY_TEXT.replace("正文甲。", f"正文甲（已修{fid}）。"))
        self.repo.commit(f"Refs: {fid}")
        verdicts = ["- §1.1 OPEN — 依据: §1", "- §1 OK — §1", "- §2 OK — §1", "- §2.1 OK — §1"]
        self.body_round(2, verdicts=verdicts)
        st = self.st()
        self.assertEqual(st.findings[fid].state, "open")
        self.assertEqual(st.findings[fid].open_rounds, 2)


class A11SameLocationThreeRounds(Base):
    def test_group_targets_are_concrete_finding_ids(self):
        fids = []
        for n in (1, 2, 3):
            claim = f"第 {n} 轮的新说法"
            fid = report.finding_id(DOC, "body", n, "editor", "§1.1", claim, "P1")
            fids.append(fid)
            self.body_round(n, findings=[("P1", "§1.1", claim, "§1")],
                            verdicts=ok_verdicts("§1.1", fid))
        st = self.st()
        self.assertEqual(st.status, "needs_author")
        self.assertEqual(st.next["action"], "author")
        for fid in fids:
            self.assertIn(fid, st.next["reason"])


class A13LineInvalidNotClean(Base):
    def test_invalid_line_makes_round_unclean(self):
        self.body_round(1, verdicts=["- §1.1 RESOLVED — F-000000000000 — \"正文甲。\""]
                        + ["- §1 OK — §1", "- §2 OK — §1", "- §2.1 OK — §1"])
        self.assertEqual(self.st().counter, 0)
        self.body_round(2)
        self.assertEqual(self.st().counter, 1)


class B2CopiedReportAsNewRound(Base):
    def test_copied_report_fails_round_binding(self):
        self.body_round(1)
        src = self.repo.root / config.report_path(DOC, "body", 1, "editor")
        dst = self.repo.root / config.report_path(DOC, "body", 2, "editor")
        dst.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
        plan = (self.repo.root / config.plan_path(DOC, "body", 1)).read_text(encoding="utf-8")
        (self.repo.root / config.plan_path(DOC, "body", 2)).write_text(plan, encoding="utf-8")
        self.repo.commit("复制一份当第二轮")
        st = self.st()
        self.assertEqual(st.status, "evidence_broken")
        self.assertTrue(any("round" in e for e in st.errors))


class B4PlanBinding(Base):
    def test_plan_dispatch_mismatch_is_broken(self):
        self.body_round(1)
        p = self.repo.root / config.plan_path(DOC, "body", 1)
        obj = json.loads(p.read_text(encoding="utf-8"))
        obj["roles"]["editor"]["dispatch"] = "ses_other"
        p.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
        self.repo.commit("改 plan")
        st = self.st()
        self.assertEqual(st.status, "evidence_broken")
        self.assertTrue(any("派发号" in e for e in st.errors))


class A14CloneFullEquality(Base):
    def test_two_clones_full_state_equal(self):
        import shutil
        import subprocess
        import tempfile
        self.body_round(1)
        other = tempfile.mkdtemp(prefix="wf5-clone-")
        subprocess.run(["git", "clone", "-q", str(self.repo.root), other], check=True)
        try:
            a = self.st()
            b = status.unit_state(DOC, "body", root=other, units=fixture.units())
            self.assertEqual(a, b)
        finally:
            shutil.rmtree(other, ignore_errors=True)


class T11SandboxOpencodeTmp(unittest.TestCase):
    """opencode 需要在 /tmp/opencode 下建锁；沙箱把 / 只读挂载时这条必须仍然可写。

    实测：宿主 /tmp/opencode 被清掉后，code 单元四个角色全部
    `EROFS: read-only file system, mkdir '/tmp/opencode'`，一轮整体移交。
    """

    def test_sandbox_binds_opencode_tmp_writable(self):
        from tools.wf5 import sandbox
        from pathlib import Path
        root = Path(config.ROOT)
        if not sandbox.available():
            self.skipTest("bwrap 不可用")
        argv = sandbox.command(root=root, out_dir=None, argv=["true"])
        text = " ".join(argv)
        self.assertIn("/tmp/opencode", text)
        # 且只放开这一条，不放开整个 /tmp
        self.assertNotIn("--bind /tmp /tmp", text)


if __name__ == "__main__":
    unittest.main()
