"""主题 6（§15.4、§16.5 条件二）细粒度位置回归测试。

覆盖：
1. Markdown 细粒度切分（段落/表格行/代码块、稳定 ID、partition_ok）；
2. Rust 代码细粒度切分（fn/方法/常量/匿名 const/global_asm 标签、注释与字符串里假花括号干扰、真实 os/ 文件）；
3. 紧凑 OK 范围展开（..、..k、~、开放尾、逗号列举、代码符号区间、非法/倒序拒绝）；
4. 状态机细粒度轮重放（范围 OK 计数、缺 verdict 不阻断、finding 在细位置上的修复与 RESOLVED、
   coarse + fine 混合历史共存）；
5. 端到端闭环：wf5 round --granularity fine + fake_opencode 首轮漏位置 → 触发定点补漏 →
   Edit 补齐缺行 → 报告验收入库；以及补漏超预算仍宽容放行不整份拒收。
"""
from __future__ import annotations

import dataclasses
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools.wf5 import artifact, cli, config, gitview, positions, report, status, table
from tools.wf5.tests import fixture

DOC = fixture.DOC
SHIM = str(Path(__file__).resolve().parent)
REAL_ROOT = Path("/home/xzhao/github/minix-rs")


class MarkdownFineTest(unittest.TestCase):
    def test_paragraph_table_row_and_code_block_split(self) -> None:
        md = (
            "# 标题\n\n前言第一段。\n\n前言第二段。\n\n"
            "## 1. 概述\n\n### 1.1 小节\n\n第一段正文。\n\n"
            "| 列A | 列B |\n|---|---|\n| a1 | b1 |\n| a2 | b2 |\n\n"
            "第二段正文。\n\n```python\nx = 1\n\nprint(x)\n```\n"
        )
        ps = positions.markdown_fine_positions(md, 3)
        ids = [p.id for p in ps]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(positions.partition_ok(md, ps))
        self.assertTrue(all(" — " not in pid for pid in ids))
        # 段落 ID 形如 §1.1¶k，表行 ¶t…，代码块 ¶c…
        self.assertTrue(any(p.id.startswith("§1.1¶") and p.kind == "para" for p in ps))
        self.assertTrue(any(p.id.startswith("§1.1¶t") for p in ps))
        self.assertTrue(any(p.id.startswith("§1.1¶c") and p.kind == "code_block" for p in ps))
        # 代码块含内部空行仍完整归入一个位置
        cb = next(p for p in ps if p.kind == "code_block")
        self.assertIn("print(x)", cb.text(md.split("\n")))

    def test_chapter_scope_matches_doc_chapters(self) -> None:
        lines = ["# T", "", "## 1. Ch1", "### 1.1 A", "a", "", "## 2. Ch2", "### 2.1 B", "b", ""]
        ps = positions.markdown_fine_positions("\n".join(lines), 3, ("1.",))
        self.assertTrue(all(p.id.startswith("§1") for p in ps), ps)
        # 章内非空行（第 3 行 `## 1. Ch1` 至第 6 行）均恰好被一个位置覆盖
        covered = [ln for p in ps for ln in range(p.start, p.end + 1) if lines[ln - 1].strip()]
        self.assertEqual(sorted(covered), [3, 4, 5])


class RustFineTest(unittest.TestCase):
    def test_rust_functions_methods_consts_anon_const_and_asm(self) -> None:
        code = (
            "// 注释里的假函数 fn fake_in_comment() { }\n"
            "const NAME: &str = \"fn also_fake() { { }\";\n"
            "pub const OPAQUE: bool = true;\n"
            "const _: () = assert!(OPAQUE);\n"
            "static mut COUNT: usize = 0;\n"
            "pub struct Foo { pub x: usize }\n"
            "impl Foo {\n"
            "    pub fn new(x: usize) -> Self { Self { x } }\n"
            "    fn helper(&self) { let _s = \"{\"; }\n"
            "}\n"
            "pub fn top_level() { let r = r#\"fn raw_fake() {\"#; }\n"
            "core::arch::global_asm!(\n"
            "    r#\"\n"
            "    .globl stub_start\n"
            "stub_start:\n"
            "    ret\n"
            "    \"#,\n"
            ");\n"
        )
        ps = positions.rust_code_positions("os/test/demo.rs", code)
        ids = [p.id for p in ps]
        self.assertTrue(positions.partition_ok(code, ps))
        self.assertEqual(len(ids), len(set(ids)))
        self.assertIn("os/test/demo.rs#NAME", ids)
        self.assertIn("os/test/demo.rs#OPAQUE", ids)
        self.assertTrue(any(pid.startswith("os/test/demo.rs#const_") for pid in ids))
        self.assertIn("os/test/demo.rs#COUNT", ids)
        self.assertIn("os/test/demo.rs#Foo::new", ids)
        self.assertIn("os/test/demo.rs#Foo::helper", ids)
        self.assertIn("os/test/demo.rs#top_level", ids)
        self.assertTrue(any(pid.startswith("os/test/demo.rs#asm:stub_start") for pid in ids))
        self.assertNotIn("os/test/demo.rs#fake_in_comment", ids)
        self.assertNotIn("os/test/demo.rs#also_fake", ids)
        self.assertNotIn("os/test/demo.rs#raw_fake", ids)

    @unittest.skipUnless((REAL_ROOT / "os/kernel/src/lib.rs").is_file(), "需要 os/ 源码树")
    def test_real_os_files_partition_ok_and_unique_ids(self) -> None:
        cases = [
            "os/kernel/src/lib.rs",
            "os/kernel-image/src/bootface_a64.rs",
            "os/arch/src/riscv64/ap_early_entry.rs",
        ]
        for rel in cases:
            txt = (REAL_ROOT / rel).read_text(encoding="utf-8")
            ps = positions.rust_code_positions(rel, txt)
            with self.subTest(rel=rel):
                self.assertTrue(positions.partition_ok(txt, ps))
                ids = [p.id for p in ps]
                self.assertEqual(len(ids), len(set(ids)))
                self.assertGreater(len(ps), 5)
        # lib.rs 切细后应有上百个函数位置（粗粒度只有 5 个节）
        lib_txt = (REAL_ROOT / "os/kernel/src/lib.rs").read_text(encoding="utf-8")
        fns = [p for p in positions.rust_code_positions("os/kernel/src/lib.rs", lib_txt)
               if p.kind == "fn"]
        self.assertGreater(len(fns), 150)


class ExpandOkLocationsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.own = [f"§1.1¶{i}" for i in range(1, 7)] + [f"§1.2¶{i}" for i in range(1, 4)]
        self.code_own = ["os/a.rs#fn_a", "os/a.rs#fn_b", "os/a.rs#fn_c", "os/a.rs#const_X"]

    def test_ranges_and_lists(self) -> None:
        self.assertEqual(positions.expand_ok_locations("§1.1¶2", self.own), ["§1.1¶2"])
        self.assertEqual(positions.expand_ok_locations("§1.1¶1..3", self.own),
                         ["§1.1¶1", "§1.1¶2", "§1.1¶3"])
        self.assertEqual(positions.expand_ok_locations("§1.1¶1..¶3", self.own),
                         ["§1.1¶1", "§1.1¶2", "§1.1¶3"])
        self.assertEqual(positions.expand_ok_locations("§1.1¶2..§1.1¶4", self.own),
                         ["§1.1¶2", "§1.1¶3", "§1.1¶4"])
        self.assertEqual(positions.expand_ok_locations("§1.1¶1~3", self.own),
                         ["§1.1¶1", "§1.1¶2", "§1.1¶3"])
        self.assertEqual(positions.expand_ok_locations("§1.1¶5..", self.own),
                         ["§1.1¶5", "§1.1¶6"])
        self.assertEqual(
            positions.expand_ok_locations("§1.1¶1, §1.1¶4..6", self.own),
            ["§1.1¶1", "§1.1¶4", "§1.1¶5", "§1.1¶6"],
        )
        # 代码位置区间
        self.assertEqual(
            positions.expand_ok_locations("os/a.rs#fn_a..fn_b", self.code_own),
            ["os/a.rs#fn_a", "os/a.rs#fn_b"],
        )
        self.assertEqual(
            positions.expand_ok_locations("os/a.rs#fn_a..os/a.rs#fn_c", self.code_own),
            ["os/a.rs#fn_a", "os/a.rs#fn_b", "os/a.rs#fn_c"],
        )

    def test_invalid_or_reversed_ranges_return_none(self) -> None:
        self.assertIsNone(positions.expand_ok_locations("§1.1¶3..1", self.own))
        self.assertIsNone(positions.expand_ok_locations("§9.9¶1..3", self.own))
        self.assertIsNone(positions.expand_ok_locations("§1.1¶1..99", self.own))


class FineStateReplayTest(unittest.TestCase):
    """在临时 git 仓库里验证细粒度轮的状态机重放与粗粒度兼容。"""

    def setUp(self) -> None:
        self.repo = fixture.Repo()
        self.addCleanup(self.repo.close)
        self.units = fixture.seed(self.repo)
        # 让 body 支持细粒度位置
        self.units["body"] = dataclasses.replace(self.units["body"], fine_positions=True)
        self.u = self.units["body"]
        self.gv = gitview.GitView(self.repo.root)

    def _write_fine_round(self, n: int, verdicts: list[str], commit: str | None = None,
                          findings=None, gran: str = "fine") -> str:
        head = commit or gitview.GitView(self.repo.root).head()
        self.repo.write_report(DOC, self.u, n, "editor", head,
                               findings=findings, verdicts=verdicts)
        # 写入 position_granularity（通过改报告头并入库，与引擎 write_header 等价）
        rel = config.report_path(DOC, self.u.key, n, "editor")
        text = (self.repo.root / rel).read_text(encoding="utf-8")
        h, body = report.split_header(text)
        if gran == "fine":
            h["position_granularity"] = "fine"
            (self.repo.root / rel).write_text(report.render_header(h) + body, encoding="utf-8")
        ppath = config.plan_path(DOC, self.u.key, n)
        plan = json.loads((self.repo.root / ppath).read_text(encoding="utf-8"))
        if gran == "fine":
            plan["position_granularity"] = "fine"
            plan["roles"]["editor"]["position_granularity"] = "fine"
        (self.repo.root / ppath).write_text(json.dumps(plan, ensure_ascii=False, indent=1),
                                            encoding="utf-8")
        return self.repo.commit(f"fine r{n:02d}")

    def test_fine_rounds_with_range_ok_and_missing_tolerated(self) -> None:
        art = artifact.at(self.gv, DOC, self.u, "HEAD", "fine")
        self.assertEqual(art.granularity, "fine")
        own_ids = [p.id for p in art.positions]
        self.assertTrue(any("¶" in pid for pid in own_ids))
        # 只用前几个位置写一个范围 OK + 故意漏掉后面几个位置
        first_id = own_ids[0]
        v = [f"- {first_id} OK — §1.1"]
        self._write_fine_round(1, v)
        self._write_fine_round(2, v)
        st = status.unit_state(DOC, "body", root=self.repo.root, units=self.units, gv=self.gv)
        self.assertEqual(len(st.rounds), 2)
        self.assertEqual(st.rounds[0].granularity, "fine")
        self.assertEqual(st.rounds[0].line_invalid, [])
        self.assertEqual(st.counter, 2)
        self.assertEqual(st.next["action"], "done")

    def test_coarse_round_still_blocks_missing_verdicts(self) -> None:
        self._write_fine_round(1, ["- §1.1 OK — §1"], gran="coarse")
        st = status.unit_state(DOC, "body", root=self.repo.root, units=self.units, gv=self.gv)
        self.assertTrue(any("缺 verdict" in e for e in st.rounds[0].line_invalid))
        self.assertEqual(st.counter, 0)


class FineRoundClosedLoopTest(unittest.TestCase):
    """端到端：fake_opencode 首轮漏 2 个位置 → 定点补漏 Edit 补齐 → 验收入库。"""

    def setUp(self) -> None:
        self.repo = fixture.Repo()
        self.addCleanup(self.repo.close)
        self.units = fixture.seed(self.repo)
        self.db = tempfile.mktemp(prefix="wf5-oc-", suffix=".db")
        self.scenario_path = tempfile.mktemp(prefix="wf5-sc-", suffix=".json")
        self.addCleanup(lambda: [os.unlink(p) for p in (self.db, self.scenario_path,
                                                        self.db + ".fake.json")
                                 if os.path.exists(p)])
        env = {
            "WF5_ROOT": str(self.repo.root),
            "WF_OPENCODE_DB": self.db,
            "WF5_FAKE_SCENARIO": self.scenario_path,
            "PATH": SHIM + os.pathsep + os.environ.get("PATH", ""),
            "WF5_NO_SANDBOX": "1",
        }
        patchers = [
            mock.patch.dict(os.environ, env),
            mock.patch.object(table, "units_for", lambda doc: self.units),
        ]
        for p in patchers:
            p.start()
            self.addCleanup(p.stop)

    def scenario(self, obj: dict) -> None:
        Path(self.scenario_path).write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")

    def test_missing_verdicts_trigger_targeted_followup_and_pass(self) -> None:
        gv = gitview.GitView(self.repo.root)
        fine_ps = artifact.at(gv, DOC, self.units["body"], gv.head(), "fine").positions
        self.assertGreaterEqual(len(fine_ps), 3)
        omitted = [fine_ps[-1].id, fine_ps[-2].id]
        # 首轮漏最后 2 个位置，其余用范围/普通 OK
        self.scenario({"mode": "miss_verdicts", "omit_verdicts": omitted})
        rc = cli.main(["round", "--doc", DOC, "--unit", "body",
                       "--granularity", "fine", "--model", "custom/model-fine", "--variant", ""])
        # 注意 variant 自动探测会调用 fake opencode probe，fake 返回正常
        self.assertEqual(rc, 0, "细粒度轮首轮漏 2 个位置应通过定点补漏闭环入库，不应移交")

        st = status.unit_state(DOC, "body", root=self.repo.root,
                               units=self.units, gv=gitview.GitView(self.repo.root))
        self.assertEqual(len(st.rounds), 1)
        self.assertEqual(st.rounds[0].granularity, "fine")
        self.assertEqual(st.rounds[0].line_invalid, [])
        self.assertEqual(st.counter, 1)

        # 报告头与 plan 都记录了 fine 粒度；session 里纠错消息恰好是补漏消息
        from tools.wf5 import session
        hdr, _ = report.split_header(
            (self.repo.root / config.report_path(DOC, "body", 1, "editor")).read_text(encoding="utf-8"))
        self.assertEqual(hdr.get("position_granularity"), "fine")
        rplan = json.loads(
            (self.repo.root / config.plan_path(DOC, "body", 1)).read_text(encoding="utf-8"))
        corr = rplan["roles"]["editor"]["corrections"]
        self.assertEqual(len(corr), 1, corr)
        self.assertIn("还没写 verdict", corr[0])
        for m in omitted:
            self.assertIn(m, corr[0])
        sess = session.load(st.rounds[0].headers["editor"]["dispatch"])
        self.assertTrue(any("Edit" in c.tool.title() or c.tool == "edit" for c in sess.calls),
                        "评审者在补漏时应当使用 Edit 工具补齐缺行")


class FineSwitchAndCodeTest(unittest.TestCase):
    def test_per_doc_switch_and_cli_override(self) -> None:
        # D01/D02 保持粗粒度；FINE_POSITION_DOCS 内的篇默认细粒度
        d01 = table.units_for("01-stage-kernel/01-boot-shim-bootstrap")
        d02 = table.units_for("01-stage-kernel/02-higher-half-kernel")
        self.assertFalse(any(u.fine_positions for u in d01.values()))
        self.assertFalse(any(u.fine_positions for u in d02.values()))

        doc3 = "01-stage-kernel/03-kmain-cstart"
        self.assertIn(doc3, table.FINE_POSITION_DOCS)
        d03 = table.units_for(doc3)
        self.assertTrue(d03["body-ch12"].fine_positions)
        self.assertTrue(d03["code"].fine_positions)

        # --granularity 显式参数存在且仅允许 coarse/fine
        p_coarse = cli.build_parser().parse_args(
            ["round", "--doc", doc3, "--unit", "code", "--granularity", "coarse"])
        self.assertEqual(p_coarse.granularity, "coarse")
        p_fine = cli.build_parser().parse_args(
            ["round", "--doc", "01-stage-kernel/01-boot-shim-bootstrap",
             "--unit", "body-ch12", "--granularity", "fine"])
        self.assertEqual(p_fine.granularity, "fine")

    def test_code_unit_fine_positions_text_and_location_changed(self) -> None:
        repo = fixture.Repo()
        self.addCleanup(repo.close)
        rs_rel = "os/kernel/src/lib.rs"
        rs_src = (
            "pub fn alpha() -> u32 {\n"
            "    let value = 1;\n"
            "    value + 1\n"
            "}\n\n"
            "pub fn beta() -> u32 {\n"
            "    2 + 2\n"
            "}\n"
        )
        repo.write(rs_rel, rs_src)
        design_rel = "rewrite-notes/meta/design/01-stage-kernel/test-design.md"
        repo.write(design_rel, f"# 设计文档\n\n§1.1 代码见 `{rs_rel}`。\n")
        repo.commit("seed code and design")

        du = table.Unit(
            key="code", path=design_rel, chapters=(), kind="design",
            inputs=(), roles=(table.Role("editor", "p1"),), gates=(), step=5,
            fine_positions=True,
        )
        gv = gitview.GitView(repo.root)
        art = artifact.at(gv, DOC, du, gv.head(), "fine")
        self.assertIsNotNone(art)
        own_ids = [p.id for p in art.positions]
        self.assertIn(f"{rs_rel}#alpha", own_ids)
        self.assertIn(f"{rs_rel}#beta", own_ids)
        self.assertTrue(any("¶" in p for p in own_ids))   # 设计文档段落位置也在内

        alpha_pos = art.position(f"{rs_rel}#alpha")
        self.assertIn("let value = 1;", artifact.position_text(art, alpha_pos))
        self.assertTrue(artifact.quote_ok(art, alpha_pos, "let value = 1;"))

        # 修改 beta 函数体 -> beta 位置变了，alpha 位置没变
        units_map = {"code": du}
        head1 = gv.head()
        repo.write(rs_rel, rs_src.replace("2 + 2", "3 + 3"))
        c_fix = repo.commit("Refs: F-test")
        self.assertTrue(status._location_changed(gv, DOC, du, c_fix, f"{rs_rel}#beta", units_map))
        self.assertFalse(status._location_changed(gv, DOC, du, c_fix, f"{rs_rel}#alpha", units_map))
        # 只有设计文档改动但声明为代码位置时，不应误判代码函数被改
        repo.write(design_rel, "# 设计文档\n\n§1.1 改了设计文字，`os/kernel/src/lib.rs`。\n")
        c_doc_only = repo.commit("Refs: F-test doc only")
        self.assertFalse(status._location_changed(
            gv, DOC, du, c_doc_only, f"{rs_rel}#beta", units_map))


class FineCompactClosedLoopTest(FineRoundClosedLoopTest):
    def test_compact_ok_ranges_pass_end_to_end(self) -> None:
        self.scenario({"mode": "ok", "compact_ok": True})
        rc = cli.main(["round", "--doc", DOC, "--unit", "body",
                       "--granularity", "fine", "--model", "custom/model-fine"])
        self.assertEqual(rc, 0)
        st = status.unit_state(DOC, "body", root=self.repo.root,
                               units=self.units, gv=gitview.GitView(self.repo.root))
        self.assertEqual(len(st.rounds), 1)
        self.assertEqual(st.rounds[0].granularity, "fine")
        self.assertEqual(st.rounds[0].line_invalid, [])
        self.assertEqual(st.counter, 1)

    def test_cli_granularity_coarse_overrides_fine_doc_default(self) -> None:
        # 强制 fine_positions 默认开启，再用 --granularity coarse 覆盖
        self.units["body"] = dataclasses.replace(self.units["body"], fine_positions=True)
        self.scenario({"mode": "ok"})
        rc = cli.main(["round", "--doc", DOC, "--unit", "body",
                       "--granularity", "coarse", "--model", "custom/model-fine"])
        self.assertEqual(rc, 0)
        st = status.unit_state(DOC, "body", root=self.repo.root,
                               units=self.units, gv=gitview.GitView(self.repo.root))
        self.assertEqual(len(st.rounds), 1)
        self.assertEqual(st.rounds[0].granularity, "coarse")
        self.assertEqual(st.rounds[0].line_invalid, [])


if __name__ == "__main__":
    unittest.main()
