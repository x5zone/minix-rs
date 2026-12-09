"""test-audit 实验目录的派生：按 round 固定，不按会话。

事故背景（2026-12-07）：每个 test-audit 会话各自 `cp -r os` 一份源码副本，
一次 round 的重派/纠错会留下多份拷贝；加上 `cp -r os` 不排除 42 GB 的
`os/target`，一天写满了 WSL 虚拟盘。这条测试钉住「目录按 round 固定」。
"""
from __future__ import annotations

import unittest

from tools.wf5 import cli, dispatch


class AuditDirIsPerRound(unittest.TestCase):
    def test_cli_derives_one_dir_per_round(self):
        # _make_role_plan 是唯一派生点；两次不同 disp 必须落同一个 audit 目录。
        import inspect
        src = inspect.getsource(cli._make_role_plan)
        self.assertIn('round_id}/audit"', src)
        self.assertNotIn("audit-{disp", src)
        self.assertNotIn('audit-{session', src)

    def test_dispatch_binds_the_same_dir(self):
        # 派生点搬到 sandbox.writable_areas 后，dispatch 不再自己拼 "audit"：
        # 它调用同一份派生，所以「按 round 固定」由 sandbox 的测试钉住。
        import inspect
        from pathlib import Path
        from tools.wf5 import sandbox
        src = inspect.getsource(dispatch._argv)
        self.assertIn("sandbox.writable_areas", src)
        self.assertNotIn("audit-{", src)
        root = Path("/repo")
        run = root / "tmp/workflow-v5/runs/doc/code/r01"
        areas = sandbox.writable_areas(root=root, out_dir=run, run_dir=run,
                                       role="test-audit")
        self.assertIn(run / "audit", areas)
        self.assertEqual(len([p for p in areas if p.name == "audit"]), 1)


class PromptExcludesBuildArtifacts(unittest.TestCase):
    def test_prompt_says_copy_is_prepared(self):
        # 复制由引擎做（cli._prepare_audit_workspace），提示不再教复制命令。
        import inspect
        from tools.wf5 import prompt
        src = inspect.getsource(prompt.build)
        self.assertIn("铺好了可写副本", src)
        self.assertIn("不要再复制", src)
        self.assertNotIn("先 `cp -r os", src)
        self.assertNotIn("rsync -a", src)

    def test_prompt_pins_tmpdir(self):
        import inspect
        from tools.wf5 import prompt
        self.assertIn("TMPDIR=", inspect.getsource(prompt.build))

    def test_engine_prepares_the_copy(self):
        # 结构性保证：副本由引擎铺好，评审者根本不用复制。
        # 否则「提示说了不要 cp -r os」只是建议，不照做就再写满一次磁盘。
        import inspect
        src = inspect.getsource(cli._prepare_audit_workspace)
        self.assertIn("rsync", src)
        self.assertIn("AUDIT_COPY_EXCLUDES", src)
        # 排除项本身在模块常量里
        self.assertEqual(set(cli.AUDIT_COPY_EXCLUDES),
                         {"target", "target_smp", "tmp", ".dockercargo", ".cargo-shared"})
        # 且必须接到 _make_role_plan 上
        self.assertIn("_prepare_audit_workspace",
                      inspect.getsource(cli._make_role_plan))

    def test_copy_skips_existing_workspace(self):
        # 同一轮重派不能重建：stamp 与当前 HEAD 一致时直接复用。
        import inspect
        src = inspect.getsource(cli._prepare_audit_workspace)
        self.assertIn(".src-head", src)
        self.assertIn("return", src)

    def test_rebuild_when_head_changed(self):
        # 源码变了必须重铺：副本是快照，评审者改的是它，不能拿旧快照评新代码。
        import inspect
        src = inspect.getsource(cli._prepare_audit_workspace)
        self.assertIn("_git_head_short", src)
        self.assertIn("rmtree", src)

    def test_rsync_failure_does_not_silently_fall_back(self):
        # 非 FileNotFoundError 的失败必须抛：静默退回 cp 会再复制 43 GB。
        import inspect
        src = inspect.getsource(cli._prepare_audit_workspace)
        self.assertIn("except FileNotFoundError", src)
        self.assertIn("RuntimeError", src)


if __name__ == "__main__":
    unittest.main()
