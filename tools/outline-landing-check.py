#!/usr/bin/env python3
"""outline-landing-check.py — 裁决 ⑤：大纲构件「需要」→ 正文落地的机械门。

大纲构件声明（逐章表格，outline-contract-check 解析）声明了每章的构件取舍：
  「需要」的构件正文必须落地（本门）；
  「不需要」的构件正文不得以任何名字保留其功能（editor/instructional 功能级清单）。

落地判据（机械代理，语义层由 editor/instructional 兜底）：
  小结=需要 → 章内后 40% 有小结/要点回顾类标题，且其后有 ≥3 行实质内容；
  术语候选 → 每个术语的「词」出现在章切片文本中；
  失败对照 → 声明 ChM.K 的章，其切片须含该节标题（只有 Ch3 可承载）。

用法：
  python3 tools/outline-landing-check.py --outline <outline.md> --chapter N --slice <slice.md>
  python3 tools/outline-landing-check.py --self-test
"""
from __future__ import annotations

import argparse
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OCC = ROOT / "tools" / "outline-contract-check.py"

_spec = importlib.util.spec_from_file_location("occ", OCC)
occ = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(occ)

SUMMARY_HEADING = re.compile(r"^#{1,6}[^#\n]*(?:小结|要点回顾|本章要点|本节小结)")
SUBSTANTIVE = re.compile(r"^(?!\s*$)(?!#{1,6}).{8,}")


def parse_outline_table(outline_text: str) -> tuple[dict[str, dict[str, str]], list[str]]:
    """从大纲文本解析构件声明逐章表格（复用 outline-contract-check 的解析）。"""
    bs = occ.blocks(outline_text)
    decl = [(t, b) for t, b in bs if any(k in t for k in occ.DECL_KEYS)]
    if not decl:
        return {}, ["大纲缺「构件声明」表"]
    body = decl[0][1]
    rows = [ln for ln in body.splitlines() if ln.strip().startswith("|")]
    rows = [r for r in rows if not re.match(r"^\|[\s:|-]+\|$", r)]
    if not rows:
        return {}, ["大纲构件声明不是逐章表格（须含 | ChN | 行）"]
    # 原始管道行直接交给 parse_decl_table（其管道切分 + 归一已修复）。
    return occ.parse_decl_table(rows)


def landing_errors(table: dict[str, dict[str, str]], chapter: int,
                   slice_text: str) -> list[str]:
    errs: list[str] = []
    ch = f"Ch{chapter}"
    row = table.get(ch)
    if row is None:
        errs.append(f"大纲构件声明缺 {ch} 行")
        return errs
    lines = slice_text.splitlines()
    n = len(lines)
    # 小结=需要 → 章内后 40% 有小结类标题 + 其后 ≥3 行实质内容
    if re.match(r"^需要", row.get("小结", "")):
        tail_start = int(n * 0.6)
        hit = next((i for i in range(tail_start, n)
                    if SUMMARY_HEADING.match(lines[i])), None)
        if hit is None:
            errs.append(f"{ch} 声明小结=需要，但章内后 40% 无小结/要点回顾类标题")
        else:
            after = [ln for ln in lines[hit + 1:] if SUBSTANTIVE.match(ln.strip())]
            if len(after) < 3:
                errs.append(f"{ch} 小结标题后实质内容不足 3 行（{len(after)}）")
            # v2 deepseek-B1：3 行纯废话=「功能不在但检测中」。锚点纪律的机械
            # 代理：小结须引用 ≥1 个本篇事实（数字或 path:symbol）。
            # 语义质量仍由 editor/instructional 兜底（机械门不判小结写得好不好）。
            if after and not any(
                    re.search(r"\d|\.(?:rs|c|h)\b|\.(?:rs|c|h):", ln) for ln in after[:5]):
                errs.append(f"{ch} 小结无任何数字/代码锚点引用"
                            "（机械代理：小结应引用本篇事实而非空话）")
    # 术语候选 → 每个术语的「词」出现在切片文本
    terms = row.get("术语候选", "无")
    if terms != "无":
        for x in re.split(r"[；;\n]", terms):
            x = x.strip()
            if not x or x == "无":
                continue
            word = re.split(r"[：:]", x, 1)[0].strip()
            if word and word not in slice_text:
                errs.append(f"{ch} 声明术语「{word}」未在正文出现（漏落地或漏教）")
    # 失败对照 → 声明 ChM.K 的章，其切片须含该节标题（只有 Ch3 可承载）
    fail = row.get("失败对照", "无")
    if fail != "无":
        m = re.search(r"(?:Ch|§)(\d+)(?:\.(\d+))?", fail)
        if m:
            sec = m.group(1) + (f".{m.group(2)}" if m.group(2) else "")
            if not re.search(rf"(?m)^#{{1,6}}[^#\n]*\b{re.escape(sec)}\b", slice_text):
                errs.append(f"{ch} 声明失败对照 {fail}，但切片无该节标题")
    return errs


def self_test() -> int:
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        outline = Path(td) / "outline.md"
        outline.write_text("""# Outline

## 构件声明

| Ch | 章首第一句 | 小结 | 术语候选 | 失败对照 |
|----|----------|------|---------|---------|
| Ch3 | 失败对照章 | 需要 | 异常：同步错误 | Ch3.2 |
""", encoding="utf-8")
        table, terrs = parse_outline_table(outline.read_text(encoding="utf-8"))
        if terrs or "Ch3" not in table:
            print("outline-landing-check: SELF-TEST FAIL（表格解析）", terrs)
            return 1
        # 正例：小结在后 40% + 术语出现 + 失败对照节存在
        slice_ok = ("## 3.1 设计\n\n异常与中断的对照设计。\n" + "正文。\n" * 30
                    + "## 3.2 失败对照\n\n" + "实质内容一行。\n" * 5
                    + "## 3.3 小结\n\n" + "本章 3 类数据与 4 条不变量。\n" * 5)
        slice_file = Path(td) / "ch3.md"
        slice_file.write_text(slice_ok, encoding="utf-8")
        if landing_errors(table, 3, slice_file.read_text(encoding="utf-8")):
            print("outline-landing-check: SELF-TEST FAIL（正例被判红）")
            return 1
        # 负例 1：小结=需要 但后 40% 无小结标题
        bad1 = slice_ok.replace("## 3.3 小结", "## 3.3 其他")
        if not landing_errors(table, 3, bad1):
            print("outline-landing-check: SELF-TEST FAIL（无小结标题未被抓）")
            return 1
        # 负例 2：声明术语未出现
        tbl2 = {k: dict(v) for k, v in table.items()}
        tbl2["Ch3"]["术语候选"] = "页表：地址翻译"
        if not any("页表" in e for e in landing_errors(tbl2, 3, bad1)):
            print("outline-landing-check: SELF-TEST FAIL（漏术语未被抓）")
            return 1
    print("outline-landing-check: SELF-TEST OK")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="大纲构件落地门（裁决 ⑤）")
    ap.add_argument("--outline", default="")
    ap.add_argument("--chapter", type=int, default=0)
    ap.add_argument("--slice", default="")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.outline or not args.slice or not args.chapter:
        ap.print_help()
        return 2
    opath = Path(args.outline)
    if not opath.is_file():
        # P1-3（loop-C）：大纲被删 ≠ legacy 跳过——git 历史里存在过 = 被删 = 拒
        #（防「删大纲文件静默跳过落地门」）；从未入库 = WARN（无大纲的流程/夹具）。
        hist = subprocess.run(["git", "log", "--oneline", "--", args.outline],
                              capture_output=True, text=True)
        if hist.returncode == 0 and hist.stdout.strip():
            print(f"[FAIL] 大纲文件被删除（git 历史存在）：{args.outline}——落地门不可跳过")
            return 1
        print("[WARN] outline-landing-check: 大纲不存在（从未入库），构件落地门跳过")
        return 0
    text = opath.read_text(encoding="utf-8")
    table, terrs = parse_outline_table(text)
    # legacy 大纲（无逐章表格）→ WARN 跳过：落地门只对表格化大纲强制。
    # （X 口径下存量迁移由重跑完成——重跑的大纲必然是新表格。）
    if terrs and any("不是逐章表格" in e or "缺「构件声明」表" in e for e in terrs):
        print(f"[WARN] outline-landing-check: legacy 大纲无逐章构件表，落地门跳过")
        return 0
    if terrs:
        for e in terrs:
            print(f"[FAIL] {e}")
        return 1
    errs = landing_errors(table, args.chapter, Path(args.slice).read_text(encoding="utf-8"))
    if errs:
        for e in errs:
            print(f"[FAIL] {e}")
        return 1
    print(f"outline-landing-check: PASS（Ch{args.chapter} 构件落地）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
