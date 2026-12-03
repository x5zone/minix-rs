#!/usr/bin/env python3
"""chapter-brief-check.py — 审查 brief 与 tools/wf 报告合同的一致性检查

检查 `prompt/briefs/*.md`：
- tools/wf 实际使用的 19 份角色 brief 都声明「报告格式以派发提示末尾的模板为准」，
  且不再带旧输出头（DOC / VERDICT / HARD-REJECTIONS / INPUT-SHA256 …）；
- 大纲两视角、六视角、reader-b 的输入限定与固定节名仍在（防误删）。

为什么不再要求固定输出头：tools/wf 的报告只有 `DISPATCH-ID` + `## Findings` + `## Verdicts`，
派发身份、必读哈希与隔离由读回执和账本核对。brief 里再写一份旧输出头，评审者就要在两套
格式之间猜，猜错的那套会让整份报告作废（详见 tools/wf/README.md「报告合同」）。
"""
from __future__ import annotations

import argparse
import re
import sys
import tempfile
from pathlib import Path

FORMAT_LINE = "报告格式以派发提示末尾的模板为准"

# tools/wf table.py 实际使用的 19 份角色 brief；只对这些文件要求新合同。
WF_ROLE_BRIEFS = (
    "scope-auditor.md", "fact-auditor.md",
    "instructional-outline.md", "editor-outline.md", "reader-b.md",
    "beginner-me.md", "g18.md", "editor.md", "navigator.md", "reference.md",
    "instructional.md",
    "design-review.md", "code-correctness.md", "test-audit.md", "design-subtraction.md",
    "design-critic.md", "ch5-test-claims.md", "mapping-auditor.md", "content-checker.md",
)
OUTLINE_ROLES = ("instructional-outline.md", "editor-outline.md")
OUTLINE_INPUTS = ("大纲", "fact", "主线", "节号")
SIX_VIEW_INPUTS = ("本章切片", "本章契约", "上一章", "scope")
READER_B_INPUTS = ("outline", "fact", "主线")
READER_B_SECTIONS = ("盲重建", "我重建的结构", "与实际节序的对比", "大纲读者问句", "本章越界")
REQUIRED_ROLES = ("beginner-me.md", "g18.md", "editor.md", "navigator.md", "instructional.md", "reader-b.md")
REFERENCE_ROLES = ("reference.md", "efficiency.md")
OLD_HEADER = re.compile(
    r"(?m)^\s*(?:[-*]\s*)?(DOC|CHAPTER|INPUT-SHA256|DOC-SHA256|CODE-SHA256|CODE-ACTION|"
    r"REVIEWER-MODEL|ISOLATION|HARD-REJECTIONS|MUST-ITEMS|VERDICT|DESIGN-VERDICT|"
    r"STRUCTURE-VERDICT|PROMPT-SHA|SCOPE)\s*:")


def check_dir(d: Path) -> list[str]:
    errs: list[str] = []
    names = {f.name for f in d.glob("*.md")}
    if not names:
        return [f"{d} 下没有 brief"]
    for role in REQUIRED_ROLES:
        if role not in names:
            errs.append(f"缺角色 brief：{role}")
    if not any(r in names for r in REFERENCE_ROLES):
        errs.append("缺效率读者 brief（reference.md 或 efficiency.md）")
    if any(r in names for r in OUTLINE_ROLES):
        for role in OUTLINE_ROLES:
            if role not in names:
                errs.append(f"缺大纲 brief：{role}")
    for name in WF_ROLE_BRIEFS:
        f = d / name
        if not f.is_file():
            errs.append(f"缺角色 brief：{name}")
            continue
        text = f.read_text(encoding="utf-8")
        if FORMAT_LINE not in text:
            errs.append(f"{name} 缺报告格式声明（应为「{FORMAT_LINE}」）")
        m = OLD_HEADER.search(text)
        if m:
            errs.append(f"{name} 仍带旧输出头 {m.group(1)}，与 tools/wf 报告合同冲突")
        if name in OUTLINE_ROLES:
            for token in OUTLINE_INPUTS:
                if token not in text:
                    errs.append(f"{name} 缺输入/判据：{token}")
            continue
        if name == "reader-b.md":
            for sec in READER_B_SECTIONS:
                if sec not in text:
                    errs.append(f"reader-b.md 缺节：{sec}")
            for token in READER_B_INPUTS:
                if token not in text:
                    errs.append(f"reader-b.md 缺输入限定：{token}")
        elif name in REQUIRED_ROLES or name in REFERENCE_ROLES:
            for token in SIX_VIEW_INPUTS:
                if token not in text:
                    errs.append(f"{name} 缺输入限定：{token}")
    return errs


def _good_brief(name: str) -> str:
    """一份合规的角色 brief：新合同声明 + 该角色必须保留的输入限定/节名。"""
    text = FORMAT_LINE + "\n"
    if name in OUTLINE_ROLES:
        return text + " ".join(OUTLINE_INPUTS) + "\n"
    if name == "reader-b.md":
        return text + " ".join(READER_B_SECTIONS) + "\n" + " ".join(READER_B_INPUTS) + "\n"
    if name in REQUIRED_ROLES or name in REFERENCE_ROLES:
        return text + " ".join(SIX_VIEW_INPUTS) + "\n"
    return text


def _expect(tag: str, d: Path, needle: str) -> bool:
    errs = check_dir(d)
    if any(needle in e for e in errs):
        return True
    print(f"self-test FAIL: {tag} 未被拦截；实测 {errs or '全绿'}", file=sys.stderr)
    return False


def self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        for name in WF_ROLE_BRIEFS:
            (d / name).write_text(_good_brief(name), encoding="utf-8")
        if check_dir(d):
            print("self-test FAIL: 19 份合规 brief 被判红", file=sys.stderr)
            return 1
        good = {n: _good_brief(n) for n in WF_ROLE_BRIEFS}

        def restore(*names: str) -> None:
            for n in names:
                (d / n).write_text(good[n], encoding="utf-8")

        # 负例 1：旧输出头（裸行与列表项两种写法）
        (d / "editor.md").write_text(good["editor.md"] + "VERDICT: PASS\n", encoding="utf-8")
        if not _expect("旧输出头 VERDICT", d, "editor.md 仍带旧输出头 VERDICT"):
            return 1
        (d / "editor.md").write_text(good["editor.md"] + "- INPUT-SHA256: abcd\n", encoding="utf-8")
        if not _expect("旧输出头 INPUT-SHA256", d, "editor.md 仍带旧输出头 INPUT-SHA256"):
            return 1
        restore("editor.md")
        # 负例 2：缺报告格式声明
        (d / "test-audit.md").write_text("任务：审测试。\n", encoding="utf-8")
        if not _expect("缺报告格式声明", d, "test-audit.md 缺报告格式声明"):
            return 1
        restore("test-audit.md")
        # 负例 3：reader-b 缺节 / 缺输入限定
        (d / "reader-b.md").write_text(
            FORMAT_LINE + "\n我重建的结构 与实际节序的对比 大纲读者问句 本章越界\n"
            "outline fact 主线\n", encoding="utf-8")
        if not _expect("reader-b 缺节", d, "reader-b.md 缺节：盲重建"):
            return 1
        (d / "reader-b.md").write_text(
            FORMAT_LINE + "\n" + " ".join(READER_B_SECTIONS) + "\n" + "fact 主线\n", encoding="utf-8")
        if not _expect("reader-b 缺 outline", d, "reader-b.md 缺输入限定：outline"):
            return 1
        restore("reader-b.md")
        # 负例 4：navigator 缺 scope / 本章契约
        (d / "navigator.md").write_text(FORMAT_LINE + "\n本章切片 本章契约 上一章\n", encoding="utf-8")
        if not _expect("navigator 缺 scope", d, "navigator.md 缺输入限定：scope"):
            return 1
        (d / "navigator.md").write_text(FORMAT_LINE + "\n本章切片 上一章 scope\n", encoding="utf-8")
        if not _expect("navigator 缺本章契约", d, "navigator.md 缺输入限定：本章契约"):
            return 1
        restore("navigator.md")
        # 负例 5：大纲视角缺输入/判据
        (d / "instructional-outline.md").write_text(FORMAT_LINE + "\n大纲 fact 主线\n", encoding="utf-8")
        if not _expect("大纲缺节号", d, "instructional-outline.md 缺输入/判据：节号"):
            return 1
        restore("instructional-outline.md")
        # 负例 6：缺一份 wf 角色 brief
        (d / "mapping-auditor.md").unlink()
        if not _expect("缺角色 brief", d, "缺角色 brief：mapping-auditor.md"):
            return 1
        # 非列表项的短标签（如 brief 正文里的「VERDICT」说明文字）不算旧输出头
        (d / "mapping-auditor.md").write_text(FORMAT_LINE + "\n正文提到 VERDICT 不是输出头。\n",
                                              encoding="utf-8")
        if check_dir(d):
            print("self-test FAIL: 正文里的普通说明被判成旧输出头", file=sys.stderr)
            return 1
    print(f"self-test PASS: {len(WF_ROLE_BRIEFS)} 份 wf 角色 brief 的报告合同声明、旧输出头拦截、"
          "大纲/六视角/reader-b 的输入限定")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("dir", nargs="?")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.dir:
        ap.print_help()
        return 2
    d = Path(args.dir)
    if not d.is_dir():
        print(f"目录不存在：{d}", file=sys.stderr)
        return 2
    errs = check_dir(d)
    for e in errs:
        print(f"[FAIL] {e}")
    if errs:
        return 1
    print(f"chapter-brief-check: PASS（{d}）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
