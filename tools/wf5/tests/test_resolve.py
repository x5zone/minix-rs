"""位置解析的容错：长括注标题的缩写、多前缀必须拒收。"""
from __future__ import annotations

import unittest

from tools.wf5 import artifact, positions


def _art(text: str) -> artifact.Artifact:
    lines = text.splitlines()
    body = "\n".join(lines) + "\n"
    return artifact.Artifact(unit_key="fact", kind="fact", text=body, lines=lines,
                             positions=positions.fact_entries(body), entries={})


class _FakeResolver(artifact.Resolver):
    """只喂一份 artifact，不碰 git。"""

    def __init__(self, art: artifact.Artifact, unit_key: str = "fact"):
        self.own = art
        self.unit = type("U", (), {"key": unit_key})()
        self.up = {}

    def candidates(self):
        out = []
        for p in self.own.positions:
            out.append((self.unit.key, self.own, p.id))
        for eid in self.own.entries:
            out.append((self.unit.key, self.own, eid))
        return out


class LongHeadingTest(unittest.TestCase):
    def test_abbreviated_long_heading_resolves_when_unique(self):
        art = _art("# t\n\n## 非主线（不在本篇展开）\n\n正文。\n")
        res = _FakeResolver(art)
        got = res.resolve("fact#非主线")
        self.assertIsNotNone(got, "唯一前缀应能解析")
        self.assertEqual(got[2].id, "fact#非主线（不在本篇展开）")

    def test_exact_id_still_resolves(self):
        art = _art("# t\n\n## 非主线（不在本篇展开）\n\n正文。\n")
        res = _FakeResolver(art)
        self.assertIsNotNone(res.resolve("fact#非主线（不在本篇展开）"))

    def test_ambiguous_prefix_is_rejected(self):
        art = _art("# t\n\n## 非主线甲\n\n甲。\n\n## 非主线乙\n\n乙。\n")
        res = _FakeResolver(art)
        self.assertIsNone(res.resolve("fact#非主线"), "多个位置同前缀时不能随便选一个")


def _unit_art(unit_key: str, kind: str, text: str) -> artifact.Artifact:
    lines = text.splitlines()
    body = "\n".join(lines) + "\n"
    return artifact.Artifact(
        unit_key=unit_key,
        kind=kind,
        text=body,
        lines=lines,
        positions=artifact.split_positions(body, type("U", (), {"kind": kind, "chapters": ()})()),
        entries=artifact.own_entries(body, type("U", (), {"kind": kind, "chapters": ()})()),
    )


class _MultiResolver(artifact.Resolver):
    """喂多单元 artifact，测试带单元前缀、跨单元隔离与最长前缀匹配。"""

    def __init__(self, own_key: str, arts: dict[str, artifact.Artifact], inputs: tuple[str, ...] = ()):
        self.own = arts[own_key]
        self.unit = type("U", (), {"key": own_key, "inputs": inputs})()
        self.up = {k: arts[k] for k in inputs if k in arts and k != own_key}


class ResolveCiteTest(unittest.TestCase):
    """主题 2（§14.4-A1）：最长前缀匹配、单元限定与严格边界回归测试。"""

    def _d02_like_resolver(self) -> _MultiResolver:
        fact = _unit_art("fact", "fact",
                         "# fact\n\n## F1: 三个接收对象\n内容。\n\n## F10: 第十条\n内容。\n")
        scope = _unit_art("scope", "scope", "# scope\n\n- ML-1: 引导主线\n- ML-10: 第十条主线\n")
        outline = _unit_art(
            "outline-ch12", "outline",
            "# 02-higher-half-kernel — Ch1&&Ch2 大纲\n\n"
            "## 本质 / 大纲原则\n正文。\n\n"
            "## 构件声明：章首段承接定位，不展开后续\n正文。\n\n"
            "## Ch1 大纲（理论）\n### 1. 概述\n正文。\n### 1.1 接收对象\n正文。\n\n"
            "## Ch2 大纲（C 源码分析）\n### 2.0 入口\n正文。\n\n"
            "## Ch3（不在本篇）\n正文。\n",
        )
        code = _unit_art(
            "code", "design",
            "# 02-design.v4 — 内核镜像：布局、映射与进入高半\n\n"
            "## Ch1. 核心抽象\n正文。\n\n"
            "## Ch2. 四条不变量\n正文。\n\n"
            "## Ch3. 决策清单\n正文。\n\n"
            "## Ch4. 衔接声明\n正文。\n",
        )
        body = _unit_art(
            "body-ch5", "doc",
            "# 02-higher-half-kernel\n\n## Ch1 理论\n### 1.1 节\n正文。\n\n"
            "## Ch2 源码\n### 2.1 节\n正文。\n\n"
            "## Ch5 证据\n### 5.1 证据节\n正文。\n",
        )
        arts = {"fact": fact, "scope": scope, "outline-ch12": outline, "code": code, "body-ch5": body}
        return _MultiResolver("body-ch5", arts, inputs=("fact", "scope", "outline-ch12", "code"))

    def test_accepts_real_d01_d02_rejected_samples(self):
        r = self._d02_like_resolver()
        positives = [
            "outline-ch12:§02-higher-half-kernel",
            "outline-ch12:§02-higher-half-kernel（章首证据边界）",
            "outline-ch12:§Ch1 大纲（理论）：章首段交代三问与边界",
            "outline-ch12:§Ch1 大纲（理论） 与 outline-ch12:§1.0：说明",
            "outline-ch12:§Ch2 大纲（C 源码分析）。",
            "outline-ch12:§Ch2",
            "outline-ch12:§1. 概述",
            "outline-ch12:§1.",
            "outline-ch12:§构件声明：章首段承接… 补充说明",
            "outline-ch12:§本质 / 大纲原则（ML-1/ML-2）：三问",
            "code:§Ch3. 决策清单：Ch3 按链接→加载→映射→交接给出对照",
            "code:§Ch3",
            "code:§Ch3.",
            "code:§Ch2.四条不变量",
            "code:§02-design.v4",
            "fact#F1（说明）",
            "fact:fact#F1",
            "fact:F1",
            "scope#ML-1 — 说明",
            "scope:ML-1",
            "参见 outline-ch12:§1.1",
            "§1.1. 尾部说明",
            "§Ch1. 核心抽象：说明",
        ]
        for cite in positives:
            with self.subTest(cite=cite):
                self.assertTrue(artifact.resolve_cite(r, cite), f"应解析成功：{cite}")

    def test_rejects_nonexistent_boundary_violations_and_ambiguity(self):
        r = self._d02_like_resolver()
        negatives = [
            "",
            "   ",
            "§9.9",
            "§1.9",
            "§10",
            "§1.1.9",
            "§1.1a",
            "fact#F10x",
            "style.md",
            "outline-ch12:§9.9",
            "outline-ch12:§1.9",
            # 省略号前内容不匹配真实标题
            "outline-ch12:§构件声明：完全无关…",
            # 限定了不包含该位置的单元：禁止跨单元泄漏
            "body-ch5:§Ch3",
            "code:§1.1",
            "outline-ch12:fact#F1",
            # 未知单元前缀
            "unknown-unit:§1.1",
        ]
        for cite in negatives:
            with self.subTest(cite=cite):
                self.assertFalse(artifact.resolve_cite(r, cite), f"不应解析成功：{cite}")

    def test_ambiguous_section_prefix_rejected(self):
        outline = _unit_art(
            "outline-ch12", "outline",
            "# t\n\n## Ch1 甲\n### 1.1 子节\n正文。\n\n## Ch1 乙\n### 1.2 子节\n正文。\n",
        )
        r = _MultiResolver("outline-ch12", {"outline-ch12": outline})
        self.assertFalse(artifact.resolve_cite(r, "outline-ch12:§Ch1"))
        self.assertFalse(artifact.resolve_cite(r, "outline-ch12:§Ch1（说明）"))

    def test_ambiguous_prefix_rejected(self):
        fact = _unit_art("fact", "fact", "# t\n\n## 非主线甲\n甲。\n\n## 非主线乙\n乙。\n")
        r = _MultiResolver("fact", {"fact": fact})
        self.assertFalse(artifact.resolve_cite(r, "fact#非主线"))
        self.assertFalse(artifact.resolve_cite(r, "fact:非主线"))

    def test_unique_prefix_against_f10_does_not_match_f1(self):
        scope = _unit_art("scope", "scope", "# scope\n\n- ML-10: 仅第十条\n")
        r = _MultiResolver("scope", {"scope": scope})
        self.assertFalse(artifact.resolve_cite(r, "scope#ML-1"))
        self.assertFalse(artifact.resolve_cite(r, "scope:ML-1"))
        self.assertTrue(artifact.resolve_cite(r, "scope#ML-10"))


if __name__ == "__main__":
    unittest.main()
