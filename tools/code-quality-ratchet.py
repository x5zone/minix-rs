#!/usr/bin/env python3
"""code-quality-ratchet.py — Step 5/6 正向质量棘轮（doc 动态作用域）

作用域只从 `--doc-id` 派生：
  * `--source db`：读 <db>/doc_code_ref.csv 中该 doc_id 的全部 code_path（去重、限定在仓库内）；
  * `--source freeze`：读 code-freeze.json 的 files（该文件本身由 doc_id 冻结产生）。
**任何地方都不硬编码篇名**（D00 教训：拿 D01 的判据去判 D02）。

计数口径固定（可复核，改口径必须升基线并要求作者署名）：
  pub_items       ^\\s*pub (async|unsafe|const|extern)* (fn|struct|enum|trait|const|type|static|mod)
  traits          ^\\s*(pub )?trait <name>
  unsafe_blocks   \\bunsafe\\s*\\{
  safety_missing  unsafe 块前 3 行内无 // SAFETY:
  safety_placeholder  SAFETY 行含空话（caller ensures / pointer is valid 等）
  long_fn_100/60  从 fn 行到配对 } 的**有效代码行数**（字符串/注释/空白剔除后）> 100 / > 60
  unfinished      TODO / FIXME / todo! / unimplemented!（注释与宏都算）
  test_fns        #[test] 数量（能力计数器，只许升）
  assert_calls    assert*/assert_eq! 等数量（能力计数器，只许升）
  doc_coverage_pct  pub 项前 3 行内有 /// 的比例（能力计数器，只许升）
  contract_items  pub 项前 8 行内五标签齐全的比例对应的项数（能力计数器，只许升）

成本计数器只许降或持平；能力计数器只许升或持平。基线按 doc_id 存盘，
更新必须带 --author-sign（禁止匿名重设基线）。

用法：
  python3 tools/code-quality-ratchet.py --measure --doc-id <id> [--source db|freeze] [--db D] [--freeze F]
  python3 tools/code-quality-ratchet.py --check   --doc-id <id> [--source db|freeze] [--db D] [--freeze F]
  python3 tools/code-quality-ratchet.py --update-baseline --doc-id <id> --author-sign <name> [--source ...]
  python3 tools/code-quality-ratchet.py --self-test
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT / "rewrite-notes" / "meta" / "db"
BASE_DIR = ROOT / "rewrite-notes" / "meta" / "db" / "ratchet"
COST = ("pub_items", "traits", "unsafe_blocks", "safety_missing",
        "safety_placeholder", "long_fn_100", "long_fn_60", "unfinished")
CAPABILITY = ("test_fns", "assert_calls", "doc_coverage_pct", "contract_items")
METRICS = COST + CAPABILITY
TAGS = ("@semantic", "@c-anchor", "@owner", "@failure", "@test")
PLACEHOLDER = re.compile(r"caller\s+ensures|pointer\s+is\s+valid|assume\s+|guaranteed\s+by\s+caller|safe\s+because", re.I)

PUB_RE = re.compile(r"^\s*pub\s+(?:(?:async|unsafe|const|extern)\s+)*"
                    r"(fn|struct|enum|trait|const|type|static|mod)\s+(\w+)")
TRAIT_RE = re.compile(r"^\s*(?:pub\s+)?trait\s+(\w+)")
UNSAFE_RE = re.compile(r"\bunsafe\s*\{")
LONG_FN_RE = re.compile(r"^\s*(?:pub\s+)?(?:async\s+|unsafe\s+|const\s+)*fn\s+\w+")
UNFINISHED_RE = re.compile(r"TODO|FIXME|todo!\(|unimplemented!\(")
TEST_RE = re.compile(r"^\s*#\[test\]")
ASSERT_RE = re.compile(r"\bassert(?:_eq|_ne|_matches|_!)?\s*!\s*\(")


def _safe_path(raw: str) -> Path | None:
    p = Path(raw)
    if not p.is_absolute():
        p = ROOT / p
    try:
        p = p.resolve()
    except OSError:
        return None
    if p.suffix != ".rs" or not p.is_file():
        return None
    if not str(p).startswith(str(ROOT) + "/"):
        return None
    return p


def doc_files(doc_id: str, db: Path, source: str, freeze: str | None) -> list[Path]:
    """文件集合完全由 doc_id 派生；db 模式跨 step 取全集，freeze 模式取冻结集。"""
    if source == "freeze":
        if not freeze:
            return []
        data = json.loads(Path(freeze).read_text(encoding="utf-8"))
        raw_paths = [str(f.get("path", "")) for f in data.get("files", [])]
    else:
        csv_path = db / "doc_code_ref.csv"
        if not csv_path.is_file():
            return []
        with csv_path.open(newline="", encoding="utf-8") as fh:
            raw_paths = [str(r.get("code_path", "")) for r in csv.DictReader(fh)
                         if r.get("doc_id") == doc_id]
    out: set[Path] = set()
    for raw in raw_paths:
        p = _safe_path(raw)
        if p is not None:
            out.add(p)
    return sorted(out)


def _blank_raw_strings(text: str) -> str:
    """跨行剔除 r"..."/r#"..."#（保留换行以对齐行号）；否则其中的 { } 会被当结构。"""
    def repl(m: re.Match[str]) -> str:
        return re.sub(r"[^\n]", " ", m.group(0))
    return re.sub(r'r(#*)\".*?\"\1', repl, text, flags=re.S)


def _strip_literals(line: str, in_block: bool = False) -> tuple[str, bool]:
    """只剔除**成对**的字符串/字符字面量；`'static`/`'_` 是生命周期不是字符字面量。

    块注释内 `//` 不触发行注释（修 `/* note // hi */`）；跨行状态由 in_block 携带。
    """
    s = re.sub(r"'(?:\\.|[^'\\\n])'", " ", line)
    s = re.sub(r'"(?:\\.|[^"\\\n])*"', " ", s)
    out: list[str] = []
    i, n = 0, len(s)
    while i < n:
        if in_block:
            if s.startswith("*/", i):
                in_block = False; out.append("  "); i += 2
            else:
                out.append("\n" if s[i] == "\n" else " "); i += 1
            continue
        if s.startswith("//", i):
            break
        if s.startswith("/*", i):
            in_block = True; out.append("  "); i += 2
            continue
        out.append(s[i]); i += 1
    return "".join(out), in_block


def _fn_lengths(lines: list[str]) -> list[int]:
    # 全文件一次扫描，块注释状态跨函数携带，不在每个 fn 重置。
    cleaned: list[str] = []
    in_block = False
    for ln in lines:
        c, in_block = _strip_literals(ln, in_block)
        cleaned.append(c)
    lengths: list[int] = []
    for idx, line in enumerate(cleaned):
        if not LONG_FN_RE.match(line):
            continue
        depth = 0
        started = False
        end = idx
        for j in range(idx, len(cleaned)):
            for ch in cleaned[j]:
                if ch == "{":
                    depth += 1; started = True
                elif ch == "}":
                    depth -= 1
            end = j
            if started and depth <= 0:
                break
        if started:
            # 只数有效代码行：纯字符串/注释/空白行不算函数复杂度。
            lengths.append(sum(1 for k in range(idx, end + 1) if cleaned[k].strip()))
    return lengths


def measure_file(path: Path) -> dict[str, float | int]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    lines = raw.splitlines()
    code_lines = _blank_raw_strings(raw).splitlines()
    pubs = [i for i, ln in enumerate(lines) if PUB_RE.match(ln)]
    metrics: dict[str, float | int] = {
        "pub_items": len(pubs),
        "traits": sum(1 for ln in lines if TRAIT_RE.match(ln)),
        "unsafe_blocks": len(UNSAFE_RE.findall(raw)),
        "safety_missing": 0,
        "safety_placeholder": 0,
        "long_fn_100": 0,
        "long_fn_60": 0,
        "unfinished": sum(1 for ln in lines if UNFINISHED_RE.search(ln)),
        "test_fns": sum(1 for ln in lines if TEST_RE.match(ln)),
        "assert_calls": len(ASSERT_RE.findall(raw)),
        "_pub_total": len(pubs),
        "contract_items": 0,
    }
    for idx, ln in enumerate(lines):
        if not UNSAFE_RE.search(ln):
            continue
        window = lines[max(0, idx - 3):idx + 1]
        if not any("// SAFETY:" in w for w in window):
            metrics["safety_missing"] += 1
        elif any(PLACEHOLDER.search(w) for w in window):
            metrics["safety_placeholder"] += 1
    for length in _fn_lengths(code_lines):
        if length > 100:
            metrics["long_fn_100"] += 1
        if length > 60:
            metrics["long_fn_60"] += 1
    documented = 0
    contracted = 0
    for idx in pubs:
        window = lines[max(0, idx - 8):idx]
        if any("///" in w for w in window[-3:]):
            documented += 1
        blob = "\n".join(window)
        if all(tag in blob for tag in TAGS):
            contracted += 1
    metrics["_doc_pub"] = documented
    metrics["contract_items"] = contracted
    return metrics


def measure(files: list[Path]) -> dict[str, float | int]:
    out: dict[str, float | int] = {k: 0 for k in METRICS}
    pub_total = 0
    doc_pub = 0
    for p in files:
        per = measure_file(p)
        for k, v in per.items():
            if k in out:
                out[k] += v
        pub_total += int(per.get("_pub_total", 0))
        doc_pub += int(per.get("_doc_pub", 0))
    # 覆盖率按 pub 项加权：无 pub 项的内部模块是中性文件，不得拉低分数。
    out["doc_coverage_pct"] = round(100.0 * doc_pub / pub_total, 1) if pub_total else 100.0
    return out


def baseline_path(doc_id: str, source: str = "db") -> Path:
    # Step 5 用 db 作用域、Step 6 用 freeze 作用域；文件集不同，基线必须分开，
    # 否则冻结集文件更少会被误判为「能力倒退」。
    slug = re.sub(r"[^A-Za-z0-9_.-]+", "__", doc_id)
    return BASE_DIR / f"{slug}__{source}.json"


def cmd_measure(doc_id: str, db: Path, source: str, freeze: str | None,
                json_out: bool) -> int:
    files = doc_files(doc_id, db, source, freeze)
    result = {"doc_id": doc_id, "source": source, "files": [str(p) for p in files],
              "metrics": measure(files), "recipe": "code-quality-ratchet.py docstring"}
    if json_out:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for k in METRICS:
            print(f"{k}={result['metrics'][k]}")
    return 0


def author_sign_ok(sign: str) -> bool:
    """署名必须是 git 作者；工作树不是 git 仓库时（自测临时目录）只要求非空。"""
    if not sign.strip():
        return False
    if not (ROOT / ".git").exists():
        return True
    res = subprocess.run(["git", "config", "user.name"], cwd=ROOT,
                         capture_output=True, text=True)
    return res.returncode == 0 and sign.strip() == res.stdout.strip()


def cmd_check(doc_id: str, db: Path, source: str, freeze: str | None) -> int:
    files = doc_files(doc_id, db, source, freeze)
    if not files:
        print(f"⛔ doc_id={doc_id} source={source} 无可审文件；"
              "代码步骤必须先 link-code / freeze-code，不得空集放行", file=sys.stderr)
        return 1
    bp = baseline_path(doc_id, source)
    if not bp.is_file():
        print(f"⛔ 基线不存在：{bp}；先用 --update-baseline --author-sign 建立", file=sys.stderr)
        return 1
    base = json.loads(bp.read_text(encoding="utf-8")).get("metrics", {})
    cur = measure(files)
    errs: list[str] = []
    for k in METRICS:
        old = base.get(k, 0)
        new = cur[k]
        if k in COST and new > old:
            errs.append(f"{k}: {old} -> {new}（成本上升）")
        if k in CAPABILITY and new < old:
            errs.append(f"{k}: {old} -> {new}（能力倒退）")
    if errs:
        for e in errs:
            print(f"[FAIL] {e}", file=sys.stderr)
        return 1
    print(f"RATCHET PASS doc_id={doc_id} files={len(files)}")
    return 0


def cmd_delta(doc_id: str, db: Path, source: str, freeze: str | None) -> int:
    """输出当前值与基线的差值，供 workflow-run 的代理量做机械对账。"""
    files = doc_files(doc_id, db, source, freeze)
    if not files:
        print("⛔ 无可审文件", file=sys.stderr)
        return 1
    bp = baseline_path(doc_id, source)
    if not bp.is_file():
        print(f"⛔ 基线不存在：{bp}", file=sys.stderr)
        return 1
    base = json.loads(bp.read_text(encoding="utf-8")).get("metrics", {})
    cur = measure(files)
    delta = {k: cur[k] - base.get(k, 0) for k in METRICS}
    print(json.dumps({"doc_id": doc_id, "source": source, "cur": cur,
                      "base": base, "delta": delta}, ensure_ascii=False))
    return 0


def cmd_update(doc_id: str, db: Path, source: str, freeze: str | None,
               author_sign: str) -> int:
    if not author_sign_ok(author_sign):
        print("⛔ --update-baseline 的 --author-sign 必须是 git 作者本人（禁止匿名或代签重设基线）",
              file=sys.stderr)
        return 1
    files = doc_files(doc_id, db, source, freeze)
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    bp = baseline_path(doc_id, source)
    payload = {"doc_id": doc_id, "author_sign": author_sign.strip(),
               "source": source, "files": [str(p.relative_to(ROOT)) for p in files],
               "metrics": measure(files),
               "recipe": "code-quality-ratchet.py docstring"}
    bp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"RATCHET BASELINE {bp} author={author_sign.strip()} files={len(files)}")
    return 0


def self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        db = root / "db"; db.mkdir()
        monkeypatch = (ROOT, BASE_DIR)
        try:
            globals()["ROOT"] = root
            globals()["BASE_DIR"] = db / "ratchet"
            good = root / "os" / "a.rs"; good.parent.mkdir()
            good.write_text(
                "//! module\n#![no_std]\n"
                "/// @semantic: OS 语义\n/// @c-anchor: minix3/a.c:f\n"
                "/// @owner: boot\n/// @failure: EINVAL\n/// @test: t1\n"
                "pub fn f() {}\n#[test] fn t1() { assert!(true); }\n",
                encoding="utf-8")
            (db / "doc_code_ref.csv").write_text(
                "doc_id,step,code_path,symbol,relation\n"
                f"doc-a,5,{good},f,artifact\n", encoding="utf-8")
            if cmd_measure("doc-a", db, "db", None, False) != 0:
                print("SELF-TEST FAIL: measure"); return 1
            if cmd_update("doc-a", db, "db", None, "tester") != 0:
                print("SELF-TEST FAIL: update"); return 1
            if cmd_check("doc-a", db, "db", None) != 0:
                print("SELF-TEST FAIL: baseline 自身不通过"); return 1
            good.write_text(good.read_text(encoding="utf-8") + "pub fn g() {}\n")
            if cmd_check("doc-a", db, "db", None) == 0:
                print("SELF-TEST FAIL: 成本上升未被拦截"); return 1
            if cmd_update("doc-a", db, "db", None, "") == 0:
                print("SELF-TEST FAIL: 匿名重设基线未被拦截"); return 1
            # 动态作用域：换 doc_id 不继承 doc-a 的文件
            (db / "doc_code_ref.csv").write_text(
                "doc_id,step,code_path,symbol,relation\n"
                "doc-b,5,none.rs,f,artifact\n", encoding="utf-8")
            if doc_files("doc-b", db, "db", None):
                print("SELF-TEST FAIL: doc-b 看到了 doc-a 的文件（作用域写死）"); return 1
        finally:
            globals()["ROOT"] = monkeypatch[0]
            globals()["BASE_DIR"] = monkeypatch[1]
    print("SELF-TEST OK code-quality-ratchet")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Step 5/6 正向质量棘轮（doc 动态作用域）")
    act = ap.add_mutually_exclusive_group(required=True)
    act.add_argument("--measure", action="store_true")
    act.add_argument("--check", action="store_true")
    act.add_argument("--delta", action="store_true")
    act.add_argument("--update-baseline", action="store_true")
    act.add_argument("--self-test", action="store_true")
    ap.add_argument("--doc-id", default="")
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--source", choices=("db", "freeze"), default="db")
    ap.add_argument("--freeze", default="")
    ap.add_argument("--author-sign", default="")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.doc_id:
        ap.error("需要 --doc-id")
    db = Path(args.db)
    freeze = str(ROOT / args.freeze) if args.freeze and not Path(args.freeze).is_absolute() else (args.freeze or None)
    if args.measure:
        return cmd_measure(args.doc_id, db, args.source, freeze, args.json)
    if args.check:
        return cmd_check(args.doc_id, db, args.source, freeze)
    if args.delta:
        return cmd_delta(args.doc_id, db, args.source, freeze)
    return cmd_update(args.doc_id, db, args.source, freeze, args.author_sign)


if __name__ == "__main__":
    sys.exit(main())
