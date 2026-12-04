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
# brief 要求的角色探针/自评行：写成列表项时进 notes，不当作 malformed finding。
# 旧实现用一张封闭词表，提示里自己举的例子 `回读:` 都不在表里；表外的标签只要带「 — 」
# 就被当成 finding、位置又解析不了，整份报告作废（账本里 12 份、约 71M token）。
# 现在按形态判：无级别、以「短标签:」开头的列表项一律是探针。标签里不许出现 # § / . 等，
# 以免 `scope#纳入范围: …`、`§2.2: …` 这种真·位置行被当成探针；`-` 允许（`CE-01:` 这类
# 判据编号是探针，ruling-4 B-2.2）。
_PROBE_ITEM = re.compile(r"^[\u4e00-\u9fffA-Za-z][\u4e00-\u9fffA-Za-z0-9_ -]{0,11}[:：](?=\s*\S)")
# 带单元前缀的位置（上游位置 `scope:scope#排除范围`、`outline-ch12:§1.1`）：冒号后紧跟位置、
# 没有空白，不是「探针标签:」。旧实现把 `scope:` 当标签剥掉，位置随之变形、整份报告作废。
_UNIT_QUALIFIED = re.compile(
    r"^\[P[0-3]\]\s*(?:outline-ch\d+|body-ch\d+|scope|fact|code|ch7|seam)[:：](?=\S)")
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
                   P3 可随时撤回；P0/P1/P2 须主对话先对该 finding 登记过反驳（ADJUDICATE），
                   作者的 finding 单元角色不能撤回（engine._retract_blocked）。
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
    notes: list[str] = field(default_factory=list)   # Findings 节里的散文行（如最强结构风险）

    def render(self) -> str:
        out = [f"DISPATCH-ID: {self.nonce}", "", "## Findings"]
        out += [f.render() for f in self.findings] or ["（无）"]
        out += ["", "## Verdicts"]
        out += [v.render() for v in self.verdicts] or ["（无）"]
        return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------
# 模板：提示里给评审者的那一段。占位符全部用尖括号。
# ---------------------------------------------------------------------------
END_MARKER = "SUBAGENT WORK END"


def has_end_marker(text: str) -> bool:
    """报告最后一行是不是结束标记（去掉空行后）。

    「先写骨架、再补内容」之所以能骗过所有机械判据，根子不在判据，在于**主线程读了
    一份还没写完的稿子**：子代理先 Write 一份全 OK 的骨架占位，主线程在它还在读材料时
    就去登记了（scope r16：报告 02:56:15 落盘，子代理到 03:19:47 仍在调工具，
    02:57:03 就被登记成「最后一轮全量洁净轮」）。判据再严也挡不住，因为骨架本身
    格式完全合法。
    约定一行结束标记：子代理**干完活**才写它，工具只认最后一行。没写 = 还没做完。
    """
    lines = [x.rstrip() for x in text.splitlines() if x.strip()]
    return bool(lines) and lines[-1].strip() == END_MARKER


def template(nonce: str, positions: list[str], cite_examples: list[str],
             finding_example_location: str,
             findings: list[tuple[str, str]] | None = None,
             retract: list[tuple[str, str]] | None = None,
             no_ok: list[str] | None = None) -> str:
    """生成报告模板。`positions` 是本角色这一轮必须逐条给 verdict 的位置 id；
    `findings` 是 (finding id, 位置) 的未决项，模板为每条给出 RESOLVED 的**逐字段骨架**，
    避免评审者自己发明字段顺序（r04 的 14 条处置就是因此被解析器拒收）。
    `retract` 是主对话已登记反驳的未决项：给 RETRACTED 的骨架——这类 finding 的位置多半没变，
    写 RESOLVED 会被判无效，而评审者自己发明的 RETRACTED 写法（依据里只有说明文字）也过不了。
    `no_ok` 是挂着本角色未决阻断级 finding 的位置：那里不给 `<OK|OPEN>` 行——位置 OK 与
    finding 的处置行写在同一份报告里不作数，列出来等于请评审者写一行注定被拒的 OK。"""
    ex_cite = ", ".join(cite_examples[:2]) or "<上游条目>"
    lines = [
        f"DISPATCH-ID: {nonce}",
        "",
        "## Findings",
        f"- [<级别>] <{finding_example_location}> — <主张> — <最小修法> — 依据: <{ex_cite}>",
        "",
        "## Verdicts",
    ]
    skip = set(no_ok or ())
    for p in positions:
        if p in skip:
            lines.append(f"- {p}（你在这个位置有未决的阻断级 finding：本报告写它们的 RESOLVED / "
                         "RETRACTED / OPEN 行，不要单独给位置写 OK——与这些行写在同一份报告里不作数）")
        else:
            lines.append(f"- {p} <OK|OPEN> — <{ex_cite}>")
    for fid, loc in (findings or []):
        lines.append(f'- {loc} RESOLVED — {fid} — "<修复后原文片段>" — 依据: <{ex_cite}>')
    for fid, loc in (retract or []):
        lines.append(f"- {loc} RETRACTED — {fid} — 依据: <{loc}>")
    lines += ["", END_MARKER]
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
    # 结束标记不是报告内容，先摘掉独立行再解析（它只用来判断「这份文件是不是终稿」，
    # 由 Engine 单独核对最后一行）。不摘的话它会被当成 Verdicts 下的散文行整份拒收。
    text = "\n".join(ln for ln in text.splitlines() if ln.strip() != END_MARKER)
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
    items, prose = _lines(_section(body, "Findings"))
    rep.notes.extend(prose)
    for item in items:
        # 无级别的「标签: 说明」列表项（`回读: …`、`未读懂处: …`、`结构判定: SOUND — …`）
        # 是 brief 要求的角色探针/自评行：一律进 notes，不产生 finding，也不作废整份报告。
        # 需要修改的问题必须另写成带 [P0]–[P3] 的 finding 行（提示里写明）。
        if is_probe_item(item):
            rep.notes.append(item)
            continue
        if _UNIT_QUALIFIED.match(item.strip()):
            # 上游/本单元限定位置：按普通 finding 行解析，不走探针标签的剥除
            try:
                rep.findings.append(_parse_finding(item))
            except ReportFormatError as exc:
                errs.append(f"[Findings] {exc}")
            continue
        # 误带了级别的探针行（`[P3] 可删句: §2.2 — 括注可省。`）与「无新增 finding」小结行
        # 也是 note：位置不会是 `标签:` 形式，按 finding 解析只会得到无效位置（12.6 裁决）。
        # 但「探针标签 + 完整 finding 字段（含依据:）」的行是评审者把 brief 要求的标签写进了
        # 位置字段：旧实现把它静默收成 note，评审者以为报了 P2、账本里却没有这条 finding
        # （2026-12-04 实测，历史账本有 11 条这种写法），比作废更危险——作废至少能让主对话看见。
        # 因此只抢救「带依据:、且剥掉标签后位置确实像位置」的行；其余仍按探针处理（12.6 不变）。
        if (re.match(r"^\[P[0-3]\]\s*[^\s:：]{1,12}\s*[:：]", item.strip())
                or re.match(r"^(?:无新增|无发现|（无）)", item.strip())):
            m = re.match(r"^(\[P[0-3]\]\s*)[^\s:：]{1,12}\s*[:：]\s*(\S.*)$", item.strip(), re.S)
            if m and _BASIS_RE.search(m.group(2)):
                try:
                    f = _parse_finding(m.group(1) + m.group(2))
                except ReportFormatError:
                    f = None
                if f is not None and _LOC_HINT.match(f.location.strip()):
                    rep.notes.append("位置字段带了探针标签，已按 finding 收下："
                                     + item.strip()[:60])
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
        errs.append("[Verdicts] 有非列表行；所有 verdict 必须是列表项："
                    + vprose[0][:60])
    for item in vitems:
        if is_probe_item(item):
            rep.notes.append(item)       # 探针行写到了 Verdicts 下：进 notes，不作废
            continue
        try:
            rep.verdicts.append(_parse_verdict(item))
        except ReportFormatError as exc:
            errs.append(f"[Verdicts] {exc}")
    return rep, errs


def is_probe_item(item: str) -> bool:
    """无级别、以「短标签:」开头的列表项是不是角色探针/自评行。"""
    return bool(_PROBE_ITEM.match(item)) and not _LEVEL_RE.match(item)


def _section(body: str, name: str) -> str:
    m = re.search(r"(?ms)^## " + name + r"\s*$(.*?)(?=^## |\Z)", body)
    return m.group(1) if m else ""


def _lines(section_text: str) -> tuple[list[str], list[str]]:
    """一节里的（列表项正文, 散文行）。空行与「（无）」/「(无)」不算项。

    Findings 节的散文行（brief 要求的「最强结构风险」等）保留为 report note：
    它不是 finding（没有位置无法入账），但也不该让整份报告作废。
    """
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
# 只在「依据:」处切一次：它之后整段都是依据。文档标题自带字段分隔符（如
# `§01-boot-shim-bootstrap — Ch1&&Ch2 大纲`），先按 ` — ` 切会把标题拆成多余字段。
_BASIS_RE = re.compile(r"依据[:：]\s*(.*)$", re.S)


_PROBE_LINE = re.compile(r"^([\u4e00-\u9fffA-Za-z][^:：\n]{1,16})[:：]\s*(\S.*)$", re.S)
# 剥掉探针标签后，「位置」还得真的像位置：§N.M / ChN.M / §标题 / 单元#条目 / ML-n / Fn。
# 用来避免把 `删法: 改标题 — …` 这类探针行硬收成一条位置不存在的 finding。
_LOC_HINT = re.compile(r"^(?:[Cc]h\d|§|[A-Za-z][\w-]*#|ML-\d|F-?\d)")


def _parse_finding(raw: str) -> Finding:
    m = _LEVEL_RE.match(raw)
    if not m:
        # 角色探针式发现行（`结构冗余: §1.1 — …`、`前置缺口: …`）：没有级别但有「位置 — 主张」，
        # 按 P2 收下，主张保留原前缀。P2 不阻断收敛、不占位置覆盖，不会变成逃生口。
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
    # 只写了「位置 — 主张 — 依据」的行：修法留空，不整行拒收（修法空着没有逃生价值）。
    fix = " — ".join(parts[2:]) if len(parts) > 2 else ""
    if level in BLOCKING and not basis:
        raise ReportFormatError(f"{level} 发现必须写明依据的上游条目（依据: …）：{raw[:60]}")
    if not location or location in ("-", "—"):
        raise ReportFormatError(f"发现缺位置：{raw[:60]}")
    return Finding(level=level, location=location, claim=claim, fix=fix,
                   basis=basis, check=check)


_VERDICT_RE = re.compile(r"^(.*?)\s+(OK|OPEN|RESOLVED|RETRACTED)\s*$", re.S)
_VERDICT_LINE = re.compile(
    r"^(.*?)\s+(OK|OPEN|RESOLVED|RETRACTED)\s+—\s*(.*)$", re.S)
_FID_RE = re.compile(r"^(F-[0-9a-f]{12})$")
_QUOTE_RE = re.compile(r'^"(.*)"$', re.S)


_SECTION_CITE = re.compile(r"§\d+(?:\.\d+)*")
_FACT_CITE = re.compile(r"\bfact#F-?\d+\b")
_SCOPE_CITE = re.compile(r"\bscope#ML-\d+\b")
_FINDING_CITE = re.compile(r"\bF-[0-9a-f]{12}\b")


def extract_cites(text: str) -> list[str]:
    """从一段散文里抽出引用 id，按出现顺序、去重。

    评审者把引用写成散文是常态（`对照 §1.3, scope#ML-3：内容与大纲不符`），
    解析器不能只接受「整段就是 id」。抽不到 id 时返回空表，由调用方决定
    「这条不作数」还是「整份作废」——依据集不能靠散文建立，但也不该因此丢整份报告。
    """
    found: list[str] = []
    for pat in (_FINDING_CITE, _FACT_CITE, _SCOPE_CITE, _SECTION_CITE):
        for m in pat.finditer(text):
            tok = m.group(0)
            if tok not in found:
                found.append(tok)
    return found


def _split_cite_blob(blob: str) -> list[str]:
    """从引用块中提取上游条目 id。容忍 cite id 内含空格与 ' — '（节标题即 id）。"""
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
            # 整段就是 id（可能含空格与 ' — '）；不再按 token 截断，避免把
            # `§01-design.v4 — 副标题` 同时产出短前缀与完整标题两份。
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
                continue          # 上面已按段处理
            cites.append(tok)
        # 非 id 噪声丢弃（如被 em-dash 拆碎的标题片段）
    # 整段也可能是 id：大纲的节 id 就是标题本身（含空格与破折号），如
    # `§01-boot-shim-bootstrap — Ch1&&Ch2 大纲`、`§本质 / 大纲原则`；
    # token 级正则会截断，整段留给调用方按已知 id 过滤。
    for w in wholes:
        if w not in cites:
            cites.append(w)
    return cites


def _parse_verdict(raw: str) -> VerdictLine:
    # 位置 id 本身可能含 ` — `（设计文档的标题位置）。先找 verdict 关键字 + ` — `，
    # 关键字之前整段都是位置；这样 `§01-design.v4 — 引导交接载荷（…） OK — …` 不会
    # 被首个 ` — ` 截断。
    m = _VERDICT_LINE.match(raw)
    if m and m.group(1).strip():
        location, verdict, remainder = (m.group(1).strip(), m.group(2),
                                        m.group(3).strip())
    else:
        m = _VERDICT_RE.match(raw)
        if not m or not m.group(1).strip():
            raise ReportFormatError(
                f"verdict 行须为「<位置> OK|OPEN|RESOLVED|RETRACTED — …」：{raw[:60]}")
        location, verdict, remainder = m.group(1).strip(), m.group(2), ""
    if remainder.startswith("—"):
        remainder = remainder[1:].strip()
    # split remainder by em-dash for structural fields, but we'll rejoin for cite blobs
    parts = [p.strip() for p in re.split(r"\s+—\s+", remainder)] if remainder else []

    if verdict in ("RESOLVED", "RETRACTED"):
        if not parts or not _FID_RE.match(parts[0]):
            raise ReportFormatError(
                f"{verdict} 行的第二段必须是 finding id（形如 F-0123abcd4567）：{raw[:60]}")
        line = VerdictLine(location=location, verdict=verdict, finding_id=parts[0])
        rest = parts[1:]
        # For RESOLVED: find quote (double-quoted segment) and 依据: segment
        # Quote may span across em-dash splits if it contained ' — ' (unlikely) - rejoin all rest
        rest_blob = " — ".join(rest)
        # extract quote
        qm = re.search(r'"([^"]*(?:"[^"]*)*)"', rest_blob)
        if verdict == "RESOLVED":
            if qm:
                line.quote = qm.group(1)
                # remove quote from blob for cite extraction
                rest_blob = rest_blob[:qm.start()] + rest_blob[qm.end():]
            else:
                # maybe single-segment quote in parts
                for extra in rest:
                    qm2 = _QUOTE_RE.match(extra)
                    if qm2:
                        line.quote = qm2.group(1)
                        break
        # extract cites from 依据: — don't split by em-dash (cites may contain ' — ')
        bm = re.search(r"依据[:：]\s*(.*)", rest_blob)
        if bm:
            # finding id 不是可引用的条目：依据里转述了反驳命令、顺带提到 finding 时不进 cites
            line.cites.extend(c for c in _split_cite_blob(bm.group(1)) if not _FID_RE.match(c))
        if verdict == "RESOLVED" and not line.quote:
            raise ReportFormatError(
                f"RESOLVED 行必须引用修复后的原文片段（用双引号包住）：{raw[:60]}")
        if verdict == "RETRACTED" and not line.cites:
            # 报错要说准：写了「依据:」但里面只有说明文字时，旧提示仍是「必须写依据」，
            # 评审者照着改了几遍都过不了（2026-12-04 D01 draft outline-ch12 r16：6 次尝试后放弃）
            raise ReportFormatError(
                ("RETRACTED 行必须写「依据: …」" if not bm else
                 "RETRACTED 行的「依据」里要有可引用的条目 id（本单元的位置 id 或上游条目，如 §1.1），"
                 "只有说明文字不算")
                + f"，指明证明原主张不成立的证据：{raw[:60]}")
        # de-dup cites preserving order
        seen = set(); deduped = []
        for c in line.cites:
            if c not in seen:
                seen.add(c); deduped.append(c)
        line.cites = deduped
        return line

    if verdict == "OPEN":
        line = VerdictLine(location=location, verdict=verdict)
        notes: list[str] = []
        # 依据段可能被 em-dash 切碎（标题类 cite 形如 `§01-design.v4 — 副标题`）；
        # 从重组后的整段里取「依据:」之后的全部文本，避免只拿到第一段。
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
            # Rejoin all rest and try extracting cites — handles em-dash inside cite ids
            blob = " — ".join(parts)
            # remove F-id token if present
            blob2 = re.sub(r"\bF-[0-9a-f]{12}\b", "", blob)
            extracted = _split_cite_blob(blob2.replace("依据:", ",").replace("依据：", ","))
            if extracted:
                line.cites = extracted
                notes = [n for n in notes if not re.search(r"[#§]", n)]
        line.note = " — ".join(notes)
        if not line.cites and not line.finding_id:
            # OPEN 由某条 finding 造成时，依据在 finding 自己身上；只有既无 finding
            # 又无依据的 OPEN 才拒收（空 OPEN 本来也不计覆盖）。
            raise ReportFormatError(
                f"OPEN 行必须写「依据: <上游条目>」，或引用造成它的 finding id：{raw[:60]}")
        seen = set(); deduped = []
        for c in line.cites:
            if c not in seen:
                seen.add(c); deduped.append(c)
        line.cites = deduped
        # 「依据: F-xxxx」：评审者把造成 OPEN 的 finding 写进了依据段（提示允许写依据或 finding
        # id，两个都写很自然）。finding id 不是可引用的上游条目，当作 finding_id，不进 cites
        # （2026-12-04 回放历史报告：`§5.1 OPEN — 依据: F-8af3504785f8` 被判「引用无法解析」）。
        fids = [c for c in line.cites if _FID_RE.match(c)]
        if fids:
            line.cites = [c for c in line.cites if not _FID_RE.match(c)]
            if not line.finding_id:
                line.finding_id = fids[0]
        return line

    # OK：rejoin all rest to handle cite ids containing ' — '
    blob = " — ".join(parts) if parts else remainder
    if blob.startswith("依据:"):
        blob = blob[3:]
    cites = _split_cite_blob(blob)
    # de-dup preserving order
    seen = set(); deduped = []
    for c in cites:
        if c not in seen:
            seen.add(c); deduped.append(c)
    # finding id 不是 OK 行的依据：去掉；去掉后没有依据的 OK 行由引擎按「没写对照条目」处理
    deduped = [c for c in deduped if not _FID_RE.match(c)]
    return VerdictLine(location=location, verdict=verdict, cites=deduped)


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
