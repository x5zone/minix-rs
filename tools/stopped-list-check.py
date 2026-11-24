#!/usr/bin/env python3
"""stopped-list-check.py — STOPPED-LIST 校验（V3.13 / T1）

STOPPED 交付必须带 `runs/<stage>/<doc>/STOPPED-LIST.md`：
  DOC: <文档名>
  SIGNOFF: <name> <YYYY-MM-DD>
  | ID | severity | class | why | evidence |
  |---|---|---|---|---|
  | S1 | P2 | improve | 不修不影响已批准行为/学习目标 | ... |

规则：
- severity 只能是 P2 / P3；
- class 只能是 improve / suggestion（P2-impact 不得出现在 STOPPED-LIST）；
- why / evidence 不能为空；
- SIGNOFF 必须有名字与日期。
用法：python3 tools/stopped-list-check.py <STOPPED-LIST.md> [--self-test]
"""
from __future__ import annotations

import argparse
import re
import sys
import tempfile
from pathlib import Path

SIGNOFF_RE = re.compile(r"(?mi)^\s*SIGNOFF\s*[:：]\s*(\S.*?)\s+(20\d{2}-\d{2}-\d{2})\s*$")
DOC_RE = re.compile(r"(?mi)^\s*DOC\s*[:：]\s*(\S.*?)\s*$")
ROW_RE = re.compile(r"^\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*$")


def check(path: Path) -> list[str]:
    if not path.is_file():
        return [f"STOPPED-LIST 不存在：{path}"]
    text = path.read_text(encoding="utf-8", errors="replace")
    errs: list[str] = []
    if not DOC_RE.search(text):
        errs.append("缺 DOC: <文档名>")
    if not SIGNOFF_RE.search(text):
        errs.append("缺 SIGNOFF: <name> <YYYY-MM-DD>")
    rows = []
    for line in text.splitlines():
        m = ROW_RE.match(line)
        if not m:
            continue
        cells = [c.strip() for c in m.groups()]
        if cells[0].lower() in ("id", "---") or set(cells[0]) <= {"-", ":"}:
            continue
        if cells[0].startswith("---"):
            continue
        rows.append(cells)
    if not rows:
        errs.append("没有 STOPPED-LIST 数据行")
    for i, (rid, sev, cls, why, ev) in enumerate(rows, 1):
        if sev not in ("P2", "P3"):
            errs.append(f"第 {i} 行 severity={sev!r}，只能是 P2/P3")
        if cls not in ("improve", "suggestion"):
            errs.append(f"第 {i} 行 class={cls!r}，只能是 improve/suggestion（P2-impact 不得入 STOPPED-LIST）")
        if not why or why in ("—", "-"):
            errs.append(f"第 {i} 行 why 为空")
        if not ev or ev in ("—", "-"):
            errs.append(f"第 {i} 行 evidence 为空")
    return errs


def self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "STOPPED-LIST.md"
        p.write_text(
            "DOC: 01-demo.md\nSIGNOFF: me-agent 2026-11-24\n\n"
            "| ID | severity | class | why | evidence |\n|---|---|---|---|---|\n"
            "| S1 | P2 | improve | 不修不影响已批准行为/学习目标 | runs/x/panel/a.md |\n",
            encoding="utf-8")
        if check(p):
            print("self-test FAIL: 合法 STOPPED-LIST 被判红", file=sys.stderr)
            return 1
        p.write_text(
            "DOC: 01-demo.md\nSIGNOFF: me-agent 2026-11-24\n\n"
            "| ID | severity | class | why | evidence |\n|---|---|---|---|---|\n"
            "| S1 | P2 | impact | 会破坏行为合同 | runs/x/panel/a.md |\n",
            encoding="utf-8")
        if not any("P2-impact" in e for e in check(p)):
            print("self-test FAIL: P2-impact 未被拦截", file=sys.stderr)
            return 1
        p.write_text("DOC: 01-demo.md\n\n", encoding="utf-8")
        if not any("SIGNOFF" in e for e in check(p)):
            print("self-test FAIL: 缺 SIGNOFF 未被拦截", file=sys.stderr)
            return 1
    print("self-test PASS: 合法表/SIGNOFF/P2-impact/空表均按预期")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="STOPPED-LIST 校验（V3.13 / T1）")
    ap.add_argument("path", nargs="?")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.path:
        ap.print_help()
        return 2
    errs = check(Path(args.path))
    for e in errs:
        print(f"[FAIL] {e}")
    if errs:
        print("stopped-list-check: FAIL")
        return 1
    print("stopped-list-check: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
