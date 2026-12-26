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
    start: int       # 起始行（1 起；带 path 时为该文件内的行号）
    end: int         # 结束行（含）
    kind: str        # section / preamble / entry / item / block / para / table_row / code_block / fn / const / asm
    path: str = ""   # 细粒度代码位置所在的仓库相对文件路径（markdown 位置为空）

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


# ---------------------------------------------------------------------------
# 细粒度位置派生（§15.4）：文档按段落/表格行/代码块，代码按函数/常量/类型/汇编块
# ---------------------------------------------------------------------------

def _is_blank(raw: str) -> bool:
    return not raw.strip()


def _split_section_blocks(lines: list[str], start: int, end: int,
                          prefix: str, base_label: str, fenced: set[int],
                          out: list[Position]) -> None:
    """把 [start, end]（1 起绝对行号，含首尾）切成段落/表格行/代码块位置。

    标题行并入其后的第一个内容块（避免产生只有一行标题的空洞位置）；空白行并入块首。
    块 id 取 `prefix¶k`（段落块），`prefix¶t{k}`（表格行/表头块），`prefix¶c{k}`（围栏代码块）。
    """
    i = start
    seq = 0
    last_end = start - 1
    pending_head: int | None = None

    def _bstart(cur_i: int) -> int:
        nonlocal pending_head
        base = last_end + 1
        if pending_head is not None:
            s = pending_head
        elif base < cur_i and _only_blank_between(lines, base, cur_i - 1):
            s = base
        else:
            s = cur_i
        pending_head = None
        return s

    while i <= end:
        if i not in fenced and _HEADING.match(lines[i - 1]):
            if pending_head is None:
                pending_head = i
            i += 1
            continue
        if i in fenced:
            j = i
            while j + 1 <= end and (j + 1) in fenced:
                j += 1
            seq += 1
            pid = f"{prefix}¶c{seq}" if prefix else f"pre¶c{seq}"
            out.append(Position(pid, f"{base_label} [代码块{seq}]", _bstart(i), j, "code_block"))
            last_end = j
            i = j + 1
            continue
        raw = lines[i - 1]
        if _is_blank(raw):
            i += 1
            continue
        if raw.lstrip().startswith("|"):
            bstart = _bstart(i)
            sep_like = bool(re.match(r"^\s*\|?[\s:|-]+\|?\s*$", raw)) and "|" in raw
            if sep_like and out and out[-1].kind == "table_row":
                prev = out[-1]
                out[-1] = Position(prev.id, prev.label, prev.start, i, prev.kind)
                last_end = i
                i += 1
                continue
            seq += 1
            pid = f"{prefix}¶t{seq}" if prefix else f"pre¶t{seq}"
            out.append(Position(pid, f"{base_label} [表行{seq}] {raw.strip()[:36]}",
                                bstart, i, "table_row"))
            last_end = i
            i += 1
            continue
        j = i
        while (j + 1 <= end
               and not _is_blank(lines[j])
               and not lines[j].lstrip().startswith("|")
               and (j + 1) not in fenced
               and not _HEADING.match(lines[j])):
            j += 1
        seq += 1
        pid = f"{prefix}¶{seq}" if prefix else f"pre¶{seq}"
        out.append(Position(pid, f"{base_label} {raw.strip()[:40]}", _bstart(i), j, "para"))
        last_end = j
        i = j + 1
    # 末尾只剩标题行（空节）：标题行独立成块，保证 partition_ok
    if pending_head is not None:
        nb = [k for k in range(pending_head, end + 1) if lines[k - 1].strip()]
        if nb:
            seq += 1
            pid = f"{prefix}¶{seq}" if prefix else f"pre¶{seq}"
            out.append(Position(pid, f"{base_label} {lines[nb[0] - 1].strip()[:36]}",
                                nb[0], nb[-1], "heading"))


def _only_blank_between(lines: list[str], a: int, b: int) -> bool:
    return all(_is_blank(lines[k - 1]) for k in range(a, b + 1))


def markdown_fine_positions(text: str, level: int = 3,
                            chapters: tuple[str, ...] = ()) -> list[Position]:
    """markdown 细粒度位置：每个标题位置切分为段落/表格行/代码块。

    ID 形如 `§1.1¶1`、`§1.1¶t2`、`§1.1¶c3`；非编号标题前缀 `§标题¶k`。
    首个标题之前的非空内容归入 `pre¶…`。给 `chapters` 时只保留指定章（沿用章编号规则）。
    """
    lines = text.split("\n")
    fenced = _fence_lines(lines)
    heads: list[tuple[int, int, str, str]] = []  # (ln, lvl, id, title)
    for i, raw in enumerate(lines, 1):
        if i in fenced:
            continue
        m = _HEADING.match(raw)
        if m and len(m.group(1)) <= level:
            heads.append((i, len(m.group(1)), _heading_id(m.group(2)), m.group(2).strip()))
    def _clean_prefix(pid: str) -> str:
        pid = pid.split(" — ", 1)[0].strip()
        return re.sub(r"\s+", " ", pid)

    want = {str(c).rstrip(".") for c in chapters}
    if want and chapters:
        # 与 doc_chapter_positions 一致：只保留 `## N.` 指定章；章首 H2 前缀用 `§N`
        h2s = [(i, title, _heading_id(title)) for i, lv, _pid, title in heads
               if lv == 2 and re.match(r"^(\d+)\.\s", title)]
        chap_bounds: list[tuple[int, int, str]] = []
        for idx, (ln, title, _hid) in enumerate(h2s):
            mch = re.match(r"^(\d+)\.", title)
            if mch and mch.group(1) in want:
                end_ln = (h2s[idx + 1][0] - 1) if idx + 1 < len(h2s) else len(lines)
                chap_bounds.append((ln, end_ln, mch.group(1)))
        heads = [(ln, lv, pid, title) for ln, lv, pid, title in heads
                 if any(s <= ln <= e for s, e, _ in chap_bounds)]
        out: list[Position] = []
        for cidx, (s, e, cnum) in enumerate(chap_bounds):
            # 章内 ≤level 标题
            sub = [(ln, lv, pid, title) for ln, lv, pid, title in heads if s <= ln <= e]
            if not sub:
                _split_section_blocks(lines, s, e, f"§{cnum}", f"§{cnum} ", fenced, out)
                continue
            for k, (ln, _lv, pid, title) in enumerate(sub):
                pid = f"§{cnum}" if k == 0 and ln == s and _lv == 2 else pid
                end_ln = (sub[k + 1][0] - 1) if k + 1 < len(sub) else e
                label = f"§{title}"
                _split_section_blocks(lines, ln, end_ln, pid, label, fenced, out)
        return out

    out = []
    if not heads:
        if text.strip():
            _split_section_blocks(lines, 1, len(lines), "", "前言 ", fenced, out)
        return out
    if heads[0][0] > 1:
        _split_section_blocks(lines, 1, heads[0][0] - 1, "", "前言 ", fenced, out)
    for k, (ln, _lv, pid, title) in enumerate(heads):
        end_ln = (heads[k + 1][0] - 1) if k + 1 < len(heads) else len(lines)
        _split_section_blocks(lines, ln, end_ln, pid, f"§{title}", fenced, out)
    # 保证 id 唯一：同名标题出现多次时后一个加序号后缀（稳定、确定性）
    seen: dict[str, int] = {}
    uniq: list[Position] = []
    for p in out:
        seen[p.id] = seen.get(p.id, 0) + 1
        pid = p.id if seen[p.id] == 1 else f"{p.id}.{seen[p.id]}"
        uniq.append(Position(pid, p.label, p.start, p.end, p.kind))
    return uniq


# Rust 条目识别（行首缩进 ≤ 12，排除注释/宏参数里的闭括号后匹配）
_RS_FN = re.compile(r"^\s*(?:pub(?:\([^)]*\))?\s+|unsafe\s+|extern(?:\s+\"[^\"]*\")?\s+|async\s+)*fn\s+([A-Za-z_][A-Za-z0-9_]*)")
_RS_CONST = re.compile(r"^\s*(?:pub(?:\([^)]*\))?\s+)?const\s+([A-Za-z_][A-Za-z0-9_]*)")
_RS_ANON_CONST = re.compile(r"^\s*(?:pub(?:\([^)]*\))?\s+)?const\s+_\s*:")
_RS_STATIC = re.compile(r"^\s*(?:pub(?:\([^)]*\))?\s+)?static\s+(?:mut\s+)?([A-Za-z_][A-Za-z0-9_]*)")
_RS_TYPE = re.compile(r"^\s*(?:pub(?:\([^)]*\))?\s+)?type\s+([A-Za-z_][A-Za-z0-9_]*)")
_RS_CONTAINER = re.compile(
    r"^\s*(?:pub(?:\([^)]*\))?\s+)?"
    r"(struct|enum|trait|mod)\s+([A-Za-z_][A-Za-z0-9_]*)")
_RS_IMPL = re.compile(r"^\s*impl(?:\s*<[^\n{]*>)?\s+([^\s{]+)(?:\s+for\s+([^\s{]+))?")
_ASM_LABEL = re.compile(r"^\s*([A-Za-z_.$][A-Za-z0-9_.$]*)\s*:\s*(?:#.*)?$")


def _mask_rust_code(text: str) -> list[str]:
    """屏蔽 // 注释、/* */ 注释、普通/raw/byte 字符串内容，保留换行、括号与标识符结构。"""
    lines = text.split("\n")
    out: list[str] = []
    block_depth = 0
    raw_hashes: int | None = None
    in_str = False
    for ln in lines:
        i = 0
        n = len(ln)
        buf: list[str] = []
        while i < n:
            if raw_hashes is not None:
                end_pat = '"' + "#" * raw_hashes
                pos = ln.find(end_pat, i)
                if pos < 0:
                    i = n
                else:
                    raw_hashes = None
                    i = pos + len(end_pat)
                continue
            if in_str:
                if ln[i] == "\\" and i + 1 < n:
                    i += 2
                    continue
                if ln[i] == '"':
                    in_str = False
                i += 1
                continue
            if block_depth > 0:
                if ln.startswith("/*", i):
                    block_depth += 1
                    i += 2
                elif ln.startswith("*/", i):
                    block_depth -= 1
                    i += 2
                else:
                    i += 1
                continue
            if ln.startswith("//", i):
                break
            if ln.startswith("/*", i):
                block_depth += 1
                i += 2
                continue
            if ln[i] == 'r':
                m = re.match(r'r(#+)"', ln[i:])
                if m:
                    raw_hashes = len(m.group(1))
                    i += m.end()
                    continue
                if i + 1 < n and ln[i + 1] == '"':
                    in_str = True
                    i += 2
                    continue
            if ln[i] == '"':
                in_str = True
                i += 1
                continue
            buf.append(ln[i])
            i += 1
        out.append("".join(buf))
    return out


def _strip_attr_start(lines: list[str], idx: int, lo: int) -> int:
    a = idx
    while a - 1 >= lo:
        t = lines[a - 1].strip()
        if t.startswith(("#[", "///")):
            a -= 1
            continue
        break
    return a


def _item_end(clines: list[str], i: int, hi: int, has_brace: bool) -> int:
    if not has_brace:
        j = i
        while j < hi:
            if ";" in clines[j]:
                return j + 1
            if "{" in clines[j]:
                break
            j += 1
    depth = 0
    seen_open = False
    j = i
    while j < hi:
        s = clines[j]
        depth += s.count("{")
        depth -= s.count("}")
        if "{" in s:
            seen_open = True
        if seen_open and depth <= 0:
            return j + 1
        if not seen_open and ";" in s:
            return j + 1
        j += 1
    return max(i + 1, min(j, hi))


def rust_code_positions(rel_path: str, text: str) -> list[Position]:
    """把一个 .rs 文件切成函数/方法、常量/静态、类型/结构体、汇编块位置（§15.4）。

    标识：`path#name`（顶层 fn/const/static/type/struct/enum），`path#Type::method`
    （impl/trait 内方法，`ImplTrait_for_Type` 或类型名），`path#mod::name`（inline mod 内项），
    `path#asm:<label>`（global_asm! 内的标签段）。其余非空行由 `#block:N` 补齐，
    满足 `positions.partition_ok`。
    """
    lines = text.split("\n")
    clines = _mask_rust_code(text)
    n = len(lines)
    spans: list[tuple[int, int, str, str, str]] = []
    seq_counts: dict[str, int] = {}

    def _uniq(base: str) -> str:
        seq_counts[base] = seq_counts.get(base, 0) + 1
        return base if seq_counts[base] == 1 else f"{base}__{seq_counts[base]}"

    def _scan(lo: int, hi: int, prefix: str) -> None:
        i = lo
        while i < hi:
            s = clines[i]
            st = s.strip()
            if not st or st.startswith("#["):
                i += 1
                continue
            if re.search(r"\bglobal_asm\s*!\s*\(", clines[i]):
                # 找 raw string 结束行 `"#...);`
                j = i
                while j < hi and not re.search(r'"#*\s*,?\s*\)\s*;?\s*$', lines[j]):
                    j += 1
                end = min(j + 1, hi)
                labels: list[tuple[int, str]] = []
                for k in range(i, end):
                    lm = _ASM_LABEL.match(lines[k])
                    if lm:
                        labels.append((k, lm.group(1)))
                if labels:
                    for li, (ln_k, lab) in enumerate(labels):
                        s0 = ln_k if li > 0 else i
                        e0 = labels[li + 1][0] if li + 1 < len(labels) else end
                        if li > 0:
                            # 多个 label 时，上一个 label 的末尾边界落到下一 label 前；非空行均在某一 label 段内
                            pass
                        spans.append((_strip_attr_start(lines, ln_k, i) if li == 0 else s0,
                                      e0, _uniq(f"{rel_path}#asm:{lab}"), f"{lab}（汇编段）", "asm"))
                else:
                    spans.append((i, end, _uniq(f"{rel_path}#asm:1"), "汇编块", "asm"))
                i = end
                continue

            m_fn = _RS_FN.match(s)
            m_c = _RS_CONST.match(s)
            m_st = _RS_STATIC.match(s)
            m_ty = _RS_TYPE.match(s)
            m_ct = _RS_CONTAINER.match(s)
            m_im = _RS_IMPL.match(s) if st.startswith("impl") else None
            m_anon = _RS_ANON_CONST.match(s)

            if m_im and ("{" in "".join(clines[i:i + 6])):
                end = _item_end(clines, i, hi, True)
                trait_t, type_t = m_im.group(1), m_im.group(2)
                owner = f"{trait_t}_{type_t}" if type_t else trait_t
                owner_clean = owner.replace("<", "").replace(">", "").replace("::", "_")
                _scan(i + 1, max(i + 1, end - 1), f"{prefix}{owner_clean}::")
                i = end
                continue
            if m_ct:
                ckind, cname = m_ct.group(1), m_ct.group(2)
                rest = "".join(clines[i:min(hi, i + 8)])
                has_b = "{" in rest and ";" not in rest.split("{", 1)[0]
                end = _item_end(clines, i, hi, has_b)
                if ckind == "mod" and has_b:
                    _scan(i + 1, max(i + 1, end - 1), f"{prefix}{cname}::")
                else:
                    a = _strip_attr_start(lines, i, lo)
                    spans.append((a, end, _uniq(f"{rel_path}#{prefix}{cname}"),
                                 f"{ckind} {prefix}{cname}", "type"))
                i = end
                continue
            if m_fn:
                end = _item_end(clines, i, hi, True)
                a = _strip_attr_start(lines, i, lo)
                name = f"{prefix}{m_fn.group(1)}"
                spans.append((a, end, _uniq(f"{rel_path}#{name}"), f"fn {name}", "fn"))
                i = end
                continue
            for m_x, kname in ((m_c, "const"), (m_st, "static"), (m_ty, "type")):
                if m_x:
                    end = _item_end(clines, i, hi, False)
                    a = _strip_attr_start(lines, i, lo)
                    if m_x is m_c and m_x.group(1) == "_":
                        name = f"{prefix}const_{i + 1}"
                    else:
                        name = f"{prefix}{m_x.group(1)}"
                    spans.append((a, end, _uniq(f"{rel_path}#{name}"), f"{kname} {name}", kname))
                    i = end
                    break
            else:
                if m_anon:
                    end = _item_end(clines, i, hi, False)
                    a = _strip_attr_start(lines, i, lo)
                    spans.append((a, end, _uniq(f"{rel_path}#const_{a + 1}"),
                                 lines[a].strip()[:40], "const"))
                    i = end
                    continue
                i += 1
                continue

    _scan(0, n, "")

    # 排序去重叠并补齐未覆盖的非空行为 block 位置
    spans.sort(key=lambda x: (x[0], -(x[1] - x[0])))
    clean_spans: list[tuple[int, int, str, str, str]] = []
    covered_end = 0
    for s0, e0, pid, label, kind in spans:
        s0c = max(s0, covered_end)
        if e0 <= s0c:
            continue
        clean_spans.append((s0c, e0, pid, label, kind))
        covered_end = e0

    raw_ps = [Position(pid, f"{label}（{rel_path}:{s0 + 1}-{e0}）", s0 + 1, e0, kind, rel_path)
              for s0, e0, pid, label, kind in clean_spans]
    out: list[Position] = []
    cur = 1
    bseq = 0
    for p in sorted(raw_ps, key=lambda x: x.start):
        if p.start > cur:
            nb = [k for k in range(cur, p.start) if lines[k - 1].strip()]
            if nb:
                bseq += 1
                out.append(Position(f"{rel_path}#block:{bseq}",
                                    f"{rel_path} [片段{bseq}] {lines[nb[0] - 1].strip()[:32]}",
                                    nb[0], nb[-1], "block", rel_path))
        out.append(p)
        cur = max(cur, p.end + 1)
    if cur <= n:
        nb = [k for k in range(cur, n + 1) if lines[k - 1].strip()]
        if nb:
            bseq += 1
            out.append(Position(f"{rel_path}#block:{bseq}",
                                f"{rel_path} [尾部] {lines[nb[0] - 1].strip()[:32]}",
                                nb[0], nb[-1], "block", rel_path))
    return out



_OK_RANGE_SEP = re.compile(r"\.\.|~|…")


def _resolve_range_end(a: str, b: str, own_ids: list[str]) -> tuple[int, int] | None:
    """解析区间 `A..B` 的两个端点在 own_ids 中的下标；B 支持 ¶k / 短编号 / 同文件符号。"""
    idx = {pid: i for i, pid in enumerate(own_ids)}
    if a not in idx:
        return None
    b_cands = [b]
    if b and b[0] != "¶" and not b.startswith("§") and "#" not in b:
        b_cands.append("¶" + b)
    if "¶" in a:
        sec = a.rsplit("¶", 1)[0] + "¶"
        if b[0] != "¶":
            b_cands.append(sec + b)
        else:
            b_cands.append(sec + b[1:])
    if "#" in a and "#" not in b:
        path_part = a.split("#", 1)[0] + "#"
        b_cands.append(path_part + b)
    end_pid = next((c for c in b_cands if c in idx), None)
    if end_pid is None:
        return None
    i0, i1 = idx[a], idx[end_pid]
    return (i0, i1) if i0 <= i1 else None


def expand_ok_locations(loc: str, own_ids: list[str]) -> list[str] | None:
    """细粒度模式下把 OK 的位置写法展开为已知位置 id 列表；无法完整解析返回 None。

    支持：
      - 单个位置 id：`§1.1¶2`、`os/kernel/src/lib.rs#arch_boot`
      - 区间：`§1.1¶1..§1.1¶5`、`§1.1¶1..5`、`§1.1¶1..¶5`、`A~B`、`A…B`
      - 开放尾区间：`§1.1¶2..`（同小节剩余位置）或 `path#fn_a..`（同文件剩余位置）
      - 逗号/顿号并列：`- §1.1¶1, §1.1¶3..5 OK — …`
    仅限 OK 行调用（OPEN/RESOLVED 仍严格要求单个位置）。
    """
    s = (loc or "").strip()
    if not s:
        return None
    own_set = set(own_ids)
    if s in own_set:
        return [s]
    # 先按分隔符拆并列项（注意不把「 — 」或正文说明拆进来；调用方传入的是 OK 的位置字段）
    parts = [p.strip() for p in re.split(r"[,，、;；]+", s) if p.strip()]
    if not parts:
        return None
    out: list[str] = []
    seen: set[str] = set()
    for part in parts:
        if part in own_set:
            if part not in seen:
                seen.add(part)
                out.append(part)
            continue
        m = _OK_RANGE_SEP.search(part)
        if not m:
            return None
        a = part[:m.start()].strip()
        b = part[m.end():].strip()
        expanded: list[str] = []
        if not b:
            # 开放尾：同 ¶ 前缀或同 # 文件前缀、在 A 之后的所有位置
            pref = (a.rsplit("¶", 1)[0] + "¶") if "¶" in a else (a.split("#", 1)[0] + "#")
            if a not in own_set:
                return None
            ia = own_ids.index(a)
            expanded = [x for x in own_ids[ia:] if x.startswith(pref)]
            if not expanded:
                return None
        else:
            r = _resolve_range_end(a, b, own_ids)
            if r is None:
                return None
            i0, i1 = r
            expanded = own_ids[i0:i1 + 1]
        for x in expanded:
            if x not in seen:
                seen.add(x)
                out.append(x)
    return out if out else None
