#!/usr/bin/env python3
"""review-cost.py — 每 agent 成本明细账本（V3.13 / T2）

用途：给 review-loop 装“里程表”，不是刹车。每个 agent 一行 JSONL：
  {"ts": "...", "round": 1, "role": "P-FACT", "model": "deepseek-v4.1-flash",
   "input": 12000, "output": 1800, "cache_read": 8000, "cache_write": 0,
   "files": 3, "lines": 2400, "retries": 0, "seconds": 95}

命令：
  add         追加一行（字段非法即拒绝）
  report      汇总；--check 对全账本做 fail-closed 校验
  round-cost  记录/汇总每轮的「事前声明 + 新信息命中」；--check 缺声明即 FAIL，
              new_info_hit=no 打印 STOP
  --self-test

约定：
- 账本放 run dir，例如 `runs/<stage>/<doc>/cost.jsonl`；不是正式文档。
- 历史轮允许“未采集”；新轮必须每个 agent 一行，否则 `report --check` FAIL。
- 本工具不设 token 上限；上限是作者决策（T）。
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from datetime import datetime
from pathlib import Path

FIELDS = ["round", "role", "model", "input", "output", "cache_read",
          "cache_write", "files", "lines", "retries", "seconds"]
INT_FIELDS = ["round", "input", "output", "cache_read", "cache_write",
              "files", "lines", "retries", "seconds"]


def _validate(row: dict) -> list[str]:
    errs: list[str] = []
    for k in ("role", "model"):
        if not str(row.get(k, "")).strip():
            errs.append(f"{k} 不能为空")
    for k in INT_FIELDS:
        v = row.get(k)
        if not isinstance(v, int) or isinstance(v, bool) or v < 0:
            errs.append(f"{k} 必须是非负整数（实际 {v!r}）")
    if isinstance(row.get("round"), int) and row["round"] < 1:
        errs.append("round 必须 >= 1")
    return errs


def cmd_add(args: argparse.Namespace) -> int:
    row = {
        "ts": datetime.now().isoformat(timespec="seconds"),
        "round": args.round,
        "role": args.role,
        "model": args.model,
        "input": args.input,
        "output": args.output,
        "cache_read": args.cache_read,
        "cache_write": args.cache_write,
        "files": args.files,
        "lines": args.lines,
        "retries": args.retries,
        "seconds": args.seconds,
    }
    errs = _validate(row)
    if errs:
        for e in errs:
            print(f"[FAIL] {e}", file=sys.stderr)
        return 1
    ledger = Path(args.ledger)
    ledger.parent.mkdir(parents=True, exist_ok=True)
    with ledger.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    print(f"cost: +R{row['round']} {row['role']} in={row['input']} out={row['output']} "
          f"cache={row['cache_read']}/{row['cache_write']}")
    return 0


def _rows(ledger: Path) -> tuple[list[dict], list[str]]:
    if not ledger.is_file():
        return [], [f"ledger 不存在：{ledger}"]
    rows: list[dict] = []
    errs: list[str] = []
    for i, line in enumerate(ledger.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            errs.append(f"第 {i} 行不是合法 JSON：{exc}")
            continue
        if not isinstance(row, dict):
            errs.append(f"第 {i} 行不是对象")
            continue
        if row.get("kind") == "round":
            continue
        for e in _validate(row):
            errs.append(f"第 {i} 行：{e}")
        rows.append(row)
    return rows, errs


def _round_rows(ledger: Path) -> tuple[list[dict], list[str]]:
    """读取 round-cost 元数据行；与 add 行共用同一 JSONL。"""
    if not ledger.is_file():
        return [], [f"ledger 不存在：{ledger}"]
    rows: list[dict] = []
    errs: list[str] = []
    for i, line in enumerate(ledger.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue  # add 行解析错误由 _rows 报
        if not isinstance(row, dict) or row.get("kind") != "round":
            continue
        r = row.get("round")
        if not isinstance(r, int) or isinstance(r, bool) or r < 1:
            errs.append(f"第 {i} 行：round 必须 >= 1")
        if not str(row.get("expected_new_info", "")).strip():
            errs.append(f"第 {i} 行：expected_new_info 不能为空（事前声明）")
        if row.get("new_info_hit") not in ("yes", "no", "partial"):
            errs.append(f"第 {i} 行：new_info_hit 必须是 yes/no/partial")
        rows.append(row)
    return rows, errs


def cmd_round_cost(args: argparse.Namespace) -> int:
    ledger = Path(args.ledger)
    if not getattr(args, "report", False) and not getattr(args, "check", False):
        row = {
            "ts": datetime.now().isoformat(timespec="seconds"),
            "kind": "round",
            "round": args.round,
            "expected_new_info": args.expected_new_info,
            "new_info_hit": args.new_info_hit,
            "note": args.note or "",
        }
        if row["round"] is None or not str(row["expected_new_info"] or "").strip():
            print("[FAIL] round-cost 需要 --round 与 --expected-new-info", file=sys.stderr)
            return 1
        ledger.parent.mkdir(parents=True, exist_ok=True)
        with ledger.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
        print(f"round-cost: +R{row['round']} hit={row['new_info_hit']} "
              f"expected={row['expected_new_info'][:40]}")
        return 0

    costs, errs = _rows(ledger)
    rounds, rerrs = _round_rows(ledger)
    errs.extend(rerrs)
    if errs:
        for e in errs:
            print(f"[FAIL] {e}", file=sys.stderr)
        print("review-cost round-cost: FAIL")
        return 1
    meta = {int(r["round"]): r for r in rounds}
    by_round: dict[int, list[dict]] = {}
    for r in costs:
        by_round.setdefault(int(r["round"]), []).append(r)
    all_rounds = sorted(set(by_round) | set(meta))
    if not all_rounds:
        print("review-cost round-cost: 无轮次记录", file=sys.stderr)
        return 1
    print(f"{'R':>3} {'agents':>6} {'in':>10} {'out':>10} {'hit':>8} expected")
    stop = False
    for rn in all_rounds:
        rs = by_round.get(rn, [])
        m = meta.get(rn)
        if m is None:
            print(f"{rn:>3} {'-':>6} {'-':>10} {'-':>10} {'MISSING':>8}（缺事前声明）")
            if getattr(args, "check", False):
                errs.append(f"R{rn} 有成本行但缺 round-cost 事前声明")
            continue
        tin = sum(int(x["input"]) for x in rs)
        tout = sum(int(x["output"]) for x in rs)
        print(f"{rn:>3} {len(rs):>6} {tin:>10} {tout:>10} {m['new_info_hit']:>8} "
              f"{str(m.get('expected_new_info', ''))[:50]}")
        if m["new_info_hit"] == "no":
            stop = True
    if stop:
        print("STOP: 存在 new_info_hit=no 的轮次（本轮零新增有效结论，应停并报告）")
        return 1
    if errs:
        for e in errs:
            print(f"[FAIL] {e}", file=sys.stderr)
        print("review-cost round-cost: FAIL")
        return 1
    print("review-cost round-cost: PASS")
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    rows, errs = _rows(Path(args.ledger))
    if errs:
        for e in errs:
            print(f"[FAIL] {e}", file=sys.stderr)
        print("review-cost: FAIL")
        return 1
    if not rows:
        print("review-cost: 账本为空（新轮不得声称成本已采集）", file=sys.stderr)
        return 1
    required = [x.strip() for x in (getattr(args, "require_roles", "") or "").split(",") if x.strip()]
    if getattr(args, "check", False) and not required:
        print("review-cost: --check 必须带 --require-roles（否则无法判断缺行）", file=sys.stderr)
        return 1
    present = {str(r.get("role", "")) for r in rows}
    missing = [r for r in required if r not in present]
    if missing:
        print(f"[FAIL] 缺少角色成本行：{', '.join(missing)}（--require-roles）", file=sys.stderr)
        print("review-cost: FAIL")
        return 1
    print(f"{'R':>3} {'role':<22} {'in':>10} {'out':>10} {'cache_r':>10} "
          f"{'cache_w':>10} {'files':>6} {'lines':>8} {'retry':>6} {'sec':>7}")
    for r in sorted(rows, key=lambda x: (int(x.get("round", 0)), str(x.get("role", "")))):
        print(f"{r['round']:>3} {r['role']:<22} {r['input']:>10} {r['output']:>10} "
              f"{r['cache_read']:>10} {r['cache_write']:>10} {r['files']:>6} "
              f"{r['lines']:>8} {r['retries']:>6} {r['seconds']:>7}")
    tin = sum(int(r["input"]) for r in rows)
    tout = sum(int(r["output"]) for r in rows)
    tcr = sum(int(r["cache_read"]) for r in rows)
    tcw = sum(int(r["cache_write"]) for r in rows)
    print(f"TOTAL rows={len(rows)} in={tin} out={tout} cache_read={tcr} cache_write={tcw}")
    print("review-cost: PASS")
    return 0


def self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        ledger = Path(td) / "cost.jsonl"
        assert cmd_add(argparse.Namespace(**{
            "ledger": str(ledger), "round": 1, "role": "P-FACT", "model": "m",
            "input": 100, "output": 20, "cache_read": 50, "cache_write": 0,
            "files": 2, "lines": 300, "retries": 0, "seconds": 10})) == 0
        assert cmd_add(argparse.Namespace(**{
            "ledger": str(ledger), "round": 1, "role": "READER-A", "model": "m",
            "input": 200, "output": 30, "cache_read": 0, "cache_write": 10,
            "files": 3, "lines": 500, "retries": 1, "seconds": 20})) == 0
        assert cmd_report(argparse.Namespace(ledger=str(ledger), check=True,
                                             require_roles="P-FACT,READER-A")) == 0
        assert cmd_report(argparse.Namespace(ledger=str(ledger), check=True,
                                             require_roles="P-FACT,READER-C")) == 1
        # round-cost：事前声明 + 缺声明 FAIL + new_info_hit=no 触发 STOP
        base = dict(ledger=str(ledger), round=None, expected_new_info="",
                    new_info_hit=None, note="", report=False, check=False)
        assert cmd_round_cost(argparse.Namespace(**{
            **base, "round": 1, "expected_new_info": "新根因/新 path:symbol",
            "new_info_hit": "yes"})) == 0
        assert cmd_round_cost(argparse.Namespace(**{**base, "report": True, "check": True})) == 0
        assert cmd_add(argparse.Namespace(**{
            "ledger": str(ledger), "round": 2, "role": "READER-A", "model": "m",
            "input": 100, "output": 10, "cache_read": 0, "cache_write": 0,
            "files": 1, "lines": 100, "retries": 0, "seconds": 5})) == 0
        assert cmd_round_cost(argparse.Namespace(**{**base, "report": True, "check": True})) == 1
        assert cmd_round_cost(argparse.Namespace(**{
            **base, "round": 2, "expected_new_info": "无",
            "new_info_hit": "no"})) == 0
        assert cmd_round_cost(argparse.Namespace(**{**base, "report": True, "check": True})) == 1
        # invalid: negative input must be rejected at add time
        try:
            rc = cmd_add(argparse.Namespace(**{
                "ledger": str(ledger), "round": 1, "role": "X", "model": "m",
                "input": -1, "output": 0, "cache_read": 0, "cache_write": 0,
                "files": 0, "lines": 0, "retries": 0, "seconds": 0}))
        except SystemExit as exc:
            rc = int(exc.code)
        assert rc == 1
        # invalid JSON line must fail report --check
        with ledger.open("a", encoding="utf-8") as f:
            f.write("{not json}\n")
        assert cmd_report(argparse.Namespace(ledger=str(ledger), check=True)) == 1
    print("self-test PASS: 合法行/汇总/负数拒绝/坏 JSON 拒绝")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="每 agent 成本明细账本（V3.13 / T2）")
    sub = ap.add_subparsers(dest="cmd")
    add = sub.add_parser("add")
    add.add_argument("--ledger", required=True)
    add.add_argument("--round", type=int, required=True)
    add.add_argument("--role", required=True)
    add.add_argument("--model", required=True)
    for k in ("input", "output", "cache-read", "cache-write", "files", "lines", "retries", "seconds"):
        add.add_argument(f"--{k}", type=int, required=True)
    rep = sub.add_parser("report")
    rep.add_argument("--ledger", required=True)
    rep.add_argument("--check", action="store_true")
    rep.add_argument("--require-roles", default="",
                     help="逗号分隔；本轮应出现的角色，缺一个即 FAIL")
    rc = sub.add_parser("round-cost")
    rc.add_argument("--ledger", required=True)
    rc.add_argument("--round", type=int)
    rc.add_argument("--expected-new-info", default="")
    rc.add_argument("--new-info-hit", choices=["yes", "no", "partial"])
    rc.add_argument("--note", default="")
    rc.add_argument("--report", action="store_true")
    rc.add_argument("--check", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if args.cmd == "add":
        return cmd_add(args)
    if args.cmd == "report":
        return cmd_report(args)
    if args.cmd == "round-cost":
        return cmd_round_cost(args)
    ap.error("需要 add / report / round-cost（或 --self-test）")


if __name__ == "__main__":
    raise SystemExit(main())
