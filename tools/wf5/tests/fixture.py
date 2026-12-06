"""fixture — 纯函数测试用的临时仓库：真 git，假单元。

测试要能精确摆出「第几轮报了什么、修了没有、有没有提交」的序列，所以单元表与报告
都由测试自己造；这里只提供搭仓库与写证据的机械动作。
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import tempfile
from pathlib import Path

from tools.wf5 import config, report, table


def git(root: Path, *args: str) -> str:
    r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr}")
    return r.stdout


class Repo:
    def __init__(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="wf5-")
        self.root = Path(self._tmp.name)
        (self.root / "prompt/review-rules").mkdir(parents=True)
        (self.root / "prompt/review-rules/L0.md").write_text("# L0\n规则。\n", encoding="utf-8")
        (self.root / "prompt/review-rules/doc-review.md").write_text(
            "# doc-review\n判据。\n", encoding="utf-8")
        (self.root / "prompt/review-rules/style.md").write_text(
            "# style\n中文惯用法。\n", encoding="utf-8")
        (self.root / "prompt/briefs").mkdir(parents=True)
        (self.root / "prompt/briefs/editor.md").write_text(
            "# editor\n你是技术社区主编。\n", encoding="utf-8")
        (self.root / ".gitignore").write_text("tmp/\n", encoding="utf-8")
        git(self.root, "init", "-q")
        git(self.root, "config", "user.email", "t@example.com")
        git(self.root, "config", "user.name", "t")
        git(self.root, "config", "commit.gpgsign", "false")
        self.write("README.md", "test\n")
        self.commit("init")

    def close(self) -> None:
        self._tmp.cleanup()

    def write(self, rel: str, text: str) -> None:
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def commit(self, msg: str) -> str:
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "--allow-empty", "-m", msg)
        return git(self.root, "rev-parse", "HEAD").strip()

    def rules(self) -> str:
        from tools.wf5 import status
        from tools.wf5.gitview import GitView
        return status.rules_hash(GitView(self.root))

    def write_report(self, doc: str, unit: table.Unit, n: int, role: str, commit: str,
                     findings: list[tuple[str, str, str, str]] | None = None,
                     verdicts: list[str] | None = None,
                     rules: str | None = None,
                     upstream: dict[str, str] | None = None,
                     body_override: str | None = None,
                     units_table: dict[str, table.Unit] | None = None) -> str:
        """findings: [(level, location, claim, basis)]；verdicts: 原始 verdict 行正文。

        upstream 不给时按引擎的做法现算：各上游单元在该 commit 下的内容指纹。
        """
        if upstream is None:
            from tools.wf5 import artifact
            from tools.wf5.gitview import GitView
            gv = GitView(self.root)
            us = units_table or units()
            upstream = {ik: artifact.content_sig(gv, us[ik], commit)
                        for ik in unit.inputs if ik in us}
        lines = ["## Findings"]
        for level, loc, claim, basis in (findings or []):
            lines.append(f"- [{level}] {loc} — {claim} — 改一下 — 依据: {basis}")
        if not findings:
            lines.append("（无）")
        lines += ["", "## Verdicts"]
        lines += verdicts or []
        lines += ["", "## Probes", "- 回读: 无异常，共读一遍。"]
        body = body_override if body_override is not None else "\n".join(lines) + "\n"
        if not body.rstrip().endswith(report.END_MARKER):
            body = body.rstrip("\n") + f"\n{report.END_MARKER}\n"
        header = {"commit": commit, "unit": unit.key, "role": role, "round": f"r{n:02d}",
                  "dispatch": "ses_test", "rules": rules or self.rules(),
                  "upstream": upstream or {}, "reads": {},
                  "body_sha": hashlib.sha256(body.encode("utf-8")).hexdigest()}
        rel = config.report_path(doc, unit.key, n, role)
        self.write(rel, report.render_header(header) + body)
        # 每轮 plan 也入库：与报告头一致、只读（status 会核对）
        plan = {"round_id": f"r{n:02d}-test", "doc": doc, "unit": unit.key,
                "head": commit, "rules": header["rules"], "upstream": header["upstream"],
                "created_ms": 1,
                "roles": {role: {"dispatch": "ses_test", "out_rel": rel, "head": commit,
                                 "read_shas": {}, "positions": [],
                                 "prompt_rel": "tmp/test.prompt.md", "model": "opencode-go/hy4-flash",
                                 "bootstrap": "test", "corrections": []}}}
        self.write(config.plan_path(doc, unit.key, n),
                   json.dumps(plan, ensure_ascii=False, indent=1))
        return rel

    def set_gate(self, doc: str, unit: table.Unit, name: str, rc: int = 0) -> str:
        from tools.wf5 import status
        from tools.wf5.gitview import GitView
        gv = GitView(self.root)
        binding = status.gate_binding(gv, doc, unit, self.rules(), units(), gv.head())
        head = gv.head()
        # 门记录必须绑定到**引入它的那个提交**（引擎写记录时 commit 就是即将产生的
        # 那个 sha，status 会核对 added_commits[0] == rec["commit"]）。
        # 夹具没有「先写完再取 sha」的能力，用一个占位值再在 commit 之后回填。
        rec = {"gate": name, "commit": head, "binding": binding, "rc": rc,
               "at_ns": 1, "at": "2026-12-06T00:00:00+0000"}
        rel = f"{config.gate_dir(doc, unit.key)}/{name}@{head[:12]}.json"
        self.write(rel, json.dumps(rec, ensure_ascii=False, indent=1))
        return rel

    def set_gate_committed(self, doc: str, unit: table.Unit, name: str,
                           rc: int = 0) -> str:
        """写门记录并提交，然后把记录里的 commit 回填成引入提交并 amend。

        生产路径上引擎在写记录前就知道 sha 吗？不知道——它先 commit 再写记录？
        也不是：`gates.run` 先写记录、再 `git add`+`commit`，所以记录里的 commit
        是**写入前的 HEAD**。status 因此不能要求 `commit == added_commits[0]`；
        它只能要求「记录里的 commit 是引入提交的父提交」。
        这个夹具方法演示正确关系：引入提交的父 == rec.commit。"""
        rel = self.set_gate(doc, unit, name, rc)
        self.commit("门记录")
        return rel

    def author(self, doc: str, records: list[dict]) -> None:
        rel = config.author_path(doc)
        text = "\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n"
        self.write(rel, text)

    def done(self, doc: str, unit: table.Unit, commit: str) -> None:
        from tools.wf5 import artifact, status
        from tools.wf5.gitview import GitView
        gv = GitView(self.root)
        us = units()
        upstream = {ik: artifact.content_sig(gv, us[ik], commit) for ik in unit.inputs if ik in us}
        st = status.unit_state(doc, unit.key, root=self.root, units=us)
        self.write(config.done_path(doc, unit.key),
                   json.dumps({"commit": commit, "unit": unit.key, "upstream": upstream,
                               "rounds": len(st.rounds), "counter": st.counter,
                               "rules": st.rules,
                               # 引擎写的完成记录带 gates_unit（完成时的门清单）；
                               # 夹具照它写，否则就成了「旧记录」路径。
                               "gates": {g.name: 0 for g in unit.gates},
                               "gates_unit": sorted(g.name for g in unit.gates)},
                              ensure_ascii=False))


# ---------------------------------------------------------------------------
# 测试用的最小单元
# ---------------------------------------------------------------------------
DOC = "01-stage-kernel/01-test-doc"

SCOPE_TEXT = """# 范围

- **本篇主线**：把引导交接讲清楚。
- **纳入范围**：引导与交接。
"""

FACT_TEXT = """## F1 引导入口

事实一。

## F2 交接载荷

事实二。
"""

OUTLINE_TEXT = """## 1.1 引导

讲什么：引导。

## 1.2 交接

讲什么：交接。
"""

BODY_TEXT = """# 测试文档

## 1. 引导

### 1.1 入口

正文甲。

## 2. 交接

### 2.1 载荷

正文乙。
"""


def units() -> dict[str, table.Unit]:
    role = table.Role("editor", "prompt/briefs/editor.md")
    return {
        "scope": table.Unit("scope", 1, "rewrite-notes/meta/scope/t.md", "scope", (),
                            (role,), ()),
        "fact": table.Unit("fact", 2, "rewrite-notes/meta/fact/t.md", "fact", ("scope",),
                           (role,), ()),
        "outline": table.Unit("outline", 3, "rewrite-notes/meta/outline/t.md", "outline",
                              ("scope", "fact"), (role,), ()),
        "body": table.Unit("body", 4, "rewrite-notes/t.md", "doc", ("outline",),
                           (role,), (), chapters=("1.", "2.")),
    }


def _clean_two_rounds(repo: Repo, doc: str, unit: table.Unit) -> None:
    """真跑两个干净轮再写完成记录：done 分支要求计数器真的到 2，捷径不成立。"""
    from tools.wf5 import artifact
    from tools.wf5.gitview import GitView
    gv = GitView(repo.root)
    head = gv.head()
    art = artifact.at(gv, doc, unit, head)
    ids = [p.id for p in art.positions] if art else []
    cite = ids[0] if ids else "pre"
    verdicts = [f"- {p} OK — {cite}" for p in ids]
    for n in (1, 2):
        h = GitView(repo.root).head()
        repo.write_report(doc, unit, n, "editor", h, verdicts=verdicts)
        repo.commit(f"r{n:02d} report")
    c = GitView(repo.root).head()
    repo.done(doc, unit, c)
    repo.commit("done")


_TEMPLATE_REPO: Repo | None = None


def _build_seed(repo: Repo) -> None:
    repo.write("rewrite-notes/meta/scope/t.md", SCOPE_TEXT)
    repo.write("rewrite-notes/meta/fact/t.md", FACT_TEXT)
    repo.write("rewrite-notes/meta/outline/t.md", OUTLINE_TEXT)
    repo.write("rewrite-notes/t.md", BODY_TEXT)
    repo.commit("seed artifacts")
    # 上游单元真跑两个干净轮再完成：body 的下一步才可能到 done。
    units_ = units()
    for k in ("scope", "fact", "outline"):
        _clean_two_rounds(repo, DOC, units_[k])


def seed(repo: Repo) -> dict[str, table.Unit]:
    """每个测试拷贝一份预先建好的模板仓库（含上游两个干净轮），不再重复造提交。"""
    global _TEMPLATE_REPO
    import shutil
    if _TEMPLATE_REPO is None:
        tpl = Repo()
        _build_seed(tpl)
        _TEMPLATE_REPO = tpl
    for p in repo.root.iterdir():
        if p.is_dir():
            shutil.rmtree(p)
        else:
            p.unlink()
    shutil.copytree(_TEMPLATE_REPO.root, repo.root, dirs_exist_ok=True)
    return units()
