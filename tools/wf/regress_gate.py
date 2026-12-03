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

qemu 模式点火之前先做一次「路标对账」（me-agent 2026-12-04 代裁 Q3）：范围里每个脚本当作串口路标
用的字面量（`*MARK*="…"` 赋值、读取串口日志的 grep 的字面量参数），必须在 os/boot-shim、
os/kernel-image、os/kernel 的源码里作为字符串字面量存在。对不上就 rc=1，一台 QEMU 都不启动。
起因是两次「清过程标签」的修复改了生产串口行（去掉 ` (d73)`、` (NK4-C jia-an)`），QEMU 脚本还在
匹配旧串：链路其实走到了调度器，测试却判失败。症状词（panic 类）、排除型 grep（-v）、正则元字符
与调试格式串的尾部不算路标；确实无法按字面量核对的行，在脚本行尾写 `# marker-check: skip`。

用法（仓库根执行）：
  regress_gate.py cargo-test --design rewrite-notes/meta/design/<stage>/<NN>-design.vN.md
  regress_gate.py qemu       --design …
  regress_gate.py suggest    --design … --doc rewrite-notes/<stage>/<NN>-slug.md
      只打印从正文/设计引用的 Rust 路径推导出的包名草稿，供写 test-scope.txt 时参考。
  regress_gate.py --self-test
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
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


# -- 路标对账 -----------------------------------------------------------------
MARK_SRC_DIRS = ("os/boot-shim/src", "os/kernel-image/src", "os/kernel/src")
_SKIP_TAG = "# marker-check: skip"           # 写在脚本行尾：这一行的字面量不按字面对账（写明原因）
_MARK_ASSIGN = re.compile(r'^\s*[A-Za-z0-9_]*MARK[A-Za-z0-9_]*="([^"]+)"')
_GREP_SEG = re.compile(r"\bgrep\b((?:(?!\||;|&).)*)")       # grep 自己那一段，到管道/分隔符为止
_QUOTED = re.compile(r""""([^"]*)"|'([^']*)'""")
_ERE_META = re.compile(r"[\[\]*+?{}^|]")     # 扩展正则里这些是元字符
_BRE_META = re.compile(r"[\[\]*^$]")         # 基本正则里只有这些是（`+ ( ) { } |` 是字面量）
_HEX = re.compile(r"0x[0-9a-fA-F]{6,}")
_SYMPTOM = re.compile(r"panic", re.I)        # 症状词由 panic 运行时/固件产生，不来自被审源码
_SRC_LITERAL = re.compile(r'"(?:[^"\\\n]|\\.)*"')
_TRAILING_ARG = re.compile(r"\{[^{}]*\}\s*$")
MIN_LITERAL = 8
MIN_OPEN_PREFIX = 16


def marker_literals(text: str) -> list[tuple[int, str]]:
    """脚本里当作串口路标用的字面量：(行号, 字面量)。规则见模块说明。"""
    out: list[tuple[int, str]] = []
    for n, raw in enumerate(text.split("\n"), 1):
        code = raw.strip()
        if not code or code.startswith("#") or _SKIP_TAG in raw:
            continue
        cands: list[tuple[str, str]] = []
        m = _MARK_ASSIGN.match(raw)
        if m:
            cands.append(("mark", m.group(1)))
        for g in _GREP_SEG.finditer(raw):
            seg = g.group(1)
            invert = re.search(r"(?:^|\s)--invert-match|(?:^|\s)-[a-zA-Z]*v", seg)
            meta = _ERE_META if re.search(r"(?:^|\s)-[a-zA-Z]*E", seg) else _BRE_META
            for q in _QUOTED.finditer(seg):
                lit = q.group(1) if q.group(1) is not None else q.group(2)
                if (invert or "$" in lit or "\\" in lit or len(lit) < MIN_LITERAL or meta.search(lit)
                        or _HEX.search(lit) or lit.startswith("### TEST_RESULT") or _SYMPTOM.search(lit)):
                    continue
                cands.append(("grep", lit))
        for _kind, lit in cands:
            if _kind == "mark" and ("$" in lit or "\\" in lit or len(lit) < MIN_LITERAL):
                continue
            out.append((n, lit))
    return out


def _strip_comments(text: str) -> str:
    """只去注释（`//`、`/* */`），字符串字面量原样保留；字符串里的 `//` 不算注释。"""
    out: list[str] = []
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c == '"' or (c == "'" and i + 1 < n and text[i + 1] == "\\" and i + 3 < n
                        and text[i + 3] == "'"):
            q = c if c == '"' else "'"
            j = i + 1
            while j < n and text[j] != q:
                j += 2 if text[j] == "\\" else 1
            out.append(text[i:j + 1])
            i = j + 1
        elif text.startswith("//", i):
            j = text.find("\n", i)
            i = n if j < 0 else j
        elif text.startswith("/*", i):
            depth, i = 1, i + 2
            while i < n and depth:
                if text.startswith("/*", i):
                    depth, i = depth + 1, i + 2
                elif text.startswith("*/", i):
                    depth, i = depth - 1, i + 2
                else:
                    i += 1
            out.append(" ")
        else:
            out.append(c)
            i += 1
    return "".join(out)


def _rust_string_literals(text: str) -> list[str]:
    """去注释后的双引号字符串字面量（正文，不含引号）。注释里的同名字不算路标的出处。"""
    return [m.group(0)[1:-1] for m in _SRC_LITERAL.finditer(_strip_comments(text))]


def _literal_in_sources(lit: str, literals: list[str]) -> bool:
    for s in literals:
        if lit in s:
            return True
        # 格式串以占位符结尾（`"…: {error:?}"`）：脚本字面量可以在占位符处接着写运行期才有的文本
        head = _TRAILING_ARG.sub("", s)
        if head != s and len(head) >= MIN_OPEN_PREFIX and lit.startswith(head):
            return True
    return False


def marker_check(scripts: list[tuple[str, str]], literals: list[str]) -> tuple[int, list[str]]:
    """对账：(rc, 输出行)。`scripts` 是 (脚本名, 脚本正文)；`literals` 是源码字符串字面量。"""
    fails: list[str] = []
    total = 0
    for name, text in scripts:
        for n, lit in marker_literals(text):
            total += 1
            if not _literal_in_sources(lit, literals):
                fails.append(f'qemu-tests markers: FAIL {name}:{n} "{lit[:70]}" 在 os/ 源码中不存在；'
                             "改路标必须同 commit 改脚本")
    if fails:
        return 1, fails
    return 0, [f"qemu-tests markers: PASS ({total} literals)"]


def source_literals(root: Path) -> list[str]:
    out: list[str] = []
    for d in MARK_SRC_DIRS:
        for p in sorted((root / d).rglob("*.rs")):
            out += _rust_string_literals(p.read_text(encoding="utf-8", errors="replace"))
    return out


def gate_markers(items: list[tuple[str, str]]) -> int:
    scripts = []
    for name, _note in items:
        p = ROOT / "os" / "qemu-tests" / name
        if "/" not in name and p.is_file():       # 不存在的脚本由 gate_qemu 报错
            scripts.append((name, p.read_text(encoding="utf-8", errors="replace")))
    rc, lines = marker_check(scripts, source_literals(ROOT))
    for ln in lines:
        print(ln)
    return rc


def self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        # read_scope：首行必须是 `# ruled: <谁> <日期>`，且首行之后要有条目
        sc = d / "01-qemu-scope.txt"
        sc.write_text("test-a.sh\n", encoding="utf-8")
        if not read_scope(sc)[1]:
            print("SELF-TEST FAIL: 缺 `# ruled:` 首行未被拦截", file=sys.stderr)
            return 1
        sc.write_text("# ruled: me-agent 2026-12-04\n", encoding="utf-8")
        if not read_scope(sc)[1]:
            print("SELF-TEST FAIL: 首行之后没有条目未被拦截", file=sys.stderr)
            return 1
        sc.write_text("# ruled: me-agent 2026-12-04\n# 只有注释\n", encoding="utf-8")
        if not read_scope(sc)[1]:
            print("SELF-TEST FAIL: 只有注释的裁决文件未被拦截", file=sys.stderr)
            return 1
        sc.write_text("# ruled: me-agent 2026-12-04\na.sh — features=x, y # 注释\na.sh\n", encoding="utf-8")
        items, err = read_scope(sc)
        if err or [n for n, _ in items] != ["a.sh", "a.sh"] or items[0][1] != "features=x, y":
            print("SELF-TEST FAIL: read_scope 解析错", file=sys.stderr)
            return 1
        # 路标对账
        src = ['say("### minix-rs kernel image: riscv64 self-boot\\n");',
               'raw_serial_line("boot-shim: kernel + 12 modules loaded");',
               'raw_serial_line("boot-shim: [raw] entering kernel image v1");',
               'panic!("boot-shim: DTB preflight failed: {error:?}");',
               '// 注释里的 "entering scheduler" 不算出处',
               'const S: &str = "entering scheduler";']
        lits: list[str] = []
        for i, s in enumerate(src):
            f = d / f"s{i}.rs"
            f.write_text(s + "\n", encoding="utf-8")
            lits += _rust_string_literals(f.read_text(encoding="utf-8"))
        if any("注释" in x for x in lits):
            print("SELF-TEST FAIL: 注释里的文字被当成了字符串字面量", file=sys.stderr)
            return 1
        good = "\n".join([
            'MARK="### minix-rs kernel image: riscv64 self-boot"',
            'MARK3="boot-shim: [raw] entering kernel image"',
            'MARK_REFUSED="boot-shim: DTB preflight failed: DtbPages(NotAcpiReclaim"',
            'SCHED_MARKER="entering scheduler"',
            'n1=0; grep -qa "boot-shim: kernel + 12 modules loaded" "$SERIAL" && n1=1',
            'grep -qa "### TEST_RESULT: PASS test-x" "$SERIAL"',
            'mdir -i "$IMG" "::/EFI/BOOT" | grep -qiE \'BOOTX64[[:space:]]+EFI\' || {',
            'if grep -qa "$MARK" "$SERIAL" && grep -qaF "$SCHED" "$SERIAL"; then :; fi',
            "if grep -qa 'kernel panic\\|PANIC' \"$SERIAL\"; then :; fi",
            'if grep -qa "panicked at" "$SERIAL"; then :; fi',
            'grep -av "UEFI shell" "$SERIAL" | tail -20',
            'grep -qa "boot-shim: \\[raw\\] entering kernel image v1" "$SERIAL"',
            'grep -qa "table holds 0x0000000000000000 entries" "$SERIAL"',
            'MARK2="### TEST_RESULT: PASS test-x"   # marker-check: skip',
            'MARK_BAD="this one is skipped by the tag"  # marker-check: skip',
            '# MARK_COMMENTED="commented out entirely"',
        ]) + "\n"
        rc, lines = marker_check([("t.sh", good)], lits)
        if rc != 0 or "(5 literals)" not in lines[0]:
            print(f"SELF-TEST FAIL: 合法脚本的字面量数不对或误报：rc={rc} {lines}", file=sys.stderr)
            return 1
        # ② 源文件改一个字符 → 对应字面量 FAIL
        changed = [x.replace("riscv64 self-boot", "riscv64 self start") for x in lits]
        rc, lines = marker_check([("t.sh", good)], changed)
        if rc == 0 or not any("t.sh:1" in ln and "riscv64 self-boot" in ln for ln in lines) \
                or len(lines) != 1:
            print(f"SELF-TEST FAIL: 源码改字后未精确报出该字面量：{lines}", file=sys.stderr)
            return 1
        # 真实漂移形态：旧串带过程标签
        drift = good.replace('riscv64 self-boot"', 'riscv64 self-boot (NK4-C jia-an)"', 1)
        rc, lines = marker_check([("t.sh", drift)], lits)
        if rc == 0 or "NK4-C jia-an" not in lines[0]:
            print("SELF-TEST FAIL: 带过程标签的旧横幅未被判漂移", file=sys.stderr)
            return 1
        # 基本正则里的 `+` 是字面量，要查；扩展正则里的 `+` 是元字符，不查
        only = 'grep -qa "boot-shim: kernel + 12 modules loaded" "$SERIAL"\n'
        if [l for _, l in marker_literals(only)] != ["boot-shim: kernel + 12 modules loaded"] \
                or marker_literals(only.replace("-qa", "-qaE")):
            print("SELF-TEST FAIL: BRE/ERE 元字符判定错", file=sys.stderr)
            return 1
        # 真实漂移形态（2）：`&& n1=1` 链上带括号的旧串
        chain = 'n1=0; grep -qa "boot-shim: uboot leg enter (d73)" "$SERIAL" && n1=1\n'
        rc, lines = marker_check([("t.sh", chain)], lits)
        if rc == 0 or "(d73)" not in lines[0] or "t.sh:1" not in lines[0]:
            print("SELF-TEST FAIL: && 链上带括号的旧串未被判漂移", file=sys.stderr)
            return 1
        rc, _ = marker_check([("t.sh", chain.replace(" (d73)", ""))], lits + ["boot-shim: uboot leg enter"])
        if rc != 0:
            print("SELF-TEST FAIL: 去掉过程标签的新串被误报", file=sys.stderr)
            return 1
        # 格式串占位符之后的尾部不要求字面量存在；前缀变了照样报
        rc, _ = marker_check([("t.sh", 'MARK_R="boot-shim: DTB preflight failed: DtbPages(NotAcpiReclaim"\n')],
                             lits)
        if rc != 0:
            print("SELF-TEST FAIL: 以占位符结尾的格式串被误报", file=sys.stderr)
            return 1
        rc, lines = marker_check([("t.sh", 'MARK_R="boot-shim: DTB preflight refused: DtbPages"\n')], lits)
        if rc == 0:
            print("SELF-TEST FAIL: 格式串前缀漂移未被发现", file=sys.stderr)
            return 1
    print("SELF-TEST PASS regress_gate（read_scope 三条负例 + 路标对账）")
    return 0


def gate_qemu(design: str, timeout: int) -> int:
    _, scope_rel = scope_files(design)
    items, err = read_scope(ROOT / scope_rel)
    if err:
        print(f"qemu-tests: FAIL 范围未裁决——{err}")
        return 1
    if gate_markers(items):
        return 1                 # 路标对不上就不点火：省下二十多分钟，也避免拿旧串判链路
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
    if argv is None:
        argv = sys.argv[1:]
    if "--self-test" in argv:
        return self_test()
    a = ap.parse_args(argv)
    if a.mode == "suggest":
        return suggest(a.design, a.doc)
    fn = gate_cargo_test if a.mode == "cargo-test" else gate_qemu
    return fn(a.design, a.timeout)


if __name__ == "__main__":
    sys.exit(main())
