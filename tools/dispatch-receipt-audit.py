#!/usr/bin/env python3
"""一次性审计：dispatch-result 的报告头 sha 是否等于事件 doc_sha。

评审 P1-11：旧登记只校验 DISPATCH-ID/PROMPT-SHA/正文，不校验报告头
`INPUT-SHA256`/`CODE-SHA256`/`DOC-SHA256` 与 event.doc_sha 是否一致。
实测 13/77 不符（D01 r11 instructional 报告头 ff646b9d、plan/event 96e0dac4）。

本脚本只读报告 + 写 review_event（internal 更新）；默认 dry-run。
不改 step 状态：输出受影响 (doc, step) 列表，由主对话决定 reopen。
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "rewrite-notes" / "meta" / "db"
WF = ROOT / "tools" / "workflow-run.py"
LEDGER = ROOT / "tools" / "workflow-ledger.py"
CODE_STEPS = {"5", "6"}
# 章切片步（4/8/10/12）的报告头是切片 sha，event.doc_sha 是整篇 sha；
# 历史切片无法从 event 反算，故只审计“头必须等于 event.doc_sha”的步。
AUDIT_STEPS = {"1", "2", "3", "7", "9", "11", "14"}


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--manifest", type=Path,
                    default=ROOT / "tmp" / "workflow-refactor" / "receipt-audit-manifest.csv")
    args = ap.parse_args()
    wf = load(WF, "_wf")
    ledger = load(LEDGER, "_ledger")
    rows = list(csv.DictReader(open(DB / "review_event.csv", encoding="utf-8")))
    bad: list[dict] = []
    checked = 0
    for r in rows:
        if r.get("review_type") != "dispatch-result":
            continue
        if r.get("reviewer") == "me-agent":
            continue
        seq = str(r.get("seq", ""))
        if seq not in AUDIT_STEPS:
            continue
        path = Path(str(r.get("report_path", "") or ""))
        if not path.is_absolute():
            path = ROOT / path
        if not path.is_file():
            continue
        key = "CODE-SHA256" if seq in CODE_STEPS else (
            "DOC-SHA256" if seq == "14" else "INPUT-SHA256")
        hdr = wf.report_header_value(path.read_text(encoding="utf-8", errors="replace"), key)
        ev_sha = str(r.get("doc_sha", "") or "")
        checked += 1
        if not hdr or (ev_sha and hdr != ev_sha.lower()):
            bad.append({
                "review_id": r.get("review_id", ""),
                "doc_id": r.get("doc_id", ""),
                "step": seq,
                "role": r.get("reviewer", ""),
                "key": key,
                "header_sha": hdr,
                "event_sha": ev_sha,
                "report_path": str(path.relative_to(ROOT)),
                "status": r.get("status", ""),
                "affected_step": seq,
                "reopen_required": "yes",
            })
    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    with open(args.manifest, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(bad[0].keys()) if bad else [
            "review_id", "doc_id", "step", "role", "key", "header_sha",
            "event_sha", "report_path", "status", "affected_step",
            "reopen_required"])
        w.writeheader()
        w.writerows(bad)
    print(f"{'APPLIED' if args.apply else 'DRY-RUN'}: checked={checked} "
          f"mismatch={len(bad)}")
    for x in bad[:20]:
        print(f"  {x['doc_id']} step{x['step']} {x['role']}: "
              f"{x['key']} {x['header_sha'][:12] or '?'} != {x['event_sha'][:12] or '?'}")
    affected = sorted({(x["doc_id"], x["step"]) for x in bad})
    if affected:
        print("受影响的 (doc, step)（历史事件已不能充当 fresh 证据；"
              "该 step 需 reopen 并重派）：")
        for doc, step in affected:
            print(f"  - {doc} step {step} → workflow-run start --reopen")
    print(f"manifest: {args.manifest.relative_to(ROOT)}")
    if args.apply:
        for x in bad:
            sets = {
                "status": "completed-invalid",
                "notes": (f"receipt-audit: {x['key']} header={x['header_sha'][:12] or '?'} "
                          f"!= event doc_sha={x['event_sha'][:12] or '?'}; "
                          "旧报告换新 plan/版本，不得充当 fresh PASS"),
            }
            rc, msg = ledger.apply_update(
                DB, "review_event", {"review_id": x["review_id"]}, sets, internal=True)
            if rc != 0:
                print(f"⛔ update {x['review_id']}: {msg}", file=sys.stderr)
                return 1
        print("applied completed-invalid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
