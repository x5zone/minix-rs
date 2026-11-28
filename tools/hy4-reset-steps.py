#!/usr/bin/env python3
"""HY4 夜间：把指定篇的全部 step 重置为「从未评审过」的初始状态（pending）。

作者显式授权操作。不是 workflow-run 的 reopen（reopen 只回退到 in-progress/stale，
保留评审历史），而是把账本恢复到「这些篇从未被评审」的初始态：

  · doc_step        : 42 行（3 篇 × 14 步）status=pending，清空所有评审派生字段
  · review_event    : 删除这 3 篇的所有评审事件（dispatch/me/ratify/start/complete/author-read）
  · finding         : 删除这 3 篇的 finding（评审产物）
  · doc_code_ref    : 删除这 3 篇的代码引用（评审产物）
  · code_file       : 删除这 3 篇的代码冻结行（评审产物）
  · ratchet 基线     : 删除这 3 篇的 quality-ratchet 基线文件
  · 运行产物         : 删除 tmp/workflow-refactor/runs/<doc>/ 与追认队列/检查点索引中相关行

只用账本自身的 apply_update(internal=True) 与 CSV 重写（与 workflow-run.py 同一通道），
不手改 sha/plan.json，不伪造时间序，不绕过门——这是「撤销评审」而非「跳过评审」。
默认 dry-run；--apply 才真正写入。
"""
import argparse
import csv
import importlib.util
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "rewrite-notes" / "meta" / "db"
DOCS = {
    "01-stage-kernel/01-boot-shim-bootstrap",
    "01-stage-kernel/02-higher-half-kernel",
    "01-stage-kernel/03-kmain-cstart",
}
# doc_step 评审派生字段：清空后即「从未评审」的初始态
CLEAR = {
    "status": "pending",
    "frozen_at": "", "sha": "", "artifact_path": "", "assertion_set_sha": "",
    "expected_new_info": "", "new_info_proxy": "", "new_info_hit": "",
    "round": "0", "notes": "", "code_action": "", "code_action_reason": "",
}
LEDGER = ROOT / "tools" / "workflow-ledger.py"


def ledger_mod():
    spec = importlib.util.spec_from_file_location("_wf_ledger", LEDGER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def csv_path(table):
    return DB / f"{table}.csv"


def filter_rows(table, predicate, apply):
    """删除 table 中满足 predicate 的行，保留表头与其余行。"""
    p = csv_path(table)
    if not p.is_file():
        return 0, 0
    with p.open(newline="", encoding="utf-8") as f:
        r = csv.reader(f)
        header = next(r, [])
        rows = list(r)
    kept = [row for row in rows if not predicate(dict(zip(header, row)))]
    removed = len(rows) - len(kept)
    if apply and removed:
        tmp = p.with_suffix(".csv.tmp")
        with tmp.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(header)
            w.writerows(kept)
        tmp.replace(p)
    return removed, len(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="真正写入（默认 dry-run）")
    ap.add_argument("--keep-evidence", action="store_true",
                    help="只重置 doc_step.status，不删评审事件/产物")
    ap.add_argument("--docs", nargs="+", default=None,
                    help="目标篇 basename（默认 D01-D03）；如 02-higher-half-kernel 04-platform-discovery")
    args = ap.parse_args()

    global DOCS
    if args.docs:
        DOCS = {"01-stage-kernel/" + d for d in args.docs}

    mod = ledger_mod()
    apply = args.apply
    print(f"MODE: {'APPLY' if apply else 'DRY-RUN'}")
    print(f"目标篇: {len(DOCS)} 篇 × 14 步 = {len(DOCS) * 14} 步\n")

    # 1) doc_step -> pending + 清空派生字段（用账本 internal 通道，逐行 where）
    n_reset = 0
    for doc in sorted(DOCS):
        for step in range(1, 15):
            where = {"doc_id": doc, "step": str(step)}
            with csv_path("doc_step").open(newline="", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            hit = [r for r in rows if r.get("doc_id") == doc and r.get("step") == str(step)]
            if not hit:
                print(f"  [warn] 缺行 {doc} step{step}")
                continue
            if apply:
                rc, msg = mod.apply_update(DB, "doc_step", where, dict(CLEAR), internal=True)
                if rc == 0:
                    n_reset += 1
                else:
                    print(f"  [ERR] {doc} step{step}: {msg}", file=sys.stderr)
            else:
                n_reset += 1
    print(f"[1] doc_step -> pending: {n_reset}/{len(DOCS) * 14}")

    # 2) 删除评审事件/产物（这些是「评审发生过」的证据）
    if not args.keep_evidence:
        # style-baseline 的 deferred-approved finding 是作者级豁免凭据（.allow 文件
        # 要求它存在），不是步骤评审证据，必须保留，否则 `ledger check` 失败。
        keep_baseline = lambda r: (r.get("rule") == "style-baseline"
                                   and r.get("status") == "deferred-approved")
        in_doc = lambda r: r.get("doc_id") in DOCS
        for table in ("review_event", "finding", "doc_code_ref", "code_file"):
            pred = (lambda r: in_doc(r) and not keep_baseline(r)) if table == "finding" else in_doc
            removed, total = filter_rows(table, pred, apply)
            print(f"[2] 删除 {table}: {removed}/{total} 行（doc_id∈目标篇"
                  + ("；保留 style-baseline 豁免" if table == "finding" else "") + "）")

        # 3) ratchet 基线
        n_rat = 0
        slugs = sorted({d.split("/")[-1] for d in DOCS})
        for f in (DB / "ratchet").glob("*.json"):
            if any(slug in f.name for slug in slugs):
                if apply:
                    f.unlink()
                n_rat += 1
        print(f"[3] 删除 ratchet 基线: {n_rat} 个文件")

        # 4) 运行产物 / 追认队列 / 检查点索引
        runs = ROOT / "tmp" / "workflow-refactor" / "runs"
        n_runs = 0
        for doc in DOCS:
            d = runs / doc.replace("/", "__")
            if d.is_dir():
                if apply:
                    shutil.rmtree(d)
                n_runs += 1
        print(f"[4] 删除运行目录: {n_runs} 个")

        dq = ROOT / "tmp" / "delegated-review"
        n_dq = 0
        for f in dq.glob("*.md"):
            if any(slug in f.name for slug in slugs):
                if apply:
                    f.unlink()
                n_dq += 1
        print(f"[5] 删除追认队列: {n_dq} 个文件")

    print("\n" + ("已写入" if apply else "DRY-RUN（未写入；加 --apply 生效）"))


if __name__ == "__main__":
    main()
