"""table — 每个（单元，角色）一行：必读集、禁读集、要给的 verdict、要查的机械门与它的坏样本。

14 步的差异全在这张表里，不在引擎里。表属于规则（提案 P7、P9）：改表就是改规则，
跑文档期间不得改表；表由作者审定。

D01–D10 共用同一套单元；每篇的路径由 units_for(doc) 生成。doc 单元的 `chapters`
把正文步骤限定到 `## N.` 章；代码单元以最新 design 文档为被审对象，C 源为必读集。
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STAGE = "01-stage-kernel"
DOC_IDS = (
    "01-boot-shim-bootstrap", "02-higher-half-kernel", "03-kmain-cstart",
    "04-platform-discovery", "05-clock-interrupt-init", "06-proc-init-boot-proc",
    "07-cross-space-init", "08-system-init-boot-finish", "09-vm-boot-protocol",
    "10-switch-to-user",
)
DOCS = {f"{STAGE}/{d}": (
    "scope", "fact", "outline-ch12", "body-ch12", "code",
    "outline-ch34", "body-ch34", "outline-ch5", "body-ch5",
    "outline-ch6", "body-ch6", "ch7", "seam",
) for d in DOC_IDS}

DESIGN = {
    "01": "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md",
    "02": "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md",
    "03": "rewrite-notes/meta/design/01-stage-kernel/03-design.v2.md",
    "04": "rewrite-notes/meta/design/01-stage-kernel/04-design.v2.md",
    "05": "rewrite-notes/meta/design/01-stage-kernel/05-design.v3.md",
    "06": "rewrite-notes/meta/design/01-stage-kernel/06-design.v1.md",
    "07": "rewrite-notes/meta/design/01-stage-kernel/07-design.v1.md",
    "08": "rewrite-notes/meta/design/01-stage-kernel/08-design.v2.md",
    "09": "rewrite-notes/meta/design/01-stage-kernel/09-design.v2.md",
    "10": "rewrite-notes/meta/design/01-stage-kernel/10-design.v2.md",
}
ALL_CHAPTERS = ("1.", "2.", "3.", "4.", "5.", "6.", "7.")


@dataclass(frozen=True)
class Role:
    """一个评审角色在本单元里的职责。"""
    name: str
    brief: str


@dataclass(frozen=True)
class Gate:
    """一道机械门。`bad_sample` 是它必须拒绝的输入；配不出有意义的坏样本时 form_only=True。

    `fast`：每轮之前跑的门。慢门（cargo test、qemu）只在 `wf5 done` 之前跑，
    免得一轮修一处就把全量回归跑一遍。"""
    name: str
    argv: tuple[str, ...]
    bad_sample: str
    form_only: bool = False
    internal: str = ""
    fast: bool = True
    timeout: int = 300          # 外部门的秒数上限；超时按失败登记
    docker: bool = False        # True：按 AGENTS.md 的权威配方在 minix-ci 镜像里跑（容器离线）


@dataclass(frozen=True)
class Unit:
    key: str
    step: int
    path: str
    kind: str                      # scope / fact / outline / doc / seam / design
    inputs: tuple[str, ...]
    roles: tuple[Role, ...]
    gates: tuple[Gate, ...]
    note: str = ""
    chapters: tuple[str, ...] = ()  # doc 单元：只审这些 `## N.` 章
    extra_reads: tuple[str, ...] = ()  # 评审者还必须整份读完的文件（代码等）


ROLE6 = ("beginner-me", "g18", "editor", "navigator", "reference", "instructional")
ROLE_OUTLINE = ("instructional-outline", "editor-outline", "reader-b")
ROLE_CODE = ("design-review", "code-correctness", "test-audit", "design-subtraction")


def _role(name: str) -> Role:
    return Role(name, f"prompt/briefs/{name}.md")


def _meta(doc: str, kind: str) -> str:
    return f"rewrite-notes/meta/{kind}/{doc}.md"


def _gate(name: str, argv: tuple[str, ...], sample: str = "n/a",
          internal: str = "", form_only: bool = False, fast: bool = True,
          timeout: int = 300, docker: bool = False) -> Gate:
    return Gate(name, argv, sample, form_only=form_only, internal=internal,
                fast=fast, timeout=timeout, docker=docker)


def _outline_gates() -> tuple[Gate, ...]:
    return (
        _gate("outline-contract", ("python3", "tools/outline-contract-check.py", "{artifact}"),
              "tools/wf5/samples/bad-outline.md", form_only=True),
        _gate("anchors-unique", (), "tools/wf5/samples/bad-outline-anchors.md",
              internal="anchors_unique"),
        _gate("three-arch-line", (), "tools/wf5/samples/bad-outline-three-arch.md",
              internal="three_arch_line"),
    )


def _body_gates(ch5: bool = False, ch6: bool = False) -> tuple[Gate, ...]:
    gates = [
        _gate("doc-style", ("bash", "tools/doc-style-lint.sh", "{artifact}"), form_only=True),
        _gate("tutorial-rubric", ("python3", "tools/tutorial-rubric-check.py", "{artifact}"),
              form_only=True),
        _gate("doc-density", ("bash", "tools/doc-code-density-check.sh", "{artifact}"),
              form_only=True),
        _gate("doc-citation", ("python3", "tools/doc-citation-check.py", "{artifact}"),
              form_only=True),
        _gate("anchor-zero", ("python3", "tools/anchor-zero-check.py", "{artifact}"),
              "tools/wf5/samples/bad-fact.md"),
    ]
    if ch5:
        gates.append(_gate("test-claims",
                           ("python3", "tools/test-claim-check.py", "--doc", "{artifact}",
                            "--root", "."), form_only=True))
    if ch6:
        gates.append(_gate("ch6-repro", ("python3", "tools/ch6-repro-check.py", "{artifact}",
                                          "--strict"), form_only=True))
    return tuple(gates)


def _code_refs(doc: str) -> tuple[str, ...]:
    """从 doc_code_ref.csv 取本篇的 C 源文件（代码评审必读）。"""
    p = ROOT / "rewrite-notes/meta/db/doc_code_ref.csv"
    if not p.is_file():
        return ()
    out = []
    with p.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("doc_id") == doc and row.get("code_path"):
                out.append(row["code_path"])
    return tuple(dict.fromkeys(out))


def units_for(doc: str) -> dict[str, Unit]:
    """生成一篇文档的 13 个单元。同一篇内 key 唯一，路径与章范围按 doc 生成。"""
    if doc not in DOCS:
        raise KeyError(f"未登记的篇：{doc}")
    short = doc.split("/")[-1]
    num = short[:2]
    docfile = f"rewrite-notes/{doc}.md"
    design = DESIGN.get(num)
    if not design:
        raise KeyError(f"{doc} 没有登记 design 文档")
    # 不在这里检查设计文档是否存在：scope/fact/outline 单元不需要它；设计文档未入库时，
    # 只有 code 单元会显示「产物不存在」，而不是整篇 status 直接崩溃（第 3 轮试点发现）。
    code_reads = _code_refs(doc)
    units: dict[str, Unit] = {
        "scope": Unit("scope", 1, _meta(doc, "scope"), "scope", (),
                      (_role("scope-auditor"),),
                      (_gate("scope-check", ("python3", "tools/scope-check.py", "{artifact}"),
                             "tools/wf5/samples/bad-scope.md", form_only=True),
                       _gate("scope-no-facts", (), "tools/wf5/samples/bad-scope-facts.md",
                             internal="scope_no_facts")),
                      note="verdict 行：每个顶层列表项一行；可引用条目 scope#ML-n"),
        "fact": Unit("fact", 2, _meta(doc, "fact"), "fact", ("scope",),
                     (_role("fact-auditor"),),
                     (_gate("anchor-zero", ("python3", "tools/anchor-zero-check.py",
                                            "{artifact}"), "tools/wf5/samples/bad-fact.md"),
                      _gate("scope-coverage", (), "tools/wf5/samples/bad-fact.md",
                            internal="scope_coverage")),
                     note="verdict 行：每个二级节一行；可引用条目 scope#ML-n"),
        "outline-ch12": Unit("outline-ch12", 3, f"rewrite-notes/meta/outline/{doc}-ch12.md",
                             "outline", ("scope", "fact"),
                             tuple(_role(r) for r in ROLE_OUTLINE),
                             _outline_gates(),
                             note="verdict 行：每个有正文的节一行；可引用条目 scope#ML-n、fact#Fn、§N.M"),
        "body-ch12": Unit("body-ch12", 4, docfile, "doc", ("outline-ch12", "fact"),
                          tuple(_role(r) for r in ROLE6), _body_gates(),
                          note="verdict 行：Ch1–Ch2 的每个 §N.M；可引用 outline-ch12 的 §N.M、fact#Fn",
                          chapters=("1.", "2.")),
        "code": Unit("code", 5, design, "design", ("fact", "body-ch12"),
                     tuple(_role(r) for r in ROLE_CODE),
                     # 权威编译门按 AGENTS.md 的配方：docker minix-ci + 宿主 registry 只读挂载、
                     # 容器离线。镜像本身不带 registry，联网更新索引在无人值守时会卡死。
                     (_gate("cargo-check",
                            ("docker", "run", "--rm", "-v", "{root}:/work",
                             "-v", "{cargo_registry}:/usr/local/cargo/registry:ro",
                             "-e", "CARGO_NET_OFFLINE=true", "-w", "/work/os", "-m", "2g",
                             "minix-ci:1.94", "cargo", "check", "-q"),
                            form_only=True, docker=True),
                      # 宿主单测/集成测试与 QEMU 真机门：跑哪些包、哪些脚本，由设计文档旁边的
                      # <NN>-test-scope.txt / <NN>-qemu-scope.txt 裁决（regress_gate.py）。
                      # 只在 done 之前跑：一轮修一处就把全量回归跑一遍太贵。
                      _gate("cargo-test", ("python3", "tools/wf5/regress_gate.py", "cargo-test",
                                           "--design", "{artifact}"), form_only=True,
                            fast=False, timeout=3600),
                      _gate("qemu-tests", ("python3", "tools/wf5/regress_gate.py", "qemu",
                                           "--design", "{artifact}"), form_only=True,
                            fast=False, timeout=7200),
                      # 设计审查的机械层（CE-01/03/04；me-agent 2026-12-04 代裁 B-1）：清单不是人工的
                      # code-freeze.json，而是引擎按本篇代码集派生的 {codeset}（Engine.gates 写出）。
                      _gate("code-excellence",
                            ("python3", "tools/code-excellence-check.py", "--freeze", "{codeset}",
                             "--only", "CE-01,CE-03,CE-04"), form_only=True)),
                     note="设计-代码一致性；必读集含 doc_code_ref 的 C 源与 CE 判据原文。代码冻结后本单元重开要先解冻。"
                          "回归门范围见同目录 test-scope/qemu-scope 裁决文件。",
                     extra_reads=code_reads + ("prompt/review-rules/code-excellence.md",)),
        "outline-ch34": Unit("outline-ch34", 7, f"rewrite-notes/meta/outline/{doc}-ch34.md",
                             "outline", ("code", "fact"),
                             tuple(_role(r) for r in ROLE_OUTLINE) + (_role("design-critic"),),
                             _outline_gates(),
                             note="三视角 3/3 + design-critic（不计入 3/3）；可引用 code 的 §N.M、fact#Fn"),
        "body-ch34": Unit("body-ch34", 8, docfile, "doc", ("outline-ch34", "code", "fact"),
                          tuple(_role(r) for r in ROLE6) + (_role("design-critic"),),
                          _body_gates(),
                          note="六视角 6/6 + design-critic（不计入 6/6）；Ch3–Ch4 的 §N.M",
                          chapters=("3.", "4.")),
        "outline-ch5": Unit("outline-ch5", 9, f"rewrite-notes/meta/outline/{doc}-ch5.md",
                            "outline", ("code", "fact"),
                            tuple(_role(r) for r in ROLE_OUTLINE), _outline_gates(),
                            note="Ch5 大纲；必须有可解析到 #[test] 的锚点（C1.8(d)）"),
        "body-ch5": Unit("body-ch5", 10, docfile, "doc", ("outline-ch5", "code"),
                         tuple(_role(r) for r in ROLE6) + (_role("ch5-test-claims"),),
                         _body_gates(ch5=True),
                         note="六视角 6/6 + ch5-test-claims；Ch5 的 §N.M",
                         chapters=("5.",)),
        "outline-ch6": Unit("outline-ch6", 11, f"rewrite-notes/meta/outline/{doc}-ch6.md",
                            "outline", ("code", "fact"),
                            tuple(_role(r) for r in ROLE_OUTLINE), _outline_gates(),
                            note="Ch6 大纲；命令/环境/预期可复现（C1.5）"),
        "body-ch6": Unit("body-ch6", 12, docfile, "doc", ("outline-ch6", "code"),
                         tuple(_role(r) for r in ROLE6), _body_gates(ch6=True),
                         note="六视角 6/6；Ch6 的 §N.M；围栏按 $ 拆条与状态（C1.5）",
                         chapters=("6.",)),
        "ch7": Unit("ch7", 13, docfile, "doc", ("body-ch34", "body-ch5", "body-ch6"),
                    (_role("mapping-auditor"), _role("content-checker")),
                    (_gate("doc-code-map", ("bash", "tools/doc-code-map.sh", "{artifact}"),
                           form_only=True),
                     _gate("notes-link", ("python3", "tools/notes-link-check.py",
                            "--base", "{docdir}", "{artifact}"),
                           form_only=True),
                     _gate("anchor-resolve", ("bash", "tools/anchor-resolve.sh", "{artifact}"),
                           form_only=True)),
                    note="§7.5 以正文可解析符号为下限（C1.4）；mapping 结构对账 + content 兑现核查",
                    chapters=("7.",)),
        "seam": Unit("seam", 14, docfile, "seam", ("ch7", "body-ch12", "body-ch34",
                                                   "body-ch5", "body-ch6"),
                     tuple(_role(r) for r in ROLE6), (),
                     note="只查衔接；每条 finding 必须给两个真实存在的节坐标（C1.7）",
                     chapters=ALL_CHAPTERS),
    }
    return units


_UNITS_CACHE: dict[str, dict[str, Unit]] = {}


def _cached(doc: str) -> dict[str, Unit]:
    if doc not in _UNITS_CACHE:
        _UNITS_CACHE[doc] = units_for(doc)
    return _UNITS_CACHE[doc]


# 兼容旧调用：D01 的完整单元表
UNITS = _cached(f"{STAGE}/{DOC_IDS[0]}")


def role_brief(engine_or_units, name: str) -> str:
    units = getattr(engine_or_units, "units", engine_or_units)
    if isinstance(units, dict) and all(isinstance(v, Unit) for v in units.values()):
        for u in units.values():
            for r in u.roles:
                if r.name == name:
                    return r.brief
    for doc in DOCS:
        for u in _cached(doc).values():
            for r in u.roles:
                if r.name == name:
                    return r.brief
    raise KeyError(f"没有角色 {name} 的 brief")


def unit_for(doc: str, key: str) -> Unit:
    if doc not in DOCS:
        raise KeyError(f"未登记的篇：{doc}")
    if key not in DOCS[doc]:
        raise KeyError(f"{doc} 没有单元 {key}")
    return _cached(doc)[key]


def all_paths(doc: str) -> list[str]:
    return [u.path for u in _cached(doc).values()]


# 禁读集：评审会话不得读取的路径模式。
FORBIDDEN_PATTERNS: tuple[str, ...] = ("/reports/", "/ledger/")
