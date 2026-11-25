#!/usr/bin/env python3
"""code-excellence-check.py — step 6 设计审查机械层（CE-01/03/04 硬拦）

只扫 `code-freeze.json` 列出的文件，并先校验当前 sha 与冻结 sha 一致；不扫全仓。
CE-02/05/06/07/08 是报告层，由 `prompt/briefs/design-review.md` 与
`must-items.tsv` 的 report 正则判；本工具输出候选清单，不冒充 PASS。

用法：
  python3 tools/code-excellence-check.py --freeze <code-freeze.json>
  python3 tools/code-excellence-check.py --freeze <json> --only CE-01,CE-04 --strict
  python3 tools/code-excellence-check.py --self-test
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CE = ("CE-01", "CE-02", "CE-03", "CE-04", "CE-05", "CE-06", "CE-07", "CE-08")
HARDWARE = re.compile(r"\b(CR3|CR4|TSS|PTE|MSR|GIC|CSR|EFER|IDT|IOAPIC)\b")
STD = re.compile(r"\bstd::|\bprintln!|\beprintln!")
HW_ALLOWED = ("/os/arch/", "/arch/", "/os/plat/", "/plat/", "/boot", "/startup",
              "/uefi", "/uboot", "/opensbi", "/boot-shim")


def load_freeze(path: Path) -> list[dict[str, str]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    out: list[dict[str, str]] = []
    for f in data.get("files", []):
        p = Path(str(f.get("path", "")))
        if not p.is_absolute():
            p = ROOT / p
        out.append({"path": str(p), "sha": str(f.get("sha", ""))})
    return out


def strip_rust_comments(text: str) -> str:
    """去掉 //、/* */ 注释与字符串/字符/原始字符串字面量，避免把讲解或诊断文字当成接口泄漏。"""
    out: list[str] = []
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c == "'":
            # 字符字面量：先处理，否则 '"' 会被误当成字符串起点。
            out.append(' '); i += 1
            while i < n:
                out.append(' ')
                if text[i] == "\\":
                    i += 2
                    continue
                if text[i] == "'":
                    i += 1
                    break
                i += 1
            continue
        if c == 'r' and i + 1 < n and text[i + 1] == '"':
            out.append(' '); i += 2
            while i < n and text[i] != '"':
                out.append('\n' if text[i] == '\n' else ' '); i += 1
            i += 1
            continue
        if c == 'r' and i + 2 < n and text[i + 1] == '#':
            j = i + 1
            while j < n and text[j] == '#':
                j += 1
            if j < n and text[j] == '"':
                hashes = text[i + 1:j]
                out.append(' ' * (j - i + 1)); i = j + 1
                term = '"' + hashes
                while i < n and not text.startswith(term, i):
                    out.append('\n' if text[i] == '\n' else ' '); i += 1
                i += len(term)
                continue
        if c == '"':
            # 字符串字面量（诊断消息等）也不算接口硬件泄漏；原文仍供 CE-01 使用。
            out.append(' '); i += 1
            while i < n:
                out.append('\n' if text[i] == '\n' else ' ')
                if text[i] == "\\":
                    i += 2
                    continue
                if text[i] == '"':
                    i += 1
                    break
                i += 1
            continue
        if text.startswith("//", i):
            while i < n and text[i] != "\n":
                i += 1
            continue
        if text.startswith("/*", i):
            depth = 1; i += 2
            while i < n and depth:
                if text.startswith("/*", i):
                    depth += 1; i += 2
                elif text.startswith("*/", i):
                    depth -= 1; i += 2
                else:
                    out.append("\n" if text[i] == "\n" else " ")
                    i += 1
            continue
        out.append(c); i += 1
    return "".join(out)


def check_file(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    code = strip_rust_comments(text)
    non_test = text.split("#[cfg(test)]", 1)[0]
    res: dict[str, str] = {}
    # CE-01: no_std 边界
    if path.name in ("lib.rs", "main.rs") and not re.search(
            r"#!\[(?:cfg_attr\([^)]*,\s*)?no_std", text):
        res["CE-01"] = "FAIL 缺少 #![no_std]"
    elif STD.search(non_test):
        res["CE-01"] = "FAIL 非 test 代码含 std/println"
    else:
        res["CE-01"] = "PASS"
    # CE-02: errno 映射（报告层；机械层只给候选，不冒充 PASS）
    errno_hits = sorted(set(re.findall(r"\bE[A-Z0-9_]+\b|\bErrno\b|\berrno\b", text)))
    res["CE-02"] = ("REPORT 候选：" + ",".join(errno_hits[:8])) if errno_hits else "REPORT 无 errno 锚点"
    # CE-03: 通用层无硬件名
    hits = sorted(set(HARDWARE.findall(code)))
    allowed = any(s in str(path) for s in HW_ALLOWED)
    if hits and not allowed:
        res["CE-03"] = "FAIL 硬件名出现在非 arch/plat/boot 文件：" + ",".join(hits)
    elif hits:
        res["CE-03"] = "PASS（arch/plat/boot 允许：" + ",".join(hits) + "）"
    else:
        res["CE-03"] = "PASS"
    # CE-04: 内核 Rc/RefCell + BKL 候选
    if "os/kernel" in str(path) and re.search(r"\b(?:Rc|RefCell)\s*(?:<|::)", text):
        res["CE-04"] = "FAIL 内核出现 Rc/RefCell"
    elif "os/kernel" in str(path) and re.search(
            r"\b(?:sleep|schedule)\s*\(|\bIPC\b|\bWaitQueue\b", non_test):
        res["CE-04"] = "REPORT BKL 临界区出现 sleep/schedule/IPC 候选"
    else:
        res["CE-04"] = "PASS"
    # CE-05/06: 报告层
    res["CE-05"] = "REPORT" if re.search(r"\[ARCH|重设计|保留|备选", text) else "REPORT 无设计决策标记（报告层判）"
    res["CE-06"] = "REPORT"
    # CE-07: 代码即文档（存在性）
    if path.name in ("lib.rs", "mod.rs") and "//!" not in text:
        res["CE-07"] = "REPORT 缺模块级 //!"
    elif "pub " in text and "///" not in text:
        res["CE-07"] = "REPORT 有 pub 项但无 ///"
    else:
        res["CE-07"] = "PASS"
    # CE-08: 报告层
    res["CE-08"] = "REPORT"
    return res


def check(freeze: Path, only: set[str], strict: bool) -> dict:
    files = load_freeze(freeze)
    per: dict[str, list[str]] = {ce: [] for ce in CE}
    freeze_failures: list[str] = []
    if not files:
        freeze_failures.append("code-freeze.json 的 files 为空（没有可审代码）")
    rows = []
    for ent in files:
        p = Path(ent["path"])
        if not p.is_file():
            rows.append({"file": str(p), "error": "missing"})
            freeze_failures.append(f"{p}: 冻结文件不存在")
            continue
        actual = hashlib.sha256(p.read_bytes()).hexdigest()
        if ent.get("sha") and actual != ent["sha"]:
            rows.append({"file": str(p), "error": "sha-mismatch",
                         "expected": ent["sha"], "actual": actual})
            freeze_failures.append(f"{p}: 当前 sha 与冻结 sha 不符（先重新 freeze-code）")
            continue
        res = check_file(p)
        rows.append({"file": str(p), **res})
        for ce, v in res.items():
            per[ce].append(v)
    failures: list[str] = []
    warnings: list[str] = []
    for ce in CE:
        vals = per[ce]
        if any(v.startswith("FAIL") for v in vals):
            failures.append(ce)
        elif any(v.startswith("REPORT") for v in vals):
            warnings.append(ce)
    if only:
        failures = [c for c in failures if c in only]
    return {"freeze": str(freeze), "files": len(files), "rows": rows,
            "failures": failures, "warnings": warnings,
            "freeze_failures": freeze_failures}


def self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.rs"
        good.write_text("//! good\n#![no_std]\npub fn f() {}\n", encoding="utf-8")
        bad = root / "bad.rs"
        bad.write_text("use std::vec::Vec;\npub fn f() { let _ = alloc::rc::Rc::new(1); }\n",
                       encoding="utf-8")
        freeze = root / "code-freeze.json"
        freeze.write_text(json.dumps({"doc_id": "fixture", "files": [
            {"path": str(good), "sha": hashlib.sha256(good.read_bytes()).hexdigest()},
            {"path": str(bad), "sha": hashlib.sha256(bad.read_bytes()).hexdigest()}],
            "aggregate_sha": "z"}), encoding="utf-8")
        good_freeze = root / "good-freeze.json"
        good_freeze.write_text(json.dumps({"doc_id": "fixture", "files": [
            {"path": str(good), "sha": hashlib.sha256(good.read_bytes()).hexdigest()}],
            "aggregate_sha": "z"}), encoding="utf-8")
        if check(good_freeze, set(), True)["failures"]:
            print("SELF-TEST FAIL: good 被判红")
            return 1
        comment_hw = root / "comment-hw.rs"
        comment_hw.write_text("//! CR3/TSS/IDT/GIC 在讲解中出现\n#![no_std]\n"
                              "pub fn f() -> char { '\"' }\n"
                              "pub fn g() { let s = r##\"say \"CR3\" here\"##; }\n",
                              encoding="utf-8")
        cfreeze = root / "comment-freeze.json"
        cfreeze.write_text(json.dumps({"doc_id": "fixture", "files": [
            {"path": str(comment_hw),
             "sha": hashlib.sha256(comment_hw.read_bytes()).hexdigest()}],
            "aggregate_sha": "z"}), encoding="utf-8")
        if check(cfreeze, set(), True)["failures"]:
            print("SELF-TEST FAIL: 注释/字符串/字符字面量中的硬件名被误判为接口泄漏")
            return 1
        real_leak = root / "real-leak.rs"
        real_leak.write_text("#![no_std]\npub fn q() -> char { '\"' }\n"
                             "pub fn leak(x: CR3) {}\n", encoding="utf-8")
        lfreeze = root / "leak-freeze.json"
        lfreeze.write_text(json.dumps({"doc_id": "fixture", "files": [
            {"path": str(real_leak),
             "sha": hashlib.sha256(real_leak.read_bytes()).hexdigest()}],
            "aggregate_sha": "z"}), encoding="utf-8")
        if "CE-03" not in check(lfreeze, set(), True)["failures"]:
            print("SELF-TEST FAIL: 字符字面量后的真实 CR3 接口泄漏被吞掉")
            return 1
        stale = root / "stale-freeze.json"
        stale.write_text(json.dumps({"doc_id": "fixture", "files": [
            {"path": str(good), "sha": "0" * 64}], "aggregate_sha": "z"}),
            encoding="utf-8")
        if not check(stale, set(), True)["freeze_failures"]:
            print("SELF-TEST FAIL: sha 不符未被拦截")
            return 1
        empty = root / "empty-freeze.json"
        empty.write_text(json.dumps({"aggregate_sha": "z", "files": []}),
                         encoding="utf-8")
        if not check(empty, set(), True)["freeze_failures"]:
            print("SELF-TEST FAIL: 空 files 未被拦截")
            return 1
        res = check(freeze, set(), True)
        if "CE-01" not in res["failures"]:
            print("SELF-TEST FAIL: std 未被 CE-01 拦截")
            return 1
    print("SELF-TEST OK code-excellence-check")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="step 6 设计审查机械层")
    ap.add_argument("--freeze")
    ap.add_argument("--only", default="")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.freeze:
        ap.print_help()
        return 2
    only = {x.strip() for x in args.only.split(",") if x.strip()}
    result = check(Path(args.freeze), only, args.strict)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if (result["failures"] or result["freeze_failures"]) else 0


if __name__ == "__main__":
    sys.exit(main())
