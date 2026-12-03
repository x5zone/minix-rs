#!/usr/bin/env python3
"""regress_gate.py — code 单元的回归门：宿主 cargo test 与 QEMU 真机门，范围由裁决文件给出。

为什么范围要显式裁决：一篇文档引用的 Rust 包可能有十几个，QEMU 脚本近三十个、每个都要
点火；哪些属于本篇的实现、必须跑，是 me-agent / 作者的判断，工具不从引用数去猜。
裁决落在设计文档旁边的两个文件里（随设计冻结、进 git）：

  rewrite-notes/meta/design/<NN>-test-scope.txt    每行一个 cargo 包名
  rewrite-notes/meta/design/<NN>-qemu-scope.txt    每行一个 os/qemu-tests/ 下的脚本名

两个文件首行必须是 `# ruled: <谁> <日期>`；没有这一行，门按「范围未裁决」失败——
不允许「没人判断过」等价于「不用跑」。`#` 之后是注释。

cargo test 在宿主上跑（与 cargo-check 门同一工具链；实测宿主与 CI 镜像同为 rustc 1.94.1）。
CI 镜像的 docker 配方每次都要联网更新 crates.io 索引，无人值守时曾卡死，所以门不走它。
QEMU 脚本的退出码 0 才算过；1 是失败，2 是 SKIP（前置条件缺失）——SKIP 同样算不过，
否则缺固件、缺目标 的机器会静默放行。

用法（仓库根执行）：
  regress_gate.py cargo-test --design rewrite-notes/meta/design/<stage>/<NN>-design.vN.md
  regress_gate.py qemu       --design …
  regress_gate.py suggest    --design … --doc rewrite-notes/<stage>/<NN>-slug.md
      只打印从正文/设计引用的 Rust 路径推导出的包名草稿，供写 test-scope.txt 时参考。
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OS_DIR = ROOT / "os"
LOG_DIR = ROOT / "tmp" / "workflow-wf" / "regress"
RULED = re.compile(r"^#\s*ruled:\s*\S+\s+\d{4}-\d{2}-\d{2}\s*$")
# 任意 os/ 下的路径；是否属于某个 workspace 包由 cargo metadata 的目录前缀判定
RUST_PATH = re.compile(r"(?<![A-Za-z0-9_./-])os/(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+")
# 这些包的宿主测试需要显式特性（AGENTS.md：内核宿主测必须带 mock，默认形态被绊线挡住是设计行为）
DEFAULT_FEATURES = {"minix-kernel": "mock"}


def scope_files(design_rel: str) -> tuple[str, str]:
    """设计文档路径 → (test-scope, qemu-scope) 两个裁决文件的仓库相对路径。"""
    p = Path(design_rel)
    num = p.name[:2]
    return (str(p.with_name(f"{num}-test-scope.txt")), str(p.with_name(f"{num}-qemu-scope.txt")))


def read_scope(path: Path) -> tuple[list[tuple[str, str]], str]:
    """读裁决文件：返回 ((条目, 行内注释), 错误)。条目是去掉注释、去空白后的非空行。"""
    if not path.is_file():
        return [], f"没有裁决文件 {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}"
    lines = path.read_text(encoding="utf-8").split("\n")
    if not lines or not RULED.match(lines[0].strip()):
        return [], (f"{path.name} 首行不是 `# ruled: <谁> <日期>`：范围还没有人裁决过。"
                    "QEMU 范围由 me-agent 判断（prompt/me.md），cargo 范围由主对话提出、设计评审确认")
    items: list[tuple[str, str]] = []
    for raw in lines[1:]:
        text = raw.split("#", 1)[0].strip()
        if not text:
            continue
        name, _, note = text.partition("—")
        name = name.split(" --", 1)[0].strip()
        items.append((name, (note or "").strip()))
    if not items:
        return [], f"{path.name} 在首行之后没有任何条目"
    return items, ""


def workspace_packages() -> dict[str, dict]:
    out = subprocess.run(["cargo", "metadata", "--no-deps", "--format-version", "1"],
                         cwd=OS_DIR, capture_output=True, text=True, timeout=120)
    if out.returncode != 0:
        raise RuntimeError("cargo metadata 失败：" + out.stderr.strip()[-300:])
    pkgs = {}
    for p in json.loads(out.stdout)["packages"]:
        kinds = {k for t in p["targets"] for k in t["kind"]}
        pkgs[p["name"]] = {
            "dir": Path(p["manifest_path"]).parent.relative_to(ROOT).as_posix(),
            "lib": "lib" in kinds,
            "tests": [t["name"] for t in p["targets"] if t["kind"] == ["test"]],
        }
    return pkgs


def test_flags(pkg: dict) -> list[str] | None:
    """宿主测试目标：lib 单测 + tests/ 下的集成测试。不碰 bin（裸机 bin 宿主编不了）。"""
    flags = (["--lib"] if pkg["lib"] else []) + [f for t in pkg["tests"] for f in ("--test", t)]
    return flags or None


def run(cmd: list[str], cwd: Path, timeout: int, log: Path) -> tuple[int | str, str, str]:
    log.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        rc: int | str = r.returncode
        text = r.stdout + r.stderr
    except subprocess.TimeoutExpired as exc:
        rc = f"超时(>{timeout}s)"
        text = (exc.stdout or b"").decode("utf-8", "replace") if isinstance(exc.stdout, bytes) \
            else str(exc.stdout or "")
    log.write_text(text, encoding="utf-8")
    return rc, text, f"{time.time() - t0:.0f}s"


def gate_cargo_test(design: str, timeout: int) -> int:
    scope_rel, _ = scope_files(design)
    items, err = read_scope(ROOT / scope_rel)
    if err:
        print(f"cargo-test: FAIL 范围未裁决——{err}")
        return 1
    try:
        pkgs = workspace_packages()
    except (RuntimeError, subprocess.TimeoutExpired, OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"cargo-test: FAIL {exc}")
        return 1
    bad = 0
    seen: set[str] = set()
    for name, note in items:
        if name in seen:
            continue
        seen.add(name)
        pkg = pkgs.get(name)
        if pkg is None:
            print(f"cargo-test {name}: FAIL 不是本 workspace 的包（{note}）")
            bad += 1
            continue
        flags = test_flags(pkg)
        if flags is None:
            print(f"cargo-test {name}: 无宿主测试目标（{pkg['dir']} 只有 bin/custom-build），跳过")
            continue
        cmd = ["cargo", "test", "-j", "4", "-p", name] + flags
        feats = note.split("features=", 1)[1].split(",")[0].strip() if "features=" in note \
            else DEFAULT_FEATURES.get(name)
        if feats:
            cmd += ["--features", feats]
        rc, text, dur = run(cmd, OS_DIR, timeout, LOG_DIR / f"cargo-test-{name}.log")
        passed = failed = 0
        for m in re.finditer(r"test result: \w+\. (\d+) passed; (\d+) failed", text):
            passed += int(m.group(1)); failed += int(m.group(2))
        if rc == 0:
            print(f"cargo-test {name}: PASS ({passed} passed, {dur}{', ' + feats if feats else ''})")
        else:
            why = next((ln.strip() for ln in text.split("\n") if ln.startswith("error")), "")
            print(f"cargo-test {name}: FAIL rc={rc} ({passed} passed, {failed} failed, {dur}) {why[:140]}"
                  f"  日志 {LOG_DIR.relative_to(ROOT) / f'cargo-test-{name}.log'}")
            bad += 1
    return 1 if bad else 0


def gate_qemu(design: str, timeout: int) -> int:
    _, scope_rel = scope_files(design)
    items, err = read_scope(ROOT / scope_rel)
    if err:
        print(f"qemu-tests: FAIL 范围未裁决——{err}")
        return 1
    bad = 0
    seen: set[str] = set()
    for name, note in items:
        if name in seen:
            continue
        seen.add(name)
        script = ROOT / "os" / "qemu-tests" / name
        if "/" in name or not script.is_file():
            print(f"qemu-tests {name}: FAIL os/qemu-tests/ 下没有这个脚本")
            bad += 1
            continue
        rc, _text, dur = run(["bash", str(script)], ROOT, timeout,
                             LOG_DIR / f"qemu-{script.stem}.log")
        tag = "PASS" if rc == 0 else ("SKIP（前置条件缺失，不算过）" if rc == 2 else "FAIL")
        print(f"qemu-tests {name}: {tag} rc={rc} ({dur}){('  ' + note) if note else ''}"
              f"  日志 {LOG_DIR.relative_to(ROOT) / f'qemu-{script.stem}.log'}")
        if rc != 0:
            bad += 1
    return 1 if bad else 0


def suggest(design: str, doc: str) -> int:
    text = ""
    for rel in (doc, design):
        p = ROOT / rel
        if p.is_file():
            text += p.read_text(encoding="utf-8") + "\n"
    # 引用到的 os/ 路径 → 所属的 workspace 包（按包目录前缀归类）
    refs = sorted("os/" + m.group(0)[3:] for m in RUST_PATH.finditer(text))
    pkgs = workspace_packages()
    hit = [name for name, pkg in sorted(pkgs.items())
           if any(r == pkg["dir"] or r.startswith(pkg["dir"] + "/") for r in refs)]
    rows = [(n, pkgs[n]) for n in hit if test_flags(pkgs[n])]
    bin_only = [n for n in hit if not test_flags(pkgs[n])]
    print(f"# 正文与设计引用的 Rust 包（{len(hit)} 个，其中有宿主测试目标的 {len(rows)} 个）；"
          f"包名草稿如下，裁决后写进 {scope_files(design)[0]}：")
    print("# ruled: <谁> <日期>")
    for name, pkg in rows:
        feats = DEFAULT_FEATURES.get(name, "")
        print(f"{name}{('   # features=' + feats) if feats else ''}")
    if bin_only:
        print(f"# 另有 {len(bin_only)} 个只被引用为路径的 bin-only 包（没有宿主测试目标，通常不列入）："
              + " ".join(bin_only))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="code 单元的回归门（cargo test / QEMU），范围由裁决文件给出")
    ap.add_argument("mode", choices=("cargo-test", "qemu", "suggest"))
    ap.add_argument("--design", required=True, help="设计文档的仓库相对路径")
    ap.add_argument("--doc", default="", help="正文路径（只有 suggest 用）")
    ap.add_argument("--timeout", type=int, default=1800, help="单个包/脚本的秒数上限")
    a = ap.parse_args(argv)
    if a.mode == "suggest":
        return suggest(a.design, a.doc)
    fn = gate_cargo_test if a.mode == "cargo-test" else gate_qemu
    return fn(a.design, a.timeout)


if __name__ == "__main__":
    sys.exit(main())
