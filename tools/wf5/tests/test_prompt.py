"""任务说明的测试：位置全量、质量规则在场、未结 finding 与豁免都写进去。"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.wf5 import artifact, config, prompt, status, table
from tools.wf5.gitview import GitView

DOC = "01-stage-kernel/01-boot-shim-bootstrap"

QUALITY = [
    "P0 事实/契约错误",
    "P1 本步阻断",
    "P2 应修",
    "P3 记录级",
    "至少 8 个非空白字符",
    "逐字取自该 finding 自己的位置的当前文本",
    "无需改动的 finding 写 OPEN",
    "已经结清的 finding 不要再写 OPEN",
    "读材料要省",
    "判断只看一手材料",
    "中文惯用表达",
    "禁读",
    "这一轮是全量轮",
    "报告只用 Write/Edit 工具修改",
]


class PromptTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.gv = GitView(config.ROOT)
        cls.units = table.units_for(DOC)
        cls.tmp = Path(tempfile.mkdtemp(dir=config.ROOT / "tmp", prefix="wf5-prompt-"))

    @classmethod
    def tearDownClass(cls) -> None:
        import shutil
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def _build(self, key: str, role_name: str):
        unit = self.units[key]
        role = next(r for r in unit.roles if r.name == role_name)
        rdir = self.tmp / key / role_name
        rdir.mkdir(parents=True, exist_ok=True)
        st = status.unit_state(DOC, key, root=config.ROOT, gv=self.gv, units=self.units)
        text, read = prompt.build_round(doc=DOC, unit=unit, role=role, round_id="r01-test",
                                        dispatch="ses_test", gv=self.gv, rdir=rdir,
                                        st=st, units=self.units)
        return unit, text, read

    def test_expected_reads_matches_prompt_read_paths(self):
        # accept 的必读集派生与 prompt 的必读集必须同构，防止日后漂移造成误拒/误收。
        from tools.wf5 import accept
        unit = self.units["seam"]
        role = next(r for r in unit.roles if r.name == "editor")
        rdir = self.tmp / "seam-expected"
        rdir.mkdir(parents=True, exist_ok=True)
        built = prompt.build_read_paths(DOC, unit, role, self.gv, rdir)
        rel = str(rdir.relative_to(config.ROOT))
        plan = {"doc": DOC, "unit": "seam", "role": role.name, "head": self.gv.head(),
                "prompt_rel": f"{rel}/{role.name}.prompt.md"}
        expected = accept._expected_reads(plan, unit, role.name, self.units, self.gv)
        self.assertEqual(set(expected), {p for p, _ in built} | {plan["prompt_rel"]})

    def test_design_roles_all_read_the_code_set(self):
        from tools.wf5 import codeset
        unit = self.units["code"]
        role = next(r for r in unit.roles if r.name == "code-correctness")
        rdir = self.tmp / "code-correctness"
        rdir.mkdir(parents=True, exist_ok=True)
        built = prompt.build_read_paths(DOC, unit, role, self.gv, rdir)
        want = set(codeset.code_set(self.gv, DOC, unit))
        self.assertTrue(want)
        self.assertLessEqual(want, {p for p, _ in built})

    def test_all_positions_listed_for_every_doc_unit(self):
        for key in ("body-ch12", "outline-ch12"):
            unit = self.units[key]
            art = artifact.at(self.gv, DOC, unit, "HEAD")
            self.assertIsNotNone(art)
            ids = [p.id for p in art.positions]
            for role in unit.roles:
                _, text, _ = self._build(key, role.name)
                for pid in ids:
                    self.assertIn(f"- {pid}", text, f"{key}/{role.name} 缺位置 {pid}")

    def test_quality_rules_present(self):
        _, text, read = self._build("body-ch12", "editor")
        for q in QUALITY:
            self.assertIn(q, text)
        paths = [p for p, _ in read]
        for must in ("prompt/review-rules/L0.md", "prompt/review-rules/doc-review.md",
                     "prompt/review-rules/style.md", "prompt/briefs/editor.md"):
            self.assertIn(must, paths)

    def test_code_unit_reads_code_excellence(self):
        _, text, read = self._build("code", "design-review")
        paths = [p for p, _ in read]
        self.assertIn("prompt/review-rules/code-review.md", paths)
        self.assertIn("prompt/review-rules/code-excellence.md", paths)
        self.assertTrue(any(p.startswith("os/") for p in paths))

    def test_scope_unit_has_glossary_and_note(self):
        _, text, _ = self._build("scope", "scope-auditor")
        self.assertIn("禁用词", text)
        self.assertIn("本单元约束", text)

    def test_git_plumbing_is_named_in_the_prompt(self):
        # accept 把 `git show/log/diff <sha>` 一律当读历史并拒收（防绕过路径隔离）。
        # 任务说明必须说出来：修复 diff 已经随说明给出，评审者不必也不该去取提交内容。
        # 实测 r02 的评审者正是用 `git show <sha> --stat` 复核修复，白跑一整轮。
        _, text, _ = self._build("scope", "scope-auditor")
        self.assertIn("git show", text)
        self.assertIn("git log", text)
        self.assertIn("修复的 diff 已随本节给出", text)

    def test_test_audit_prompt_names_target_dir_and_heredoc(self):
        # 实测：test-audit 裸跑 cargo（写 os/target）和 heredoc 脚本都被拒收，
        # 白跑一轮。任务说明必须显式说清两条。
        unit = self.units["code"]
        role = next(r for r in unit.roles if r.name == "test-audit")
        rdir = self.tmp / "test-audit-prompt"
        rdir.mkdir(parents=True, exist_ok=True)
        text, _ = prompt.build_round(doc=DOC, unit=unit, role=role, round_id="r01-test",
                                     dispatch="ses_test", gv=self.gv, rdir=rdir,
                                     st=status.unit_state(DOC, "code", root=config.ROOT,
                                                          gv=self.gv, units=self.units),
                                     units=self.units)
        self.assertIn("--target-dir", text)
        self.assertIn("不要用 heredoc", text)

    def test_test_audit_copy_excludes_build_artifacts(self):
        # 事故：提示教 `cp -r os`，把 42 GB 的 os/target 一起复制进 tmp/，
        # 一天之内写满 WSL 虚拟盘。排除项与 .gitignore 同口径。
        unit = self.units["code"]
        role = next(r for r in unit.roles if r.name == "test-audit")
        rdir = self.tmp / "test-audit-copy"
        rdir.mkdir(parents=True, exist_ok=True)
        text, _ = prompt.build_round(doc=DOC, unit=unit, role=role, round_id="r01-test",
                                     dispatch="ses_test", gv=self.gv, rdir=rdir,
                                     st=status.unit_state(DOC, "code", root=config.ROOT,
                                                          gv=self.gv, units=self.units),
                                     units=self.units, audit_dir="tmp/x/audit")
        # 断言「没有把 cp -r 当做法教」：提示里可以有「不要用 cp -r os」这类警告，
        # 但不能出现把它写成操作步骤的形态。
        self.assertNotIn("先 `cp -r os", text)
        self.assertNotIn("cp -r os tmp/audit-", text)
        for flag in ("--exclude=target", "--exclude=target_smp", "--exclude=tmp",
                     "--exclude=.dockercargo"):
            self.assertIn(flag, text, flag)
        # 共享 target：命令行里必须是 audit 目录下的 target，不是会话目录
        self.assertIn("--target-dir tmp/x/audit/target", text)
        self.assertIn("TMPDIR=", text)

    def test_test_audit_copy_not_taught_with_session_dir(self):
        # 反向断言：不允许再出现按会话命名（audit-xxxxxx）的措辞。
        unit = self.units["code"]
        role = next(r for r in unit.roles if r.name == "test-audit")
        rdir = self.tmp / "test-audit-session"
        rdir.mkdir(parents=True, exist_ok=True)
        text, _ = prompt.build_round(doc=DOC, unit=unit, role=role, round_id="r01-test",
                                     dispatch="ses_test", gv=self.gv, rdir=rdir,
                                     st=status.unit_state(DOC, "code", root=config.ROOT,
                                                          gv=self.gv, units=self.units),
                                     units=self.units, audit_dir="tmp/x/audit")
        self.assertNotIn("audit-<派发号>", text)


if __name__ == "__main__":
    unittest.main()
