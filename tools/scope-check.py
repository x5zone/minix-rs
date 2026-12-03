#!/usr/bin/env python3
"""scope-check.py — 第 1 步知识范围判据（R-24 / 2.7 第 14 项）

scope 文件必须写清：本篇主线、rerank 来源、纳入范围、排除范围、越界检查。
本工具做机械层：
  - 五个字段齐全且非空；
  - 至少列出 1 个 `doc_rerank_*` 来源，且文件在仓库里存在；
  - 无「待补/TODO/TBD」占位。
覆盖是否真的「无遗漏无越界」仍需大纲阶段三视角判定。

用法：
  python3 tools/scope-check.py <scope.md>
  python3 tools/scope-check.py <scope.md> --root . --fact <fact.md>
  python3 tools/scope-check.py --self-test

主线对账：scope 的「本篇主线」可用 `- ML-<n>: <声明>` 列条目；fact 文件必须
为每条写一行 `覆盖: ML-<n>`（或 `grounds: ML-<n>`）。--fact 给定时逐条核对，
缺覆盖即 FAIL。无 ML 条目时跳过对账（向后兼容）。
"""
from __future__ import annotations

import argparse
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIELDS = {
    "本篇主线": ("本篇主线", "主线声明", "主线"),
    "rerank 来源": ("rerank", "来源"),
    "纳入范围": ("纳入范围", "包含范围", "纳入"),
    "排除范围": ("排除范围", "不写什么", "排除"),
    "越界检查": ("越界", "边界检查"),
}
PLACEHOLDER = re.compile(r"待补|TODO|TBD|框[空架]", re.IGNORECASE)
RERANK_RE = re.compile(r"doc_rerank_[A-Za-z0-9_.-]+\.md")


def field_content(text: str, keys: tuple[str, ...]) -> str | None:
    lines = text.splitlines()
    for i, line in enumerate(lines):
        for key in keys:
            if key in line:
                rest = line.split(key, 1)[1].lstrip("：: -—*")
                if rest.strip():
                    return rest.strip()
                for nxt in lines[i + 1:]:
                    if nxt.strip() and not nxt.lstrip().startswith(("#", "-", "*")):
                        return nxt.strip()
                    if nxt.lstrip().startswith(("-", "*")):
                        return nxt.strip().lstrip("-* ")
                return ""
    return None


ML_RE = re.compile(r"(?m)^\s*[-*]\s*ML-(\d+)\s*[:：]\s*(\S.+)")
COVER_RE = re.compile(r"(?m)^\s*(?:覆盖|grounds)\s*[:：]\s*ML-(\d+)\b")


def check(path: Path, root: Path, fact: Path | None = None) -> dict:
    text = path.read_text(encoding="utf-8")
    failures: list[str] = []
    # scope 只划定 C 源的语义范围（作者 2026-12-04 裁决）：`os/` 路径的锚点属于 Rust 落点，
    # 归 Ch3 的设计文档声明。写进 scope 会让 scope 审查去读 Rust 代码、并随代码漂移。
    os_anchors = sorted(set(re.findall(r"os/[A-Za-z0-9_./-]+", text)))
    if os_anchors:
        failures.append("scope 含 Rust 落点（应移到 Ch3 设计文档）：" + ", ".join(os_anchors[:5]))
    for name, keys in FIELDS.items():
        content = field_content(text, keys)
        if content is None:
            failures.append(f"缺字段「{name}」")
        elif not content.strip():
            failures.append(f"字段「{name}」为空")
        elif PLACEHOLDER.search(content):
            failures.append(f"字段「{name}」是占位（{content[:30]}）")
    reranks = sorted(set(RERANK_RE.findall(text)))
    rerank_content = field_content(text, FIELDS["rerank 来源"]) or ""
    if not reranks and not ("无" in rerank_content and len(rerank_content) >= 4):
        failures.append("没有列出具体的 doc_rerank_*.md 来源（若是「无」，写明理由）")
    for name in reranks:
        hits = list(root.rglob(name))
        if not hits:
            failures.append(f"rerank 来源不存在：{name}")
    ml_ids = {m[0] for m in ML_RE.findall(text)}
    if fact is not None:
        if not fact.is_file():
            failures.append(f"fact 文件不存在：{fact}")
        elif ml_ids:
            covered = set(COVER_RE.findall(fact.read_text(encoding="utf-8")))
            missing_ml = sorted(ml_ids - covered)
            if missing_ml:
                failures.append("fact 未覆盖主线条目：" + ",".join(f"ML-{m}" for m in missing_ml))
            extra = sorted(covered - ml_ids)
            if extra:
                failures.append("fact 出现 scope 未声明的主线：" + ",".join(f"ML-{m}" for m in extra))
    return {"scope": str(path), "reranks": reranks, "failures": failures}


def self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "rerank").mkdir()
        (root / "rerank" / "doc_rerank_x.md").write_text("x\n", encoding="utf-8")
        good = root / "good.md"
        good.write_text("""# scope

- **本篇主线**：内核如何从引导器接手一份可用的启动状态。
- **rerank 来源**：`doc_rerank_x.md`
- **纳入范围**：Ch1 理论、Ch2 C 实现。
- **排除范围**：不写调度与 IPC。
- **越界检查**：不把 Ch3 的设计取舍拉进本篇。
""", encoding="utf-8")
        bad = root / "bad.md"
        bad.write_text("""# scope

- **本篇主线**：x
- **rerank 来源**：`doc_rerank_missing.md`
- **纳入范围**：
- **排除范围**：待补
""", encoding="utf-8")
        if check(good, root)["failures"]:
            print("SELF-TEST FAIL: 合规 scope 被判红")
            return 1
        result = check(bad, root)
        if not any("rerank 来源不存在" in f for f in result["failures"]):
            print("SELF-TEST FAIL: 缺失 rerank 未拦截")
            return 1
        if not any("越界检查" in f for f in result["failures"]):
            print("SELF-TEST FAIL: 缺越界检查未拦截")
            return 1
        ml_scope = root / "ml-scope.md"
        ml_scope.write_text("""# scope
- **本篇主线**：
  - ML-1: 内核需要带走的三类数据。
  - ML-2: 四条不变量。
- **rerank 来源**：无（本次为 ML 对账夹具）
- **纳入范围**：Ch1/Ch2
- **排除范围**：无
- **越界检查**：无
""", encoding="utf-8")
        ml_fact = root / "ml-fact.md"
        ml_fact.write_text("ML-1 的事实。\n覆盖: ML-1\n", encoding="utf-8")
        r = check(ml_scope, root, ml_fact)
        if not any("ML-2" in f for f in r["failures"]):
            print("SELF-TEST FAIL: fact 未覆盖 ML-2 未拦截")
            return 1
        ml_fact.write_text("覆盖: ML-1\n覆盖: ML-2\n", encoding="utf-8")
        if check(ml_scope, root, ml_fact)["failures"]:
            print("SELF-TEST FAIL: 全覆盖的 fact 被判红")
            return 1
        # scope 只划定 C 源的语义范围：`os/` 路径的锚点要拦（修前该规则不存在，本例必红）
        rust = root / "rust-anchor.md"
        rust.write_text(ml_scope.read_text(encoding="utf-8")
                        + "- **可核对锚点**：`os/kernel/src/clock.rs:tick`\n", encoding="utf-8")
        if not any("Rust 落点" in f for f in check(rust, root)["failures"]):
            print("SELF-TEST FAIL: scope 里的 os/ 锚点未被拦截")
            return 1
    print("SELF-TEST OK scope-check")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="第 1 步知识范围判据")
    ap.add_argument("scope", nargs="?")
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--fact", type=Path, help="fact.md；给定时核对 scope 主线条目覆盖")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.scope:
        ap.print_help()
        return 2
    p = Path(args.scope)
    if not p.is_file():
        sys.exit(f"scope-check: 缺文件 {p}")
    result = check(p, args.root, args.fact)
    for f in result["failures"]:
        print(f"[FAIL] {f}")
    print(f"scope-check: reranks={len(result['reranks'])} failures={len(result['failures'])}")
    return 1 if result["failures"] else 0


if __name__ == "__main__":
    sys.exit(main())
