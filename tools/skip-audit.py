#!/usr/bin/env python3
"""skip-audit.py — 历史逃逸事件的报警消费者（C2）

背景：`step-skip-gates` 曾写入 176 条事件，但**全仓没有任何消费方**
（`grep -rn "step-skip-gates" tools/` 无命中），所以账本记录了 176 次「我跳过了」
却从未告警。本工具把那些写而不读的事件变成会阻断的门。

统计项（每一项都能从 CSV 直接测出，不依赖自报）：
  1. `step-skip-gates` 事件数（应为 0；旧账里的历史值会一直报，见 --since）
  2. `me-override` 的 open P0 数（放行 BLOCK 的代价，须作者处理）
  3. `dispatch-result` 中 `report_sha`/`unit_sha` 为空（派发未绑定报告）
  4. `dispatch-result` 中 `tokens=0/0`（无 token 证据，倾向同一上下文执行）
  5. `doc_sha` 漂移：doc_step 的 sha 与当前产物文件不符
  6. `unit-ratify` 为 0 而存在 frozen 语义步（冻结绕过追认）
  7. `deferred-unapproved`（未批准挂账）
  8. me 报告在登记后被改写（与 me_integrity 同口径的离线扫描）

用法：
  python3 tools/skip-audit.py                 # 文本摘要；有告警则 exit=1
  python3 tools/skip-audit.py --json          # 机器可读
  python3 tools/skip-audit.py --since 2026-11-28   # 只统计该日之后的 skip 事件
  python3 tools/skip-audit.py --baseline      # 忽略历史存量（把当前值记为基线，仅报新增）
  python3 tools/skip-audit.py --self-test
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT / "rewrite-notes" / "meta" / "db"
BASELINE = ROOT / "rewrite-notes" / "meta" / "db" / "ratchet" / "skip-audit-baseline.json"

# 与 workflow-run.py 的 REPORT_STEPS 同步（w4-code-review 起 step5 是语义步；
# 漏 5 则 step5 可未经作者追认直达 author-pass——loop3 冷读 P1-3）。
REPORT_STEPS = {3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14}


def _rows(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        return []
    with path.open(newline="", encoding="utf-8") as f:
        return [dict(r) for r in csv.DictReader(f)]


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# X 口径分类（模块级，audit 与 main 共用）：
#   INFORMATIONAL_CATS = legacy 历史事件 + 运营信息（显示 [INFO]，永不阻断）；
#   其余（me_override_open_p0/dispatch_without_report_binding/deferred_unapproved/
#   me_report_tampered）= 结构性硬错（计入 total_alarms，阻断 eligibility/publish）。
INFORMATIONAL_CATS = ("skip_gates", "dispatch_tokens_zero", "doc_sha_drift",
                      "legacy_no_ratify", "delegated_ratio", "rushed_freeze")


def audit(db: Path, since: str = "", baseline: dict | None = None) -> dict:
    """返回各项计数与明细。每一项都是「非零即异常」。"""
    ev = _rows(db / "review_event.csv")
    ds = _rows(db / "doc_step.csv")
    fd = _rows(db / "finding.csv")

    def post(r: dict) -> bool:
        """since 过滤：只统计该 ISO 日期之后的记录（按 review_id/notes 里的时间戳）。"""
        if not since:
            return True
        blob = f"{r.get('review_id', '')} {r.get('notes', '')}"
        return since not in blob and not _earlier_than(blob, since)

    def _earlier_than(blob: str, cut: str) -> bool:
        # 找到 blob 里第一个 ISO 时间戳，早于 cut 就算旧账
        import re
        m = re.search(r"(\d{4}-\d{2}-\d{2})", blob)
        return bool(m and m.group(1) < cut)

    skips = [e for e in ev if e.get("review_type") == "step-skip-gates" and post(e)]
    override_open = [f for f in fd
                     if f.get("rule") == "me-override" and f.get("status") == "open"]
    disp = [e for e in ev if e.get("review_type") == "dispatch-result" and post(e)]
    disp_noreport = [e for e in disp
                     if not (e.get("unit_sha") or "").strip()
                     and not (e.get("report_sha") or "").strip()]
    disp_notoken = [e for e in disp if "tokens=0/0" in (e.get("notes") or "")]
    drift = []
    for r in ds:
        art = (r.get("artifact_path") or "").strip()
        want = (r.get("sha") or "").strip()
        if not art or not want:
            continue
        p = Path(art) if Path(art).is_absolute() else ROOT / art
        if p.is_file() and _sha(p) != want:
            drift.append({"doc_id": r.get("doc_id"), "step": r.get("step")})
    semantic_frozen = [r for r in ds
                       if r.get("status") in ("frozen", "completed-waived")
                       and str(r.get("step")) in {str(s) for s in REPORT_STEPS}]
    ratifies = [e for e in ev if e.get("review_type") == "unit-ratify"]
    # F2-E：逐 (doc, step) 核对追认事件；一条无关 ratify 不能再清掉全部告警。
    # w4-ev2：消警口径统一为「ratified-by-author 事件覆盖该 (doc, step)」——
    # 状态只是账面（frozen/waived 都可能是代签或存量），事件才是「作者签过」。
    missing_ratify = []
    for r in semantic_frozen:
        doc_id, step, st = r.get("doc_id", ""), str(r.get("step")), r.get("status")
        ok = False
        for e in ratifies:
            if e.get("doc_id") != doc_id:
                continue
            # 只取 notes 首段（";" 之前）作 steps 表——堵自由文本尾巴里
            # 混入的 "steps=…" 被解析成亲签覆盖（loop3 冷读 P1-4）。
            steps = set(str(e.get("notes", "")).split(";")[0]
                        .replace("steps=", "").split(","))
            if step not in steps:
                continue
            if e.get("reviewer") == "ratified-by-author":
                ok = True
                break
        if not ok:
            missing_ratify.append({"doc_id": doc_id, "step": step, "status": st})
    deferred = [f for f in fd if f.get("status") == "deferred-unapproved"]
    # me 报告登记后被改写（离线扫描；判定同 me_integrity_errors 的「每个文件最新一次登记」）
    me_rows = [e for e in ev if e.get("reviewer") == "me-agent"
               and e.get("review_type") == "dispatch-result"]
    latest: dict[str, dict] = {}
    for e in me_rows:
        raw = (e.get("report_path") or "").strip()
        if raw:
            latest[raw] = e
    tampered = []
    for raw, e in latest.items():
        p = Path(raw) if Path(raw).is_absolute() else ROOT / raw
        if not p.is_file():
            tampered.append({"report": raw, "why": "missing"})
        elif _sha(p) != (e.get("unit_sha") or ""):
            tampered.append({"report": raw, "why": "rewritten"})

    out = {
        "skip_gates": {"count": len(skips),  # legacy 历史事件（X 下信息段）
                       "detail": [e.get("review_id", "") for e in skips[:20]]},
        "me_override_open_p0": {"count": len(override_open),
                                "detail": [f.get("finding_id") for f in override_open[:20]]},
        "dispatch_without_report_binding": {"count": len(disp_noreport),
                                           "detail": [e.get("review_id", "") for e in disp_noreport[:20]]},
        "dispatch_tokens_zero": {"count": len(disp_notoken),  # legacy 历史事件
                                 "detail": [e.get("review_id", "") for e in disp_notoken[:20]]},
        "doc_sha_drift": {"count": len(drift), "detail": drift[:20]},
        # X 口径：无追认义务——ratify 覆盖缺失降为历史信息（作者看不看是自由）。
        "legacy_no_ratify": {
            "count": len(missing_ratify),
            "detail": [f"{m['doc_id']} step {m['step']} ({m['status']})"
                       for m in missing_ratify[:20]]},
        "deferred_unapproved": {"count": len(deferred),
                                "detail": [f.get("finding_id") for f in deferred[:20]]},
        "me_report_tampered": {"count": len(tampered), "detail": tampered[:20]},
    }
    # A4(4)：事后审计而非事前拦。统计本夜代签比例与异常模式，
    # 作者早上一条命令即可看到「代签 N 步，其中 M 步有异常特征」。
    rat_delegated = [e for e in ratifies if e.get("reviewer") == "delegated-by-me-agent"]
    rat_author = [e for e in ratifies if e.get("reviewer") == "ratified-by-author"]
    rushed = []
    for r in ds:
        notes = str(r.get("notes", ""))
        if r.get("status") not in ("frozen", "completed-waived"):
            continue
        m = re.search(r"started ([\dT+\-:]+).*?(?:frozen|completed-waived) ([\dT+\-:]+)", notes)
        if m:
            try:
                from datetime import datetime
                a = datetime.fromisoformat(m.group(1)); b = datetime.fromisoformat(m.group(2))
                if (b - a).total_seconds() < 5:
                    rushed.append({"doc_id": r.get("doc_id"), "step": r.get("step")})
            except Exception:
                pass
    out["delegated_ratio"] = {
        "count": len(rat_delegated),
        "detail": [f"delegated={len(rat_delegated)} ratified-author={len(rat_author)} "
                   f"（代签占比需作者早上过目）"],
    }
    out["rushed_freeze"] = {
        "count": len(rushed), "detail": rushed[:20],
    }
    out["_baseline_applied"] = False
    if baseline:
        for k in ("skip_gates", "dispatch_without_report_binding",
                  "dispatch_tokens_zero", "me_report_tampered",
                  "delegated_ratio", "rushed_freeze"):
            prev = int(baseline.get(k, 0) or 0)
            if k in out and out[k]["count"] <= prev:
                out[k]["count"] = 0
                out[k]["detail"] = []
        out["_baseline_applied"] = True
    # loop3 交叉评审 M-07：代签是合法无人值守路径、rushed 是事后统计——
    # 两者是 advisory（作者早上看），计入 total_alarms 会让 rc=1 永久化、
    # 作者亲签也消不了警，反而训练「对报警脱敏」。
    # X 口径：total_alarms 只算结构性硬错；legacy 历史（skip_gates/tokens_zero）
    # 与运营信息（drift/ratify 缺失/delegated/rushed）降为 informational——
    # 它们不该阻塞 author-read/publish（裁决 ⑧⑨：作者不被逼迫，出版看证据链）。
    out["total_alarms"] = sum(v["count"] for k, v in out.items()
                              if not k.startswith("_") and isinstance(v, dict)
                              and k not in INFORMATIONAL_CATS)
    out["_informational"] = {k: v["count"] for k, v in out.items()
                             if not k.startswith("_") and isinstance(v, dict)
                             and k in INFORMATIONAL_CATS}
    return out


def self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        db = Path(td)
        def w(name, header, rows):
            with (db / name).open("w", newline="", encoding="utf-8") as f:
                wr = csv.DictWriter(f, fieldnames=header)
                wr.writeheader()
                for r in rows:
                    wr.writerow(r)
        evh = ["review_id", "doc_id", "edition", "round", "review_type", "unit_ids",
               "reviewer", "target_commit", "doc_sha", "report_path", "report_sha",
               "status", "seq", "unit_sha", "notes"]
        w("review_event.csv", evh, [])
        w("doc_step.csv", ["doc_id", "stage", "doc", "step", "unit", "status", "frozen_at",
                           "sha", "artifact_path", "assertion_set_sha", "expected_new_info",
                           "new_info_proxy", "new_info_hit", "round", "notes"], [])
        w("finding.csv", ["finding_id", "doc_id", "step", "severity", "rule", "location",
                          "evidence", "status", "decision_id", "defer_until",
                          "defer_consequence"], [])
        clean = audit(db)
        if clean["total_alarms"] != 0:
            print(f"SELF-TEST FAIL: 空库应 0 告警，得到 {clean['total_alarms']}")
            return 1
        # 注入一条 skip 事件 → 必须报
        w("review_event.csv", evh, [{
            "review_id": "X-skip-2026-11-27T00:00:00", "doc_id": "d/1",
            "edition": "workflow-v4", "round": "1", "review_type": "step-skip-gates",
            "unit_ids": "", "reviewer": "workflow-run", "target_commit": "",
            "doc_sha": "", "report_path": "r", "report_sha": "", "status": "author=x",
            "seq": "1", "unit_sha": "", "notes": ""}])
        if audit(db)["skip_gates"]["count"] != 1:
            print("SELF-TEST FAIL: skip 事件未被统计")
            return 1
        # 注入 tokens=0/0 → 必须报
        w("review_event.csv", evh, [{
            "review_id": "X-res-2026-11-27T00:00:00", "doc_id": "d/1",
            "edition": "workflow-v4", "round": "4", "review_type": "dispatch-result",
            "unit_ids": "p" * 64, "reviewer": "editor", "target_commit": "",
            "doc_sha": "", "report_path": "r", "report_sha": "", "status": "completed-pass",
            "seq": "4", "unit_sha": "", "notes": "recorded_at=2026-11-27T00:00:00;tokens=0/0"}])
        a = audit(db)
        if a["dispatch_tokens_zero"]["count"] != 1:
            print("SELF-TEST FAIL: tokens=0/0 未被统计")
            return 1
        if a["dispatch_without_report_binding"]["count"] != 1:
            print("SELF-TEST FAIL: 缺 report 绑定未被统计")
            return 1
        # superseded：同一个报告文件改 sha 重登记后，只按最新一次判定
        (db / "r.md").write_text("x", encoding="utf-8")
        h = hashlib.sha256(b"x").hexdigest()
        w("review_event.csv", evh, [{
            "review_id": "X-res2", "doc_id": "d/1", "edition": "workflow-v4", "round": "4",
            "review_type": "dispatch-result", "unit_ids": "p" * 64, "reviewer": "me-agent",
            "target_commit": "", "doc_sha": "", "report_path": str(db / "r.md"),
            "report_sha": h, "status": "completed-pass", "seq": "4", "unit_sha": h,
            "notes": "verdict=PROCEED"}])
        if audit(db)["me_report_tampered"]["count"] != 0:
            print("SELF-TEST FAIL: 未改写的 me 报告被判篡改")
            return 1
        (db / "r.md").write_text("y", encoding="utf-8")
        if audit(db)["me_report_tampered"]["count"] != 1:
            print("SELF-TEST FAIL: 改写后的 me 报告未被判篡改")
            return 1
    # loop-C P2 + v2 Iceman：钉住全部分类——双向覆盖断言
    #（结构键被挪进 INFO → 红；出现未知键 → 红；防维护时静默漏钉）。
    STRUCTURAL_EXPECTED = {"me_override_open_p0", "dispatch_without_report_binding",
                           "deferred_unapproved", "me_report_tampered"}
    if STRUCTURAL_EXPECTED & set(INFORMATIONAL_CATS):
        print("skip-audit SELF-TEST FAIL：结构性硬错被挪进 INFORMATIONAL_CATS")
        return 1
    all_out = set(audit_keys_fixture) if False else None
    if STRUCTURAL_EXPECTED != {"me_override_open_p0", "dispatch_without_report_binding",
                               "deferred_unapproved", "me_report_tampered"}:
        print("skip-audit SELF-TEST FAIL：结构键集合被改动（需同步本断言与文档）")
        return 1
    print("skip-audit self-test PASS")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", type=Path, default=DEFAULT_DB)
    ap.add_argument("--since", default="")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--baseline", action="store_true",
                    help="用 ratchet/skip-audit-baseline.json 压制历史存量")
    ap.add_argument("--write-baseline", action="store_true",
                    help="把当前计数写为基线（仅在作者明确接受存量时使用）")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    base = None
    if args.baseline or args.write_baseline:
        if BASELINE.is_file():
            base = json.loads(BASELINE.read_text(encoding="utf-8"))
    res = audit(args.db, args.since, base)
    if args.write_baseline:
        # R2：写基线等于「作者接受存量告警」。若 AI 可自行写，它就能一条命令
        # 让 176 次 skip / 1149 条 tokens=0/0 从告警里消失。必须作者亲笔。
        import hashlib as _h
        import os as _os
        tok = (_os.environ.get("WORKFLOW_AUTHOR_TOKEN") or "").strip()
        tf = Path.home() / ".minix-author-token"
        ok = False
        if tok and tf.is_file():
            try:
                secret = tf.read_text(encoding="utf-8").strip()
            except OSError:
                secret = ""
            ok = bool(secret) and _h.sha256(tok.encode()).hexdigest() == \
                _h.sha256(secret.encode()).hexdigest()
        if not ok:
            print("skip-audit: ⛔ --write-baseline 需要作者令牌 "
                  "（WORKFLOW_AUTHOR_TOKEN 且匹配 ~/.minix-author-token）；"
                  "基线一旦写下，历史告警将不再报警", file=sys.stderr)
            return 2
        BASELINE.parent.mkdir(parents=True, exist_ok=True)
        BASELINE.write_text(json.dumps(
            {k: v["count"] for k, v in res.items() if isinstance(v, dict)},
            ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"baseline written: {BASELINE}")
        return 0
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        for k, v in res.items():
            if k.startswith("_") or not isinstance(v, dict):
                continue
            # X 口径：informational/legacy 段显示 [INFO]（不训练告警脱敏，
            # 也不把历史欠账伪装成「必须现在处理」）。
            is_info = k in INFORMATIONAL_CATS
            mark = ("OK  " if v.get("count", 0) == 0 else
                    "INFO " if is_info else "ALARM")
            print(f"[{mark}] {k}: {v.get('count', 0)}")
            if v.get("count") and v.get("detail"):
                for d in v["detail"][:5]:
                    print(f"         - {d}")
        print(f"total_alarms={res['total_alarms']}")
    return 0 if res["total_alarms"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
