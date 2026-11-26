#!/usr/bin/env python3
"""rule-citation-check.py — 引用作废扫描器（R-1 / 2.5.2）

报告引用了某条规则，但本轮注入清单里没有它 → 该引用作废。
清单由 `tools/rule-inject.py --manifest --out <json>` 生成。

用法：
  python3 tools/rule-citation-check.py --report <file-or-dir> --manifest <json>
  python3 tools/rule-citation-check.py --report ... --manifest ... --json
  python3 tools/rule-citation-check.py --self-test
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

CITE_RE = re.compile(r"(prompt/(?:review-rules|briefs|skill)/[A-Za-z0-9_./-]+\.md)")
SHA_RE = re.compile(r"RULE-SHA\s+(\S+)\s+([0-9a-f]{64})")


def load_manifest(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    files = data.get("files", [])
    if not isinstance(files, list):
        raise ValueError("manifest.files 不是数组")
    out = {}
    for f in files:
        if isinstance(f, dict) and f.get("path"):
            out[str(f["path"])] = str(f.get("sha256", ""))
    return out


def report_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    if target.is_dir():
        return sorted(target.rglob("*.md"))
    return []


def check(target: Path, manifest_path: Path) -> dict:
    manifest = load_manifest(manifest_path)
    invalid: list[dict] = []
    checked = 0
    for p in report_files(target):
        text = p.read_text(encoding="utf-8", errors="replace")
        for cite in sorted(set(CITE_RE.findall(text))):
            checked += 1
            if cite not in manifest:
                invalid.append({"report": str(p), "cite": cite,
                                "reason": "未在本轮注入清单中"})
        for path, sha in SHA_RE.findall(text):
            if path not in manifest:
                invalid.append({"report": str(p), "cite": path,
                                "reason": "RULE-SHA 指向未注入规则"})
            elif manifest[path] and manifest[path] != sha:
                invalid.append({"report": str(p), "cite": path,
                                "reason": f"RULE-SHA 不符（报告 {sha[:12]}…，清单 {manifest[path][:12]}…）"})
    return {"reports": len(report_files(target)), "citations": checked, "invalid": invalid}


def self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        manifest = root / "injection.json"
        manifest.write_text(json.dumps({
            "workflow_version": "4.0",
            "files": [{"path": "prompt/review-rules/L0.md", "sha256": "a" * 64}],
        }, ensure_ascii=False), encoding="utf-8")
        good = root / "good.md"
        good.write_text("依据 prompt/review-rules/L0.md §2。\n"
                        f"RULE-SHA prompt/review-rules/L0.md {'a' * 64}\n", encoding="utf-8")
        bad = root / "bad.md"
        bad.write_text("依据 prompt/review-rules/old.md §1。\n", encoding="utf-8")
        bad_sha = root / "bad_sha.md"
        bad_sha.write_text("依据 prompt/review-rules/L0.md。\n"
                           f"RULE-SHA prompt/review-rules/L0.md {'b' * 64}\n", encoding="utf-8")
        if check(good, manifest)["invalid"]:
            print("SELF-TEST FAIL: 合规引用被判红")
            return 1
        if not check(bad, manifest)["invalid"]:
            print("SELF-TEST FAIL: 未注入规则引用未拦截")
            return 1
        if not check(bad_sha, manifest)["invalid"]:
            print("SELF-TEST FAIL: RULE-SHA 不符未拦截")
            return 1
    print("SELF-TEST OK rule-citation-check")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="引用作废扫描器")
    ap.add_argument("--report")
    ap.add_argument("--manifest")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not (args.report and args.manifest):
        ap.print_help()
        return 2
    target = Path(args.report)
    if not target.exists():
        sys.exit(f"rule-citation-check: 缺报告 {target}")
    result = check(target, Path(args.manifest))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for item in result["invalid"]:
            print(f"[FAIL] {item['report']}: {item['cite']} — {item['reason']}")
        print(f"rule-citation-check: reports={result['reports']} "
              f"citations={result['citations']} invalid={len(result['invalid'])}")
    return 1 if result["invalid"] else 0


if __name__ == "__main__":
    sys.exit(main())
