"""性质测试：随机摆出「轮次 × 修复 × 提交」的序列，断言状态机的四条性质。

(a) 完成成立时，§1.7 的全部合取为真。
(b) 任意序列在不超过 rounds_max 轮内进入终态（done / handed_off / needs_author）。
(c) 有未修（open）的 finding 时，下一步只能是修，不会开轮。
(d) 进入完成时，最后一轮之后没有实质提交（即每个非豁免改动都被某一轮读过）。
"""
from __future__ import annotations

import random
import unittest
from unittest import mock

from tools.wf5 import artifact, config, report, status
from tools.wf5.gitview import GitView
from tools.wf5.tests import fixture

DOC = fixture.DOC
POS = ("§1", "§1.1", "§2", "§2.1")


class PropertyTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = fixture.Repo()
        self.addCleanup(self.repo.close)
        self.units = fixture.seed(self.repo)
        self.u = self.units["body"]
        self.gv = GitView(self.repo.root)
        self.step = 0

    def st(self):
        return status.unit_state(DOC, "body", root=self.repo.root, units=self.units,
                                 gv=self.gv)

    def _verdicts(self, findings: list[tuple[str, str, str]], fid_by_claim: dict) -> list[str]:
        opens = {loc: fid_by_claim[claim] for level, loc, claim, _b in findings
                 if level in ("P0", "P1", "P2")}
        out = []
        for p in POS:
            if p in opens:
                out.append(f"- {p} OPEN — {opens[p]}")
            else:
                out.append(f"- {p} OK — §1")
        return out

    def _round(self, rng: random.Random) -> None:
        n = len(self.st().rounds) + 1
        head = GitView(self.repo.root).head()
        kind = rng.choice(["clean", "clean", "blocking", "p3"])
        findings: list[tuple[str, str, str]] = []
        fid_by_claim = {}
        if kind == "blocking":
            level = rng.choice(["P0", "P1", "P2"])
            claim = f"第 {n} 轮发现的问题"
            findings = [(level, "§1.1", claim, "§1")]
            fid_by_claim[claim] = report.finding_id(DOC, "body", n, "editor", "§1.1", claim, level)
        elif kind == "p3":
            claim = f"第 {n} 轮的措辞"
            findings = [("P3", "§1.1", claim, "§1")]
        verdicts = self._verdicts(findings, fid_by_claim)
        # 已修复的阻断 finding：写 RESOLVED（引文是当前文本里唯一的标记）
        for f in self.st().findings.values():
            if f.state == "fixed" and f.blocking:
                marker = f"已修{f.id}"
                verdicts = [v for v in verdicts if not v.startswith(f"- {f.location} OK")]
                verdicts.append(f'- {f.location} RESOLVED — {f.id} — "{marker}"')
        self.repo.write_report(DOC, self.u, n, "editor", head, findings=findings,
                               verdicts=verdicts)
        self.repo.commit(f"r{n:02d} report")

    def _fix(self, st) -> bool:
        for f in st.findings.values():
            if f.state != "open":
                continue
            marker = f"已修{f.id}"
            text = fixture.BODY_TEXT.replace("正文甲。", f"正文甲（{marker}）。")
            self.repo.write("rewrite-notes/t.md", text)
            if f.blocking:
                self.repo.commit(f"Refs: {f.id}")
            else:
                self.repo.commit(f"P3: {f.id}")
            return True
        return False

    def test_random_sequences(self):
        for seed in range(4):
            with self.subTest(seed=seed):
                self.repo.close()
                self.repo = fixture.Repo()
                self.units = fixture.seed(self.repo)
                self.u = self.units["body"]
                self.gv = GitView(self.repo.root)
                rng = random.Random(seed)
                for _ in range(40):
                    st = self.st()
                    act = st.next["action"]
                    if act == "done":
                        self.assertGreaterEqual(st.counter, config.CLEAN_ROUNDS_NEEDED)
                        self.assertFalse([f for f in st.findings.values()
                                          if f.state in ("open", "fixed")])
                        self.assertTrue(st.upstream_ready)
                        self.assertLessEqual(len(st.rounds), config.ROUNDS_MAX)
                        last = st.rounds[-1]
                        self.assertTrue(last.rules_ok and last.upstream_ok)
                        gv = GitView(self.repo.root)
                        for c in gv.commits_between(last.commit, st.head):
                            parent = gv.parent(c)
                            if artifact.content_sig(gv, self.units["body"], c) == \
                                    artifact.content_sig(gv, self.units["body"], parent or ""):
                                continue
                            tr = status.gitview.trailers(gv.message(c))
                            self.assertTrue(tr.get("P3") or tr.get("Refs"),
                                            f"最后一轮之后有未标注的实质提交 {c}")
                        break
                    if act in ("handoff", "author"):
                        break
                    if act == "fix":
                        self.assertTrue(self._fix(st))
                        continue
                    if act == "round":
                        self.assertFalse([f for f in st.findings.values()
                                          if f.state == "open"], "有未修 finding 却开轮")
                        self._round(rng)
                        continue
                    self.fail(f"意外的下一步 {act}")
                else:
                    self.fail("40 步内没有进入终态")


if __name__ == "__main__":
    unittest.main()
