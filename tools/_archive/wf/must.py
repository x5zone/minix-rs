"""must — MUST 条目的执行者对照与报告合同核对（me-agent 2026-12-04 代裁 C-2、C-3、B-2）。

`prompt/review-rules/must-items.tsv` 里每条带 check 的 MUST 都必须有执行者，否则它只是一句愿望：
cmd 类由 tools/wf 某个单元的一道门（或 CI / 出版门的外部工具）执行；report 类由登记时的合同核对
执行（`Engine._evaluate`，preflight 走同一条路径）。CE-01..08 曾连续 21 轮没有执行者——没有门、
0/21 份 design-review 报告含 CE 行——`check_must_items` 的自测就是防它复发。

真源只有两处：must-items.tsv（哪些条目、什么 check）与 table.py（哪个单元有哪些门、哪些角色）。
这里不放第三份清单：report 类条目的执行者（单元、角色、探针标签）从 TSV 自己的 scope 与正则里解析。
"""
from __future__ import annotations

import re
from pathlib import Path

from . import table

ROOT = Path(__file__).resolve().parents[2]
MUST_TSV = "prompt/review-rules/must-items.tsv"

# cmd 类 MUST → 执行者。内部门的（单元 key，门名）；CI / 出版门的（"external"，工具路径）。
MUST_GATES: dict[str, tuple[str, str]] = {
    "D-SCOPE": ("scope", "scope-check"),
    "D-OUTLINE": ("outline-ch12", "outline-contract"),
    "D-SL12": ("body-ch12", "doc-style"),
    "D-CITE": ("body-ch12", "doc-citation"),
    "D-ANCHOR0": ("body-ch12", "anchor-zero"),
    "D-CH5": ("body-ch5", "test-claims"),
    "D-CH6": ("body-ch6", "ch6-repro"),
    "CE-01": ("code", "code-excellence"),
    "CE-03": ("code", "code-excellence"),
    "CE-04": ("code", "code-excellence"),
    "D-L0": ("external", "tools/rule-inject.py"),
    "D-DP": ("external", "tools/doc-publication-check.py"),
}

# 没有角色前缀的 report 条目（scope 只写 stepN）归谁：CE 八行的执行者是 code 单元的 design-review
BARE_REPORT_OWNER = {"CE": ("code", "design-review")}

# report 类正则的形态（C-1）：`(?m)^[ \t]*(?:[-*][ \t]+)?<标签>[:：]…`；旧形态 `(?m)^<标签>[:：]`
# 也要能解析。标签是紧挨着 `[:：]` 字符类的那一段纯标识符（CE-02、反例、对账）。
_LABEL_RE = re.compile(r"^\(\?m\)\^.*?(?<![\u4e00-\u9fffA-Za-z0-9_-])"
                       r"([\u4e00-\u9fffA-Za-z][\u4e00-\u9fffA-Za-z0-9_-]*)\[:：\]")
_ROLE_SCOPE = re.compile(r"step\d+:([a-z0-9-]+)\b")
MIN_PROBE_CHARS = 8            # MUST 探针至少 8 个非空白字符（防一个「无」字交差）
_CE_LINE = re.compile(r"^CE-0([1-8])[:：]\s*(PASS|FAIL)\s*(?:—|\|)\s*evidence[:：]\s*(\S.*)$")
_CE_EMPTY = re.compile(r"^CE-0([1-8])[:：]\s*(PASS|FAIL)\s*(?:—|\|)?\s*(?:evidence[:：]\s*)?$")
_CE_FAIL_CLAIM = re.compile(r"^CE-0([1-8])\s*FAIL")
_MD_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def read_rows(tsv: Path | None = None) -> list[dict[str, str]]:
    p = Path(tsv) if tsv else ROOT / MUST_TSV
    rows: list[dict[str, str]] = []
    with p.open(encoding="utf-8") as f:
        header = f.readline().rstrip("\n").split("\t")
        for line in f:
            line = line.rstrip("\n")
            if line.strip():
                rows.append(dict(zip(header, line.split("\t"))))
    return rows


def _probe_label(check: str) -> str | None:
    """从 report 行的正则里取出探针标签（`CE-02`、`反例`、`对账`）。"""
    m = _LABEL_RE.match(check)
    return m.group(1) if m else None


def report_owner(row: dict[str, str], units: dict) -> tuple[str, str, str] | None:
    """report 类条目的执行者：(单元 key, 角色, 探针标签)；解析不出来返回 None。"""
    label = _probe_label(row.get("check", ""))
    if not label:
        return None
    role = None
    rs = _ROLE_SCOPE.fullmatch(row.get("scope", ""))
    if rs:
        role = rs.group(1)
    else:
        owner = BARE_REPORT_OWNER.get(row["item_id"].split("-")[0]) if row.get("scope") else None
        if owner:
            unit_key, role = owner
            return unit_key, role, label
    if not role:
        return None
    for key, u in units.items():
        if any(r.name == role for r in u.roles):
            return key, role, label
    return None


def check_must_items(tsv: Path | None = None, units: dict | None = None,
                     root: Path | None = None) -> list[str]:
    """每条带 check 的 MUST 都有执行者；`prompt/` 里的 must 标记与 TSV 行双向存在。"""
    root = Path(root) if root else ROOT
    units = units if units is not None else table.UNITS
    errs: list[str] = []
    ids: set[str] = set()
    for r in read_rows(tsv):
        iid, kind = r.get("item_id", ""), r.get("check_kind", "")
        ids.add(iid)
        if not r.get("check"):
            errs.append(f"{iid}: MUST 缺 check")
            continue
        if kind == "cmd":
            owner = MUST_GATES.get(iid)
            if owner is None:
                errs.append(f"{iid}: cmd 类 MUST 没有执行者（tools/wf 的门或 external 工具）")
            elif owner[0] == "external":
                if not (root / owner[1]).is_file():
                    errs.append(f"{iid}: 外部工具不存在 {owner[1]}")
            elif owner[0] not in units or owner[1] not in {g.name for g in units[owner[0]].gates}:
                errs.append(f"{iid}: 执行者 {owner[0]}/{owner[1]} 不在单元表里")
        elif kind == "report":
            if report_owner(r, units) is None:
                errs.append(f"{iid}: report 类 MUST 没有执行者（角色不在任何单元里，或正则里取不出探针标签）")
    markers: dict[str, list[str]] = {}
    for p in sorted((root / "prompt").rglob("*.md")):
        if "_archive-v3" in p.parts:
            continue
        for m in re.finditer(r"<!--\s*must:\s*([A-Za-z0-9_-]+)\s*-->", p.read_text(encoding="utf-8",
                                                                                  errors="replace")):
            markers.setdefault(m.group(1), []).append(str(p.relative_to(root)))
    for iid in sorted(set(markers) - ids):
        errs.append(f"{iid}: 标记出现在 {markers[iid][0]}，但 must-items.tsv 里没有这一行")
    for r in read_rows(tsv):
        iid, want = r.get("item_id", ""), (r.get("marker") or "").strip()
        # 旧实现写的是 `not any(x in want for x in ("",))`——空串永远在任意串里，恒为 False，
        # 这条反查从未生效。TSV 里写了 marker 的条目必须真的出现在 prompt/ 的某个文件里。
        if want and iid not in markers:
            errs.append(f"{iid}: 标记 {want} 没有出现在 prompt/ 的任何文件里")
    return errs


def _strip_item(note: str) -> str:
    t = note.strip()
    t = re.sub(r"^[-*]\s+", "", t)
    return re.sub(r"^\[P[0-3]\]\s*", "", t)          # 误带了级别的探针行也是探针


def probe_ok(note: str, label: str) -> bool:
    """这一行是不是标签为 `label`、内容至少 8 个非空白字符的探针。"""
    m = re.match(re.escape(label) + r"[:：]\s*(.*)$", _strip_item(note))
    return bool(m) and len(re.sub(r"\s", "", m.group(1))) >= MIN_PROBE_CHARS


def ce_gaps(notes: list[str], findings: list[dict]) -> list[str]:
    """design-review 的八行 CE 判定：缺一、重复、evidence 为空、FAIL 没有同 id 的阻断级 finding、
    PASS 却有同 id 的阻断级 finding——都是整份作废的理由。"""
    seen: dict[int, list[str]] = {}
    gaps: list[str] = []
    for n in notes:
        t = _strip_item(n)
        m = _CE_LINE.match(t)
        if m:
            seen.setdefault(int(m.group(1)), []).append(m.group(2))
            continue
        e = _CE_EMPTY.match(t)
        if e:
            gaps.append(f"CE-0{e.group(1)} 的 evidence 为空")
    for k in range(1, 9):
        if k not in seen:
            gaps.append(f"缺 CE-0{k} 判定行（`- CE-0{k}: PASS|FAIL — evidence: <可复核的命令输出或 [symbol](path)>`）")
        elif len(seen[k]) > 1:
            gaps.append(f"CE-0{k} 判定行出现了 {len(seen[k])} 次")
    fail_ids: set[int] = set()
    for f in findings:
        m = _CE_FAIL_CLAIM.match(str(f.get("claim", "")).strip())
        if not m:
            continue
        k = int(m.group(1))
        if f.get("level") not in ("P0", "P1"):
            gaps.append(f"CE-0{k} FAIL 的 finding 必须是 [P0]/[P1]（现为 {f.get('level')}）")
        else:
            fail_ids.add(k)
    for k, verdicts in seen.items():
        if "FAIL" in verdicts and k not in fail_ids:
            gaps.append(f"CE-0{k} 写了 FAIL，却没有同 id 的 [P0]/[P1] finding")
        if "PASS" in verdicts and k in fail_ids:
            gaps.append(f"CE-0{k} 写 PASS，却有同 id 的阻断级 finding（自相矛盾）")
    return gaps


def ce_evidence_gaps(notes: list[str], codeset: list[str] | None,
                     root: Path | None = None) -> list[str]:
    """CE 行的 evidence 必须可复核（ruling-6 R3.3）：命令输出、表，或代码集内的 `[symbol](path)`。

    有 `[symbol](path)` 链接时，path 必须在本篇代码集里、symbol 必须真的在该文件里；
    没有链接时，evidence 必须提到可重跑的命令（`python3 …code-excellence-check…` / `cargo …`）
    或一张可核对表的形态（`表`/`TABLE`/`rg`/`grep`）。只写「看过了」「PASS」不算证据：
    CE-05/06/08 的判据本身就是表（三档表、SUBTRACTION-TABLE、test 表），逼成代码链接会造假。
    """
    root = Path(root) if root else ROOT
    gaps: list[str] = []
    code = set(codeset or [])
    for n in notes:
        t = _strip_item(n)
        m = _CE_LINE.match(t)
        if not m:
            continue
        k, ev = int(m.group(1)), m.group(3).strip()
        links = _MD_LINK.findall(ev)
        if links:
            for symbol, path in links:
                q = path[2:] if path.startswith("./") else path
                if q.startswith("/"):
                    try:
                        q = str(Path(q).resolve().relative_to(root.resolve()))
                    except ValueError:
                        q = ""
                    q = q.replace("\\", "/")
                if code and q not in code:
                    gaps.append(f"CE-0{k} 的 evidence 引用了代码集外的 path：{path}")
                    continue
                fp = root / q
                if not fp.is_file():
                    gaps.append(f"CE-0{k} 的 evidence 引用的文件不存在：{path}")
                elif symbol and symbol not in fp.read_text(encoding="utf-8", errors="replace"):
                    gaps.append(f"CE-0{k} 的 evidence 里 [{symbol}]({path}) 的符号不在该文件里")
        elif not re.search(r"(python3|cargo|rg |grep |code-excellence-check|表|TABLE|delta)",
                           ev):
            gaps.append(f"CE-0{k} 的 evidence 既不是可重跑的命令、可核对表，也不是代码集内的 "
                        f"[symbol](path)：{ev[:60]}")
    return gaps


def contract_gaps(unit_key: str, role: str, notes: list[str], findings: list[dict],
                  units: dict | None = None, codeset: list[str] | None = None,
                  root: Path | None = None) -> list[str]:
    """一份报告对照 MUST 条目的缺口（整份作废的理由）。"""
    units = units if units is not None else table.UNITS
    gaps: list[str] = []
    for r in read_rows():
        if r.get("check_kind") != "report":
            continue
        owner = report_owner(r, units)
        # report_owner 返回 (单元, 角色, 探针标签) 三元组；旧实现拿它跟二元组比较，恒不相等，
        # 于是除 CE 八行外的 MUST 探针（反例/变异/删法/对账）一次都没被核对过（2026-12-04 实证）。
        if owner is None or owner[:2] != (unit_key, role):
            continue
        label = owner[2]
        if label.startswith("CE-0"):
            continue                       # 八行 CE 由 ce_gaps 整体核对
        if not any(probe_ok(n, label) for n in notes):
            gaps.append(f"缺 MUST 探针 `{label}: …`（{r['item_id']}；写在 `## Findings` 下，"
                        f"内容至少 {MIN_PROBE_CHARS} 个非空白字符）")
    if (unit_key, role) == ("code", "design-review"):
        gaps += ce_gaps(notes, findings)
        gaps += ce_evidence_gaps(notes, codeset, root)
    return gaps
