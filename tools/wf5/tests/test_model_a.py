"""主题 4（§15.1 模型 A）回归测试：
- DEFAULT_MODEL 默认值为 magpie/group/coding-entry；
- status --json 保留全部既有字段并新增 round_models 与 clean_round_models；
- 支持角色 fallback 混模展示、单单元 --unit 查询，以及 rules 变更后的 done 单元历史干净轮模型。
"""
from __future__ import annotations

import io
import json
import unittest
from contextlib import redirect_stdout
from unittest import mock

from tools.wf5 import cli, config, gitview, report, status, table
from tools.wf5.tests import fixture

DOC = fixture.DOC


def _write_round_with_models(repo: fixture.Repo, unit: table.Unit, n: int,
                             model: str, role_models: dict[str, str] | None = None,
                             findings=None, verdicts=None, rules: str | None = None) -> str:
    head = gitview.GitView(repo.root).head()
    verdicts = verdicts or [f"- {p} OK — §1.1" for p in ("§1", "§1.1", "§2", "§2.1")]
    repo.write_report(DOC, unit, n, "editor", head, findings=findings,
                      verdicts=verdicts, rules=rules)
    ppath = config.plan_path(DOC, unit.key, n)
    plan = json.loads((repo.root / ppath).read_text(encoding="utf-8"))
    plan["model"] = model
    plan["roles"]["editor"]["model"] = (role_models or {}).get("editor", model)
    for rn, rm in (role_models or {}).items():
        plan["roles"].setdefault(rn, {})["model"] = rm
    repo.write(ppath, json.dumps(plan, ensure_ascii=False, indent=1))
    return repo.commit(f"r{n:02d} model={model}")


class ModelATest(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = fixture.Repo()
        self.addCleanup(self.repo.close)
        self.units = fixture.seed(self.repo)

    def test_default_model_is_coding_entry(self) -> None:
        self.assertEqual(config.DEFAULT_MODEL, "magpie/group/coding-entry")

    def test_status_json_and_text_report_round_and_clean_models(self) -> None:
        u = self.units["body"]
        # r01 干净轮（模型 A，含角色 fallback 混模）
        _write_round_with_models(
            self.repo, u, 1, "magpie/group/coding-entry#max",
            role_models={"editor": "magpie/group/coding-entry#max",
                         "g18": "other/model-b#high"},
        )
        # r02 有阻断 finding（模型 B）
        claim = "事实错误"
        fid = report.finding_id(DOC, "body", 2, "editor", "§1.1", claim, "P1")
        _write_round_with_models(
            self.repo, u, 2, "other/model-b#high",
            findings=[("P1", "§1.1", claim, "§1.1")],
            verdicts=[f"- §1.1 OPEN — {fid}", "- §1 OK — §1.1",
                      "- §2 OK — §1.1", "- §2.1 OK — §1.1"],
        )
        # 修复后，r03（模型 C）与 r04（模型 A）连续两轮干净
        self.repo.write("rewrite-notes/t.md",
                        fixture.BODY_TEXT.replace("正文甲。", "正文甲（已修）。"))
        self.repo.commit(f"Refs: {fid}")
        _write_round_with_models(
            self.repo, u, 3, "other/model-c#xhigh",
            verdicts=[f'- §1.1 RESOLVED — {fid} — "正文甲（已修）。"',
                      "- §1 OK — §1.1", "- §2 OK — §1.1", "- §2.1 OK — §1.1"],
        )
        _write_round_with_models(
            self.repo, u, 4, "magpie/group/coding-entry#max",
            verdicts=["- §1 OK — §1.1", "- §1.1 OK — §1.1",
                      "- §2 OK — §1.1", "- §2.1 OK — §1.1"],
        )

        args = cli.build_parser().parse_args(
            ["status", "--doc", DOC, "--unit", "body", "--json"])
        buf = io.StringIO()
        with mock.patch.object(table, "units_for", return_value=self.units), \
                mock.patch.object(config, "root", return_value=self.repo.root), \
                redirect_stdout(buf):
            rc = cli.cmd_status(args)
        self.assertEqual(rc, 0)
        rows = json.loads(buf.getvalue())
        self.assertEqual(len(rows), 1)
        row = rows[0]
        # 保留全部既有字段
        for k in ("unit", "status", "rounds", "counter", "open", "fixed",
                  "open_p3", "next", "reason", "gates_missing", "gates_failed",
                  "errors", "code_delta"):
            self.assertIn(k, row)
        self.assertEqual(len(row["round_models"]), 4)
        self.assertEqual(row["round_models"][0]["model"], "magpie/group/coding-entry#max")
        self.assertEqual(row["round_models"][0]["roles"]["g18"], "other/model-b#high")
        # r03 与 r04 均为洁净轮（r03 counter=1, r04 counter=2），clean_round_models 报最近两轮
        self.assertEqual([x["round"] for x in row["clean_round_models"]], [3, 4])
        self.assertEqual(row["clean_round_models"][0]["model"], "other/model-c#xhigh")
        self.assertEqual(row["clean_round_models"][1]["model"], "magpie/group/coding-entry#max")

        # 文本输出包含干净轮模型与各轮模型
        targs = cli.build_parser().parse_args(["status", "--doc", DOC, "--unit", "body"])
        tbuf = io.StringIO()
        with mock.patch.object(table, "units_for", return_value=self.units), \
                mock.patch.object(config, "root", return_value=self.repo.root), \
                redirect_stdout(tbuf):
            cli.cmd_status(targs)
        text = tbuf.getvalue()
        self.assertIn("干净轮模型：", text)
        self.assertIn("r03=other/model-c#xhigh", text)
        self.assertIn("r04=magpie/group/coding-entry#max", text)
        self.assertIn("各轮模型：", text)

    def test_done_unit_keeps_clean_round_models_after_rules_change(self) -> None:
        u = self.units["body"]
        old_rules = self.repo.rules()
        _write_round_with_models(self.repo, u, 1, "magpie/group/coding-entry#max",
                                 rules=old_rules)
        _write_round_with_models(self.repo, u, 2, "magpie/group/coding-entry#max",
                                 rules=old_rules)
        c = gitview.GitView(self.repo.root).head()
        self.repo.done(DOC, u, c)
        self.repo.commit("done body")
        # 规则变化后，done 单元保持 done，且 clean_round_models 仍准确报出 r01/r02 的模型
        self.repo.write("prompt/review-rules/L0.md", "# L0\n规则已更新。\n")
        self.repo.commit("bump rules")

        st = status.unit_state(DOC, "body", root=self.repo.root, units=self.units)
        self.assertEqual(st.status, "done")
        self.assertEqual([x["round"] for x in st.clean_round_models], [1, 2])
        self.assertEqual(st.clean_round_models[1]["model"], "magpie/group/coding-entry#max")


if __name__ == "__main__":
    unittest.main()
