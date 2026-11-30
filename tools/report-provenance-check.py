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
    # w4-code-review：代码步三对抗角色（与文档六探针互斥）。
    "code-correctness": {"field": "反例", "need": "ChN.M", "hint": "触发条件+后果+锚点"},
    "test-audit": {"field": "变异", "need": "ChN.M", "hint": "该测试抓住的生产变异/实测演练"},
    "design-subtraction": {"field": "删法", "need": "ChN.M", "hint": "具体替代方案"},
    # 裁决 ④：Ch7 映射对账员（v2 Iceman-P1：探针互斥覆盖缺 13）。
    "mapping-auditor": {"field": "对账", "need": "ChN.M", "hint": "双侧坐标+一句结论"},
    # 本轮审计（作者：「所有 subagent 输出必须用到」）：此前 4 个角色零探针——
    # 连「角色专有答案类型」都不查，报告内容对机器完全不可辨。
    "ch5-test-claims": {"field": "失效主张", "need": "ChN.M",
                        "hint": "哪条测试主张是假的/无断言支撑"},
    "instructional-outline": {"field": "前置缺口", "need": "ChN.M",
                              "hint": "依赖倒置或未教先用的概念"},
    "editor-outline": {"field": "结构冗余", "need": "ChN.M",
                       "hint": "可删/可并的节与理由"},
    "reader-b": {"field": "盲重建分歧", "need": "ChN.M",
                 "hint": "盲读后与节序推断不一致处"},
    # step1/2 语义步（作者 2026-11-29）：scope/fact 的事实错误会被 step3/4
    # 原样继承；此前这两步只有机械门，没有角色核对真假。
    "scope-auditor": {"field": "越界项", "need": "§",
                      "hint": "范围外内容或漏纳入的主线"},
    "fact-auditor": {"field": "事实错误", "need": "path:symbol",
                     "hint": "与 C 源不符的断言（附源码锚点）"},
}
DEFAULT_ROLES = tuple(ROLE_PROBES)
# w4-code-review：step6 的三对抗角色可沿用 step5 的同 aggregate 报告（代码未变）。
CODE_ROLES = ("code-correctness", "test-audit", "design-subtraction")
CODE_STEPS = {5, 6}
# 代码步报告的发现坐标额外接受事实/契约条目号形态（Ch2.I4、01.Ch3.P-8）：
# 与 workflow-run.py:_report_body_chars(code=True) 同口径（改动须两处同步）。
# 收紧为全大写 ID（loop3 冷读 P2-a：宽字符版连 "Ch1.Rust" 都算坐标）。
# C2（轨迹 01-boot-shim-bootstrap §七 step5）：与 workflow-run.py:2856 同口径——
# 代码步发现的真实坐标是 `path:symbol`，只认 ChN.ID 会逼 subagent 伪造假坐标。
CODE_COORD_RE = re.compile(
    r"Ch\d+\.[A-Z][A-Z0-9]*(?:-\d+)?|[A-Za-z0-9_./-]+\.(?:rs|md):[A-Za-z_][A-Za-z0-9_:]*")

HEADER_RE = re.compile(r"^\s*[A-Z][A-Z0-9_-]*\s*[:：]")
SECTION_RE = re.compile(r"(?:Ch\d+\.\d+|§\d+\.\d+)")
# 覆盖表/复验表不是发现；这些节的行不计入“带节号发现”。
SKIP_SECTION_RE = re.compile(r"^##\s*(?:检查覆盖|复验)\b")
# step1/2 的自然坐标是 `ML-N` 与 C/构建锚点，不是 §N.M。
STEP12_COORD = re.compile(
    r"(?:ML-\d+|[\w./-]+\.(?:rs|c|h|S):[A-Za-z_][A-Za-z0-9_]*)")
# path:symbol 或 [symbol](path) 锚点（代码步探针/发现的合法坐标形态）。
ANCHOR_RE = re.compile(
    r"(?<![\w./-])[\w./-]+\.(?:rs|c|h):[A-Za-z_][A-Za-z0-9_]*"
    r"|\[[\w:]+\]\((?<![\w./-])[\w./-]+\.(?:rs|c|h)\)")
PUNCT_RE = re.compile(r"[\s，。！？；：、,.!?;:()（）\[\]《》`*_#]+")

MIN_BODY_CHARS = 600
MIN_SECTION_FINDINGS = 3

# W-R3：step14 是接缝审查（六角色只查衔接、不逐行重审冻结章），不能套章级探针/节号发现。
SEAM_ONLY_STEPS = {14}
# 与 workflow-run.py SEAM_CATS / SEAM_FINDING_RE 同口径：五类限定 + 证据≥6字。
SEAM_CATS = ("跨章重复定义", "术语漂移", "章间过渡", "指针落空", "摘要↔原文不一致")
# P1-A：接受多级坐标（§3.2.2.1 / Ch3.2.1），不只 §N.N——正文真实节号常是多级。
_SEAM_COORD = r"(?:Ch\d+(?:\.\d+)+|§\d+(?:\.\d+)+)"
SEAM_FINDING_RE = re.compile(
    r"(?m)^\s*(?:" + "|".join(SEAM_CATS) + r")\s*\|\s*"
    + _SEAM_COORD + r"\s*\|\s*" + _SEAM_COORD + r"\s*\|\s*(\S.{5,})")
SEAM_CH_COORD_RE = re.compile(_SEAM_COORD)
# 与 workflow-run.py SEAM_TEMPLATE_RE 同口径：模板句不算实质理由。
SEAM_TEMPLATE_RE = re.compile(r"无需改动|衔接自然|结构合理|未发现问题|整体一致|没有问题")


def seam_ok(text: str) -> bool:
    """step14 接缝判据：至少一条「类别|ChN.M|ChM.K|证据」，或
    SEAM-FINDINGS:0 + 两章坐标 + 实质理由（非模板句）+ 具体锚点（复用 workflow-run.py:720-741）。

    P1-A修复（轨迹 01-boot-shim-bootstrap §五b，三方审查一致）：接缝判据曾因
    「行首带 `1. ` 列表符」或「坐标为 §N.N.N 多级」把格式正确的接缝发现判红，
    step14 因此重派 4 轮。这里先做版面归一化（去行首列表符、接受多级坐标），
    不改变五类限定、坐标数、证据≥6字、非模板句等语义判据。
    """
    norm = re.sub(r"(?m)^\s*\d+[.)、]\s*", "", text)  # 去行首列表编号
    fm = SEAM_FINDING_RE.search(norm)
    if fm and not SEAM_TEMPLATE_RE.search(fm.group(0)):
        return True
    if re.search(r"(?mi)^\s*SEAM-FINDINGS\s*[:：]\s*0\b", text):
        m = re.search(r"(?mi)^\s*SEAM-JUSTIFICATION\s*[:：]\s*(.+)", text)
        if m and len(SEAM_CH_COORD_RE.findall(m.group(1))) >= 2 \
                and len(re.sub(r"[\s\W]+", "", m.group(1))) >= 6 \
                and not SEAM_TEMPLATE_RE.search(m.group(1)):
            return True
    return False


def body_lines(text: str) -> list[str]:
    """去掉 KEY: value 头、markdown 标题与空行后的正文行。

    评审 P1-9：`## 检查覆盖` / `## 复验` 的表行不是“发现”，CONFIRMED 也不是；
    旧实现把它们计入“≥3 条带节号发现”，空转 PASS 可凑数。
    """
    out: list[str] = []
    skip = False
    for ln in text.splitlines():
        if ln.lstrip().startswith("## "):
            skip = bool(SKIP_SECTION_RE.match(ln.strip()))
            continue
        if HEADER_RE.match(ln) or ln.lstrip().startswith("#"):
            continue
        if skip:
            continue
        s = ln.strip()
        if s and not re.search(r"(?i)\bCONFIRMED\b|确认已修复", s):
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


def _carried_evidence(doc_id: str, role: str, events: list[dict[str, str]],
                      artifact: Path | None):
    """step6 三对抗角色的沿用证据：返回 (report_path, plan_sha, plan_mtime, result_event)。

    与 workflow-run.py carried_code_report 同判据（改动须两处同步）：
      · 当前冻结产物带 aggregate_sha，且与 step5 plan 指向冻结产物的 aggregate 相等；
      · step5 有该角色 completed-pass 派发，报告文件仍在且 sha 与登记一致；
      · step6 尚无该角色 completed-pass 派发（已真派发即不存在「沿用」）。
    """
    import hashlib
    if artifact is None or not artifact.is_file():
        return None
    try:
        agg_now = str(json.loads(artifact.read_text(encoding="utf-8")).get("aggregate_sha", ""))
    except Exception:
        return None
    if not agg_now:
        return None
    if any(e.get("review_type") == "dispatch-result" and e.get("doc_id") == doc_id
           and str(e.get("seq")) == "6" and e.get("reviewer") == role
           and e.get("status") == "completed-pass" for e in events):
        return None
    plans5 = [e for e in events if e.get("review_type") == "dispatch-plan"
              and e.get("reviewer") != "me-agent" and e.get("doc_id") == doc_id
              and str(e.get("seq")) == "5"]
    if not plans5:
        return None
    p5_path = Path(plans5[-1].get("report_path", ""))
    if not p5_path.is_file():
        return None
    try:
        p5 = json.loads(p5_path.read_text(encoding="utf-8"))
        art5 = Path(str(p5.get("artifact", "")))
        agg5 = str(json.loads(art5.read_text(encoding="utf-8")).get("aggregate_sha", "")) \
            if art5.is_file() else ""
    except Exception:
        return None
    if not agg5 or agg5 != agg_now:
        return None
    plan5_sha = str(plans5[-1].get("unit_ids", "") or "")
    for e in events:
        if (e.get("review_type") == "dispatch-result" and e.get("doc_id") == doc_id
                and str(e.get("seq")) == "5" and e.get("reviewer") == role
                and e.get("status") == "completed-pass"
                and str(e.get("unit_ids", "") or "") == plan5_sha):
            raw = str(e.get("report_path", "")).strip()
            if not raw:
                continue
            rp = Path(raw)
            if not rp.is_absolute():
                rp = ROOT / rp
            if rp.is_file() and e.get("unit_sha", "") == hashlib.sha256(rp.read_bytes()).hexdigest():
                return rp, plan5_sha, p5_path.stat().st_mtime, e
    return None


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
        ev: dict[str, str] | None = None
        role_plan_sha, role_plan_mtime = plan_sha, plan_mtime
        # w4-code-review：step6 三对抗角色沿用 step5 同 aggregate 报告（代码未变）。
        if step == 6 and role in CODE_ROLES and not report.is_file():
            carried = _carried_evidence(doc_id, role, events, artifact)
            if carried is not None:
                report, role_plan_sha, role_plan_mtime, ev = carried
        if not report.is_file():
            errs.append(f"[FAIL] 缺报告：{role}.md")
            continue
        text = report.read_text(encoding="utf-8", errors="replace")

        # (1) 派发结果事件绑定：plan_sha + report_sha 双绑定。
        if ev is None:
            ev = results.get(role)
        if ev is None:
            errs.append(f"[FAIL] 缺 dispatch-result 事件：{role}（未真派发）")
        else:
            if ev.get("unit_ids") != role_plan_sha:
                errs.append(f"[FAIL] {role} dispatch-result 的 plan_sha 与当前 plan 不符")
            import hashlib
            actual_sha = hashlib.sha256(report.read_bytes()).hexdigest()
            if ev.get("unit_sha") != actual_sha:
                errs.append(f"[FAIL] {role} dispatch-result 的 report_sha 与报告不符")

        # (2) 报告头必须回引派发标识（由 plan 生成，主 agent 不知道内容则写不出）。
        if not re.search(rf"DISPATCH-ID\s*[:：]\s*{re.escape(role_plan_sha)}", text):
            errs.append(f"[FAIL] {role}.md 缺 DISPATCH-ID: {role_plan_sha[:12]}...")

        # W-R3：step14 接缝审查只查衔接、不逐行重审冻结章，套章级探针/节号发现会违反
        # 「SEAM-ONLY」并触碰冻结章（me-agent 裁决）。按 step 分流判据。
        if step in SEAM_ONLY_STEPS:
            if not seam_ok(text):
                errs.append(f"[FAIL] {role}.md step14 接缝判据不满足（须 SEAM-FINDINGS 行或"
                            " SEAM-FINDINGS:0 + 两章坐标/实质理由/锚点）")
            # W-R3 对抗复验：接缝发现句也参与跨报告去重——六角色逐字复制同一段接缝
            # 理由仍须被拦（防「顺手写六份」）。取接缝发现行 + SEAM-JUSTIFICATION 句。
            seam_lines = [ln.strip() for ln in text.splitlines()
                          if SEAM_FINDING_RE.search(ln)
                          or re.match(r"^\s*SEAM-JUSTIFICATION\s*[:：]", ln)]
            all_findings[role] = {finding_key(ln) for ln in seam_lines if len(finding_key(ln)) >= 6}
        else:
            # (3) 正文信息量下限（只量正文，不量头——修 workflow-run.py:674 的失效点）。
            lines = body_lines(text)
            body_chars = len(re.sub(r"\s+", "", "".join(lines)))
            # 代码步报告的发现坐标额外接受条目号形态（与 workflow-run 同口径）。
            sec_findings = [ln for ln in lines if SECTION_RE.search(ln)
                            or (step in CODE_STEPS and CODE_COORD_RE.search(ln))
                            or (step in (1, 2) and STEP12_COORD.search(ln))]
            if body_chars < MIN_BODY_CHARS:
                errs.append(f"[FAIL] {role}.md 正文 {body_chars} 字符 < {MIN_BODY_CHARS}（疑似只写头）")
            if len(sec_findings) < MIN_SECTION_FINDINGS:
                errs.append(f"[FAIL] {role}.md 带节号发现 {len(sec_findings)} 条 < {MIN_SECTION_FINDINGS}")
            all_findings[role] = {finding_key(ln) for ln in sec_findings}

            # (4) 角色专有探针（答案类型互斥，值非空）。
            # 代码角色探针只要求一句实质内容（≥12 字符）：坐标义务在发现行，
            # 逼探针凑坐标会催生装饰性锚点（loop3 真派发实测：删法探针是
            # 完整替代方案、自然落在模块名上而非 path:symbol）。
            probe = ROLE_PROBES.get(role)
            if probe:
                # 报告常把探针写成 `**盲重建分歧**: …`；`**` 不算探针缺失。
                m = re.search(rf"\**{re.escape(probe['field'])}\**\s*[:：]\s*(.+)", text)
                if not m or not m.group(1).strip():
                    errs.append(f"[FAIL] {role}.md 缺角色探针「{probe['field']}:」或值为空")
                elif ((role in CODE_ROLES or role == "mapping-auditor")
                      and len(m.group(1).strip()) < 12):
                    errs.append(f"[FAIL] {role}.md 探针「{probe['field']}」过于敷衍"
                                "（<12 字符，须一句实质"
                                f"{probe['hint']}）")
                elif (probe["need"] == "ChN.M" and role not in CODE_ROLES
                      and not SECTION_RE.search(m.group(1))
                      and len(sec_findings) < MIN_SECTION_FINDINGS):
                    # C10（轨迹 03-kmain-cstart §五 step4）：探针行的坐标义务与
                    # 上面的「≥3 条带坐标发现」重复；dispatch-plan 只给出 role_probe
                    # 字段名，不给出 need=ChN.M，subagent 按计划写就被拒。代码角色
                    # 早已因同一理由豁免（见上方注释：坐标义务在发现行）。这里在
                    # 发现行坐标已达标时同样豁免探针行——不放松角色探针的实质内容
                    # 与 ≥12 字符要求，也不改变报告→运行时 receipt 的绑定。
                    errs.append(f"[FAIL] {role}.md 探针「{probe['field']}」缺 ChN.M 节号")

        # (5) 时间序：plan < 报告 < result recorded_at（沿用报告对齐其原 plan）。
        if role_plan_mtime and report.stat().st_mtime < role_plan_mtime - 1:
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

        # W-R3：step14 seam 分流——按 seam-review brief 写（无探针/无节号发现）应过。
        reports14 = root / "reports14"
        reports14.mkdir(exist_ok=True)
        plan14 = root / "plan14.json"
        psha14 = "b" * 64
        plan14.write_text(json.dumps({"plan_sha": psha14}), encoding="utf-8")
        # step14 的 plan/result 事件 seq=14
        with (db / "review_event.csv").open("a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(_load_events(db)[0]))
            w.writerow({"review_id": "p14", "doc_id": "d", "edition": "workflow-v4", "round": "14",
                        "review_type": "dispatch-plan", "unit_ids": psha14, "reviewer": "workflow-run",
                        "target_commit": "", "doc_sha": "", "report_path": str(plan14),
                        "report_sha": "", "status": "planned", "seq": "14", "unit_sha": "",
                        "notes": ""})
        seam_topics = {"beginner-me": "术语定义", "g18": "困惑点", "editor": "冗余句",
                       "navigator": "跳读路径", "reference": "缺数值", "instructional": "前置概念",
                       "code-correctness": "前提", "test-audit": "主张",
                       "design-subtraction": "抽象",
                       "mapping-auditor": "映射条目",
                       "ch5-test-claims": "测试主张", "instructional-outline": "前置",
                       "editor-outline": "结构", "reader-b": "重建",
                       "scope-auditor": "范围边界", "fact-auditor": "事实条目"}
        for i, role in enumerate(DEFAULT_ROLES):
            seam_body = ("DOC: d\nCHAPTER: ALL\nDOC-SHA256: " + "c" * 64 + "\nSCOPE: SEAM-ONLY\n"
                         "DISPATCH-ID: " + psha14 + "\nHARD-REJECTIONS: 0\nVERDICT: PASS\n## 接缝\n"
                         "SEAM-FINDINGS: 0\n"
                         f"SEAM-JUSTIFICATION: Ch1.1 → Ch2.1 的{seam_topics[role]}已逐条核对，§3.2 对应一致。\n")
            p = reports14 / f"{role}.md"
            p.write_text(seam_body, encoding="utf-8")
            with (db / "review_event.csv").open("a", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(_load_events(db)[0]))
                w.writerow({"review_id": f"r14-{role}", "doc_id": "d", "edition": "workflow-v4",
                            "round": "14", "review_type": "dispatch-result", "unit_ids": psha14,
                            "reviewer": role, "target_commit": "", "doc_sha": "",
                            "report_path": str(p), "report_sha": "", "status": "completed-pass",
                            "seq": "14", "unit_sha": __import__("hashlib").sha256(p.read_bytes()).hexdigest(),
                            "notes": "recorded_at=2030-01-01T00:00:00+00:00"})
        with (db / "review_event.csv").open("a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(_load_events(db)[0]))
            w.writerow({"review_id": "m14", "doc_id": "d", "edition": "workflow-v4", "round": "14",
                        "review_type": "dispatch-result", "unit_ids": psha14, "reviewer": "me-agent",
                        "target_commit": "", "doc_sha": "", "report_path": "", "report_sha": "",
                        "status": "completed-pass", "seq": "14", "unit_sha": "",
                        "notes": "verdict=PROCEED"})
        if check("d", 14, reports14, db, list(DEFAULT_ROLES)):
            print("SELF-TEST FAIL: step14 seam 报告被章级判据判红")
            return 1
        # 负例：step14 报告无 seam 内容（只有头）应红
        bad14 = reports14 / "editor.md"
        bad14.write_text("DOC: d\nCHAPTER: ALL\nDOC-SHA256: " + "c" * 64 +
                         "\nSCOPE: SEAM-ONLY\nDISPATCH-ID: " + psha14 + "\nVERDICT: PASS\n", encoding="utf-8")
        if not any("接缝" in e or "seam" in e
                   for e in check("d", 14, reports14, db, list(DEFAULT_ROLES))):
            print("SELF-TEST FAIL: step14 无接缝内容未被拦")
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
