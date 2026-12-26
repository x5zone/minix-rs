"""主题 1（状态计算与开门提速）回归测试。

覆盖：
1. GitView 内存祖先图（is_ancestor / parent / parent_count / commits_between）与 git 子进程等价，
   含 merge、分叉、孤立提交、at_head 作用域与提交后失效；
2. GitView.prefetch_blobs / blob_matches_add 与 show / blob 等价；
3. GitView.deleted_paths 单次 wf5 扫描与历史祖先切片等价；
4. status._code_delta 按需跳过与单次 numstat 等价（含二进制文件）；
5. gates._code_comment_ascii 不重入 status.unit_state，仍准确拦截新增 CJK 注释；
6. cli._round_shared_context 与 gates.run 共享每轮状态，避免按角色重复计算。
"""
from __future__ import annotations

import subprocess
import unittest
from unittest import mock

from tools.wf5 import artifact, cli, config, gates, gitview, prompt, report, status, table
from tools.wf5.tests import fixture

DOC = fixture.DOC


class GitViewGraphAndBatchTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = fixture.Repo()
        self.addCleanup(self.repo.close)
        self.gv = gitview.GitView(self.repo.root)

    def _raw_is_ancestor(self, a: str, b: str) -> bool:
        r = subprocess.run(["git", "merge-base", "--is-ancestor", a, b],
                           cwd=self.repo.root, capture_output=True)
        return r.returncode == 0

    def _raw_commits_between(self, a: str, b: str) -> list[str]:
        out = subprocess.run(["git", "rev-list", "--reverse", f"{a}..{b}"],
                             cwd=self.repo.root, capture_output=True, text=True, check=True).stdout
        return [x for x in out.split() if x]

    def test_graph_queries_match_git_across_merges_and_branches(self) -> None:
        c0 = self.gv.head()
        self.repo.write("a.txt", "1\n")
        c1 = self.repo.commit("c1")
        fixture.git(self.repo.root, "checkout", "-q", "-b", "side", c0)
        self.repo.write("b.txt", "2\n")
        c2 = self.repo.commit("c2")
        fixture.git(self.repo.root, "checkout", "-q", "master")
        fixture.git(self.repo.root, "merge", "-q", "--no-ff", "side", "-m", "merge side")
        c3 = self.gv.head()
        self.repo.write("a.txt", "3\n")
        c4 = self.repo.commit("c4")
        # 构造一个不在 HEAD 祖先里的孤立分支提交
        fixture.git(self.repo.root, "checkout", "-q", "--orphan", "orphan_br")
        fixture.git(self.repo.root, "rm", "-rf", "-q", ".")
        self.repo.write("orphan.txt", "o\n")
        c_orphan = self.repo.commit("orphan")
        fixture.git(self.repo.root, "checkout", "-q", "master")

        all_shas = [c0, c1, c2, c3, c4, c_orphan]
        with self.gv.at_head(c4):
            for a in all_shas:
                for b in all_shas:
                    self.assertEqual(
                        self.gv.is_ancestor(a, b),
                        self._raw_is_ancestor(a, b),
                        f"is_ancestor({a[:7]}, {b[:7]}) mismatch",
                    )
            for b in [c0, c1, c2, c3, c4]:
                for a in [c0, c1, c2, c3, c4]:
                    if self._raw_is_ancestor(a, b):
                        got = self.gv.commits_between(a, b)
                        want = self._raw_commits_between(a, b)
                        self.assertEqual(set(got), set(want),
                                         f"commits_between({a[:7]}, {b[:7]}) set mismatch")
                        pos = {sha: i for i, sha in enumerate(got)}
                        for sha in got:
                            for p in self.gv.parents(sha):
                                if p in pos:
                                    self.assertLess(pos[p], pos[sha],
                                                    "parent must precede child in commits_between")
            self.assertEqual(self.gv.parent(c0), None)
            self.assertEqual(self.gv.parent_count(c0), 0)
            self.assertEqual(self.gv.parent_count(c3), 2)
            self.assertEqual(set(self.gv.parents(c3)), {c1, c2})
            self.assertEqual(self.gv.parent(c_orphan), None)
            self.assertEqual(self.gv.parent_count(c_orphan), 0)

        # 同一个 GitView 在新提交后必须自动刷新图
        self.repo.write("a.txt", "4\n")
        c5 = self.repo.commit("c5")
        self.assertTrue(self.gv.is_ancestor(c4, c5))
        self.assertEqual(self.gv.commits_between(c4, c5), [c5])

    def test_prefetch_blobs_and_blob_matches_add(self) -> None:
        ev = config.report_path(DOC, "body", 1, "editor")
        self.repo.write(ev, "v1\n")
        c_add = self.repo.commit("add ev")
        self.repo.write(ev, "v2\n")
        c_mod = self.repo.commit("mod ev")
        self.repo.write("other.txt", "hello\n")
        c_other = self.repo.commit("add other")

        with self.gv.at_head(c_other):
            self.gv.prefetch_blobs([
                (c_add, ev),
                (c_mod, ev),
                (c_other, "missing.txt"),
            ])
            self.assertEqual(self.gv.show(c_add, ev), "v1\n")
            self.assertEqual(self.gv.show(c_mod, ev), "v2\n")
            self.assertIsNone(self.gv.show(c_other, "missing.txt"))
            self.assertTrue(self.gv.blob_matches_add(ev, c_add, c_add))
            self.assertFalse(self.gv.blob_matches_add(ev, c_add, c_mod))

    def test_deleted_paths_wf5_cache_matches_ancestor_slice(self) -> None:
        base = "rewrite-notes/meta/wf5/01-stage-kernel/01-test-doc/body"
        p1 = f"{base}/r01-editor.md"
        p2 = f"{base}/r02-editor.md"
        self.repo.write(p1, "a\n")
        self.repo.write(p2, "b\n")
        c_add = self.repo.commit("add")
        (self.repo.root / p1).unlink()
        c_del = self.repo.commit("del p1")
        fixture.git(self.repo.root, "mv", p2, f"{base}/r02-renamed.md")
        c_ren = self.repo.commit("rename p2")

        with self.gv.at_head(c_ren):
            self.assertEqual(self.gv.deleted_paths(base), [p1, p2])
            self.assertEqual(self.gv.deleted_paths(base, head=c_add), [])
            self.assertEqual(self.gv.deleted_paths(base, head=c_del), [p1])
            self.assertEqual(self.gv.deleted_paths(base, head=c_ren), [p1, p2])

    def test_mutable_ref_keys_and_cross_branch_switch_never_poison_cache(self) -> None:
        """回归审查发现：'HEAD' 字面量被直接当缓存键导致跨分支污染（误判证据被删）。"""
        base = "rewrite-notes/meta/wf5/01-stage-kernel/01-test-doc/body"
        p1 = f"{base}/r01-editor.md"
        self.repo.write(p1, "evidence\n")
        self.repo.commit("add evidence")
        fixture.git(self.repo.root, "commit", "-q", "--amend", "-m", "amend evidence")
        c_main = self.gv.head()
        self.assertTrue(self.gv.is_ancestor(c_main, "HEAD"))
        self.assertEqual(self.gv.deleted_paths(base), [])

        fixture.git(self.repo.root, "checkout", "-q", "-b", "side_del")
        (self.repo.root / p1).unlink()
        c_side = self.repo.commit("delete evidence on side")
        # 在 side 分支缓存 HEAD 相关结论
        self.assertTrue(self.gv.is_ancestor(c_side, "HEAD"))
        self.assertEqual(self.gv.deleted_paths(base), [p1])
        self.assertIsNotNone(self.gv.parent("HEAD"))
        side_parent = self.gv.parent("HEAD")

        fixture.git(self.repo.root, "checkout", "-q", "master")
        fresh = gitview.GitView(self.repo.root)
        # 切回 master 后：'HEAD' 祖先判断、删除记录、父提交必须与全新实例完全一致
        self.assertFalse(self.gv.is_ancestor(c_side, "HEAD"))
        self.assertFalse(self.gv.is_ancestor(c_side, "master"))
        self.assertEqual(self.gv.deleted_paths(base), [])
        self.assertEqual(self.gv.deleted_paths(base, head="HEAD"), [])
        self.assertEqual(self.gv.parent("HEAD"), fresh.parent("HEAD"))
        self.assertNotEqual(side_parent, self.gv.parent("HEAD"))
        self.assertEqual(self.gv.message("HEAD"), fresh.message("HEAD"))
        self.assertEqual(self.gv.changed_paths("HEAD"), fresh.changed_paths("HEAD"))
        self.assertEqual(self.gv.added_commits(p1, head="HEAD"), fresh.added_commits(p1))
        # 再问历史祖先切片也不串味
        self.assertEqual(self.gv.deleted_paths(base, head=c_main), [])
        self.assertEqual(self.gv.deleted_paths(base, head=c_side), [p1])

    def test_gitview_immutable_queries_ignore_arbitrary_head_param_thrashing(self) -> None:
        c0 = self.gv.head()
        self.repo.write("x.txt", "1\n")
        c1 = self.repo.commit("c1")
        with self.gv.at_head(c1):
            before_pmap = dict(self.gv._parents_map)
            self.gv._ensure_graph(c0)
            # 主图未被历史祖先参数覆写清空（c1 仍在主图里）
            self.assertIn(c1, self.gv._parents_map)
        self.assertTrue(self.gv.is_ancestor(c0, c1))
        self.assertEqual(self.gv.commits_between(c0, c1), [c1])


class CodeDeltaAndGatesPerfTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = fixture.Repo()
        self.addCleanup(self.repo.close)
        self.units = fixture.seed(self.repo)
        self.gv = gitview.GitView(self.repo.root)

    def test_code_delta_on_demand_and_binary_safe(self) -> None:
        r1 = self.gv.head()
        self.repo.write("os/kernel/src/a.rs", "line1\nline2\n")
        self.repo.commit("add text")
        (self.repo.root / "os/kernel/src/bin.dat").write_bytes(b"\x00\x01\x02\x03")
        self.repo.commit("add binary")
        self.repo.write("os/kernel/src/a.rs", "line1\nline2_mod\nline3\n")
        r2 = self.repo.commit("mod text")

        # 首次提交 r01 证据
        u = self.units["body"]
        self.repo.write_report(DOC, u, 1, "editor", r1,
                               verdicts=[f"- {p} OK — §1.1" for p in ("§1", "§1.1", "§2", "§2.1")])
        self.repo.commit("r01")

        # include_code_delta=False 必须跳过 _code_delta
        with mock.patch.object(status, "_code_delta", side_effect=AssertionError("should skip")):
            st_skip = status.unit_state(DOC, "body", root=self.repo.root,
                                        units=self.units, gv=self.gv,
                                        include_code_delta=False)
        self.assertEqual(st_skip.code_delta, {})

        # include_code_delta=True 必须精确统计非二进制文本增删行（design 单元）
        du = table.Unit(key="code", path="rewrite-notes/meta/design/t.md", chapters=(),
                        kind="design", inputs=(), roles=(table.Role("editor", "p1"),),
                        gates=(), step=5)
        units_with_code = {**self.units, "code": du}
        self.repo.write("rewrite-notes/meta/design/t.md", "# Design\n§1.1 `os/kernel/src/lib.rs`\n")
        self.repo.commit("add design")
        self.repo.write_report(DOC, du, 1, "editor", r1,
                               verdicts=[f"- {p} OK — §1.1" for p in ("§1", "§1.1")])
        self.repo.commit("r01 design")
        st_skip = status.unit_state(DOC, "code", root=self.repo.root,
                                    units=units_with_code, gv=self.gv,
                                    include_code_delta=False)
        self.assertEqual(st_skip.code_delta, {})
        st_full = status.unit_state(DOC, "code", root=self.repo.root,
                                    units=units_with_code, gv=self.gv,
                                    include_code_delta=True)
        self.assertEqual(st_full.code_delta,
                         {"files": 1, "added": 4, "deleted": 1, "since": r1[:12]})

    def test_code_comment_ascii_never_calls_unit_state(self) -> None:
        self.repo.write("rewrite-notes/meta/design/t.md", "# Design\n§1.1 `os/kernel/src/lib.rs`\n")
        u = table.Unit(key="code", path="rewrite-notes/meta/design/t.md", chapters=(),
                       kind="design", inputs=(), roles=(table.Role("editor", "p1"),),
                       gates=(), step=5)
        head = self.gv.head()
        # 预存一条中文注释：无评审轮或上一轮之前已存在时都不应拦
        self.repo.write("os/kernel/src/lib.rs", "// 预存中文\npub fn f() {}\n")
        self.repo.commit("preexisting cjk")
        with mock.patch.object(status, "unit_state", side_effect=AssertionError("no recursion")):
            rc0 = gates._code_comment_ascii(self.gv, DOC, u)
        self.assertEqual(rc0, 0)

        # 记一轮评审后新增一条中文注释 -> 必须返回 1，且仍不调 unit_state
        self.repo.write_report(DOC, u, 1, "editor", self.gv.head(),
                               verdicts=[f"- {p} OK — §1.1" for p in ("§1", "§1.1")])
        self.repo.commit("r01")
        self.repo.write("os/kernel/src/lib.rs", "// 预存中文\n// 新增中文注释\npub fn f() {}\n")
        self.repo.commit("new cjk comment")
        with mock.patch.object(status, "unit_state", side_effect=AssertionError("no recursion")):
            rc1 = gates._code_comment_ascii(self.gv, DOC, u)
        self.assertEqual(rc1, 1)

        # 改为英文注释 -> 返回 0
        self.repo.write("os/kernel/src/lib.rs", "// 预存中文\n// english comment\npub fn f() {}\n")
        self.repo.commit("fix comment")
        with mock.patch.object(status, "unit_state", side_effect=AssertionError("no recursion")):
            rc2 = gates._code_comment_ascii(self.gv, DOC, u)
        self.assertEqual(rc2, 0)
        self.assertNotEqual(head, self.gv.head())

    def test_round_shared_context_computes_upstream_once(self) -> None:
        calls: list[str] = []
        orig_uh = status._unit_state_at_head

        def spy_uh(doc, key, *a, **kw):
            calls.append(key)
            return orig_uh(doc, key, *a, **kw)

        gv = gitview.GitView(self.repo.root)
        head = gv.head()
        st = status.unit_state(DOC, "body", root=self.repo.root, gv=gv,
                               units=self.units, include_code_delta=False)
        with mock.patch.object(status, "_unit_state_at_head", side_effect=spy_uh):
            shared = cli._round_shared_context(DOC, "body", self.units["body"],
                                               self.repo.root, gv, st,
                                               self.units, head)
        self.assertEqual(shared["ce_lines"], [])
        self.assertEqual(shared["scope_lines"], [])
        self.assertEqual(set(shared["up_states"]), set(self.units["body"].inputs))
        # 每个上游（含传递上游）只真正计算一次，不重复计算
        self.assertEqual(len(calls), len(set(calls)))
        self.assertEqual(set(calls), {"outline", "fact", "scope"})


if __name__ == "__main__":
    unittest.main()
