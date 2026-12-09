"""代码范围裁决（`<NN>-code-scope.txt`）的派生与校验。

范围收窄只改「判什么」：派生函数读裁决文件，缺文件时返回 None 让调用方保持全量行为。
这里钉四件事：文件缺失不失败、首行不合规不失败、符号对不上要报出来、
范围外符号不算越界（只在 finding 的锚点落在范围文件里时才判）。
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.wf5 import codeset

RULED = "# ruled: xzhao 2026-12-09\n"


class ScopeFile(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="wf5-scope-"))
        self.addCleanup(lambda: __import__("shutil").rmtree(self.tmp, ignore_errors=True))
        self.design = "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md"
        self.scope = self.tmp / codeset.scope_path(self.design)
        self.scope.parent.mkdir(parents=True, exist_ok=True)
        (self.tmp / "os/lib.rs").parent.mkdir(parents=True, exist_ok=True)
        (self.tmp / "os/lib.rs").write_text("pub struct A;\npub fn b() {}\n", encoding="utf-8")

    def _write(self, body: str) -> None:
        self.scope.write_text(body, encoding="utf-8")

    def test_scope_path_matches_test_scope_convention(self):
        self.assertEqual(codeset.scope_path(self.design),
                         "rewrite-notes/meta/design/01-stage-kernel/01-code-scope.txt")

    def test_missing_file_falls_back_to_full_set(self):
        self.assertIsNone(codeset.scope_symbols(self.tmp, self.design))

    def test_unruled_file_is_ignored(self):
        self._write("os/lib.rs — A\n")          # 缺 `# ruled:` 首行
        self.assertIsNone(codeset.scope_symbols(self.tmp, self.design))

    def test_parses_files_and_symbols(self):
        self._write(RULED + "os/lib.rs — A, b  # 注释\n")
        self.assertEqual(codeset.scope_symbols(self.tmp, self.design), {"os/lib.rs": ["A", "b"]})

    def test_comments_and_blank_lines_ignored(self):
        self._write(RULED + "\n# 说明行\nos/lib.rs — A\n")
        self.assertEqual(codeset.scope_symbols(self.tmp, self.design), {"os/lib.rs": ["A"]})

    def test_non_os_paths_are_skipped(self):
        self._write(RULED + "minix3/main.c — main\nos/lib.rs — A\n")
        self.assertEqual(codeset.scope_symbols(self.tmp, self.design), {"os/lib.rs": ["A"]})

    def test_missing_symbol_is_reported(self):
        self._write(RULED + "os/lib.rs — A, nope\n")
        syms = codeset.scope_symbols(self.tmp, self.design)
        gaps = codeset.missing_symbols(self.tmp, syms)
        self.assertEqual(len(gaps), 1)
        self.assertIn("nope", gaps[0])

    def test_missing_file_is_reported(self):
        self._write(RULED + "os/absent.rs — A\n")
        gaps = codeset.missing_symbols(self.tmp, {"os/absent.rs": ["A"]})
        self.assertIn("不存在", gaps[0])

    # ── `!` 行：显式归他篇，验收只拒这些名字 ──

    def test_bang_lines_are_foreign_not_owned(self):
        self._write(RULED + "os/lib.rs — A\n! os/lib.rs — b\n")
        self.assertEqual(codeset.scope_symbols(self.tmp, self.design), {"os/lib.rs": ["A"]})
        self.assertEqual(codeset.scope_foreign(self.tmp, self.design), {"os/lib.rs": ["b"]})

    def test_foreign_is_empty_without_file(self):
        self.assertEqual(codeset.scope_foreign(self.tmp, self.design), {})

    def test_foreign_is_empty_when_unruled(self):
        self._write("!\nos/lib.rs — b\n")
        self.assertEqual(codeset.scope_foreign(self.tmp, self.design), {})
