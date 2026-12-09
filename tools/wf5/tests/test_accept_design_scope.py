"""`accept._semantics` 在 design（code）单元上跑通，且范围校验按 `!` 行生效。

2026-12-09 实测缺陷：`_semantics` 末尾原先有一句局部 `codeset = None`（后接
`from . import codeset as csm`），把 `codeset` 变成局部名；新加的范围派生在它
之前引用 `codeset`，设计单元的报告一进来就 `UnboundLocalError`，整轮跑完却
无法入库。这个测试直接调 `_semantics`，那个局部遮蔽会立刻抛出。
"""
from __future__ import annotations

import unittest

from tools.wf5 import accept, report, table
from tools.wf5.gitview import GitView
from tools.wf5.tests.test_status import Base

DOC = "01-stage-kernel/01-test-doc"
DESIGN = "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md"
SCOPE = "rewrite-notes/meta/design/01-stage-kernel/01-code-scope.txt"
DESIGN_TEXT = """# 测试设计

## Ch1. 核心抽象

### 1.1 入口

正文。

## Ch3. 决策清单

### 3.1 决策

正文。
"""


class _PreState:
    """空的前置状态：这些用例只关心本轮报告本身。"""

    findings: dict = {}


class SemanticsOnDesignUnit(Base):
    """范围文件在场时，design 单元的 `_semantics` 不炸，且只拒 `!` 行里的符号。"""

    def setUp(self) -> None:
        super().setUp()
        self.repo.write(DESIGN, DESIGN_TEXT)
        self.repo.write("os/lib.rs", "pub struct A;\npub fn b() {}\n")
        self.repo.commit("design + code")
        self.scope_path = self.repo.root / SCOPE
        self.scope_path.parent.mkdir(parents=True, exist_ok=True)
        # 一个真实存在的文件，符号 A 归本篇、b 归他篇
        self.scope_path.write_text(
            "# ruled: test 2026-12-09\n"
            "os/lib.rs — A\n"
            "! os/lib.rs — b\n", encoding="utf-8")
        self.repo.commit("scope file")
        self.design_unit = table.Unit("code", 5, DESIGN, "design", (), (), ())
        self.design_units = {"code": self.design_unit}

    def _run(self, findings: list[str], verdicts: list[str]) -> list[str]:
        body = "## Findings\n" + ("\n".join("- " + f for f in findings) or "（无）")
        body += "\n\n## Verdicts\n" + "\n".join("- " + v for v in verdicts)
        body += "\n\n## Probes\n- 删法: 去掉该字段后编译失败，见 os/lib.rs 的类型检查\n"
        body += "\nSUBAGENT WORK END\n"
        rep, errs = report.parse_body(body)
        self.assertEqual(errs, [], errs)
        gv = GitView(self.repo.root)
        plan = {"doc": DOC, "unit": "code", "role": "design-subtraction",
                "head": gv.head(), "round_id": "r01-test"}
        return accept._semantics(plan, rep, gv, _PreState(), self.design_units)

    def test_in_scope_finding_is_accepted(self):
        errs = self._run(
            ["[P1] §1.1 — [A](os/lib.rs) 缺测试 — 补测试 — 依据: fact#F1"],
            ["§1.1 OK — 依据: fact#F1"])
        self.assertEqual([e for e in errs if "越界" in e], [], errs)

    def test_foreign_symbol_finding_is_rejected(self):
        errs = self._run(
            ["[P1] §1.1 — [b](os/lib.rs) 越界 — 删掉 — 依据: fact#F1"],
            ["§1.1 OK — 依据: fact#F1"])
        self.assertTrue(any("已裁决归他篇" in e for e in errs), errs)

    def test_scope_file_absent_keeps_full_behavior(self):
        self.scope_path.unlink()
        self.repo.commit("drop scope file")
        errs = self._run(
            ["[P1] §1.1 — [b](os/lib.rs) 无范围文件时仍可判 — 删掉 — 依据: fact#F1"],
            ["§1.1 OK — 依据: fact#F1"])
        self.assertEqual([e for e in errs if "越界" in e], [], errs)


if __name__ == "__main__":
    unittest.main()
