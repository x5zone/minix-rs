"""artifact — 一个单元在某个提交下的被审内容：文本、位置、条目、内容指纹。

「单元内容」指评审者实际读的那一部分：doc/seam 单元是它那几章的切片，code 单元是设计
文档加 os/ 树，其余是产物文件本身。内容指纹只随这些内容变化，别处怎么改都不影响。
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field

from . import positions, table
from .gitview import GitView, norm_ws


@dataclass
class Artifact:
    unit_key: str
    kind: str
    text: str
    lines: list[str]
    positions: list[positions.Position]
    entries: dict[str, positions.Position]
    granularity: str = "coarse"
    file_lines: dict[str, list[str]] = field(default_factory=dict)

    @property
    def ids(self) -> list[str]:
        return [p.id for p in self.positions]

    def position(self, pid: str) -> positions.Position | None:
        return next((p for p in self.positions if p.id == pid), None)


def chapter_slice(unit: table.Unit, text: str) -> str:
    """doc/seam 单元的章切片；带文档 H1 标题，供 doc 类工具解析。"""
    lines = text.split("\n")
    heads: list[tuple[int, str]] = []
    for i, raw in enumerate(lines, 1):
        m = re.match(r"^##\s+(\d+)\.\s", raw)
        if m:
            heads.append((i, m.group(1)))
    want = {str(c).rstrip(".") for c in unit.chapters}
    picked = [(i, n) for i, n in heads if n in want]
    if not picked:
        return ""
    start = picked[0][0]
    after = [i for i, _ in heads if i > picked[-1][0]]
    end = (after[0] - 1) if after else len(lines)
    title = lines[0] if lines and lines[0].startswith("# ") and not lines[0].startswith("## ") else ""
    return ("\n".join(([title] if title else []) + lines[start - 1:end]).rstrip() + "\n")


def split_positions(text: str, unit: table.Unit) -> list[positions.Position]:
    if unit.kind == "scope":
        return positions.scope_items(text)
    if unit.kind == "fact":
        return positions.fact_entries(text)
    if unit.kind == "doc":
        return positions.doc_chapter_positions(text, unit.chapters, 3)
    if unit.kind == "seam":
        return positions.doc_chapter_positions(text, unit.chapters, 2)
    return positions.markdown_sections(text, 3)


def own_entries(text: str, unit: table.Unit) -> dict[str, positions.Position]:
    if unit.kind == "scope":
        return positions.scope_entries(text)
    if unit.kind == "fact":
        return {p.id: p for p in positions.fact_entries(text) if p.kind == "entry"}
    if unit.kind in ("doc", "seam"):
        return positions.doc_entries(text, unit.chapters)
    if unit.kind == "design":
        return positions.doc_entries(text)
    return positions.outline_entries(text)


def fine_split_positions(text: str, unit: table.Unit,
                         code_files: dict[str, str] | None = None
                         ) -> tuple[list[positions.Position], dict[str, list[str]]]:
    """细粒度被审位置（§15.4）。返回 (positions, code_file_lines)。"""
    file_lines: dict[str, list[str]] = {}
    if unit.kind == "design" and code_files:
        # code 单元：被审位置 = 代码集 .rs 文件的函数/方法/常量/类型/汇编块 + 设计文档段落块
        cps: list[positions.Position] = []
        for rel in sorted(code_files):
            src = code_files[rel]
            file_lines[rel] = src.split("\n")
            cps.extend(positions.rust_code_positions(rel, src))
        doc_ps = positions.markdown_fine_positions(text, 3, ())
        # 设计文档段落带 path=unit.path，行号统一按文档行号，避免与代码行号混淆
        doc_ps = [positions.Position(p.id, p.label, p.start, p.end, p.kind, unit.path)
                  for p in doc_ps]
        return cps + doc_ps, file_lines
    if unit.kind in ("doc", "seam"):
        level = 2 if unit.kind == "seam" else 3
        return positions.markdown_fine_positions(text, level, unit.chapters), file_lines
    if unit.kind == "fact":
        # fact 保持条目级（fact#F1…），其余前缀/附注按粗粒度保持兼容
        return positions.fact_entries(text), file_lines
    if unit.kind == "scope":
        return positions.scope_items(text), file_lines
    return positions.markdown_fine_positions(text, 3, ()), file_lines


def from_text(unit: table.Unit, text: str, granularity: str = "coarse",
              code_files: dict[str, str] | None = None) -> Artifact:
    gran = "fine" if granularity == "fine" else "coarse"
    if gran == "coarse":
        return Artifact(unit.key, unit.kind, text, text.split("\n"),
                        split_positions(text, unit), own_entries(text, unit),
                        granularity=gran)
    ps, file_lines = fine_split_positions(text, unit, code_files)
    # file_lines 也登记主文档行，统一按 Position.path 取行
    fl = {unit.path: text.split("\n"), **file_lines}
    entries = own_entries(text, unit)
    # 细位置也加入可引用条目（上游引用细位置时按 `path#fn` / `§1.1¶2` 原样引用）
    for p in ps:
        entries.setdefault(p.id, p)
    return Artifact(unit.key, unit.kind, text, text.split("\n"),
                    ps, entries, granularity=gran, file_lines=fl)


def at(gv: GitView, doc: str, unit: table.Unit, rev: str,
       granularity: str = "coarse") -> Artifact | None:
    """某提交下的被审内容；文件不存在返回 None。"""
    rev = gv._sha(rev)
    gran = "fine" if granularity == "fine" else "coarse"
    cache = getattr(gv, "_artifact_cache", None)
    if cache is None:
        cache = {}
        gv._artifact_cache = cache                  # type: ignore[attr-defined]
    key = (doc, unit.key, unit.path, unit.kind, unit.chapters, rev, gran)
    if key in cache:
        return cache[key]
    text = gv.show(rev, unit.path)
    code_files: dict[str, str] | None = None
    if text is not None and gran == "fine" and unit.kind == "design":
        from . import codeset
        code_files = {}
        for rel in codeset.ce_files(gv, doc, unit, rev):
            src = gv.show(rev, rel)
            if src is not None:
                code_files[rel] = src
    art = None if text is None else from_text(unit, text, gran, code_files)
    cache[key] = art
    return art


def content_sig(gv: GitView, unit: table.Unit, rev: str) -> str:
    """单元内容指纹：doc/seam 用章切片，design 用设计文档 + os/ 树，其余用整个文件。"""
    rev = gv._sha(rev)
    cache = getattr(gv, "_sig_cache", None)
    if cache is None:
        cache = {}
        gv._sig_cache = cache                      # type: ignore[attr-defined]
    key = (unit.key, unit.path, rev)
    if key in cache:
        return cache[key]
    sig = _content_sig(gv, unit, rev)
    cache[key] = sig
    return sig


def _content_sig(gv: GitView, unit: table.Unit, rev: str) -> str:
    text = gv.show(rev, unit.path)
    if text is None:
        return ""
    if unit.kind in ("doc", "seam") and unit.chapters:
        return hashlib.sha256(chapter_slice(unit, text).encode("utf-8")).hexdigest()
    if unit.kind == "design":
        try:
            tree = gv.tree_id(rev, "os")
        except Exception:
            tree = ""
        return hashlib.sha256((text + "\0" + tree).encode("utf-8")).hexdigest()
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class Resolver:
    """把评审者写的位置归一成真实位置；本单元优先，其次上游单元。"""

    def __init__(self, gv: GitView, doc: str, unit: table.Unit, rev: str,
                 units: dict[str, table.Unit], granularity: str = "coarse"):
        self.gv, self.doc, self.unit, self.rev, self.units = gv, doc, unit, rev, units
        self.granularity = "fine" if granularity == "fine" else "coarse"
        self.own = at(gv, doc, unit, rev, self.granularity)
        self.up: dict[str, Artifact | None] = {
            k: at(gv, doc, units[k], rev) for k in unit.inputs if k in units}
        self._cands_cache: list[tuple[str, Artifact, str]] | None = None
        self._by_unit_cache: dict[str | None, tuple[list[tuple[str, Artifact, str]], list[str], set[str], dict[str, positions.Position]]] = {}

    def candidates(self) -> list[tuple[str, Artifact, str]]:
        """(归属单元 key, artifact, 位置 id)。"""
        cached = getattr(self, "_cands_cache", None)
        if cached is None:
            out: list[tuple[str, Artifact, str]] = []
            seen: set[tuple[str, str]] = set()
            if self.own:
                for p in self.own.positions:
                    if (self.unit.key, p.id) not in seen:
                        seen.add((self.unit.key, p.id))
                        out.append((self.unit.key, self.own, p.id))
                for eid in self.own.entries:
                    if (self.unit.key, eid) not in seen:
                        seen.add((self.unit.key, eid))
                        out.append((self.unit.key, self.own, eid))
            for ik, art in self.up.items():
                if art is None:
                    continue
                for p in art.positions:
                    if (ik, p.id) not in seen:
                        seen.add((ik, p.id))
                        out.append((ik, art, p.id))
                for eid in art.entries:
                    if (ik, eid) not in seen:
                        seen.add((ik, eid))
                        out.append((ik, art, eid))
            self._cands_cache = out
            cached = out
        return cached

    def _scoped(self, pref_unit: str | None):
        by_unit = getattr(self, "_by_unit_cache", None)
        if by_unit is None:
            by_unit = {}
            self._by_unit_cache = by_unit
        if pref_unit not in by_unit:
            known_all = self.candidates()
            known = [x for x in known_all if pref_unit is None or x[0] == pref_unit]
            ids = sorted({pid for _, _, pid in known}, key=len, reverse=True)
            id_set = set(ids)
            pos_map: dict[str, positions.Position] = {}
            for _uk, art, pid in known:
                if pid not in pos_map:
                    pos = next((p for p in art.positions if p.id == pid), None) \
                        or art.entries.get(pid)
                    if pos is not None:
                        pos_map[pid] = pos
            self._by_unit_cache[pref_unit] = (known, ids, id_set, pos_map)
        return self._by_unit_cache[pref_unit]

    def resolve(self, location: str) -> tuple[str, Artifact, positions.Position] | None:
        """返回 (归属单元 key, artifact, position)。容错规则沿用旧引擎。"""
        cands: list[str] = [location]
        stripped = location.strip().strip("`'\"“”")
        if stripped != location:
            cands.append(stripped)
        squeezed = re.sub(r"\s+", " ", stripped)
        if squeezed not in cands:
            cands.append(squeezed)
        # 评审者常把引用写成句子片段：尾部带句点、破折号或逗号
        # （`§Ch1.`、`§Ch3. 决策清单 —`、`§1.2,`）。剥掉这些标点再解析。
        trimmed = re.sub(r"[\s.,，。;；:：—–\-]+$", "", squeezed)
        if trimmed and trimmed != squeezed and trimmed not in cands:
            cands.append(trimmed)
        m = re.match(r"^(§\d+(?:\.\d+)*)\s+\S", squeezed)
        if m and m.group(1) not in cands:
            cands.append(m.group(1))
        mc = re.match(r"^[Cc]h(\d+(?:\.\d+)*)\.?\s*$", squeezed)
        if mc and f"§{mc.group(1)}" not in cands:
            cands.append(f"§{mc.group(1)}")
        # 带单元前缀的位置（`outline:§1.1`）只在该单元里解析：body 与 outline 共用 §1.1
        # 时不能把上游问题记到本地位置上（第 1 轮对抗评审 A7）。
        all_units = getattr(self, "_all_units", None)
        if all_units is None:
            all_units = {uk for uk, _, _ in self.candidates()}
            self._all_units = all_units
        pref_unit = None
        munit = re.match(r"^([A-Za-z0-9_-]+):(\S.*)$", squeezed)
        if munit and munit.group(1) in all_units:
            pref_unit = munit.group(1)
        known, ids, _id_set, pos_map = self._scoped(pref_unit)
        for kid in ids:
            if (squeezed.startswith(kid) and kid not in cands
                    and (len(squeezed) == len(kid) or not re.match(r"[\w#§.-]", squeezed[len(kid)]))):
                cands.append(kid)
                break
        pref = {k for k in ids if k.startswith(squeezed + " — ")}
        if len(pref) == 1:
            only = pref.pop()
            if only not in cands:
                cands.append(only)
        # 位置 id 带长括注时（`fact#非主线（不在本篇展开）`），评审者会自然缩写掉括注
        # （`fact#非主线`）。只有唯一前缀时按它解析：多个位置同前缀仍然拒收，
        # 不能把 A 位置的问题记到 B 上。
        if "#" in squeezed:
            same_prefix = {pid for pid in ids if pid.startswith(squeezed)}
            if len(same_prefix) == 1:
                only2 = same_prefix.pop()
                if only2 not in cands:
                    cands.append(only2)
        # 只写章号的引用（`§Ch1`、`§1.2` 被剥成 `§Ch1`）在只有一个同前缀位置时
        # 按该位置解析；同前缀多个仍然拒收，不能猜。
        for probe in (trimmed, squeezed):
            if not probe.startswith("§"):
                continue
            same = {pid for pid in ids
                    if pid.startswith(probe) and pid != probe}
            if len(same) == 1:
                only3 = same.pop()
                if only3 not in cands:
                    cands.append(only3)
        # 评审者常只写 `F2`；归一成 `fact#F2`
        facts, scopes, secs = positions.normalize_citations(squeezed)
        for x in (facts | scopes | secs):
            if x not in cands:
                cands.append(x)
        for c in cands:
            if c in pos_map:
                for uk, art, pid in known:
                    if pid == c:
                        return uk, art, pos_map[c]
        return None


def quote_ok(art: Artifact, pos: positions.Position, quote: str) -> bool:
    """RESOLVED 引文：至少 8 个非空白字符，去空白后在位置文本里恰好出现一次。"""
    q = norm_ws(quote)
    if len(q) < 8:
        return False
    text = norm_ws(position_text(art, pos))
    return text.count(q) == 1


def position_text(art: Artifact, pos: positions.Position) -> str:
    lines = art.file_lines.get(pos.path, art.lines) if pos.path else art.lines
    return pos.text(lines)


_CITE_TAIL_BOUNDARY = re.compile(r"[\w#§]|\.\d|-\w")
# 缩写长标题时，后续正文中允许紧接中文字符（如 `§构件声明：章首段承接` → `…定位`），
# 但仍禁止 ASCII 标识符/编号延续（如 `§1` 不得匹配 `§10` 或 `§1.1`，`fact#F1` 不得匹配 `fact#F10`）。
_CITE_PREFIX_BOUNDARY = re.compile(r"[A-Za-z0-9_#§]|\.\d|-[A-Za-z0-9_]")


def _cite_matches_scope(target: str, ids: list[str], id_set: set[str]) -> bool:
    """在限定单元的已知位置 ID 列表（已按长度降序）中解析一条引用文本。

    匹配顺序：
    1. 精确命中（含去首尾标点后精确命中）；
    2. `positions.normalize_citations` 归一（`F1`→`fact#F1`、`ML-1`→`scope#ML-1`、`Ch1.`→`§1`）；
    3. 已知位置 ID 的最长前缀匹配（允许后随 `：`、`（`、` — `、`。` 等尾部说明，禁止吞并
       `§1.9` / `§10` / `fact#F10` 等标识符延续）；
    4. 已知位置 ID 的唯一合法前缀补全（处理省略长副标题/括注，如
       `outline-ch12:§02-higher-half-kernel` → `§02-higher-half-kernel — Ch1&&Ch2 大纲`；
       多前缀歧义一律拒收）。
    """
    if not target:
        return False
    if target in id_set:
        return True
    trimmed = re.sub(r"[\s.,，。;；:：—–\-]+$", "", target)
    if trimmed and trimmed in id_set:
        return True
    # `§N.M <说明>` / `ChN.` 归一；`§Ch2.四条` 补回点后空格成 `§Ch2. 四条`（不碰 `§1.2`）
    spaced = re.sub(r"^(§(?:Ch\d+|\d+(?:\.\d+)*)\.)(?=[^\s\d])", r"\1 ", target)
    for cand_t in (target, spaced) if spaced != target else (target,):
        trimmed_s = re.sub(r"[\s.,，。;；:：—–\-]+$", "", cand_t)
        if trimmed_s and trimmed_s in id_set:
            return True
        m_sec = re.match(r"^(§\d+(?:\.\d+)*)\s+\S", cand_t)
        if m_sec and m_sec.group(1) in id_set:
            return True
        m_ch = re.match(r"^[Cc]h(\d+(?:\.\d+)*)\.?\s*$", trimmed_s)
        if m_ch and f"§{m_ch.group(1)}" in id_set:
            return True
        # 仅对非 `§` 引用走 fact/scope 归一，避免无锚正则从 `§1.1a` 中截出 `§1.1`
        if not cand_t.startswith("§"):
            for probe in (cand_t, trimmed_s):
                if not probe:
                    continue
                facts, scopes, _secs = positions.normalize_citations(probe)
                for x in facts | scopes:
                    if x in id_set:
                        return True
                    xt = re.sub(r"[\s.,，。;；:：—–\-]+$", "", x)
                    if xt and xt in id_set:
                        return True
        # 最长前缀匹配：忽略尾部说明文字，但拒绝标识符边界延续（如 §1 vs §1.9 / §10）
        for pid in ids:
            if cand_t.startswith(pid):
                tail = cand_t[len(pid):]
                if not _CITE_TAIL_BOUNDARY.match(tail):
                    return True
        # 唯一前缀补全：处理长标题缩写（含截去尾随括注 `（…）` 或省略号 `…` 截断）
        abbrev_probes = [trimmed_s]
        head_paren = re.split(r"[（(]", trimmed_s, maxsplit=1)[0].strip()
        if head_paren and head_paren != trimmed_s:
            abbrev_probes.append(head_paren)
        if "…" in trimmed_s or "..." in trimmed_s:
            head_ellip = re.split(r"…|\.\.\.", trimmed_s, maxsplit=1)[0].strip()
            if head_ellip and head_ellip not in abbrev_probes:
                abbrev_probes.append(head_ellip)
        for ap in abbrev_probes:
            pref = [pid for pid in ids
                    if pid.startswith(ap)
                    and not _CITE_PREFIX_BOUNDARY.match(pid[len(ap):])]
            if len(pref) == 1:
                return True
    return False


def resolve_cite(res: Resolver, cite: str) -> bool:
    """一个「依据」引用能不能落到真实条目上（本单元或上游的位置/条目）。

    只在验收期调用，不影响历史轮状态重放。对 `<单元>:<引用>` 形式严格限定在该单元的
    已知位置集合内匹配，防止跨单元串台，同时支持尾部说明与唯一长标题缩写。"""
    c = (cite or "").strip().strip("`'\"“”")
    if not c:
        return False
    c = re.sub(r"^(?:对照|参见|参考|见)\s*[:：]?\s*", "", c).strip()
    if not c:
        return False
    squeezed = re.sub(r"\s+", " ", c)
    all_units = getattr(res, "_all_units", None)
    if all_units is None:
        all_units = {uk for uk, _, _ in res.candidates()}
        res._all_units = all_units
    pref_unit = None
    target = squeezed
    munit = re.match(r"^([A-Za-z0-9_-]+):(\S.*)$", squeezed)
    if munit:
        uk = munit.group(1)
        if uk not in all_units:
            return False
        pref_unit = uk
        target = munit.group(2).strip().strip("`'\"“”")
    _known, ids, id_set, _pos_map = res._scoped(pref_unit)
    return _cite_matches_scope(target, ids, id_set)
