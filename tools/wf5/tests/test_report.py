"""报告解析与模板的测试。"""
from __future__ import annotations

import hashlib
import unittest

from tools.wf5 import report


HEADER = {"commit": "a" * 40, "unit": "body", "role": "editor", "round": "r01",
          "dispatch": "ses_x", "rules": "abc", "upstream": {}, "reads": {},
          "body_sha": ""}


def build(body: str) -> str:
    h = dict(HEADER)
    h["body_sha"] = hashlib.sha256(body.encode("utf-8")).hexdigest()
    return report.render_header(h) + body


BODY = """## Findings
- [P1] §1.1 — 事实与锚点不符 — 改成锚点支持的表述 — 依据: fact#F2
- [P3] §2.1 — 措辞生硬 — 换一个说法 — 依据: §2.1
- 回读: 从 §1.1 读到 §2.1，未发现断层。
## Verdicts
- §1 OK — fact#F1
- §1.1 OPEN — F-0123456789ab
- §2 OK — fact#F2
- §2.1 OK — fact#F2
## Probes
- 可删句: §2.1 括注可省。
"""


class ParseTest(unittest.TestCase):
    def test_valid_report(self):
        rep = report.parse(build(BODY))
        self.assertEqual(len(rep.findings), 2)
        self.assertEqual(rep.findings[0].level, "P1")
        self.assertEqual(rep.findings[0].basis, ["fact#F2"])
        verdicts = {(v.location, v.verdict) for v in rep.verdicts}
        self.assertIn(("§1.1", "OPEN"), verdicts)
        self.assertTrue(any(n.startswith("回读:") for n in rep.notes))
        self.assertTrue(any(n.startswith("可删句:") for n in rep.notes))

    def test_no_header_is_not_evidence(self):
        rep, errs = report.parse_partial(BODY)
        self.assertTrue(errs)
        self.assertFalse(rep.header)

    def test_placeholder_rejected(self):
        with self.assertRaises(report.ReportFormatError) as cm:
            report.parse(build("## Findings\n- [<级别>] <位置> — <主张>\n## Verdicts\n"
                               "- §1 <OK|OPEN>\n## Probes\n（无）\n"))
        self.assertIn("占位符", str(cm.exception))

    def test_retracted_rejected(self):
        body = "## Findings\n（无）\n## Verdicts\n- §1 RETRACTED — F-0123456789ab\n## Probes\n（无）\n"
        with self.assertRaises(report.ReportFormatError) as cm:
            report.parse(build(body))
        self.assertIn("没有撤回", str(cm.exception))

    def test_resolved_requires_quote(self):
        body = "## Findings\n（无）\n## Verdicts\n- §1 RESOLVED — F-0123456789ab\n## Probes\n（无）\n"
        with self.assertRaises(report.ReportFormatError) as cm:
            report.parse(build(body))
        self.assertIn("原文片段", str(cm.exception))

    def test_blocking_requires_basis(self):
        body = "## Findings\n- [P1] §1.1 — 主张 — 修法\n## Verdicts\n- §1 OK — §1\n## Probes\n（无）\n"
        with self.assertRaises(report.ReportFormatError):
            report.parse(build(body))

    def test_extra_section_rejected(self):
        body = "## Findings\n（无）\n## Verdicts\n- §1 OK — §1\n## Probes\n（无）\n## 备注\n多了\n"
        with self.assertRaises(report.ReportFormatError):
            report.parse(build(body))

    def test_template_has_three_sections(self):
        tpl = report.template(["§1", "§1.1"], ["fact#F1"], "§1", [("F-0123456789ab", "§1.1")],
                              no_ok=["§1.1"])
        for s in ("## Findings", "## Verdicts", "## Probes"):
            self.assertIn(s, tpl)
        self.assertIn("RESOLVED — F-0123456789ab", tpl)
        self.assertNotIn("- §1.1 <OK|OPEN>", tpl)

    def test_roundtrip(self):
        rep = report.parse(build(BODY))
        body = rep.render()
        again = report.parse(build(body))
        self.assertEqual([(f.level, f.location, f.claim) for f in rep.findings],
                         [(f.level, f.location, f.claim) for f in again.findings])
        self.assertEqual([(v.location, v.verdict) for v in rep.verdicts],
                         [(v.location, v.verdict) for v in again.verdicts])

    def test_header_body_sha_binds_body(self):
        text = build(BODY)
        header, body = report.split_header(text)
        self.assertEqual(header["body_sha"], hashlib.sha256(body.encode("utf-8")).hexdigest())


class VerdictWordOrderTest(unittest.TestCase):
    """RESOLVED 行的等价词序：位置、finding id、引文都在，只是顺序不同。"""

    def test_finding_id_before_resolved_is_accepted(self):
        v = report._parse_verdict(
            '§Ch1. 核心抽象 — F-da29212d3b89 — RESOLVED — "六个有读者字段"')
        self.assertEqual(v.location, "§Ch1. 核心抽象")
        self.assertEqual(v.verdict, "RESOLVED")
        self.assertEqual(v.finding_id, "F-da29212d3b89")
        self.assertEqual(v.quote, "六个有读者字段")

    def test_canonical_order_still_works(self):
        v = report._parse_verdict(
            '§Ch1. 核心抽象 RESOLVED — F-da29212d3b89 — "六个有读者字段"')
        self.assertEqual(v.finding_id, "F-da29212d3b89")

    def test_resolved_without_id_is_still_rejected(self):
        with self.assertRaises(report.ReportFormatError):
            report._parse_verdict('§Ch1. 核心抽象 RESOLVED — "只有引文"')


class CitationTailTest(unittest.TestCase):
    """引用尾部的标点与只写章号的缩写。"""

    def _resolver(self):
        from tools.wf5 import artifact, gitview, table
        from tools.wf5.gitview import GitView
        from tools.wf5 import config
        gv = GitView(config.ROOT)
        units = table.units_for("01-stage-kernel/01-boot-shim-bootstrap")
        return artifact.Resolver(gv, "01-stage-kernel/01-boot-shim-bootstrap",
                                 units["code"], "HEAD", units)

    def test_trailing_punctuation_is_stripped(self):
        r = self._resolver()
        self.assertIsNotNone(r.resolve("§1.2,"))
        self.assertIsNotNone(r.resolve("§Ch3. 决策清单 —"))

    def test_resolve_cite_accepts_sentence_fragments(self):
        # 实测：评审者把「依据」写成 `§Ch1.`（带句点），resolve_cite 逐字符比对
        # 判解析不到，整轮移交。引用应当走同一套归一。
        from tools.wf5 import artifact
        r = self._resolver()
        self.assertTrue(artifact.resolve_cite(r, "§Ch1."))
        self.assertTrue(artifact.resolve_cite(r, "§2.2"))
        self.assertFalse(artifact.resolve_cite(r, "§9.9"))

    def test_chapter_only_reference_resolves_when_unique(self):
        r = self._resolver()
        got = r.resolve("§Ch1.")
        self.assertIsNotNone(got)
        self.assertEqual(got[2].id, "§Ch1. 核心抽象")


if __name__ == "__main__":
    unittest.main()
