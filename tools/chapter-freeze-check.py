#!/usr/bin/env python3
"""chapter-freeze-check.py — 章冻结对账（V3.13 / §Phase 1.2，2026-11-24 修补）

对账五件产物，fail-closed：
  CHAPTER-FREEZE.md ↔ 当前正文 ↔ 当前章切片 ↔ 六视角报告/manifest ↔ events.csv。

V3.13 修补（D01 诊断后）：
- 冻结必须写 `DOC-SHA256: <64hex>`，并与当前正文 sha 一致；旧格式直接判红。
- 每个 `## ChN` 节的 `sha256` 必须等于**从当前正文重新切出的**章切片 sha，
  不再接受“快照目录里存在某个历史 sha”这种过期证明。
- manifest 的 `VERDICT: PASS` 不再是手写结论：逐份解析六视角报告的
  `VERDICT` 与 `HARD-REJECTIONS`，任何一份不过或 HARD>0 都与 PASS 冲突。
- `STATUS: FROZEN` 与 `REPAIR-STALE`/`STATUS: STALE` 互斥；带 stale 标记的
  文件只能作历史证据。
- 每个章级六视角报告必须写 `INPUT-SHA256: <64hex>`，且等于**当前章切片**的
  sha；缺这一行或与当前切片不符，报告作废（面板输入 sha 断言）。
- `chapter-freeze` 事件改为**一条 doc-level 事件**（`unit_ids` 覆盖全部章），
  避免六章共用一份报告时被 events.csv 的全局 report_sha 去重判成重复。
- 事件取“最新一条”（含 planned），最新一条不是 completed-pass 即失败；
  旧实现只筛 completed，后来的 planned 重跑不会作废旧 pass。

约定：
- `CHAPTER-FREEZE.md` 顶部：`DOC-SHA256: <64hex>`、`STATUS: FROZEN`。
- 每个 `## ChN` 节：`sha256: <64hex>`、`章切片：<path>`、`摘要：<path>`。
- `v312/chapters/chN-manifest.md`：`VERDICT: PASS` + `REPORTS:` 列表。
- `chapters/chN/` 下除 `superseded/`、`INTERFACE-SUMMARY.md` 外每份报告必须登记。

用法：
  python3 tools/chapter-freeze-check.py <doc> --run-dir <v312> [--chapter N] [--events PATH]
  python3 tools/chapter-freeze-check.py --self-test
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CH_RE = re.compile(r"^##\s+Ch(\d+)\b", re.MULTILINE)
MANIFEST_RE = re.compile(r"^\s*-\s+(\S+\.md)\s+([0-9a-f]{64})\s*$", re.MULTILINE)
DOC_SHA_RE = re.compile(r"(?mi)^\s*DOC-SHA256\s*[:：]\s*([0-9a-f]{64})\s*$")
STATUS_RE = re.compile(r"(?mi)^\s*STATUS\s*[:：]\s*(FROZEN|STALE)\s*$")
SLICE_SHA_RE = re.compile(r"(?mi)^\s*-\s*sha256\s*[:：]\s*`?([0-9a-f]{64})`?\s*$")
INPUT_SHA_RE = re.compile(r"(?mi)^\s*INPUT-SHA256\s*[:：]\s*([0-9a-f]{64})\s*$")
VERDICT_RE = re.compile(r"(?mi)^\s*VERDICT\s*[:：]\s*([^\n]+)$")
HARD_RE = re.compile(r"(?mi)^\s*HARD-REJECTIONS?\s*[:：]\s*(\d+)\b")

CORE_ROLES = {
    "beginner-me": ("beginner",),
    "g18": ("g18",),
    "editor": ("editor",),
    "navigator": ("navigator",),
    "reference": ("reference",),
    "instructional": ("instructional",),
}


def core_role(name: str) -> str | None:
    for role, prefixes in CORE_ROLES.items():
        if any(name.startswith(prefix) for prefix in prefixes):
            return role
    return None


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def freeze_sections(text: str) -> dict[int, str]:
    out: dict[int, str] = {}
    marks = list(CH_RE.finditer(text))
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        out[int(m.group(1))] = text[m.start():end]
    return out


def event_rows(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def unit_ids(row: dict) -> set[str]:
    raw = str(row.get("unit_ids", "")).strip()
    return {x for x in re.split(r"[\s,;]+", raw) if x} if raw else set()


def unit_has(row: dict, n: int) -> bool:
    return str(n) in unit_ids(row)


def _seq(row: dict) -> int:
    try:
        return int(str(row.get("seq") or "").strip())
    except ValueError:
        return -1


def doc_id_candidates(doc: Path) -> set[str]:
    """events.csv 的 doc_id 形如 `01-stage-kernel/01-boot-shim-bootstrap`；
    兼容裸 stem / 带 .md 的写法，避免跨文档事件被选中。"""
    p = doc.resolve()
    ids = {p.name}
    for base in (ROOT / "rewrite-notes", ROOT):
        try:
            ids.add(str(p.relative_to(base).with_suffix("")))
        except ValueError:
            pass
    return ids


def latest_event(rows: list[dict], n: int | None, typ: str,
                 doc_ids: set[str] | None = None) -> dict | None:
    """最新一条事件（含 planned）；n=None 表示 doc-level 事件。

    V3.13 修补：必须按 doc_ids 限定文档。events.csv 是全局账本，不筛 doc_id
    时另一篇的更高 seq 事件会被误选。
    """
    hits = []
    for i, r in enumerate(rows):
        if r.get("review_type") != typ:
            continue
        if doc_ids is not None and r.get("doc_id") not in doc_ids:
            continue
        if n is not None and not unit_has(r, n):
            continue
        hits.append((i, r))
    if not hits:
        return None
    return max(hits, key=lambda ir: (_seq(ir[1]), ir[0]))[1]


def resolve_path(raw: str, run_dir: Path) -> Path:
    p = Path(raw)
    if p.is_absolute():
        return p
    for base in (Path.cwd(), run_dir, run_dir.parent):
        cand = base / p
        if cand.is_file():
            return cand
    return Path.cwd() / p


def current_slice_bytes(doc: Path, n: int) -> tuple[bytes | None, str | None]:
    extract = Path(__file__).resolve().parent / "extract-chapter-slice.py"
    cp = subprocess.run(
        [sys.executable, str(extract), str(doc), "--chapter", str(n), "--stdout"],
        capture_output=True,
    )
    if cp.returncode != 0:
        err = cp.stderr.decode("utf-8", "replace").strip()
        return None, f"extract-chapter-slice 失败（Ch{n}）：{err[:200]}"
    return cp.stdout, None


def _verdict_one(v: str) -> str:
    v = v.strip().upper()
    if v.startswith("NOT"):
        return "FAIL"
    if v.startswith("READABLE"):
        return "READABLE"
    if v.startswith("READY"):
        return "READY"
    if v.startswith("PASS"):
        return "FAIL" if ("WITH" in v or "FIX" in v) else "PASS"
    return "FAIL"


def verdict_token(text: str) -> str | None:
    """解析报告里**所有** VERDICT 行；任何一行 FAIL 即 FAIL。

    只取第一条会被“先引模板 PASS、后写真实 NOT-READABLE”绕过。
    """
    vals = [_verdict_one(v) for v in VERDICT_RE.findall(text)]
    if not vals:
        return None
    if "FAIL" in vals:
        return "FAIL"
    for token in ("PASS", "READABLE", "READY"):
        if token in vals:
            return token
    return "FAIL"


def hard_count(text: str) -> int | None:
    """取所有 HARD-REJECTIONS 的最大值；任何一条 >0 都不能算 0。"""
    vals = [int(v) for v in HARD_RE.findall(text)]
    return max(vals) if vals else None


def check_event_report(row: dict, run_dir: Path, label: str, errs: list[str],
                       doc_sha: str | None = None) -> Path | None:
    raw = row.get("report_path", "")
    rp = resolve_path(raw, run_dir)
    if not rp.is_file():
        errs.append(f"{label} 报告不存在：{raw}")
        return None
    want = str(row.get("report_sha") or "").strip()
    status = str(row.get("status") or "")
    if not status.startswith("completed-pass"):
        errs.append(f"{label} 最新事件不是 completed-pass：{status or '<empty>'}")
    if not want:
        errs.append(f"{label} 事件缺 report_sha")
    elif sha(rp) != want:
        errs.append(f"{label} 事件 report_sha 与当前文件不符：{raw}")
    if doc_sha is not None:
        got = str(row.get("doc_sha") or "").strip()
        if not got:
            errs.append(f"{label} 事件缺 doc_sha")
        elif got != doc_sha:
            errs.append(
                f"{label} 事件 doc_sha={got[:8]} 与当前正文 {doc_sha[:8]} 不符；"
                "正文已变，必须重跑该事件")
    return rp


def check_manifest(
    man: Path, n: int, doc: Path, errs: list[str]
) -> tuple[list[tuple[str, str]], dict[str, Path]]:
    """解析 manifest，并逐份验证报告 verdict/输入 sha。返回 (listed, paths)。"""
    listed: list[tuple[str, str]] = []
    paths: dict[str, Path] = {}
    if not man.is_file():
        errs.append(f"Ch{n} 缺六视角 manifest：{man}")
        return listed, paths
    data, err = current_slice_bytes(doc, n)
    cur_slice_sha = hashlib.sha256(data or b"").hexdigest() if not err else None
    if err:
        errs.append(err)
    mt = man.read_text(encoding="utf-8", errors="replace")
    if "VERDICT: PASS" not in mt or "REPORTS:" not in mt:
        errs.append(f"Ch{n} manifest 缺 VERDICT: PASS 或 REPORTS:")
    listed = MANIFEST_RE.findall(mt)
    if len(listed) < 6:
        errs.append(f"Ch{n} manifest 只列 {len(listed)} 份报告；至少 6")
    names = {name for name, _ in listed}
    for role, prefixes in CORE_ROLES.items():
        if not any(name.startswith(prefixes) for name in names):
            errs.append(f"Ch{n} manifest 缺 {role} 角色报告")
    for name, h in listed:
        rp = man.parent / f"ch{n}" / name
        if not rp.is_file():
            errs.append(f"Ch{n} manifest 指向不存在的报告：{name}")
            continue
        paths[name] = rp
        if sha(rp) != h:
            errs.append(f"Ch{n} manifest 报告 sha 不符：{name}")
            continue
        txt = rp.read_text(encoding="utf-8", errors="replace")
        inm = INPUT_SHA_RE.search(txt)
        if not inm:
            errs.append(f"Ch{n} {name} 缺 INPUT-SHA256：面板未声明实际读的切片")
        elif cur_slice_sha and inm.group(1) != cur_slice_sha:
            errs.append(
                f"Ch{n} {name} INPUT-SHA256={inm.group(1)[:8]} 与当前切片 "
                f"{cur_slice_sha[:8]} 不符；报告读的是旧切片")
        v = verdict_token(txt)
        if v is None:
            errs.append(f"Ch{n} {name} 缺 VERDICT 头")
            continue
        if v not in ("PASS", "READABLE", "READY"):
            errs.append(f"Ch{n} {name} VERDICT={v}，manifest 却写 PASS")
        hard = hard_count(txt)
        if core_role(name) and hard is None:
            errs.append(f"Ch{n} {name} 缺 HARD-REJECTIONS 头")
        if hard is not None and hard > 0:
            errs.append(f"Ch{n} {name} HARD-REJECTIONS={hard}，manifest 却写 PASS")
    # fail-closed: no unreferenced reports
    d = man.parent / f"ch{n}"
    if d.is_dir():
        for p in d.glob("*.md"):
            if p.name == "INTERFACE-SUMMARY.md":
                continue
            if p.name not in names:
                errs.append(f"Ch{n} 报告未登记到 manifest：{p.name}")
    return listed, paths


def check(doc: Path, run_dir: Path, events: Path, only: int | None) -> list[str]:
    errs: list[str] = []
    if not doc.is_file():
        return [f"doc 不存在：{doc}"]
    freeze = run_dir / "CHAPTER-FREEZE.md"
    if not freeze.is_file():
        return [f"缺 {freeze}"]
    text = freeze.read_text(encoding="utf-8", errors="replace")

    # 1) doc binding + status
    cur_doc = sha(doc)
    dm = DOC_SHA_RE.search(text)
    if not dm:
        errs.append("CHAPTER-FREEZE.md 缺 DOC-SHA256：冻结未绑定当前正文")
    elif dm.group(1) != cur_doc:
        errs.append(f"DOC-SHA256 失配：freeze {dm.group(1)} vs 当前 {cur_doc}")
    if "REPAIR-STALE" in text:
        errs.append("CHAPTER-FREEZE.md 标 REPAIR-STALE：只作历史证据，不得当冻结凭证")
    statuses = [s.upper() for s in STATUS_RE.findall(text)]
    if statuses:
        bad = sorted({s for s in statuses if s != "FROZEN"})
        if bad:
            errs.append(f"STATUS 含 {bad}：冻结已失效（FROZEN 与 STALE 互斥）")
    elif "VERDICT: FROZEN" not in text:
        errs.append("CHAPTER-FREEZE.md 缺 STATUS: FROZEN")

    secs = freeze_sections(text)
    rows = event_rows(events)
    if not rows:
        errs.append(f"events.csv 为空或不存在：{events}")
    all_chapters = sorted(secs)
    chapters = [only] if only else all_chapters
    doc_ids = doc_id_candidates(doc)

    # 2) one doc-level chapter-freeze event covering all chapters
    freeze_ev = latest_event(rows, None, "chapter-freeze", doc_ids)
    if not freeze_ev:
        errs.append("缺 chapter-freeze 事件")
    else:
        covered = unit_ids(freeze_ev)
        missing = [str(n) for n in all_chapters if str(n) not in covered]
        if missing:
            errs.append(
                "chapter-freeze 事件未覆盖全部章：缺 " + ",".join(missing)
                + "（V3.13 要求一条 doc-level 事件，unit_ids=1,2,...；不再按章拆六条）")
        rp = check_event_report(freeze_ev, run_dir, "chapter-freeze", errs, doc_sha=cur_doc)
        if rp and rp.resolve() != freeze.resolve():
            errs.append("chapter-freeze 事件未指向 CHAPTER-FREEZE.md")
        if rp and "STATUS: FROZEN" not in rp.read_text(encoding="utf-8", errors="replace") \
                and "VERDICT: FROZEN" not in rp.read_text(encoding="utf-8", errors="replace"):
            errs.append("chapter-freeze 报告缺 STATUS: FROZEN")

    for n in chapters:
        if n not in secs:
            errs.append(f"CHAPTER-FREEZE.md 缺 Ch{n} 节")
            continue
        sec = secs[n]
        m = SLICE_SHA_RE.search(sec)
        if not m:
            errs.append(f"Ch{n} 节缺 `- sha256: <64hex>`")
            continue
        want = m.group(1)
        # current slice must equal the frozen sha
        data, err = current_slice_bytes(doc, n)
        if err:
            errs.append(err)
        elif hashlib.sha256(data or b"").hexdigest() != want:
            errs.append(
                f"Ch{n} 当前切片 sha 与冻结不一致：freeze {want} vs 当前 "
                f"{hashlib.sha256(data or b'').hexdigest()}；正文已变，必须重跑六视角并重新冻结")
        # the declared snapshot must exist and match
        sl = re.search(r"章切片：\s*`([^`]+)`", sec)
        if not sl:
            errs.append(f"Ch{n} 节缺 `章切片：` 路径")
        else:
            sp = resolve_path(sl.group(1), run_dir)
            if not sp.is_file():
                errs.append(f"Ch{n} 章切片文件不存在：{sl.group(1)}")
            elif sha(sp) != want:
                errs.append(f"Ch{n} 章切片快照 sha 与 freeze 记录不一致：{sl.group(1)}")
        # summary path + faithful verdict
        sm = re.search(r"摘要：\s*`([^`]+)`", sec)
        if not sm:
            errs.append(f"Ch{n} 节缺 `摘要：` 路径")
        else:
            sp = resolve_path(sm.group(1), run_dir)
            if not sp.is_file():
                errs.append(f"Ch{n} 摘要文件不存在：{sm.group(1)}")
        # manifest + per-report verdicts
        man = run_dir / "chapters" / f"ch{n}-manifest.md"
        check_manifest(man, n, doc, errs)
        # events per chapter
        cr = latest_event(rows, n, "chapter-review", doc_ids)
        if not cr:
            errs.append(f"Ch{n} 缺 chapter-review 事件")
        else:
            rp = check_event_report(cr, run_dir, f"Ch{n} chapter-review", errs, doc_sha=cur_doc)
            if rp and man.is_file() and rp.resolve() != man.resolve():
                errs.append(f"Ch{n} chapter-review 事件未指向 manifest：{cr.get('report_path')}")
        sf = latest_event(rows, n, "summary-faithful", doc_ids)
        if not sf:
            errs.append(f"Ch{n} 缺 summary-faithful 事件")
        else:
            rp = check_event_report(sf, run_dir, f"Ch{n} summary-faithful", errs, doc_sha=cur_doc)
            if rp and "VERDICT: FAITHFUL" not in rp.read_text(encoding="utf-8", errors="replace"):
                errs.append(f"Ch{n} summary-faithful 报告缺 VERDICT: FAITHFUL")
    return errs


def _write_events(path: Path, rows: list[dict]) -> None:
    fields = ["review_id", "doc_id", "edition", "round", "review_type", "unit_ids",
              "reviewer", "target_commit", "doc_sha", "report_path", "report_sha",
              "status", "seq", "unit_sha"]
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def _fixture(root: Path) -> tuple[Path, Path, Path, Path]:
    run = root / "run"
    (run / "chapter-slices").mkdir(parents=True)
    (run / "chapters" / "ch1").mkdir(parents=True)
    (run / "summaries").mkdir(parents=True)
    doc = root / "doc.md"
    doc.write_text("# doc\n\n## 1. 概述\n\n正文\n", encoding="utf-8")
    data, err = current_slice_bytes(doc, 1)
    assert not err and data is not None, err
    sl = run / "chapter-slices" / "ch1-abc.md"
    sl.write_bytes(data)
    h = sha(sl)
    names = ("beginner-me.md", "g18.md", "editor.md",
             "navigator.md", "reference.md", "instructional.md")
    reports = []
    for name in names:
        p = run / "chapters" / "ch1" / name
        p.write_text(
            f"DOC: doc.md\nINPUT-SHA256: {h}\nVERDICT: READABLE\nHARD-REJECTIONS: 0\n",
            encoding="utf-8")
        reports.append(f"- {name} {sha(p)}")
    man = run / "chapters" / "ch1-manifest.md"
    man.write_text("DOC: doc.md\nVERDICT: PASS\nREPORTS:\n" + "\n".join(reports) + "\n",
                   encoding="utf-8")
    summ = run / "summaries" / "ch1-summary-verification.md"
    summ.write_text("DOC: doc.md\nVERDICT: FAITHFUL\n", encoding="utf-8")
    freeze = run / "CHAPTER-FREEZE.md"
    freeze.write_text(
        f"DOC-SHA256: {sha(doc)}\nSTATUS: FROZEN\n\n## Ch1 概述\n"
        f"- sha256: {h}\n- 章切片：`{sl}`\n- 摘要：`{summ}`\n",
        encoding="utf-8")
    ev = root / "events.csv"
    _write_events(ev, [
        {"review_id": "CR-1", "doc_id": "doc.md", "review_type": "chapter-review",
         "unit_ids": "1", "report_path": str(man), "report_sha": sha(man),
         "doc_sha": sha(doc), "status": "completed-pass", "seq": "1"},
        {"review_id": "SF-1", "doc_id": "doc.md", "review_type": "summary-faithful",
         "unit_ids": "1", "report_path": str(summ), "report_sha": sha(summ),
         "doc_sha": sha(doc), "status": "completed-pass", "seq": "2"},
        {"review_id": "CF-1", "doc_id": "doc.md", "review_type": "chapter-freeze",
         "unit_ids": "1", "report_path": str(freeze), "report_sha": sha(freeze),
         "doc_sha": sha(doc), "status": "completed-pass", "seq": "3"},
    ])
    return doc, run, ev, freeze


def self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        doc, run, ev, freeze = _fixture(root)
        h = sha(run / "chapter-slices" / "ch1-abc.md")
        if check(doc, run, ev, 1):
            print("self-test FAIL: 合法冻结被判红：" + "; ".join(check(doc, run, ev, 1)[:2]),
                  file=sys.stderr)
            return 1
        good_freeze = freeze.read_text(encoding="utf-8")
        good_doc = doc.read_text(encoding="utf-8")
        # report input sha must match the current chapter slice
        ed = run / "chapters" / "ch1" / "editor.md"
        good_editor = ed.read_text(encoding="utf-8")
        ed.write_text(good_editor.replace(f"INPUT-SHA256: {h}", "INPUT-SHA256: " + "0" * 64),
                      encoding="utf-8")
        man = run / "chapters" / "ch1-manifest.md"
        man.write_text(man.read_text(encoding="utf-8").replace(
            [x for x in MANIFEST_RE.findall(man.read_text(encoding="utf-8"))
             if x[0] == "editor.md"][0][1], sha(ed)), encoding="utf-8")
        if not any("INPUT-SHA256=" in e for e in check(doc, run, ev, 1)):
            print("self-test FAIL: 旧切片 INPUT-SHA256 未拦", file=sys.stderr); return 1
        ed.write_text(good_editor, encoding="utf-8")
        man.write_text(man.read_text(encoding="utf-8").replace(
            [x for x in MANIFEST_RE.findall(man.read_text(encoding="utf-8"))
             if x[0] == "editor.md"][0][1], sha(ed)), encoding="utf-8")
        # doc changed -> DOC-SHA256 mismatch
        doc.write_text(good_doc + "\n新增一行\n", encoding="utf-8")
        if not any("DOC-SHA256 失配" in e for e in check(doc, run, ev, 1)):
            print("self-test FAIL: doc sha 变化未拦", file=sys.stderr); return 1
        doc.write_text(good_doc, encoding="utf-8")
        # current slice changed (doc body) -> current slice mismatch
        doc.write_text(good_doc.replace("正文", "正文改了"), encoding="utf-8")
        if not any("当前切片 sha 与冻结不一致" in e for e in check(doc, run, ev, 1)):
            print("self-test FAIL: 当前切片变化未拦", file=sys.stderr); return 1
        doc.write_text(good_doc, encoding="utf-8")
        # report verdict NOT-READABLE while manifest says PASS
        ed = run / "chapters" / "ch1" / "editor.md"
        ed.write_text(f"DOC: doc.md\nINPUT-SHA256: {h}\nVERDICT: NOT-READABLE\nHARD-REJECTIONS: 0\n",
                      encoding="utf-8")
        man = run / "chapters" / "ch1-manifest.md"
        man.write_text(man.read_text(encoding="utf-8").replace(
            [x for x in MANIFEST_RE.findall(man.read_text(encoding="utf-8"))
             if x[0] == "editor.md"][0][1], sha(ed)), encoding="utf-8")
        if not any("VERDICT=FAIL" in e for e in check(doc, run, ev, 1)):
            print("self-test FAIL: NOT-READABLE 未拦", file=sys.stderr); return 1
        ed.write_text(f"DOC: doc.md\nINPUT-SHA256: {h}\nVERDICT: READABLE\nHARD-REJECTIONS: 1\n",
                      encoding="utf-8")
        man.write_text(man.read_text(encoding="utf-8").replace(
            [x for x in MANIFEST_RE.findall(man.read_text(encoding="utf-8"))
             if x[0] == "editor.md"][0][1], sha(ed)), encoding="utf-8")
        if not any("HARD-REJECTIONS=1" in e for e in check(doc, run, ev, 1)):
            print("self-test FAIL: HARD>0 未拦", file=sys.stderr); return 1
        ed.write_text(f"DOC: doc.md\nINPUT-SHA256: {h}\nVERDICT: READABLE\nHARD-REJECTIONS: 0\n",
                      encoding="utf-8")
        man.write_text(man.read_text(encoding="utf-8").replace(
            [x for x in MANIFEST_RE.findall(man.read_text(encoding="utf-8"))
             if x[0] == "editor.md"][0][1], sha(ed)), encoding="utf-8")
        # latest event is planned
        rows = event_rows(ev)
        rows.append({"review_id": "CR-2", "doc_id": "doc.md", "review_type": "chapter-review",
                     "unit_ids": "1", "report_path": str(man), "report_sha": sha(man),
                     "status": "planned", "seq": "99"})
        _write_events(ev, rows)
        if not any("不是 completed-pass" in e for e in check(doc, run, ev, 1)):
            print("self-test FAIL: 最新 planned 未拦", file=sys.stderr); return 1
        rows = [r for r in rows if r["review_id"] != "CR-2"]
        _write_events(ev, rows)
        # STATUS: STALE + REPAIR-STALE
        freeze.write_text(good_freeze.replace("STATUS: FROZEN", "STATUS: STALE")
                          + "\n> REPAIR-STALE\n", encoding="utf-8")
        if not any("STATUS 含" in e for e in check(doc, run, ev, 1)):
            print("self-test FAIL: STALE 未拦", file=sys.stderr); return 1
        freeze.write_text(good_freeze, encoding="utf-8")
        # co-occurrence: FROZEN then STALE must fail (first-match parsing regression)
        freeze.write_text(good_freeze + "\nSTATUS: STALE\n", encoding="utf-8")
        if not any("STATUS 含" in e for e in check(doc, run, ev, 1)):
            print("self-test FAIL: FROZEN 后接 STALE 未拦", file=sys.stderr); return 1
        freeze.write_text(good_freeze, encoding="utf-8")
        # co-occurrence: example PASS then real NOT-READABLE / HARD 0 then 2
        ed.write_text(f"DOC: doc.md\nINPUT-SHA256: {h}\nVERDICT: PASS\nVERDICT: NOT-READABLE\nHARD-REJECTIONS: 0\n",
                      encoding="utf-8")
        man.write_text(man.read_text(encoding="utf-8").replace(
            [x for x in MANIFEST_RE.findall(man.read_text(encoding="utf-8"))
             if x[0] == "editor.md"][0][1], sha(ed)), encoding="utf-8")
        if not any("VERDICT=FAIL" in e for e in check(doc, run, ev, 1)):
            print("self-test FAIL: 先 PASS 后 NOT-READABLE 未拦", file=sys.stderr); return 1
        ed.write_text(f"DOC: doc.md\nINPUT-SHA256: {h}\nVERDICT: READABLE\nHARD-REJECTIONS: 0\nHARD-REJECTIONS: 2\n",
                      encoding="utf-8")
        man.write_text(man.read_text(encoding="utf-8").replace(
            [x for x in MANIFEST_RE.findall(man.read_text(encoding="utf-8"))
             if x[0] == "editor.md"][0][1], sha(ed)), encoding="utf-8")
        if not any("HARD-REJECTIONS=2" in e for e in check(doc, run, ev, 1)):
            print("self-test FAIL: 先 0 后 2 未拦", file=sys.stderr); return 1
        ed.write_text(f"DOC: doc.md\nINPUT-SHA256: {h}\nVERDICT: READABLE\nHARD-REJECTIONS: 0\n",
                      encoding="utf-8")
        man.write_text(man.read_text(encoding="utf-8").replace(
            [x for x in MANIFEST_RE.findall(man.read_text(encoding="utf-8"))
             if x[0] == "editor.md"][0][1], sha(ed)), encoding="utf-8")
        # event doc_sha must match the current doc
        rows = event_rows(ev)
        for r in rows:
            if r["review_id"] == "CR-1":
                r["doc_sha"] = "0" * 64
        _write_events(ev, rows)
        if not any("doc_sha" in e for e in check(doc, run, ev, 1)):
            print("self-test FAIL: 事件 doc_sha 失配未拦", file=sys.stderr); return 1
        rows = event_rows(ev)
        for r in rows:
            if r["review_id"] == "CR-1":
                r["doc_sha"] = sha(doc)
        _write_events(ev, rows)
        # a later event from another document must not be selected
        rows = event_rows(ev)
        rows.append({"review_id": "CR-X", "doc_id": "other/doc",
                     "review_type": "chapter-review", "unit_ids": "1",
                     "report_path": str(man), "report_sha": sha(man),
                     "doc_sha": sha(doc), "status": "planned", "seq": "999"})
        _write_events(ev, rows)
        if check(doc, run, ev, 1):
            print("self-test FAIL: 跨文档事件被误选：" + "; ".join(check(doc, run, ev, 1)[:2]),
                  file=sys.stderr)
            return 1
        rows = [r for r in rows if r["review_id"] != "CR-X"]
        _write_events(ev, rows)
        # doc-level freeze event must cover the chapter
        rows = event_rows(ev)
        for r in rows:
            if r["review_type"] == "chapter-freeze":
                r["unit_ids"] = "9"
        _write_events(ev, rows)
        if not any("未覆盖全部章" in e for e in check(doc, run, ev, 1)):
            print("self-test FAIL: 缺章覆盖未拦", file=sys.stderr); return 1
        for r in rows:
            if r["review_type"] == "chapter-freeze":
                r["unit_ids"] = "1"
        _write_events(ev, rows)
        # missing summary-faithful
        rows = [r for r in event_rows(ev) if r["review_type"] != "summary-faithful"]
        _write_events(ev, rows)
        if not any("summary-faithful" in e for e in check(doc, run, ev, 1)):
            print("self-test FAIL: 缺 summary-faithful 未拦", file=sys.stderr); return 1
    print("self-test PASS: doc/slice 绑定、逐报告 verdict、HARD、planned、STALE、"
          "章覆盖、缺事件均按预期")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="章冻结对账（V3.13 修补）")
    ap.add_argument("doc", nargs="?")
    ap.add_argument("--run-dir", type=Path)
    # v4 唯一事件源：meta/db/review_event.csv；meta/review/events.csv 为 V3.12 legacy。
    ap.add_argument("--events", type=Path, default=Path("rewrite-notes/meta/db/review_event.csv"))
    ap.add_argument("--chapter", type=int)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.doc or not args.run_dir:
        ap.print_help(); return 2
    errs = check(Path(args.doc), args.run_dir, args.events, args.chapter)
    for e in errs:
        print(f"[FAIL] {e}")
    if errs:
        print("chapter-freeze-check: FAIL")
        return 1
    print("chapter-freeze-check: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
