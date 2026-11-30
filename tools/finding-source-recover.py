#!/usr/bin/env python3
"""finding-source-recover.py — 迁移脚本：重开模板/旧 sha closure，恢复原始来源。

用途（只做 reopen，不做任何关闭）：
  1. step3 已 open 但 evidence 被批量模板覆盖的 finding：从 r2–r18 报告里按
     finding_id（location|title 哈希）反查原始报告，补 `[found:<sha12>]` 前缀；
  2. step4 的 52 条“所在旧 Ch1/Ch2 已整章重写”模板 closure：重开；
  3. step1/2 的 P0/P2 旧 fixed_sha closure：重开；
  4. withdrawn 的 5 条（启发式撤回）：重开为 P3 open，等待重新处置。

为什么需要：评审 IMPLEMENTATION-REVIEW F2/F3/F13/F17 实测证明这些 closed
没有逐 finding 的当前 sha 复验，且 repair 擦掉了源报告 sha。本脚本只把状态
改回 open 并保留原证据，不产生任何“已修复”证据。

用法：
  python3 tools/finding-source-recover.py            # dry-run，打印计划
  python3 tools/finding-source-recover.py --apply    # 写入
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import pathlib
import sys
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT / "rewrite-notes" / "meta" / "db"
DOC = "01-stage-kernel/01-boot-shim-bootstrap"
RUNS = ROOT / "tmp" / "workflow-refactor" / "runs" / DOC.replace("/", "__")
MANIFEST = ROOT / "tmp" / "workflow-refactor" / "finding-source-recover-manifest.csv"
MARK = "[REOPENED-REPAIR-v2]"


def load(path: pathlib.Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def report_index() -> dict[str, dict]:
    """fid -> 最早来源报告（路径/行/sha/title/location）。"""
    wr = load(ROOT / "tools" / "workflow-run.py", "_wr_recover")
    idx: dict[str, dict] = {}
    reports = sorted(RUNS.glob("step-03-r*/reports/*.md"))
    for p in reports:
        text = p.read_text(encoding="utf-8", errors="replace")
        sha = hashlib.sha256(p.read_bytes()).hexdigest()
        lines = text.splitlines()
        for f in wr.extract_findings(text):
            suffix = hashlib.sha256(
                f"{f['location']}|{f['title']}".encode("utf-8")).hexdigest()[:6]
            # register_report_findings 的 fid 含 role；这里从文件名取 role。
            role = p.stem
            fid = (f"{DOC.split('/')[-1][:20].upper()}-S3-"
                   f"{role[:12].upper()}-{suffix}").replace("_", "-")[:80]
            if fid in idx:
                continue
            ln = 0
            for i, raw in enumerate(lines, 1):
                if f["title"][:30] in raw or f["location"] in raw:
                    ln = i
                    break
            idx[fid] = {"path": str(p.relative_to(ROOT)), "sha": sha,
                        "line": ln, "title": f["title"],
                        "location": f["location"], "role": role}
    return idx


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--manifest", default=str(MANIFEST))
    args = ap.parse_args()

    db = pathlib.Path(args.db)
    ledger = load(ROOT / "tools" / "workflow-ledger.py", "_led_recover")
    wr = load(ROOT / "tools" / "workflow-run.py", "_wr_recover_main")
    rows = [r for r in wr.table_rows(db, "finding") if r.get("doc_id") == DOC]
    if not rows:
        print("无 D01 finding 行", file=sys.stderr)
        return 1
    idx = report_index()
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")

    plan: list[dict] = []
    for r in rows:
        fid = str(r.get("finding_id", ""))
        step = str(r.get("step", ""))
        st = str(r.get("status", ""))
        ev = str(r.get("evidence", "") or "")
        sev = str(r.get("severity", ""))
        new_st = st
        new_ev = ev
        reason = ""
        if (step == "3" and st == "open" and "[found:" not in ev
                and "RE-RAISED@" not in ev and MARK not in ev
                and "source_report=" not in ev
                and not str(r.get("decision_id", "")).strip()):
            rec = idx.get(fid)
            if rec:
                new_ev = (f"[found:{rec['sha'][:12]}] {rec['title'][:280]} "
                          f"{MARK} reopened_at={stamp}; 批量模板 closure 已作废；原始来源 "
                          f"{rec['path']}:{rec['line']}")
                reason = "step3 批量模板 closure：恢复原始来源报告"
            else:
                new_ev = (f"[found:UNKNOWN] {MARK} reopened_at={stamp}; 无法从 r2–r18 报告定位原始来源；"
                          f"原证据：{ev[:300]}")
                reason = "step3 批量模板 closure：来源未定位"
        elif st == "withdrawn" and not (
                str(r.get("decision_id", "")).strip() and "source_line=" in ev):
            new_st = "open"
            new_ev = (f"{MARK} reopened_at={stamp}; withdrawn 依据为启发式（PASS 确认），未逐行核对；"
                      f"重开为 open 等待重新处置。原证据：{ev[:400]}")
            reason = "withdrawn 启发式撤回不可审计"
        elif step == "4" and st == "closed" and (
                "整章重写" in ev or "旧节号" in ev or "已不存在" in ev):
            new_st = "open"
            new_ev = (f"{MARK} reopened_at={stamp}; 原 closure 为“所在旧章已整章重写”模板，未逐 finding "
                      f"复验当前 sha。原证据：{ev[:400]}")
            reason = "step4 模板 closure"
        elif step in ("1", "2") and st == "closed" and sev in ("P0", "P2"):
            new_st = "open"
            new_ev = (f"{MARK} reopened_at={stamp}; 旧 fixed_sha closure，未在当前产物 sha 上用独立 "
                      f"verifier 复验。原证据：{ev[:400]}")
            reason = "step1/2 旧 sha closure"
        if new_st != st or new_ev != ev:
            plan.append({"finding_id": fid, "step": step, "severity": sev,
                         "old_status": st, "new_status": new_st,
                         "reason": reason, "old_evidence": ev,
                         "new_evidence": new_ev})

    print(f"计划重开/修复 {len(plan)} 条（DB={db}）")
    for p in plan[:10]:
        print(f"  {p['finding_id']} step{p['step']} {p['old_status']}->{p['new_status']} "
              f"{p['reason']}")
    if len(plan) > 10:
        print(f"  … 其余 {len(plan) - 10} 条见 manifest")
    if not args.apply:
        print("dry-run：加 --apply 写入")
        return 0

    mpath = pathlib.Path(args.manifest)
    mpath.parent.mkdir(parents=True, exist_ok=True)
    with mpath.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["finding_id", "step", "severity",
                                           "old_status", "new_status", "reason",
                                           "old_evidence", "new_evidence"])
        w.writeheader()
        w.writerows(plan)

    failed = 0
    for p in plan:
        sets = {"status": p["new_status"], "evidence": p["new_evidence"]}
        rc, msg = ledger.apply_update(db, "finding",
                                      {"finding_id": p["finding_id"]}, sets,
                                      internal=True)
        if rc != 0:
            failed += 1
            print(f"⛔ {p['finding_id']}: {msg}", file=sys.stderr)
    print(f"写入完成：{len(plan) - failed} 成功，{failed} 失败；manifest={mpath}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
