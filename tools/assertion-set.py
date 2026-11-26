#!/usr/bin/env python3
"""assertion-set.py — 断言集合比较（R-27：纯润色不失效）

把正文里的「可核对断言」抽成规范 token 集合：符号锚点 + 带单位数字 + 结论词。
只改措辞、不动这三类 token → 断言集合不变 → 视为纯润色，不触发失效；
锚点/数字/结论词任一变化 → 断言集合变化 → 按实质变更处理（保守策略）。

用法：
  python3 tools/assertion-set.py --sha <doc>                 # 打印 assertion_set_sha
  python3 tools/assertion-set.py --before <a> --after <b>    # 比较；exit 0=纯润色，1=变了
  python3 tools/assertion-set.py --before <a> --after <b> --json
  python3 tools/assertion-set.py --self-test
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

ANCHOR_RE = re.compile(
    r"[A-Za-z0-9_./-]+\.(?:rs|c|h|md|S|toml|yaml|yml):"
    r"(?:(?:fn|struct|enum|trait|type|const|static|mod|macro_rules!)\s+)?"
    r"[A-Za-z_][A-Za-z0-9_]*"
)
NUMBER_RE = re.compile(
    r"(?<![\w.])(\d+(?:\.\d+)?)\s*(个|条|字节|位|页|KB|MB|GiB|MiB|%|次|轮|行|槽|字段|项|位宽)"
)
CONCLUSION_RE = re.compile(r"必须|不得|不允许|保证|唯一|总是|永远|不能|不会|禁止|一定|只允许|只接受")
HEADING_RE = re.compile(r"^\s*#{1,6}\s+")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")


def canonical_lines(text: str) -> list[str]:
    """逐行抽规范 token；无 token 的行不算断言。"""
    out: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence or HEADING_RE.match(line):
            continue
        anchors = sorted(set(ANCHOR_RE.findall(line)))
        numbers = sorted(f"{m.group(1)}{m.group(2)}" for m in NUMBER_RE.finditer(line))
        conclusions = sorted(set(CONCLUSION_RE.findall(line)))
        if not (anchors or numbers or conclusions):
            continue
        out.append("anchors[" + ",".join(anchors) + "]"
                   "numbers[" + ",".join(numbers) + "]"
                   "conclusions[" + ",".join(conclusions) + "]")
    return out


def counter(text: str) -> collections.Counter[str]:
    return collections.Counter(canonical_lines(text))


def sha_of(text: str) -> str:
    c = counter(text)
    payload = "\n".join(f"{k}\t{v}" for k, v in sorted(c.items()))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def compare(before: str, after: str) -> dict:
    b = counter(before)
    a = counter(after)
    added = sorted((a - b).elements())
    removed = sorted((b - a).elements())
    return {
        "before_count": sum(b.values()),
        "after_count": sum(a.values()),
        "added": added,
        "removed": removed,
        "polish_only": not added and not removed,
        "assertion_set_sha_before": sha_of(before),
        "assertion_set_sha_after": sha_of(after),
    }


def self_test() -> int:
    before = """
内核在启动时复制 128 个槽的 `os/libs/minix-boot/src/kernel_info.rs:fn build_kernel_info`。
接收方必须保证内存图的每个字节都有来源。
"""
    paraphrase = """
启动时，内核会把 `os/libs/minix-boot/src/kernel_info.rs:fn build_kernel_info` 的 128 个槽复制过来。
内存图的每个字节都必须有来源，这一点由接收方保证。
"""
    fact_change = before.replace("128", "256")
    conclusion_change = before.replace("必须保证", "可以保证")
    anchor_change = before.replace("build_kernel_info", "build_handoff")

    ok = True
    if not compare(before, paraphrase)["polish_only"]:
        print("SELF-TEST FAIL: 纯措辞改写被判为断言变化")
        ok = False
    for name, text in (("数字", fact_change), ("结论词", conclusion_change), ("锚点", anchor_change)):
        if compare(before, text)["polish_only"]:
            print(f"SELF-TEST FAIL: {name}变化未触发失效")
            ok = False
    if sha_of(before) != sha_of(before + "\n这是一句不带锚点、数字或结论词的过渡句。\n"):
        print("SELF-TEST FAIL: 非断言段落影响了 assertion_set_sha")
        ok = False
    if ok:
        print("SELF-TEST OK assertion-set")
        return 0
    return 1


def main() -> int:
    ap = argparse.ArgumentParser(description="断言集合比较（纯润色不失效）")
    ap.add_argument("--sha", metavar="DOC")
    ap.add_argument("--before")
    ap.add_argument("--after")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if args.sha:
        p = Path(args.sha)
        if not p.is_file():
            sys.exit(f"assertion-set: 缺文件 {p}")
        print(sha_of(p.read_text(encoding="utf-8")))
        return 0
    if not (args.before and args.after):
        ap.print_help()
        return 2
    b = Path(args.before)
    a = Path(args.after)
    if not b.is_file() or not a.is_file():
        sys.exit(f"assertion-set: 缺文件 {b if not b.is_file() else a}")
    result = compare(b.read_text(encoding="utf-8"), a.read_text(encoding="utf-8"))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"before={result['before_count']} after={result['after_count']} "
              f"polish_only={result['polish_only']}")
        for x in result["added"]:
            print(f"+ {x}")
        for x in result["removed"]:
            print(f"- {x}")
    return 0 if result["polish_only"] else 1


if __name__ == "__main__":
    sys.exit(main())
