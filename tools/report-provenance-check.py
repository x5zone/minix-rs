#!/usr/bin/env python3
"""report-provenance-check.py — 审查报告的出处证据门（subagent P0 修复核心）

背景（两轮 bagging 后确认的根因）：
  旧门把「报告里自报的 REVIEWER-MODEL / ISOLATION 字符串」当成了独立性的证据。
  同一上下文写六份报告、填六种模型名即可全过。本工具把「独立性」改为「只有真派发
  才能产生的账本记录 + 正文信息量 + 角色专有探针」，不依赖自报字段。

证据链（全部可由工具生成/校验，非执行者自述）：
  1. dispatch-plan 事件（plan_sha）→ 子 agent 报告（含 DISPATCH-ID / PROMPT-SHA）→
     dispatch-result 事件（unit_ids=plan_sha, unit_sha=报告 sha, reviewer=role）。
  2. 角色专有探针：六类答案类型互斥，逼迫「写六份」的成本≈真做六次审查。
  3. 正文信息量下限：去掉 KEY: value 头后 ≥600 字符且 ≥3 条带节号发现。
     实测现有 44 份自产报告正文各仅 2 行/约 200 字符 → 全部不合格（这是直接实证）。
  4. 跨报告发现句不得精确重复（不是相似度：实测去头后 Jaccard=0.0，相似度是错指标）。
  5. 时间序：plan.json mtime ≤ 报告 mtime ≤ result 记录的 recorded_at（notes 内）。

诚实声明：本工具不能阻止恶意伪造（主 agent 也能读 plan.json 自己写），但能挡住真实
失败模式「顺手自己写六份省时间」——那条路会 fail closed。

用法：
  python3 tools/report-provenance-check.py --db DIR --doc DOC --step N \
      --reports DIR [--artifact PATH] [--roles a,b,c] [--baseline DIR] [--self-test]
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import tempfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 角色专有探针：答案类型互斥，每份报告必须给出该角色专属字段且值非空。
ROLE_PROBES: dict[str, dict[str, str]] = {
    "beginner-me": {"field": "未读懂处", "need": "ChN.M", "hint": "读者卡点"},
    "editor": {"field": "可删句", "need": "ChN.M", "hint": "原句与可删理由"},
    "navigator": {"field": "跳读点", "need": "ChN.M", "hint": "跳读路径"},
    "reference": {"field": "缺数字", "need": "数字", "hint": "常量/数值与查法"},
    "instructional": {"field": "未落地前置", "need": "术语", "hint": "术语与该给在哪节"},
    "g18": {"field": "会困惑", "need": "ChN.M", "hint": "一句困惑"},
}
DEFAULT_ROLES = tuple(ROLE_PROBES)

HEADER_RE = re.compile(r"^\s*[A-Z][A-Z0-9_-]*\s*[:：]")
SECTION_RE = re.compile(r"(?:Ch\d+\.\d+|§\d+\.\d+)")
PUNCT_RE = re.compile(r"[\s，。！？；：、,.!?;:()（）\[\]《》`*_#]+")

MIN_BODY_CHARS = 600
MIN_SECTION_FINDINGS = 3


def body_lines(text: str) -> list[str]:
    """去掉 KEY: value 头、markdown 标题与空行后的正文行。"""
    out: list[str] = []
    for ln in text.splitlines():
        if HEADER_RE.match(ln) or ln.lstrip().startswith("#"):
            continue
        s = ln.strip()
        if s:
            out.append(s)
    return out


def finding_key(line: str) -> str:
    """发现句归一化：去标点空白，用于精确重复检测（不是相似度）。"""
    return PUNCT_RE.sub("", line)


def _load_events(db: Path) -> list[dict[str, str]]:
    p = db / "review_event.csv"
    if not p.is_file():
        return []
    with p.open(newline="", encoding="utf-8") as f:
        return [dict(r) for r in csv.DictReader(f)]


def _parse_notes(notes: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for part in (notes or "").split(";"):
        if "=" in part:
            k, v = part.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def check(doc_id: str, step: int, reports: Path, db: Path,
          roles: list[str], artifact: Path | None = None,
          baseline: Path | None = None) -> list[str]:
    errs: list[str] = []
    if not reports.is_dir():
        return [f"[FAIL] 报告目录不存在：{reports}"]

    # 当前 plan：取该 doc/step 最新一条 dispatch-plan 事件的 plan_sha。
    events = _load_events(db)
    # me-agent 的案件卷也写 dispatch-plan 事件（reviewer=me-agent），必须排除，
    # 否则会把 me-plan 误当成审查报告 plan（plan_sha / 时间序全错位）。
    plans = [e for e in events
             if e.get("review_type") == "dispatch-plan"
             and e.get("reviewer") != "me-agent"
             and e.get("doc_id") == doc_id and e.get("seq") == str(step)]
    if not plans:
        return [f"[FAIL] 缺 dispatch-plan 事件（step {step}），独立性无出处证据"]
    plan_sha = plans[-1].get("unit_ids", "")
    plan_path = Path(plans[-1].get("report_path", ""))
    if not plan_sha:
        return ["[FAIL] dispatch-plan 事件缺 plan_sha"]

    # 结果事件：按 role 索引已完成的 dispatch-result。
    results: dict[str, dict[str, str]] = {}
    for e in events:
        if (e.get("review_type") == "dispatch-result"
                and e.get("doc_id") == doc_id and e.get("seq") == str(step)
                and e.get("status") == "completed-pass"):
            results[e.get("reviewer", "")] = e

    all_findings: dict[str, set[str]] = {}
    baseline_findings: set[str] = set()
    if baseline is not None and baseline.is_dir():
        for p in baseline.glob("*.md"):
            for ln in body_lines(p.read_text(encoding="utf-8", errors="replace")):
                if SECTION_RE.search(ln):
                    baseline_findings.add(finding_key(ln))

    plan_mtime = plan_path.stat().st_mtime if plan_path.is_file() else 0.0

    for role in roles:
        report = reports / f"{role}.md"
        if not report.is_file():
            errs.append(f"[FAIL] 缺报告：{role}.md")
            continue
        text = report.read_text(encoding="utf-8", errors="replace")

        # (1) 派发结果事件绑定：plan_sha + report_sha 双绑定。
        ev = results.get(role)
        if ev is None:
            errs.append(f"[FAIL] 缺 dispatch-result 事件：{role}（未真派发）")
        else:
            if ev.get("unit_ids") != plan_sha:
                errs.append(f"[FAIL] {role} dispatch-result 的 plan_sha 与当前 plan 不符")
            import hashlib
            actual_sha = hashlib.sha256(report.read_bytes()).hexdigest()
            if ev.get("unit_sha") != actual_sha:
                errs.append(f"[FAIL] {role} dispatch-result 的 report_sha 与报告不符")

        # (2) 报告头必须回引派发标识（由 plan 生成，主 agent 不知道内容则写不出）。
        if not re.search(rf"DISPATCH-ID\s*[:：]\s*{re.escape(plan_sha)}", text):
            errs.append(f"[FAIL] {role}.md 缺 DISPATCH-ID: {plan_sha[:12]}...")

        # (3) 正文信息量下限（只量正文，不量头——修 workflow-run.py:674 的失效点）。
        lines = body_lines(text)
        body_chars = len(re.sub(r"\s+", "", "".join(lines)))
        sec_findings = [ln for ln in lines if SECTION_RE.search(ln)]
        if body_chars < MIN_BODY_CHARS:
            errs.append(f"[FAIL] {role}.md 正文 {body_chars} 字符 < {MIN_BODY_CHARS}（疑似只写头）")
        if len(sec_findings) < MIN_SECTION_FINDINGS:
            errs.append(f"[FAIL] {role}.md 带节号发现 {len(sec_findings)} 条 < {MIN_SECTION_FINDINGS}")
        all_findings[role] = {finding_key(ln) for ln in sec_findings}

        # (4) 角色专有探针（答案类型互斥，值非空）。
        probe = ROLE_PROBES.get(role)
        if probe:
            m = re.search(rf"{probe['field']}\s*[:：]\s*(.+)", text)
            if not m or not m.group(1).strip():
                errs.append(f"[FAIL] {role}.md 缺角色探针「{probe['field']}:」或值为空")
            elif probe["need"] == "ChN.M" and not SECTION_RE.search(m.group(1)):
                errs.append(f"[FAIL] {role}.md 探针「{probe['field']}」缺 ChN.M 节号")

        # (5) 时间序：plan < 报告 < result recorded_at。
        if plan_mtime and report.stat().st_mtime < plan_mtime - 1:
            errs.append(f"[FAIL] {role}.md mtime 早于 plan（疑似先写报告后补派发）")
        if ev:
            ra = _parse_notes(ev.get("notes", "")).get("recorded_at", "")
            if ra:
                try:
                    rt = datetime.fromisoformat(ra).timestamp()
                    if report.stat().st_mtime > rt + 60:
                        errs.append(f"[FAIL] {role}.md mtime 晚于 result 记录时间")
                except ValueError:
                    pass

    # (5b) me-agent 每语义步预审记录（作者裁决）。只要求「记录存在」，
    #      不把 verdict 当门——未追认判决无约束力（me.md:17，DS 第二轮论证）。
    me_records = [e for e in events
                  if e.get("review_type") == "dispatch-result"
                  and e.get("doc_id") == doc_id and e.get("seq") == str(step)
                  and e.get("reviewer") == "me-agent"
                  and e.get("status") in ("completed-pass", "completed-fail")]
    if not me_records:
        errs.append(f"[FAIL] 缺 me-agent 预审记录（step {step}）")

    # (6) 跨报告发现句不得精确重复；也不得与上一轮 baseline 重复。
    seen: dict[str, str] = {}
    for role, keys in all_findings.items():
        for k in keys:
            if k in seen and seen[k] != role:
                errs.append(f"[FAIL] 发现句在 {seen[k]} 与 {role} 重复（疑似抄写）")
            seen[k] = role
            if k in baseline_findings:
                errs.append(f"[FAIL] {role}.md 发现句与 baseline 重复（跨轮复制）")

    return errs


def self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        db = root / "db"
        db.mkdir()
        reports = root / "reports"
        reports.mkdir()
        plan = root / "plan.json"
        plan_sha = "a" * 64
        plan.write_text(json.dumps({"plan_sha": plan_sha}), encoding="utf-8")

        def append(review_type: str, **kw: str) -> None:
            row = {"review_id": "r", "doc_id": "d", "edition": "workflow-v4", "round": "4",
                   "review_type": review_type, "unit_ids": kw.get("unit_ids", ""),
                   "reviewer": kw.get("reviewer", ""), "target_commit": "",
                   "doc_sha": "", "report_path": kw.get("report_path", ""),
                   "report_sha": kw.get("report_sha", ""), "status": kw.get("status", ""),
                   "seq": "4", "unit_sha": kw.get("unit_sha", ""),
                   "notes": kw.get("notes", "")}
            with (db / "review_event.csv").open("a", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(row))
                if f.tell() == 0:
                    w.writeheader()
                w.writerow(row)

        append("dispatch-plan", unit_ids=plan_sha, report_path=str(plan), status="planned")
        body_base = ("DISPATCH-ID: " + plan_sha + "\nHARD-REJECTIONS: 0\nVERDICT: PASS\n## 发现\n")
        for i, role in enumerate(DEFAULT_ROLES):
            from datetime import timezone
            probe = ROLE_PROBES[role]["field"]
            findings = "\n".join(f"§1.{i + j + 1} 第{j}条实质发现与取证说明，足够长以通过信息量门。" * 2
                                 for j in range(3))
            txt = body_base + f"{probe}: Ch1.{i + 1} 具体探针内容。\n" + findings + "\n" + "说明段落。" * 130
            p = reports / f"{role}.md"
            p.write_text(txt, encoding="utf-8")
            import hashlib
            append("dispatch-result", unit_ids=plan_sha, reviewer=role,
                   unit_sha=hashlib.sha256(p.read_bytes()).hexdigest(),
                   status="completed-pass", notes="recorded_at=2030-01-01T00:00:00+00:00")
        # me-agent 每语义步预审记录（verdict 不作门，只要求存在）
        append("dispatch-result", unit_ids=plan_sha, reviewer="me-agent",
               status="completed-pass", notes="verdict=PROCEED;ratification=provisional")

        if check("d", 4, reports, db, list(DEFAULT_ROLES)):
            print("SELF-TEST FAIL: 合法 provenance 被判红")
            return 1

        # 负例 1：删一个 result 事件
        rows = list(_load_events(db))
        rows = [r for r in rows if not (r["review_type"] == "dispatch-result"
                                        and r["reviewer"] == "g18")]
        with (db / "review_event.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader(); w.writerows(rows)
        if not any("缺 dispatch-result" in e for e in check("d", 4, reports, db, list(DEFAULT_ROLES))):
            print("SELF-TEST FAIL: 缺 result 未被拦")
            return 1
        append("dispatch-result", unit_ids=plan_sha, reviewer="g18",
               unit_sha=__import__("hashlib").sha256((reports / "g18.md").read_bytes()).hexdigest(),
               status="completed-pass")

        # 负例 2：正文过短（只写头 + 2 行正文 ≈ 现有 44 份报告）
        short = reports / "editor.md"
        orig = short.read_text(encoding="utf-8")
        short.write_text("DISPATCH-ID: " + plan_sha + "\nHARD-REJECTIONS: 0\nVERDICT: PASS\n## 发现\n§1.1 一句。\n§1.2 二句。\n", encoding="utf-8")
        errs = check("d", 4, reports, db, list(DEFAULT_ROLES))
        # 同步 report_sha（改正文会让绑定失效，但信息量门也应独立触发）
        import hashlib
        rows = list(_load_events(db))
        for r in rows:
            if r["review_type"] == "dispatch-result" and r["reviewer"] == "editor":
                r["unit_sha"] = hashlib.sha256(short.read_bytes()).hexdigest()
        with (db / "review_event.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
        errs = check("d", 4, reports, db, list(DEFAULT_ROLES))
        if not any("正文" in e and "<" in e for e in errs):
            print("SELF-TEST FAIL: 正文过短未被拦")
            return 1
        short.write_text(orig, encoding="utf-8")

        # 负例 3：缺角色探针
        p = reports / "reference.md"
        orig = p.read_text(encoding="utf-8")
        p.write_text(re.sub(r"缺数字:.*", "", orig), encoding="utf-8")
        if not any("角色探针" in e for e in check("d", 4, reports, db, list(DEFAULT_ROLES))):
            print("SELF-TEST FAIL: 缺探针未被拦")
            return 1
        p.write_text(orig, encoding="utf-8")

        # 负例 4：发现句重复
        p = reports / "editor.md"
        orig = p.read_text(encoding="utf-8")
        dup = "§9.9 完全相同的发现句用于检测抄写行为，足够长以通过信息量下限检查。"
        p.write_text(orig + "\n" + dup + "\n", encoding="utf-8")
        g = reports / "g18.md"
        g.write_text(g.read_text(encoding="utf-8") + "\n" + dup + "\n", encoding="utf-8")
        if not any("重复" in e for e in check("d", 4, reports, db, list(DEFAULT_ROLES))):
            print("SELF-TEST FAIL: 发现句重复未被拦")
            return 1

    print("SELF-TEST OK report-provenance-check")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="审查报告出处证据门")
    ap.add_argument("--db", type=Path, default=ROOT / "rewrite-notes/meta/db")
    ap.add_argument("--doc", default="")
    ap.add_argument("--step", type=int, default=0)
    ap.add_argument("--reports", type=Path)
    ap.add_argument("--artifact", type=Path)
    ap.add_argument("--roles", default="")
    ap.add_argument("--baseline", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.doc or not args.reports:
        ap.print_help()
        return 2
    roles = [r for r in args.roles.split(",") if r] or list(DEFAULT_ROLES)
    errs = check(args.doc, args.step, args.reports, args.db, roles, args.artifact, args.baseline)
    for e in errs:
        print(e)
    if errs:
        print(f"report-provenance-check: FAIL（{len(errs)} 项）", file=sys.stderr)
        return 1
    print("report-provenance-check: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
