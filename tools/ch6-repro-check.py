#!/usr/bin/env python3
"""ch6-repro-check.py — Ch6 诊断命令可复现检查（R-25）

两层：
  静态：Ch6 至少有一个 bash/sh 命令围栏，每个围栏附近必须有预期输出标注
        （预期：/EXPECT:/期望：/输出：）。
  执行：--run 才真正执行命令（默认不执行），超时可控；用于 QEMU/真机门。
        D01 的实际执行属后验（P4），本工具先保证形状与可重放入口。

用法：
  python3 tools/ch6-repro-check.py <doc>
  python3 tools/ch6-repro-check.py <doc> --run --cwd . --timeout 60
  python3 tools/ch6-repro-check.py --self-test
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

CMD_FENCE_RE = re.compile(r"```(bash|sh|console)\n(.*?)```", re.S)
EXPECT_RE = re.compile(r"(?:预期|EXPECT|期望|输出)\s*[：:]\s*(.+)")
CHAPTER_RE = re.compile(r"^##\s+(.+)$", re.M)


def ch6_body(doc: str) -> str | None:
    marks = list(CHAPTER_RE.finditer(doc))
    for i, m in enumerate(marks):
        title = m.group(1)
        if "诊断" in title or re.match(r"^\s*6[.、 ]", title):
            start = m.end()
            end = marks[i + 1].start() if i + 1 < len(marks) else len(doc)
            return doc[start:end]
    return None


def blocks(body: str) -> list[tuple[str, str]]:
    """返回 (command, expected_text) 列表；expected 取围栏后 5 行里的标注。"""
    out: list[tuple[str, str]] = []
    for m in CMD_FENCE_RE.finditer(body):
        cmd = m.group(2).strip()
        tail = body[m.end():m.end() + 400].splitlines()[:5]
        expected = ""
        for line in tail:
            em = EXPECT_RE.search(line)
            if em:
                expected = em.group(1).strip()
                break
        out.append((cmd, expected))
    return out


def check(doc: Path, run: bool, cwd: Path, timeout: int, strict: bool = False) -> dict:
    text = doc.read_text(encoding="utf-8")
    body = ch6_body(text)
    if body is None:
        return {"doc": str(doc), "commands": 0, "failures": ["找不到 Ch6（标题含「诊断」或 6. 开头）"],
                "warnings": []}
    cmds = blocks(body)
    failures: list[str] = []
    warnings: list[str] = []
    if not cmds:
        failures.append("Ch6 没有 bash/sh 命令围栏")
    for i, (cmd, expected) in enumerate(cmds, 1):
        if not expected:
            msg = f"命令块 {i} 缺预期输出标注（预期：/EXPECT:/期望：）"
            (failures if strict else warnings).append(msg)
            continue
        if run:
            try:
                res = subprocess.run(["bash", "-c", cmd], cwd=cwd, capture_output=True,
                                     text=True, timeout=timeout)
            except subprocess.TimeoutExpired:
                failures.append(f"命令块 {i} 超时（{timeout}s）")
                continue
            if res.returncode != 0:
                failures.append(f"命令块 {i} exit={res.returncode}：{cmd.splitlines()[0][:60]}")
                continue
            if expected not in res.stdout and expected not in res.stderr:
                failures.append(f"命令块 {i} 输出不含预期「{expected}」")
    return {"doc": str(doc), "commands": len(cmds), "failures": failures, "warnings": warnings}


def self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.md"
        good.write_text("""# 文档

## 6. 诊断

```bash
echo hello
```
预期：hello

```bash
printf 'a\\nb\\n'
```
EXPECT: a
""", encoding="utf-8")
        bad = root / "bad.md"
        bad.write_text("""# 文档

## 6. 诊断

```bash
echo hello
```
没有预期输出。
""", encoding="utf-8")
        if check(good, False, root, 10)["failures"]:
            print("SELF-TEST FAIL: 合规 Ch6 被判红")
            return 1
        if not check(bad, False, root, 10, strict=True)["failures"]:
            print("SELF-TEST FAIL: 缺预期输出未拦截（strict）")
            return 1
        if check(bad, False, root, 10)["failures"]:
            print("SELF-TEST FAIL: 默认报告模式不应阻断")
            return 1
        if check(good, True, root, 10)["failures"]:
            print("SELF-TEST FAIL: --run 执行合规命令失败")
            return 1
    print("SELF-TEST OK ch6-repro-check")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Ch6 诊断命令可复现检查")
    ap.add_argument("doc", nargs="?")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--cwd", type=Path, default=Path.cwd())
    ap.add_argument("--timeout", type=int, default=60)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.doc:
        ap.print_help()
        return 2
    p = Path(args.doc)
    if not p.is_file():
        sys.exit(f"ch6-repro-check: 缺文件 {p}")
    result = check(p, args.run, args.cwd, args.timeout, args.strict)
    for w in result["warnings"]:
        print(f"[WARN] {w}")
    for f in result["failures"]:
        print(f"[FAIL] {f}")
    print(f"ch6-repro-check: commands={result['commands']} failures={len(result['failures'])} "
          f"warnings={len(result['warnings'])}")
    return 1 if result["failures"] else 0


if __name__ == "__main__":
    sys.exit(main())
