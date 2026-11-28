#!/usr/bin/env python3
"""outline-contract-check.py — Workflow v4 大纲合同门（R-17 / R-31）

规范源：`prompt/review-rules/outline-template.md`（P3 落）。
大纲是元数据，不是正文。每份大纲必须含：

  全篇级：本质 / 大纲原则 / 主线（一处，非空）
  全篇级构件声明（前移，不写进每章）：章首第一句 / 小结声明 / 术语候选（≤8）/ 失败对照位置
  节级（每个 ### 节，或一张字段表）：
    讲什么 / 学会什么 / 代码锚点（path:symbol，Ch1 理论章可写「无」）/ 教学要点

旧版五节（核心命题/不写什么/下游导出接口/上一章回顾）按 plan §2.4.2 的「替换」
处置，不再要求；需要保留的信息由「讲什么」「教学要点」承接。

用法：
  python3 tools/outline-contract-check.py <outline.md>
  python3 tools/outline-contract-check.py --self-test
"""
from __future__ import annotations

import argparse
import re
import sys
import tempfile
from pathlib import Path

ESSENCE_KEYS = ("本质", "大纲原则", "主线", "核心对立", "全篇主线")
DECL_KEYS = ("构件声明", "component declaration")
DECL_FIELDS = {
    "章首第一句": ("章首第一句",),
    "小结声明": ("小结声明",),
    "术语候选": ("术语候选",),
    "失败对照位置": ("失败对照位置",),
}
FIELDS = {
    "讲什么": ("讲什么", "讲的内容"),
    "学会什么": ("学会什么", "学习目标", "读者学会"),
    "代码锚点": ("代码锚点", "path:symbol", "[symbol](path)", "代码位置"),
    "教学要点": ("教学要点", "怎么讲", "教学提示"),
}
ANCHOR_RE = re.compile(
    r"\[[A-Za-z_][A-Za-z0-9_:]*\]\([A-Za-z0-9_./-]+\.(?:rs|c|h|S|ld|lds|md|toml|yaml|yml)\)"
    r"|[A-Za-z0-9_./-]+\.(?:rs|c|h|S|ld|lds|md|toml|yaml|yml):"
    r"(?:(?:fn|struct|enum|trait|type|const|static|mod|macro_rules!)\s+)?"
    r"[A-Za-z_][A-Za-z0-9_]*"
)
PLACEHOLDER = re.compile(r"待补|TODO|TBD|框[空架]|xxx", re.IGNORECASE)


def blocks(text: str) -> list[tuple[str, str]]:
    """按 ## 切块。"""
    out: list[tuple[str, str]] = []
    title = None
    body: list[str] = []
    for line in text.splitlines():
        if line.startswith("## "):
            if title is not None:
                out.append((title, "\n".join(body)))
            title = line[3:].strip()
            body = []
        else:
            body.append(line)
    if title is not None:
        out.append((title, "\n".join(body)))
    return out


def subsections(body: str) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    title = None
    cur: list[str] = []
    for line in body.splitlines():
        if line.startswith("### "):
            if title is not None:
                out.append((title, "\n".join(cur)))
            title = line[4:].strip()
            cur = []
        else:
            cur.append(line)
    if title is not None:
        out.append((title, "\n".join(cur)))
    return out


def _field_content(body: str, keys: tuple[str, ...]) -> str | None:
    lines = body.splitlines()
    for i, line in enumerate(lines):
        for key in keys:
            if key in line:
                rest = line.split(key, 1)[1].lstrip("：: -—")
                if rest.strip():
                    return rest.strip()
                for nxt in lines[i + 1:]:
                    if nxt.strip() and not nxt.lstrip().startswith(("#", "-", "*", "|")):
                        return nxt.strip()
                    if nxt.lstrip().startswith(("-", "*", "|")):
                        return nxt.strip().lstrip("-*| ")
                return ""
    return None


def check_section(title: str, body: str, parent: str) -> list[str]:
    missing: list[str] = []
    for name, keys in FIELDS.items():
        content = _field_content(body, keys)
        if content is None:
            missing.append(f"{title}: 缺「{name}」")
            continue
        if not content.strip():
            missing.append(f"{title}: 「{name}」为空")
            continue
        if PLACEHOLDER.search(content):
            missing.append(f"{title}: 「{name}」是占位（{content[:30]}）")
            continue
        if name == "代码锚点":
            if "无" in content:
                # 只有 Ch1 理论章允许「无」；Ch2 起必须有 path:symbol
                if "Ch1" in parent or re.match(r"^\s*1[.、 ]", parent):
                    continue
                missing.append(f"{title}: Ch2 起「代码锚点」不能写「无」")
                continue
            if not ANCHOR_RE.search(content):
                missing.append(f"{title}: 「代码锚点」不是 [symbol](path) 或兼容形态（{content[:40]}）")
        elif len(re.sub(r"\s", "", content)) < 2:
            missing.append(f"{title}: 「{name}」内容过短")
    return missing


def parse_decl_table(rows: list[list[str] | str]) -> tuple[dict[str, dict[str, str]], list[str]]:
    """裁决 ⑤：构件声明逐章表格解析。返回 ({ChN: {列: 值}}, 错误)。

    rows 元素可以是原始管道行（str，markdown 表格行）或已分 cell 的 list。"""
    errs: list[str] = []
    out: dict[str, dict[str, str]] = {}
    if not rows:
        return out, ["构件声明表无数据行"]
    # 归一：管道行按 | 切分；去首尾空 cell（外沿管道产生）与空白。
    # （csv.reader 默认逗号切不开管道行——整行会变成单 cell。）
    norm = []
    for row in rows:
        cells = ([c.strip() for c in row.split("|")] if isinstance(row, str)
                 else [c.strip() for c in row])
        while cells and not cells[0]:
            cells.pop(0)
        while cells and not cells[-1]:
            cells.pop()
        if cells:
            norm.append(cells)
    if not norm:
        return out, ["构件声明表无数据行"]
    header = norm[0]
    # 表头归一：模板的列名带注解（「章首第一句（≤2 句角色）」）——去注解后比对，
    # 否则照模板写的大纲在自己门口 FAIL（loop-B P0-3）。
    want = ["Ch", "章首第一句", "小结", "术语候选", "失败对照"]
    header_canon = [re.sub(r"（[^）]*）", "", c) for c in header[:len(want)]]
    if header_canon != want:
        return out, [f"构件声明表头须为 {' | '.join(want)}（实测 {' | '.join(header[:5])}）"]
    for row in norm[1:]:
        vals = list(row)
        while len(vals) < len(want):
            vals.append("")
        ch = vals[0]
        if not re.fullmatch(r"Ch\d+", ch):
            errs.append(f"构件声明行 Ch 列非法：{ch!r}")
            continue
        if ch in out:
            errs.append(f"构件声明表 {ch} 重复行")
            continue
        out[ch] = dict(zip(want[1:], vals[1:]))
    return out, errs


def check_declarations(bs: list[tuple[str, str]]) -> list[str]:
    """构件前移：逐章表格（裁决 ⑤），缺一不可；只核声明存在与形式，不核章内小标题。"""
    import csv as _csv
    decl = [(t, b) for t, b in bs if any(k in t for k in DECL_KEYS)]
    if not decl:
        return ["缺全篇级「构件声明」表（Ch | 章首第一句 | 小结 | 术语候选 | 失败对照）"]
    body = decl[0][1]
    rows = [ln for ln in body.splitlines() if ln.strip().startswith("|")]
    rows = [r for r in rows if not re.match(r"^\|[\s:|-]+\|$", r)]
    parsed = [list(_csv.reader([r]))[0] for r in rows]
    out: list[str] = []
    vals: dict[str, str] = {}
    for name, keys in DECL_FIELDS.items():
        content = _field_content(body, keys)
        if content is None:
            out.append(f"构件声明缺「{name}」")
            continue
        if not content.strip() or PLACEHOLDER.search(content):
            out.append(f"构件声明「{name}」为空或占位")
            continue
        vals[name] = content.strip()
    if "章首第一句" in vals and len(re.sub(r"\s", "", vals["章首第一句"])) < 10:
        out.append("构件声明「章首第一句」过短（须一句散文，≤2 句）")
    chapters = set()
    for t, _ in bs:
        chapters.update(re.findall(r"Ch(\d+)", t))
    if "小结声明" in vals:
        v = vals["小结声明"]
        if not re.match(r"^(需要|不需要)\b", v):
            out.append("构件声明「小结声明」须以「需要」或「不需要」开头 + 一句理由")
        elif len(re.sub(r"[——\s：:]", "", v.split(" ", 1)[-1])) < 6:
            out.append("构件声明「小结声明」理由过短（须指名读者带走的结论）")
    if "术语候选" in vals:
        v = vals["术语候选"]
        if v != "无":
            n = len([x for x in re.split(r"[；;\n]", v) if x.strip()])
            if n > 8:
                out.append(f"构件声明「术语候选」超过 8 条（实测 {n}）")
    if "失败对照位置" in vals:
        v = vals["失败对照位置"]
        if v != "无":
            m = re.search(r"(?:Ch|§)(\d+)(?:\.\d+)?", v)
            if not m:
                out.append("构件声明「失败对照位置」须为 ChN.M / §N.M 或「无」")
            elif m.group(1) != "3":
                out.append("构件声明「失败对照位置」只允许 Ch3（失败对照只在设计章）")
            elif chapters and "3" not in chapters:
                out.append("构件声明「失败对照位置」指向 Ch3，但本大纲无 Ch3 节")
    return out


def check_decl_table(bs: list[tuple[str, str]]) -> list[str]:
    """裁决 ⑤：构件声明逐章表格（Ch | 章首第一句 | 小结 | 术语候选 | 失败对照）。

    取代全篇级四字段：逐章表达是 HungerG-D-04 的核心缺口（一份声明管两章
    表达不了「Ch1 要、Ch2 不要」）。表格存在时全篇级四字段不再要求。
    """
    import csv as _csv
    decl = [(t, b) for t, b in bs if any(k in t for k in DECL_KEYS)]
    if not decl:
        return ["缺全篇级「构件声明」表（Ch | 章首第一句 | 小结 | 术语候选 | 失败对照）"]
    body = decl[0][1]
    rows = [ln for ln in body.splitlines() if ln.strip().startswith("|")]
    rows = [r for r in rows if not re.match(r"^\|[\s:|-]+\|$", r)]
    # v2 双 P0（Iceman-B / HungerG-2）：csv.reader 按逗号切不开管道行——
    # 整行成单 cell，照模板写的合法逐章表在自己门口 FAIL（死锁）。
    # 原始管道行直接交 parse_decl_table（其管道切分 + 归一 + 表头注解兼容）。
    table, terrs = parse_decl_table(rows)
    errs: list[str] = list(terrs)
    if terrs:
        return errs

    chapters = set()
    for t_, _ in bs:
        chapters.update(re.findall(r"Ch(\d+)", t_))
    for ch in sorted(chapters, key=int):
        if f"Ch{ch}" not in table:
            errs.append(f"构件声明缺 Ch{ch} 行（逐章表格必须覆盖大纲的每个章）")

    for ch, vals in sorted(table.items(), key=lambda x: int(x[0][2:])):
        first = re.sub(r"\s", "", vals.get("章首第一句", ""))
        if len(first) < 10:
            errs.append(f"构件声明 {ch}「章首第一句」过短（须一句散文，≤2 句）")
        xj = vals.get("小结", "")
        if not re.match(r"^(需要|不需要)", xj):
            errs.append(f"构件声明 {ch}「小结」须以「需要」或「不需要」开头 + 一句理由")
        elif len(re.sub(r"[——\s：:（）()]", "", xj)) < 6:
            errs.append(f"构件声明 {ch}「小结」理由过短")
        terms = vals.get("术语候选", "")
        if terms != "无":
            n = len([x for x in re.split(r"[；;\n]", terms) if x.strip()])
            if n > 4:
                errs.append(f"构件声明 {ch}「术语候选」超过 4 条（逐章口径，实测 {n}）")
            for x in re.split(r"[；;\n]", terms):
                if x.strip() and x.strip() != "无" and "：" not in x and ":" not in x:
                    errs.append(f"构件声明 {ch} 术语候选须为「词：为何」形态：{x[:30]}")
                    break
        fail = vals.get("失败对照", "")
        if fail != "无":
            m = re.search(r"(?:Ch|§)(\d+)(?:\.\d+)?", fail)
            if not m:
                errs.append(f"构件声明 {ch}「失败对照」须为 ChN.M / §N.M 或「无」")
            elif m.group(1) != "3":
                errs.append(f"构件声明 {ch}「失败对照」只允许 Ch3（失败对照只在设计章）")
            elif "3" not in chapters:
                errs.append(f"构件声明 {ch}「失败对照」指向 Ch3，但本大纲无 Ch3 节")
    return errs


def check_text(text: str) -> list[str]:
    bs = blocks(text)
    essence = [(t, b) for t, b in bs if any(k in t for k in ESSENCE_KEYS)]
    missing: list[str] = []
    if not essence:
        missing.append("缺全篇级「本质 / 大纲原则 / 主线」块")
    elif not essence[0][1].strip():
        missing.append("「本质 / 大纲原则」块为空")
    # 裁决 ⑤：构件声明优先逐章表格（有表格行走表格校验，否则旧全篇级字段）。
    decl_body = next((b for t, b in bs if any(k in t for k in DECL_KEYS)), None)
    if decl_body is not None and any(
            ln.strip().startswith("|") and re.search(r"^\|\s*Ch\d+", ln.strip())
            for ln in decl_body.splitlines()):
        missing.extend(check_decl_table(bs))
    else:
        missing.extend(check_declarations(bs))
    section_count = 0
    for t, b in bs:
        if any(k in t for k in ESSENCE_KEYS):
            continue
        for st, sb in subsections(b):
            section_count += 1
            missing.extend(check_section(st, sb, t))
    if section_count == 0:
        # 允许表格形态：表头含四个字段名
        heads = [ln for ln in text.splitlines() if ln.strip().startswith("|")]
        header = heads[0] if heads else ""
        have = [name for name, keys in FIELDS.items() if any(k in header for k in keys)]
        if len(have) != len(FIELDS):
            missing.append("无节级四字段（既无 ### 节，也无四字段表头）")
    return missing


def run(path: Path) -> int:
    missing = check_text(path.read_text(encoding="utf-8"))
    if missing:
        print(f"[FAIL] {path}:")
        for m in missing:
            print(f"  - {m}")
        return 1
    print(f"outline-contract-check: PASS（{path}）")
    return 0


def self_test() -> int:
    good = """# Outline

## 本质

两份内存图必须收敛到同一个接收方视图；实现各异，语义同一。

## 构件声明

- 章首第一句：先给读者一个已知的对照，再进入同步异步的机制。
- 小结声明：需要 —— 三类数据与四条不变量是后续不重述的总纲。
- 术语候选：异常：同步错误；中断：异步通知
- 失败对照位置：无

## Ch1 大纲

### 1.0 中断模型

- 讲什么：同步 trap 与异步 IRQ 的区别。
- 学会什么：能判断一个事件是异常还是中断。
- 代码锚点：`os/kernel/src/clock.rs:fn clock_init`
- 教学要点：不讲函数名，先建概念模型。

### 1.1 时钟源

- 讲什么：三架构各有一个周期性通知源。
- 学会什么：说出三者共同承担的 OS 语义。
- 代码锚点：无（理论章）
- 教学要点：先给共同语义，再列机制差异。
"""
    good_table = """# Outline

## 大纲原则

先讲本质，再分节。

## 构件声明

- 章首第一句：本章回答哪些结论需要证据、哪些不能靠测试背书。
- 小结声明：不需要 —— 证据边界在正文展开，下一章不重述。
- 术语候选：无
- 失败对照位置：无

## Ch5 大纲

| 节 | 讲什么 | 学会什么 | 代码锚点 | 教学要点 |
|---|---|---|---|---|
| 5.1 | 证据边界 | 说出哪些结论不能靠测试通过背书 | `os/kernel/src/lib.rs:fn kmain` | 先给反例 |
"""
    bad_field = good.replace("- 教学要点：不讲函数名，先建概念模型。\n", "")
    bad_essence = good.replace("## 本质\n\n两份内存图必须收敛到同一个接收方视图；实现各异，语义同一。\n", "")
    bad_anchor = good.replace("`os/kernel/src/clock.rs:fn clock_init`", "待补")
    bad_empty = good.replace("两份内存图必须收敛到同一个接收方视图；实现各异，语义同一。", "")
    bad_no_ch1 = good.replace("## Ch1 大纲", "## Ch2 大纲")
    bad_no_decl = good.replace("## 构件声明", "## 别的块")
    bad_decl_field = good.replace("- 失败对照位置：无\n", "")
    bad_summary = good.replace("小结声明：需要 ——", "小结声明：也许 ——")
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        cases = {
            "good.md": good,
            "good_table.md": good_table,
            "bad_field.md": bad_field,
            "bad_essence.md": bad_essence,
            "bad_anchor.md": bad_anchor,
            "bad_empty.md": bad_empty,
            "bad_no_ch1.md": bad_no_ch1,
            "bad_no_decl.md": bad_no_decl,
            "bad_decl_field.md": bad_decl_field,
            "bad_summary.md": bad_summary,
        }
        for name, text in cases.items():
            (root / name).write_text(text, encoding="utf-8")
        if run(root / "good.md") != 0:
            print("self-test FAIL: 合规大纲被判红")
            return 1
        if run(root / "good_table.md") != 0:
            print("self-test FAIL: 表格形态大纲被判红")
            return 1
        for name in ("bad_field.md", "bad_essence.md", "bad_anchor.md", "bad_empty.md",
                     "bad_no_ch1.md", "bad_no_decl.md", "bad_decl_field.md", "bad_summary.md"):
            if run(root / name) == 0:
                print(f"self-test FAIL: {name} 未被拦截")
                return 1
    print("self-test PASS: 四字段 + 本质/本质/锚点/占位按新口径判定")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Workflow v4 大纲合同门")
    ap.add_argument("outline", nargs="?")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.outline:
        ap.print_help()
        return 2
    p = Path(args.outline)
    if not p.is_file():
        print(f"outline 不存在：{p}", file=sys.stderr)
        return 2
    return run(p)


if __name__ == "__main__":
    raise SystemExit(main())
