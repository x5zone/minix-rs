"""codeset — 本篇代码集：设计文档声明的落点与 doc_code_ref 的 C 真值。

code 单元的必读集与 CE 机械门的被审清单都从这里来（沿用旧引擎的判据）：
  · doc_code_ref.csv 里本篇的 C 源
  · 设计文档里写到的 os/ 路径（目录展开）
  · 设计文档里写到的裸 *.rs 文件名（按 os/ 树 basename 解析；命中过多的通用名跳过）
CE 门与 design-review 只审 os/**/*.rs，去掉 build.rs、集成测试与 qemu 脚本目录。
"""
from __future__ import annotations

import re

from . import table
from .gitview import GitView

AMBIGUOUS_RS = 8


def _ls(gv: GitView, rel: str) -> list[str]:
    return [p for p in gv.list_files("HEAD", rel)]


def code_set(gv: GitView, doc: str, unit: table.Unit) -> list[str]:
    key = ("codeset", doc, unit.path)
    cache = getattr(gv, "_codeset", None)
    if cache is None:
        cache = {}
        gv._codeset = cache  # type: ignore[attr-defined]
    if key in cache:
        return cache[key]
    files: set[str] = set()
    for q in table._code_refs(doc):
        if (gv.root / q).is_file():
            files.add(q)
    text = gv.show("HEAD", unit.path) or ""
    for mm in re.finditer(r"os/[A-Za-z0-9_./-]*[A-Za-z0-9_]", text):
        q = mm.group(0)
        fp = gv.root / q
        if fp.is_file():
            files.add(q)
        elif fp.is_dir():
            files.update(_ls(gv, q))
    by_base: dict[str, list[str]] = {}
    for q in _ls(gv, "os"):
        if q.endswith(".rs"):
            by_base.setdefault(q.rsplit("/", 1)[-1], []).append(q)
    for mm in re.finditer(r"(?<![A-Za-z0-9_./-])([A-Za-z0-9_-]+\.rs)(?![A-Za-z0-9_])", text):
        hits = by_base.get(mm.group(1), [])
        if 0 < len(hits) <= AMBIGUOUS_RS:
            files.update(hits)
    res = sorted(files)
    cache[key] = res
    return res


def ce_files(gv: GitView, doc: str, unit: table.Unit) -> list[str]:
    return [q for q in code_set(gv, doc, unit)
            if q.startswith("os/") and q.endswith(".rs")
            and not q.endswith("/build.rs")
            and "/tests/" not in q
            and not q.startswith("os/qemu-tests/")]
