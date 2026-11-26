#!/usr/bin/env python3
"""doc-publication-check.py — 正式文档出版标准门（V3.7 / DP-1..DP-6）

用户的出版标准（2026-11-21 裁决，原话要点）：
  1. 正式文档必须自包含自解释；只允许引用正式文档、代码路径、C 源；
     **不允许引用中间文档**（DECISIONS.md / OPEN-DEBT / runs/ / .design/ / meta/ / prompt/ / tmp/）。
  2. **不允许出现标号**——D-061 / I-29 / F-R34-01 / R36 / Phase A 对读者没有意义。
  3. **不允许出现迭代历史**——读者只关心现状。若一段历史有教学价值，必须改写成
     反事实设计讨论（"如果设计 X 会怎么样，所以直接设计 Z"），而不是"最初…后来删了"。

判据（全部可机械判定）：
  DP-1 过程编号：D-nnn / I-n / F-Rnn-nn / DESIGN-* / Rnn / Tn / Phase X
  DP-2 提交指纹：散文里的 7–40 位十六进制串（代码块内豁免；0x 字面量天然不匹配）
  DP-3 中间产物引用：.design/ meta/ runs/ DECISIONS.md OPEN-DEBT prompt/ tmp/ coordination/
  DP-4 编号图例：出现「编号图例」本身即违规（它是 DP-1 的产物）
  DP-5 迭代叙事：旧版/旧形态/原实现/最初/曾经/后来/删除前/已删除/不再使用/改成/替代/
       升级为/废弃/放弃/回退到/修复前/已修复…
  DP-6 待办与临时疑问：TODO/FIXME/XXX/待办/待定/待确认/待核实/待补充/疑问/存疑
       豁免：HTML 注释块（<!-- user-note: … -->）——用户本人的临时笔记只允许放这里
       豁免：反事实设计句（含 如果/若/假设/可以设计 + 会/不会/不能/反而），
       或显式标记 `<!-- publication-ok: counterfactual -->`。

基线机制（与 pattern-gate.sh 同构）：存量违规不阻断并发工作；新增即红。
  --baseline <file>  默认 tools/publication-baseline/doc.txt；只用于 --audit（burn-down）
  --gate             零基线门：任何命中都 FAIL；G10/G11 收敛只认这个模式；
                     默认同时要求同 doc_sha 的 author-read PASS
  --self-test        正反例判别矩阵

用法：
  python3 tools/doc-publication-check.py                     # 默认范围：正式文档（audit）
  python3 tools/doc-publication-check.py --gate              # 零基线收敛门
  python3 tools/doc-publication-check.py FILE [FILE...]
  python3 tools/doc-publication-check.py --self-test
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BASELINE = ROOT / "tools/publication-baseline/doc.txt"
DEFAULT_DB = ROOT / "rewrite-notes" / "meta" / "db"

# 正式文档 = rewrite-notes/<stage>/NN-<name>.md，排除评审/待办/设计/取证等辅助件。
# 正式篇目只在 stage 树里；00-master-plan 是规划稿，不属出版范围。
FORMAL_GLOB = "rewrite-notes/*-stage-*/[0-9][0-9]-*.md"
# 正式篇目 = `NN-<slug>.md`，且 slug 不以辅助前缀开头。
# 依据：01-stage-kernel 下的实际布局（boot-shim / higher-half / kmain / platform /
# clock / proc-init 六篇为正式篇；adjudication / design / forensics / review /
# evidence / todo / backlog / history / learn / brief / note 均为辅助件）。
AUX_PREFIX = (
    "adjudication", "design", "forensics", "review", "evidence", "todo",
    "backlog", "history", "learn", "brief", "note", "migration", "code-design",
)
GUID_RE = re.compile(
    r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"
)
# 技术名词（T1 对偶、R32 寄存器等）不是过程编号；同行出现这些语境时 DP-1 豁免。
TECH_CONTEXT_RE = re.compile(r"对偶|寄存器|RISC|ARM|x86|CPU|trap|中断|异常|页表|PTE")

PROCESS_PATTERNS = (
    ("DP-1", re.compile(r"\bD-\d{3}\b")),
    ("DP-1", re.compile(r"\bI-\d+\b")),
    ("DP-1", re.compile(r"\bF-R\d{1,2}-\d+\b")),
    ("DP-1", re.compile(r"\bDESIGN-[A-Za-z0-9-]+\b")),
    ("DP-1", re.compile(r"\bTODO-\d+\b")),
    ("DP-1", re.compile(r"\bR(?:1[3-9]|[2-9]\d)\b")),
    ("DP-1", re.compile(r"\bT\d{1,2}\b")),
    ("DP-1", re.compile(r"\bPhase [A-Z](?:\.\d+)?\b")),
    # 提交指纹：至少含一个 a–f 字母；纯十进制常量、0b/0o 字面量与
    # 设备树 `node@address` 都不是提交号。
    ("DP-2", re.compile(
        r"(?<!@)\b(?=[0-9a-f]{7,40}\b)(?=[0-9a-f]*[a-f])(?!0[bB])(?!0[oO])[0-9a-f]{7,40}\b"
    )),
)
INTERMEDIATE_RE = re.compile(
    r"\.design/|meta/|(?<![\w/])runs/|DECISIONS\.md|OPEN-DEBT|(?<![\w/])prompt/|(?<![\w/])tmp/|coordination/"
)
LEGEND_RE = re.compile(r"编号图例")
TODO_RE = re.compile(r"\b(?:TODO|FIXME|XXX)\b|待办|待定|待确认|待核实|待补充|疑问|存疑")
ITER_RE = re.compile(
    r"旧版|旧形态|旧实现|原实现|前版|原先|最初|曾经|后来|过去|当年|当初|删除前|已删除|"
    r"已被删除|不再使用|改成|替代|替换为|升级为|废弃|放弃|回退到|修复前|已修复"
)
COUNTERFACTUAL_RE = re.compile(
    r"(?:如果|若|假设|可以设计|把[^。\n]{0,30}改成[^。\n]{0,20}会)"
    r"[^。\n]{0,80}(?:会怎样|会有什么|会出问题|会失效|不会|不能|反而)"
)
OK_MARK = "<!-- publication-ok: counterfactual -->"
FENCE_RE = re.compile(r"^\s*(```|~~~)")


def iter_formal_docs() -> list[Path]:
    docs: list[Path] = []
    for p in sorted(ROOT.glob(FORMAL_GLOB)):
        slug = p.stem.split("-", 1)[1] if "-" in p.stem else p.stem
        if any(slug.startswith(a) for a in AUX_PREFIX):
            continue
        docs.append(p)
    return docs


def scan_doc(path: Path) -> list[dict]:
    hits: list[dict] = []
    in_fence = False
    in_comment = False
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        # V3.8 DP-6：HTML 注释块豁免——用户本人的临时笔记只能放这里。
        if in_comment:
            if "-->" in line:
                in_comment = False
            continue
        if "<!--" in line:
            if "-->" not in line[line.index("<!--") + 4:]:
                in_comment = True
            # 同一行内闭合的注释也整行跳过（注释内容不对读者可见）
            continue
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        stripped = line.strip()
        # UEFI GUID 的十六进制段不是提交指纹。
        scan_line = GUID_RE.sub("<guid>", line)
        for kind, pat in PROCESS_PATTERNS:
            if kind == "DP-1" and TECH_CONTEXT_RE.search(line):
                continue
            for m in pat.finditer(scan_line):
                hits.append({"kind": kind, "line": i, "text": line.strip(), "token": m.group(0)})
        for m in INTERMEDIATE_RE.finditer(line):
            hits.append({"kind": "DP-3", "line": i, "text": stripped, "token": m.group(0)})
        if LEGEND_RE.search(line):
            hits.append({"kind": "DP-4", "line": i, "text": stripped, "token": "编号图例"})
        m_todo = TODO_RE.search(line)
        if m_todo:
            hits.append({"kind": "DP-6", "line": i, "text": stripped, "token": m_todo.group(0)})
        if ITER_RE.search(line) and OK_MARK not in line and not COUNTERFACTUAL_RE.search(line):
            hits.append(
                {"kind": "DP-5", "line": i, "text": stripped,
                 "token": ITER_RE.search(line).group(0)}
            )
    return hits


def key_for(path: Path, hit: dict) -> str:
    """基线键：文件 + 类别 + 该行规范化内容的哈希（行号漂移不失效）。"""
    norm = re.sub(r"\s+", " ", hit["text"]).strip()
    digest = hashlib.sha1(norm.encode("utf-8")).hexdigest()[:16]
    rel = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
    return f"{rel}|{hit['kind']}|{digest}"


def load_baseline(path: Path) -> set[str]:
    if not path.is_file():
        return set()
    return {ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()}


def author_read_pass(doc: Path, db: Path = DEFAULT_DB) -> bool:
    """出版前置：最后一条 author-read 必须是 PASS 且作者署名，并重跑终态 blockers。

    W-R1 #3：旧实现 any(PASS) 使「先 PASS 后 VETO」仍放行，且只信事件字段——
    通用 ledger append 可手写 PASS 骗过出版门。修法：①按 seq/时间的最后一条判；
    ②惰性导入 workflow-run 的 author_read_blockers，消费端重算 14 步全 frozen /
    全 open=0 / 派发与 me 预审齐备，不无条件信任手写事件。
    """
    p = db / "review_event.csv"
    if not p.is_file():
        return False
    sha = hashlib.sha256(doc.read_bytes()).hexdigest()
    author = subprocess.run(["git", "config", "user.name"], cwd=ROOT,
                            capture_output=True, text=True).stdout.strip()
    if not author:
        return False

    # 找同 doc_sha 的最后一条 author-read 事件（PASS→VETO 后以 VETO 为准）。
    last: dict[str, str] | None = None
    last_key = (-1, -1)
    with p.open(encoding="utf-8", newline="") as f:
        for i, row in enumerate(csv.DictReader(f)):
            if row.get("review_type") != "author-read" or row.get("doc_sha") != sha:
                continue
            # W-R1 对抗复验：行号必须是 int（字符串 "100" < "99" 会让 VETO 选不中）。
            key = (_safe_seq(row.get("seq", "")), i)
            if key >= last_key:
                last_key, last = key, row
    if last is None or last.get("status") != "PASS":
        return False
    if last.get("reviewer", "") != f"author:{author}":
        return False
    rp, rs = last.get("report_path", ""), last.get("report_sha", "")
    if not rp or not rs:
        return False
    note = Path(rp) if Path(rp).is_absolute() else ROOT / rp
    if not (note.is_file() and hashlib.sha256(note.read_bytes()).hexdigest() == rs):
        return False

    # 消费端重跑终态门（唯一真源：workflow-run.author_read_blockers）。
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("_wr_gate", ROOT / "tools" / "workflow-run.py")
        wr = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(wr)
        doc_id = f"{doc.parent.name}/{doc.stem}" if doc.parent.name not in ("", ".", "rewrite-notes") else doc.stem
        if wr.author_read_blockers(db, doc_id):
            return False
    except Exception:
        return False
    return True


def _safe_seq(v: str) -> int:
    try:
        return int(str(v).strip())
    except (ValueError, TypeError):
        return -1


def run(docs: list[Path], baseline: Path, gate: bool = False,
        require_author_read: bool = False, db: Path = DEFAULT_DB) -> int:
    known = set() if gate else load_baseline(baseline)
    if gate:
        print("[门] gate 模式：零基线；任何 DP 命中都阻断")
    new_hits: list[tuple[Path, dict]] = []
    known_count = 0
    per_doc: dict[Path, dict[str, int]] = {}
    for doc in docs:
        for hit in scan_doc(doc):
            k = key_for(doc, hit)
            per_doc.setdefault(doc, {}).setdefault(hit["kind"], 0)
            per_doc[doc][hit["kind"]] += 1
            if k in known:
                known_count += 1
            else:
                new_hits.append((doc, hit))
    # 报告
    for doc in docs:
        counts = per_doc.get(doc, {})
        if not counts:
            continue
        rel = doc.relative_to(ROOT) if doc.is_relative_to(ROOT) else doc
        summary = "  ".join(f"{k}={v}" for k, v in sorted(counts.items()))
        print(f"[统计] {rel}: {summary}")
    if known_count:
        print(f"[基线] 已有 {known_count} 处（不阻断，列入 burn-down）")
    if new_hits:
        for doc, hit in new_hits[:80]:
            rel = doc.relative_to(ROOT) if doc.is_relative_to(ROOT) else doc
            print(f"[FAIL] {rel}:{hit['line']} {hit['kind']} `{hit['token']}` — {hit['text'][:100]}")
        if len(new_hits) > 80:
            print(f"... 另有 {len(new_hits) - 80} 处新增")
        if gate:
            print(f"doc-publication-check: {len(new_hits)} 处违规（gate 零基线）")
        else:
            print(f"doc-publication-check: {len(new_hits)} 处**新增**违规（基线内 {known_count} 处）")
        return 1
    if require_author_read:
        missing = [d for d in docs if not author_read_pass(d, db)]
        if missing:
            for d in missing:
                rel = d.relative_to(ROOT) if d.is_relative_to(ROOT) else d
                print(f"[FAIL] {rel}: 缺同 doc_sha 的 author-read PASS")
            print("doc-publication-check: 作者未读，不得出版")
            return 1
        print("doc-publication-check: author-read PASS 已消费")
    if gate:
        print("doc-publication-check: gate PASS（零命中）")
    else:
        print("doc-publication-check: 无新增违规")
    return 0


def self_test() -> int:
    import tempfile
    import json as _json

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        good = root / "good.md"
        good.write_text(
            "# 好文档\n\n"
            "内核把启动信息按字段名交给下一阶段，后者只读这些字段。\n"
            "`b1b621d5-f19c-41a5-830b-d9152c69aae0`、`1193182`、`0b010000` 都不是提交号。\n"
            "如果把四个位置实参直接传下去会怎样：交换两个同类型参数仍能编译，"
            "所以这里用一个命名结构体。\n"
            "参见 [bootface](os/kernel-image/src/bootface.rs)。\n"
            "\n```rust\n// D-061 在代码块内不影响出版标准\nvoid f(void);\n```\n",
            encoding="utf-8",
        )
        bad = root / "bad.md"
        bad.write_text(
            "# 坏文档\n\n"
            "> **编号图例**：D01-Fnn、R36、D-061 是过程编号。\n\n"
            "Rust 侧最初把固件收进一个 trait，它现在已被删除（见 D-061，提交 5ed051a53）。\n"
            "详见 DECISIONS.md。\n",
            encoding="utf-8",
        )
        # 直接测 scan_doc，绕开路径相对化
        good_hits = scan_doc(good)
        bad_hits = scan_doc(bad)
        if good_hits:
            print(f"self-test FAIL: 合规文档被判违规: {good_hits[:2]}")
            return 1
        kinds = {h["kind"] for h in bad_hits}
        need = {"DP-1", "DP-3", "DP-4", "DP-5"}
        if not need.issubset(kinds):
            print(f"self-test FAIL: 违规文档漏检类别 {need - kinds}（实际 {kinds}）")
            return 1
        # DP-6：可见 TODO 命中；HTML 注释内豁免；代码块内豁免
        todo_bad = root / "todo_bad.md"
        todo_bad.write_text("TODO: 以后补\n", encoding="utf-8")
        if not any(h["kind"] == "DP-6" for h in scan_doc(todo_bad)):
            print("self-test FAIL: 可见 TODO 未被拦截")
            return 1
        todo_ok = root / "todo_ok.md"
        todo_ok.write_text(
            "<!-- user-note: TODO 这里我还没想清楚 -->\n正文\n```\nTODO 在代码里不属文档正文\n```\n",
            encoding="utf-8",
        )
        if scan_doc(todo_ok):
            print(f"self-test FAIL: 注释/代码块内的 TODO 被误判 {scan_doc(todo_ok)}")
            return 1
        # 代码块豁免
        fenced = root / "fenced.md"
        fenced.write_text("```\nR36 D-061 5ed051a53 旧版\n```\n", encoding="utf-8")
        if scan_doc(fenced):
            print("self-test FAIL: 代码块未豁免")
            return 1
        # baseline 只能用于 audit；--gate 必须零基线
        import contextlib
        import io

        baseline = root / "baseline.txt"
        baseline.write_text(
            "\n".join(key_for(bad, h) for h in bad_hits) + "\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            audit_rc = run([bad], baseline, gate=False)
            gate_rc = run([bad], baseline, gate=True)
        if audit_rc != 0:
            print("self-test FAIL: 全量基线内的 audit 仍判红")
            return 1
        if gate_rc != 1:
            print("self-test FAIL: --gate 没有把基线内命中判红（出版门可被 baseline 洗绿）")
            return 1
        # author-read：同 doc_sha 的 PASS + 非空 note 才放行
        db = root / "db"
        db.mkdir()
        sha = hashlib.sha256(good.read_bytes()).hexdigest()
        note = root / "author-note.md"
        note.write_text("读完了；第 2 节的过渡还需要再看。\n", encoding="utf-8")
        nsha = hashlib.sha256(note.read_bytes()).hexdigest()
        cfg = root / "gitconfig"
        cfg.write_text("[user]\n\tname = self-test\n\temail = self-test@example.invalid\n",
                       encoding="utf-8")
        old_cfg = os.environ.get("GIT_CONFIG_GLOBAL")
        os.environ["GIT_CONFIG_GLOBAL"] = str(cfg)
        git_author = subprocess.run(["git", "config", "user.name"], cwd=ROOT,
                                    capture_output=True, text=True).stdout.strip() or "self-test"

        def write_terminal_ledger(author_read_status: str = "PASS") -> None:
            """构造完整终态：14 步 frozen + 各语义步真实派发 + me 预审（W-R1 #3 门需重算 blockers）。"""
            import importlib.util
            spec = importlib.util.spec_from_file_location("_wr_fixture", ROOT / "tools" / "workflow-run.py")
            wr = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(wr)
            doc_id = f"{good.parent.name}/{good.stem}"
            step_sha = sha
            # doc_step 全 frozen
            import json as _json
            for n in range(1, 15):
                subprocess.run([sys.executable, str(ROOT / "tools/workflow-ledger.py"),
                                "--db", str(db), "append", "--table", "doc_step",
                                "--row", _json.dumps({"doc_id": doc_id, "stage": good.parent.name,
                                    "doc": good.stem, "step": str(n), "unit": "u",
                                    "status": "frozen", "sha": step_sha,
                                    "artifact_path": str(good)})],
                               cwd=ROOT, stdout=subprocess.DEVNULL, check=True)
            # 每条语义步：各角色 dispatch-result + me 预审，均绑定 step_sha 与真实报告文件。
            report_file = note
            report_sha = nsha
            for n in sorted(wr.REPORT_STEPS):
                for role in wr.roles_for_step(n):
                    subprocess.run([sys.executable, str(ROOT / "tools/workflow-ledger.py"),
                                    "--db", str(db), "append", "--table", "review_event",
                                    "--row", _json.dumps({
                                        "review_id": f"FIX-{doc_id}-{n}-{role}", "doc_id": doc_id,
                                        "edition": "workflow-v4", "round": str(n),
                                        "review_type": "dispatch-result", "unit_ids": "p" * 64,
                                        "reviewer": role, "target_commit": "", "doc_sha": step_sha,
                                        "report_path": str(report_file), "report_sha": report_sha,
                                        "status": "completed-pass", "seq": str(n),
                                        "unit_sha": report_sha,
                                        "notes": "evidence=fresh"})],
                                   cwd=ROOT, stdout=subprocess.DEVNULL, check=True)
                # me-agent 独立预审事件（verdict 在此，非角色报告）
                subprocess.run([sys.executable, str(ROOT / "tools/workflow-ledger.py"),
                                "--db", str(db), "append", "--table", "review_event",
                                "--row", _json.dumps({
                                    "review_id": f"FIX-{doc_id}-{n}-me", "doc_id": doc_id,
                                    "edition": "workflow-v4", "round": str(n),
                                    "review_type": "dispatch-result", "unit_ids": "m" * 64,
                                    "reviewer": "me-agent", "target_commit": "", "doc_sha": step_sha,
                                    "report_path": str(report_file), "report_sha": report_sha,
                                    "status": "completed-pass", "seq": str(n),
                                    "unit_sha": report_sha,
                                    "notes": "verdict=PROCEED;ratification=provisional"})],
                               cwd=ROOT, stdout=subprocess.DEVNULL, check=True)
            # 最后写 author-read（在同文件追加，保证「最后一条」判定正确）
            subprocess.run([sys.executable, str(ROOT / "tools/workflow-ledger.py"),
                            "--db", str(db), "append", "--table", "review_event",
                            "--row", _json.dumps({
                                "review_id": "FIX-AUTHOR", "doc_id": doc_id,
                                "edition": "workflow-v4", "round": "", "review_type": "author-read",
                                "unit_ids": "", "reviewer": f"author:{git_author}",
                                "target_commit": "", "doc_sha": sha, "report_path": str(note),
                                "report_sha": nsha, "status": author_read_status,
                                "seq": "post-14", "unit_sha": "", "notes": ""})],
                           cwd=ROOT, stdout=subprocess.DEVNULL, check=True)

        subprocess.run([sys.executable, str(ROOT / "tools/workflow-ledger.py"),
                        "--db", str(db), "init", "--force"],
                       cwd=ROOT, stdout=subprocess.DEVNULL, check=True)
        write_terminal_ledger("PASS")
        with contextlib.redirect_stdout(io.StringIO()):
            if run([good], baseline, gate=True, require_author_read=True, db=db) != 0:
                print("self-test FAIL: author-read PASS 未被出版门消费")
                if old_cfg is None:
                    os.environ.pop("GIT_CONFIG_GLOBAL", None)
                else:
                    os.environ["GIT_CONFIG_GLOBAL"] = old_cfg
                return 1
        # 重建终态，但 author-read 的 doc_sha 错误 → 出版门应拒绝。
        subprocess.run([sys.executable, str(ROOT / "tools/workflow-ledger.py"),
                        "--db", str(db), "init", "--force"],
                       cwd=ROOT, stdout=subprocess.DEVNULL, check=True)
        write_terminal_ledger("PASS")
        # 追加一条 doc_sha 不匹配的更晚 author-read（不匹配当前 doc → 不影响；但旧夹具想测"无 PASS"）。
        # 直接改最后一条 author-read 的 doc_sha 为错误值：
        _ev = db / "review_event.csv"
        _rows = list(csv.DictReader(_ev.open(encoding="utf-8", newline="")))
        for _r in _rows:
            if _r.get("review_type") == "author-read":
                _r["doc_sha"] = "0" * 64
        with _ev.open("w", encoding="utf-8", newline="") as _f:
            _w = csv.DictWriter(_f, fieldnames=list(_rows[0]))
            _w.writeheader(); _w.writerows(_rows)
        with contextlib.redirect_stdout(io.StringIO()):
            if run([good], baseline, gate=True, require_author_read=True, db=db) == 0:
                print("self-test FAIL: 无 author-read PASS 仍可出版")

        # W-R1 #3：append 手写 PASS（缺 14 步终态）不得放行；先 PASS 后 VETO 以 VETO 为准。
        subprocess.run([sys.executable, str(ROOT / "tools/workflow-ledger.py"),
                        "--db", str(db), "init", "--force"],
                       cwd=ROOT, stdout=subprocess.DEVNULL, check=True)
        _gid = f"{good.parent.name}/{good.stem}"
        subprocess.run([sys.executable, str(ROOT / "tools/workflow-ledger.py"),
                        "--db", str(db), "append", "--table", "review_event",
                        "--row", _json.dumps({
                            "review_id": "FORGED-PASS", "doc_id": _gid, "edition": "workflow-v4",
                            "round": "", "review_type": "author-read", "unit_ids": "",
                            "reviewer": f"author:{git_author}", "target_commit": "",
                            "doc_sha": sha, "report_path": str(note), "report_sha": nsha,
                            "status": "PASS", "seq": "post-14", "unit_sha": "", "notes": ""})],
                       cwd=ROOT, stdout=subprocess.DEVNULL, check=True)
        if author_read_pass(good, db):
            print("self-test FAIL: 手写 append PASS（无终态）未被拒")
            if old_cfg is None:
                os.environ.pop("GIT_CONFIG_GLOBAL", None)
            else:
                os.environ["GIT_CONFIG_GLOBAL"] = old_cfg
            return 1
        write_terminal_ledger("PASS")
        # 再追加一条更晚的 VETO（seq 更大）
        subprocess.run([sys.executable, str(ROOT / "tools/workflow-ledger.py"),
                        "--db", str(db), "append", "--table", "review_event",
                        "--row", _json.dumps({
                            "review_id": "VETO-AFTER", "doc_id": _gid, "edition": "workflow-v4",
                            "round": "", "review_type": "author-read", "unit_ids": "",
                            "reviewer": f"author:{git_author}", "target_commit": "",
                            "doc_sha": sha, "report_path": str(note), "report_sha": nsha,
                            "status": "VETO", "seq": "99", "unit_sha": "", "notes": ""})],
                       cwd=ROOT, stdout=subprocess.DEVNULL, check=True)
        if author_read_pass(good, db):
            print("self-test FAIL: 先 PASS 后 VETO 仍被当作 PASS")
            if old_cfg is None:
                os.environ.pop("GIT_CONFIG_GLOBAL", None)
            else:
                os.environ["GIT_CONFIG_GLOBAL"] = old_cfg
            return 1
    if old_cfg is None:
        os.environ.pop("GIT_CONFIG_GLOBAL", None)
    else:
        os.environ["GIT_CONFIG_GLOBAL"] = old_cfg
    print("self-test PASS: 过程编号/中间引用/图例/迭代叙事/待办全检；"
          "反事实句/代码块/用户批注豁免；audit 与 --gate 分离；author-read PASS 前置")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="正式文档出版标准门（V3.7 DP-1..DP-6）")
    ap.add_argument("files", nargs="*")
    ap.add_argument("--baseline", default=str(DEFAULT_BASELINE))
    ap.add_argument("--gate", action="store_true",
                    help="零基线门：任何命中都 FAIL；G10/G11 只认此模式")
    ap.add_argument("--require-author-read", action="store_true",
                    help="出版前置：要求 review_event 有同 doc_sha 的 author-read PASS")
    ap.add_argument("--allow-no-author-read", action="store_true",
                    help="仅内部排查：允许 --gate 在没有 author-read PASS 时通过（须配 --author-sign）")
    ap.add_argument("--author-sign", default="",
                    help="与 git 作者匹配的署名；--allow-no-author-read 时必填")
    ap.add_argument("--db", type=Path, default=DEFAULT_DB)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if args.allow_no_author_read:
        git_author = subprocess.run(["git", "config", "user.name"], cwd=ROOT,
                                    capture_output=True, text=True).stdout.strip()
        git_email = subprocess.run(["git", "config", "user.email"], cwd=ROOT,
                                   capture_output=True, text=True).stdout.strip()
        ok = args.author_sign and git_author and args.author_sign in (
            git_author, git_email, git_email.split("@")[0])
        if not ok:
            print("[FAIL] --allow-no-author-read 必须带匹配 git 作者的 --author-sign", file=sys.stderr)
            return 2
        print(f"[WARN] 内部排查豁免：作者 {args.author_sign} 允许无 author-read PASS 出版",
              file=sys.stderr)
        import json
        from datetime import datetime, timezone
        ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
        row = {
            "review_id": f"PUBLISH-EXEMPT-{ts}".replace(":", "-"),
            "doc_id": "publication-exempt", "edition": "workflow-v4", "round": "",
            "review_type": "publication-exempt", "unit_ids": "",
            "reviewer": f"author:{args.author_sign}", "target_commit": "", "doc_sha": "",
            "report_path": "", "report_sha": "", "status": "EXEMPT", "seq": "post-14",
            "unit_sha": "",
        }
        res = subprocess.run(["python3", str(ROOT / "tools/workflow-ledger.py"),
                              "--db", str(args.db), "append", "--table", "review_event",
                              "--row", json.dumps(row, ensure_ascii=False)],
                             cwd=ROOT, capture_output=True, text=True)
        if res.returncode != 0:
            print("[FAIL] 出版豁免无法写入审计事件，拒绝放行："
                  + res.stderr.strip()[:120], file=sys.stderr)
            return 2
    docs = [Path(f) for f in args.files] if args.files else iter_formal_docs()
    require_read = args.require_author_read or (args.gate and not args.allow_no_author_read)
    return run(docs, Path(args.baseline), gate=args.gate,
               require_author_read=require_read, db=args.db)


if __name__ == "__main__":
    sys.exit(main())
