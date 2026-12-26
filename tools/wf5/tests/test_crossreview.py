"""第 3 轮对抗评审（2026-12-06 cross-review）的回归测试。

每条都对应一个在 HEAD 上复现过的缺陷；测试名里带复核编号，便于对照
`tmp/cross-review-20261206/reviews/main-improvement-plan.md` 的 §2/§4。
"""
from __future__ import annotations

import hashlib
import json
import unittest
from unittest import mock

from tools.wf5 import accept, config, prompt, report, session, shellparse, status, table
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

    def test_failed_tool_call_is_not_a_write_violation(self):
        # D01 code r16（2026-12-08）实测：deepseek-v4.1-flash 把 write 的 path
        # 参数写成 password，opencode 报 status=error/executed=false，调用从未
        # 发生；旧实现仍把它算作「用了无法核对动作的工具」，整轮白跑。
        # 未执行的调用没有读写边界问题；真正执行的调用仍按 tool 名检查。
        plan = self._plan()
        for status in ("error",):
            calls = [session.ToolCall(tool="other", at_ms=1,
                                      command="rm -rf os", status=status)]
            reasons, _ = accept._basic(plan, self._sess(plan, calls),
                                       GitView(self.repo.root), self.units, True)
            self.assertFalse(any("无法核对动作的工具" in r for r in reasons), reasons)

    def test_failed_unknown_tool_without_status_is_still_rejected(self):
        # 负对照：status 缺失的 other 仍是未检查的读写通道，必须继续拒。
        plan = self._plan()
        calls = [session.ToolCall(tool="other", at_ms=1, command="rm -rf os")]
        reasons, _ = accept._basic(plan, self._sess(plan, calls),
                                   GitView(self.repo.root), self.units, True)
        self.assertTrue(any("无法核对动作的工具" in r for r in reasons), reasons)

    def test_relative_target_is_resolved_against_the_call_workdir(self):
        # D01 code r17（2026-12-08）实测：引擎的任务说明教 test-audit 在实验副本
        # 的 os/ 里跑 `TMPDIR=$PWD/../tmp cargo test --target-dir ../target`，
        # 旧判定只找字面量 `tmp/`，11 条命令全被判越界、整轮作废。
        plan = self._plan()
        plan["role"] = "test-audit"
        audit_os = self.repo.root / "tmp/workflow-v5/runs/x/audit/os"
        calls = [session.ToolCall(
            tool="bash", at_ms=1, status="completed",
            workdir=str(audit_os),
            command='TMPDIR="$PWD/../tmp" cargo test -p minix-boot '
                    "--target-dir ../target -q")]
        reasons, _ = accept._basic(plan, self._sess(plan, calls),
                                   GitView(self.repo.root), self.units, True)
        self.assertFalse(any("写文件动作" in r for r in reasons), reasons)

    def test_relative_target_outside_tmp_is_still_rejected(self):
        # 负对照：同一个 `../target` 在仓库根下跑就是真的写到 tmp 之外。
        plan = self._plan()
        plan["role"] = "test-audit"
        calls = [session.ToolCall(
            tool="bash", at_ms=1, status="completed",
            workdir=str(self.repo.root),
            command="cargo test -p minix-boot --target-dir ../target")]
        reasons, _ = accept._basic(plan, self._sess(plan, calls),
                                   GitView(self.repo.root), self.units, True)
        self.assertTrue(any("写文件动作" in r for r in reasons), reasons)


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

    def test_excluding_a_forbidden_dir_is_not_reading_it(self):
        # D01 code r19（2026-12-08）实测：评审者用 `--glob '!…meta/wf5/**'`
        # **排除**禁读目录做只读扫描，旧版只摘掉第一个 `!` 参数，剩下的仍被判
        # 「访问了禁读路径」，整轮作废。
        own = config.report_path(DOC, "body", 1, "editor")
        plan = {"out_rel": own}
        cmd = ("rg -n \"SUBTRACTION-TABLE\" "
               "--glob '!rewrite-notes/meta/wf5/**' "
               "--glob '!rewrite-notes/meta/wf/**' .")
        s = session.Session(id="s", parent_id="", started_ms=0, first_prompt="",
                            calls=self._calls(cmd))
        self.assertEqual(accept._forbidden(s, plan, GitView(self.repo.root)), [])

    def test_exclusion_does_not_hide_a_real_read(self):
        # 负对照：排除写法不能替真正读禁读目录的路径打掩护。
        own = config.report_path(DOC, "body", 1, "editor")
        plan = {"out_rel": own}
        cmd = ("rg -n x --glob '!rewrite-notes/meta/wf/**' "
               "rewrite-notes/meta/wf5/")
        s = session.Session(id="s", parent_id="", started_ms=0, first_prompt="",
                            calls=self._calls(cmd))
        self.assertTrue(accept._forbidden(s, plan, GitView(self.repo.root)))


class ShellWriteBoundary(Base):
    """review §4-4（P1）：shell 写边界漏放与误杀。"""

    def _violation(self, cmd: str, test_audit: bool = False) -> bool:
        bad, _why = accept._shell_write_violation(cmd, self.repo.root, test_audit)
        return bad

    def test_writes_that_can_land_in_a_forbidden_area_are_caught(self):
        # 判据是「能不能落地」：仓库/`/tmp` 写不进去由沙箱挡，静态层不再重复拒；
        # 能写进去却不属于本角色的（intake 下别人的报告、会话库）必须拒。
        dest = "tmp/workflow-v5/intake/other.md"
        for cmd in (f"sed --in-place s/a/b/ {dest}", "perl --in-place -pe s/a/b/ f",
                    "ruby -pi -e 'x' f", "node -e \"require('fs').writeFileSync('f','x')\"",
                    "tar -xf a.tar -C tmp/workflow-v5/intake", "patch -p1 < d.patch",
                    "git apply d.patch", "cd os && cargo test", f"echo x>{dest}"):
            self.assertTrue(self._violation(cmd), cmd)
        # 同一批写法写到写不进去的地方：沙箱负责挡，静态层放过（r37 的 /tmp 误杀）
        self.assertFalse(self._violation("echo x>/tmp/named_refs.txt"))
        self.assertFalse(self._violation("sed --in-place s/a/b/ f"))

    def test_read_only_commands_are_not_killed(self):
        for cmd in ('grep -n "rm" os/x.rs', 'grep -n "dd" f', 'echo "touch" f',
                    "rg -n 'rm -rf' os/", 'grep -n "x > y" os/', "sed -n 1,5p f",
                    "git status --short", "ls; cat f | wc -l", 'echo "a; rm -rf /"',
                    "perl -Mstrict -e 'print 1'", "python3 -c 'print(1)'",
                    "fdtdump os/x.dtb", "fdtget os/x.dtb /memory"):
            self.assertFalse(self._violation(cmd), cmd)

    def test_read_only_heredoc_script_is_not_a_write(self):
        self.assertFalse(self._violation("python3 - <<'PY'\nprint(1)\nPY"))
        self.assertFalse(self._violation("python3 - <<'PY'\nimport json\nprint(json.dumps({}))\nPY"))

    def test_writing_heredoc_script_is_caught(self):
        self.assertTrue(self._violation("python3 - <<'PY'\nopen('f','w').write('x')\nPY"))

    def test_fd_duplication_is_not_a_command(self):
        self.assertFalse(self._violation("ls 2>&1"))
        self.assertFalse(self._violation("grep x f 1>&2"))

    def test_test_audit_cannot_write_into_another_roles_area(self):
        self.assertTrue(self._violation(
            "sed -i s/a/b/ tmp/workflow-v5/intake/other.md tmp/f.txt", True))
        self.assertTrue(self._violation(
            "mv tmp/a ~/.local/share/opencode/opencode.db", True))
        self.assertFalse(self._violation("sed -i s/a/b/ tmp/f.txt", True))
        # 这条断言的是「写边界只按目标路径判」：cp 的目标在 tmp/ 下就算合法。
        # 复制哪些内容、排不排除构建产物由任务说明约束（见 test_audit_dir.py），
        # 不在写边界这一层管（写边界只管路径，不管体积）。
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


class AdversarialFalseKills(Base):
    """对抗评审（false-kill 角度）发现的误杀。"""

    def _violation(self, cmd: str, test_audit: bool = False) -> bool:
        bad, _why = accept._shell_write_violation(cmd, self.repo.root, test_audit)
        return bad

    def test_dev_null_redirect_is_not_a_write(self):
        for cmd in ("grep -rn foo . 2>/dev/null", "rg foo src/ 2>/dev/null",
                    "find . -name '*.rs' 2>/dev/null", "git status 2>/dev/null"):
            self.assertFalse(self._violation(cmd), cmd)
        # 写不进的目录由沙箱挡住，静态层放过；写进 intake（他人报告）仍拒
        self.assertFalse(self._violation("cargo test -p x > tmp/y.log 2>&1"))
        self.assertTrue(self._violation(
            "cargo test -p x > tmp/workflow-v5/intake/other.md 2>&1"))
        self.assertFalse(self._violation("cargo test -p x > tmp/y.log 2>&1", test_audit=True))

    def test_awk_comparison_and_alternation_are_read_only(self):
        for cmd in ("awk -F'|' '{print $2}' f", "awk '$3 > 100' f", "awk '/a|b/' f"):
            self.assertFalse(self._violation(cmd), cmd)
        self.assertTrue(self._violation("awk '{print > \"out\"}' f"))

    def test_git_global_options_before_subcommand(self):
        for cmd in ("git -C . log -1", "git -c core.pager=cat log -1",
                    "git --no-pager log -1"):
            self.assertFalse(self._violation(cmd), cmd)

    def test_xargs_and_find_exec_read_only(self):
        for cmd in ("xargs -0 grep -l foo", "find . -name '*.rs' -exec grep -l x {} +"):
            self.assertFalse(self._violation(cmd), cmd)
        self.assertTrue(self._violation("find . -name '*.rs' -exec rm {} \\;"))

    def test_read_only_heredoc_with_open_is_accepted(self):
        body = "import json\nprint(json.load(open('x.json')))\n"
        self.assertFalse(self._violation("python3 - <<'PY'\n" + body + "PY"))
        self.assertFalse(self._violation("python3 -c \"open('x').read()\""))
        self.assertTrue(self._violation("python3 -c \"open('x','w')\""))
        self.assertTrue(self._violation("python3 -c \"open('x', mode='a')\""))

    def test_quoted_sed_range_counts_as_a_read(self):
        lines = [f"L{i}" for i in range(1, 21)]
        out = "\n".join(lines)
        for cmd in ("sed -n '1,20p' f", "sed -n 1,20p f", "head -20 f", "head -n 20 f",
                    "tail -20 f"):
            calls = [session.ToolCall(tool="bash", at_ms=1, command=cmd, output=out)]
            ranges = session.covered_ranges(calls, "f", lines, root=self.repo.root)
            self.assertEqual(session.covered_fraction(ranges, 1, 20), 1.0, cmd)

    def test_identity_error_markers_match_accept_errors(self):
        from tools.wf5 import cli as cli_mod
        for msg in ("模型与本轮指定不一致：回复用了 a/b；本轮指定 c/d",
                    "思考深度与本轮指定不一致：回复的 variant 是 low；本轮指定 high",
                    "会话里没有可核对的模型回复（无法确认这一轮真跑过）"):
            self.assertTrue(any(m in msg for m in cli_mod.NO_CORRECT_MARKERS), msg)
        # E1：shell 写与未知工具先给一次可照抄的纠错，不再直接换会话。
        for msg in ("shell 里出现写文件动作：重定向写入 x",
                    "用了无法核对动作的工具（execute）：只接受 read、grep"):
            self.assertFalse(any(m in msg for m in cli_mod.NO_CORRECT_MARKERS), msg)


class AdversarialDeadlocks(Base):
    """对抗评审发现的死路：每一种终态都必须有作者出口。"""

    def test_unhandoff_offers_a_path_when_rounds_are_exhausted(self):
        """轮数用尽时 `unhandoff` 必须可执行——以前它只认 handoff.json，
        而轮数用尽从不写 handoff.json，于是这条状态永远没有作者出口。"""
        from tools.wf5 import cli as cli_mod
        import os as osmod
        import sqlite3
        import tempfile
        db = tempfile.mktemp(prefix="wf5-zc4-", suffix=".db")
        self.addCleanup(lambda: osmod.path.exists(db) and osmod.unlink(db))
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
                    (json.dumps({"type": "text", "text": "恢复 body"}),))
        con.commit()
        con.close()
        # 一轮带阻断项：轮数达到预算（1），计数器为 0 → rounds_exhausted。
        # patch 必须罩住 unhandoff 调用：它读的是同一个模块级常量。
        budget = mock.patch.object(config, "ROUNDS_MAX", 1)
        budget.start()
        self.addCleanup(budget.stop)
        claim = "问题"
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P1")
        self.body_round(1, findings=[("P1", "§1.1", claim, "§1")],
                        verdicts=ok_verdicts("§1.1", fid))
        st = self.st()
        # 轮数到预算 + 有阻断项：next 可选 fix 或 rounds_exhausted（两者都在死路里）
        self.assertIn(st.next["code"], ("open_findings", "rounds_exhausted", "confirm_fixed"))
        self.assertGreaterEqual(len(st.rounds), 1)
        with mock.patch.dict(osmod.environ, {"WF_ZCODE_DB": db,
                                            "WF5_ROOT": str(self.repo.root)}), \
             mock.patch.object(__import__("tools.wf5.table", fromlist=["x"]),
                               "units_for", lambda doc: self.units):
            rc = cli_mod.main(["unhandoff", "--doc", DOC, "--unit", "body", "--mid", "m"])
        self.assertEqual(rc, 0, "轮数用尽时必须能 unhandoff")
        st = self.st()
        self.assertEqual(st.errors, [])
        self.assertNotEqual(st.next["code"], "rounds_exhausted")

    def test_unhandoff_resume_with_short_unit_name_is_not_broken_evidence(self):
        """`恢复 fact` 只有 7 个字符；旧代码把它当「摘要串太短」，整篇判证据损坏。"""
        head = GitView(self.repo.root).head()
        for key in ("fact", "code", "seam", "ch7"):
            self.repo.write(config.author_path(DOC), json.dumps(
                {"act": "resume", "unit": key, "mid": "m1", "digest": f"恢复 {key}",
                 "commit": head}) + "\n")
            self.repo.commit(f"resume {key}")
            st = status.unit_state(DOC, "body", root=self.repo.root, units=self.units)
            self.assertEqual(st.errors, [], key)


class AdversarialFakeCompletion(Base):
    """对抗评审（fake-completion 角度）发现的绕过。每条都有 reproducer。"""

    def test_zero_width_char_fix_is_not_substantive(self):
        claim = "问题"
        fid = report.finding_id(DOC, "body", 1, "editor", "§1.1", claim, "P1")
        self.body_round(1, findings=[("P1", "§1.1", claim, "§1")],
                        verdicts=ok_verdicts("§1.1", fid))
        self.repo.write("rewrite-notes/t.md",
                        fixture.BODY_TEXT.replace("正文甲。", "正文甲。\u200b"))
        self.repo.commit(f"Refs: {fid}")
        self.assertEqual(self.st().findings[fid].state, "open")

    def test_evil_merge_is_substantive(self):
        from tools.wf5 import status as status_mod
        c0 = GitView(self.repo.root).head()
        fixture.git(self.repo.root, "checkout", "-q", "-b", "feature")
        self.repo.write("rewrite-notes/t.md",
                        fixture.BODY_TEXT.replace("正文甲。", "正文甲（分支）。"))
        self.repo.commit("feature")
        fixture.git(self.repo.root, "checkout", "-q", "master")
        self.repo.commit("main")
        fixture.git(self.repo.root, "merge", "--no-ff", "-q", "--no-commit", "feature")
        # evil merge：在 merge 提交里再塞一段没人审过的正文
        self.repo.write("rewrite-notes/t.md",
                        fixture.BODY_TEXT.replace("正文乙。", "正文乙（未审）。"))
        self.repo.commit("evil merge")
        gv = GitView(self.repo.root)
        self.assertTrue(status_mod.substantive(
            gv, DOC, self.units["body"], c0, gv.head(), {}, set(), set(), self.units))

    def test_amended_gate_record_rc_flip_is_ignored(self):
        from tools.wf5 import table
        u = self.units["body"]
        gate = table.Gate("must-pass", ("python3", "-c", "import sys; sys.exit(1)"),
                          "n/a", form_only=True, fast=False)
        self.units["body"] = table.Unit(u.key, u.step, u.path, u.kind, u.inputs,
                                        u.roles, (gate,), note=u.note,
                                        chapters=u.chapters)
        rel = self.repo.set_gate(DOC, self.units["body"], "must-pass", 1)
        self.repo.commit("门记录 rc=1")
        p = self.repo.root / rel
        rec = json.loads(p.read_text(encoding="utf-8"))
        rec["rc"] = 0
        p.write_text(json.dumps(rec), encoding="utf-8")
        fixture.git(self.repo.root, "add", "-A")
        fixture.git(self.repo.root, "commit", "-q", "--amend", "--no-edit")
        ok, missing, failed = status.gate_state(
            GitView(self.repo.root), DOC, self.units["body"], self.repo.rules(),
            self.units, GitView(self.repo.root).head())
        self.assertFalse(ok)

    def test_git_plumbing_reads_are_forbidden(self):
        own = config.report_path(DOC, "body", 1, "editor")
        plan = {"out_rel": own}
        for cmd in ("git show 24160d077f278c742a516847",
                    "git show HEAD:rewrite-notes/meta/wf5/x/r01-g18.md",
                    "git cat-file -p abc1234", "git log --all -p",
                    "cat ~/.local/share/opencode/opencode.db"):
            s = session.Session(id="s", parent_id="", started_ms=0, first_prompt="",
                                calls=[session.ToolCall(tool="bash", at_ms=1, command=cmd)])
            self.assertTrue(accept._forbidden(s, plan, GitView(self.repo.root)), cmd)

    def test_session_db_writes_are_forbidden(self):
        for cmd in ("python3 -c \"import sqlite3; sqlite3.connect('d').execute('insert')\"",
                    "python3 -c \"import pathlib; pathlib.Path('x').touch()\""):
            self.assertTrue(accept._shell_write_violation(
                cmd, self.repo.root, False)[0], cmd)

    def test_todowrite_is_not_an_unchecked_channel(self):
        # 实测：评审者用了 todowrite，被映射成 other 整轮拒收（连挡 3 轮）。
        # 它只写会话内待办，没有文件/命令通道，应当放行；task/subagent 仍被拒。
        self.assertIn("note", accept.KNOWN_TOOLS)
        src = session.__file__
        text = open(src, encoding="utf-8").read()
        self.assertIn('"todowrite": "note"', text)
        self.assertNotIn('"task": ', text)

    def test_shell_keywords_are_not_programs(self):
        # 实测：`for f in …; do …; done` 被逐词判成「for 不在只读白名单里」，
        # 评审者只是读文件也被拒。
        from tools.wf5 import shellparse
        for cmd in ("for f in a b; do echo $f; done",
                    "while read l; do echo $l; done < x",
                    "if true; then echo y; fi",
                    "for f in a b; do echo $f; continue; done"):
            parsed = shellparse.parse(cmd)
            for c in parsed.commands:
                self.assertFalse(shellparse.command_writes(c)[0], (cmd, c.program))

    def test_arithmetic_expansion_is_not_a_command(self):
        # body-ch34 r09/r10 实测：`printf ... $(( ... & 0x1FF ))` 把 `0x1FF`
        # 切成了程序名，导致只读复核被判成写动作。
        from tools.wf5 import shellparse
        cmd = "printf '0x%x\\n' $(( (0xFFFFFFC000000000 >> 30) & 0x1FF ))"
        parsed = shellparse.parse(cmd)
        self.assertEqual([c.program for c in parsed.commands], ["printf"])
        self.assertFalse(accept._shell_write_violation(cmd, self.repo.root, False)[0])
        # 真实重定向仍然被抓住，不放宽写边界
        parsed = shellparse.parse(cmd + " > out.md")
        self.assertTrue(any(shellparse.command_writes(c)[0] for c in parsed.commands))

    def test_shell_comments_are_not_programs(self):
        # ch7 r03/r05 实测：`while …; do` 循环体里的 `# symbol name: …`
        # 被当成程序名 `#`，判「不在只读白名单里」，整轮只读核对被拒。
        from tools.wf5 import shellparse
        cmd = (
            "for f in a b; do\n"
            "  # symbol name: after kind or path:\n"
            "  sym=$(printf '%s' \"$f\")\n"
            "  echo \"$sym\"\n"
            "done\n"
            "echo $# ${#f}\n"
        )
        parsed = shellparse.parse(cmd)
        programs = [c.program for c in parsed.commands]
        self.assertNotIn("#", programs)
        self.assertIn("echo", programs)
        for c in parsed.commands:
            self.assertFalse(shellparse.command_writes(c)[0], (cmd, c.program))
        self.assertFalse(accept._shell_write_violation(cmd, self.repo.root, False)[0])
        # 注释里的重定向只是注释，不构成写动作
        parsed = shellparse.parse("echo hi  # > not-a-write\n")
        self.assertFalse(any(shellparse.command_writes(c)[0] for c in parsed.commands))
        # 真实重定向仍被识别
        parsed = shellparse.parse("echo hi  # comment\n> out.md true\n")
        self.assertTrue(any(shellparse.command_writes(c)[0] for c in parsed.commands))

    def test_shell_variable_assembled_paths_follow_their_assignment(self):
        # ch7 r05/r06 实测：评审者写 `D=<本轮运行目录>; … > $D/sec.txt`，旧判定
        # 见变量就 fail-closed，连续几轮只读复核被拒。
        from tools.wf5 import accept
        root = self.repo.root
        allowed = (f"D=tmp/workflow-v5/runs/x/r07; printf 'a\\n' > \"$D/sec.txt\"",
                   "D=tmp/workflow-v5/runs/x/r07; : > $D/sec.txt",
                   "declare -A m; m[a]=1; printf '%s\\n' \"${m[a]}\"")
        for cmd in allowed:
            bad, why = accept._shell_write_violation(cmd, root, False)
            self.assertFalse(bad, (cmd, why))
        # 会话区仍是越界：变量指到 /tmp/opencode 也要拒
        bad, why = accept._shell_write_violation(
            "D=/tmp/opencode; echo hi > $D/ids.txt", root, False)
        self.assertTrue(bad, why)
        # 右值本身还是变量（算不出落点）→ 仍 fail-closed
        bad, why = accept._shell_write_violation(
            "D=$RUN/x; echo hi > \"$D/ids.txt\"", root, False)
        self.assertTrue(bad, why)

    def test_shell_assignment_builtins_are_not_programs(self):
        # `declare` / `local` 只设 shell 变量：逐词判会把只读复核判成写动作。
        from tools.wf5 import shellparse
        for cmd in ("declare -A seen; seen[x]=1; echo ${seen[x]}",
                    "for f in a; do local n=1; echo $n; done"):
            for c in shellparse.parse(cmd).commands:
                self.assertFalse(shellparse.command_writes(c)[0], (cmd, c.program))

    def test_process_substitution_is_not_a_program(self):
        # seam r01 实测：`diff <(cat a.md) b.md` 把 `b.md` 切成程序名，
        # 判「02-higher-half-kernel.md 不在只读白名单里」，整轮被拒。
        from tools.wf5 import accept, shellparse
        cmd = ("diff <(cat tmp/workflow-v5/runs/x/artifact/seam.md) "
               "rewrite-notes/01-stage-kernel/02-higher-half-kernel.md | head -30")
        parsed = shellparse.parse(cmd)
        progs = [c.program for c in parsed.commands]
        self.assertIn("diff", progs)
        self.assertIn("cat", progs)
        self.assertNotIn("rewrite-notes/01-stage-kernel/02-higher-half-kernel.md", progs)
        self.assertFalse(accept._shell_write_violation(cmd, self.repo.root, False)[0])
        # 进程替换里的真实写动作仍被抓住
        bad, _ = accept._shell_write_violation(
            "cat <(echo x > /tmp/opencode/leak)", self.repo.root, False)
        self.assertTrue(bad)

    def test_test_audit_variable_tmp_paths_are_writable(self):
        # test-audit 的任务说明让它用 $AUDIT 这类变量指自己的实验目录；
        # 静态算不出绝对路径，但路径里带 tmp 就该按可写区放行（实测卡了 3 轮）。
        root = self.repo.root
        for cmd, ok in (
            ("mkdir -p $AUDIT/tmp", True),
            ("cp -r os $AUDIT/os", False),   # 变量但没 tmp：仍拒
            ("mkdir -p /etc/x", True),       # 落不进沙箱可写区：沙箱挡，静态层放过
            ("mkdir -p ~/.local/share/opencode/x", False),  # 能落地，但是会话库：拒
        ):
            bad, _ = accept._shell_write_violation(cmd, root, True)
            self.assertEqual(not bad, ok, cmd)
        # 非 test-audit 角色不受这条放宽影响
        bad, _ = accept._shell_write_violation("mkdir -p $AUDIT/tmp", root, False)
        self.assertTrue(bad)

    def test_import_statements_are_not_writes(self):
        for cmd in ("python3 -c \"import subprocess; print(subprocess.__name__)\"",
                    "python3 -c \"import shutil; print(shutil.which('git'))\""):
            self.assertFalse(accept._shell_write_violation(
                cmd, self.repo.root, False)[0], cmd)

    def test_history_rewrite_guard_is_wired(self):
        """`reset --hard` 丢掉一轮再重做，rewritten_rounds 必须报出来（A1）。

        提交说明要带 `wf5(review):`（那才是引擎入库轮的方式）；`body_round`
        写的是 `rNN report`，所以这里自己提交。"""
        def review_round(n: int, clean: bool = True) -> str:
            h = GitView(self.repo.root).head()
            if clean:
                verdicts = ok_verdicts()
            else:
                claim = f"第{n}轮的问题"
                fid = report.finding_id(DOC, "body", n, "editor", "§1.1", claim, "P1")
                verdicts = ok_verdicts("§1.1", fid)
                self.repo.write_report(DOC, self.u, n, "editor", h,
                                       findings=[("P1", "§1.1", claim, "§1")],
                                       verdicts=verdicts)
                return self.repo.commit(f"wf5(review): {DOC} body r{n:02d}-aaaa1111")
            self.repo.write_report(DOC, self.u, n, "editor", h, verdicts=verdicts)
            return self.repo.commit(f"wf5(review): {DOC} body r{n:02d}-aaaa1111")

        c1 = review_round(1)
        review_round(2, clean=False)          # 报过阻断的 r02
        fixture.git(self.repo.root, "reset", "--hard", "-q", c1)
        review_round(2, clean=True)           # 丢掉它，重做成干净轮
        st = self.st()
        self.assertTrue(status.rewritten_rounds(GitView(self.repo.root), st))
        self.assertEqual(st.status, "evidence_broken")


class RiskCoverage(unittest.TestCase):
    def test_missing_risk_row_is_rejected(self):
        unit = table.Unit("code", 5, "d.md", "design", (), (), ())
        plan = {"doc": "d", "unit": "code", "role": "test-audit"}
        rep = report.Report()
        rep.notes = ["覆盖表: 条目=R-001；后果=A；verdict=OK"]
        with mock.patch.object(prompt, "risk_register_lines",
                               return_value=["R-001 [A] os/lib.rs:1 — unsafe {"]):
            self.assertEqual(accept._risk_coverage_gaps(plan, rep, None, {"code": unit}), [])
            rep.notes = []
            gaps = accept._risk_coverage_gaps(plan, rep, None, {"code": unit})
            self.assertTrue(any("R-001" in g for g in gaps), gaps)


class ShellWriteLandability(Base):
    """判据换向（2026-12-10）的负对照：解析器、可落地集合、相对路径基准。"""

    def test_braced_expansion_is_not_a_program(self):
        # r37 的真实误杀：`${v#DtbMemMapError::}` 在 { } 上被切开，
        # `v#DtbMemMapError::` 成了「不在只读白名单里」的程序名。
        for cmd, prog in (
            ("rg -n ${v#DtbMemMapError::} os/", "rg"),
            ("grep -n ${line%%:*} f", "grep"),
            ("X=${v#pre} grep -n x f", "grep"),
        ):
            parsed = shellparse.parse(cmd)
            self.assertEqual([c.program for c in parsed.commands], [prog], cmd)
            self.assertFalse(accept._shell_write_violation(
                cmd, self.repo.root, False)[0], cmd)

    def test_bare_brace_file_list_is_not_a_program(self):
        # r60 的真实误杀：`.../{boot_params,boot_storage}.rs` 在 { } 上被切开，
        # 展开内容成了「不在只读白名单里」的程序名。
        cmd = "grep -n x os/libs/minix-boot/src/{boot_params,boot_storage}.rs"
        parsed = shellparse.parse(cmd)
        self.assertEqual([c.program for c in parsed.commands], ["grep"])
        self.assertFalse(accept._shell_write_violation(cmd, self.repo.root, False)[0])
        # group 语法仍然是分隔符
        self.assertEqual([c.program for c in shellparse.parse("{ echo x; }").commands],
                         ["echo"])

    def test_case_patterns_are_not_programs(self):
        # `case $r in *test*|*audit*)` 的模式被旧解析器当成程序名。
        parsed = shellparse.parse("case $r in *test*|*audit*) :;; esac")
        for c in parsed.commands:
            self.assertFalse(shellparse.command_writes(c)[0], c.program)

    def test_find_exclusion_patterns_are_not_paths(self):
        cmd = ("find . -name '*qemu-scope*' -not -path './rewrite-notes/meta/wf5/*' "
               "-not -path './rewrite-notes/meta/wf/*'")
        stripped = accept._strip_find_patterns(cmd)
        self.assertNotIn("rewrite-notes/meta/wf5", stripped)
        self.assertNotIn("qemu-scope", stripped)
        self.assertIn("find .", stripped)
        self.assertFalse(accept._shell_write_violation(cmd, self.repo.root, True)[0])

    def test_forbidden_ignores_find_exclusion_patterns(self):
        gv = GitView(self.repo.root)
        plan = {"out_rel": "tmp/report.md", "role": "test-audit"}
        cmd = ("find . -name '*qemu-scope*' -not -path './rewrite-notes/meta/wf5/*' "
               "-not -path './rewrite-notes/meta/wf/*'")
        s = session.Session(id="s", parent_id="", started_ms=0, first_prompt="",
                            calls=[session.ToolCall(tool="bash", at_ms=0, command=cmd)])
        self.assertEqual(accept._forbidden(s, plan, gv), [])
        # A real starting path is still a read.
        bad = "find rewrite-notes/meta/wf5 -name x"
        s = session.Session(id="s", parent_id="", started_ms=0, first_prompt="",
                            calls=[session.ToolCall(tool="bash", at_ms=0, command=bad)])
        self.assertTrue(accept._forbidden(s, plan, gv))

    def test_rustc_without_output_is_not_a_write(self):
        parsed = shellparse.parse("rustc --emit=metadata probe.rs")
        self.assertFalse(shellparse.command_writes(parsed.commands[0])[0])
        parsed = shellparse.parse("rustc --emit=metadata -o tmp/probe.rmeta probe.rs")
        writes, targets, _ = shellparse.command_writes(parsed.commands[0])
        self.assertTrue(writes)
        self.assertEqual(targets, ["tmp/probe.rmeta"])

    def test_command_v_is_a_lookup_not_a_program(self):
        cmd = "command -v qemu-system-riscv64; command -v dtc"
        for c in shellparse.parse(cmd).commands:
            self.assertFalse(shellparse.command_writes(c)[0], c.program)

    def test_qemu_system_is_read_only_unless_it_names_an_output_sink(self):
        for cmd in (
            "which qemu-system-riscv64 2>/dev/null; "
            "qemu-system-riscv64 --version 2>/dev/null | head -2",
            "qemu-system-riscv64 -machine virt -nographic -bios default "
            "-kernel image.elf -s -S",
        ):
            parsed = shellparse.parse(cmd)
            for c in parsed.commands:
                self.assertFalse(shellparse.command_writes(c)[0], (cmd, c.program))
        for cmd in (
            "qemu-system-riscv64 -D /tmp/qemu.log -kernel image.elf",
            "qemu-system-x86_64 -serial file:/tmp/serial.log",
        ):
            parsed = shellparse.parse(cmd)
            self.assertTrue(
                any(shellparse.command_writes(c)[0] for c in parsed.commands), cmd)

    def test_case_patterns_function_defs_and_quoted_subs_are_read_only(self):
        cmds = (
            # ch7 r12: `case` pattern alternatives (link.ld / kernel.lds) and
            # quoted `)` inside `$(...)` were parsed as programs; `done` was split.
            "sed -n '1p' \"$doc\" | while IFS= read -r s; do "
            "case \"$s\" in *.md|*.rs|*.ld|link.ld|kernel.lds) continue;; esac; done",
            "for p in $(grep -o '](<\\{0,1\\}os/[^)>:]*' \"$doc\" | sort -u); do "
            "echo \"$p\"; done",
            "show_section() { awk -v start=\"$1\" 'NR>=start' \"$doc\" | head -3; }\n"
            "show_section 1",
            "for s in x86_64.ld link.ld main.rs; do "
            "printf '%-8s %s\\n' \"$s\" \"$(grep -cF \"$s\" f)\"; done",
        )
        for cmd in cmds:
            parsed = shellparse.parse(cmd)
            for c in parsed.commands:
                self.assertFalse(shellparse.command_writes(c)[0], (cmd, c.program))

    def test_fd_search_is_read_only(self):
        # r60 的真实误杀：`fd -t d … | head` 被当成未知程序（写动作）。
        self.assertFalse(accept._shell_write_violation(
            "fd -t f 'kinfo' os | head -3", self.repo.root, False)[0])

    def test_unwritable_targets_are_left_to_the_sandbox(self):
        for cmd in ("echo x > /tmp/named_refs.txt", "sed -i s/a/b/ /etc/passwd",
                    "echo x > os/lib.rs"):
            self.assertFalse(accept._shell_write_violation(
                cmd, self.repo.root, False)[0], cmd)

    def test_landable_but_foreign_targets_are_rejected(self):
        for cmd in ("echo x > tmp/workflow-v5/intake/other.md",
                    "echo x > ~/.local/share/opencode/opencode.db",
                    "echo x > /tmp/opencode/x"):
            self.assertTrue(accept._shell_write_violation(
                cmd, self.repo.root, False)[0], cmd)

    def test_relative_targets_resolve_against_the_call_cwd(self):
        from pathlib import Path
        from tools.wf5 import sandbox
        root = Path(self.repo.root)
        intake = root / "tmp/workflow-v5/intake"
        run = root / "tmp/workflow-v5/runs/doc/code/r01"
        landable = sandbox.writable_areas(root=root, out_dir=run, run_dir=run, role="editor")
        allowed = [run]
        # 同一个相对目标：cwd 在 intake 就落在别人的报告区（拒），
        # cwd 在仓库根就落进只读挂载（沙箱挡，静态层放过）。
        bad, _ = accept._shell_write_violation("sed -i s/a/b/ other.md", root, False,
                                               str(intake), landable, allowed)
        self.assertTrue(bad)
        bad, _ = accept._shell_write_violation("sed -i s/a/b/ other.md", root, False,
                                               str(root), landable, allowed)
        self.assertFalse(bad)
        bad, _ = accept._shell_write_violation("sed -i s/a/b/ note.md", root, False,
                                               str(run), landable, allowed)
        self.assertFalse(bad)

    def test_dispatch_and_accept_share_the_writable_derivation(self):
        from pathlib import Path
        from tools.wf5 import sandbox
        root = Path(self.repo.root)
        run = root / "tmp/workflow-v5/runs/doc/code/r01"
        for role in ("editor", "test-audit"):
            areas = sandbox.writable_areas(root=root, out_dir=run, run_dir=run, role=role)
            self.assertIn(root / config.INTAKE_DIR, areas)
            self.assertIn(run, areas)
            self.assertEqual((run / "audit") in areas, role == "test-audit")
