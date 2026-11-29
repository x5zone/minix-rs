#!/usr/bin/env python3
"""test-claim-check.py — Ch5「机制 → 测试函数 → 断言」机械校验（R-21）

Ch5 的核心是「为了保证机制，必须的测试是哪些」。仅对账测试名存在不够：
测试可能只调用而不断言。本工具做第一层机械校验：
  1. Ch5 有一张「机制 | 测试函数 | 断言」表；
  2. 每个测试函数在 .rs 里存在；
  3. 函数体（含上方属性）至少有一个断言（assert!/assert_eq!/assert_ne!/debug_assert!/
     should_panic）；
  4. 表里的断言关键词出现在断言行或测试名/属性里。
语义层（断言真的证明了该机制）由 `prompt/briefs/ch5-test-claims.md` 判定；
报告要写明这个边界。

用法：
  python3 tools/test-claim-check.py --doc <doc> --root <repo>
  python3 tools/test-claim-check.py --doc <doc> --root <repo> --json
  python3 tools/test-claim-check.py --self-test
"""
from __future__ import annotations
import argparse
import json
import os
import re
import sys
import tempfile
from pathlib import Path

CHAPTER_RE = re.compile(r"^##\s+(.+)$", re.MULTILINE)
TABLE_ROW_RE = re.compile(r"^\s*\|.*\|\s*$")
ASSERT_RE = re.compile(r"assert!|assert_eq!|assert_ne!|debug_assert!|should_panic")
FN_RE = re.compile(r"\bfn\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(")


def ch5_body(doc: str) -> str | None:
    marks = list(CHAPTER_RE.finditer(doc))
    for i, m in enumerate(marks):
        title = m.group(1)
        if "测试" in title or re.match(r"^\s*5[.、 ]", title):
            start = m.end()
            end = marks[i + 1].start() if i + 1 < len(marks) else len(doc)
            return doc[start:end]
    return None


def parse_claims(body: str) -> tuple[list[tuple[str, str, str]], str | None]:
    rows = [ln for ln in body.splitlines() if TABLE_ROW_RE.match(ln)]
    if len(rows) < 3:
        return [], "Ch5 无「机制 | 测试函数 | 断言」表（至少表头+分隔+一行）"
    header = [c.strip() for c in rows[0].strip().strip("|").split("|")]
    i_mech = i_test = None
    i_assert = None
    try:
        i_mech = next(i for i, h in enumerate(header) if "机制" in h)
        i_test = next(i for i, h in enumerate(header) if "测试" in h)
        i_assert = next((i for i, h in enumerate(header) if "断言" in h), None)
    except StopIteration:
        # 兼容旧 Ch5 形态「不变量 | 宿主证据 | 真机证据 | 不证明什么」
        if any("不变量" in h for h in header) and any("宿主证据" in h for h in header):
            i_mech = next(i for i, h in enumerate(header) if "不变量" in h)
            i_test = next(i for i, h in enumerate(header) if "宿主证据" in h)
        else:
            return [], f"Ch5 表头缺「机制/测试」列：{header}"
    claims: list[tuple[str, str, str]] = []
    for row in rows[2:]:
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if len(cells) <= max(i_mech, i_test):
            continue
        mech = cells[i_mech]
        test_cell = cells[i_test]
        assertion = ""
        if i_assert is not None and i_assert < len(cells):
            assertion = re.sub(r"`", "", cells[i_assert]).strip()
        names = re.findall(r"`([A-Za-z_][A-Za-z0-9_]*)`", test_cell)
        if not names:
            names = re.findall(r"\b([a-z_][a-z0-9_]*_[a-z0-9_]+)\b", test_cell)
        for name in names:
            # 类型/枚举/常量（首字母大写或含大写）不是测试函数名
            if name[0].isupper() or re.search(r"[A-Z]", name):
                continue
            claims.append((mech, name, assertion))
    if not claims:
        return [], "Ch5 表无有效数据行（找不到测试函数名）"
    return claims, None


SKIP_DIRS = {"target", ".git", "vendor", "tmp", "node_modules", ".venv", "__pycache__"}


def source_files(root: Path, suffix: str):
    """Yield files under root, pruning heavy/irrelevant dirs during traversal.

    rglob walks every entry before we filter, so with a large tmp/ tree the
    tool can exceed the 120s evidence-replay timeout. Prune at traversal time.
    """
    for base, dirs, files in os.walk(root):
        rel = Path(base).relative_to(root)
        parts = set(rel.parts)
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        # also prune when any ancestor is skipped
        if parts & SKIP_DIRS:
            dirs[:] = []
            continue
        for f in files:
            if f.endswith(suffix):
                yield Path(base) / f


def find_fn(root: Path, name: str) -> tuple[Path, int, str] | None:
    # tmp/ 里可能有跨评审克隆的旧版源码；若参与扫描，find_fn 会命中过期副本
    # （无断言）而误判当前源码的测试声称。只校验仓库真实源码（遍历期剪枝）。
    for p in source_files(root, ".rs"):
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        m = re.search(rf"\bfn\s+{re.escape(name)}\s*\(", text)
        if not m:
            continue
        start = m.start()
        brace = text.find("{", m.end())
        if brace < 0:
            continue
        # 朴素的花括号计数会把字符串字面量里的 `{`（如断言消息中引用的
        # `fn foo() {`）当成函数体的括号，导致永远配不平、函数体被截成只有签名，
        # 进而误报「函数体内无断言」。跳过字符串/字符/注释后再计数。
        depth = 0
        end = brace
        i = brace
        n = len(text)
        while i < n:
            c = text[i]
            if c == '"':
                i += 1
                while i < n and text[i] != '"':
                    i += 2 if text[i] == "\\" else 1
                i += 1  # 越过闭合引号，否则下一轮会把闭合引号当新串开头
            elif c == "'":
                i += 1
                while i < n and text[i] != "'":
                    i += 2 if text[i] == "\\" else 1
                i += 1
            elif c == "/" and i + 1 < n and text[i + 1] == "/":
                i = text.find("\n", i)
                if i < 0:
                    break
            elif c == "/" and i + 1 < n and text[i + 1] == "*":
                close = text.find("*/", i + 2)
                i = n if close < 0 else close + 2
            elif c == "{":
                depth += 1
                i += 1
            elif c == "}":
                depth -= 1
                i += 1
                if depth == 0:
                    end = i
                    break
            else:
                i += 1
        # 只取紧邻 fn 的属性/注释块，不能把上一个函数的断言带进来
        attr: list[str] = []
        for line in reversed(text[:start].splitlines()):
            s = line.strip()
            if s.startswith("#[") or s.startswith("#!") or s.startswith("//"):
                attr.append(line)
            elif s == "":
                continue
            else:
                break
        pre = "\n".join(reversed(attr))
        return p, start, pre + "\n" + text[start:end]
    return None


def check(doc_path: Path, root: Path) -> dict:
    doc = doc_path.read_text(encoding="utf-8")
    body = ch5_body(doc)
    if body is None:
        return {"doc": str(doc_path), "claims": 0,
                "failures": ["找不到 Ch5（标题含「测试」或 5. 开头）"]}
    claims, err = parse_claims(body)
    if err:
        return {"doc": str(doc_path), "claims": 0, "failures": [err]}
    failures: list[str] = []
    checked: list[dict] = []
    for mech, test, assertion in claims:
        hit = find_fn(root, test)
        if hit is not None and "#[test]" not in hit[2]:
            # 普通函数（kern_virt_base/paddr/call 等）不是测试，忽略该 claim
            continue
        if hit is None:
            # 名字在源码里以常量/字段/参数形式存在但不是函数 → 机制描述，不是测试声称
            exts = {".rs", ".c", ".h", ".S", ".ld", ".lds"}
            if any(re.search(rf"\b{re.escape(test)}\b",
                   p.read_text(encoding="utf-8", errors="replace"))
                   for suffix in exts for p in source_files(root, suffix)):
                continue
            failures.append(f"{mech}: 测试函数 {test} 不存在")
            checked.append({"mechanism": mech, "test": test, "ok": False})
            continue
        path, _, fn_text = hit
        if not ASSERT_RE.search(fn_text):
            failures.append(f"{mech}: {test} 函数体内无断言（只调用不算证明）")
            checked.append({"mechanism": mech, "test": test, "ok": False,
                            "file": str(path)})
            continue
        if assertion and assertion not in fn_text and assertion not in test:
            failures.append(f"{mech}: {test} 的断言里找不到关键词「{assertion}」")
            checked.append({"mechanism": mech, "test": test, "ok": False,
                            "file": str(path)})
            continue
        checked.append({"mechanism": mech, "test": test, "ok": True, "file": str(path)})
    return {"doc": str(doc_path), "claims": len(claims),
            "checked": checked, "failures": failures}


def self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "os").mkdir()
        (root / "os" / "test.rs").write_text(
            "#[test]\nfn boot_sets_entry() { assert_eq!(entry(), 0x1000); }\n"
            "#[test]\nfn boot_without_assert() { boot(); }\n",
            encoding="utf-8")
        doc = root / "doc.md"
        doc.write_text("""# 文档

## 5. 测试要点

| 机制 | 测试函数 | 断言 |
|---|---|---|
| 入口地址 | `boot_sets_entry` | entry |
| 未断言 | `boot_without_assert` | entry |
| 不存在 | `missing_test` | entry |
""", encoding="utf-8")
        result = check(doc, root)
        if result["claims"] != 3:
            print("SELF-TEST FAIL: claims 数不对")
            return 1
        if not any("函数体内无断言" in f for f in result["failures"]):
            print("SELF-TEST FAIL: 只调用不断言未被拦截")
            return 1
        if not any("不存在" in f for f in result["failures"]):
            print("SELF-TEST FAIL: 缺测试函数未被拦截")
            return 1
        good = root / "good.md"
        good.write_text("""# 文档

## 5. 测试要点

| 机制 | 测试函数 | 断言 |
|---|---|---|
| 入口地址 | `boot_sets_entry` | entry |
""", encoding="utf-8")
        if check(good, root)["failures"]:
            print("SELF-TEST FAIL: 合规 claim 被判红")
            return 1
        old = root / "old.md"
        old.write_text("""# 文档

## 5. 测试要点

| 不变量 | 宿主证据 | 真机证据 | 不证明什么 |
|---|---|---|---|
| 入口地址 | `boot_sets_entry` | QEMU | 不证明错误分支 |
""", encoding="utf-8")
        if check(old, root)["failures"]:
            print("SELF-TEST FAIL: 旧 Ch5 表形态（不变量/宿主证据）被判红")
            return 1
    print("SELF-TEST OK test-claim-check")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Ch5 测试断言机械校验")
    ap.add_argument("--doc")
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.doc:
        ap.print_help()
        return 2
    p = Path(args.doc)
    if not p.is_file():
        sys.exit(f"test-claim-check: 缺文件 {p}")
    result = check(p, args.root)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for f in result["failures"]:
            print(f"[FAIL] {f}")
        print(f"test-claim-check: claims={result['claims']} failures={len(result['failures'])}")
    return 1 if result["failures"] else 0


if __name__ == "__main__":
    sys.exit(main())
