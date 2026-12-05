"""positions — 把产物切成位置，并给出每个位置的内容 blob。

位置是 verdict、finding、复验、争议的共同粒度。对一份产物，位置切分必须满足两条：
  · 不重不漏：产物的每一行恰好属于一个位置。把一句话挪到别处，它仍然在某个位置里。
  · 标识稳定：位置 id 由标题文字（或编号、条目号）派生，不依赖行号。

三类产物各有切法：
  markdown_sections(text, level)  按标题切：每个级别 ≤ level 的标题开一个位置，
                                  直到下一个级别 ≤ level 的标题；首个标题之前的内容是「前言」
  fact_entries(text)              按二级标题切，`## F1 …` 的位置 id 是 `fact#F1`
  scope_items(text)               按 `- ML-n:` 列表项切，位置 id 是 `scope#ML-1`

内容 blob 是位置文本的 sha256；它只随位置内容变化，别处怎么改都不影响它。
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_FENCE_OPEN = re.compile(r"^\s*(`{3,}|~{3,})")
_NUMBERED = re.compile(r"^(\d+(?:\.\d+)*)\s+\S")
_FACT_ID = re.compile(r"^F-?(\d+)\b\s*(.*)$")
_SCOPE_ITEM = re.compile(r"^\s*[-*]\s+(ML-\d+)\s*[:：]\s*(.*)$")
_TOP_ITEM = re.compile(r"^[-*]\s+(?:\*\*([^*]+)\*\*|(\S+))")


@dataclass(frozen=True)
class Position:
    id: str          # 稳定标识，如 "§1.1" / "§本质 / 大纲原则" / "pre" / "fact#F1" / "scope#ML-1"
    label: str       # 人读的标签，如 "§1.1 接收对象：三件套"
    start: int       # 起始行（1 起）
    end: int         # 结束行（含）
    kind: str        # section / preamble / entry / item

    def text(self, lines: list[str]) -> str:
        return "\n".join(lines[self.start - 1:self.end])

    def blob(self, lines: list[str]) -> str:
        return hashlib.sha256(self.text(lines).encode("utf-8")).hexdigest()


def _fence_lines(lines: list[str]) -> set[int]:
    """代码围栏内的行号：围栏里的 `#` 不是标题。"""
    inside: set[int] = set()
    marker = ""
    for i, raw in enumerate(lines, 1):
        m = _FENCE_OPEN.match(raw)
        if m and not marker:
            marker = m.group(1)[0] * 3
            continue
        if marker and re.match(r"^\s*" + re.escape(marker[0]) + r"{3,}\s*$", raw):
            marker = ""
            continue
        if marker:
            inside.add(i)
    return inside


def _heading_id(text: str) -> str:
    m = _NUMBERED.match(text)
    return "§" + (m.group(1) if m else re.sub(r"\s+", " ", text.strip()))


def markdown_sections(text: str, level: int = 3) -> list[Position]:
    """按标题切分。级别 ≤ level 的标题各开一个位置；级别更高的标题属于它所在的位置。

    标题自己的行属于它开的位置。第一个被采纳的标题之前的所有行是「前言」位置（id 为 `pre`），
    没有这样的行时不产生前言位置。
    """
    lines = text.split("\n")
    fenced = _fence_lines(lines)
    starts: list[tuple[int, str, str]] = []      # (行号, id, 标题文字)
    for i, raw in enumerate(lines, 1):
        if i in fenced:
            continue
        m = _HEADING.match(raw)
        if m and len(m.group(1)) <= level:
            starts.append((i, _heading_id(m.group(2)), m.group(2).strip()))
    out: list[Position] = []
    if not starts:
        if text.strip():
            out.append(Position("pre", "前言", 1, len(lines), "preamble"))
        return out
    if starts[0][0] > 1:
        out.append(Position("pre", "前言", 1, starts[0][0] - 1, "preamble"))
    for k, (ln, pid, title) in enumerate(starts):
        end = starts[k + 1][0] - 1 if k + 1 < len(starts) else len(lines)
        out.append(Position(pid, f"§{title}" if not title[:1].isdigit() else f"§{title}",
                            ln, end, "section"))
    return out


def fact_entries(text: str) -> list[Position]:
    """fact 的条目：每个二级标题一个位置。`## F1 标题` 的 id 是 `fact#F1`，其余二级标题用标题文字。"""
    lines = text.split("\n")
    fenced = _fence_lines(lines)
    starts: list[tuple[int, str, str]] = []
    for i, raw in enumerate(lines, 1):
        if i in fenced:
            continue
        m = _HEADING.match(raw)
        if m and len(m.group(1)) == 2:
            title = m.group(2).strip()
            fm = _FACT_ID.match(title)
            pid = f"fact#F{fm.group(1)}" if fm else f"fact#{re.sub(r'[#\\s]+', ' ', title).strip()}"
            starts.append((i, pid, title))
    out: list[Position] = []
    if starts and starts[0][0] > 1:
        out.append(Position("pre", "前言", 1, starts[0][0] - 1, "preamble"))
    if not starts and text.strip():
        out.append(Position("pre", "前言", 1, len(lines), "preamble"))
    for k, (ln, pid, title) in enumerate(starts):
        end = starts[k + 1][0] - 1 if k + 1 < len(starts) else len(lines)
        out.append(Position(pid, f"§{title}", ln, end, "entry"))
    return out


def scope_items(text: str) -> list[Position]:
    """scope 的覆盖位置：每个顶层列表项（行首 `- `）一个位置，直到下一个顶层列表项或标题。

    现行 scope 的形态是 `- **本篇主线**：`（其下嵌着 `  - ML-n:`）、`- **纳入范围**`、
    `- **排除范围**`、`- **可核对锚点**` 等顶层列表项。位置 id 取自粗体标签：
    `scope#本篇主线`、`scope#排除范围`……首个列表项之前的行是「前言」。
    ML 条目不是覆盖位置，而是可被引用的条目，见 scope_entries()。
    """
    lines = text.split("\n")
    fenced = _fence_lines(lines)
    starts: list[tuple[int, str, str]] = []
    for i, raw in enumerate(lines, 1):
        if i in fenced:
            continue
        if _HEADING.match(raw):
            continue
        m = _TOP_ITEM.match(raw)
        if m:
            label = (m.group(1) or m.group(2) or "").strip()
            starts.append((i, "scope#" + re.sub(r"\s+", " ", label), label))
    out: list[Position] = []
    if not starts:
        if text.strip():
            out.append(Position("pre", "前言", 1, len(lines), "preamble"))
        return out
    if starts[0][0] > 1:
        out.append(Position("pre", "前言", 1, starts[0][0] - 1, "preamble"))
    # 标题行不另开位置，归前一个列表项：否则首个列表项之后的 `## 备注` 会落在所有
    # position 之外，partition_ok 直接失败（独立审查 P1-12）。
    boundaries = sorted({ln for ln, _, _ in starts[1:]})
    for k, (ln, pid, title) in enumerate(starts):
        end = next((b - 1 for b in boundaries if b > ln), len(lines))
        while end > ln and not lines[end - 1].strip():
            end -= 1
        out.append(Position(pid, title[:40], ln, end, "item"))
    return out


def scope_entries(text: str) -> dict[str, Position]:
    """scope 的可引用条目：`- ML-n: …` 列表项，id 为 `scope#ML-n`。跨行直到缩进回到顶层。"""
    lines = text.split("\n")
    out: dict[str, Position] = {}
    cur: str | None = None
    for i, raw in enumerate(lines, 1):
        m = _SCOPE_ITEM.match(raw)
        if m and not raw.startswith(" " * 4):
            cur = f"scope#{m.group(1)}"
            out[cur] = Position(cur, f"{m.group(1)} {m.group(2).strip()[:32]}", i, i, "entry")
            continue
        if cur is None:
            continue
        if not raw.strip():
            continue
        if not raw.startswith((" ", "\t")) or _TOP_ITEM.match(raw):
            cur = None
            continue
        p = out[cur]
        out[cur] = Position(p.id, p.label, p.start, i, "entry")
    return out


def outline_entries(text: str, level: int = 3) -> dict[str, Position]:
    """大纲的可引用条目：编号节 `### N.M`，id 为 `§N.M`。"""
    return {p.id: p for p in markdown_sections(text, level) if p.id != "pre"}


# ---------------------------------------------------------------------------
# 引用：verdict 行里对上游条目的引用，归一成规范 id
# ---------------------------------------------------------------------------
_CITE_FACT = re.compile(r"(?:\bfact\s*#?\s*-?(\d+)\b|\bF-?(\d+)\b)")
_CITE_SCOPE = re.compile(r"\b(?:[Ss]cope\s*#?\s*)?(ML-\d+)\b")
_CITE_SECTION = re.compile(r"§\s*([\d.]+|[^\s—;,，、|)]+)")


def normalize_citations(fragment: str) -> tuple[set[str], set[str], set[str]]:
    """从一行文本里提取引用，返回 (fact 条目, scope 条目, 节)。

    `F1`、`F-1`、`fact F1`、`fact#F1` 都归一为 `fact#F1`；`ML-1` 归一为 `scope#ML-1`；
    `§1.1` 原样。单独的 F 只认大写，`fact` 一词不区分大小写，避免从普通词里误取。
    """
    facts = {f"fact#F{a or b}" for a, b in _CITE_FACT.findall(fragment)}
    scopes = {f"scope#{m}" for m in _CITE_SCOPE.findall(fragment)}
    sections = {"§" + m for m in _CITE_SECTION.findall(fragment)}
    return facts, scopes, sections


def partition_ok(text: str, positions: list[Position]) -> bool:
    """校验不重不漏：所有非空行恰好被一个位置覆盖（允许空行落在缝上）。"""
    lines = text.split("\n")
    seen: dict[int, int] = {}
    for p in positions:
        for n in range(p.start, p.end + 1):
            seen[n] = seen.get(n, 0) + 1
    for n, raw in enumerate(lines, 1):
        if not raw.strip():
            continue
        if seen.get(n, 0) != 1:
            return False
    return True

def doc_chapter_positions(text: str, chapters: tuple[str, ...], level: int = 3) -> list[Position]:
    """正文单元：把 `## N.` 章切成位置。章内按 `### N.M` 再切；章标题本身是一个位置 `§N`。

    只返回 `chapters` 里的章；行号是整篇文档的绝对行号。seam 单元用 level=2，只保留章级位置。
    """
    lines = text.split("\n")
    heads: list[tuple[int, str]] = []
    for i, raw in enumerate(lines, 1):
        m = _HEADING.match(raw)
        if m and len(m.group(1)) == 2:
            mch = re.match(r"^(\d+)\.\s", m.group(2))
            if mch:
                heads.append((i, f"§{mch.group(1)}"))
    out: list[Position] = []
    for ch in chapters:
        ch = str(ch).rstrip(".")
        start = next((ln for ln, hid in heads if hid == f"§{ch}"), None)
        if start is None:
            continue
        end = next((ln - 1 for ln, _ in heads if ln > start), len(lines))
        slice_text = "\n".join(lines[start - 1:end])
        first = True
        for p in markdown_sections(slice_text, level):
            if first and p.start == 1:
                pid = f"§{ch}"
                first = False
            else:
                pid = p.id
            if level == 2 and pid != f"§{ch}":
                continue
            out.append(Position(pid, p.label, p.start + start - 1, p.end + start - 1, p.kind))
    return out


def doc_entries(text: str, chapters: tuple[str, ...] = ()) -> dict[str, Position]:
    """正文/代码/seam 单元的可引用条目：章级 `§N` + 节级 `§N.M`（同名取节级）。

    给了 `chapters` 时只保留这些章（单元只审切片，条目也应是切片内的）。
    """
    want = {str(c).rstrip(".") for c in chapters}
    def _ok(pid: str) -> bool:
        if not want:
            return pid != "pre"
        m = re.match(r"^§(\d+)", pid)
        return bool(m and m.group(1) in want)
    out: dict[str, Position] = {}
    for p in markdown_sections(text, 2):
        if _ok(p.id):
            out[p.id] = p
    for p in markdown_sections(text, 3):
        if _ok(p.id):
            out[p.id] = p
    return out
