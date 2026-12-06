"""真实 CLI 的随机序列模拟（假评审者）。"""
from __future__ import annotations

import unittest

from tools.wf5.tests.sim_cli import Sim


class SimTest(unittest.TestCase):
    def test_random_cli_sequences(self):
        outcomes = []
        for seed in range(2):
            sim = Sim(seed)
            try:
                outcomes.append(sim.run(max_steps=80))
            finally:
                sim.close()
        # 至少有一次走到完成，且全部落在终态里
        self.assertTrue(all(o["terminal"] in ("done", "handoff") for o in outcomes), outcomes)
        self.assertTrue(any(o["terminal"] == "done" for o in outcomes), outcomes)


if __name__ == "__main__":
    unittest.main()
