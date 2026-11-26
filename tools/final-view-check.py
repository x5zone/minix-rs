#!/usr/bin/env python3
"""final-view-check.py — 整篇六视角输入/通过断言（V3.13）

对账整篇六视角报告与当前正文，fail-closed：
- 六份报告（beginner-me/g18/editor/navigator/reference/instructional）必须存在；
- 每份报告必须写 `SCOPE: SEAM-ONLY`（只查衔接，不重审冻结章）；
- 每份报告必须写 `DOC-SHA256: <64hex>`，且等于当前正文 sha；
- `VERDICT` 必须为 PASS/READABLE/READY；
- `HARD-REJECTIONS` 必须存在且为 0。

它不替代人工阅读，只保证“六份报告读的是当前正文，且没有报告级的硬拒”。

用法：
  python3 tools/final-view-check.py <doc> --reports <dir>
  python3 tools/final-view-check.py --self-test
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
import tempfile
from pathlib import Path

ROLES = ("beginner-me", "g18", "editor", "navigator", "reference", "instructional")
DOC_RE = re.compile(r"(?mi)^\s*DOC-SHA256\s*[:：]\s*([0-9a-f]{64})\s*$")
VERDICT_RE = re.compile(r"(?mi)^\s*VERDICT\s*[:：]\s*([^\n]+)$")
HARD_RE = re.compile(r"(?mi)^\s*HARD-REJECTIONS?\s*[:：]\s*(\d+)\b")
SCOPE_RE = re.compile(r"(?mi)^\s*SCOPE\s*[:：]\s*SEAM-ONLY\s*$")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verdict_token(text: str) -> str | None:
    vals = []
    for raw in VERDICT_RE.findall(text):
        v = raw.strip().upper()
        if v.startswith("NOT") or "WITH" in v or "FIX" in v:
            vals.append("FAIL")
        elif v.startswith("PASS"):
            vals.append("PASS")
        elif v.startswith("READABLE"):
            vals.append("READABLE")
        elif v.startswith("READY"):
            vals.append("READY")
        else:
            vals.append("FAIL")
    if not vals:
        return None
    if "FAIL" in vals:
        return "FAIL"
    for token in ("PASS", "READABLE", "READY"):
        if token in vals:
            return token
    return "FAIL"


def check(doc: Path, reports: Path) -> list[str]:
    errs: list[str] = []
    if not doc.is_file():
        return [f"doc 不存在：{doc}"]
    if not reports.is_dir():
        return [f"reports 目录不存在：{reports}"]
    want = sha(doc)
    for role in ROLES:
        rp = reports / f"{role}.md"
        if not rp.is_file():
            errs.append(f"缺 {role}.md")
            continue
        txt = rp.read_text(encoding="utf-8", errors="replace")
        if not SCOPE_RE.search(txt):
            errs.append(f"{role}.md 缺 SCOPE: SEAM-ONLY（整篇只查衔接）")
        m = DOC_RE.search(txt)
        if not m:
            errs.append(f"{role}.md 缺 DOC-SHA256：未绑定当前正文")
        elif m.group(1) != want:
            errs.append(f"{role}.md DOC-SHA256={m.group(1)[:8]} 与当前正文 {want[:8]} 不符")
        v = verdict_token(txt)
        if v is None:
            errs.append(f"{role}.md 缺 VERDICT")
        elif v not in ("PASS", "READABLE", "READY"):
            errs.append(f"{role}.md VERDICT={v}")
        h = HARD_RE.search(txt)
        if not h:
            errs.append(f"{role}.md 缺 HARD-REJECTIONS")
        elif int(h.group(1)) > 0:
            errs.append(f"{role}.md HARD-REJECTIONS={h.group(1)}")
    return errs


def self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        doc = root / "doc.md"
        doc.write_text("# doc\n", encoding="utf-8")
        reports = root / "reports"
        reports.mkdir()
        body = (f"DOC: doc.md\nDOC-SHA256: {sha(doc)}\nSCOPE: SEAM-ONLY\n"
                f"HARD-REJECTIONS: 0\nVERDICT: PASS\n")
        for role in ROLES:
            (reports / f"{role}.md").write_text(body, encoding="utf-8")
        if check(doc, reports):
            print("self-test FAIL: 合法整篇六视角被判红", file=sys.stderr)
            return 1
        doc.write_text("# doc changed\n", encoding="utf-8")
        if not any("DOC-SHA256" in e for e in check(doc, reports)):
            print("self-test FAIL: 正文变化未被拦截", file=sys.stderr)
            return 1
        doc.write_text("# doc\n", encoding="utf-8")
        (reports / "g18.md").write_text(
            f"DOC: doc.md\nDOC-SHA256: {sha(doc)}\nSCOPE: SEAM-ONLY\n"
            f"HARD-REJECTIONS: 1\nVERDICT: PASS\n", encoding="utf-8")
        if not any("HARD-REJECTIONS=1" in e for e in check(doc, reports)):
            print("self-test FAIL: HARD>0 未被拦截", file=sys.stderr)
            return 1
        (reports / "g18.md").write_text(
            f"DOC: doc.md\nDOC-SHA256: {sha(doc)}\nSCOPE: SEAM-ONLY\n"
            f"HARD-REJECTIONS: 0\nVERDICT: NOT-READABLE\n", encoding="utf-8")
        if not any("VERDICT=FAIL" in e for e in check(doc, reports)):
            print("self-test FAIL: NOT-READABLE 未被拦截", file=sys.stderr)
            return 1
        (reports / "g18.md").unlink()
        if not any("缺 g18.md" in e for e in check(doc, reports)):
            print("self-test FAIL: 缺报告未被拦截", file=sys.stderr)
            return 1
    print("self-test PASS: DOC-SHA256、VERDICT、HARD-REJECTIONS、缺报告均按预期")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="整篇六视角输入/通过断言")
    ap.add_argument("doc", nargs="?")
    ap.add_argument("--reports", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.doc or not args.reports:
        ap.print_help()
        return 2
    errs = check(Path(args.doc), args.reports)
    for e in errs:
        print(f"[FAIL] {e}")
    if errs:
        print("final-view-check: FAIL")
        return 1
    print("final-view-check: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
