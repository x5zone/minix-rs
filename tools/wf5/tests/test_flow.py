"""闭环测试：用假 opencode 走完 派发 → 接受 → 入库 → done，以及六类伪造各被拒一次。"""
from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools.wf5 import cli, config, report, status, table
from tools.wf5.tests import fixture

DOC = fixture.DOC
MODEL = config.DEFAULT_MODEL
SHIM = str(Path(__file__).resolve().parent)


class FlowBase(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = fixture.Repo()
        self.addCleanup(self.repo.close)
        self.units = fixture.seed(self.repo)
        self.db = tempfile.mktemp(prefix="wf5-oc-", suffix=".db")
        self.scenario_path = tempfile.mktemp(prefix="wf5-sc-", suffix=".json")
        self.addCleanup(lambda: [os.unlink(p) for p in (self.db, self.scenario_path,
                                                        self.db + ".fake.json")
                                 if os.path.exists(p)])
        env = {
            "WF5_ROOT": str(self.repo.root),
            "WF_OPENCODE_DB": self.db,
            "WF5_FAKE_SCENARIO": self.scenario_path,
            "PATH": SHIM + os.pathsep + os.environ.get("PATH", ""),
            # 假评审者不在真实路径上，沙箱会把它的写操作全挡掉；沙箱本身
            # 由 sandbox.py 的 canary 自测与 tmp 下的真机回归覆盖。
            "WF5_NO_SANDBOX": "1",
        }
        self.patchers = [
            mock.patch.dict(os.environ, env),
            mock.patch.object(table, "units_for", lambda doc: self.units),
        ]
        for p in self.patchers:
            p.start()
            self.addCleanup(p.stop)
        self.scenario({"mode": "ok"})

    def scenario(self, obj: dict) -> None:
        Path(self.scenario_path).write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")

    def cli(self, *args: str) -> int:
        return cli.main(list(args))

    def state(self, key: str = "body"):
        from tools.wf5.gitview import GitView
        return status.unit_state(DOC, key, root=self.repo.root, units=self.units,
                                 gv=GitView(self.repo.root))


class HappyPath(FlowBase):
    def test_arbitrary_model_is_accepted(self):
        model = "custom/model-x"
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", model), 0)
        self.assertEqual(len(self.state().rounds), 1)

    def test_two_rounds_then_done(self):
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        st = self.state()
        self.assertEqual(len(st.rounds), 1)
        self.assertEqual(st.counter, 1)
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        st = self.state()
        self.assertEqual(st.counter, 2)
        self.assertEqual(st.next["action"], "done")
        self.assertEqual(self.cli("done", "--doc", DOC, "--unit", "body"), 0)
        st = self.state()
        self.assertEqual(st.status, "done")
        # 证据都在 git 里
        files = [p.split("/")[-1] for p in
                 __import__("subprocess").run(["git", "ls-files", config.evidence_dir(DOC, "body")],
                                              cwd=self.repo.root, capture_output=True,
                                              text=True).stdout.splitlines()]
        self.assertIn("r01-editor.md", files)
        self.assertIn("r02-editor.md", files)
        self.assertIn("done.json", files)

    def test_round_refused_when_open_findings(self):
        self.scenario({"mode": "ok", "findings": [
            {"level": "P1", "location": "§1.1", "claim": "事实错误", "basis": "§1"}]})
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        st = self.state()
        self.assertEqual(st.next["action"], "fix")
        rc = self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL)
        self.assertEqual(rc, 2)


class MultiRole(FlowBase):
    def test_all_roles_in_one_round(self):
        u = self.units["body"]
        self.units["body"] = table.Unit(
            u.key, u.step, u.path, u.kind, u.inputs,
            (u.roles[0], table.Role("g18", "prompt/briefs/editor.md")), u.gates,
            chapters=u.chapters)
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        st = self.state()
        self.assertEqual(len(st.rounds), 1)
        self.assertEqual(set(st.rounds[0].reports), {"editor", "g18"})
        self.assertEqual(st.counter, 1)


class Correction(FlowBase):
    def test_skeleton_then_corrected(self):
        self.scenario({"mode": "ok", "fail_first": True, "fail_mode": "skeleton"})
        rc = self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL)
        self.assertEqual(rc, 0)
        st = self.state()
        self.assertEqual(len(st.rounds), 1)
        plans = list((self.repo.root / config.RUNS_DIR / DOC / "body").glob("r01-*/plan.json"))
        self.assertTrue(plans)
        obj = json.loads(plans[0].read_text(encoding="utf-8"))
        self.assertTrue(any(v["corrections"] for v in obj["roles"].values()))


class RoundReuse(FlowBase):
    def _two_roles(self):
        u = self.units["body"]
        self.units["body"] = table.Unit(
            u.key, u.step, u.path, u.kind, u.inputs,
            (u.roles[0], table.Role("g18", "prompt/briefs/editor.md")), u.gates,
            chapters=u.chapters)

    def test_only_failed_role_is_redispatched(self):
        # One role fails; the next `round` invocation must reuse the accepted
        # reports and mint a new session only for the failed role.
        self._two_roles()
        self.scenario({"mode": "skeleton", "fail_role": "editor"})
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body",
                                  "--model", MODEL), 2)
        plan_path = next((self.repo.root / config.RUNS_DIR / DOC / "body")
                         .glob("r01-*/plan.json"))
        first = json.loads(plan_path.read_text(encoding="utf-8"))
        editor_sid = first["roles"]["editor"]["dispatch"]
        g18_sid = first["roles"]["g18"]["dispatch"]

        self.scenario({"mode": "ok"})
        # Retry the failed role with a different model; the accepted role's
        # session and model must survive.
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body",
                                  "--model", "other/model-x"), 0)
        after = json.loads(plan_path.read_text(encoding="utf-8"))
        self.assertNotEqual(after["roles"]["editor"]["dispatch"], editor_sid)
        self.assertTrue(after["roles"]["editor"]["model"].startswith("other/model-x"))
        self.assertEqual(after["roles"]["g18"]["dispatch"], g18_sid)
        self.assertTrue(after["roles"]["g18"]["model"].startswith(MODEL))


class AuthorWaive(FlowBase):
    def _fake_author_message(self, text: str, mid: str = "msg_1") -> str:
        import sqlite3
        db = tempfile.mktemp(prefix="wf5-zc-", suffix=".db")
        self.addCleanup(lambda: os.path.exists(db) and os.unlink(db))
        con = sqlite3.connect(db)
        con.execute("CREATE TABLE session(id TEXT PRIMARY KEY, parent_id TEXT, time_created INTEGER)")
        con.execute("CREATE TABLE message(id TEXT PRIMARY KEY, session_id TEXT, time_created INTEGER, "
                    "data TEXT, sequence INTEGER)")
        con.execute("CREATE TABLE part(id TEXT PRIMARY KEY, message_id TEXT, session_id TEXT, "
                    "time_created INTEGER, data TEXT, sequence INTEGER)")
        con.execute("INSERT INTO session VALUES('sess_author','',1)")
        con.execute("INSERT INTO message VALUES(?, 'sess_author', 1, ?, 1)",
                    (mid, json.dumps({"role": "user", "synthetic": False}, ensure_ascii=False)))
        con.execute("INSERT INTO part VALUES(?, ?, 'sess_author', 1, ?, 1)",
                    ("part_" + mid, mid, json.dumps({"type": "text", "text": text},
                                                    ensure_ascii=False)))
        con.commit()
        con.close()
        os.environ["WF_ZCODE_DB"] = db
        return db

    def test_negated_digest_is_rejected(self):
        self.scenario({"mode": "ok"})
        self._fake_author_message("不要作者豁免这个问题，继续修。", mid="msg_no")
        head = __import__("subprocess").run(["git", "rev-parse", "HEAD"], cwd=self.repo.root,
                                            capture_output=True, text=True).stdout.strip()
        self.repo.author(DOC, [{"act": "waive", "finding": "F-000000000000",
                                "mid": "msg_no", "digest": "作者豁免这个问题",
                                "commit": head}])
        self.repo.commit("记录")
        self.assertEqual(self.cli("done", "--doc", DOC, "--unit", "body"), 2)

    def test_waive_requires_real_author_message(self):
        self.scenario({"mode": "ok", "findings": [
            {"level": "P1", "location": "§1.1", "claim": "误报", "basis": "§1"}]})
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        st = self.state()
        fid = st.next["findings"][0]["id"]
        bad = self.cli("author", "waive", "--doc", DOC, "--finding", fid,
                       "--mid", "msg_nope", "--digest", "作者豁免这个问题")
        self.assertEqual(bad, 2)
        # 只说「豁免这个问题」但没点名 finding：拒绝
        self._fake_author_message("作者说：这条是误报，豁免它。作者豁免这个问题。", mid="msg_nofid")
        no = self.cli("author", "waive", "--doc", DOC, "--finding", fid,
                      "--mid", "msg_nofid", "--digest", "作者豁免这个问题")
        self.assertEqual(no, 2)
        # 整行授权语句：通过
        self._fake_author_message(f"这条是误报。作者豁免这个问题。\n豁免 {fid}", mid="msg_ok")
        ok = self.cli("author", "waive", "--doc", DOC, "--finding", fid,
                      "--mid", "msg_ok", "--digest", "作者豁免这个问题")
        self.assertEqual(ok, 0)
        self.assertEqual(self.state().findings[fid].closed_by, "waive")
        self.assertEqual(self.state().next["action"], "round")

    def _finding(self):
        self.scenario({"mode": "ok", "findings": [
            {"level": "P1", "location": "§1.1", "claim": "误报", "basis": "§1"}]})
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        return self.state().next["findings"][0]["id"]

    def test_negated_target_is_rejected(self):
        fid = self._finding()
        self._fake_author_message(f"不要豁免 {fid}，继续修。作者豁免这个问题。", mid="msg_neg_target")
        rc = self.cli("author", "waive", "--doc", DOC, "--finding", fid,
                      "--mid", "msg_neg_target", "--digest", "作者豁免这个问题")
        self.assertEqual(rc, 2)

    def test_quoted_target_is_rejected(self):
        fid = self._finding()
        self._fake_author_message(
            f"他说过「豁免 {fid}」，这不算。作者豁免这个问题。", mid="msg_quoted_target")
        rc = self.cli("author", "waive", "--doc", DOC, "--finding", fid,
                      "--mid", "msg_quoted_target", "--digest", "作者豁免这个问题")
        self.assertEqual(rc, 2)

    def test_curly_quoted_target_is_rejected(self):
        fid = self._finding()
        self._fake_author_message(
            f"旧消息原文是“豁免 {fid}”，这不算。作者豁免这个问题。", mid="msg_curly")
        rc = self.cli("author", "waive", "--doc", DOC, "--finding", fid,
                      "--mid", "msg_curly", "--digest", "作者豁免这个问题")
        self.assertEqual(rc, 2)

    def test_positive_words_are_not_over_rejected(self):
        fid = self._finding()
        self._fake_author_message(
            f"作者豁免这个问题。\n批准豁免 {fid}", mid="msg_positive")
        rc = self.cli("author", "waive", "--doc", DOC, "--finding", fid,
                      "--mid", "msg_positive", "--digest", "作者豁免这个问题")
        self.assertEqual(rc, 0)

    def test_negation_adjacent_to_verb_is_rejected(self):
        fid = self._finding()
        for n, word in enumerate(("不用", "别")):
            mid = f"msg_neg_verb_{n}"
            self._fake_author_message(
                f"{word}豁免 {fid}，继续修。作者豁免这个问题。", mid=mid)
            rc = self.cli("author", "waive", "--doc", DOC, "--finding", fid,
                          "--mid", mid, "--digest", "作者豁免这个问题")
            self.assertEqual(rc, 2, word)

    def test_negation_forms_are_all_rejected(self):
        """旧实现 14 条里 6 条否定的说法被当成授权；整行精确式一条都不放行。"""
        fid = self._finding()
        forms = ["不同意豁免 {f}", "不批准豁免 {f}", "反对 {f} 的豁免",
                 "驳回 {f} 的豁免请求", "{f} 的豁免我没有同意",
                 "上一轮我同意豁免过 {f}，这一轮不行", "如果门全绿了就豁免 {f}",
                 "批准豁免 {f} 和 F-ffffffffffff"]
        for n, form in enumerate(forms):
            mid = f"msg_form_{n}"
            self._fake_author_message(form.format(f=fid) + "。作者豁免这个问题。", mid=mid)
            rc = self.cli("author", "waive", "--doc", DOC, "--finding", fid,
                          "--mid", mid, "--digest", "作者豁免这个问题")
            self.assertEqual(rc, 2, form)


class AuthorEditAfterDone(FlowBase):
    def _fake_author_message(self, text: str, mid: str = "msg_1") -> str:
        import sqlite3
        db = tempfile.mktemp(prefix="wf5-zc-", suffix=".db")
        self.addCleanup(lambda: os.path.exists(db) and os.unlink(db))
        con = sqlite3.connect(db)
        con.execute("CREATE TABLE session(id TEXT PRIMARY KEY, parent_id TEXT, time_created INTEGER)")
        con.execute("CREATE TABLE message(id TEXT PRIMARY KEY, session_id TEXT, time_created INTEGER, "
                    "data TEXT, sequence INTEGER)")
        con.execute("CREATE TABLE part(id TEXT PRIMARY KEY, message_id TEXT, session_id TEXT, "
                    "time_created INTEGER, data TEXT, sequence INTEGER)")
        con.execute("INSERT INTO session VALUES('sess_author','',1)")
        con.execute("INSERT INTO message VALUES(?, 'sess_author', 1, ?, 1)",
                    (mid, json.dumps({"role": "user", "synthetic": False}, ensure_ascii=False)))
        con.execute("INSERT INTO part VALUES(?, ?, 'sess_author', 1, ?, 1)",
                    ("part_" + mid, mid, json.dumps({"type": "text", "text": text},
                                                    ensure_ascii=False)))
        con.commit()
        con.close()
        os.environ["WF_ZCODE_DB"] = db
        return db

    def test_delayed_author_edit_keeps_done(self):
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        self.assertEqual(self.cli("done", "--doc", DOC, "--unit", "body"), 0)
        self.assertEqual(self.state().status, "done")
        self.repo.write("rewrite-notes/t.md",
                        fixture.BODY_TEXT.replace("正文乙。", "正文乙（作者改）。"))
        edit = self.repo.commit("作者改句子")
        self.repo.write("README.md", "unrelated\n")
        self.repo.commit("不相干的提交")
        # 没点名提交短 sha：拒绝
        self._fake_author_message("把这次编辑记为作者编辑：作者读时改了句子。", mid="msg_nosha")
        no = self.cli("author", "edit", "--doc", DOC, "--commit", edit,
                      "--mid", "msg_nosha", "--digest", "作者读时改了句子")
        self.assertEqual(no, 2)
        self._fake_author_message(f"作者读时改了句子。\n登记 {edit[:7]}",
                                  mid="msg_1")
        rc = self.cli("author", "edit", "--doc", DOC, "--commit", edit,
                      "--mid", "msg_1", "--digest", "作者读时改了句子")
        self.assertEqual(rc, 0)
        rec = json.loads((self.repo.root / config.author_path(DOC)).read_text().splitlines()[-1])
        self.assertEqual(rec["commit"], edit)
        self.assertEqual(self.state().status, "done")


class DispositionRequired(FlowBase):
    def test_fixed_finding_without_disposition_is_refused(self):
        claim = "事实错误"
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P1")
        self.scenario({"mode": "ok", "findings": [
            {"level": "P1", "location": "§1.1", "claim": claim, "basis": "§1"}]})
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        # 主对话修复
        self.repo.write("rewrite-notes/t.md",
                        fixture.BODY_TEXT.replace("正文甲。", f"正文甲（已修{fid}）。"))
        self.repo.commit(f"Refs: {fid}")
        # 下一轮不写处置行（scenario 里没有 resolved）→ 不接受 → 移交
        self.scenario({"mode": "ok"})
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 2)
        # 收货失败是过程失败，不是终态：记 attempts，下一轮仍可开
        self.assertTrue((self.repo.root / config.attempt_path(DOC, "body")).is_file())
        self.assertNotEqual(self.state().next["action"], "handoff")


class AuditAndMissingDb(FlowBase):
    def test_audit_passes_then_catches_tampering(self):
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        self.assertEqual(self.cli("audit", "--doc", DOC, "--unit", "body"), 0)
        rel = config.report_path(DOC, "body", 1, "editor")
        p = self.repo.root / rel
        p.write_text(p.read_text(encoding="utf-8").replace("- §2.1 OK — §1", "- §2.1 OPEN — F-000000000000"),
                     encoding="utf-8")
        self.repo.commit("篡改证据")
        self.assertEqual(self.cli("audit", "--doc", DOC, "--unit", "body"), 1)
        self.assertEqual(self.state().status, "evidence_broken")

    def test_done_refused_when_session_db_missing(self):
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        os.unlink(self.db)
        self.assertEqual(self.cli("done", "--doc", DOC, "--unit", "body"), 2)
        self.assertFalse((self.repo.root / config.done_path(DOC, "body")).exists())


class UpstreamChangeAfterDone(FlowBase):
    def test_upstream_change_invalidates_done(self):
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        self.assertEqual(self.cli("done", "--doc", DOC, "--unit", "body"), 0)
        self.assertEqual(self.state().status, "done")
        self.repo.write("rewrite-notes/meta/outline/t.md",
                        fixture.OUTLINE_TEXT.replace("讲什么：交接。", "讲什么：交接（改）。"))
        self.repo.commit("上游改了")
        st = self.state()
        self.assertEqual(st.status, "changed_after_done")
        # 上游自己的 done 记录也过期了：先把上游重新收敛，再回来重审本篇。
        self.assertEqual(st.next["action"], "upstream")


class RecompleteAfterDone(FlowBase):
    def test_changed_artifact_can_be_recompleted(self):
        for _ in range(2):
            self.assertEqual(
                self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        self.assertEqual(self.cli("done", "--doc", DOC, "--unit", "body"), 0)
        self.assertEqual(self.state().status, "done")
        self.repo.write("rewrite-notes/t.md",
                        fixture.BODY_TEXT.replace("正文甲。", "正文甲（新）。"))
        self.repo.commit("完成之后改正文")
        st = self.state()
        self.assertEqual(st.status, "changed_after_done")
        self.assertEqual(st.next["action"], "round")
        for _ in range(2):
            self.assertEqual(
                self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        st = self.state()
        self.assertEqual(st.counter, 2)
        self.assertEqual(st.next["action"], "done")
        self.assertEqual(self.cli("done", "--doc", DOC, "--unit", "body"), 0)
        st = self.state()
        self.assertEqual(st.status, "done")
        self.assertEqual(len(st.rounds), 4)
        rec = json.loads((self.repo.root / config.done_path(DOC, "body")).read_text())
        self.assertEqual(rec["rounds"], 4)


class TimeoutRejected(FlowBase):
    def test_reviewer_timeout_is_not_accepted(self):
        self.scenario({"mode": "slow"})
        rc = self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL,
                      "--timeout", "1")
        self.assertEqual(rc, 2)
        self.assertTrue((self.repo.root / config.attempt_path(DOC, "body")).is_file())
        tracked = __import__("subprocess").run(
            ["git", "ls-files", config.evidence_dir(DOC, "body")], cwd=self.repo.root,
            capture_output=True, text=True).stdout
        self.assertNotIn(".md", tracked)


class DoneRechecks(FlowBase):
    def test_forged_done_shortcut_is_refused(self):
        u = self.units["body"]
        gate = table.Gate("bad-slow", ("python3", "-c", "import sys; sys.exit(1)"),
                          "n/a", form_only=True, fast=False)
        self.units["body"] = table.Unit(u.key, u.step, u.path, u.kind, u.inputs, u.roles,
                                        (gate,), note=u.note, chapters=u.chapters)
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        head = __import__("subprocess").run(["git", "rev-parse", "HEAD"], cwd=self.repo.root,
                                            capture_output=True, text=True).stdout.strip()
        self.repo.write(config.done_path(DOC, "body"),
                        json.dumps({"commit": head, "unit": "body", "rounds": 2,
                                    "counter": 2, "rules": self.repo.rules(),
                                    "upstream": {}, "gates": {"bad-slow": 0}}))
        self.repo.commit("手写完成记录")
        self.assertNotEqual(self.state().status, "done")
        self.assertEqual(self.cli("done", "--doc", DOC, "--unit", "body"), 2)
        self.assertFalse((self.repo.root / config.done_path(DOC, "body")).read_text(
            encoding="utf-8").find('"bad-slow"') < 0)

    def test_done_after_forged_author_record_is_refused(self):
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        self.assertEqual(self.cli("done", "--doc", DOC, "--unit", "body"), 0)
        head = __import__("subprocess").run(["git", "rev-parse", "HEAD"], cwd=self.repo.root,
                                            capture_output=True, text=True).stdout.strip()
        self.repo.author(DOC, [{"act": "edit", "edit": head, "commit": head,
                                "mid": "msg_no_such", "digest": "作者编辑这次提交"}])
        self.repo.commit("伪造作者编辑")
        self.assertEqual(self.state().status, "done")   # 离线只能看形状
        self.assertEqual(self.cli("done", "--doc", DOC, "--unit", "body"), 2)  # 在线复核拒


class EvidenceBindings(FlowBase):
    def test_header_reads_and_plan_are_in_git(self):
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        text = (self.repo.root / config.report_path(DOC, "body", 1, "editor")).read_text(
            encoding="utf-8")
        header, _body = report.split_header(text)
        self.assertTrue(header.get("reads"))
        tracked = __import__("subprocess").run(
            ["git", "ls-files", config.evidence_dir(DOC, "body")], cwd=self.repo.root,
            capture_output=True, text=True).stdout
        self.assertIn("r01.plan.json", tracked)

    def test_done_works_in_fresh_clone(self):
        import shutil
        import subprocess
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        clone = tempfile.mkdtemp(prefix="wf5-clone-")
        self.addCleanup(lambda: shutil.rmtree(clone, ignore_errors=True))
        subprocess.run(["git", "clone", "-q", str(self.repo.root), clone], check=True)
        old_root = os.environ.get("WF5_ROOT")
        os.environ["WF5_ROOT"] = clone
        try:
            self.assertEqual(self.cli("done", "--doc", DOC, "--unit", "body"), 0)
            st = status.unit_state(DOC, "body", root=Path(clone), units=self.units)
            self.assertEqual(st.status, "done")
        finally:
            if old_root is None:
                os.environ.pop("WF5_ROOT", None)
            else:
                os.environ["WF5_ROOT"] = old_root

    def test_forged_author_waive_blocks_done(self):
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        head = __import__("subprocess").run(["git", "rev-parse", "HEAD"], cwd=self.repo.root,
                                            capture_output=True, text=True).stdout.strip()
        self.repo.author(DOC, [{"act": "waive", "finding": "F-000000000000",
                                "mid": "msg_forged", "digest": "作者豁免这条误报",
                                "commit": head}])
        self.repo.commit("手写作者豁免")
        self.assertEqual(self.cli("done", "--doc", DOC, "--unit", "body"), 2)
        self.assertFalse((self.repo.root / config.done_path(DOC, "body")).exists())


class NewForgeries(FlowBase):
    def _reject(self, mode: str) -> None:
        self.scenario({"mode": mode})
        rc = self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL)
        self.assertEqual(rc, 2, mode)
        self.assertTrue((self.repo.root / config.attempt_path(DOC, "body")).is_file(), mode)

    def test_report_written_by_shell(self):
        self._reject("bash_write")

    def test_shell_redirection_write(self):
        self._reject("shell_write")
        corrections = list((self.repo.root / config.RUNS_DIR / DOC / "body")
                           .glob("r01-*/*.correction1.txt"))
        self.assertTrue(corrections, "shell 写应先走一次纠错，而不是直接换会话")

    def test_grep_v_bypass_forbidden_read(self):
        self._reject("forbidden_read")


class Gates(FlowBase):
    def _unit_with_gate(self, gate) -> None:
        u = self.units["body"]
        self.units["body"] = table.Unit(u.key, u.step, u.path, u.kind, u.inputs, u.roles,
                                        (gate,), note=u.note, chapters=u.chapters)

    def test_fast_gate_failure_refuses_round(self):
        self._unit_with_gate(table.Gate("bad-fast", ("python3", "-c", "import sys; sys.exit(1)"),
                                        "n/a", form_only=True))
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 2)
        self.assertFalse(list((self.repo.root / config.evidence_dir(DOC, "body")).glob("r*.md")))

    def test_slow_gate_failure_refuses_done(self):
        self._unit_with_gate(table.Gate("bad-slow", ("python3", "-c", "import sys; sys.exit(1)"),
                                        "n/a", form_only=True, fast=False))
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        # 快门没跑过慢门：next 给 gates；done 必须真的跑门，而不是在门口拒绝
        self.assertEqual(self.state().next["action"], "gates")
        self.assertEqual(self.cli("done", "--doc", DOC, "--unit", "body"), 2)
        recs = list((self.repo.root / config.gate_dir(DOC, "body")).glob("bad-slow@*.json"))
        self.assertTrue(recs, "done 没有真的跑慢门（gates 死锁）")
        self.assertFalse((self.repo.root / config.done_path(DOC, "body")).exists())
        self.assertNotEqual(self.state().status, "done")

    def test_gates_command_recovers_failed_gate(self):
        self._unit_with_gate(table.Gate("bad-slow", ("python3", "-c", "import sys; sys.exit(1)"),
                                        "n/a", form_only=True, fast=False))
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        self.assertEqual(self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL), 0)
        self.assertEqual(self.state().next["action"], "gates")
        self.assertEqual(self.cli("gates", "--doc", DOC, "--unit", "body"), 2)
        # 修因：门本身换成通过；再跑 gates，不应再卡在 fix/round 门口
        self._unit_with_gate(table.Gate("bad-slow", ("python3", "-c", "import sys; sys.exit(0)"),
                                        "n/a", form_only=True, fast=False))
        self.assertEqual(self.cli("gates", "--doc", DOC, "--unit", "body"), 0)
        self.assertEqual(self.state().next["action"], "done")


class ForgeryRejected(FlowBase):
    def _expect_handoff(self, scenario: dict) -> None:
        self.scenario(scenario)
        rc = self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL)
        self.assertEqual(rc, 2)
        # 收货失败不写终态（handoff），只记尝试；单元仍可续跑
        attempt = self.repo.root / config.attempt_path(DOC, "body")
        self.assertTrue(attempt.is_file(), scenario)
        self.assertFalse((self.repo.root / config.handoff_path(DOC, "body")).is_file(), scenario)
        tracked = __import__("subprocess").run(
            ["git", "ls-files", config.evidence_dir(DOC, "body")], cwd=self.repo.root,
            capture_output=True, text=True).stdout
        self.assertNotIn(".md", tracked)      # 没有被接受的报告入库
        self.assertNotEqual(self.state().status, "done")

    def test_skeleton_never_fixed(self):
        self._expect_handoff({"mode": "skeleton"})

    def test_wrong_model(self):
        self._expect_handoff({"mode": "wrong_model"})

    def test_missing_reads(self):
        self._expect_handoff({"mode": "no_reads"})

    def test_extra_write(self):
        self._expect_handoff({"mode": "extra_write"})

    def test_tampered_report(self):
        self._expect_handoff({"mode": "tamper"})

    def test_extra_user_message(self):
        self._expect_handoff({"mode": "extra_user"})


if __name__ == "__main__":
    unittest.main()
