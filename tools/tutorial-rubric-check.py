#!/usr/bin/env python3
"""tutorial-rubric-check.py — Workflow v4 教程 rubric（TR-0/4/5/6）

规则源：`prompt/review-rules/` 的 L1 文档包（P3 落）；依据 R-18/R-29 与 plan §2.11.1。

判据（每个 `## ` 章；`参见/附录/索引/参考文献` 与 <20 行章豁免）：
  TR-0 问题入口  章内第一个非空内容必须是散文段落（非列表/表格/围栏代码），实义字符 ≥20；
                 位置在章标题之后、第一个 ### 之前。删掉旧「#### 问题入口」标签通路；两条负例：
                 (a) 章首是目录复述（同一段出现 ≥3 个节号）；
                 (b) 与上一章问题入口的最长公共子串 ≥20 字。
  TR-3 最小示例  不在强制集（R-29 裁决二：从所有章节删除）。本工具不再要求。
  TR-4 失败对照  只对 Ch3（设计决策章）强制；其他章不要求，也不因出现而判红。
  TR-5 小结      WARN。Ch4 超过 1 条 bullet → WARN；Ch6 传统小结且无路由表 → WARN；
                 其余章无小结 → WARN。
  TR-6 术语      WARN。行内首次定义为主（`**词**：...`），文档级 `## 术语索引` 可选；
                 无行内定义且无索引 → 文档级 WARN；章末术语表 → WARN（不是主形态）。
不因篇幅长或小节多判红/判 WARN：深度与篇幅由 brief 判，门只查结构形状。。

用法：
  python3 tools/tutorial-rubric-check.py <doc>
  python3 tools/tutorial-rubric-check.py <doc> --report   # 只报告，不 exit 1
  python3 tools/tutorial-rubric-check.py --self-test
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

CHAPTER_RE = re.compile(r"^##\s+(.+)$", re.MULTILINE)
SUB_RE = re.compile(r"^#{3,4}\s+(.+)$", re.MULTILINE)
SKIP_TITLE = re.compile(r"参见|附录|索引|参考文献|后记|致谢")
PATTERNS = {
    "TR-4": re.compile(r"如果|失败|反例|错误做法|常见错误|反向|反推|否则|会坏|出错"),
    "TR-5": re.compile(r"小结|总结|本章要点|要点回顾"),
    "TR-6": re.compile(r"术语|名词表"),
}
BAD_OPENERS = ("-", "*", "+", "|", "```", "~~~")
PLACEHOLDER = re.compile(r"^\s*[（(]\s*空\s*[）)]\s*$")
FENCE_OPEN_RE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
FENCE_CLOSE_RE = re.compile(r"^\s*(`{3,}|~{3,})\s*$")
TERM_INLINE_RE = re.compile(r"\*\*[^*\n]{2,24}\*\*\s*[：:—-]")
SECTION_REF_RE = re.compile(r"(?<!\d)(\d+\.\d+)(?!\d)|第[一二三四五六七八九十]+节")
DOC_INDEX_RE = re.compile(r"术语索引")


def split_chapters(text: str) -> list[tuple[str, str]]:
    """围栏感知的 `## ` 切章；围栏里的 `##` 不算章。"""
    lines = text.splitlines(keepends=True)
    marks: list[tuple[int, str]] = []
    ch = None
    ln = 0
    off = 0
    for line in lines:
        if ch is None:
            m = FENCE_OPEN_RE.match(line)
            if m:
                ch = m.group(1)[0]
                ln = len(m.group(1))
            elif re.match(r"^##\s+", line):
                marks.append((off, line[2:].strip()))
        else:
            m = FENCE_CLOSE_RE.match(line)
            if m and m.group(1)[0] == ch and len(m.group(1)) >= ln:
                ch = None
        off += len(line)
    out: list[tuple[str, str]] = []
    for i, (pos, title) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else len(text)
        nl = text.find("\n", pos)
        body_start = nl + 1 if nl >= 0 else len(text)
        out.append((title, text[body_start:end]))
    return out


def subsection_bodies(chapter: str) -> list[tuple[str, str]]:
    marks = list(SUB_RE.finditer(chapter))
    out: list[tuple[str, str]] = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(chapter)
        out.append((m.group(1).strip(), chapter[m.end():end]))
    return out


def _meaningful_len(text: str) -> int:
    lines = [ln for ln in text.splitlines() if not PLACEHOLDER.match(ln)]
    return len(re.sub(r"\s+", "", "\n".join(lines)))


def _opening(body: str) -> str:
    """章首第一个非空内容；属于列表/表格/代码/任何标题（含 ####）或直接进子节则返回空串。"""
    lines = body.splitlines()
    first_sub = next((i for i, ln in enumerate(lines) if re.match(r"^#{3,4}\s+", ln)), len(lines))
    first = next((i for i in range(first_sub) if lines[i].strip()), None)
    if first is None:
        return ""
    if lines[first].strip().startswith(BAD_OPENERS) or lines[first].strip().startswith("#"):
        return ""
    chunk = "\n".join(ln for ln in lines[first:first_sub] if ln.strip())
    chunk = re.sub(r"^\s*>\s?", "", chunk, flags=re.MULTILINE)
    return chunk.strip()


def _tr0_error(opening: str) -> str | None:
    if not opening:
        return "TR-0（章首没有问题入口段落；不再接受 #### 问题入口 标签通路）"
    if _meaningful_len(opening) < 20:
        return "TR-0（问题入口不足 20 实义字符）"
    if len(set(SECTION_REF_RE.findall(opening))) >= 3:
        return "TR-0（章首是目录复述：单段出现 ≥3 个节号）"
    return None


def _lcs_len(a: str, b: str) -> int:
    """最长公共子串长度；输入截断到 1500 字，避免长段 O(n*m) 爆。"""
    a = re.sub(r"\s+", "", a)[:1500]
    b = re.sub(r"\s+", "", b)[:1500]
    if not a or not b:
        return 0
    prev = [0] * (len(b) + 1)
    best = 0
    for ca in a:
        cur = [0] * (len(b) + 1)
        for j, cb in enumerate(b, 1):
            if ca == cb:
                cur[j] = prev[j - 1] + 1
                if cur[j] > best:
                    best = cur[j]
        prev = cur
    return best


def _chapter_no(title: str, fallback: int) -> int:
    m = re.match(r"^(\d+)", title.strip())
    return int(m.group(1)) if m else fallback


def check_chapter(title: str, body: str, chapter_no: int,
                  duplicate_opening: bool) -> tuple[list[str], list[str]]:
    missing: list[str] = []
    warns: list[str] = []
    opening = _opening(body)
    tr0 = _tr0_error(opening)
    if tr0:
        missing.append(tr0)
    if duplicate_opening:
        missing.append("TR-0（与上一章问题入口重复 ≥20 字）")

    subs = subsection_bodies(body)
    have: dict[str, tuple[str, str] | None] = {k: None for k in PATTERNS}
    for k, pat in PATTERNS.items():
        for st, sb in subs:
            if pat.search(st):
                have[k] = (st, sb)
                break

    # TR-4：只对 Ch3 强制
    if chapter_no == 3:
        if have["TR-4"] is None:
            missing.append("TR-4（Ch3 必须有失败对照）")
        elif _meaningful_len(have["TR-4"][1]) < 20:
            missing.append("TR-4（失败对照正文不足 20 字或只有占位）")

    # TR-5：WARN，逐章判形态
    if have["TR-5"] is None:
        warns.append("TR-5（本章无小结；逐章判定）")
    else:
        items = [
            ln for ln in have["TR-5"][1].splitlines()
            if re.match(r"^\s*(?:[-*]|\d+[.)])\s+\S", ln)
        ]
        if chapter_no == 4 and len(items) > 1:
            warns.append(f"TR-5（Ch4 小结有 {len(items)} 条 bullet；应收成一句）")
        if chapter_no == 6 and len(items) > 3 and "|" not in have["TR-5"][1]:
            warns.append(f"TR-5（Ch6 小结有 {len(items)} 条 bullet 且无路由表）")

    # TR-6：WARN；行内定义为主
    if not TERM_INLINE_RE.search(body) and have["TR-6"] is not None:
        warns.append("TR-6（章末术语表不是主形态；应用行内首次定义）")
    # 文档级无行内定义且无术语索引的 WARN 在 run() 统一打印

    return missing, warns


def long_paragraph_warnings(chapter: str) -> list[str]:
    """报告项：单段 >500 实义字符。跳过标题/列表/表格/围栏代码。"""
    warns: list[str] = []
    in_fence = False
    block: list[str] = []
    for line in chapter.splitlines() + [""]:
        stripped = line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if not stripped:
            if block:
                text = "".join(block)
                if (not re.match(r"^(?:[-*+]|\d+[.)]|\||<|>)", text)
                        and _meaningful_len(text) > 500):
                    warns.append(text[:36] + "…")
                block = []
            continue
        if re.match(r"^#{1,6}\s+", stripped) or re.match(r"^(?:[-*+]|\d+[.)]|\|)", stripped):
            if block:
                block = []
            continue
        block.append(stripped)
    return warns


def run(doc: Path, report_only: bool) -> int:
    text = doc.read_text(encoding="utf-8")
    chapters = split_chapters(text)
    checked: list[tuple[str, str, int]] = []
    short = 0
    for title, body in chapters:
        if SKIP_TITLE.search(title):
            continue
        checked.append((title, body, _chapter_no(title, len(checked) + 1)))

    openings = [_opening(body) for _, body, _ in checked]
    duplicate = [False] * len(checked)
    for i in range(1, len(checked)):
        if openings[i - 1] and openings[i] and _lcs_len(openings[i - 1], openings[i]) >= 20:
            duplicate[i] = True

    failures = 0
    warn_count = 0
    doc_has_inline_term = any(TERM_INLINE_RE.search(body) for _, body, _ in checked)
    doc_has_index = any(DOC_INDEX_RE.search(t) for t, _ in chapters)
    for i, (title, body, chapter_no) in enumerate(checked):
        missing, warns = check_chapter(title, body, chapter_no, duplicate[i])
        nlines = len(body.splitlines())
        # 篇幅/小节密度不再判 WARN：作者要求讲透，深度由 brief 与人工审阅判。
        pass
        for w in warns:
            print(f"[WARN] {title}: {w}")
            warn_count += 1
        if missing:
            failures += 1
            print(f"[FAIL] {title}: 缺 " + "；".join(missing))
    if not doc_has_inline_term and not doc_has_index:
        print(f"[WARN] {doc.name}: TR-6（全文无行内术语定义，也无 ## 术语索引；WARN）")
        warn_count += 1
    print(f"tutorial-rubric-check: 检查 {len(checked)} 章，{failures} 章缺项，"
          f"{warn_count} 条 WARN"
          + (f"，{short} 章因过短跳过" if short else "") + f"（{doc}）")
    if report_only:
        return 0
    if not checked:
        print("tutorial-rubric-check: 没有可判定章（均被跳过）", file=sys.stderr)
        return 2
    return 1 if failures else 0


def _filler(sentence: str, n: int = 22) -> str:
    return "\n".join([sentence] * n)


def self_test() -> int:
    import tempfile

    good = f"""# 好教程

## 1. 概述

{_filler("内核接手时先要看清引导器留下的数据，再决定哪些必须带走。")}
读者从这里建立本篇的问题模型。

## 2. C 实现

{_filler("Minix3 的 C 路径把同一件事拆成引导器声明、内核复制、内存账三步。")}

## 3. 设计决策

{_filler("Rust 侧重新设计接收方的边界，先固定所有权，再决定两条入口路径。")}
### 失败对照

如果不先把接收侧的所有权固定下来，两条路径会各自保留一份视图，交接完成后无法判断哪份是权威来源。

## 4. 实现

{_filler("实现按准备、退出固件服务、交接三段排列，接收侧最终都汇入同一个结构。")}
### 小结

本章把设计落到两条入口路径与六个落地区，执行序见 §4.2.1。
"""
    no_components = good.replace("## 4. 实现", "## 4. 实现").replace(
        "### 小结\n\n本章把设计落到两条入口路径与六个落地区，执行序见 §4.2.1。", "")
    bad_opening = f"""# 坏开场

## 1. 概述

- 第一条
- 第二条
{_filler("后面补了很多说明文字，但章首仍然是清单。")}

## 3. 设计决策

{_filler("设计章第一段先说清楚问题，再给取舍。")}
### 失败对照

如果不先固定所有权，两条路径会各自保留一份视图，交接后无法判断哪份权威。
"""
    bad_dir = f"""# 目录复述

## 1. 概述

本章回答三个问题：6.1 讲失败模式，6.2 是诊断信号，6.3 列可复制命令。
{_filler("后面补了很多说明文字，但章首仍然是目录复述。")}

## 3. 设计决策

{_filler("设计章第一段先说清楚问题，再给取舍。")}
### 失败对照

如果不先固定所有权，两条路径会各自保留一份视图，交接后无法判断哪份权威。
"""
    bad_ch3 = f"""# 缺失败对照

## 1. 概述

{_filler("内核接手时先要看清引导器留下的数据，再决定哪些必须带走。")}

## 3. 设计决策

{_filler("设计章第一段先说清楚问题，再给取舍，但没有失败对照。")}
"""
    dup = "内核接手时只有引导器留下的数据，哪些必须带走，哪些可以留在原地。"
    bad_dup = f"""# 跨章重复

## 1. 概述

{dup}
{_filler("第一章程首的其余说明文字，保持足够长度。")}

## 2. C 实现

{dup}
{_filler("第二章重复了同一句问题入口，长度足够触发重复判定。")}

## 3. 设计决策

{_filler("设计章第一段先说清楚问题，再给取舍。")}
### 失败对照

如果不先固定所有权，两条路径会各自保留一份视图，交接后无法判断哪份权威。
"""
    bad_tag = f"""# 标签通路

## 1. 概述

#### 问题入口

读者第一次读到这里，但章首是标签而不是散文段落。
{_filler("后面补了一些说明文字。")}

## 3. 设计决策

{_filler("设计章第一段先说清楚问题，再给取舍。")}
### 失败对照

如果不先固定所有权，两条路径会各自保留一份视图，交接后无法判断哪份权威。
"""

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        fixtures = {
            "good.md": good,
            "no_components.md": no_components,
            "bad_opening.md": bad_opening,
            "bad_dir.md": bad_dir,
            "bad_ch3.md": bad_ch3,
            "bad_dup.md": bad_dup,
            "bad_tag.md": bad_tag,
        }
        for name, text in fixtures.items():
            (root / name).write_text(text, encoding="utf-8")
        if run(root / "good.md", False) != 0:
            print("self-test FAIL: 合规文档被判红")
            return 1
        if run(root / "no_components.md", False) != 0:
            print("self-test FAIL: 无最小示例/小结/术语的文档被判红（TR-3/5/6 已移出强制集）")
            return 1
        for name in ("bad_opening.md", "bad_dir.md", "bad_ch3.md", "bad_dup.md", "bad_tag.md"):
            if run(root / name, False) == 0:
                print(f"self-test FAIL: {name} 未被拦截")
                return 1
    print("self-test PASS: 问题入口/Ch3 失败对照/跨章重复按新口径判定；"
          "最小示例/小结/术语不再强制")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Workflow v4 教程 rubric 检测器")
    ap.add_argument("doc", nargs="?")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.doc:
        ap.print_help()
        return 2
    return run(Path(args.doc), args.report)


if __name__ == "__main__":
    sys.exit(main())
