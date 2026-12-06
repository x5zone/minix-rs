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


if __name__ == "__main__":
    unittest.main()
