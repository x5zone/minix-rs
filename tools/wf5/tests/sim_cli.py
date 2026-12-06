"""sim_cli — 用假评审者驱动真实 CLI 的随机序列模拟器（测试用）。

它走的是 `wf5 next` 说的那条路：fix（真实改文件 + Refs/P3 提交）、round（真实派发、
接受、入库）、done（真实核验与门）。每轮之后跑 `audit`，并断言：
  · 有 open finding 时下一步只能是修；
  · 开轮时没有 open finding；
  · done 之后没有可再触发的未结项；
  · status 两次调用逐字一致。
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import random
import sqlite3
import tempfile
from pathlib import Path
from unittest import mock

from tools.wf5 import cli, config, report, status, table
from tools.wf5.tests import fixture

DOC = fixture.DOC
MODEL = config.DEFAULT_MODEL
POS = ("§1", "§1.1", "§2", "§2.1")
BASE = fixture.BODY_TEXT
LOC = "§1.1"


class Sim:
    def __init__(self, seed: int):
        self.rng = random.Random(seed)
        self.repo = fixture.Repo()
        self.units = fixture.seed(self.repo)
        from tools.wf5.gitview import GitView
        self.gv = GitView(self.repo.root)
        self.db = tempfile.mktemp(prefix="wf5-sim-oc-", suffix=".db")
        self.zc = tempfile.mktemp(prefix="wf5-sim-zc-", suffix=".db")
        self.sc = tempfile.mktemp(prefix="wf5-sim-sc-", suffix=".json")
        self.markers: dict[str, str] = {}
        self.fix_counts: dict[str, int] = {}
        self._make_zcode()
        env = {
            "WF5_ROOT": str(self.repo.root),
            "WF_OPENCODE_DB": self.db,
            "WF_ZCODE_DB": self.zc,
            "WF5_FAKE_SCENARIO": self.sc,
            "PATH": str(Path(__file__).resolve().parent) + os.pathsep + os.environ.get("PATH", ""),
            "WF5_NO_SANDBOX": "1",     # 假评审者不在真实路径上；沙箱由 canary 自测覆盖
        }
        self.patchers = [mock.patch.dict(os.environ, env),
                         mock.patch.object(table, "units_for", lambda doc: self.units)]
        for p in self.patchers:
            p.start()
        self.scenario({"mode": "ok"})

    def close(self) -> None:
        for p in self.patchers:
            p.stop()
        self.repo.close()
        for p in (self.db, self.zc, self.sc, self.db + ".fake.json"):
            if os.path.exists(p):
                os.unlink(p)

    # -- 基础 ---------------------------------------------------------------
    def _make_zcode(self) -> None:
        con = sqlite3.connect(self.zc)
        con.execute("CREATE TABLE session(id TEXT PRIMARY KEY, parent_id TEXT, time_created INTEGER)")
        con.execute("CREATE TABLE message(id TEXT PRIMARY KEY, session_id TEXT, "
                    "time_created INTEGER, data TEXT, sequence INTEGER)")
        con.execute("CREATE TABLE part(id TEXT PRIMARY KEY, message_id TEXT, session_id TEXT, "
                    "time_created INTEGER, data TEXT, sequence INTEGER)")
        con.execute("INSERT INTO session VALUES('sess_author','',1)")
        con.commit()
        con.close()

    def scenario(self, obj: dict) -> None:
        Path(self.sc).write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")

    def cli(self, *args: str) -> int:
        # CLI 会打印状态与总结；模拟器里静音，日志只留每步一行
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            return cli.main(list(args))

    def state(self):
        return status.unit_state(DOC, "body", root=self.repo.root, units=self.units,
                                 gv=self.gv)

    def _text(self) -> str:
        return (self.repo.root / "rewrite-notes/t.md").read_text(encoding="utf-8")

    def _write_text(self, text: str) -> None:
        (self.repo.root / "rewrite-notes/t.md").write_text(text, encoding="utf-8")

    # -- 主对话的动作 -------------------------------------------------------
    def fix_all(self) -> None:
        st = self.state()
        for f in st.findings.values():
            if f.state != "open":
                continue
            self.fix_counts[f.id] = self.fix_counts.get(f.id, 0) + 1
            self.markers[f.id] = f"已修{f.id}-{self.fix_counts[f.id]}"
            markers = "".join(f"{self.markers[k]}。" for k in sorted(self.markers))
            self._write_text(BASE.replace("正文甲。", "正文甲。" + markers))
            self.repo.commit(("Refs: " if f.blocking else "P3: ") + f.id)

    def waive(self, fid: str) -> None:
        mid = "msg_" + fid.replace("-", "")
        con = sqlite3.connect(self.zc)
        text = f"作者豁免 {fid}，这是作者原话。"
        con.execute("INSERT INTO message VALUES(?, 'sess_author', 1, ?, 1)",
                    (mid, json.dumps({"role": "user", "synthetic": False}, ensure_ascii=False)))
        con.execute("INSERT INTO part VALUES(?, ?, 'sess_author', 1, ?, 1)",
                    ("part_" + mid, mid,
                     json.dumps({"type": "text", "text": text}, ensure_ascii=False)))
        con.commit()
        con.close()
        rc = self.cli("author", "waive", "--doc", DOC, "--finding", fid, "--mid", mid,
                      "--digest", f"作者豁免 {fid}")
        assert rc == 0, f"waive 失败 {fid}"

    def change_rules(self) -> None:
        p = self.repo.root / "prompt/review-rules/L0.md"
        p.write_text(p.read_text(encoding="utf-8") + "改一条。\n", encoding="utf-8")
        self.repo.commit("改规则")

    # -- 一轮的输入 ---------------------------------------------------------
    def _scenario_for_round(self, st) -> dict:
        n = len(st.rounds) + 1
        findings = []
        for k in range(self.rng.choice([0, 0, 1, 1, 2])):
            level = self.rng.choice(["P0", "P1", "P2", "P3", "P3"])
            findings.append({"level": level, "location": LOC,
                             "claim": f"第 {n} 轮的第 {k} 个问题", "basis": "§1"})
        pending_open = [f.id for f in st.findings.values()
                        if f.state == "open" and f.blocking]
        resolved = {f.id: self.markers.get(f.id, f"已修{f.id}")
                    for f in st.findings.values() if f.state == "fixed"}
        # 15%：把一条已修复的阻断项判成「仍成立」，用来走到三次 OPEN 转作者
        fixed = [f for f in st.findings.values() if f.state == "fixed" and f.blocking]
        if fixed and self.rng.random() < 0.15:
            pick = self.rng.choice(fixed)
            resolved.pop(pick.id, None)
            pending_open.append(pick.id)
        out = {"mode": "ok", "findings": findings,
               "pending_open": pending_open, "resolved": resolved}
        return out

    def run(self, max_steps: int = 80) -> dict:
        for step in range(max_steps):
            st = self.state()
            again = self.state()
            assert (st.status, st.counter, st.next) == (again.status, again.counter, again.next)
            act = st.next["action"]
            if act == "done":
                assert self.cli("done", "--doc", DOC, "--unit", "body") == 0
                done = self.state()
                assert done.status == "done"
                assert done.next["action"] == "done"
                assert not [f for f in done.findings.values() if f.state in ("open", "fixed")]
                return {"terminal": "done", "steps": step, "rounds": len(done.rounds)}
            if act == "handoff":
                return {"terminal": "handoff", "steps": step, "rounds": len(st.rounds)}
            if act == "author":
                code = st.next.get("code")
                if code in ("gate_set_changed", "artifact_missing", "evidence_broken"):
                    # 这几类要作者改事实（表/产物/证据），模拟器不该自己造；
                    # 记为终态并断言状态确实需要作者。
                    assert st.status in ("changed_after_done", "waiting_artifact",
                                         "evidence_broken"), (code, st.status)
                    return {"terminal": "author", "steps": step,
                            "rounds": len(st.rounds), "code": code}
                if code == "rounds_exhausted":
                    return {"terminal": "handoff", "steps": step,
                            "rounds": len(st.rounds), "code": code}
                target = [f for f in st.findings.values()
                          if f.state in ("open", "fixed") and f.blocking
                          and f.open_rounds >= config.OPEN_MAX]
                assert target, ("author 动作却没有目标", code, st.status)
                self.waive(target[0].id)
                continue
            if act == "fix":
                self.fix_all()
                continue
            if act == "round":
                opens = [f for f in st.findings.values() if f.state == "open"]
                assert not opens, "有 open finding 却开轮"
                if self.rng.random() < 0.05:
                    self.change_rules()
                    continue
                self.scenario(self._scenario_for_round(st))
                rc = self.cli("round", "--doc", DOC, "--unit", "body", "--model", MODEL)
                assert rc == 0, f"round 失败（第 {step} 步）"
                assert self.cli("audit", "--doc", DOC, "--unit", "body") == 0, "audit 不过"
                continue
            raise AssertionError(f"意外的下一步 {act}")
        raise AssertionError("步数用尽仍未进入终态")
