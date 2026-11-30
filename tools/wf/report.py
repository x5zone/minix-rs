"""report — 评审报告的模板生成与解析。

提案 P9「契约单源」：对评审者的每一条要求只在一处定义。本模块既是提示里报告模板的
唯一来源，也是登记时唯一的解析器。往返测试保证：照工具自己给的模板一字不差写出来的
报告必须能登记，登记后的账本行必须与代入值逐字相等。

报告只有两节，没有 VERDICT 头、没有覆盖表、没有字数下限：

    DISPATCH-ID: <nonce>

    ## Findings
    - [P1] <位置> — <主张> — <最小修法> — 依据: <上游条目> — [check: <判别命令>]

    ## Verdicts
    - <位置> OK — <引用的上游锚点>
    - <位置> OPEN — 见上

字段之间用「 — 」（空格、破折号、空格）分隔。解析器拒收任何还留着尖括号占位符的报告，
否则弱评审者照抄示例行，「主张」两个字就会变成一条阻断级 finding。
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

SEP = " — "
LEVELS = ("P0", "P1", "P2", "P3")
BLOCKING = ("P0", "P1")
_PLACEHOLDER = re.compile(
    r"<(?:级别|位置|主张|最小修法|上游条目|修复后原文片段|OK\|OPEN|RESOLVED|RETRACTED)>")
_DISPATCH = re.compile(r"^DISPATCH-ID:\s*(\S+)\s*$", re.M)
_HEADER = re.compile(r"^## (Findings|Verdicts)\s*$", re.M)
_ITEM = re.compile(r"^\s*[-*]\s+(.*)$")


@dataclass
class Finding:
    level: str
    location: str
    claim: str
    fix: str
    basis: list[str] = field(default_factory=list)     # 依据的上游条目，如 fact#F1 / scope#ML-1 / §1.1
    check: str = ""

    def render(self) -> str:
        parts = [f"[{self.level}] {self.location}", self.claim, self.fix,
                 "依据: " + ", ".join(self.basis)]
        if self.check:
            parts.append(f"[check: {self.check}]")
        return "- " + SEP.join(parts)


@dataclass
class VerdictLine:
    """一行 verdict。

    OK / OPEN      对某个位置的判断；`cites` 是它对照的上游条目（OK 必填）。
                   OPEN 可带 `finding_id` 与 `note` 说明；引用只从「依据:」段提取。
    RESOLVED       提出者确认自己报的 finding 已修：`finding_id` + `quote`（修复后的原文片段）。
    RETRACTED      提出者撤回自己的 finding：`finding_id` + `cites`（证明原主张不成立的证据）。
    """

    location: str
    verdict: str                 # OK / OPEN / RESOLVED / RETRACTED
    cites: list[str] = field(default_factory=list)
    finding_id: str = ""
    quote: str = ""
    note: str = ""

    def render(self) -> str:
        if self.verdict in ("RESOLVED", "RETRACTED"):
            head = f"- {self.location} {self.verdict} — {self.finding_id}"
            if self.quote:
                return head + f' — "{self.quote}"' + (
                    " — 依据: " + ", ".join(self.cites) if self.cites else "")
            return head + (" — 依据: " + ", ".join(self.cites) if self.cites else "")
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
    nonce: str
    findings: list[Finding] = field(default_factory=list)
    verdicts: list[VerdictLine] = field(default_factory=list)

    def render(self) -> str:
        out = [f"DISPATCH-ID: {self.nonce}", "", "## Findings"]
        out += [f.render() for f in self.findings] or ["（无）"]
        out += ["", "## Verdicts"]
        out += [v.render() for v in self.verdicts] or ["（无）"]
        return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------
# 模板：提示里给评审者的那一段。占位符全部用尖括号。
# ---------------------------------------------------------------------------
def template(nonce: str, positions: list[str], cite_examples: list[str],
             finding_example_location: str,
             findings: list[tuple[str, str]] | None = None) -> str:
    """生成报告模板。`positions` 是本角色这一轮必须逐条给 verdict 的位置 id；
    `findings` 是 (finding id, 位置) 的未决项，模板为每条给出 RESOLVED 的**逐字段骨架**，
    避免评审者自己发明字段顺序（r04 的 14 条处置就是因此被解析器拒收）。"""
    ex_cite = ", ".join(cite_examples[:2]) or "<上游条目>"
    lines = [
        f"DISPATCH-ID: {nonce}",
        "",
        "## Findings",
        f"- [<级别>] <{finding_example_location}> — <主张> — <最小修法> — 依据: <{ex_cite}>",
        "",
        "## Verdicts",
    ]
    lines += [f"- {p} <OK|OPEN> — <{ex_cite}>" for p in positions]
    for fid, loc in (findings or []):
        lines.append(f'- {loc} RESOLVED — {fid} — "<修复后原文片段>" — 依据: <{ex_cite}>')
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# 解析
# ---------------------------------------------------------------------------
class ReportFormatError(ValueError):
    pass


def parse(text: str, nonce: str) -> Report:
    """解析一份报告。任何不合格式的地方都抛 ReportFormatError，消息指明是哪一行。

    需要部分解析（P11 永不丢弃）时用 parse_partial()。
    """
    rep, errs = parse_partial(text, nonce)
    if errs:
        raise ReportFormatError("；".join(errs))
    return rep


def parse_partial(text: str, nonce: str) -> tuple[Report, list[str]]:
    """能解析的行入账；解析不了的行原样留在返回的第二个值里，由调用方登记并交回该角色修正。

    头部不合格（缺 nonce、nonce 不符、缺节、留着占位符）时整份无法解释，返回空报告与错误。
    """
    errs: list[str] = []
    bad = _PLACEHOLDER.search(text)
    if bad:
        return Report(nonce=nonce), [f"报告里还留着占位符 {bad.group(0)}；把每个尖括号都换成实际内容"]
    m = _DISPATCH.search(text)
    if not m:
        return Report(nonce=nonce), ["报告缺 DISPATCH-ID 行"]
    if m.group(1) != nonce:
        return Report(nonce=nonce), [f"DISPATCH-ID={m.group(1)[:12]} 与本轮 nonce 不符"]
    heads = _HEADER.findall(text)
    if [h for h in heads if h == "Findings"] != ["Findings"] or \
            [h for h in heads if h == "Verdicts"] != ["Verdicts"]:
        return Report(nonce=nonce), ["报告必须恰好有一节 `## Findings` 与一节 `## Verdicts`"]
    extra = [h for h in re.findall(r"(?m)^##\s+(.+?)\s*$", text)
             if h not in ("Findings", "Verdicts")]
    if extra:
        return Report(nonce=nonce), [
            "报告只能有 Findings 与 Verdicts 两节；多出的节会被整份拒收："
            + ", ".join(extra)]
    body = text[m.end():]
    rep = Report(nonce=nonce)
    for section, sink, parser in (("Findings", rep.findings, _parse_finding),
                                  ("Verdicts", rep.verdicts, _parse_verdict)):
        for raw in _lines(_section(body, section)):
            try:
                sink.append(parser(raw))
            except ReportFormatError as exc:
                errs.append(f"[{section}] {exc}")
    return rep, errs


def _section(body: str, name: str) -> str:
    m = re.search(r"(?ms)^## " + name + r"\s*$(.*?)(?=^## |\Z)", body)
    return m.group(1) if m else ""


def _lines(section_text: str) -> list[str]:
    """一节里的列表项正文。空行与「（无）」/「(无)」不算项。"""
    out: list[str] = []
    for raw in section_text.splitlines():
        if not raw.strip():
            continue
        m = _ITEM.match(raw)
        item = m.group(1).strip() if m else raw.strip()
        if item in ("（无）", "(无)"):
            continue
        out.append(item)
    return out


_LEVEL_RE = re.compile(r"^\[(P[0-3]|HARD|SHOULD)\]\s*(.*)$", re.S)
_LEVEL_ALIAS = {"HARD": "P1", "SHOULD": "P2"}
_CHECK_RE = re.compile(r"\s*\[check:\s*(.*?)\]\s*$", re.S)
_BASIS_RE = re.compile(r"^依据[:：]\s*(.*)$", re.S)


def _parse_finding(raw: str) -> Finding:
    m = _LEVEL_RE.match(raw)
    if not m:
        raise ReportFormatError(f"发现行缺级别，须以 [P0]…[P3] 开头（兼容 [HARD]→P1、[SHOULD]→P2）：{raw[:60]}")
    level, rest = _LEVEL_ALIAS.get(m.group(1), m.group(1)), m.group(2)
    check = ""
    cm = _CHECK_RE.search(rest)
    if cm:
        check, rest = cm.group(1).strip(), rest[:cm.start()].rstrip().rstrip("—-").rstrip()
    parts = [p.strip() for p in re.split(r"\s+—\s+", rest)]
    if len(parts) < 3:
        raise ReportFormatError(
            f"发现行字段不足，须为「位置 — 主张 — 最小修法 — 依据: …」：{raw[:60]}")
    location, claim, fix = parts[0], parts[1], parts[2]
    basis: list[str] = []
    for extra in parts[3:]:
        bm = _BASIS_RE.match(extra)
        if bm:
            basis += [b.strip() for b in re.split(r"[,，]", bm.group(1)) if b.strip()]
        else:
            raise ReportFormatError(f"发现行多出无法识别的字段「{extra[:30]}」；"
                                    "依据要写成 `依据: <上游条目>`")
    if level in BLOCKING and not basis:
        raise ReportFormatError(f"{level} 发现必须写明依据的上游条目（依据: …）：{raw[:60]}")
    if not location or location in ("-", "—"):
        raise ReportFormatError(f"发现缺位置：{raw[:60]}")
    return Finding(level=level, location=location, claim=claim, fix=fix,
                   basis=basis, check=check)


_VERDICT_RE = re.compile(r"^(.*?)\s+(OK|OPEN|RESOLVED|RETRACTED)\s*$", re.S)
_FID_RE = re.compile(r"^(F-[0-9a-f]{12})$")
_QUOTE_RE = re.compile(r'^"(.*)"$', re.S)


def _parse_verdict(raw: str) -> VerdictLine:
    parts = [p.strip() for p in re.split(r"\s+—\s+", raw)]
    m = _VERDICT_RE.match(parts[0])
    if not m or not m.group(1).strip():
        raise ReportFormatError(
            f"verdict 行须为「<位置> OK|OPEN|RESOLVED|RETRACTED — …」：{raw[:60]}")
    location, verdict = m.group(1).strip(), m.group(2)
    rest = parts[1:]
    if verdict in ("RESOLVED", "RETRACTED"):
        if not rest or not _FID_RE.match(rest[0]):
            raise ReportFormatError(
                f"{verdict} 行的第二段必须是 finding id（形如 F-0123abcd4567）：{raw[:60]}")
        line = VerdictLine(location=location, verdict=verdict, finding_id=rest[0])
        for extra in rest[1:]:
            qm = _QUOTE_RE.match(extra)
            if verdict == "RESOLVED" and qm:
                line.quote = qm.group(1)
                continue
            if extra.startswith("依据:"):
                for c in re.split(r"[;,，；]", extra[3:]):
                    c=c.strip()
                    if not c: continue
                    c=re.sub(r"^(对照|参见|参考|见)\s*[:：]?\s*","",c).strip()
                    m=re.search(r"(F-[0-9a-f]{12}|[A-Za-z0-9_.-]+#[A-Za-z0-9_.:：-]+)", c)
                    if m: line.cites.append(m.group(1))
                    elif c.startswith("§") or re.search(r"^ML-\d+|^F\d|^Ch\d", c): line.cites.append(c)
                    elif re.search(r"[#§]", c):
                        m2=re.search(r"(§[^,，;；]+|[A-Za-z0-9_.-]+#[A-Za-z0-9_.:：-]+)", c)
                        if m2: line.cites.append(m2.group(1).strip())
            elif verdict == "RETRACTED":
                raise ReportFormatError(
                    f"RETRACTED 行的第三段须为「依据: <证明原主张不成立的证据>」：{raw[:60]}")
            else:
                raise ReportFormatError(
                    f"RESOLVED 行的第三段须为引号包住的修复后原文片段：{raw[:60]}")
        if verdict == "RESOLVED" and not line.quote:
            raise ReportFormatError(
                f"RESOLVED 行必须引用修复后的原文片段（用双引号包住）：{raw[:60]}")
        if verdict == "RETRACTED" and not line.cites:
            raise ReportFormatError(
                f"RETRACTED 行必须写「依据: …」，指明证明原主张不成立的证据：{raw[:60]}")
        return line
    if verdict == "OPEN":
        line = VerdictLine(location=location, verdict=verdict)
        notes: list[str] = []
        for extra in rest:
            if _FID_RE.match(extra):
                if line.finding_id:
                    raise ReportFormatError(f"OPEN 行有多个 finding id：{raw[:60]}")
                line.finding_id = extra
                continue
            if extra.startswith("依据:"):
                for c in re.split(r"[;,，；]", extra[3:]):
                    c=c.strip()
                    if not c: continue
                    c=re.sub(r"^(对照|参见|参考|见)\s*[:：]?\s*","",c).strip()
                    m=re.search(r"(F-[0-9a-f]{12}|[A-Za-z0-9_.-]+#[A-Za-z0-9_.:：-]+)", c)
                    if m: line.cites.append(m.group(1))
                    elif c.startswith("§") or re.search(r"^ML-\d+|^F\d|^Ch\d", c): line.cites.append(c)
                    elif re.search(r"[#§]", c):
                        m2=re.search(r"(§[^,，;；]+|[A-Za-z0-9_.-]+#[A-Za-z0-9_.:：-]+)", c)
                        if m2: line.cites.append(m2.group(1).strip())
                continue
            # 说明段落：不参与引用解析，也不得因此作废整份报告
            notes.append(extra)
        if not line.cites and notes:
            # 兼容旧格式：`OPEN — scope#ML-1, scope#ML-2` / `OPEN — 见上`
            maybe = []
            for n in notes:
                maybe += [c.strip() for c in re.split(r"[,，]", n) if c.strip()]
            if maybe and all(re.search(r"[#§]|^F-[0-9a-f]{12}$|^Ch\d|^ML-", c) for c in maybe):
                line.cites = maybe
                notes = []
        line.note = " — ".join(notes)
        if not line.cites:
            raise ReportFormatError(
                f"OPEN 行必须写「依据: <上游条目>」；说明段可有可无：{raw[:60]}")
        return line
    # OK：保持旧格式兼容（逗号分隔引用），同时接受 依据: 段。容忍“对照 …”等前缀噪声，只提取 id。
    cites: list[str] = []
    for extra in rest:
        chunk = extra[3:] if extra.startswith("依据:") else extra
        for c in re.split(r"[;,，；]", chunk):
            c = c.strip()
            if not c:
                continue
            c = re.sub(r"^(对照|参见|参考|见)\s*[:：]?\s*", "", c).strip()
            m = re.search(r"(F-[0-9a-f]{12}|[A-Za-z0-9_.-]+#[A-Za-z0-9_.:：-]+)", c)
            if m:
                cites.append(m.group(1))
            elif c.startswith("§") or re.search(r"^ML-\d+|^F\d|^Ch\d", c):
                cites.append(c)
            elif re.search(r"[#§]", c):
                # 尝试抽取 §... 或 #... 片段
                m2 = re.search(r"(§[^,，;；]+|[A-Za-z0-9_.-]+#[A-Za-z0-9_.:：-]+)", c)
                if m2:
                    cites.append(m2.group(1).strip())
            # else: 非 id 噪声丢弃
    return VerdictLine(location=location, verdict=verdict, cites=cites)


# ---------------------------------------------------------------------------
# 往返测试
# ---------------------------------------------------------------------------
def roundtrip(text: str, nonce: str) -> list[str]:
    """解析、按解析结果重新渲染、再解析。两次解析结果必须完全相同，且账本里的字段
    （级别、位置、主张、修法、依据）与原文逐字相等。返回不一致之处，空表即通过。"""
    errs: list[str] = []
    try:
        first = parse(text, nonce)
    except ReportFormatError as exc:
        return [f"首次解析失败：{exc}"]
    again = parse(first.render(), nonce)
    if [(f.level, f.location, f.claim, f.fix, tuple(f.basis), f.check) for f in first.findings] != \
       [(f.level, f.location, f.claim, f.fix, tuple(f.basis), f.check) for f in again.findings]:
        errs.append("发现行在「解析 → 渲染 → 再解析」之后不等于原值")
    if [(v.location, v.verdict, tuple(v.cites)) for v in first.verdicts] != \
       [(v.location, v.verdict, tuple(v.cites)) for v in again.verdicts]:
        errs.append("verdict 行在「解析 → 渲染 → 再解析」之后不等于原值")
    return errs
