"""codeset — 本篇代码集：设计文档声明的落点与 doc_code_ref 的 C 真值。

code 单元的必读集与 CE 机械门的被审清单都从这里来（沿用旧引擎的判据）：
  · doc_code_ref.csv 里本篇的 C 源
  · 设计文档里写到的 os/ 路径（目录展开）
  · 设计文档里写到的裸 *.rs 文件名（按 os/ 树 basename 解析；命中过多的通用名跳过）
CE 门与 design-review 只审 os/**/*.rs，去掉 build.rs、集成测试与 qemu 脚本目录。

## 判定的代码范围（`<NN>-code-scope.txt`）

一个大文件里往往只有少数符号属于本篇（D01 的 `misc.rs` 5000 余行里只有
`getinfo_kinfo` 一族）。收窄「判什么」的裁决随设计冻结，落在设计文档旁边的
`<NN>-code-scope.txt`：

    # ruled: <谁> <日期>
    os/kernel/src/misc.rs — getinfo_kinfo, kinfo_payload
    os/libs/minix-boot/src/kernel_info.rs — KernelInfo, validate_requiring_sources

`—` 左边是文件，右边是逗号分隔的符号；`#` 之后是注释。首行必须是 `# ruled:`，
没有裁决文件时按上面三条全量派生（其他篇不受影响）。这个文件**只收窄评审者的
判断范围**（任务说明里直接列出）；必读集、CE 机械门、验收口径都不因它缩小——
文件仍按整文件 sha 冻结，机械门照旧扫全文件。

另可写 `!` 开头的行，显式标注**归他篇**的符号（只有这些名字会被机械拒收，
其余范围内外一律只给提示，避免误伤 `KernelInfo::validate_view`、测试名这类写法）：

    ! os/kernel/src/misc.rs — dispatch_trace, dispatch_update, getinfo_cpu_ticks

### 「度」的定义

- 1 度：设计文档正文自己点到的符号（锚点或反引号）。
- 2 度：被 1 度符号的契约直接牵涉的符号（例如载荷类型、校验入口）——不再向外扩展。
  D01 取 2 度；理由是这个文件里 `trace`/`update`/`sprof` 各族属于后面的篇。
"""
from __future__ import annotations

import re

from . import table
from .gitview import GitView

AMBIGUOUS_RS = 8
_SCOPE_RULED = re.compile(r"^#\s*ruled:\s*\S+\s+\d{4}-\d{2}-\d{2}\s*$")


def scope_path(unit_path: str) -> str:
    """设计文档路径 → 代码范围裁决文件的仓库相对路径（与 test-scope 同款命名）。"""
    p = unit_path.split("/")[-1]
    num = p[:2]
    prefix = unit_path.rsplit("/", 1)[0]
    return f"{prefix}/{num}-code-scope.txt"


def scope_symbols(root, unit_path: str) -> dict[str, list[str]] | None:
    """读 `<NN>-code-scope.txt`：`{文件: [符号...]}`（本篇认领的）；没有裁决文件返回 None。

    `!` 开头的行的符号归他篇，不进这个表（用 `scope_foreign` 取）。只做派生：
    返回 None 时调用方保持全量行为，绝不因文件缺失而失败。
    """
    from pathlib import Path

    p = Path(root) / scope_path(unit_path)
    if not p.is_file():
        return None
    lines = p.read_text(encoding="utf-8").splitlines()
    if not lines or not _SCOPE_RULED.match(lines[0].strip()):
        return None
    out: dict[str, list[str]] = {}
    for raw in lines[1:]:
        text = raw.split("#", 1)[0].strip()
        if not text or text.startswith("!"):
            continue
        path, _, syms = text.partition("—")
        path = path.strip()
        if not path.startswith("os/"):
            continue
        items = [s.strip() for s in syms.split(",") if s.strip()]
        out.setdefault(path, []).extend(items)
    return out or None


def scope_foreign(root, unit_path: str) -> dict[str, list[str]]:
    """读 `!` 行：显式归他篇的符号 `{文件: [符号...]}`；无文件返回空表。

    只有这些名字会被验收机械拒收；其余符号（含 `A::b`、测试名等写法）只做提示。
    """
    from pathlib import Path

    p = Path(root) / scope_path(unit_path)
    if not p.is_file():
        return {}
    lines = p.read_text(encoding="utf-8").splitlines()
    if not lines or not _SCOPE_RULED.match(lines[0].strip()):
        return {}
    out: dict[str, list[str]] = {}
    for raw in lines[1:]:
        text = raw.split("#", 1)[0].strip()
        if not text.startswith("!"):
            continue
        path, _, syms = text[1:].partition("—")
        path = path.strip()
        if not path.startswith("os/"):
            continue
        items = [s.strip() for s in syms.split(",") if s.strip()]
        out.setdefault(path, []).extend(items)
    return out


def missing_symbols(root, symbols: dict[str, list[str]]) -> list[str]:
    """校验每个文件存在、每个符号真的在该文件里；返回问题清单（空 = 全通过）。"""
    from pathlib import Path

    root = Path(root)
    gaps: list[str] = []
    for rel, syms in symbols.items():
        fp = root / rel
        if not fp.is_file():
            gaps.append(f"范围文件不存在：{rel}")
            continue
        src = fp.read_text(encoding="utf-8", errors="replace")
        for s in syms:
            if s not in src:
                gaps.append(f"{rel} 里找不到符号 {s}")
    return gaps


def _ls(gv: GitView, rel: str, rev: str = "HEAD") -> list[str]:
    return [p for p in gv.list_files(rev, rel)]


def code_set(gv: GitView, doc: str, unit: table.Unit, rev: str = "HEAD") -> list[str]:
    key = ("codeset", doc, unit.path, rev)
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
    text = gv.show(rev, unit.path) or ""
    for mm in re.finditer(r"os/[A-Za-z0-9_./-]*[A-Za-z0-9_]", text):
        q = mm.group(0)
        fp = gv.root / q
        if fp.is_file():
            files.add(q)
        elif fp.is_dir():
            files.update(_ls(gv, q, rev))
    by_base: dict[str, list[str]] = {}
    for q in _ls(gv, "os", rev):
        if q.endswith(".rs"):
            by_base.setdefault(q.rsplit("/", 1)[-1], []).append(q)
    for mm in re.finditer(r"(?<![A-Za-z0-9_./-])([A-Za-z0-9_-]+\.rs)(?![A-Za-z0-9_])", text):
        hits = by_base.get(mm.group(1), [])
        if 0 < len(hits) <= AMBIGUOUS_RS:
            files.update(hits)
    res = sorted(files)
    cache[key] = res
    return res


def ce_files(gv: GitView, doc: str, unit: table.Unit, rev: str = "HEAD") -> list[str]:
    return [q for q in code_set(gv, doc, unit, rev)
            if q.startswith("os/") and q.endswith(".rs")
            and not q.endswith("/build.rs")
            and "/tests/" not in q
            and not q.startswith("os/qemu-tests/")]
