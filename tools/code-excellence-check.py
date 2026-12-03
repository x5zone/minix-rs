#!/usr/bin/env python3
"""code-excellence-check.py — 设计审查机械层（CE-01/03/04 硬拦）

只扫 `--freeze` 清单列出的文件，并先校验当前 sha 与清单记下的一致；不扫全仓。
在 tools/wf 下，清单由 `code` 单元从本篇设计声明的代码集（S1）派生，写入
`tmp/.../codeset/<doc>-<unit>-<head12>.json`；`build.rs` 跳过（宿主构建脚本）。
CE-02/05/06/07/08 是报告层，由 `prompt/briefs/design-review.md` 与
`must-items.tsv` 的 report 正则判；本工具输出候选清单，不冒充 PASS。

用法：
  python3 tools/code-excellence-check.py --freeze <code-freeze.json>
  python3 tools/code-excellence-check.py --freeze <json> --only CE-01,CE-04
  python3 tools/code-excellence-check.py --self-test

`--strict` 仅为兼容旧调用保留，当前无效果（`check()` 从未使用它）。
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
    """去掉 //、/* */ 注释与字符串/字符/原始字符串字面量，避免把讲解或诊断文字当成接口泄漏。

    撇号有两种含义：`'a'` 是字符字面量，`'a` / `'static` 是生命周期。旧实现把任何撇号
    都当字符字面量起点，`&'static` 会一路吞到后面注释里的 `page's`，该注释因此漏剥
    （ruling-6 R2：`cow_exec_pf.rs` 的 CE-03 误报）。现在只有「单字符 + 闭合引号」或
    「反斜杠转义 + 闭合引号」才算字符字面量。
    """
    out: list[str] = []
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c == "'":
            j = i + 1
            is_char = False
            if j < n:
                if text[j] == "\\":
                    k = j + 2
                    while k < n and text[k] != "'":
                        k += 1
                    is_char = k < n
                elif text[j] == "'":
                    is_char = False           # `''` 不是字符字面量
                else:
                    is_char = j + 1 < n and text[j + 1] == "'"
            if is_char:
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
            out.append(c); i += 1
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


def has_crate_no_std(text: str) -> bool:
    """crate 根的 `#![...]` 里出现 no_std 即算；支持 `cfg_attr(...)` 的嵌套括号。

    旧正则 `#!\\[(?:cfg_attr\\([^)]*,\\s*)?no_std` 在 `not(test)` 的 `)` 处就截断，
    `#![cfg_attr(not(test), no_std)]`、`#![cfg_attr(all(not(test), target_os = "none"),
    no_std, no_main)]` 都被误判成缺 no_std（ruling-6 R2）。
    """
    for m in re.finditer(r"#!\[", text):
        i, depth = m.end(), 1
        while i < len(text) and depth:
            if text[i] == "[":
                depth += 1
            elif text[i] == "]":
                depth -= 1
            i += 1
        body = text[m.end():i - 1]
        if re.search(r"(?<![A-Za-z0-9_])no_std(?![A-Za-z0-9_])", body):
            return True
    return False


def _cfg_attr_at(text: str, i: int) -> tuple[int, str] | None:
    """从 `i` 起若是一个 `#[cfg(...)]` 属性，返回 (结束下标, 属性内文)。括号配平。"""
    if not text.startswith("#[cfg(", i):
        return None
    j, depth = i + len("#[cfg("), 1
    n = len(text)
    while j < n and depth:
        if text[j] == "(":
            depth += 1
        elif text[j] == ")":
            depth -= 1
        j += 1
    if depth:
        return None
    if j >= n or text[j] != "]":
        return None
    return j + 1, text[i + len("#[cfg("):j - 1]


def strip_cfg_items(text: str, pred: str | None, only_mod: str | None = None) -> str:
    """删掉 `#[cfg(...)]` 门控的条目（use / extern crate / mod / fn / struct / macro_rules），
    花括号配平；其余部分不动。`pred="test"` 匹配任何含 `test` 谓词的 cfg
    （`#[cfg(test)]`、`#[cfg(all(test, feature = "runtime-window"))]`）；
    `pred=None` 匹配任意 cfg，配合 `only_mod` 只删名为该名字的模块
    （`#[cfg(feature = "runtime-window")] pub mod mock` 这类显式 mock）。

    旧实现 `text.split("#[cfg(test)]", 1)[0]` 在 `kernel_info.rs` 这种「第 10 行就有
    `#[cfg(test)] use …`」的文件上只扫前 9 行，是漏扫；`#[cfg(all(test, …))]` 也匹配不到。
    """
    out: list[str] = []
    i, n = 0, len(text)
    while i < n:
        hit = _cfg_attr_at(text, i)
        if hit is None:
            j = text.find("#[cfg(", i + 1)
            if j < 0:
                out.append(text[i:])
                break
            out.append(text[i:j])
            i = j
            continue
        end, body = hit
        if pred == "test":
            matches = bool(re.search(r"(?<![A-Za-z0-9_])test(?![A-Za-z0-9_])", body))
        elif pred is None:
            matches = True
        else:
            matches = bool(re.search(pred, body))
        if not matches:
            out.append(text[i:end])
            i = end
            continue
        j = end
        # 跳过可见性与后续属性（`#[global_allocator]` 之类），找到条目关键字
        while j < n:
            while j < n and text[j] in " \t\r\n":
                j += 1
            if text.startswith("#[", j):
                k = text.find("]", j)
                if k < 0:
                    break
                j = k + 1
                continue
            break
        head = re.match(r"(?:pub(?:\([^)]*\))?\s+)?(use|extern\s+crate|mod|fn|struct|enum|"
                        r"trait|impl|macro_rules!|const|static)\s+([A-Za-z0-9_]*)", text[j:])
        if not head:
            out.append(text[i:end])       # 认不出来：原样保留 cfg 属性
            i = end
            continue
        if only_mod is not None and not (head.group(1) == "mod" and head.group(2) == only_mod):
            out.append(text[i:end])
            i = end
            continue
        start = i
        if head.group(1) == "use":
            k = text.find(";", j)
            i = n if k < 0 else k + 1
        else:
            # 条目体：优先找第一处 `{` 花括号配平；没有就找 `;`
            brace = text.find("{", j)
            semi = text.find(";", j)
            if brace >= 0 and (semi < 0 or brace < semi):
                depth, k = 0, brace
                while k < n:
                    if text[k] == "{":
                        depth += 1
                    elif text[k] == "}":
                        depth -= 1
                        if depth == 0:
                            k += 1
                            break
                    k += 1
                i = k
            elif semi >= 0:
                i = semi + 1
            else:
                i = n
        # 用同样行数的空行占位，避免行号漂移（CE-03 只按路径判，不需要行号；但保守）
        out.append("\n" * text[start:i].count("\n"))
    return "".join(out)


def check_file(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    # test 门控与显式 mock 模块都不算被审目标代码（CE-01/03/04 判的是目标代码）
    trimmed = strip_cfg_items(strip_cfg_items(text, "test"), None, only_mod="mock")
    code = strip_rust_comments(trimmed)
    non_test = trimmed
    res: dict[str, str] = {}
    # CE-01: no_std 边界
    if path.name in ("lib.rs", "main.rs") and not has_crate_no_std(text):
        res["CE-01"] = "FAIL 缺少 #![no_std]"
    elif STD.search(strip_rust_comments(non_test)):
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
    if "os/kernel" in str(path) and re.search(r"\b(?:Rc|RefCell)\s*(?:<|::)",
                                              strip_rust_comments(non_test)):
        res["CE-04"] = "FAIL 内核出现 Rc/RefCell"
    elif "os/kernel" in str(path) and re.search(
            r"\b(?:sleep|schedule)\s*\(|\bIPC\b|\bWaitQueue\b", strip_rust_comments(non_test)):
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
        if p.name == "build.rs":
            # Cargo 构建脚本跑在宿主 std 上，`println!` 是它与 cargo 通信的方式，不是被审目标
            rows.append({"file": str(p), "skipped": "build script (host tooling)"})
            continue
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
        # ---- ruling-6 R2 的八类回归 fixture（红→绿） ----
        def one(name: str, body: str, only: set[str], want_fail: set[str],
                subdir: str = "") -> bool:
            d = root / subdir if subdir else root
            d.mkdir(parents=True, exist_ok=True)
            fp = d / name
            fp.write_text(body, encoding="utf-8")
            fz = root / (name + ".freeze.json")
            fz.write_text(json.dumps({"files": [
                {"path": str(fp), "sha": hashlib.sha256(fp.read_bytes()).hexdigest()}]},
                ensure_ascii=False), encoding="utf-8")
            got = set(check(fz, only, True)["failures"])
            if got != want_fail:
                print(f"SELF-TEST FAIL: {subdir or ''}{name}: 期望 failures={want_fail}，"
                      f"实得 {got}")
                return False
            return True

        cfg_cases = [
            ("cfg_attr1.rs", '#![cfg_attr(not(test), no_std)]\npub fn f() {}\n'),
            ("cfg_attr2.rs", '#![cfg_attr(all(not(test), target_os = "none"), no_std, no_main)]\n'
                             'pub fn f() {}\n'),
            ("cfg_attr3.rs", '#![cfg_attr(not(feature = "runtime-window"), no_std)]\n'
                             'pub fn f() {}\n'),
        ]
        for nm, body in cfg_cases:
            if not one(nm, body, {"CE-01"}, set(), subdir="lib/src"):
                return 1
        if not one("test_mod.rs",
                   '//! x\n#![no_std]\n#[cfg(test)]\nmod tests { use std::vec::Vec; '
                   '#[test] fn t() { let _ = std::string::String::new(); } }\n'
                   'pub fn f() {}\n', {"CE-01"}, set(), subdir="os/kernel/src"):
            return 1
        if not one("mock_mod.rs",
                   '//! x\n#![no_std]\n#[cfg(feature = "runtime-window")]\npub mod mock { '
                   'pub fn f() { println!("x"); } }\npub fn g() {}\n',
                   {"CE-01"}, set(), subdir="os/arch/src"):
            return 1
        if not one("comment_std.rs",
                   '//! x\n#![no_std]\n// std::str::FromStr::from_str 在注释里\n'
                   'pub fn f() {}\n', {"CE-01"}, set(), subdir="lib/src"):
            return 1
        if not one("lifetime_note.rs",
                   '//! x\n#![no_std]\npub fn f(x: &\'static str) -> char { \'a\' }\n'
                   '// PTE 只出现在注释里；page\'s 的撇号不该吞注释\npub fn g() {}\n',
                   {"CE-03"}, set(), subdir="lib/src"):
            return 1
        if not one("kernel_test_refcell.rs",
                   '//! x\n#![no_std]\n#[cfg(test)]\nmod tests { use core::cell::RefCell; '
                   'pub struct M { c: RefCell<u8> } }\npub fn f() {}\n',
                   {"CE-04"}, set(), subdir="os/kernel/src"):
            return 1
        # 负例：真违规仍要红
        if not one("real_std.rs", '//! x\n#![no_std]\nuse std::vec::Vec;\npub fn f() {}\n',
                   {"CE-01"}, {"CE-01"}, subdir="lib/src"):
            return 1
        if not one("real_cr3.rs", "//! x\n#![no_std]\npub fn leak(x: CR3) {}\n",
                   {"CE-03"}, {"CE-03"}, subdir="lib/src"):
            return 1
        if not one("real_rc.rs",
                   '//! x\n#![no_std]\npub fn f() { let _ = alloc::rc::Rc::new(1); }\n',
                   {"CE-04"}, {"CE-04"}, subdir="os/kernel/src"):
            return 1
        bd = root / "boot" / "build.rs"
        bd.parent.mkdir(parents=True, exist_ok=True)
        bd.write_text('use std::env;\nfn main() { println!("cargo:rerun-if-changed=x"); }\n',
                      encoding="utf-8")
        bfz = root / "build-freeze.json"
        bfz.write_text(json.dumps({"files": [
            {"path": str(bd), "sha": hashlib.sha256(bd.read_bytes()).hexdigest()}]}),
            encoding="utf-8")
        if check(bfz, {"CE-01"}, True)["failures"]:
            print("SELF-TEST FAIL: build.rs 的 std/println 被当成 CE-01 违规")
            return 1
    print("SELF-TEST OK code-excellence-check")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="step 6 设计审查机械层")
    ap.add_argument("--freeze")
    ap.add_argument("--only", default="")
    ap.add_argument("--strict", action="store_true",
                    help="仅兼容旧调用；当前无效果")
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
