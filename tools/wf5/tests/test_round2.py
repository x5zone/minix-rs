"""第 2 轮对抗评审发现的回归测试（A2-x / B 轮的证据信任面）。"""
from __future__ import annotations

import dataclasses
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools.wf5 import accept, artifact, cli, config, dispatch, gates, report, session, status, table
from tools.wf5.gitview import GitView
from tools.wf5.tests import fixture
from tools.wf5.tests.test_status import Base, ok_verdicts

DOC = fixture.DOC


class LocationAndQuote(Base):
    def test_deleted_local_location_is_not_fixed_by_upstream(self):
        claim = "问题"
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P1")
        self.body_round(1, findings=[("P1", "§1.1", claim, "§1")],
                        verdicts=ok_verdicts("§1.1", fid))
        # 把本地 §1.1 整节删掉，提交说明引用它（上游 outline 也有 §1.1）
        self.repo.write("rewrite-notes/t.md",
                        fixture.BODY_TEXT.split("### 1.1 入口")[0]
                        + "## 2. 交接\n\n### 2.1 载荷\n\n正文乙。\n")
        self.repo.commit(f"Refs: {fid}")
        st = self.st()
        self.assertEqual(st.findings[fid].state, "open")

    def test_rename_claim_allows_a_retired_location(self):
        # 「禁用词」类主张的正确修法可能就是改标题，位置 id 随标题变。
        # 只对这类主张启用「位置退役也算修」，删除掩盖问题仍被判 open
        # （见 test_deleted_local_location_is_not_fixed_by_upstream）。
        from tools.wf5 import status
        claim = "标题命中禁用词「接缝」，应改名"
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P1")
        self.body_round(1, findings=[("P1", "§1.1", claim, "§1")],
                        verdicts=ok_verdicts("§1.1", fid))
        before = self.gv.head()
        self.repo.write("rewrite-notes/t.md",
                        fixture.BODY_TEXT.replace("### 1.1 入口\n\n正文甲。\n\n", ""))
        after = self.repo.commit(f"Refs: {fid}")
        unit = self.units["body"]
        # 删除小节：位置退役
        self.assertTrue(status._location_retired(
            self.gv, DOC, unit, before, after, "§1.1", self.units))
        # 用 rename 类主张时，退役位置被认作修复
        got = status._fix_commit(self.gv, DOC, unit, fid, "§1.1", before, after,
                                 self.units, claim=claim)
        self.assertEqual(got, after)
        # 非 rename 类主张不走这条路
        got2 = status._fix_commit(self.gv, DOC, unit, fid, "§1.1", before, after,
                                  self.units, claim="这一段说得不清楚")
        self.assertEqual(got2, "")

    def test_cosmetic_space_fix_with_old_quote_is_rejected(self):
        claim = "问题"
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P1")
        self.body_round(1, findings=[("P1", "§1.1", claim, "§1")],
                        verdicts=ok_verdicts("§1.1", fid))
        self.repo.write("rewrite-notes/t.md",
                        fixture.BODY_TEXT.replace("正文甲。", "正文甲。 "))
        self.repo.commit(f"Refs: {fid}")
        verdicts = [f'- §1.1 RESOLVED — {fid} — "### 1.1 入口"',
                    "- §1 OK — §1", "- §2 OK — §1", "- §2.1 OK — §1"]
        self.body_round(2, verdicts=verdicts)
        st = self.st()
        self.assertNotEqual(st.findings[fid].state, "closed")
        self.assertEqual(st.counter, 0)

    def test_fix_then_revert_cannot_be_resolved(self):
        claim = "问题"
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P1")
        self.body_round(1, findings=[("P1", "§1.1", claim, "§1")],
                        verdicts=ok_verdicts("§1.1", fid))
        self.repo.write("rewrite-notes/t.md", fixture.BODY_TEXT.replace("正文甲。", "正文甲（改）。"))
        self.repo.commit(f"Refs: {fid}")
        self.repo.write("rewrite-notes/t.md", fixture.BODY_TEXT)
        self.repo.commit("恢复原文")
        verdicts = [f'- §1.1 RESOLVED — {fid} — "正文甲。"',
                    "- §1 OK — §1", "- §2 OK — §1", "- §2.1 OK — §1"]
        self.body_round(2, verdicts=verdicts)
        st = self.st()
        self.assertNotEqual(st.findings[fid].state, "closed")
        self.assertEqual(st.counter, 0)


class SameLocationQuote(Base):
    def test_surviving_quote_with_other_replacement_is_allowed(self):
        c1 = self.repo.commit("起点")
        self.repo.write("rewrite-notes/t.md",
                        "### 1.1 入口\n\n问题句。\n幸存句。\n乙句。\n")
        c1 = self.repo.commit("原文")
        self.repo.write("rewrite-notes/t.md",
                        "### 1.1 入口\n\n幸存句。\n乙句（新）。\n")
        c2 = self.repo.commit("删问题句并替换乙句")
        gv = GitView(self.repo.root)
        ok, why = status.quote_new(gv, DOC, self.units["body"], "§1.1",
                                   c1, c2, "幸存句。", self.units)
        self.assertTrue(ok, why)

    def test_pure_move_is_allowed_but_whitespace_is_not(self):
        self.repo.write("rewrite-notes/t.md", "### 1.1 入口\n\n甲句。\n乙句。\n")
        c1 = self.repo.commit("原文")
        self.repo.write("rewrite-notes/t.md", "### 1.1 入口\n\n乙句。\n甲句。\n")
        c2 = self.repo.commit("移句")
        gv = GitView(self.repo.root)
        ok, why = status.quote_new(gv, DOC, self.units["body"], "§1.1",
                                   c1, c2, "甲句。", self.units)
        self.assertTrue(ok, why)
        c3 = self.repo.commit("空提交")
        self.repo.write("rewrite-notes/t.md", "### 1.1 入口\n\n乙句。\n甲句。 \n")
        c4 = self.repo.commit("只加空格")
        ok2, _ = status.quote_new(gv, DOC, self.units["body"], "§1.1",
                                  c3, c4, "甲句。", self.units)
        self.assertFalse(ok2)


class DesignCodeFix(Base):
    def test_code_only_refs_closes_design_finding(self):
        u = table.Unit("code", 5, "rewrite-notes/design.md", "design", (),
                       (table.Role("design-review", "prompt/briefs/design-review.md"),), ())
        self.repo.write("rewrite-notes/design.md", "# 设计\n\n### 1.1 入口\n\n约定。\n")
        c1 = self.repo.commit("设计")
        self.repo.write("os/x.rs", "fn x() {}\n")
        c2 = self.repo.commit("Refs: F-000000000000")
        gv = GitView(self.repo.root)
        units = {"code": u}
        self.assertEqual(status._fix_commit(gv, DOC, u, "F-000000000000", "§1.1",
                                            c1, c2, units), c2)
        ok, why = status.quote_new(gv, DOC, u, "§1.1", c1, c2, "约定。", units)
        self.assertTrue(ok, why)


class MissingArtifact(Base):
    def test_missing_design_does_not_crash_units_for(self):
        with mock.patch.dict(table.DESIGN, {"03": "rewrite-notes/meta/design/none.md"}):
            units = table.units_for("01-stage-kernel/03-kmain-cstart")
        self.assertEqual(units["code"].path, "rewrite-notes/meta/design/none.md")

    def test_missing_artifact_asks_author(self):
        missing = dataclasses.replace(self.units["body"], path="rewrite-notes/missing.md")
        units = dict(self.units)
        units["body"] = missing
        st = status.unit_state(DOC, "body", root=self.repo.root, units=units)
        self.assertEqual(st.status, "waiting_artifact")
        self.assertEqual(st.next["action"], "author")
        self.assertIn("产物还不存在", st.next["reason"])


class CodeDelta(Base):
    def test_design_unit_reports_os_changes_since_first_round(self):
        u = dataclasses.replace(self.units["body"], key="code", kind="design",
                                step=5, path="rewrite-notes/meta/design/x.md",
                                roles=(table.Role("design-review", "prompt/briefs/design-review.md"),))
        self.repo.write("rewrite-notes/meta/design/x.md", "# 设计\n\n### 1.1 入口\n\n约定。\n")
        self.repo.commit("设计")
        units = dict(self.units)
        units["code"] = u
        claim = "问题"
        fid = report.finding_id(DOC, "code", 1, "design-review", "§1.1", claim, "P1")
        self.repo.write_report(DOC, u, 1, "design-review", GitView(self.repo.root).head(),
                               findings=[("P1", "§1.1", claim, "§1")],
                               verdicts=[f"- §1.1 OPEN — {fid}"],
                               units_table=units, rules=self.repo.rules())
        self.repo.commit("轮")
        self.repo.write("os/only_on_disk.rs", "fn x() {}\n")
        self.repo.write("os/kernel/src/lib.rs", "fn y() {}\n")
        self.repo.commit("代码提交")
        st = status.unit_state(DOC, "code", root=self.repo.root, units=units)
        self.assertGreaterEqual(st.code_delta["files"], 1)
        self.assertGreaterEqual(st.code_delta["added"], 1)

    def test_doc_unit_has_no_code_delta(self):
        self.body_round(1)
        self.assertEqual(self.st().code_delta, {})



class WorkflowChangeKeepsDone(Base):
    def _done(self):
        for n in (1, 2):
            self.body_round(n)
        c = GitView(self.repo.root).head()
        self.repo.done(DOC, self.units["body"], c)
        self.repo.commit("done")
        self.assertEqual(self.st().status, "done")

    def test_rule_edit_does_not_reopen_done(self):
        self._done()
        self.repo.write("prompt/review-rules/style.md", "# style\n规则改了。\n")
        self.repo.commit("rules edit")
        self.assertEqual(self.st().status, "done")

    def test_new_gate_surfaces_as_gate_set_changed(self):
        """单元表在完成之后加门：不静默保持 done，而是明确报 gate_set_changed。

        2026-12-07 改了语义。旧行为是「新增门不重开已完成单元」，实现方式是只核
        **完成记录自己记下的门**——这等于信任完成记录决定「哪套门要满足」，伪造者
        只要漏记没跑过的门就能判 done（实测：`gates={"fastpass":0}` + 漏掉没跑的
        `slowfail`，status=done）。规则本来就要求跑文档期间不得改表（table.py 头部），
        所以现在让「表变了」变成可见的 `gate_set_changed`，交作者判断，而不是
        静默 done 或者静默重开。"""
        self._done()
        u = self.units["body"]
        gate = table.Gate("new-gate", ("python3", "-c", "import sys; sys.exit(0)"),
                          "n/a", form_only=True)
        units = dict(self.units)
        units["body"] = dataclasses.replace(u, gates=(gate,))
        st = status.unit_state(DOC, "body", root=self.repo.root, units=units)
        self.assertEqual(st.status, "changed_after_done")
        self.assertEqual(st.next["code"], "gate_set_changed")

    def test_content_change_still_reopens(self):
        self._done()
        self.repo.write("rewrite-notes/t.md", fixture.BODY_TEXT + "\n新增一段。\n")
        self.repo.commit("content")
        self.assertEqual(self.st().status, "changed_after_done")


class ThinkingVariant(Base):
    def test_variant_appended_to_selector(self):
        from tools.wf5 import dispatch
        self.assertEqual(dispatch.with_variant("a/b", "high"), "a/b#high")
        self.assertEqual(dispatch.with_variant("a/b#low", "high"), "a/b#low")
        self.assertEqual(dispatch.with_variant("a/b", ""), "a/b")

    def test_variant_unavailable_detected(self):
        from tools.wf5 import dispatch
        self.assertTrue(dispatch.variant_unavailable(
            1, "", "Error: Variant unavailable for opencode-go/hy4-flash: zzz"))
        self.assertFalse(dispatch.variant_unavailable(0, "ok", ""))



class VariantFallback(Base):
    def test_model_without_variants_falls_back_to_bare(self):
        # 免费模型没有 variant 档：自动探测全不可用时应退到裸模型，而不是拒绝开轮。
        with mock.patch.object(dispatch, "variant_unavailable", lambda *a: True), \
             mock.patch.object(table, "units_for", lambda doc: self.units):
            scen = tempfile.mktemp(suffix=".json")
            self.addCleanup(lambda: os.path.exists(scen) and os.unlink(scen))
            (self.repo.root / "tmp").mkdir(exist_ok=True)
            env = {"WF5_ROOT": str(self.repo.root),
                   "WF5_FAKE_SCENARIO": scen,
                   "PATH": str(Path(__file__).resolve().parent) + os.pathsep
                           + os.environ.get("PATH", "")}
            with open(scen, "w", encoding="utf-8") as f:
                f.write('{"mode":"ok"}')
            with mock.patch.dict(os.environ, env):
                rc = cli.main(["round", "--doc", DOC, "--unit", "body",
                               "--model", "free/none", "--timeout", "120"])
            # 不因为「思考深度不可用」被拒绝（会落到裸模型继续派发；假评审者跑不出
            # 合格报告时 rc=2，但原因不能是思考深度）。
            self.assertIn(rc, (0, 2))


class MergeNotSubstantive(Base):
    def test_merge_does_not_reopen_a_reviewed_content(self):
        # 主线：c0（正文 v1）→ 无关提交；分支：从 c0 改正文 v2；merge 回来。
        c0 = GitView(self.repo.root).head()
        fixture.git(self.repo.root, "checkout", "-q", "-b", "feature")
        self.repo.write("rewrite-notes/t.md", fixture.BODY_TEXT.replace("正文甲。", "正文甲（v2）。"))
        c2 = self.repo.commit("feature 改正文")
        fixture.git(self.repo.root, "checkout", "-q", "master")
        self.repo.write("README.md", "unrelated\n")
        self.repo.commit("无关提交")
        fixture.git(self.repo.root, "merge", "--no-ff", "-q", "-m", "merge feature", "feature")
        gv = GitView(self.repo.root)
        m = gv.head()
        self.assertFalse(status.substantive(
            gv, DOC, self.units["body"], c2, m, {}, set(), set(), self.units))


class ScopeCoverageGate(Base):
    def test_one_coverage_line_can_name_multiple_mainlines(self):
        scope = "- ML-1: 甲 `kernel.lds`\n- ML-2: 乙 `kernel.lds`\n"
        fact = ("## F1 甲\n\n- `minix3/x/kernel.lds` 双基址。\n\n"
                "覆盖: ML-1, ML-2\n")
        unit = table.Unit("fact", 2, "f.md", "fact", (), (), ())
        art = artifact.from_text(unit, fact)
        self.assertEqual(gates._scope_coverage(art, {"scope": scope}), 0)


class P3AfterRound(Base):
    def test_p3_commit_is_not_reported_as_substantive(self):
        claim = "措辞"
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P3")
        self.body_round(1, findings=[("P3", "§1.1", claim, "§1.1")])
        self.repo.write("rewrite-notes/t.md",
                        fixture.BODY_TEXT.replace("正文甲。", "正文甲（润）。"))
        self.repo.commit(f"P3: {fid}")
        st = self.st()
        self.assertEqual(st.counter, 1)
        self.assertNotIn("实质提交", st.next.get("reason", ""))


class EvidenceImmutability(Base):
    def test_deleted_round_is_broken(self):
        for n in (1, 2):
            self.body_round(n)
        c = GitView(self.repo.root).head()
        self.repo.done(DOC, self.u, c)
        self.repo.commit("done")
        claim = "done 之后的新问题"
        fid = report.finding_id(DOC, "body", 3, "editor", "§1.1", claim, "P0")
        self.body_round(3, findings=[("P0", "§1.1", claim, "§1")],
                        verdicts=ok_verdicts("§1.1", fid))
        self.assertEqual(self.st().status, "changed_after_done")
        import subprocess
        subprocess.run(["git", "rm", "-q", config.report_path(DOC, "body", 3, "editor"),
                        config.plan_path(DOC, "body", 3)], cwd=self.repo.root, check=True)
        self.repo.commit("删掉第三轮证据")
        self.assertEqual(self.st().status, "evidence_broken")

    def test_renamed_round_is_broken(self):
        self.body_round(1)
        src = config.report_path(DOC, "body", 1, "editor")
        dst = f"{config.evidence_dir(DOC, 'body')}/x.md"
        import subprocess
        subprocess.run(["git", "mv", src, dst], cwd=self.repo.root, check=True)
        self.repo.commit("把报告改名")
        st = self.st()
        self.assertEqual(st.status, "evidence_broken")
        self.assertTrue(any("删除/改名" in e for e in st.errors), st.errors)

    def test_missing_end_marker_is_broken(self):
        self.body_round(1)
        rel = config.report_path(DOC, "body", 1, "editor")
        p = self.repo.root / rel
        p.write_text(p.read_text(encoding="utf-8").replace("SUBAGENT WORK END\n", ""),
                     encoding="utf-8")
        self.repo.commit("去掉结束标记")
        st = self.st()
        self.assertEqual(st.status, "evidence_broken")
        self.assertTrue(any("SUBAGENT WORK END" in e for e in st.errors), st.errors)

    def test_deleting_extraneous_file_is_not_broken(self):
        self.body_round(1)
        rel = f"{config.evidence_dir(DOC, 'body')}/notes.md"
        self.repo.write(rel, "杂文件\n")
        self.repo.commit("误放杂文件")
        import subprocess
        subprocess.run(["git", "rm", "-q", rel], cwd=self.repo.root, check=True)
        self.repo.commit("删杂文件")
        self.assertNotEqual(self.st().status, "evidence_broken")

    def test_deleting_unknown_role_report_is_not_broken(self):
        self.body_round(1)
        rel = f"{config.evidence_dir(DOC, 'body')}/r01-outsider.md"
        self.repo.write(rel, "不是本单元的角色\n")
        self.repo.commit("误放杂角色报告")
        import subprocess
        subprocess.run(["git", "rm", "-q", rel], cwd=self.repo.root, check=True)
        self.repo.commit("删杂角色报告")
        self.assertNotEqual(self.st().status, "evidence_broken")

    def test_plan_not_object_is_broken(self):
        self.body_round(1)
        p = self.repo.root / config.plan_path(DOC, "body", 1)
        p.write_text("[]", encoding="utf-8")
        self.repo.commit("坏 plan")
        st = self.st()
        self.assertEqual(st.status, "evidence_broken")
        self.assertTrue(any("plan 不是 JSON 对象" in e for e in st.errors))

    def test_malformed_author_line_is_broken(self):
        self.repo.write(config.author_path(DOC), "[]\n")
        self.repo.commit("坏 author")
        st = self.st()
        self.assertEqual(st.status, "evidence_broken")

    def test_copied_round_with_same_commit_is_broken(self):
        self.body_round(1)
        src = self.repo.root / config.report_path(DOC, "body", 1, "editor")
        text = src.read_text(encoding="utf-8")
        header, body = report.split_header(text)
        header["round"] = "r02"
        (self.repo.root / config.report_path(DOC, "body", 2, "editor")).write_text(
            report.render_header(header) + body, encoding="utf-8")
        plan = json.loads((self.repo.root / config.plan_path(DOC, "body", 1))
                          .read_text(encoding="utf-8"))
        plan["round_id"] = "r02-test"
        plan["roles"]["editor"]["out_rel"] = config.report_path(DOC, "body", 2, "editor")
        (self.repo.root / config.plan_path(DOC, "body", 2)).write_text(
            json.dumps(plan, ensure_ascii=False), encoding="utf-8")
        self.repo.commit("复制旧轮")
        st = self.st()
        self.assertEqual(st.status, "evidence_broken")
        self.assertTrue(any("轮提交相同" in e for e in st.errors))


class DoneRecompute(Base):
    def _gated(self):
        u = self.units["body"]
        gate = table.Gate("must-pass", ("python3", "-c", "import sys; sys.exit(0)"),
                          "n/a", form_only=True, fast=False)
        unit = table.Unit(u.key, u.step, u.path, u.kind, u.inputs, u.roles, (gate,),
                          note=u.note, chapters=u.chapters)
        self.units["body"] = unit
        return unit

    def _two_rounds_done(self) -> None:
        for n in (1, 2):
            self.body_round(n)
        c = GitView(self.repo.root).head()
        self.repo.done(DOC, self.units["body"], c)
        self.repo.commit("done")

    def test_done_record_without_gate_records_is_not_done(self):
        self._gated()
        self._two_rounds_done()
        self.assertEqual(self.st().status, "changed_after_done")

    def test_done_with_gate_record_at_done_commit_is_done(self):
        unit = self._gated()
        self.repo.set_gate(DOC, unit, "must-pass", 0)
        self.repo.commit("门记录")
        self._two_rounds_done()
        self.assertEqual(self.st().status, "done")

    def test_over_budget_rounds_cannot_be_done(self):
        with mock.patch.object(config, "ROUNDS_MAX", 2):
            claim = "问题"
            fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P1")
            self.body_round(1, findings=[("P1", "§1.1", claim, "§1")],
                            verdicts=ok_verdicts("§1.1", fid))
            self.repo.write("rewrite-notes/t.md",
                            fixture.BODY_TEXT.replace("正文甲。", f"正文甲（已修{fid}）。"))
            self.repo.commit(f"Refs: {fid}")
            self.body_round(2, verdicts=[f'- §1.1 RESOLVED — {fid} — "正文甲（已修{fid}）。"']
                            + ["- §1 OK — §1", "- §2 OK — §1", "- §2.1 OK — §1"])
            self.body_round(3)
            st = self.st()
            self.assertNotEqual(st.next["action"], "done")


class AcceptHardening(Base):
    def _plan(self, read_shas=None) -> dict:
        head = GitView(self.repo.root).head()
        return {"doc": DOC, "unit": "body", "role": "editor", "round_id": "r01-test",
                "dispatch": "ses_x", "head": head, "rules": "x",
                "upstream": {}, "out_rel": config.report_path(DOC, "body", 1, "editor"),
                "prompt_rel": "tmp/workflow-v5/runs/x/body.prompt.md",
                "model": "opencode-go/hy4-flash",
                "bootstrap": "你是评审者。\n", "read_shas": read_shas or {},
                "corrections": [], "created_ms": 1}

    def _full_reads(self) -> dict:
        import hashlib
        gv = GitView(self.repo.root)
        paths = ["prompt/briefs/editor.md", "prompt/review-rules/L0.md",
                 "prompt/review-rules/doc-review.md", "prompt/review-rules/style.md",
                 "rewrite-notes/t.md"]
        out = {}
        for rel in paths:
            fp = self.repo.root / rel
            out[rel] = hashlib.sha256(fp.read_bytes()).hexdigest() if fp.is_file() else ""
        out["tmp/workflow-v5/runs/x/artifact/body-a.md"] = "0" * 64
        out["tmp/workflow-v5/runs/x/body.prompt.md"] = "0" * 64
        return out

    def _sess(self, plan, calls=None) -> session.Session:
        return session.Session(id="ses_x", parent_id="", started_ms=2,
                               first_prompt=plan["bootstrap"], later_user_messages=[],
                               calls=calls or [])

    def test_tmp_only_read_shas_are_rejected(self):
        plan = self._plan({"tmp/workflow-v5/runs/nonexistent/x.md": "0" * 64})
        sess = self._sess(plan)
        reasons, _reads = accept._basic(plan, sess, GitView(self.repo.root), self.units, True)
        self.assertTrue(any("必读集缺了引擎要求的文件" in r for r in reasons), reasons)

    def test_numbered_redirect_and_python_write_are_rejected(self):
        plan = self._plan(self._full_reads())
        calls = [
            session.ToolCall(tool="bash", at_ms=1,
                             command="echo x 1> tmp/evil.txt"),
            session.ToolCall(tool="bash", at_ms=2,
                             command="python3 -c \"open('tmp/evil2','w').write('x')\""),
            session.ToolCall(tool="bash", at_ms=3, command="touch tmp/evil3"),
        ]
        sess = self._sess(plan, calls)
        reasons, _reads = accept._basic(plan, sess, GitView(self.repo.root), self.units, True)
        self.assertTrue(any("shell 里出现写文件动作" in r for r in reasons), reasons)

    def test_cd_bypass_forbidden_read_is_rejected(self):
        plan = self._plan(self._full_reads())
        calls = [session.ToolCall(tool="bash", at_ms=1,
                                  command="cd rewrite-notes && cat meta/wf5/x")]
        sess = self._sess(plan, calls)
        reasons, _reads = accept._basic(plan, sess, GitView(self.repo.root), self.units, True)
        self.assertTrue(any("禁读" in r for r in reasons), reasons)

    def test_missing_brief_is_rejected_but_prompt_rel_not_required(self):
        import hashlib
        from tools.wf5 import accept as accept_mod
        gv = GitView(self.repo.root)
        plan = self._plan(self._full_reads())
        expected = accept_mod._expected_reads(plan, self.u, "editor", self.units, gv)
        self.assertNotIn(plan["prompt_rel"], expected)
        full = {p: (hashlib.sha256((self.repo.root / p).read_bytes()).hexdigest()
                    if (self.repo.root / p).is_file() else "0" * 64)
                for p in expected}
        # 完整覆盖 _expected_reads（不含 prompt_rel）时不应报缺必读文件
        p_ok = self._plan(full)
        reasons_ok, _ = accept_mod._basic(p_ok, self._sess(p_ok), gv, self.units, True)
        self.assertFalse(any("必读集缺了引擎要求的文件" in r for r in reasons_ok), reasons_ok)
        # 缺职责 brief 仍必须拒收
        no_brief = dict(full)
        no_brief.pop("prompt/briefs/editor.md")
        p_bad = self._plan(no_brief)
        reasons_bad, _ = accept_mod._basic(p_bad, self._sess(p_bad), gv, self.units, True)
        self.assertTrue(any("必读集缺了引擎要求的文件" in r for r in reasons_bad), reasons_bad)

    def test_test_audit_mutation_only_under_tmp(self):
        plan = self._plan(self._full_reads())
        plan["role"] = "test-audit"
        plan["out_rel"] = config.report_path(DOC, "body", 1, "test-audit")
        # 断言的是「test-audit 可以在 tmp/ 下改代码与复制」这条路径边界；
        # 具体怎么复制（排除构建产物、共享 target）由任务说明约束，见 test_audit_dir.py。
        ok_calls = [
            session.ToolCall(tool="write", at_ms=1,
                             path="tmp/audit-copy/os/kernel/src/lib.rs"),
            session.ToolCall(tool="bash", at_ms=2, command="cp -r os tmp/audit-copy"),
        ]
        reasons, _reads = accept._basic(plan, self._sess(plan, ok_calls),
                                        GitView(self.repo.root), self.units, True)
        self.assertFalse(any("写了报告以外的文件" in r or "shell 里出现写文件动作" in r
                             for r in reasons), reasons)
        bad_calls = [
            session.ToolCall(tool="write", at_ms=1, path="os/kernel/src/lib.rs"),
            session.ToolCall(tool="bash", at_ms=2,
                             command="sed -i 's/a/b/' os/kernel/src/lib.rs"),
        ]
        reasons, _reads = accept._basic(plan, self._sess(plan, bad_calls),
                                        GitView(self.repo.root), self.units, True)
        self.assertTrue(any("写了报告以外的文件" in r or "shell 里出现写文件动作" in r
                            for r in reasons), reasons)

    def test_history_metadata_reads_are_rejected(self):
        plan = self._plan(self._full_reads())
        calls = [
            session.ToolCall(tool="read", at_ms=1,
                             path="rewrite-notes/meta/coordination/review-eval/traps/T08-adjacent-scope.md"),
            session.ToolCall(tool="read", at_ms=2, path="rewrite-notes/meta/db/finding.csv"),
        ]
        sess = self._sess(plan, calls)
        reasons, _reads = accept._basic(plan, sess, GitView(self.repo.root), self.units, True)
        self.assertTrue(any("禁读" in r for r in reasons), reasons)

    def test_grep_pattern_with_evidence_path_is_rejected(self):
        plan = self._plan(self._full_reads())
        calls = [session.ToolCall(tool="grep", at_ms=1, pattern="rewrite-notes/meta/wf5/")]
        sess = self._sess(plan, calls)
        reasons, _reads = accept._basic(plan, sess, GitView(self.repo.root), self.units, True)
        self.assertTrue(any("禁读" in r for r in reasons), reasons)


    def test_python_semicolon_and_perl_inplace_are_rejected(self):
        plan = self._plan(self._full_reads())
        calls = [
            session.ToolCall(tool="bash", at_ms=1,
                             command="python3 -c \"import os; os.remove('tmp/x')\""),
            session.ToolCall(tool="bash", at_ms=2,
                             command="perl -pi -e 's/a/b/' tmp/x"),
            session.ToolCall(tool="bash", at_ms=3, command="rm tmp/x"),
            session.ToolCall(tool="bash", at_ms=4,
                             command="python3 -c \"import subprocess; subprocess.run(['touch','x'])\""),
        ]
        sess = self._sess(plan, calls)
        reasons, _reads = accept._basic(plan, sess, GitView(self.repo.root), self.units, True)
        self.assertTrue(any("shell 里出现写文件动作" in r for r in reasons), reasons)

    def test_perl_module_switch_is_not_a_write(self):
        plan = self._plan(self._full_reads())
        calls = [session.ToolCall(tool="bash", at_ms=1,
                                  command="perl -Mstrict -e 'print 1'")]
        sess = self._sess(plan, calls)
        reasons, _reads = accept._basic(plan, sess, GitView(self.repo.root), self.units, True)
        self.assertFalse(any("shell 里出现写文件动作" in r for r in reasons), reasons)


if __name__ == "__main__":
    unittest.main()
