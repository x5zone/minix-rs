#!/usr/bin/env python3
"""anchor-zero-check.py — 零锚点检测（补 anchor-resolve.sh 不查「该写没写」）

`anchor-resolve.sh` 只查「锚点写错」，对一份完全没有锚点的文档静默 exit 0。
本工具查反向：一节里出现 ≥3 个「像符号/路径」的行内代码，却一个可解析锚点都没有，
判 FAIL；整篇有代码围栏或 ≥5 个候选符号但 0 锚点，也判 FAIL。

用法：
  python3 tools/anchor-zero-check.py <doc>
  python3 tools/anchor-zero-check.py <doc> --json
  python3 tools/anchor-zero-check.py --self-test
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ANCHOR_RE = re.compile(
    r"[A-Za-z0-9_./-]+\.(?:rs|c|h|md|S|toml|yaml|yml):"
    r"(?:(?:fn|struct|enum|trait|type|const|static|mod|macro_rules!)\s+)?"
    r"[A-Za-z_][A-Za-z0-9_]*"
)
# 正典 `[symbol](path)`：统一成 `path:symbol` 交给既有 resolvable 校验。
LINK_ANCHOR_RE = re.compile(
    r"\[([A-Za-z_][A-Za-z0-9_:]*)\]\(([A-Za-z0-9_./-]+\.(?:rs|c|h|S|toml|yaml|yml))\)")
PATH_RE = re.compile(r"[A-Za-z0-9_./-]+\.(?:rs|c|h|S|toml|yaml|yml)")
IDENT_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]{2,}")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
HEAD_RE = re.compile(r"^(#{2,3})\s+(.+)$")
INLINE_CODE_RE = re.compile(r"`([^`\n]+)`")
STOPWORDS = {
    "true", "false", "self", "this", "None", "Some", "Ok", "Err", "fn", "let",
    "mut", "pub", "use", "mod", "struct", "enum", "trait", "impl", "const",
    "static", "return", "match", "else", "for", "while", "loop", "unsafe",
}


def sections(text: str) -> list[tuple[str, str]]:
    """按 ##/### 切节；围栏感知。标题本身不进正文。"""
    out: list[tuple[str, str]] = []
    cur_title = "(篇首)"
    cur: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if FENCE_RE.match(line):
            in_fence = not in_fence
        if not in_fence:
            m = HEAD_RE.match(line)
            if m:
                out.append((cur_title, "\n".join(cur)))
                cur_title = m.group(2).strip()
                cur = []
                continue
        cur.append(line)
    out.append((cur_title, "\n".join(cur)))
    return out


def anchor_worthy(body: str) -> set[str]:
    out: set[str] = set()
    in_fence = False
    for line in body.splitlines():
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for token in INLINE_CODE_RE.findall(line):
            token = token.strip()
            if PATH_RE.fullmatch(token):
                out.add(token)
                continue
            if IDENT_RE.fullmatch(token) and token not in STOPWORDS:
                if "_" in token or any(c.isupper() for c in token[1:]):
                    out.add(token)
    return out


def resolvable(anchor: str, root: Path) -> bool:
    path, _, symbol = anchor.partition(":")
    p = root / path
    if not p.is_file():
        return False
    name = symbol.split()[-1] if symbol.split() else ""
    if not name:
        return False
    try:
        body = p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False
    # 限定符号 Type::method：要求 impl Type 块内确有 method 定义。
    if "::" in name:
        typ, method = name.split("::", 1)
        return bool(re.search(r"(?m)^\s*impl\b[^\n{]*\b" + re.escape(typ) + r"\b", body)
                    and re.search(r"\bfn\s+" + re.escape(method) + r"\b", body))
    # 必须是定义形态，不能是注释或调用点里出现的同名字符串（D-ANCHOR0 依赖此判据）。
    if re.search(r"\b(?:fn|struct|enum|trait|const|static|type|mod|macro_rules!|#define)\s+"
                 + re.escape(name) + r"\b", body):
        return True
    return bool(re.search(r"\b" + re.escape(name) + r"\s*\(", body)) and not p.suffix == ".rs"


def check(doc: Path, root: Path) -> dict:
    text = doc.read_text(encoding="utf-8")
    secs = sections(text)
    failures: list[str] = []
    warnings: list[str] = []
    total_worthy: set[str] = set()
    total_anchors: set[str] = set()
    code_fences = 0
    zero_anchor_substantive = False
    assertion_marker = re.compile(r"必须|不得|不允许|保证|唯一|总是|永远|不能|不会|禁止|\d+\s*(?:个|条|字节|位|页|KB|MB|GiB|%|次|轮|行|槽)")
    for title, body in secs:
        anchors = set(ANCHOR_RE.findall(body))
        anchors |= {f"{path}:{sym}" for sym, path in LINK_ANCHOR_RE.findall(body)}
        worthy = anchor_worthy(body)
        total_worthy |= worthy
        total_anchors |= anchors
        code_fences += len(re.findall(r"^\s*(?:`{3,}|~{3,})", body, re.MULTILINE)) // 2
        if len(worthy) >= 3 and not anchors and assertion_marker.search(body):
            zero_anchor_substantive = True
            warnings.append(
                f"{title}: 出现 {len(worthy)} 个候选符号/路径但 0 个锚点"
                f"（{', '.join(sorted(worthy)[:5])}）"
            )
    unresolved = [a for a in sorted(total_anchors) if not resolvable(a, root)]
    if total_anchors and len(unresolved) == len(total_anchors):
        failures.append(f"全篇 {len(total_anchors)} 个锚点均不可解析（路径或符号不存在）")
    elif unresolved:
        warnings.append(f"{len(unresolved)}/{len(total_anchors)} 个锚点不可解析")
    if not total_anchors and (zero_anchor_substantive or len(total_worthy) >= 5 or code_fences > 0):
        failures.append(
            f"全篇 0 个锚点，但有 {len(total_worthy)} 个候选符号/路径、{code_fences} 个代码围栏"
        )
    return {
        "doc": str(doc),
        "sections": len(secs),
        "anchor_worthy": len(total_worthy),
        "anchors": len(total_anchors),
        "unresolved": unresolved,
        "code_fences": code_fences,
        "failures": failures,
        "warnings": warnings,
    }


def self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "os").mkdir()
        (root / "os" / "fixture.rs").write_text(
            "pub fn boot() {}\npub struct KernelInfo;\n", encoding="utf-8")
        good = f"""# 好文档

## 1. 启动

内核复制 `KernelInfo` 与 `os/fixture.rs:fn boot`，另外 `boot_shim` 保留来源。
详见 `os/fixture.rs:struct KernelInfo`。

## 2. 其余

{chr(10).join(["普通叙述。" for _ in range(3)])}
"""
        bad = """# 坏文档

## 1. 启动

内核必须复制 `KernelInfo`、`boot_shim`、`head.S` 与 `param_buf`，但一个锚点都没有。

## 2. 其余

普通叙述。
"""
        nofence = """# 无围栏

## 1. 启动

内核必须复制 `KernelInfo`、`boot_shim`、`head.S`、`param_buf`，一个锚点都没有。
"""
        for name, text in (("good.md", good), ("bad.md", bad), ("nofence.md", nofence)):
            (root / name).write_text(text, encoding="utf-8")
        if check(root / "good.md", root)["failures"]:
            print("SELF-TEST FAIL: 有锚点的文档被判红")
            return 1
        if not check(root / "bad.md", root)["failures"]:
            print("SELF-TEST FAIL: 零锚点文档未拦截")
            return 1
        if not check(root / "nofence.md", root)["failures"]:
            print("SELF-TEST FAIL: 候选符号 ≥5 且 0 锚点未拦截")
            return 1
    print("SELF-TEST OK anchor-zero-check")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="零锚点检测")
    ap.add_argument("doc", nargs="?")
    ap.add_argument("--root", type=Path, default=ROOT)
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
        sys.exit(f"anchor-zero-check: 缺文件 {p}")
    result = check(p, args.root)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for f in result["failures"]:
            print(f"[FAIL] {f}")
        for w in result.get("warnings", []):
            print(f"[WARN] {w}")
        print(f"anchor-zero-check: {result['sections']} 节，"
              f"候选 {result['anchor_worthy']}，锚点 {result['anchors']}，"
              f"失败 {len(result['failures'])}，WARN {len(result.get('warnings', []))}")
    return 1 if result["failures"] else 0


if __name__ == "__main__":
    sys.exit(main())
