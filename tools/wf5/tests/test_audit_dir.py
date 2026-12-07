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
        # dispatch 的沙箱可写区必须与 cli 派生的一致：都叫「audit」。
        import inspect
        src = inspect.getsource(dispatch._argv)
        self.assertIn('"audit"', src)
        self.assertNotIn('audit-{session_id', src)
        self.assertNotIn('audit-{', src)


class PromptExcludesBuildArtifacts(unittest.TestCase):
    def test_prompt_teaches_rsync_with_excludes(self):
        import inspect
        from tools.wf5 import prompt
        src = inspect.getsource(prompt.build)
        for flag in ("--exclude=target", "--exclude=target_smp", "--exclude=tmp",
                     "--exclude=.dockercargo"):
            self.assertIn(flag, src, flag)
        self.assertNotIn("先 `cp -r os", src)

    def test_prompt_pins_tmpdir(self):
        import inspect
        from tools.wf5 import prompt
        self.assertIn("TMPDIR=", inspect.getsource(prompt.build))


if __name__ == "__main__":
    unittest.main()
