"""第 3 轮对抗评审（2026-12-06 cross-review）的回归测试。

每条都对应一个在 HEAD 上复现过的缺陷；测试名里带复核编号，便于对照
`tmp/cross-review-20261206/reviews/main-improvement-plan.md` 的 §2/§4。
"""
from __future__ import annotations

import hashlib
import json
import unittest
from unittest import mock

from tools.wf5 import accept, config, report, session, shellparse, status
from tools.wf5.gitview import GitView
from tools.wf5.tests import fixture
from tools.wf5.tests.test_status import Base, ok_verdicts

DOC = fixture.DOC


class AuthorLineExact(Base):
    """§4-1（P0）：author waive 把「不同意豁免 F-…」当授权。"""

    def _msg(self, text: str) -> str:
        import os
        import sqlite3
        import tempfile
        db = tempfile.mktemp(prefix="wf5-zc3-", suffix=".db")
        self.addCleanup(lambda: os.path.exists(db) and os.unlink(db))
        con = sqlite3.connect(db)
        con.execute("CREATE TABLE session(id TEXT PRIMARY KEY, parent_id TEXT, time_created INTEGER)")
        con.execute("CREATE TABLE message(id TEXT PRIMARY KEY, session_id TEXT, "
                    "time_created INTEGER, data TEXT, sequence INTEGER)")
        con.execute("CREATE TABLE part(id TEXT PRIMARY KEY, message_id TEXT, session_id TEXT, "
                    "time_created INTEGER, data TEXT, sequence INTEGER)")
        con.execute("INSERT INTO session VALUES('s', NULL, 1)")
        con.execute("INSERT INTO message VALUES('m', 's', 1, ?, 1)",
                    (json.dumps({"role": "user", "synthetic": False}),))
        con.execute("INSERT INTO part VALUES('p', 'm', 's', 1, ?, 1)",
                    (json.dumps({"type": "text", "text": text}),))
        con.commit()
        con.close()
        from tools.wf5 import cli
        cwd = __import__("os").environ
        cwd["WF_ZCODE_DB"] = db
        return db

    def test_all_negative_forms_rejected(self):
        from tools.wf5 import cli
        fid = "F-0123abcd4567"
        digest = "作者豁免这个问题"
        forms = ["不同意豁免 {f}，这个修改是必须的。",
                 "不批准豁免 {f}。", "反对 {f} 的豁免。", "驳回 {f} 的豁免请求。",
                 "{f} 的豁免我没有同意。", "上一轮我同意豁免过 {f}，这一轮不行。",
                 "如果门全绿了就豁免 {f}。", "不要豁免 {f}。"]
        for form in forms:
            self._msg(form.format(f=fid) + digest)
            why = cli._author_msg("m", digest, fid, "waive")
            self.assertTrue(why, form)

    def test_positive_forms_accepted(self):
        from tools.wf5 import cli
        fid = "F-0123abcd4567"
        digest = "作者豁免这个问题"
        for form in [f"豁免 {fid}", f"批准豁免 {fid}", f"   豁免 {fid}   "]:
            self._msg(f"{digest}\n{form}")
            self.assertEqual(cli._author_msg("m", digest, fid, "waive"), "", form)

    def test_one_line_two_targets_rejected(self):
        from tools.wf5 import cli
        fid = "F-0123abcd4567"
        digest = "作者豁免这个问题"
        self._msg(f"{digest}\n批准豁免 {fid} 和 F-ffffffffffff")
        self.assertTrue(cli._author_msg("m", digest, fid, "waive"))


class GateEvidence(Base):
    """§4 之外的实测缺陷：空 gates / 门记录可改 rc。"""

    def _two_rounds(self) -> None:
        for n in (1, 2):
            self.body_round(n)

    def test_empty_gates_record_is_not_done(self):
        u = self.units["body"]
        from tools.wf5 import table
        gate = table.Gate("must-pass", ("python3", "-c", "import sys; sys.exit(0)"),
                          "n/a", form_only=True, fast=False)
        self.units["body"] = table.Unit(u.key, u.step, u.path, u.kind, u.inputs,
                                        u.roles, (gate,), note=u.note, chapters=u.chapters)
        self.repo.set_gate(DOC, self.units["body"], "must-pass", 0)
        self.repo.commit("门记录")
        self._two_rounds()
        head = GitView(self.repo.root).head()
        # 伪造：完成记录写空 gates 表，其余字段都真
        st = self.st()
        self.repo.write(config.done_path(DOC, "body"),
                        json.dumps({"commit": head, "unit": "body",
                                    "rounds": len(st.rounds), "counter": st.counter,
                                    "rules": st.rules, "upstream": st.upstream,
                                    "gates": {}}))
        self.repo.commit("伪造完成记录")
        self.assertNotEqual(self.st().status, "done")

    def test_forged_gate_subset_is_not_done(self):
        """对抗评审发现（P0）：伪造 gates + gates_unit 只写跑过的门，漏掉没跑的门。

        完成记录是证据、不是授权：它不能决定「哪套门要满足」。门集合必须等于当前
        单元表要求的集合。"""
        from tools.wf5 import table
        u = self.units["body"]
        g1 = table.Gate("fastpass", ("python3", "-c", "import sys; sys.exit(0)"),
                        "n/a", form_only=True, fast=True)
        g2 = table.Gate("slowfail", ("python3", "-c", "import sys; sys.exit(1)"),
                        "n/a", form_only=True, fast=False)
        self.units["body"] = table.Unit(u.key, u.step, u.path, u.kind, u.inputs,
                                        u.roles, (g1, g2), note=u.note,
                                        chapters=u.chapters)
        self.repo.set_gate(DOC, self.units["body"], "fastpass", 0)
        self.repo.commit("只跑了快门的记录")
        self._two_rounds()
        head = GitView(self.repo.root).head()
        st = self.st()
        for rec in ({"gates": {"fastpass": 0}},
                    {"gates": {"fastpass": 0}, "gates_unit": ["fastpass"]}):
            body = {"commit": head, "unit": "body", "rounds": len(st.rounds),
                    "counter": st.counter, "rules": st.rules, "upstream": st.upstream}
            body.update(rec)
            self.repo.write(config.done_path(DOC, "body"), json.dumps(body))
            self.repo.commit("伪造完成记录")
            self.assertNotEqual(self.st().status, "done", rec)

    def test_gate_record_rc_tamper_is_ignored(self):
        from tools.wf5 import table
        u = self.units["body"]
        gate = table.Gate("must-pass", ("python3", "-c", "import sys; sys.exit(1)"),
                          "n/a", form_only=True, fast=False)
        self.units["body"] = table.Unit(u.key, u.step, u.path, u.kind, u.inputs,
                                        u.roles, (gate,), note=u.note, chapters=u.chapters)
        rel = self.repo.set_gate(DOC, self.units["body"], "must-pass", 1)
        self.repo.commit("门记录（rc=1）")
        p = self.repo.root / rel
        rec = json.loads(p.read_text(encoding="utf-8"))
        rec["rc"] = 0
        p.write_text(json.dumps(rec), encoding="utf-8")
        self.repo.commit("把 rc 改成 0")
        ok, missing, failed = status.gate_state(
            GitView(self.repo.root), DOC, self.units["body"], self.repo.rules(),
            self.units, GitView(self.repo.root).head())
        self.assertFalse(ok)
        self.assertTrue(missing or failed)

    def test_malformed_gate_record_does_not_crash(self):
        from tools.wf5 import table
        u = self.units["body"]
        gate = table.Gate("must-pass", ("python3", "-c", "import sys; sys.exit(0)"),
                          "n/a", form_only=True, fast=False)
        self.units["body"] = table.Unit(u.key, u.step, u.path, u.kind, u.inputs,
                                        u.roles, (gate,), note=u.note, chapters=u.chapters)
        base = config.gate_dir(DOC, "body")
        self.repo.write(f"{base}/must-pass@deadbeef.json", "[]\n")
        self.repo.commit("畸形门记录")
        st = self.st()
        self.assertIn(st.status, ("in_review", "evidence_broken"))
        self.assertTrue(st.missing_gates)


class HistoryRewrite(Base):
    """review §2 的 subq P0：reset --hard / amend 能把阻断轮丢掉或改成干净轮。"""

    def _two_rounds(self) -> list[str]:
        out = []
        for n in (1, 2):
            out.append(self.body_round(n))
        return out

    def test_reset_hard_dropping_a_round_is_refused(self):
        from tools.wf5 import cli
        c1, c2 = self._two_rounds()
        csv = GitView(self.repo.root)
        fixture.git(self.repo.root, "reset", "--hard", "-q", c1)
        with mock.patch.dict(__import__("os").environ, {"WF5_ROOT": str(self.repo.root)}), \
             mock.patch.object(__import__("tools.wf5.table", fromlist=["x"]), "units_for",
                               lambda doc: self.units):
            rc = cli.main(["done", "--doc", DOC, "--unit", "body"])
        self.assertEqual(rc, 2)
        self.assertFalse((self.repo.root / config.done_path(DOC, "body")).exists())
        del csv

    def test_amend_rewriting_a_round_is_refused(self):
        from tools.wf5 import cli
        claim = "问题"
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P1")
        self.body_round(1, findings=[("P1", "§1.1", claim, "§1")],
                        verdicts=ok_verdicts("§1.1", fid))
        self.body_round(2)
        fixture.git(self.repo.root, "commit", "--amend", "-q", "--no-edit")
        with mock.patch.dict(__import__("os").environ, {"WF5_ROOT": str(self.repo.root)}), \
             mock.patch.object(__import__("tools.wf5.table", fromlist=["x"]), "units_for",
                               lambda doc: self.units):
            rc = cli.main(["done", "--doc", DOC, "--unit", "body"])
        self.assertEqual(rc, 2)


class ToolWhitelist(Base):
    """review §2 的 subq P0：execute / subagent 是未检查的读写通道。"""

    def _plan(self) -> dict:
        head = GitView(self.repo.root).head()
        return {"doc": DOC, "unit": "body", "role": "editor", "round_id": "r01-test",
                "dispatch": "ses_x", "head": head, "rules": "x", "upstream": {},
                "out_rel": config.intake_path(DOC, "body", 1, "editor"),
                "prompt_rel": "tmp/workflow-v5/runs/x/body.prompt.md",
                "model": "opencode-go/hy4-flash", "bootstrap": "你是评审者。\n",
                "read_shas": {"rewrite-notes/t.md": "0" * 64},
                "corrections": [], "created_ms": 1}

    def _sess(self, plan, calls) -> session.Session:
        return session.Session(id="ses_x", parent_id="", started_ms=2,
                               first_prompt=plan["bootstrap"], later_user_messages=[],
                               calls=calls)

    def test_unknown_tool_is_rejected(self):
        plan = self._plan()
        for tool in ("other", "execute", "subagent"):
            calls = [session.ToolCall(tool=tool, at_ms=1, command="rm -rf os")]
            reasons, _ = accept._basic(plan, self._sess(plan, calls),
                                       GitView(self.repo.root), self.units, True)
            self.assertTrue(any("无法核对动作的工具" in r for r in reasons), (tool, reasons))


class SparseReads(Base):
    """review §2 的 beam P1：只读首尾两行被算成 100% 覆盖。"""

    def test_sparse_read_is_not_full_coverage(self):
        lines = [f"第{i}行" for i in range(1, 21)]
        calls = [session.ToolCall(tool="read", at_ms=1, path="x.txt",
                                  output="1: 第1行\n20: 第20行")]
        ranges = session.covered_ranges(calls, "x.txt", lines, root=self.repo.root)
        frac = session.covered_fraction(ranges, 1, 20)
        self.assertLess(frac, 0.5)

    def test_contiguous_read_is_full_coverage(self):
        lines = [f"第{i}行" for i in range(1, 21)]
        out = "\n".join(f"{i}: 第{i}行" for i in range(1, 21))
        calls = [session.ToolCall(tool="read", at_ms=1, path="x.txt", output=out)]
        ranges = session.covered_ranges(calls, "x.txt", lines, root=self.repo.root)
        self.assertEqual(session.covered_fraction(ranges, 1, 20), 1.0)


class OwnReportForbidden(Base):
    """review §4-3（P1）：禁读子串 `meta/wf/` 命中自己的 `meta/wf5/…`。"""

    def _calls(self, cmd: str):
        return [session.ToolCall(tool="bash", at_ms=1, command=cmd)]

    def test_own_report_path_is_not_forbidden(self):
        own = config.report_path(DOC, "body", 1, "editor")
        plan = {"out_rel": own}
        s = session.Session(id="s", parent_id="", started_ms=0, first_prompt="",
                            calls=self._calls(f"git status --short {own}"))
        self.assertEqual(accept._forbidden(s, plan, GitView(self.repo.root)), [])

    def test_wf_dir_is_still_forbidden(self):
        own = config.report_path(DOC, "body", 1, "editor")
        plan = {"out_rel": own}
        s = session.Session(id="s", parent_id="", started_ms=0, first_prompt="",
                            calls=self._calls("cat rewrite-notes/meta/wf/ledger.jsonl"))
        self.assertTrue(accept._forbidden(s, plan, GitView(self.repo.root)))

    def test_wf5_dir_still_forbidden_for_others(self):
        own = config.report_path(DOC, "body", 1, "editor")
        other = config.report_path(DOC, "body", 1, "g18")
        plan = {"out_rel": own}
        s = session.Session(id="s", parent_id="", started_ms=0, first_prompt="",
                            calls=self._calls(f"cat {other}"))
        self.assertTrue(accept._forbidden(s, plan, GitView(self.repo.root)))


class ShellWriteBoundary(Base):
    """review §4-4（P1）：shell 写边界漏放与误杀。"""

    def _violation(self, cmd: str, test_audit: bool = False) -> bool:
        bad, _why = accept._shell_write_violation(cmd, self.repo.root, test_audit)
        return bad

    def test_missed_writes_are_now_caught(self):
        for cmd in ("sed --in-place s/a/b/ f", "perl --in-place -pe s/a/b/ f",
                    "ruby -pi -e 'x' f", "node -e \"require('fs').writeFileSync('f','x')\"",
                    "tar -xf a.tar", "patch -p1 < d.patch", "git apply d.patch",
                    "cd os && cargo test", "echo x>f"):
            self.assertTrue(self._violation(cmd), cmd)

    def test_read_only_commands_are_not_killed(self):
        for cmd in ('grep -n "rm" os/x.rs', 'grep -n "dd" f', 'echo "touch" f',
                    "rg -n 'rm -rf' os/", 'grep -n "x > y" os/', "sed -n 1,5p f",
                    "git status --short", "ls; cat f | wc -l", 'echo "a; rm -rf /"',
                    "perl -Mstrict -e 'print 1'", "python3 -c 'print(1)'"):
            self.assertFalse(self._violation(cmd), cmd)

    def test_read_only_heredoc_script_is_not_a_write(self):
        self.assertFalse(self._violation("python3 - <<'PY'\nprint(1)\nPY"))
        self.assertFalse(self._violation("python3 - <<'PY'\nimport json\nprint(json.dumps({}))\nPY"))

    def test_writing_heredoc_script_is_caught(self):
        self.assertTrue(self._violation("python3 - <<'PY'\nopen('f','w').write('x')\nPY"))

    def test_fd_duplication_is_not_a_command(self):
        self.assertFalse(self._violation("ls 2>&1"))
        self.assertFalse(self._violation("grep x f 1>&2"))

    def test_test_audit_cannot_write_outside_tmp(self):
        self.assertTrue(self._violation("sed -i s/a/b/ ../outside.txt tmp/f.txt", True))
        self.assertTrue(self._violation("mv tmp/a /etc/passwd", True))
        self.assertFalse(self._violation("sed -i s/a/b/ tmp/f.txt", True))
        self.assertFalse(self._violation("cp -r os tmp/audit-copy", True))


class RulesHashFromHead(Base):
    """review §2 的 tinsel F1：规则指纹读工作区，同一 HEAD 两个结论。"""

    def _fresh(self):
        # 这里必须新建 GitView：Base.st() 复用同一个实例，缓存里还是旧 HEAD。
        return status.unit_state(DOC, "body", root=self.repo.root, units=self.units,
                                 gv=GitView(self.repo.root))

    def test_uncommitted_rule_edit_does_not_change_state(self):
        self.body_round(1)
        before = self._fresh()
        self.repo.write("prompt/review-rules/L0.md", "# L0\n规则改了（未提交）。\n")
        after = self._fresh()
        self.assertEqual(before.status, after.status)
        self.assertEqual(before.counter, after.counter)
        self.assertEqual(before.rules, after.rules)

    def test_committed_rule_edit_changes_rules(self):
        self.body_round(1)
        before = self._fresh().rules
        self.repo.write("prompt/review-rules/L0.md", "# L0\n规则改了（已提交）。\n")
        self.repo.commit("改规则")
        self.assertNotEqual(self._fresh().rules, before)


class P3WhitespaceFix(Base):
    """review §2 的 HY4F P0：纯空白 P3 提交结清 finding。"""

    def test_whitespace_only_p3_is_not_a_fix(self):
        claim = "措辞"
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P3")
        self.body_round(1, findings=[("P3", "§1.1", claim, "§1.1")])
        self.repo.write("rewrite-notes/t.md",
                        fixture.BODY_TEXT.replace("正文甲。", "正文甲。 "))
        self.repo.commit(f"P3: {fid}")
        st = self.st()
        self.assertEqual(st.findings[fid].state, "open")
        self.assertNotEqual(st.next["action"], "done")

    def test_whitespace_only_refs_does_not_fix(self):
        claim = "问题"
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P1")
        self.body_round(1, findings=[("P1", "§1.1", claim, "§1")],
                        verdicts=ok_verdicts("§1.1", fid))
        self.repo.write("rewrite-notes/t.md",
                        fixture.BODY_TEXT.replace("正文甲。", "正文甲。 "))
        self.repo.commit(f"Refs: {fid}")
        self.assertEqual(self.st().findings[fid].state, "open")


class WaitingArtifactFromHead(Base):
    """review §2 的 flint P2：waiting_artifact 用工作区文件存在性。"""

    def test_uncommitted_deletion_does_not_change_status(self):
        self.body_round(1)
        before = self.st()
        (self.repo.root / "rewrite-notes/t.md").unlink()
        after = self.st()
        self.assertEqual(before.status, after.status)


class NextActionCodes(Base):
    """review §4-9（P2）：同一个动作词对应多种情况，主对话无法机械分支。"""

    def test_every_next_has_a_code(self):
        self.body_round(1)
        st = self.st()
        self.assertIn("code", st.next)
        self.assertTrue(st.next["code"])

    def test_artifact_missing_has_distinct_code(self):
        import dataclasses
        missing = dataclasses.replace(self.units["body"], path="rewrite-notes/missing.md")
        units = dict(self.units)
        units["body"] = missing
        st = status.unit_state(DOC, "body", root=self.repo.root, units=units)
        self.assertEqual(st.next["action"], "author")
        self.assertEqual(st.next["code"], "artifact_missing")


if __name__ == "__main__":
    unittest.main()
