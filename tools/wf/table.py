"""table — 每个（单元，角色）一行：必读集、禁读集、要给的 verdict、要查的机械门与它的坏样本。

14 步的差异全在这张表里，不在引擎里。表属于规则（提案 P7、P9）：改表就是改规则，
跑文档期间不得改表；表由作者审定。

试点先登记 D01 的前三个单元：scope → fact → Ch1&&Ch2 大纲。其余单元在试点通过后补。
"""
from __future__ import annotations

from dataclasses import dataclass, field

DOC = "01-stage-kernel/01-boot-shim-bootstrap"
_META = f"rewrite-notes/meta/{{kind}}/{DOC}.md"


@dataclass(frozen=True)
class Role:
    """一个评审角色在本单元里的职责。"""

    name: str
    brief: str                       # 角色职责说明（相对仓库根），必读


@dataclass(frozen=True)
class Gate:
    """一道机械门。`bad_sample` 是它必须拒绝的输入；配不出有意义的坏样本时 form_only=True，
    并在 progress 里如实计数。"""

    name: str
    argv: tuple[str, ...]            # {artifact} 会被替换成产物路径
    bad_sample: str
    form_only: bool = False
    internal: str = ""               # 内建门的名字（非空时忽略 argv）


@dataclass(frozen=True)
class Unit:
    key: str
    step: int
    path: str
    kind: str                        # scope / fact / outline
    inputs: tuple[str, ...]          # 上游单元 key（顺序即依赖顺序）
    roles: tuple[Role, ...]
    gates: tuple[Gate, ...]
    note: str = ""
    strict_revalidate: bool = False   # C 模式：任何改动之后本单元全量重判（只在实测回归逃逸时开）


UNITS: dict[str, Unit] = {
    "scope": Unit(
        key="scope", step=1, kind="scope",
        path=_META.format(kind="scope"),
        inputs=(),
        roles=(Role("scope-auditor", "prompt/briefs/scope-auditor.md"),),
        gates=(Gate("scope-check",
                    ("python3", "tools/scope-check.py", "{artifact}"),
                    "tools/wf/samples/bad-scope.md", form_only=True),
               Gate("scope-no-facts", (), "tools/wf/samples/bad-scope-facts.md",
                    internal="scope_no_facts")),
        note="verdict 行：每个顶层列表项一行；可引用条目 scope#ML-n"),
    "fact": Unit(
        key="fact", step=2, kind="fact",
        path=_META.format(kind="fact"),
        inputs=("scope",),
        roles=(Role("fact-auditor", "prompt/briefs/fact-auditor.md"),),
        gates=(Gate("anchor-zero",
                    ("python3", "tools/anchor-zero-check.py", "{artifact}"),
                    "tools/wf/samples/bad-fact.md"),
               Gate("scope-coverage", (), "tools/wf/samples/bad-fact.md",
                    internal="scope_coverage")),
        note="verdict 行：每个二级节一行；可引用条目 scope#ML-n"),
    "outline-ch12": Unit(
        key="outline-ch12", step=3, kind="outline",
        path=f"rewrite-notes/meta/outline/{DOC}-ch12.md",
        inputs=("scope", "fact"),
        roles=(Role("instructional-outline", "prompt/briefs/instructional-outline.md"),
               Role("editor-outline", "prompt/briefs/editor-outline.md"),
               Role("reader-b", "prompt/briefs/reader-b.md")),
        gates=(Gate("outline-contract",
                    ("python3", "tools/outline-contract-check.py", "{artifact}"),
                    "tools/wf/samples/bad-outline.md", form_only=True),
               Gate("anchors-unique", (), "tools/wf/samples/bad-outline-anchors.md",
                    internal="anchors_unique"),
               Gate("three-arch-line", (),
                    "tools/wf/samples/bad-outline-three-arch.md",
                    internal="three_arch_line")),
        note="verdict 行：每个有正文的节一行；可引用条目 scope#ML-n、fact#Fn、§N.M"),
}

# 一篇文档的单元顺序：顺序即依赖，上一篇没收敛不开下一篇。
DOCS: dict[str, tuple[str, ...]] = {
    DOC: ("scope", "fact", "outline-ch12"),
}

# 禁读集：评审会话不得读取的路径模式（针对本轮运行目录与账本目录，由引擎填充具体前缀）。
FORBIDDEN_PATTERNS: tuple[str, ...] = ("/reports/", "/ledger/")


def role_brief(engine_or_units, name: str) -> str:
    """按角色名找它的 brief；找不到时抛错（跨单元提出者必须有 brief 才能合成一行）。"""
    units = getattr(engine_or_units, "units", engine_or_units)
    for u in units.values():
        for r in u.roles:
            if r.name == name:
                return r.brief
    raise KeyError(f"没有角色 {name} 的 brief")


def unit_for(doc: str, key: str) -> Unit:
    if doc not in DOCS:
        raise KeyError(f"未登记的篇：{doc}")
    if key not in DOCS[doc]:
        raise KeyError(f"{doc} 没有单元 {key}")
    return UNITS[key]


def all_paths(doc: str) -> list[str]:
    return [UNITS[k].path for k in DOCS[doc]]
