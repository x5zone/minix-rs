"""主题 5（§15.3）回归测试：waive-editorial 只收 P3，历史 author.jsonl 重放不受影响。"""
from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from unittest import mock

from tools.wf5 import cli, config, gitview, report, status, table
from tools.wf5.tests import fixture

DOC = fixture.DOC


class WaiveEditorialGuardTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = fixture.Repo()
        self.addCleanup(self.repo.close)
        self.units = fixture.seed(self.repo)
        # 在 body 里造 1 条 P2（命中原词表「说明/统一/措辞」）+ 1 条 P3 + 1 条 P1
        u = self.units["body"]
        rows = [
            ("P2", "§1.1", "措辞说明口径不统一", "§1.1"),
            ("P3", "§2", "格式冗余措辞", "§2"),
            ("P1", "§2.1", "事实错误", "§2.1"),
        ]
        self.repo.write_report(
            DOC, u, 1, "editor", gitview.GitView(self.repo.root).head(),
            findings=rows,
            verdicts=[
                f"- §1.1 OPEN — {report.finding_id(DOC, 'body', 1, 'editor', '§1.1', rows[0][2], 'P2')}",
                f"- §2 OPEN — {report.finding_id(DOC, 'body', 1, 'editor', '§2', rows[1][2], 'P3')}",
                f"- §2.1 OPEN — {report.finding_id(DOC, 'body', 1, 'editor', '§2.1', rows[2][2], 'P1')}",
                "- §1 OK — §1.1",
            ],
        )
        self.repo.commit("body r01")

    def _run_cmd(self, args):
        buf = io.StringIO()
        with mock.patch.object(config, "root", return_value=self.repo.root), \
                mock.patch.object(table, "units_for", return_value=self.units), \
                mock.patch.object(cli, "EDITORIAL_WAIVER_UNITS", ("body",)), \
                mock.patch.object(cli.session, "user_message", return_value={
                    "text": "授权豁免 body 及后续纯编辑类 finding\n",
                    "is_subagent": False, "synthetic": False,
                }), \
                redirect_stdout(buf):
            rc = cli.cmd_author(args)
        return rc, buf.getvalue()

    def test_waive_editorial_only_waives_p3_not_keyword_matching_p2(self) -> None:
        args = cli.build_parser().parse_args([
            "author", "waive-editorial", "--doc", DOC,
            "--mid", "msg_test", "--digest", "授权豁免 body 及后续纯编辑类",
        ])
        rc, out = self._run_cmd(args)
        self.assertEqual(rc, 0, out)
        self.assertIn("已登记编辑类豁免：1 条", out)

        gv = gitview.GitView(self.repo.root)
        recs, errs = status.load_author(gv, DOC, gv.head())
        self.assertEqual(errs, [])
        self.assertEqual(len(recs), 1)
        self.assertEqual(recs[0]["act"], "waive-editorial")
        st = status.unit_state(DOC, "body", root=self.repo.root, units=self.units)
        rec_fid = recs[0]["finding"]
        self.assertEqual(st.findings[rec_fid].level, "P3")
        self.assertEqual(st.findings[rec_fid].state, "closed")
        p2s = [f for f in st.findings.values() if f.level == "P2"]
        p1s = [f for f in st.findings.values() if f.level == "P1"]
        self.assertEqual(len(p2s), 1)
        self.assertEqual(p2s[0].state, "open")
        self.assertEqual(p1s[0].state, "open")

    def test_no_p3_returns_cleanly_without_writes(self) -> None:
        # 直接在内存中把 body 的 P3 标记为已关闭（无新 P3 可豁免，P2 不应触发）
        orig_state = status.unit_state
        def wrapped(doc, key, *a, **kw):
            st = orig_state(doc, key, *a, **kw)
            if key == "body":
                for f in st.findings.values():
                    if f.level == "P3":
                        f.state = "closed"
            return st

        args = cli.build_parser().parse_args([
            "author", "waive-editorial", "--doc", DOC,
            "--mid", "msg_test2", "--digest", "授权豁免 body 及后续纯编辑类",
        ])
        with mock.patch.object(status, "unit_state", side_effect=wrapped):
            rc, out = self._run_cmd(args)
        self.assertEqual(rc, 0)
        self.assertIn("没有需要登记的编辑类 P3", out)
        self.assertFalse((self.repo.root / config.author_path(DOC)).exists())

    def test_historical_p2_waive_editorial_replay_still_honored(self) -> None:
        st_before = status.unit_state(DOC, "body", root=self.repo.root, units=self.units)
        p2_fid = next(f.id for f in st_before.findings.values() if f.level == "P2")
        # 手工写入历史（在规则收紧前）P2 的 waive-editorial 记录
        self.repo.author(DOC, [{
            "act": "waive-editorial", "finding": p2_fid, "mid": "msg_old",
            "digest": "授权豁免 body 及后续纯编辑类",
            "commit": gitview.GitView(self.repo.root).head(),
            "at": "2026-12-15T00:00:00+0000",
        }])
        self.repo.commit("historical waive-editorial P2")
        st_after = status.unit_state(DOC, "body", root=self.repo.root, units=self.units)
        self.assertEqual(st_after.findings[p2_fid].state, "closed")
        self.assertEqual(st_after.findings[p2_fid].closed_by, "waive")


if __name__ == "__main__":
    unittest.main()
