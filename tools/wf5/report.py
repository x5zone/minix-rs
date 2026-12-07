"""report — wf5 的评审报告：引擎写的头部、评审者写的正文、唯一的解析器。

与旧引擎的差别只有三处（其余容错规则是实测修出来的，原样保留）：
  · 头部是引擎写的一行 JSON（commit / unit / role / round / dispatch / rules /
    upstream / reads / body_sha）。没有合法头部的文件不是证据，一律忽略。
  · 正文是三节：Findings / Verdicts / Probes。正文最后一行必须是 `SUBAGENT WORK END`：
    它只判断「这份文件是不是终稿」，不承担状态机（引擎仍等进程退出才读）。
  · 没有 RETRACTED。认为一条阻断项不成立，评审者写 OPEN 并说明；结清只能由提出者
    RESOLVED，或作者豁免。

正文格式（评审者写）：

    ## Findings
    - [P1] <位置> — <主张> — <最小修法> — 依据: <上游条目>
    ## Verdicts
    - <位置> OK — <引用的上游条目>
    - <位置> OPEN — F-0123abcd4567
    - <位置> RESOLVED — F-0123abcd4567 — "<修复后原文片段>"
    ## Probes
    - <brief 要求的探针标签>: <至少 8 个非空白字符>

字段之间用「 — 」分隔。解析器拒收还留着尖括号占位符的报告，否则弱评审者照抄示例行，
「主张」两个字就会变成一条阻断级 finding。
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

SEP = " — "
LEVELS = ("P0", "P1", "P2", "P3")
BLOCKING = ("P0", "P1", "P2")
_PLACEHOLDER = re.compile(
    r"<(?:级别|位置|主张|最小修法|上游条目|修复后原文片段|OK\|OPEN|RESOLVED)>")
_PROBE_ITEM = re.compile(r"^[\u4e00-\u9fffA-Za-z][\u4e00-\u9fffA-Za-z0-9_ -]{0,11}[:：](?=\s*\S)")
_UNIT_QUALIFIED = re.compile(
    r"^\[P[0-3]\]\s*(?:outline(?:-ch\d+)?|body-ch\d+|scope|fact|code|ch7|seam)[:：](?=\S)")
_HEADER = re.compile(r"^<!-- wf5 (\{.*\}) -->\s*$", re.M)
_SECTION = re.compile(r"^## (Findings|Verdicts|Probes)\s*$", re.M)
_ITEM = re.compile(r"^\s*[-*]\s+(.*)$")

# 子代理干完活才写的最后一行；只用来判断「这份文件是不是终稿」，不承担状态机。
# 引擎虽然等进程退出才读，但进程可能没写完就退出；没有它整份报告不接受。
END_MARKER = "SUBAGENT WORK END"


def has_end_marker(text: str) -> bool:
    lines = text.rstrip().splitlines()
    return bool(lines) and lines[-1].strip() == END_MARKER


def strip_end_marker(text: str) -> str:
    """去掉最后一行结束标记（它不参与三节解析，但保留在 body 里参与哈希）。"""
    lines = text.rstrip().splitlines()
    if lines and lines[-1].strip() == END_MARKER:
        lines = lines[:-1]
    return "\n".join(lines).rstrip() + ("\n" if lines else "")


@dataclass
class Finding:
    level: str
    location: str
    claim: str
    fix: str
    basis: list[str] = field(default_factory=list)
    check: str = ""

    def render(self) -> str:
        parts = [f"[{self.level}] {self.location}", self.claim, self.fix,
                 "依据: " + ", ".join(self.basis)]
        if self.check:
            parts.append(f"[check: {self.check}]")
        return "- " + SEP.join(parts)


@dataclass
class VerdictLine:
    location: str
    verdict: str                 # OK / OPEN / RESOLVED
    cites: list[str] = field(default_factory=list)
    finding_id: str = ""
    quote: str = ""
    note: str = ""

    def render(self) -> str:
        if self.verdict == "RESOLVED":
            head = f"- {self.location} RESOLVED — {self.finding_id}"
            return head + (f' — "{self.quote}"' if self.quote else "")
        if self.verdict == "OPEN" and self.finding_id:
            parts = [f"- {self.location} OPEN — {self.finding_id}"]
            if self.note:
                parts.append(self.note)
            if self.cites:
                parts.append("依据: " + ", ".join(self.cites))
            return " — ".join(parts)
        if self.cites:
            return f"- {self.location} {self.verdict} — " + ", ".join(self.cites)
        return f"- {self.location} {self.verdict}"


@dataclass
class Report:
    header: dict = field(default_factory=dict)
    findings: list[Finding] = field(default_factory=list)
    verdicts: list[VerdictLine] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def render(self) -> str:
        out = ["## Findings"]
        out += [f.render() for f in self.findings] or ["（无）"]
        out += ["", "## Verdicts"]
        out += [v.render() for v in self.verdicts] or ["（无）"]
        out += ["", "## Probes"]
        out += [f"- {n}" for n in self.notes] or ["（无）"]
        return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------
# 引擎写的头部
# ---------------------------------------------------------------------------
def render_header(h: dict) -> str:
    return "<!-- wf5 " + json.dumps(h, ensure_ascii=False, sort_keys=True) + " -->\n"


def split_header(text: str) -> tuple[dict | None, str]:
    """返回 (头部 dict 或 None, 正文)。头部必须是文件开头的第一行注释。"""
    lines = text.split("\n")
    if not lines:
        return None, text
    m = _HEADER.match(lines[0])
    if not m:
        return None, text
    try:
        h = json.loads(m.group(1))
    except json.JSONDecodeError:
        return None, text
    if not isinstance(h, dict) or not {"commit", "unit", "role", "round", "dispatch",
                                       "rules", "upstream", "reads", "body_sha"} <= set(h):
        return None, text
    return h, "\n".join(lines[1:])


# ---------------------------------------------------------------------------
# 模板
# ---------------------------------------------------------------------------
def template(positions: list[str], cite_examples: list[str],
             finding_example_location: str,
             pending: list[tuple[str, str]] | None = None,
             no_ok: list[str] | None = None) -> str:
    """给评审者的报告骨架。`pending` 是 (finding id, 位置) 的已修复项（给 RESOLVED 骨架）；
    `no_ok` 是挂着未结阻断 finding 的位置：那里不给 `<OK|OPEN>`，改为一句话说明。"""
    ex = ", ".join(cite_examples[:2]) or "<上游条目>"
    lines = [
        "## Findings",
        f"- [<级别>] <{finding_example_location}> — <主张> — <最小修法> — 依据: <{ex}>",
        "",
        "## Verdicts",
    ]
    skip = set(no_ok or ())
    for p in positions:
        if p in skip:
            lines.append(f"- {p}（你在这个位置有未结的阻断 finding：写它们各自的 RESOLVED 或 "
                         "`OPEN — F-id` 行，不要单独给位置写 OK——与这些行写在同一份报告里不作数）")
        else:
            lines.append(f"- {p} <OK|OPEN> — <{ex}>")
    for fid, loc in (pending or []):
        lines.append(f'- {loc} RESOLVED — {fid} — "<修复后原文片段>"')
    lines += ["", "## Probes", "- <探针标签>: <至少 8 个非空白字符>"]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# 解析
# ---------------------------------------------------------------------------
class ReportFormatError(ValueError):
    pass


def parse(text: str) -> Report:
    rep, errs = parse_partial(text)
    if errs:
        raise ReportFormatError("；".join(errs))
    return rep


def parse_partial(text: str) -> tuple[Report, list[str]]:
    header, body = split_header(text)
    if header is None:
        return Report(), ["报告缺合法的引擎头部（`<!-- wf5 {...} -->`）：这不是一份被接受过的报告"]
    rep, errs = parse_body(body)
    rep.header = header
    return rep, errs


def parse_body(body: str) -> tuple[Report, list[str]]:
    """评审者写的正文（没有引擎头部）：三节与逐行格式。"""
    body = strip_end_marker(body)
    errs: list[str] = []
    bad = _PLACEHOLDER.search(body)
    if bad:
        return Report(), [f"报告里还留着占位符 {bad.group(0)}；把每个尖括号都换成实际内容"]
    heads = _SECTION.findall(body)
    for want in ("Findings", "Verdicts", "Probes"):
        if [h for h in heads if h == want] != [want]:
            return Report(), [f"报告必须恰好有一节 `## {want}`"]
    extra = [h for h in re.findall(r"(?m)^##\s+(.+?)\s*$", body)
             if h not in ("Findings", "Verdicts", "Probes")]
    if extra:
        return Report(), [
            "报告只能有 Findings、Verdicts、Probes 三节；多出的节会被整份拒收：" + ", ".join(extra)]
    rep = Report()
    items, prose = _lines(_section(body, "Findings"))
    rep.notes.extend(prose)
    for item in items:
        if is_probe_item(item):
            rep.notes.append(item)
            continue
        if _UNIT_QUALIFIED.match(item.strip()):
            try:
                rep.findings.append(_parse_finding(item))
            except ReportFormatError as exc:
                errs.append(f"[Findings] {exc}")
            continue
        if (re.match(r"^\[P[0-3]\]\s*[^\s:：]{1,12}\s*[:：]", item.strip())
                or re.match(r"^(?:无新增|无发现|（无）)", item.strip())):
            m = re.match(r"^(\[P[0-3]\]\s*)[^\s:：]{1,12}\s*[:：]\s*(\S.*)$", item.strip(), re.S)
            if m and _BASIS_RE.search(m.group(2)):
                try:
                    f = _parse_finding(m.group(1) + m.group(2))
                except ReportFormatError:
                    f = None
                if f is not None and _LOC_HINT.match(f.location.strip()):
                    rep.notes.append("位置字段带了探针标签，已按 finding 收下：" + item.strip()[:60])
                    rep.findings.append(f)
                    continue
            rep.notes.append(item)
            continue
        try:
            rep.findings.append(_parse_finding(item))
        except ReportFormatError as exc:
            errs.append(f"[Findings] {exc}")
    vitems, vprose = _lines(_section(body, "Verdicts"))
    if vprose:
        errs.append("[Verdicts] 有非列表行；所有 verdict 必须是列表项：" + vprose[0][:60])
    for item in vitems:
        # 先按 verdict 解析：位置可能带单元前缀（`outline:§1.1 RESOLVED — …`），
        # 不能在探针判断里被当成「标签:」剥掉（第 1 轮对抗评审 A7 的变体）。
        try:
            rep.verdicts.append(_parse_verdict(item))
            continue
        except ReportFormatError as exc:
            if is_probe_item(item):
                rep.notes.append(item)
                continue
            errs.append(f"[Verdicts] {exc}")
    pitems, pprose = _lines(_section(body, "Probes"))
    rep.notes.extend(pprose)
    for item in pitems:
        rep.notes.append(item)
    return rep, errs


def is_probe_item(item: str) -> bool:
    return bool(_PROBE_ITEM.match(item)) and not _LEVEL_RE.match(item)


def _section(body: str, name: str) -> str:
    m = re.search(r"(?ms)^## " + name + r"\s*$(.*?)(?=^## |\Z)", body)
    return m.group(1) if m else ""


def _lines(section_text: str) -> tuple[list[str], list[str]]:
    items: list[str] = []
    prose: list[str] = []
    for raw in section_text.splitlines():
        if not raw.strip() or raw.strip() in ("（无）", "(无)"):
            continue
        m = _ITEM.match(raw)
        if m:
            body = m.group(1).strip()
            if body and body not in ("（无）", "(无)"):
                items.append(body)
        else:
            prose.append(raw.strip())
    return items, prose


_LEVEL_RE = re.compile(r"^\[(P[0-3]|HARD|SHOULD)\]\s*(.*)$", re.S)
_LEVEL_ALIAS = {"HARD": "P1", "SHOULD": "P2"}
_CHECK_RE = re.compile(r"\s*\[check:\s*(.*?)\]\s*$", re.S)
_BASIS_RE = re.compile(r"依据[:：]\s*(.*)$", re.S)
_PROBE_LINE = re.compile(r"^([\u4e00-\u9fffA-Za-z][^:：\n]{1,16})[:：]\s*(\S.*)$", re.S)
_LOC_HINT = re.compile(r"^(?:[Cc]h\d|§|[A-Za-z][\w-]*#|ML-\d|F-?\d)")


def _parse_finding(raw: str) -> Finding:
    m = _LEVEL_RE.match(raw)
    if not m:
        pm = _PROBE_LINE.match(raw)
        if pm and re.search(r"\s+—\s+", pm.group(2)):
            m = _LEVEL_RE.match("[P2] " + raw)
        else:
            raise ReportFormatError(
                f"发现行缺级别，须以 [P0]…[P3] 开头（兼容 [HARD]→P1、[SHOULD]→P2）：{raw[:60]}")
    level, rest = _LEVEL_ALIAS.get(m.group(1), m.group(1)), m.group(2)
    check = ""
    cm = _CHECK_RE.search(rest)
    if cm:
        check, rest = cm.group(1).strip(), rest[:cm.start()].rstrip().rstrip("—-").rstrip()
    basis: list[str] = []
    bm = _BASIS_RE.search(rest)
    if bm:
        rest, basis_blob = rest[:bm.start()], bm.group(1)
        basis = [b.strip() for b in re.split(r"[,，]", basis_blob) if b.strip()]
    parts = [p.strip() for p in re.split(r"\s+—\s+", rest) if p.strip()]
    if len(parts) < 2:
        raise ReportFormatError(
            f"发现行字段不足，须为「位置 — 主张 — 最小修法 — 依据: …」：{raw[:60]}")
    location, claim = parts[0], parts[1]
    fix = " — ".join(parts[2:]) if len(parts) > 2 else ""
    if level in BLOCKING and not basis:
        raise ReportFormatError(f"{level} 发现必须写明依据的上游条目（依据: …）：{raw[:60]}")
    if not location or location in ("-", "—"):
        raise ReportFormatError(f"发现缺位置：{raw[:60]}")
    return Finding(level=level, location=location, claim=claim, fix=fix,
                   basis=basis, check=check)


_VERDICT_RE = re.compile(r"^(.*?)\s+(OK|OPEN|RESOLVED|RETRACTED)\s*$", re.S)
_VERDICT_LINE = re.compile(r"^(.*?)\s+(OK|OPEN|RESOLVED|RETRACTED)\s+—\s*(.*)$", re.S)
_FID_RE = re.compile(r"^(F-[0-9a-f]{12})$")
_QUOTE_RE = re.compile(r'^"(.*)"$', re.S)
_SECTION_CITE = re.compile(r"§\d+(?:\.\d+)*")
_FACT_CITE = re.compile(r"\bfact#F-?\d+\b")
_SCOPE_CITE = re.compile(r"\bscope#ML-\d+\b")
_FINDING_CITE = re.compile(r"\bF-[0-9a-f]{12}\b")


def extract_cites(text: str) -> list[str]:
    found: list[str] = []
    for pat in (_FINDING_CITE, _FACT_CITE, _SCOPE_CITE, _SECTION_CITE):
        for m in pat.finditer(text):
            tok = m.group(0)
            if tok not in found:
                found.append(tok)
    return found


def _split_cite_blob(blob: str) -> list[str]:
    cites: list[str] = []
    wholes: list[str] = []
    for c in re.split(r"[;,，；、]", blob):
        c = c.strip()
        if not c:
            continue
        c = re.sub(r"^(对照|参见|参考|见)\s*[:：]?\s*", "", c).strip()
        if not c:
            continue
        if c.startswith("§") or re.match(r"^[A-Za-z0-9_.-]+:§", c):
            wholes.append(c)
            continue
        m = re.search(
            r"(F-[0-9a-f]{12}"
            r"|(?:[A-Za-z0-9_.-]+:)?[A-Za-z0-9_.-]+#"
            r"[A-Za-z0-9_.:：\u4e00-\u9fff-]+"
            r"|[A-Za-z0-9_.-]+:(?:pre|§[^\s,;，；。）)]+)"
            r"|§[^\s,;，；。）)]+)", c)
        if m:
            cites.append(m.group(1))
            continue
        for tok in extract_cites(c):
            if tok.startswith("F-") or tok.startswith("fact#") or tok.startswith("scope#"):
                continue
            cites.append(tok)
    for w in wholes:
        if w not in cites:
            cites.append(w)
    return cites


def _parse_verdict(raw: str) -> VerdictLine:
    m = _VERDICT_LINE.match(raw)
    if m and m.group(1).strip():
        location, verdict, remainder = m.group(1).strip(), m.group(2), m.group(3).strip()
    else:
        m = _VERDICT_RE.match(raw)
        if not m or not m.group(1).strip():
            raise ReportFormatError(
                f"verdict 行须为「<位置> OK|OPEN|RESOLVED — …」：{raw[:60]}")
        location, verdict, remainder = m.group(1).strip(), m.group(2), ""
    if verdict == "RETRACTED":
        raise ReportFormatError(
            "wf5 没有撤回：认为一条 finding 不成立，写 OPEN 并说明；结清只能由提出者 RESOLVED，"
            f"或由作者豁免：{raw[:60]}")
    if remainder.startswith("—"):
        remainder = remainder[1:].strip()
    parts = [p.strip() for p in re.split(r"\s+—\s+", remainder)] if remainder else []

    if verdict == "RESOLVED":
        # 评审者常把 finding id 写在位置和 RESOLVED 之间
        # （`§Ch1. 核心抽象 — F-da29212d3b89 — RESOLVED — "引文"`）。位置、id、
        # 引文都在，只是词序不同，按等价接受：把尾巴上的 ` — F-xxx` 剥出来。
        location = re.sub(r"\s+—\s*$", "", location)
        trail = re.match(r"^(.*?)\s+—\s+(F-[0-9a-f]{12})$", location)
        if trail:
            location = trail.group(1).strip()
            parts = [trail.group(2)] + parts
        if not parts or not _FID_RE.match(parts[0]):
            raise ReportFormatError(
                f"RESOLVED 行的第二段必须是 finding id（形如 F-0123abcd4567）：{raw[:60]}")
        line = VerdictLine(location=location, verdict=verdict, finding_id=parts[0])
        rest_blob = " — ".join(parts[1:])
        qm = re.search(r'"([^"]*(?:"[^"]*)*)"', rest_blob)
        if qm:
            line.quote = qm.group(1)
        if not line.quote:
            raise ReportFormatError(
                f"RESOLVED 行必须引用修复后的原文片段（用双引号包住）：{raw[:60]}")
        bm = re.search(r"依据[:：]\s*(.*)", rest_blob)
        if bm:
            line.cites.extend(c for c in _split_cite_blob(bm.group(1)) if not _FID_RE.match(c))
        return line

    if verdict == "OPEN":
        line = VerdictLine(location=location, verdict=verdict)
        notes: list[str] = []
        rest_blob = " — ".join(parts)
        for extra in parts:
            if _FID_RE.match(extra):
                if line.finding_id:
                    raise ReportFormatError(f"OPEN 行有多个 finding id：{raw[:60]}")
                line.finding_id = extra
                continue
            if extra.startswith("依据:"):
                idx = rest_blob.find(extra)
                tail = rest_blob[idx + len("依据:"):] if idx >= 0 else extra[3:]
                line.cites.extend(_split_cite_blob(tail))
                continue
            notes.append(extra)
        if not line.cites and notes:
            maybe = []
            for n in notes:
                maybe += [c.strip() for c in re.split(r"[,，]", n) if c.strip()]
            if maybe and all(re.search(r"[#§]|^F-[0-9a-f]{12}$|^Ch\d|^ML-", c) for c in maybe):
                line.cites = maybe
                notes = []
        if not line.cites:
            blob = " — ".join(parts)
            blob2 = re.sub(r"\bF-[0-9a-f]{12}\b", "", blob)
            extracted = _split_cite_blob(blob2.replace("依据:", ",").replace("依据：", ","))
            if extracted:
                line.cites = extracted
                notes = [n for n in notes if not re.search(r"[#§]", n)]
        line.note = " — ".join(notes)
        if not line.cites and not line.finding_id:
            raise ReportFormatError(
                f"OPEN 行必须写「依据: <上游条目>」，或引用造成它的 finding id：{raw[:60]}")
        seen = set()
        deduped = []
        for c in line.cites:
            if c not in seen:
                seen.add(c)
                deduped.append(c)
        line.cites = deduped
        fids = [c for c in line.cites if _FID_RE.match(c)]
        if fids:
            line.cites = [c for c in line.cites if not _FID_RE.match(c)]
            if not line.finding_id:
                line.finding_id = fids[0]
        return line

    blob = " — ".join(parts) if parts else remainder
    if blob.startswith("依据:"):
        blob = blob[3:]
    cites = _split_cite_blob(blob)
    seen = set()
    deduped = []
    for c in cites:
        if c not in seen:
            seen.add(c)
            deduped.append(c)
    deduped = [c for c in deduped if not _FID_RE.match(c)]
    return VerdictLine(location=location, verdict=verdict, cites=deduped)


def finding_id(doc: str, unit: str, n: int, role: str, location: str, claim: str,
               level: str) -> str:
    """finding 编号：单元、轮、角色、位置、级别、finding 原文。确定性，不另存表。

    位置与级别进哈希：同一句主张可以描述两个位置的两个问题（评审者常这么写），
    只按主张算会把第二条静默丢掉（第 1 轮对抗评审 A2 的 P0）。
    """
    import hashlib
    norm = re.sub(r"[\s，。；、,.;:：]+", "", (claim or "").lower())[:80]
    loc = re.sub(r"\s+", "", location or "")
    h = hashlib.sha256(f"{doc}|{unit}|r{n:02d}|{role}|{loc}|{level}|{norm}"
                       .encode("utf-8")).hexdigest()[:12]
    return f"F-{h}"
