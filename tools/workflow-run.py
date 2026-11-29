#!/usr/bin/env python3
"""workflow-run.py — Workflow v4 14 步编排器（R-1/R-2/R-3/R-4/R-7/R-22）

职责：
  start       检查上游冻结、一篇一篇顺序、代码冻结；注入 L0/L1/briefs；写 doc_step
  complete    检查 per-doc checklist、无未批准 defer、新信息代理、产物与报告；冻结
  status/next 查看 14 步状态
  invalidate  代码/文档变更 → 只 stale 受影响步骤；assertion 不变则视为纯润色
  freeze-code 冻结代码文件指纹（step 6 用）；link-code 登记 doc_code_ref
  dispatch    校验 subagent 输入包四项必填，输出派发模板
  inject      转发 rule-inject.py
  --self-test 临时库 + 夹具走完 14 步，含顺序/延期/失效/重开负例
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT / "rewrite-notes" / "meta" / "db"
DEFAULT_CHECKLISTS = ROOT / "prompt" / "review-rules" / "checklists"
DEFAULT_RUNS = ROOT / "tmp" / "workflow-refactor" / "runs"
LEDGER = ROOT / "tools" / "workflow-ledger.py"
INJECT = ROOT / "tools" / "rule-inject.py"
CITATION = ROOT / "tools" / "rule-citation-check.py"
ASSERTION = ROOT / "tools" / "assertion-set.py"
SCOPE = ROOT / "tools" / "scope-check.py"
ANCHORZERO = ROOT / "tools" / "anchor-zero-check.py"
OUTLINE = ROOT / "tools" / "outline-contract-check.py"
OUTLINE_LANDING = ROOT / "tools" / "outline-landing-check.py"
TESTCLAIM = ROOT / "tools" / "test-claim-check.py"
CH6 = ROOT / "tools" / "ch6-repro-check.py"
FINALVIEW = ROOT / "tools" / "final-view-check.py"
TUTORIAL = ROOT / "tools" / "tutorial-rubric-check.py"
DOCSTYLE = ROOT / "tools" / "doc-style-lint.sh"
DENSITY = ROOT / "tools" / "doc-code-density-check.sh"
DOCCITE = ROOT / "tools" / "doc-citation-check.py"

STEP_NAMES = {
    1: "划定知识范围", 2: "C 源码事实（fact）", 3: "Ch1&&Ch2 大纲", 4: "Ch1&&Ch2 正文",
    5: "Rust 代码撰写 + 审查收敛", 6: "（已合并入 step5，不再单独开工）",
    7: "Ch3&&Ch4 大纲", 8: "Ch3&&Ch4 正文",
    9: "Ch5 大纲", 10: "Ch5 正文", 11: "Ch6 大纲", 12: "Ch6 正文", 13: "Ch7 参见",
    14: "全篇 review",
}
# R-23 的「文本数据库行」：step 3/4 同属 ch12 一行；7/8 同属 ch34；9/10 ch5；11/12 ch6。
STEP_TO_UNIT = {
    1: "scope", 2: "fact", 3: "ch12", 4: "ch12", 5: "code", 6: "code",
    7: "ch34", 8: "ch34", 9: "ch5", 10: "ch5", 11: "ch6", 12: "ch6",
    13: "ch7", 14: "full",
}
TASK_FOR_STEP = {
    1: "process", 2: "process", 3: "outline-review", 4: "doc-review",
    5: "code-review", 6: "code-review", 7: "outline-review", 8: "doc-review",
    9: "outline-review", 10: "doc-review", 11: "outline-review", 12: "doc-review",
    13: "doc-review", 14: "process",
}
OUTLINE_STEPS = {3, 7, 9, 11}
# step 4/8/10/12/13 只审对应章；14 才审全文。
STEP_CHAPTERS = {4: (1, 2), 8: (3, 4), 10: (5,), 12: (6,), 13: (7,)}
SLICE_TOOL = ROOT / "tools/extract-chapter-slice.py"
REPORT_STEPS = {3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14}
CODE_STEPS = {5, 6}   # 6 仅保留旧报告格式兼容；start/complete 已拒绝 step6
# step1/2 的审计角色（作者 2026-11-29）：不并入 REPORT_STEPS 的 me/ratify 长链，
# 只要求「一次真派发 + 绑定当前 sha 的报告 + 无 open 发现」。
# 理由：scope/fact 的错误会被 step3/4 原样继承（D01 实测 scope ML-1 两次写错、
# fact I4 写反、image[] 误归 loader），而这两步此前只有机械门。
AUDIT_ROLE_FOR_STEP = {1: "scope-auditor", 2: "fact-auditor"}
ROLE6 = ("beginner-me", "g18", "editor", "navigator", "reference", "instructional")
ROLE_OUTLINE = ("instructional-outline", "editor-outline", "reader-b")
# step1/2 升级为语义步（作者 2026-11-29）：scope/fact 的错误会被 step3/4
# 原样继承——D01 实测 scope ML-1 两次写错、fact I4 写反、image[] 误归 loader，
# 而 step1/2 当时只有机械门（锚点存在/主线覆盖），没有任何角色核对事实真假。
ROLE_SCOPE = ("scope-auditor",)
ROLE_FACT = ("fact-auditor",)
# 作者 2026-11-29：所有角色的发现必须显式分级；写进 plan.json 由主 agent
# 原样转给 subagent（报告缺分级 = 无效，登记前就被 report_finding_errors 拒收）。
FINDING_FORMAT_HINT = (
    "`## 发现` 下每条一行，固定形态："
    "`N. [HARD] **标题** (§x.y 或 path:symbol)：现象/后果/最小修法` 或 "
    "`N. [SHOULD] ...`。"
    "`[HARD]` = 本步不可冻结；`[SHOULD]` = 记欠账、不阻断。"
    "缺锚点或缺分级 → 报告无效。")
# w4-code-review：代码步三对抗角色（正确性/测试有效性/减法教学）。
# 与文档六视角同构：互斥探针、独立 FAIL 权、每条 FAIL 须具体反例或替代方案。
ROLE_CODE = ("code-correctness", "test-audit", "design-subtraction")
# 亮红 first-class 角色全集（UNSOUND+HARD≥1 是合法格式，complete 层阻断）：
# 三对抗 + mapping-auditor。新亮红角色必须进本集，否则落通用分支
# 「缺 HARD-REJECTIONS: 0」——合法红灯不可表达（v2 交叉评审 D-P0 实测）。
ROLE_BRIGHT_RED = frozenset(ROLE_CODE) | set(ROLE6) | set(ROLE_SCOPE) | set(ROLE_FACT) | {
    "mapping-auditor", "ch5-test-claims", "reader-b",
    "instructional-outline", "editor-outline"}
EXTRA_TASKS = {5: ("code-excellence", "test-audit"), 6: ("code-excellence", "test-audit")}
BRIEFS_FOR_STEP = {5: ("design-review",) + ROLE_CODE,
                   6: ("design-review",) + ROLE_CODE,
                   13: ("mapping-auditor",), 14: ("seam-review",)}
CODE_EXCELLENCE = ROOT / "tools" / "code-excellence-check.py"
MUST_ITEMS = ROOT / "prompt" / "review-rules" / "must-items.tsv"
PROVENANCE = ROOT / "tools" / "report-provenance-check.py"
# step14 接缝审查：只查衔接、不逐行重审冻结章，套章级探针/节号发现会违反 SEAM-ONLY。
SEAM_ONLY_STEPS = {14}
# B4：空断言集的 sha（sha256 of ""）。空集恒等于空集，不能作为「纯润色」的依据。
EMPTY_ASSERTION_SHA = hashlib.sha256(b"").hexdigest()
# C4：完成态集合。frozen 是旧值（存量），completed-waived 是统一完成态。
# 「下游只认完成」的判定统一用 DONE_STATUSES，不再写死 == "frozen"。
# w4-ev2：completed-verified 已删除——「作者签过」是 unit-ratify.reviewer=
# ratified-by-author 事件，不是状态；verified/waived 两态在所有门上等价，
# 只在 publish-gate 造成两套口径，删除后事件成为唯一口径。
DONE_STATUSES = ("frozen", "completed-waived")
# 自测专用依赖注入开关。只在本进程的 Namespace 上存在，CLI 无法传入
# （argparse 未声明该参数，命令行给 --_selftest-gate-stub 会报 unrecognized）。
# 生产路径 gates 无条件真跑；这份开关只为 self-test 夹具提供确定性。
GATE_STUB_ATTR = "_selftest_gate_stub"

# ---------------------------------------------------------------------------
# 接线断言声明表（me-decision-001 判决 1–3）
# ---------------------------------------------------------------------------
# 判据（判决 2）：以错误列表/returncode 直接决定命令失败的判据函数，都是
# 「门」。返回 bool 的凭证/重跑/代理谓词不在此表（已有命令级或函数级专项
# 用例），但入口新增调用仍必须显式归类。每道门必须在 WIRE_GATES 登记；
# 入口函数新增模块函数调用而未分类，_wiring_discovery_errors() 判红——
# 新增门不填表即红。
#
# self_test 的接线段按这张表做三件事：
#   liveness：从命令入口（不是直接调函数）真的执行到该门的调用点；
#   potency ：把该门换成「返回一条错误」，命令必须失败且错误可见；
#   symbol  ：run_gate 的命令门按 payload 逐个点名（删掉某个门 → 该符号消失）。
WIRE_GATES = (
    "validate_checklist", "check_required_evidence", "run_evidence_logged",
    "evidence_log_errors", "run_must_cmd_checks", "freeze_integrity_errors",
    "code_step_evidence", "ledger_check", "check_reports",
    "report_binding_errors", "receipt_errors", "step_recheck_errors",
    "stale_role_reports", "run_gate", "replay_evidence", "plan_integrity_errors",
    "report_finding_errors", "me_integrity_errors",
)
# run_gate 的命令门：cmd_complete 里以 str(常量) 出现；SCOPE 带 --fact 单列。
WIRE_GATE_SYMBOLS = (
    "OUTLINE", "TESTCLAIM", "CH6", "CODE_EXCELLENCE", "SCOPE", "SCOPE--fact",
    "ANCHORZERO", "CITATION", "FINALVIEW",
)
# 入口函数里合法的非门调用。判据：不以错误列表/returncode 直接决定命令失败；
# 它们各自已有命令级或函数级专项用例（见每行理由），不重复做门级断言。
# 新增函数若落进这里，等于显式声明「它不是错误列表门」——必须在这一行给出理由。
WIRE_NON_GATES = frozenset({
    "_artifact",                 # 取产物路径
    "_delegated_queue_path",     # 追认队列路径
    "_me_verdicts",              # me 判决读取（sticky BLOCK 已有专项用例）
    "_report_body_chars",        # 报告信息量计算
    "_v4_event",                 # 事件记账
    "_write_delegated_queue",    # 追认队列写入
    "artifact_symbol",           # 产物锚点解析（path_symbol 代理已有专项）
    "finding_resolved",          # finding 状态谓词（closed/author-deferred）
    "_fresh_report_event",       # 报告新鲜度谓词（报告仍在且 sha 未变）
    "author_evidence_ok",        # 作者凭证校验（A4 专项）
    "ce_evidence_commands",      # CE 命令解析（replay 前的纯解析）
    "checklist_path",            # 路径拼接
    "doc_identity",              # 文档身份解析
    "ledger_append",             # 账本写入
    "ledger_counts",             # 账本计数
    "ledger_update",             # 账本更新
    "now",                       # 时间戳
    "proxy_ok",                  # new-info 代理判定（path_symbol 等专项）
    "register_report_findings",  # 发现登记（幂等专项）
    "rerun_has_dispatch_evidence",    # D-R2 重跑判据（专项）
    "rerun_has_fresh_gate_evidence",  # D-R2 重跑判据（专项）
    "review_event",              # 审计事件写入
    "roles_for_step",            # 角色集合
    "row_for",                   # 行查找
    "run_dir",                   # 目录拼接
    "runtime_receipt_ok",        # 运行时凭证（receipt 专项）
    "runtime_session_record",    # 运行时会话读取（receipt 专项）
    "safe_int",                  # 整型解析
    "sha_file",                  # 文件哈希
    "step_artifact_path",        # 本步约定产物路径
    "table_rows",                # 表格读取
})


def run_gate(args, cmd: list[str], cwd: Path | None = None,
             timeout: int | None = None) -> int:
    """执行一个门命令并返回 returncode。self-test 注入时返回 0。"""
    if getattr(args, GATE_STUB_ATTR, False):
        return 0
    kw: dict = {"cwd": cwd or ROOT, "capture_output": True}
    if timeout is not None:
        kw["timeout"] = timeout
    return subprocess.run(cmd, **kw).returncode


def rerun_has_dispatch_evidence(db: Path, doc_id: str, step: int) -> bool:
    """D-R2 重跑死循环修复（me-agent 裁决方案A窄化版）：

    重跑内容未变的步骤时，真派发发现的 P2 若登记 open 就阻断冻结（D-138 零欠账），
    关闭后又因「无新增 finding/ref/decision」被 new-info 门拒。两门互斥成死循环。
    本 helper 判定「本轮真实派发证据」：本步有绑定当前产物 sha 的 dispatch-result/me 事件
    （report_sha 非空，经 _fresh_report_event 校验新鲜度），且本步至少一条 finding 已 closed
    （处置留痕）。满足则视为本轮有新信息，但不触碰零欠账门（open finding 仍阻断）。
    """
    row = row_for(table_rows(db, "doc_step"), doc_id, step)
    # 本轮 start 时间（notes 里「started <ISO8601>」），取最后一次（每次 start 覆盖）。
    m = re.search(r"started\s+([\dT:+\-]+)", str((row or {}).get("notes", "")))
    start_ts = m.group(1) if m else ""
    events = table_rows(db, "review_event")
    disp = []
    for e in events:
        if not (e.get("doc_id") == doc_id and e.get("review_type") == "dispatch-result"
                and str(e.get("seq")) == str(step) and str(e.get("unit_sha", "")).strip()):
            continue
        # 对抗复验套利修复：派发事件必须晚于本轮 start，堵住「复用上一轮旧事件冒充本轮新增」。
        ra = re.search(r"recorded_at=([\dT:+\-]+)", e.get("notes", ""))
        if start_ts and (not ra or ra.group(1) < start_ts):
            continue
        disp.append(e)
    if not disp:
        return False
    step_sha = str((row or {}).get("sha", "") or "")
    if step_sha and not any(_fresh_report_event(e, step_sha) for e in disp):
        return False
    closed = [f for f in table_rows(db, "finding")
              if f.get("doc_id") == doc_id and str(f.get("step")) == str(step)
              and f.get("status") == "closed"]
    return bool(closed)


def roles_for_step(step: int) -> tuple[str, ...]:
    """本步必需的独立审查角色（派发计划与报告门共用同一集合）。"""
    if step in AUDIT_ROLE_FOR_STEP:
        return (AUDIT_ROLE_FOR_STEP[step],)
    if step in OUTLINE_STEPS:
        return ROLE_OUTLINE
    if step == 5:
        # step5 合并原 step6：代码撰写 + design-review + 三对抗同一闭环。
        return ("design-review",) + ROLE_CODE
    if step == 6:
        # 兼容旧报告/自测；step6 不再独立开工。
        return ("design-review",) + ROLE_CODE
    if step == 10:
        return ROLE6 + ("ch5-test-claims",)
    if step == 13:
        # 裁决 ④：Ch7 参见章的语义验收 = 映射对账员（双向对账，非六视角——
        # 查找表没有读者视角的靶子，deepseek-D-10c）。
        return ("mapping-auditor",)
    return ROLE6  # 3/4/7/8/9/11/12/14

# checklist 的「证据」不能拿任意一条白名单命令顶替：每步至少命中这些 Gate 命令。
REQUIRED_EVIDENCE = {
    1: (("scope-check.py",),),
    2: (("anchor-zero-check.py",),),
    3: (("outline-contract-check.py",),),
    4: (("tutorial-rubric-check.py",), ("doc-style-lint.sh",),
        ("doc-code-density-check.sh",), ("doc-citation-check.py",)),
    5: (("cargo", "test"), ("cargo", "clippy")),
    6: (("code-excellence-check.py",), ("pattern-gate.sh",),
        ("check-clippy-ratchet.sh",), ("cargo", "test"), ("cargo", "clippy")),
    7: (("outline-contract-check.py",),),
    8: (("tutorial-rubric-check.py",), ("doc-style-lint.sh",),
        ("doc-code-density-check.sh",), ("doc-citation-check.py",)),
    9: (("outline-contract-check.py",),),
    10: (("test-claim-check.py",), ("tutorial-rubric-check.py",),
         ("doc-style-lint.sh",), ("doc-code-density-check.sh",),
         ("doc-citation-check.py",)),
    11: (("outline-contract-check.py",),),
    12: (("ch6-repro-check.py",), ("tutorial-rubric-check.py",),
         ("doc-style-lint.sh",), ("doc-code-density-check.sh",),
         ("doc-citation-check.py",)),
    13: (("doc-code-map.sh",), ("anchor-resolve.sh",), ("notes-link-check.py",)),
    14: (("final-view-check.py",),),
}
# ReDoS 修复（loop-C-2 遗产实测：^.*(...)$ 包裹在长行上是 O(n²) 回溯——
# n=20k→1.2s、n=200k→>2min；纯 containment 后前导贪婪类在「全失败行」上
# 仍是 O(n²)。原子组 (?>...) 断掉回溯：Python ≥3.11。扫描线性。
EVIDENCE_RE = re.compile(
    # ReDoS 三修（loop-C-2）：①去 ^.*(...)  包裹（O(n²) 回溯）②原子组（断指数）
    # ③负向后行断言（非词元边界的起点 O(1) 跳过——原子组只断指数，断不了
    # 逐位重扫的平方项）。三件齐了才是线性。
    r"(?<![\w./-])[\w./-]+\.(?:rs|c|h|md):(?:\d+|[A-Za-z_])"
    r"|(?:Ch\d+\.\d+|§\d+\.\d+).{6,}"
)
CE_IDS = tuple(f"CE-0{i}" for i in range(1, 9))
CE_LINE_RE = re.compile(
    r"(?m)^\s*(CE-0[1-8]):\s*(PASS|FAIL)\s*\|\s*evidence:\s*(\S.{3,})$")
CE_PATH_RE = re.compile(r"((?<![\w./-])[\w./-]+\.(?:rs|c|h)):([A-Za-z_][A-Za-z0-9_]*)")
# 正典 `[symbol](path)`：可见文本是符号名，链接目标是路径；与旧形态统一成 (path, symbol)。
CE_LINK_RE = re.compile(r"\[([A-Za-z_][A-Za-z0-9_:]*)\]\((?<![\w./-])([\w./-]+\.(?:rs|c|h))\)")


def ce_path_refs(text: str):
    for m in CE_PATH_RE.finditer(text):
        yield m.group(1), m.group(2)
    for m in CE_LINK_RE.finditer(text):
        yield m.group(2), m.group(1)
CE_CMD_PREFIXES = ("python3 ", "bash ", "cargo ", "rg ", "git ", "./")
CE_CMD_RE = re.compile(
    r"(code-excellence-check\.py|cargo\s+(?:test|clippy))")
SEAM_CATS = ("跨章重复定义", "术语漂移", "章间过渡", "指针落空", "摘要↔原文不一致")
SEAM_FINDING_RE = re.compile(
    r"(?m)^\s*(?:" + "|".join(SEAM_CATS) + r")\s*\|\s*"
    r"(?:Ch\d+\.\d+|§\d+\.\d+)\s*\|\s*(?:Ch\d+\.\d+|§\d+\.\d+)\s*\|\s*(\S.{5,})$")
SEAM_JUST_RE = re.compile(r"(?m)^\s*SEAM-JUSTIFICATION\s*[:：]\s*(.+)$")
SEAM_TEMPLATE_RE = re.compile(r"无需改动|衔接自然|结构合理|未发现问题|整体一致|没有问题")
# author-read 读者记录的空洞模板句：整条 note 只由这些短语构成即拒（配合 ≥30 字符下限）。
AUTHOR_NOTE_EMPTY_RE = re.compile(
    r"^(?:已读|已阅|看过了?|没问题|无问题|OK|Ok|ok|LGTM|lgtm|通过|确认|收到)[\s!！.。、,，]*$")
# finding 关闭/降级的空洞证据：整条 evidence 只由这些短语构成即拒。
FINDING_CLOSE_EMPTY_RE = re.compile(
    r"^(?:已修复|已解决|已处理|已关闭|无问题|没问题|fixed|done|ok|通过|确认)[\s!！.。、,，]*$")
# 关闭证据的正向判据（loop3 冷读 P1-6：20 个句号/「已修复，已验证。」式空话
# 能过长度门）——须含可复核形态之一：path:symbol、Gate 命令、节号坐标、
# sha/对象名、decision/finding 引用。
FINDING_CLOSE_EVIDENCE_RE = re.compile(
    r"(?:(?<![\w./-])[\w./-]+\.(?:rs|c|h|md|py|sh|json|csv)\s*[:：]\s*(?:\d+|[A-Za-z_])"
    r"|(?:python3|bash|cargo|rg|git|docker|make)\s+\S"
    r"|(?:Ch\d+\.\d+|§\d+\.\d+)"
    r"|[0-9a-f]{8,64}"
    r"|\b[A-Z]{1,3}-\d{1,4}\b)")
SEAM_DETAIL_RE = re.compile(r"术语|指针|摘要|引用|锚点|节序|重复|矛盾|漂移|代码")
SEAM_ANCHOR_RE = re.compile(
    r"\[[A-Za-z_][A-Za-z0-9_:]*\]\((?<![\w./-])[\w./-]+\.(?:rs|c|h)\)"
    r"|(?<![\w./-])[\w./-]+\.(?:rs|c|h):[A-Za-z_][A-Za-z0-9_]*|`[^`]+`")


# F1-A：自测豁免只在 self_test() 进程内由本模块显式设置，绝不读环境变量。
# 任何 CLI 调用者（即使带 WORKFLOW_SELF_TEST=1）都无法打开它。
_AUTH_SELFTEST = False
_SELFTEST = False
# 自测注入：session: 证据的存在性校验所查的会话库路径。生产路径恒查真实
# 会话库；本开关只在本进程的 self_test() 里赋值，CLI 无法传入。
_SESSION_DB_OVERRIDE: Path | None = None
# 自测注入：receipt 反查所用的运行时库路径（生产 = ZCODE_SESSION_DB，opencode 兜底）。
# （loop-C P0-1：原名 _RECEIPT_DB_OVERRIDE 只在 self_test 赋值、生产 NameError——
#   统一为本名并在模块级声明。）
_RUNTIME_DB_OVERRIDE: Path | None = None
_RECEIPT_DB_OVERRIDE: Path | None = None
# session: 证据的真值来源（与 tools/harness-transcript.py 同一先例）。
ZCODE_SESSION_DB = Path.home() / ".zcode" / "cli" / "db" / "db.sqlite"


# A4：作者亲签不再追求密码学认证。AI 与作者同权限，本机文件/字符串校验
# 无法区分「作者打字」与「AI 打字」——那些是安全剧场，已删除。
# 两种事件类型必须可区分：
#   delegated-by-me-agent —— 默认，夜间无人值守，无需签名，诚实标注；
#   ratified-by-author —— 需作者本人动作，best-effort 证据，事后可审计。
AUTHOR_EVIDENCE_SESSION = "session:"


def author_sign_ok(sign: str) -> bool:
    """降级为「打字确认」：只防手滑，不构成授权证明。
    生产路径恒 False（self_test 进程内可置 _AUTH_SELFTEST）。"""
    return bool(sign.strip()) and _AUTH_SELFTEST


def _session_message_ok(mid: str, digest: str = "") -> tuple[bool, str]:
    """session: 证据的核验：引用必须是会话库里真实存在的「用户消息」，
    且（给出 digest 时）消息正文必须包含本次操作摘要串——把签名绑到操作上，
    堵「任意旧用户消息 ID 给任意 doc/unit 自签」（loop3 交叉评审 D-01）。

    不宣称证明「作者打字」（AI 与作者同机同权限，区分打字者是安全剧场）；
    只保证引用不是编造的、且指向对本次操作的确认。伪造引用/挪用旧消息属于
    伪造证据，性质更重且会被本校验当场拦住。
    """
    db_path = _SESSION_DB_OVERRIDE or ZCODE_SESSION_DB
    if not db_path.is_file():
        return False, f"会话库不存在：{db_path}（session: 证据无法核验，fail-closed）"
    try:
        import sqlite3
        con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        try:
            row = con.execute("SELECT data FROM message WHERE id = ?", (mid,)).fetchone()
        finally:
            con.close()
    except Exception as exc:  # noqa: BLE001 — 库损坏/锁死都按证据不可核验处理
        return False, f"会话库查询失败：{exc}"
    if not row:
        return False, f"会话库无此消息：{mid[:24]}…（引用必须指向真实用户消息）"
    try:
        role = str(json.loads(row[0]).get("role", ""))
    except Exception:  # noqa: BLE001 — data 非 JSON 视为不可核验
        role = ""
    if role != "user":
        return False, f"引用消息 role={role or '?'}≠user（作者确认须是用户消息）"
    if digest:
        try:
            con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
            try:
                parts = con.execute(
                    "SELECT p.data FROM part p JOIN message m ON p.message_id = m.id "
                    "WHERE m.id = ?", (mid,)).fetchall()
            finally:
                con.close()
        except Exception as exc:  # noqa: BLE001
            return False, f"会话库正文查询失败：{exc}"
        texts = []
        for (pdata,) in parts:
            try:
                d = json.loads(pdata)
                if d.get("type") == "text" and d.get("text"):
                    texts.append(str(d["text"]))
            except Exception:
                continue
        body = "\n".join(texts)
        if digest not in body:
            return False, ("消息正文不含本次操作摘要（digest）——作者确认须引用"
                           f"待签摘要串：{digest[:60]}…；泛泛的旧消息不能绑定本次操作")
    return True, (f"作者会话确认引用 {mid[:24]}…（存在性与操作摘要已核验，"
                  "事后可审计）")


OPENCODE_SESSION_DB = Path.home() / ".local/share/opencode/opencode.db"


def runtime_session_record(session_id: str) -> dict | None:
    """裁决 ②A：从运行时库反查 subagent 会话的真实用量记录。

    双源：zcode turn_usage（Task 子代理记为 sess_subagent_agent_*）与
    opencode session_v2。返回 {session_id, tokens_in, tokens_out, started_at}；
    查无返回 None。 receipt 不可伪造——没有真实派发就没有这条记录。
    """
    import sqlite3
    sid = str(session_id or "").strip()
    if not sid:
        return None
    cands = [sid]
    if sid.startswith("agent_"):
        cands += [f"sess_subagent_{sid}", f"sess_subagent_agent_{sid[len('agent_'):]}"]
    seen: set[str] = set()
    cands = [c for c in cands if not (c in seen or seen.add(c))]
    zdb = _RECEIPT_DB_OVERRIDE or ZCODE_SESSION_DB

    def _query_zcode(path: Path):
        # v2 HY4-P0：SUM 聚合对无匹配行返回 (None,None,None) 而非 None——
        # 不归一会让 opencode 兜底永远死代码（真实 opencode 子代理的 receipt
        # 拿不到 verified，生产阻断）。无匹配/全空必须返回 None。
        if not path.is_file():
            return None
        con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        try:
            # agent_<uuid> 在 ZCode 里落为 sess_subagent_agent_<uuid>，
            # 必须按 cands 逐个查；只查原 sid 会让真实子代理永远拿不到 receipt。
            for c in cands:
                row = con.execute(
                    "SELECT SUM(input_tokens), SUM(output_tokens), MIN(started_at) "
                    "FROM turn_usage WHERE session_id = ?", (c,)).fetchone()
                if row is not None and row[0] is not None:
                    return row
            return None
        except Exception:
            return None
        finally:
            con.close()

    def _query_opencode(path: Path):
        if not path.is_file():
            return None
        con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        try:
            for c in cands:
                row = con.execute(
                    "SELECT tokens_input, tokens_output, time_created FROM session_v2 "
                    "WHERE id = ?", (c,)).fetchone()
                if row:
                    return row
            return None
        except Exception:
            return None
        finally:
            con.close()

    row = _query_zcode(zdb)
    source = "zcode"
    if row is None:
        row = _query_opencode(OPENCODE_SESSION_DB)
        source = "opencode"
    if row is None:
        return None
    tin, tout, started = row
    started_s = (started / 1000) if isinstance(started, int) and started > 10**12 else started
    return {"session_id": sid, "tokens_in": int(tin or 0),
            "tokens_out": int(tout or 0), "started_at": started_s, "source": source}


def runtime_receipt_ok(session_id: str, plan_mtime: float) -> tuple[bool, str]:
    """裁决 ②A：receipt 反查——session 真实存在、真消耗 token、时间窗在 plan 之后。
    任一不成立即 False（evidence 上限 weak，语义步 complete 不认）。"""
    rec = runtime_session_record(session_id)
    if rec is None:
        return False, f"运行时库查无该 session（{session_id[:24]}…）——没有真实派发就没有这条记录"
    if rec["tokens_in"] + rec["tokens_out"] <= 0:
        return False, "session 零 token（未真实执行）"
    if rec["started_at"] and plan_mtime and rec["started_at"] < plan_mtime - 5:
        return False, "session 时间早于 dispatch-plan（先写报告后补派发）"
    return True, (f"session {rec['session_id'][:28]}… tokens={rec['tokens_in']}/"
                  f"{rec['tokens_out']}（{rec['source']}）")


def _receipt_event_verified(e: dict) -> tuple[bool, str]:
    """回验一条登记事件：notes 里的 session= 必须能在运行时库反查到真实记录
    （v2 四家评审一致 P0：只匹配 evidence=verified 字符串 = 手写 7 行 CSV 即绕，
    登记门与消费门判据分裂）。返回 (ok, 原因)。"""
    notes = e.get("notes") or ""
    if "evidence=verified" not in notes:
        return False, "非 verified"
    m = re.search(r";session=([^;]+)", notes)
    if not m:
        return False, "verified 但无 session 引用"
    rec = runtime_session_record(m.group(1))
    if rec is None:
        return False, "session 运行时反查失败（登记后库记录消失/伪造）"
    if rec["tokens_in"] + rec["tokens_out"] <= 0:
        return False, "session 零 token"
    return True, ""


def receipt_errors(db: Path, doc_id: str, step: int,
                   artifact: Path | None = None) -> list[str]:
    """裁决 ②A：语义步 complete 只认 verified receipt——每个审查角色与 me 的
    登记事件必须绑定运行时记录，且 complete 时**回验**（重查运行时库），
    不信任 CSV 字符串（v2 交叉评审 P0：手写 CSV 行即可满足旧判据）。
    报告沿用已删除：step6 每个角色都必须在本步重新派发并取得 verified receipt。"""
    errs: list[str] = []
    events = table_rows(db, "review_event")
    for role in list(roles_for_step(step)) + ["me-agent"]:
        evs = [e for e in events
               if e.get("review_type") == "dispatch-result"
               and e.get("doc_id") == doc_id and str(e.get("seq")) == str(step)
               and e.get("reviewer") == role and e.get("status") == "completed-pass"]
        if not any(_receipt_event_verified(e)[0] for e in evs):
            if not evs:
                errs.append(f"{role} 缺 dispatch-result 事件")
            else:
                errs.append(f"{role} 缺 verified receipt（登记时须 --session-id 绑定"
                            "运行时记录，且 complete 回验通过）")
    return errs


def verified_step_count(db: Path, doc_id: str = "") -> tuple[int, int, int]:
    """X 完成度口径：语义步里「全部角色+me 的登记事件回验 verified」的数量。
    返回 (verified, legacy_frozen, 总语义步)——对外完成度只用 verified。
    doc_id 给定时只统计该篇（status --doc 的口径；v2 HungerG：全局 0/144
    混进单篇显示是口径失真）。回验判据与 receipt_errors 一致（不信任字符串）。"""
    rows = [r for r in table_rows(db, "doc_step")
            if not doc_id or r.get("doc_id") == doc_id]
    events = table_rows(db, "review_event")
    verified = 0
    for r in rows:
        try:
            step = int(r.get("step", 0))
        except ValueError:
            continue
        if step not in REPORT_STEPS or r.get("status") not in ("completed-waived",):
            continue
        rid = r.get("doc_id", "")
        ok = True
        for role in list(roles_for_step(step)) + ["me-agent"]:
            evs = [e for e in events
                   if e.get("review_type") == "dispatch-result"
                   and e.get("doc_id") == rid and str(e.get("seq")) == str(step)
                   and e.get("reviewer") == role and e.get("status") == "completed-pass"]
            if not any(_receipt_event_verified(e)[0] for e in evs):
                ok = False
                break
        if ok:
            verified += 1
    legacy = sum(1 for r in rows if r.get("status") == "legacy-frozen")
    return verified, legacy, sum(1 for r in rows if safe_int(r.get("step", 0)) in REPORT_STEPS)


def author_evidence_ok(evidence: str, doc_id: str = "", unit: str = "",
                       digest: str = "") -> tuple[bool, str]:
    """A4：ratified-by-author 只接受一种证据。
      session:<message-id> —— 会话库中作者明确确认的用户消息：存在性核验
      fail-closed（查无此消息即拒），且消息正文必须包含本次操作摘要串，
      把签名绑到具体操作上（loop3 交叉评审 D-01）。
    裁定 ③（2026-11-28）：gpg: 分支删除——A4 之下同账号即同钥权限，
    密码学签名区分不出「作者签」与「AI 签」（deepseek-D-10 实测三分钟造钥），
    「looks strong, is weak」比如实标注弱更危险。亲签唯一形态 = session:。
    信任根 = 运行时留存记录（②A receipt），不是密码学身份。
    证据不足 → 只能记 delegated，不允许冒充作者亲签。
    """
    ev = str(evidence or "").strip()
    if not ev:
        return False, "缺作者证据"
    if ev.startswith(AUTHOR_EVIDENCE_SESSION):
        mid = ev[len(AUTHOR_EVIDENCE_SESSION):].strip()
        if not mid:
            return False, "session 证据缺消息 ID"
        return _session_message_ok(mid, digest)
    return False, "证据类型须为 session:<message-id>（作者会话确认引用）"


def artifact_symbol(artifact: Path | None) -> tuple[str, str] | None:
    """从本步产物中找第一个真实存在的 path:symbol（仓库内、符号在正文中）。"""
    if artifact is None or not artifact.is_file():
        return None
    ap = artifact.resolve()
    if ROOT not in ap.parents and ap != ROOT and not _SELFTEST:
        return None
    ablob = artifact.read_text(encoding="utf-8", errors="replace")
    for raw, _sym in ce_path_refs(ablob):
        p = (Path(raw) if Path(raw).is_absolute() else ROOT / raw).resolve()
        if ROOT not in p.parents or not p.is_file():
            continue
        body = p.read_text(encoding="utf-8", errors="replace")
        body = re.sub(r"```.*?```", "", body, flags=re.S)
        body = re.sub(r"/\*.*?\*/", "", body, flags=re.S)
        body = re.sub(r"//[^\n]*", "", body)
        if re.search(rf"\b{re.escape(_sym)}\b", body):
            return raw, _sym
    return None


def proxy_ok(proxy: str, blob: str, db: Path, doc_id: str, step: int,
             artifact: Path | None = None,
             evidence_paths: list[Path] | None = None,
             report_dir: Path | None = None) -> bool:
    """证据必须命中本轮台账/代码引用，而不是任意构造的 ID 或自建文件。"""
    if proxy == "path_symbol":
        refs = {r.get("code_path", "") for r in table_rows(db, "doc_code_ref")
                if r.get("doc_id") == doc_id and r.get("step") == str(step)}
        # 本步产物里真实出现的 path:symbol 也算新信息（无需先手动 link-code）。
        # 约束：产物必须在仓库内；路径在仓库内；符号真在文件正文里。
        if artifact_symbol(artifact) is not None:
            return True
        for raw, _sym in ce_path_refs(blob):
            if raw in refs:
                return True
            p = Path(raw) if Path(raw).is_absolute() else ROOT / raw
            if str(p) in refs or str(p.resolve()) in refs:
                return True
        return False
    if proxy == "root_cause":
        ids = set(re.findall(
            r"(?:FINDING|ROOT-CAUSE|根因)\s*[:：]\s*([A-Z][A-Z0-9-]{2,})", blob))
        known = {r.get("finding_id", "") for r in table_rows(db, "finding")
                 if r.get("doc_id") == doc_id and r.get("step") == str(step)
                 and r.get("status") != "historical"}
        return bool(ids & known)
    if proxy == "overturned_decision":
        ids = set(re.findall(r"\bD-\d{3,}\b", blob))
        known = {r.get("decision_id", "") for r in table_rows(db, "decision")}
        return bool(ids & known)
    # 正向质量代理量（Step 5/6）：证据必须落到**本篇 doc_id 登记过**的真实文件，
    # 或结构完整的 design-review 报告；不接受自报文本或别的篇的文件冒充。
    def repo_file(raw: str) -> Path | None:
        p = Path(raw)
        if not p.is_absolute():
            p = ROOT / p
        try:
            rp = p.resolve()
        except OSError:
            return None
        if not str(rp).startswith(str(ROOT) + "/") or not rp.is_file():
            return None
        return rp

    scoped = {repo_file(str(r.get("code_path", ""))) for r in table_rows(db, "doc_code_ref")
              if r.get("doc_id") == doc_id}
    scoped.discard(None)
    if artifact is not None:
        a = repo_file(str(artifact))
        if a is not None:
            scoped.add(a)

    def cited_files() -> list[Path]:
        out: list[Path] = []
        for raw, _sym in ce_path_refs(blob):
            rp = repo_file(raw)
            if rp is not None and rp in scoped:
                out.append(rp)
        return out

    if proxy == "contract_delta":
        tags = ("@semantic:", "@c-anchor:", "@owner:", "@failure:", "@test:")
        for p in cited_files():
            text = p.read_text(encoding="utf-8", errors="replace")
            if all(t in text for t in tags):
                return True
        return False
    if proxy == "test_delta":
        m = re.search(r"TEST-DELTA:\s*(\d+)", blob)
        if not m or int(m.group(1)) <= 0:
            return False
        # 自报数字必须与棘轮实测的 test_fns 增量一致，不接受任意文本。
        cmd = [sys.executable, str(ROOT / "tools" / "code-quality-ratchet.py"),
               "--delta", "--doc-id", doc_id, "--db", str(db), "--json"]
        if step in (5, 6) and artifact is not None:
            cmd += ["--source", "freeze", "--freeze", str(artifact)]
        res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        if res.returncode != 0:
            return False
        try:
            real = json.loads(res.stdout)["delta"]["test_fns"]
        except Exception:
            return False
        return int(m.group(1)) == real
    if proxy == "subtraction_adopted":
        # 证据必须是本步 reports 目录里真实的 design-review.md，不接受任意自报文本。
        if report_dir is None or not any(
                p.name == "design-review.md" and report_dir in p.resolve().parents
                for p in (evidence_paths or [])):
            return False
        # 报告必须绑定到本步冻结产物：step 6 用 brief 规定的 CODE-SHA256（= aggregate_sha）。
        if step in (5, 6) and artifact is not None and artifact.is_file():
            try:
                agg = str(json.loads(artifact.read_text(encoding="utf-8")).get("aggregate_sha", ""))
            except Exception:
                agg = ""
            if not agg or not re.search(r"^CODE-SHA256:\s*" + re.escape(agg) + r"\s*$", blob, re.M):
                return False
        else:
            m = re.search(r"INPUT-SHA256:\s*([0-9a-f]{64})", blob)
            if not m or artifact is None or not artifact.is_file():
                return False
            if hashlib.sha256(artifact.read_bytes()).hexdigest() != m.group(1):
                return False
        return bool(re.search(r"^DOC:\s*\S+", blob, re.M)
                    and re.search(r"^DESIGN-VERDICT:\s*(SOUND|UNSOUND)", blob, re.M)
                    and re.search(r"^##\s+SUBTRACTION-TABLE\b", blob, re.M)
                    and re.search(r"^\|[^|\n]+\|.*采纳", blob, re.M))
    return False


def ledger_counts(db: Path, doc_id: str, step: int) -> tuple[int, int, int]:
    nf = sum(1 for r in table_rows(db, "finding")
             if r.get("doc_id") == doc_id and safe_int(r.get("step")) == step)
    nr = sum(1 for r in table_rows(db, "doc_code_ref")
             if r.get("doc_id") == doc_id and safe_int(r.get("step")) == step)
    nd = sum(1 for r in table_rows(db, "decision") if doc_id in str(r.get("scope", "")))
    return nf, nr, nd


def finding_resolved(f: dict) -> bool:
    """简化状态机唯一出口：closed（已修）或 author-deferred（作者亲签豁免）。

    旧账的 rejected/historical/deferred-approved 一律不算解决；delegated 前缀的
    author-deferred 也不算——只有当前作者亲签的豁免才有资格放行。
    """
    st = str(f.get("status", "") or "")
    ev = str(f.get("evidence", "") or "")
    if st == "closed":
        return True
    if st == "author-deferred" and not ev.startswith("[delegated-by-me-agent]"):
        return True
    return False


def q(path: Path | str) -> str:
    return str(path).replace("'", "''")


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def chapter_slice_shas(artifact: Path | None, step: int) -> set[str]:
    """章级步骤的可接受 INPUT-SHA256：各章切片 sha + 合并切片 sha。"""
    if artifact is None or not artifact.is_file() or step not in STEP_CHAPTERS:
        return set()
    out: set[str] = set()
    combined = b""
    for ch in STEP_CHAPTERS[step]:
        res = subprocess.run([sys.executable, str(SLICE_TOOL), str(artifact),
                              "--chapter", str(ch), "--stdout"],
                             cwd=ROOT, capture_output=True)
        if res.returncode != 0:
            continue
        out.add(hashlib.sha256(res.stdout).hexdigest())
        combined += res.stdout
    if combined:
        out.add(hashlib.sha256(combined).hexdigest())
    return out


def table_rows(db: Path, table: str) -> list[dict[str, str]]:
    p = db / f"{table}.csv"
    if not p.is_file():
        return []
    con = duckdb.connect()
    cur = con.execute(f"SELECT * FROM read_csv('{q(p)}', all_varchar=true, header=true)")
    cols = [d[0] for d in cur.description]
    rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    con.close()
    return rows


# F1-B：内部写账本改为进程内调用 workflow-ledger 的 apply_*，
# 不再通过 env 变量跨越 CLI（env 可被任何调用者设置，不是安全边界）。
_LEDGER_MOD = None


def _ledger_module():
    global _LEDGER_MOD
    if _LEDGER_MOD is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location("_wf_ledger", LEDGER)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _LEDGER_MOD = mod
    return _LEDGER_MOD


def ledger_update(db: Path, table: str, where: dict, sets: dict) -> int:
    """经 workflow-run 推进账本状态（内部通道，先跑门后调用）。"""
    rc, msg = _ledger_module().apply_update(db, table, where, sets, internal=True)
    if rc:
        print(f"ledger: {msg}", file=sys.stderr)
    return rc


def ledger_append(db: Path, table: str, row: dict) -> int:
    rc, msg = _ledger_module().apply_append(db, table, row, internal=True)
    if rc:
        print(f"ledger: {msg}", file=sys.stderr)
    return rc


def ledger_check(db: Path) -> int:
    res = subprocess.run([sys.executable, str(LEDGER), "--db", str(db), "check"],
                         cwd=ROOT, capture_output=True, text=True)
    if res.returncode != 0 and res.stderr.strip():
        print(res.stderr.strip(), file=sys.stderr)
    return res.returncode


def affected(db: Path, code_path: str | None, doc: str | None, step: int | None) -> dict:
    cmd = [sys.executable, str(LEDGER), "--db", str(db), "affected"]
    if code_path:
        cmd += ["--code-path", code_path]
    else:
        cmd += ["--doc", str(doc), "--step", str(step)]
    out = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if out.returncode != 0:
        sys.exit(f"workflow-run: affected 失败：{out.stderr.strip()}")
    return json.loads(out.stdout)


def safe_int(v, default: int = 0) -> int:
    try:
        return int(v)
    except (TypeError, ValueError):
        return default


def doc_identity(args, db: Path | None = None) -> tuple[str, str, str]:
    p = Path(args.doc)
    stage = args.stage or (p.parent.name if p.parent.name not in ("", ".") else "")
    doc = args.doc_name or p.stem
    doc_id = f"{stage}/{doc}" if stage else doc
    if db is not None and not stage:
        cand = {r["doc_id"] for r in table_rows(db, "doc_step") if r.get("doc") == doc}
        if len(cand) == 1:
            doc_id = cand.pop()
            stage = doc_id.split("/", 1)[0] if "/" in doc_id else ""
    return stage, doc, doc_id


def row_for(rows: list[dict], doc_id: str, step: int) -> dict | None:
    for r in rows:
        if r.get("doc_id") == doc_id and safe_int(r.get("step")) == step:
            return r
    return None


def upstream_steps(db: Path, doc_id: str, step: int) -> set[int]:
    out: set[int] = set()
    for r in table_rows(db, "step_dep"):
        if r.get("doc_id") in (doc_id, "*") and safe_int(r.get("downstream_step")) == step:
            out.add(safe_int(r["upstream_step"]))
    return out


def run_dir(args, doc_id: str, step: int) -> Path:
    return Path(args.runs) / doc_id.replace("/", "__") / f"step-{step:02d}"


def checklist_path(args, doc_id: str, step: int) -> Path:
    return run_dir(args, doc_id, step) / "checklist.md"


def step_artifact_path(doc_id: str, step: int) -> Path | None:
    """本步约定产物路径。step5/6 是 freeze-code 产物，返回 None（由 C1 管）。"""
    if step == 1:
        return ROOT / "rewrite-notes" / "meta" / "scope" / f"{doc_id}.md"
    if step == 2:
        return ROOT / "rewrite-notes" / "meta" / "fact" / f"{doc_id}.md"
    suffix = {3: "ch12", 7: "ch34", 9: "ch5", 11: "ch6"}.get(step)
    if suffix:
        stage, base = doc_id.split("/", 1)
        return (ROOT / "rewrite-notes" / "meta" / "outline" / stage /
                f"{base}-{suffix}.md")
    if step in (5, 6):
        return None
    return ROOT / "rewrite-notes" / f"{doc_id}.md"


def review_event(db: Path, doc_id: str, step: int, kind: str, status: str,
                 report_path: str = "", report_sha: str = "", doc_sha: str = "") -> None:
    ts = now()
    row = {
        "review_id": f"STEP-{doc_id}-{step:02d}-{kind}-{ts}".replace("/", "_"),
        "doc_id": doc_id, "edition": "workflow-v4", "round": str(step),
        "review_type": f"step-{kind}", "unit_ids": "", "reviewer": "workflow-run",
        "target_commit": "", "doc_sha": doc_sha, "report_path": report_path,
        "report_sha": report_sha, "status": status, "seq": str(step), "unit_sha": "",
    }
    ledger_append(db, "review_event", row)


_UNSAFE_EVIDENCE = re.compile(
    r"(python3?\s+-c\b|bash\s+-c\b|;\s*true\b|\|\|\s*true\b|&&\s*true\b|"
    r"`|\$\(|\$\?|;\s*exit\s+0\b|(?:^|\s):(?:\s|$)|"
    r"(?:^|\s)(?:--help|-h|--version|--dry-run)(?:\s|$))")


def unsafe_evidence_command(cmd: str) -> bool:
    """F2-C：证据命令不得含惰性/吞错构造（python -c、`; true`、`|| true` 等）。

    loop3 交叉评审 M-03：`bash -c '<gate token>' 其余参数` 与 `:` 空转能让
    Gate token 只当参数而命令不执行、exit=0——bash -c 包装与孤立冒号一并
    入黑名单；证据必须是直接命令调用。"""
    return bool(_UNSAFE_EVIDENCE.search(cmd))


def run_evidence_logged(evidences: list[str], cwd: Path, log_path: Path,
                        timeout: int = 120, stub: bool = False) -> list[str]:
    """B3：执行 checklist 证据命令，并把**执行记录**落盘。

    背景：168 步里 158 份 checklist 的全部条目共用同一条证据字符串，
    都是正则批量填的「结论：门已跑通 | 证据：<命令>」，从未真正执行。
    只靠 returncode 不够——它不留可审记录，事后无法区分「跑过」与「填了命令」。

    每条记录含：command / cwd / exit / stdout_sha256 / stdout_bytes /
    started_at / finished_at / stubbed。
    """
    errs: list[str] = []
    cmds = [e for e in evidences
            if e.startswith(("python3 ", "bash ", "cargo ", "rg ", "git ", "./"))]
    if not cmds:
        return ["--replay 要求至少一条以 python3/bash/cargo/rg/git/./ 开头的证据命令"]
    records: list[dict] = []
    for c in cmds:
        if "#" in c or "--self-test" in c or unsafe_evidence_command(c):
            errs.append(f"证据命令含注释/--self-test/惰性吞错构造，拒绝重放：{c[:80]}")
            continue
        run_cwd = cwd / "os" if c.startswith("cargo ") and (cwd / "os").is_dir() else cwd
        started = now()
        if stub:
            records.append({"command": c, "cwd": str(run_cwd), "exit": 0,
                            "stdout_sha256": "", "stdout_bytes": 0,
                            "started_at": started, "finished_at": now(),
                            "stubbed": True})
            continue
        try:
            res = subprocess.run(["bash", "-c", c], cwd=run_cwd, capture_output=True,
                                 text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            errs.append(f"证据命令超时（{timeout}s）：{c[:80]}")
            records.append({"command": c, "cwd": str(run_cwd), "exit": -1,
                            "stdout_sha256": "", "stdout_bytes": 0,
                            "started_at": started, "finished_at": now(),
                            "stubbed": False, "timeout": True})
            continue
        records.append({"command": c, "cwd": str(run_cwd), "exit": res.returncode,
                        "stdout_sha256": hashlib.sha256(res.stdout.encode()).hexdigest(),
                        "stdout_bytes": len(res.stdout.encode()),
                        "started_at": started, "finished_at": now(),
                        "stubbed": False})
        if res.returncode != 0:
            errs.append(f"证据命令 exit={res.returncode}：{c[:80]}")
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(json.dumps({"cwd": str(cwd), "records": records},
                                   ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
    return errs


def evidence_log_errors(checklist: Path, log_path: Path) -> list[str]:
    """B3：checklist 的每条命令类证据都必须在执行记录里出现且 exit=0。

    这直接拒绝「正则批量填证据」：命令字符串在 checklist 里有，
    执行记录里却没有对应条目。
    """
    if not log_path.is_file():
        return [f"B3：缺执行记录 {log_path}（证据必须经工具真实执行）"]
    try:
        log = json.loads(log_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return [f"B3：执行记录非法 JSON：{log_path}"]
    ok = {str(r.get("command", "")) for r in (log.get("records") or [])
          if r.get("exit") == 0}
    errs: list[str] = []
    for ln in checklist.read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if not s.startswith("- ["):
            continue
        m = re.search(r"证据[:：]\s*([^|]+)", s)
        if not m:
            continue
        cmd = m.group(1).strip()
        if not cmd.startswith(("python3 ", "bash ", "cargo ", "rg ", "git ", "./")):
            continue   # 非命令类证据（如“见 design-review”）交给 check_reports
        if cmd not in ok:
            errs.append(f"B3：checklist 证据无成功执行记录：{cmd[:70]}")
    return errs


def validate_checklist(path: Path) -> tuple[list[str], list[str]]:
    if not path.is_file():
        return [f"缺 checklist：{path}"], []
    items = [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines()
             if ln.strip().startswith("- [")]
    if not items:
        return [f"{path} 没有 checklist 项"], []
    errs: list[str] = []
    evidences: list[str] = []
    for line in items:
        parts = [x.strip() for x in line.split("|")]
        fields: dict[str, str] = {}
        for part in parts[1:]:
            for name in ("结论", "证据", "位置"):
                if part.startswith(name + "：") or part.startswith(name + ":"):
                    sep = "：" if "：" in part else ":"
                    fields[name] = part.split(sep, 1)[1].strip()
        missing = [n for n in ("结论", "证据", "位置") if not fields.get(n)]
        if missing:
            errs.append(f"{line[:24]}… 缺 {'/'.join(missing)}")
        elif fields["证据"]:
            evidences.append(fields["证据"])
    return errs, evidences


def replay_evidence(evidences: list[str], cwd: Path, timeout: int = 120,
                    stub: bool = False) -> list[str]:
    """重放 checklist 证据命令。stub=True 仅供 self-test 注入（不执行）。

    stub 只跳过「执行」，仍保留注释/--self-test 的静态拒绝，避免自测掩盖真实规则。
    """
    errs: list[str] = []
    cmds = [e for e in evidences if e.startswith(("python3 ", "bash ", "cargo ", "rg ", "git ", "./"))]
    if not cmds:
        return ["--replay 要求至少一条以 python3/bash/cargo/rg/git/./ 开头的证据命令"]
    for c in cmds:
        if "#" in c or "--self-test" in c or unsafe_evidence_command(c):
            errs.append(f"证据命令含注释/--self-test/空转参数/惰性构造，拒绝重放：{c[:80]}")
            continue
        if stub:
            continue
        run_cwd = cwd / "os" if c.startswith("cargo ") and (cwd / "os").is_dir() else cwd
        res = subprocess.run(["bash", "-c", c], cwd=run_cwd, capture_output=True, text=True,
                             timeout=timeout)
        if res.returncode != 0:
            errs.append(f"证据命令 exit={res.returncode}：{c[:80]}")
    return errs


def rerun_has_fresh_gate_evidence(args, db: Path, doc_id: str, step: int) -> bool:
    """C1（轨迹 D01 §七 / D02 §六 / D03 §五，出现 6 次）：重跑已收敛的步骤时，
    本轮重新真跑过的机械门（evidence-log 中 finished_at >= 本轮 started 且 exit=0）
    本身就是可复核的新信息——v4.1 重新验收是新结论。原先只认「新增 finding/ref/
    decision」或「派发证据+closed finding」，非语义步没有派发，逼主对话手工补一条
    装饰性 closed finding 才能过门，既费轮次又诱发造假动机。这里把真门重跑计入。"""
    row = row_for(table_rows(db, "doc_step"), doc_id, step)
    started = ""
    if row:
        sm = re.search(r"started\s+([\dT:+\-]+)", str(row.get("notes", "")))
        started = sm.group(1) if sm else ""
    if not started:
        return False
    log = run_dir(args, doc_id, step) / "evidence-log.json"
    if not log.is_file():
        return False
    try:
        recs = json.loads(log.read_text(encoding="utf-8")).get("records", [])
    except Exception:
        return False
    return any(str(r.get("finished_at", "")) >= started and int(r.get("exit", 1)) == 0
               for r in recs)


def check_required_evidence(step: int, evidences: list[str],
                            artifact: Path | None = None) -> list[str]:
    """checklist 证据必须覆盖本步 Gate 命令，且命令指向当前产物。"""
    errs: list[str] = []
    bad = [e for e in evidences
           if "#" in e or "--self-test" in e or unsafe_evidence_command(e)]
    if bad:
        errs.append("证据命令不得含 `#` 注释、`--self-test`、`--help/--version/"
                    "--dry-run` 空转参数或惰性构造：" + "；".join(bad[:3]))
    toks: list[list[str]] = []
    for e in evidences:
        try:
            parts = shlex.split(e)
        except ValueError:
            continue
        toks.append(parts)
    for spec in REQUIRED_EVIDENCE.get(step, ()):
        if not any(all(any(p == t or p.endswith("/" + t) for p in parts) for t in spec)
                   for parts in toks):
            errs.append("checklist 证据缺本步 Gate 命令：" + " ".join(spec))
    if artifact is not None and step != 5:
        if not any(str(artifact) in e or artifact.name in e for e in evidences):
            errs.append(f"证据命令未指向当前产物：{artifact}")
    return errs


def unsafe_must_rx(rx: str) -> str:
    r"""C-2 遗产：must-items 的 check 正则设防（rule-inject --check 同判据，改动两处同步）。

    must-items.tsv 与代码同写权限，但它是「A-02 死代码」事故的同一张表——
    正则列不设防就是同型缺口：
      · 恒真嫌疑：去掉 ^$.*+?\s()[]|{} 与转义后无任何字面字符（如 `.*`）；
      · 危险量词：量词紧跟量词 / 组后直接量词（`(a+)+$` 指数回溯，
        实测 45 字符输入 >300s 挂死 complete）。
    返回拒绝原因；空串 = 通过。
    """
    stripped = re.sub(r"[\^\$\.\*\+\?\\s()\[\]|{}]", "", rx)
    if not stripped:
        return "恒真正则（无任何字面字符）"
    if re.search(r"[+*{]\s*[+*{]", rx) or re.search(r"\)\s*[+*]", rx):
        return "嵌套量词（ReDoS：指数回溯）"
    return ""


def must_report_checks(scope: str) -> list[tuple[str, str]]:
    """读取 must-items.tsv 的 report 类 check（正则是唯一真源）。

    不安全正则的行**跳过并 stderr 警告**（fail-visible：静默消费恒真/危险
    正则就是 A-02 的同型缺口；入口侧由 rule-inject --check 用同判据阻断）。
    """
    if not MUST_ITEMS.is_file():
        return []
    lines = MUST_ITEMS.read_text(encoding="utf-8").splitlines()
    if not lines:
        return []
    header = lines[0].split("\t")
    out: list[tuple[str, str]] = []
    for line in lines[1:]:
        vals = line.split("\t")
        row = dict(zip(header, vals))
        if row.get("check_kind") == "report" and row.get("scope") == scope:
            bad = unsafe_must_rx(row.get("check", ""))
            if bad:
                print(f"[WARN] must-items {row.get('item_id', '')} 的 check 不安全"
                      f"（{bad}），该行未消费", file=sys.stderr)
                continue
            out.append((row.get("item_id", ""), row.get("check", "")))
    return out


def must_rows() -> list[dict[str, str]]:
    if not MUST_ITEMS.is_file():
        return []
    lines = MUST_ITEMS.read_text(encoding="utf-8").splitlines()
    if not lines:
        return []
    header = lines[0].split("\t")
    return [dict(zip(header, ln.split("\t"))) for ln in lines[1:] if ln.strip()]


def run_must_cmd_checks(step: int, artifact: Path | None,
                        stub: bool = False) -> list[str]:
    """执行 must-items.tsv 中本步的 cmd 行（{artifact} 用当前产物替换）。

    stub=True 仅供 self-test 注入（执行跳过，行选择逻辑不变）。
    """
    errs: list[str] = []
    for row in must_rows():
        if row.get("check_kind") != "cmd":
            continue
        scope = row.get("scope", "")
        if scope not in ("all", f"step{step}"):
            continue
        cmd = row.get("check", "")
        if "{artifact}" in cmd:
            if artifact is None:
                errs.append(f"{row.get('item_id')}: 缺 artifact")
                continue
            cmd = cmd.replace("{artifact}", shlex.quote(str(artifact)))
        if stub:
            continue
        res = subprocess.run(["bash", "-c", cmd], cwd=ROOT,
                             capture_output=True, text=True)
        if res.returncode != 0:
            errs.append(f"{row.get('item_id')}: exit={res.returncode} cmd={cmd[:100]}")
    return errs


def evidence_ok(text: str, allowed: set[str] | None = None) -> bool:
    """证据必须是冻结清单内的 path:symbol，或可被 replay 的 Gate 命令。"""
    ev = text.strip().strip("`")
    refs = list(ce_path_refs(ev))
    if refs:
        raw, sym = refs[0]
        p = Path(raw)
        if not p.is_absolute():
            p = ROOT / p
        if p.is_file() and re.search(rf"\b{re.escape(sym)}\b",
                                     p.read_text(encoding="utf-8", errors="replace")):
            if allowed is None or raw in allowed or str(p.resolve()) in allowed:
                return True
    if (ev.startswith(CE_CMD_PREFIXES) and "#" not in ev
            and "--self-test" not in ev and CE_CMD_RE.search(ev)):
        return True
    return False


def ce_evidence_commands(text: str) -> list[str]:
    out: list[str] = []
    for m in CE_LINE_RE.finditer(text):
        ev = m.group(3).strip().strip("`")
        # P1-A修复（轨迹 02-higher-half-kernel step6）：brief 允许「命令输出摘要」
        # 写在证据后（如 `python3 ... --strict → rows[0].CE-01=PASS`），但 replay
        # 把整行当 shell 跑，尾部中文注解致 exit=2、冻结被卡。只截取命令本体
        # （第一个 → / <- / 箭头 / 逗号空格处止），仍真跑同一条命令，门不放宽。
        ev = re.split(r"\s*(?:→|=>|<-)", ev, maxsplit=1)[0].strip()
        if (ev.startswith(CE_CMD_PREFIXES) and "#" not in ev
                and "--self-test" not in ev and CE_CMD_RE.search(ev)):
            out.append(ev)
    return out


def header_count(text: str, key: str) -> int:
    # W-R1 对抗复验：列表符 "- DISPATCH-ID:" / bold 包裹也算一次，防一真一假两条头绕过。
    return len(re.findall(
        rf"(?mi)^\s*(?:[-*+]\s+)?\**\s*{re.escape(key)}\s*\**\s*[:：]", text))


def _report_file_fresh(e: dict) -> bool:
    """登记的派发回报所指向的报告文件仍在，且内容 sha 与登记时一致。"""
    raw = str(e.get("report_path", "")).strip()
    if not raw:
        return False
    p = Path(raw)
    if not p.is_absolute():
        p = ROOT / p
    return p.is_file() and sha_file(p) == str(e.get("unit_sha", ""))


def check_reports(step: int, reports: Path, artifact: Path | None = None,
                  db: Path | None = None, doc_id: str = "",
                  require_dispatch: bool = False) -> list[str]:
    """校验本步报告集合、头、HARD=0、最小内容与 sha 绑定（防橡皮图章）。

    require_dispatch=True 时追加出处证据门：每角色须有匹配 dispatch-result 事件
    （plan_sha + report_sha 双绑定）、正文信息量下限、角色专有探针、发现句不重复。
    这吸收了旧的 REVIEWER-MODEL/ISOLATION 自报字段检查（不再是独立性依据）。
    """
    if not reports.is_dir():
        return [f"报告目录不存在：{reports}"]
    roles = roles_for_step(step)
    if step in OUTLINE_STEPS:
        sha_key = "INPUT-SHA256"
    elif step in CODE_STEPS:
        sha_key = "CODE-SHA256"
    elif step == 14:
        sha_key = "DOC-SHA256"
    else:
        sha_key = "INPUT-SHA256"
    want_sha = ""
    if step == 14 and artifact is not None and artifact.is_file():
        want_sha = sha_file(artifact)
    elif step in CODE_STEPS and artifact is not None and artifact.is_file():
        try:
            want_sha = str(json.loads(artifact.read_text(encoding="utf-8")).get("aggregate_sha", ""))
        except json.JSONDecodeError:
            want_sha = ""
    elif step in OUTLINE_STEPS and artifact is not None and artifact.is_file():
        want_sha = sha_file(artifact)
    elif step in REPORT_STEPS and artifact is not None and artifact.is_file():
        want_sha = sha_file(artifact)
    slice_shas = chapter_slice_shas(artifact, step) if step in STEP_CHAPTERS else set()
    # C6（轨迹 01-boot-shim-bootstrap §七 step5 第 3 次 complete）：dispatch-plan
    # 交给 subagent 的 `artifact_sha` 是 code-freeze.json 的文件 sha，而这里只认
    # 内部的 aggregate_sha——两者都由同一份冻结清单派生、都能唯一绑定同一代码集，
    # 但 subagent 按 plan 填就会被拒。接受两者，保持计划→派发→登记一条链自洽。
    want_sha_alt = (sha_file(artifact) if step in CODE_STEPS and artifact is not None
                    and artifact.is_file() else "")
    errs: list[str] = []
    allowed: set[str] | None = None
    if step in CODE_STEPS and artifact is not None and artifact.is_file():
        try:
            data = json.loads(artifact.read_text(encoding="utf-8"))
            allowed = set()
            for f in data.get("files", []):
                raw = str(f.get("path", ""))
                if raw:
                    allowed.add(raw)
                    allowed.add(str((ROOT / raw).resolve()) if not Path(raw).is_absolute()
                                else str(Path(raw).resolve()))
        except (json.JSONDecodeError, OSError):
            allowed = None
    for role in roles:
        p = reports / f"{role}.md"
        if not p.is_file():
            errs.append(f"缺报告：{role}.md")
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        # W-R1 #5a：身份字段重复（一真一假两条 DISPATCH-ID 曾可绕过 provenance 的 re.search）。
        uniq = ["HARD-REJECTIONS", "VERDICT", "REVIEWER-MODEL", "ISOLATION", sha_key,
                "DISPATCH-ID", "PROMPT-SHA"]
        if step == 14:
            uniq.append("SCOPE")
        if step in (5, 6):
            uniq += ["DESIGN-VERDICT", "MUST-ITEMS"]
        if step in CODE_STEPS:
            uniq += ["CODE-ACTION"]
        for key in uniq:
            if header_count(text, key) > 1:
                errs.append(f"{role}.md 头字段 {key} 重复（不接受覆盖）")
        if sha_key not in text:
            errs.append(f"{role}.md 缺 {sha_key}")
        elif want_sha and not re.search(rf"{sha_key}\s*[:：]\s*{re.escape(want_sha)}", text):
            # 代码步：plan.artifact_sha（冻结清单文件 sha）同样绑定同一代码集。
            if want_sha_alt and re.search(rf"{sha_key}\s*[:：]\s*{re.escape(want_sha_alt)}", text):
                pass
            # 章级步骤：brief 要求章切片 sha，故同时接受任一章切片/合并切片 sha。
            elif not (slice_shas and any(
                    re.search(rf"{sha_key}\s*[:：]\s*{re.escape(s)}", text)
                    for s in slice_shas)):
                errs.append(f"{role}.md {sha_key} 与当前正文/章切片 sha 不符")
        if role in ROLE_BRIGHT_RED:
            # D-06（loop3 交叉评审）：亮红是 first-class——UNSound+HARD≥1
            # 是合法格式（complete 层另有亮红阻断门），只要求行首整数。
            if not re.search(r"(?m)^HARD-REJECTIONS?\s*[:：]\s*\d+\s*$", text):
                errs.append(f"{role}.md 缺行首 HARD-REJECTIONS: <整数>")
        elif not re.search(r"(?m)^HARD-REJECTIONS?\s*[:：]\s*0\b", text):
            errs.append(f"{role}.md 缺 HARD-REJECTIONS: 0")
        if role == "reader-b":
            if not re.search(r"VERDICT\s*[:：]\s*(PASS|FAIL)", text):
                errs.append("reader-b.md VERDICT 不是 PASS|FAIL")
            if (re.search(r"VERDICT\s*[:：]\s*FAIL", text)
                    and not re.search(r"HARD-REJECTIONS?\s*[:：]\s*[1-9]", text)):
                errs.append("reader-b.md VERDICT=FAIL 但 HARD-REJECTIONS: 0（自相矛盾）")
            if (re.search(r"VERDICT\s*[:：]\s*PASS", text)
                    and re.search(r"(?m)^HARD-REJECTIONS?\s*[:：]\s*[1-9]\s*$", text)):
                errs.append("reader-b.md VERDICT=PASS 但 HARD-REJECTIONS>0（自相矛盾）")
        elif role in ("instructional-outline", "editor-outline"):
            if not re.search(r"STRUCTURE-VERDICT\s*[:：]\s*(SOUND|UNSOUND)", text):
                errs.append(f"{role}.md STRUCTURE-VERDICT 不是 SOUND|UNSOUND")
            if not re.search(r"VERDICT\s*[:：]\s*(PASS|FAIL)", text):
                errs.append(f"{role}.md VERDICT 不是 PASS|FAIL")
            if (re.search(r"STRUCTURE-VERDICT\s*[:：]\s*UNSOUND", text)
                    and not re.search(r"HARD-REJECTIONS?\s*[:：]\s*[1-9]", text)):
                errs.append(f"{role}.md STRUCTURE-VERDICT=UNSOUND 但 "
                            "HARD-REJECTIONS: 0（自相矛盾）")
            if (re.search(r"STRUCTURE-VERDICT\s*[:：]\s*SOUND", text)
                    and re.search(r"(?m)^HARD-REJECTIONS?\s*[:：]\s*[1-9]\s*$", text)):
                errs.append(f"{role}.md STRUCTURE-VERDICT=SOUND 但 "
                            "HARD-REJECTIONS>0（自相矛盾）")
        elif role == "design-review":
            if not re.search(r"DESIGN-VERDICT\s*[:：]\s*SOUND", text):
                errs.append("design-review.md DESIGN-VERDICT 不是 SOUND")
            # 作者裁决：8/8 不得是自报——必须由 8 行 CE 实体支撑
            #（CE_LINE_RE 已在下方逐条核 evidence；这里只保证计数来自实体）。
            _ce_found = len({m.group(1) for m in CE_LINE_RE.finditer(text)})
            if _ce_found != 8:
                errs.append(f"design-review.md CE 实体行只有 {_ce_found}/8"
                            "（MUST-ITEMS 8/8 不得自报）")
        elif role in ("mapping-auditor", "ch5-test-claims"):
            # 裁决 ④：映射对账员亮红（v2 D-P0：不在亮红集时 UNSOUND 落通用分支被拒）。
            # 2026-11-29：ch5-test-claims 是「失效主张」角色，必须能亮红；
            # 否则 D04 step10 三条测试有效性缺陷只能写成 HARD=0/READABLE。
            if not re.search(r"VERDICT\s*[:：]\s*(SOUND|UNSOUND)", text):
                errs.append(f"{role}.md VERDICT 不是 SOUND|UNSOUND")
            if (re.search(r"VERDICT\s*[:：]\s*UNSOUND", text)
                    and not re.search(r"HARD-REJECTIONS?\s*[:：]\s*[1-9]", text)):
                errs.append(f"{role}.md VERDICT=UNSOUND 但 HARD-REJECTIONS: 0（自相矛盾）")
            # P1-A修复（轨迹 02 阶段A一致性审查 P1-6）：反向也须一致——SOUND 却写
            # HARD>0 可绕过 complete 亮红阻断（其只查 ^VERDICT: UNSOUND$）。
            if (re.search(r"(?m)^VERDICT\s*[:：]\s*SOUND\s*$", text)
                    and re.search(r"(?m)^HARD-REJECTIONS?\s*[:：]\s*[1-9]\s*$", text)):
                errs.append(f"{role}.md VERDICT=SOUND 但 HARD-REJECTIONS>0（自相矛盾/绕过亮红）")
        elif role in ROLE_CODE:
            # 三对抗角色：UNSOUND 是合法亮红 verdict（HARD 必须同步 >0）。
            if not re.search(r"VERDICT\s*[:：]\s*(SOUND|UNSOUND)", text):
                errs.append(f"{role}.md VERDICT 不是 SOUND|UNSOUND")
            if not re.search(r"CODE-ACTION\s*[:：]\s*new", text):
                errs.append(f"{role}.md 缺 CODE-ACTION: new（reuse 已删除，代码步必须产出新代码）")
            if (re.search(r"VERDICT\s*[:：]\s*UNSOUND", text)
                    and not re.search(r"HARD-REJECTIONS?\s*[:：]\s*[1-9]", text)):
                errs.append(f"{role}.md VERDICT=UNSOUND 但 HARD-REJECTIONS: 0（自相矛盾）")
            # P1-A：SOUND 却 HARD>0 为自相矛盾，且可绕过亮红阻断，一并拒绝。
            if (re.search(r"(?m)^VERDICT\s*[:：]\s*SOUND\s*$", text)
                    and re.search(r"(?m)^HARD-REJECTIONS?\s*[:：]\s*[1-9]\s*$", text)):
                errs.append(f"{role}.md VERDICT=SOUND 但 HARD-REJECTIONS>0（自相矛盾/绕过亮红）")
            # D-06（loop3 交叉评审）：报告 CODE-ACTION 与账本 code_action 交叉
            # 对账——报告写 new 而账本记 reuse（或反之）即沉默漂移。
            if db is not None and doc_id:
                row_ca = str((row_for(table_rows(db, "doc_step"), doc_id, step) or {})
                             .get("code_action", "") or "")
                m_ca = re.search(r"CODE-ACTION\s*[:：]\s*(new|reuse)", text)
                if m_ca and m_ca.group(1) == "reuse":
                    errs.append(f"{role}.md CODE-ACTION=reuse 已不合法（reuse 已删除）")
        elif role in ROLE6:
            if not re.search(r"VERDICT\s*[:：]\s*(PASS|READABLE|FAIL|UNSOUND)", text):
                errs.append(f"{role}.md VERDICT 不是 PASS|READABLE|FAIL|UNSOUND")
            if (re.search(r"VERDICT\s*[:：]\s*(FAIL|UNSOUND)", text)
                    and not re.search(r"HARD-REJECTIONS?\s*[:：]\s*[1-9]", text)):
                errs.append(f"{role}.md VERDICT=FAIL/UNSOUND 但 HARD-REJECTIONS: 0"
                            "（自相矛盾）")
            if (re.search(r"VERDICT\s*[:：]\s*(PASS|READABLE)", text)
                    and re.search(r"(?m)^HARD-REJECTIONS?\s*[:：]\s*[1-9]\s*$", text)):
                errs.append(f"{role}.md VERDICT=PASS/READABLE 但 HARD-REJECTIONS>0"
                            "（自相矛盾）")
        elif not re.search(r"VERDICT\s*[:：]\s*(PASS|READABLE|READY|SOUND)", text):
            errs.append(f"{role}.md VERDICT 不合格")
        if step == 14 and not re.search(r"SCOPE\s*[:：]\s*SEAM-ONLY", text):
            errs.append(f"{role}.md 缺 SCOPE: SEAM-ONLY（整篇只查衔接）")
        if step == 14 and re.search(r"(?i)INPUT-SHA256", text):
            errs.append(f"{role}.md 第 14 步不得出现章级 INPUT-SHA256（须用 DOC-SHA256/SCOPE）")
        # 独立性自报字段：仅在 legacy 模式（未启用派发出处门）下检查。
        # require_dispatch=True 时由 report-provenance-check.py 的账本证据取代，
        # 门数不增、且不再把「报告里写的 ISOLATION: fresh-context」当成证据。
        if not require_dispatch:
            for token in ("REVIEWER-MODEL", "ISOLATION"):
                if token not in text:
                    errs.append(f"{role}.md 缺 {token}（legacy 独立性字段）")
            if (re.search(r"ISOLATION\s*[:：]\s*(same-context|manual-fallback)", text)
                    and not re.search(r"AUTHOR-SIGN\s*[:：]", text)
                    and not re.search(r"HARD-REJECTIONS?\s*[:：]\s*[1-9]", text)):
                errs.append(f"{role}.md same-context/manual-fallback 且 HARD=0 无 AUTHOR-SIGN")
        am = re.search(r"AUTHOR-SIGN\s*[:：]\s*(\S+)", text)
        if am and not author_sign_ok(am.group(1)):
            errs.append(f"{role}.md AUTHOR-SIGN 与 git 作者不符")
        # 只量正文：旧门量整份文件（含 8 行头），正文仅 2 行也能过——DS 抓到的失效点。
        body_chars = len(re.sub(r"\s+", "", "".join(
            ln.strip() for ln in text.splitlines()
            if ln.strip() and not re.match(r"^\s*[A-Z][A-Z0-9_-]*\s*[:：]", ln)
            and not ln.lstrip().startswith("#"))))
        if body_chars < 300 or not re.search(r"(?m)^##\s+|NO-FINDINGS\s*[:：]", text):
            errs.append(f"{role}.md 正文 {body_chars} 字符 < 300 或无 `##`/NO-FINDINGS（疑似只写头）")
        if not EVIDENCE_RE.search(text):
            errs.append(f"{role}.md 缺带位置的证据（ChN.M/§N.M/path:line/CE-xx）")
        # 裁决 ④：per-role MUST（scope=stepN:role）——有 role 后缀的 MUST 行按
        # 角色精确匹配（CR/TA/DS/MA），无后缀的（step6→design-review）走原路径。
        for item, rx in must_report_checks(f"step{step}:{role}"):
            if not re.search(rx, text):
                errs.append(f"{role}.md 缺 {item} 行")
        if step in (5, 6) and role == "design-review":
            matches = list(CE_LINE_RE.finditer(text))
            found = {m.group(1): (m.group(2), m.group(3)) for m in matches}
            if len(matches) != len(found):
                errs.append("design-review.md 有重复 CE 行（同一 CE 只能出现一次）")
            any_fail = any(m.group(2) == "FAIL" for m in matches)
            for cid in CE_IDS:
                if cid not in found:
                    errs.append(f"design-review.md 缺 {cid}: PASS|FAIL | evidence: ... 行")
                elif not evidence_ok(found[cid][1], allowed):
                    errs.append(f"{cid} 的证据不可复核（须冻结清单内的 path:symbol 或 Gate 命令）")
            if any_fail:
                if re.search(r"HARD-REJECTIONS?\s*[:：]\s*0\b", text):
                    errs.append("design-review.md 有 CE FAIL 却写 HARD-REJECTIONS: 0")
                if re.search(r"DESIGN-VERDICT\s*[:：]\s*SOUND", text):
                    errs.append("design-review.md 有 CE FAIL 却写 DESIGN-VERDICT: SOUND")
                if re.search(r"MUST-ITEMS\s*[:：]\s*8/8", text):
                    errs.append("design-review.md 有 CE FAIL 却写 MUST-ITEMS: 8/8")
            for item, rx in must_report_checks("step6"):
                if not re.search(rx, text):
                    errs.append(f"design-review.md 缺 {item} 行（须 `{item}: PASS|FAIL | evidence: ...`）")
        if step == 14:
            no_find = re.search(r"(?m)^\s*SEAM-FINDINGS\s*[:：]\s*0\b", text)
            if no_find:
                j = SEAM_JUST_RE.search(text)
                if not j:
                    errs.append(f"{role}.md 写 SEAM-FINDINGS: 0 但缺 SEAM-JUSTIFICATION")
                else:
                    jt = j.group(1)
                    ch = set(re.findall(r"(Ch\d+\.\d+|§\d+\.\d+)", jt))
                    residual = re.sub(r"(Ch\d+\.\d+|§\d+\.\d+|[^\w\u4e00-\u9fff]+)", "", jt)
                    if len(ch) < 2 or len(residual) < 6:
                        errs.append(f"{role}.md SEAM-JUSTIFICATION 缺两章坐标或实质理由")
                    elif SEAM_TEMPLATE_RE.search(jt) or not SEAM_DETAIL_RE.search(jt):
                        errs.append(f"{role}.md SEAM-JUSTIFICATION 是模板句，未指出具体衔接点")
                    elif not SEAM_ANCHOR_RE.search(jt):
                        errs.append(f"{role}.md SEAM-JUSTIFICATION 缺具体锚点或术语引用")
            else:
                for m in SEAM_FINDING_RE.finditer(text):
                    # 接缝证据是章/节坐标（SEAM-ONLY），不是代码符号；
                    # 原判据只认 path:symbol，把合法接缝发现误判为不可复核。
                    ev = m.group(1)
                    # 接缝行本身是「类别|坐标|坐标|证据」：坐标在 group(2)/group(3)，
                    # 第 4 字段是自然语言描述，不要求 path:symbol。
                    # 坐标已在 SEAM_FINDING_RE 中校验；第4字段是自然语言描述，
                    # 不要求必须含 ASCII/数字，只要求具体长度（模板句由 seam_ok 拦）。
                    if len(ev.strip()) < 8 or SEAM_TEMPLATE_RE.search(ev):
                        errs.append(f"{role}.md 接缝发现证据不可复核（过短或模板句）：{ev[:40]}")
                if not SEAM_FINDING_RE.search(text):
                    errs.append(f"{role}.md 缺五类接缝发现行（类别 | ChN.M | ChM.K | 证据）")

    # 出处证据门：独立性从「报告自报字符串」改为「只有真派发才产生的账本记录」。
    if require_dispatch and db is not None and doc_id:
        cmd = [sys.executable, str(PROVENANCE), "--db", str(db), "--doc", doc_id,
               "--step", str(step), "--reports", str(reports),
               "--roles", ",".join(roles)]
        if artifact is not None:
            cmd += ["--artifact", str(artifact)]
        res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        if res.returncode != 0:
            lines = [ln for ln in res.stdout.splitlines() if ln.startswith("[FAIL]")]
            errs.extend(lines or [f"出处证据门失败（rc={res.returncode}）：{res.stderr.strip()}"])
    return errs


def report_binding_errors(step: int, reports: Path, artifact: Path | None,
                          db: Path, doc_id: str) -> list[str]:
    """B1：报告→产物的绑定必须与「现在」一致，不能靠改报告头过关。

    旧实现：报告头的 INPUT-SHA256 只在 check_reports 里做文本比对，
    而 plan.json 的 artifact_sha 从不重算。于是「65 份 plan 改 artifact_sha」
    + 「45+ 份报告改 INPUT-SHA256」都能通过。

    本函数在 complete 时重新走一遍这条链：
      · 该 step 最新的 dispatch-plan 必须 plan_integrity_errors 无错；
      · plan 的 artifact_sha 必须等于当前 artifact 的 sha；
      · plan 里每个角色的 prompt_sha 必须可由 plan 自身字段重算；
      · 每个角色的 dispatch-result 必须存在且 unit_sha == 报告文件当前 sha。
    """
    errs: list[str] = []
    if artifact is None or not artifact.is_file():
        return errs
    cur_sha = sha_file(artifact)
    events = table_rows(db, "review_event")
    plans = [e for e in events if e.get("review_type") == "dispatch-plan"
             and e.get("reviewer") != "me-agent" and e.get("doc_id") == doc_id
             and str(e.get("seq")) == str(step)]
    if not plans:
        # 无 dispatch-plan = 本步从未派发。不能静默返回「无绑定错误」——
        # 那等于「没派发也算绑定通过」（fail-open；作者要求不留这种口子）。
        return [f"B1：step {step} 无 dispatch-plan 事件（从未派发，绑定无从校验）"]
    plan_path = Path(plans[-1].get("report_path", ""))
    if not plan_path.is_file():
        errs.append(f"B1：dispatch-plan 记录的 plan.json 不存在（{plan_path}）")
        return errs
    try:
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        errs.append(f"B1：plan.json 非法（{plan_path}）")
        return errs
    for e in plan_integrity_errors(plan_path, plan, db):
        errs.append(f"B1：{e}")
    if str(plan.get("artifact_sha", "")) != cur_sha:
        errs.append(f"B1：plan.artifact_sha={str(plan.get('artifact_sha'))[:12]}… 与当前产物 "
                    f"{cur_sha[:12]}… 不符（产物变了但没有新 plan → 须重新 dispatch-plan）")
    # prompt_sha 自洽性（手改 plan 的第二个抓手）
    for role, ri in (plan.get("roles") or {}).items():
        want = str(ri.get("prompt_sha", ""))
        basis = "|".join([str(plan.get("doc_id", "")), str(plan.get("step", "")), role,
                          str(plan.get("nonce", "")), str(plan.get("artifact_sha", "")),
                          json.dumps(plan.get("slices", {}), sort_keys=True,
                                     ensure_ascii=False)])
        got = hashlib.sha256(basis.encode("utf-8")).hexdigest()
        if want and want != got:
            errs.append(f"B1：plan.roles[{role}].prompt_sha 与 plan 自身字段不符（被改写）")
    # 报告文件必须与登记时的 sha 一致
    for role, ri in (plan.get("roles") or {}).items():
        rep = reports / f"{role}.md"
        if not rep.is_file():
            continue
        cur_rep = sha_file(rep)
        regs = [e for e in events if e.get("review_type") == "dispatch-result"
                and e.get("doc_id") == doc_id and str(e.get("seq")) == str(step)
                and e.get("reviewer") == role]
        if not regs:
            continue
        if not any(str(e.get("unit_sha", "")) == cur_rep for e in regs):
            errs.append(f"B1：{role}.md 与任何一次登记的 report_sha 都不符（报告被改写，"
                        f"须重派该角色）")
    return errs


def cmd_start(args) -> int:
    db = Path(args.db)
    stage, doc, doc_id = doc_identity(args, db)
    step = args.step
    if step == 6:
        print("⛔ step6 已合并入 step5（代码撰写+审查收敛）；请跑 step5，"
              "step6 不再单独开工", file=sys.stderr)
        return 2
    rows = table_rows(db, "doc_step")
    cur = row_for(rows, doc_id, step)
    if cur and cur.get("status") in (*DONE_STATUSES, "provisional-frozen", "stopped") \
            and not args.reopen:
        print(f"⛔ {doc_id} step {step} 状态 {cur.get('status')}；确要继续用 --reopen --reason"
              + ("（provisional-frozen 需先 ratify）" if cur.get("status") == "provisional-frozen" else ""),
              file=sys.stderr)
        return 2
    if args.reopen and not args.reason.strip():
        print("⛔ --reopen 必须带 --reason（留痕）", file=sys.stderr)
        return 2
    if args.d00:
        if not args.reason.strip():
            print("⛔ --d00 必须带 --reason（作者显式声明）", file=sys.stderr)
            return 2
        if not doc.startswith("00"):
            print("⛔ --d00 只用于 00- 概览篇", file=sys.stderr)
            return 2
    # R-4：线性顺序；step6 已合并入 step5，step7 的前置是 step5。
    if step > 1:
        prev_step = 5 if step == 7 else step - 1
        prev = row_for(rows, doc_id, prev_step)
        if not prev or prev.get("status") not in DONE_STATUSES:
            print(f"⛔ 上一步未冻结：step {prev_step}（{doc_id}）；不允许跳步",
                  file=sys.stderr)
            return 2
    # R-4：只有「更早的篇」未完成才挡住当前篇。
    # 旧实现检查所有其他篇（包括后面的），导致第一篇 D01 永远无法 start——
    # 真实使用一暴露就卡死。作者含义是「一篇未完成不开下一篇」，不是
    # 「后面的篇没完成不许开前面的篇」。
    if not getattr(args, "allow_parallel", False) and not args.d00:
        earlier = {r["doc_id"] for r in rows if r.get("doc_id") < doc_id}
        for od in sorted(earlier):
            frozen = {safe_int(r["step"]) for r in rows
                      if r.get("doc_id") == od
                      and (r.get("status") in DONE_STATUSES
                           or (str(r.get("step")) == "6"
                               and r.get("status") == "merged"))}
            if len(frozen) < 14:
                print(f"⛔ 前序篇未完成：{od}（frozen {len(frozen)}/14）；"
                      f"一篇未完成不开下一篇", file=sys.stderr)
                return 2
    for up in sorted({5 if u == 6 else u
                      for u in upstream_steps(db, doc_id, step)}):
        r = row_for(rows, doc_id, up)
        if not r or r.get("status") not in DONE_STATUSES:
            print(f"⛔ 上游未冻结：step {up}（{doc_id}）", file=sys.stderr)
            return 2
    # R-22：step 7 起代码必须已冻结且指纹未变
    if step >= 7:
        # 只看本篇自己冻结的代码行：其它篇对同一文件的旧指纹不应阻塞当前篇。
        # 原实现把 path in refs 的所有篇都算进来，D01 改了 lib.rs 后
        # D02–D12 的旧 frozen sha 会连锁挡住所有篇的 start。
        code_rows = [r for r in table_rows(db, "code_file")
                     if r.get("doc_id") == doc_id]
        if not code_rows:
            print(f"⛔ 代码未冻结：先跑 freeze-code（step 6）", file=sys.stderr)
            return 2
        for r in code_rows:
            p = Path(r["path"]) if Path(r["path"]).is_absolute() else ROOT / r["path"]
            if not p.is_file():
                print(f"⛔ 冻结代码文件不存在：{r['path']}", file=sys.stderr)
                return 2
            if r.get("sha") and r["sha"] != sha_file(p):
                print(f"⛔ 代码在冻结后改变：{r['path']}；先 invalidate 再重新 freeze-code",
                      file=sys.stderr)
                return 2
    if not str(args.expected_new_info).strip():
        print("⛔ start 需要 --expected-new-info（事前声明）", file=sys.stderr)
        return 2
    proxies = [p for p in (args.new_info_proxy or []) if p]
    quality_proxies = ("contract_delta", "test_delta", "subtraction_adopted")
    if step not in (5, 6) and any(p in quality_proxies for p in proxies):
        print("⛔ contract_delta/test_delta/subtraction_adopted 只可用于 Step 5/6",
              file=sys.stderr)
        return 2
    if not proxies:
        print("⛔ start 需要至少一条 --new-info-proxy（root_cause/path_symbol/overturned_decision）",
              file=sys.stderr)
        return 2
    rd = run_dir(args, doc_id, step)
    rd.mkdir(parents=True, exist_ok=True)
    template = Path(args.checklists) / f"step-{step:02d}.md"
    cp = rd / "checklist.md"
    if not template.is_file():
        print(f"⛔ 缺 checklist 模板：{template}", file=sys.stderr)
        return 2
    if not cp.exists():
        cp.write_text(template.read_text(encoding="utf-8"), encoding="utf-8")
    elif args.reopen and cp.read_text(encoding="utf-8") == template.read_text(encoding="utf-8"):
        # 只有仍是空白模板时才重写；已填的「结论/证据/位置」在重开时保留。
        cp.write_text(template.read_text(encoding="utf-8"), encoding="utf-8")
    # C7（轨迹 02-higher-half-kernel §六 step1）：各篇运行目录的证据文件名不一致
    # （D01 用 reverify-evidence.md，D02 只有 newinfo.md），主对话凭上一篇经验
    # 猜路径会 complete 失败。把本轮真实存在的候选路径打印出来——只提示，不放松门。
    _ev = sorted(rd.glob("*evidence*.md")) + sorted(rd.glob("newinfo*.md"))
    if _ev:
        print(f"  evidence: 本轮建议 --new-info-evidence "
              f"{_ev[0].relative_to(ROOT) if _ev[0].is_absolute() else _ev[0]}")
    # 重开：下游 stale
    if args.reopen:
        inv = affected(db, None, doc_id, step)
        for s in inv.get("affected_steps", []):
            if row_for(rows, doc_id, s):
                ledger_update(db, "doc_step", {"doc_id": doc_id, "step": str(s)},
                              {"status": "stale", "notes": f"reopened step {step}: {args.reason}"})
    round_no = safe_int(cur.get("round") if cur else 0) + 1 if (cur or args.reopen) else 1
    unit = STEP_TO_UNIT.get(step, "")
    bf, br, bd = ledger_counts(db, doc_id, step)
    # 本步开始时产物的 sha。hit=yes/partial 必须证明产物相对此刻发生变化；
    # step5/6 由 C1 提交窗口管。
    start_art = step_artifact_path(doc_id, step)
    start_sha = sha_file(start_art) if start_art and start_art.is_file() else ""
    fields = {
        "unit": unit, "status": "in-progress", "frozen_at": "", "sha": "",
        "artifact_path": "", "assertion_set_sha": "",
        "expected_new_info": args.expected_new_info,
        "new_info_proxy": ";".join(proxies), "new_info_hit": "",
        "round": str(round_no),
        "notes": (f"started {now()}; baseline_findings={bf}; "
                  f"baseline_refs={br}; baseline_decisions={bd}; "
                  f"start_sha={start_sha}"
                  + (f"; reopen: {args.reason}" if args.reopen else "")),
    }
    if cur:
        if ledger_update(db, "doc_step", {"doc_id": doc_id, "step": str(step)}, fields) != 0:
            return 2
    else:
        row = {"doc_id": doc_id, "stage": stage, "doc": doc, "step": str(step), **fields}
        if ledger_append(db, "doc_step", row) != 0:
            return 2
    task = TASK_FOR_STEP.get(step) or args.task
    extras = EXTRA_TASKS.get(step, ())
    briefs = BRIEFS_FOR_STEP.get(step, ())
    cmd = [sys.executable, str(INJECT), "--layer", "all", "--manifest", "--out",
           str(rd / "injection.json")]
    if task:
        cmd += ["--task", task]
    for e in extras:
        cmd += ["--extra", e]
    for b in briefs:
        cmd += ["--brief", b]
    for t in args.trigger:
        cmd += ["--trigger", t]
    res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"⛔ 规则注入失败：{res.stderr.strip()}", file=sys.stderr)
        return 2
    emit = [sys.executable, str(INJECT), "--layer", args.layer]
    if task:
        emit += ["--task", task]
    for e in extras:
        emit += ["--extra", e]
    for b in briefs:
        emit += ["--brief", b]
    for t in args.trigger:
        emit += ["--trigger", t]
    eres = subprocess.run(emit, cwd=ROOT, capture_output=True, text=True)
    if eres.returncode != 0:
        print(f"⛔ 规则正文注入失败：{eres.stderr.strip()}", file=sys.stderr)
        return 2
    (rd / "injection.md").write_text(eres.stdout, encoding="utf-8")
    review_event(db, doc_id, step, "start", "in-progress",
                 str(rd / "injection.json"), sha_file(rd / "injection.json"))
    print(f"START {doc_id} step {step} — {STEP_NAMES.get(step, '')}（unit={unit}, round={round_no}）")
    print(f"  checklist: {cp}")
    print(f"  manifest:  {rd / 'injection.json'}")
    print(f"  expected:  {args.expected_new_info}")
    print(f"  proxies:   {';'.join(proxies)}")
    print(f"  baseline:  findings={bf} refs={br} decisions={bd}（本步须新增至少一项）")
    return 0


def _artifact(args) -> Path | None:
    if not args.artifact:
        return None
    p = Path(args.artifact)
    return p if p.is_absolute() else ROOT / p


def cmd_complete(args) -> int:
    db = Path(args.db)
    _, _, doc_id = doc_identity(args, db)
    step = args.step
    if step == 6:
        print("⛔ step6 已合并入 step5（代码撰写+审查收敛）；step6 不再单独完成",
              file=sys.stderr)
        return 2
    # 语义步必须带派发出处证据（无旁路：F1 见 fix-regression-r1 §A1）。
    require_dispatch = bool(step in REPORT_STEPS)
    rows = table_rows(db, "doc_step")
    cur = row_for(rows, doc_id, step)
    if not cur or cur.get("status") != "in-progress":
        print(f"⛔ {doc_id} step {step} 不是 in-progress", file=sys.stderr)
        return 2
    cp = checklist_path(args, doc_id, step)
    errs, evidences = validate_checklist(cp)
    if errs:
        for e in errs:
            print(f"[FAIL] {e}", file=sys.stderr)
        return 1
    artifact = _artifact(args)
    errs = check_required_evidence(step, evidences, artifact)
    if errs:
        for e in errs:
            print(f"[FAIL] {e}", file=sys.stderr)
        return 1
    # 证据必须真重放（A1 修复后无旁路；原 -replay 与 skip 的或关系已取消）。
    # B3：证据必须真实执行，并把执行记录落盘（不再允许批量填命令字符串）。
    evidence_log = run_dir(args, doc_id, step) / "evidence-log.json"
    errs = run_evidence_logged(evidences, ROOT, evidence_log,
                               stub=bool(getattr(args, GATE_STUB_ATTR, False)))
    if errs:
        for e in errs:
            print(f"[FAIL] {e}", file=sys.stderr)
        return 1
    errs = evidence_log_errors(cp, evidence_log)
    if errs:
        for e in errs:
            print(f"[FAIL] {e}", file=sys.stderr)
        return 1
    if artifact is None:
        print("⛔ complete 需要 --artifact（产物路径）", file=sys.stderr)
        return 1
    if (step in REPORT_STEPS and not args.reports
            and not getattr(args, GATE_STUB_ATTR, False)):
        print(f"⛔ step {step} 需要 --reports（本步审查报告目录）", file=sys.stderr)
        return 1
    if not artifact.is_file():
        print(f"⛔ 产物不存在：{artifact}", file=sys.stderr)
        return 1
    if step in CODE_STEPS and artifact.name != "code-freeze.json":
        print(f"⛔ step {step} 的 --artifact 必须是 freeze-code 生成的 code-freeze.json",
              file=sys.stderr)
        return 1
    if (not _SELFTEST and step not in CODE_STEPS
            and db.resolve() == DEFAULT_DB.resolve()):
        want = step_artifact_path(doc_id, step)
        if want is None or artifact.resolve() != want.resolve():
            print(f"⛔ 本步 --artifact 必须是约定产物 {want}（实际 {artifact}）；"
                  "不得用其它文件冒充本步产物", file=sys.stderr)
            return 1
    # C11（轨迹 03-kmain-cstart §五 step4）：must-items 的 D-SL12 用
    # `bash tools/doc-style-lint.sh --diff-file {artifact}` 审整篇，但 step4 只
    # 验收 Ch1/Ch2（四门都跑章切片）。Ch3 之后的 P2 文风词不该挡住本章收敛。
    # 与四门同口径：章节步的 must-cmd 也指向章切片；不改词表、不放宽严重级。
    must_artifact = artifact
    if step in STEP_CHAPTERS and artifact is not None and artifact.is_file():
        _rd = run_dir(args, doc_id, step)
        _rd.mkdir(parents=True, exist_ok=True)
        _sf = _rd / "chapter-slice.md"
        _parts: list[bytes] = []
        for _ch in STEP_CHAPTERS[step]:
            _r = subprocess.run([sys.executable, str(SLICE_TOOL), str(artifact),
                                 "--chapter", str(_ch), "--stdout"],
                                cwd=ROOT, capture_output=True)
            if _r.returncode == 0:
                _parts.append(_r.stdout)
        if _parts:
            _sf.write_bytes(b"".join(_parts))
            must_artifact = _sf
    cerrs = run_must_cmd_checks(step, must_artifact,
                                stub=bool(getattr(args, GATE_STUB_ATTR, False)))
    if cerrs:
        for e in cerrs:
            print(f"[FAIL] must-items cmd: {e}", file=sys.stderr)
        return 1
    # C1：代码步必须有真实改动或明确的复用声明（禁止「登记即产出」）。
    # self-test 夹具的代码文件在临时目录、不在 git 里，故注入时跳过（CLI 无此开关）。
    code_action = code_action_reason = ""
    if step in (5, 6):
        try:
            fdata = json.loads(artifact.read_text(encoding="utf-8")).get("files", [])
        except Exception:
            fdata = []
        if getattr(args, GATE_STUB_ATTR, False):
            code_action = "new"
        else:
            # P1-5（loop3 冷读）：冻结完整性对账。堵「收敛期改了代码还拿 step5
            # 旧冻结当 step6 产物、三报告走 carried」的通道。
            ierrs = freeze_integrity_errors(artifact)
            if ierrs:
                for e in ierrs:
                    print(f"[FAIL] {e}", file=sys.stderr)
                return 1
            cpaths = [str(f.get("path", "")) for f in fdata]
            c1errs, code_action, code_action_reason = code_step_evidence(
                db, doc_id, step, cpaths, artifact)
            if c1errs:
                for e in c1errs:
                    print(f"[FAIL] {e}", file=sys.stderr)
                return 1
    # 正向质量棘轮（doc 动态作用域：doc_id 决定文件集，绝不硬编码篇名）。
    # Step 5 用 doc_code_ref 全集；Step 6 用 code-freeze.json 冻结集。
    if step in (5, 6):
        ratchet = [sys.executable, str(ROOT / "tools" / "code-quality-ratchet.py"),
                   "--check", "--doc-id", doc_id, "--db", str(db)]
        # C8（轨迹 02-higher-half-kernel §六 step5）：step5 的 ratchet 基线是
        # freeze 作用域（只含本步冻结的代码文件），完令却用 db 作用域（doc_code_ref
        # 全集——跨篇引用会把 D01 的 boot-shim/kernel 文件算进来），造成虚假回归
        # （safety_missing 4→54）把合法 reuse 重跑卡死。与 step6 同口径，按本步
        # 冻结清单测量；基线文件同作用域，不放松任何质量门。
        if step in (5, 6) and artifact is not None:
            ratchet += ["--source", "freeze", "--freeze", str(artifact)]
        rres = (None if getattr(args, GATE_STUB_ATTR, False)
                else subprocess.run(ratchet, cwd=ROOT, capture_output=True, text=True))
        if rres is not None and rres.returncode != 0:
            print(rres.stdout.strip())
            print(rres.stderr.strip(), file=sys.stderr)
            errs.append("code-quality-ratchet 未过（Step 5/6 正向质量棘轮）")
    # 代码步（step5 已合并原 step6）：未完成归零接出版门。
    if step in (5, 6) and artifact is not None:
        try:
            cfiles = [str(f.get("path", ""))
                      for f in json.loads(artifact.read_text(encoding="utf-8")).get("files", [])]
        except Exception:
            cfiles = []
        if cfiles:
            cpg = [sys.executable, str(ROOT / "tools" / "code-publication-check.py"),
                   "--gate"] + cfiles
            cres = (None if getattr(args, GATE_STUB_ATTR, False)
                    else subprocess.run(cpg, cwd=ROOT, capture_output=True, text=True))
            if cres is not None and cres.returncode != 0:
                print(cres.stdout.strip())
                print(cres.stderr.strip(), file=sys.stderr)
                errs.append("code-publication-check --gate 未过（Step 6 未完成归零）")
    if errs:
        return 1
    # 作者 2026-11-29：step1/2 必须有本步审计角色的派发结果，且报告绑定
    # 当前产物 sha；缺派发或缺报告 = 拒绝冻结（不许「机械门过了就当已审」）。
    _audit_role = AUDIT_ROLE_FOR_STEP.get(step)
    if _audit_role:
        _art_sha = sha_file(artifact) if artifact and artifact.is_file() else ""
        _disp = [e for e in table_rows(db, "review_event")
                 if e.get("doc_id") == doc_id and str(e.get("seq")) == str(step)
                 and e.get("review_type") == "dispatch-result"
                 and e.get("reviewer") == _audit_role
                 and e.get("status") == "completed-pass"]
        if not any(_fresh_report_event(e, _art_sha) for e in _disp):
            print(f"⛔ step {step} 缺 {_audit_role} 绑定当前产物 sha 的派发结果"
                  f"（先 dispatch-plan → 真派发 → dispatch-result）", file=sys.stderr)
            return 1
    for f in table_rows(db, "finding"):
        # 零欠账门只检查「当前步及之前」的 finding。
        # post-14（出版/终态后）finding 不该挡住 step1——旧实现让 7 条历史
        # post-14 finding 把整篇 14 步全部卡死，真实使用一暴露就死锁。
        fs = str(f.get("step", "")).strip()
        # 空 step 不是合法豁免：只有显式 "post-14" 才豁免（脏数据必须被看见）。
        applies = (f.get("doc_id") == doc_id and fs != "post-14"
                   and safe_int(fs) <= step)
        # 作者 2026-11-29：只有 [HARD]（P0/P1）阻断冻结；[SHOULD]（P2/P3）
        # 记欠账但不阻断，由 step14 统一收口。旧实现「全严重级 open 都阻断」
        # 让任何措辞级建议都能永久卡住当前步（D01 step3 实测 13 轮不收口）。
        blocks = str(f.get("severity")) in ("P0", "P1")
        if applies and blocks and not finding_resolved(f):
            print(f"⛔ finding 未解决（{f.get('status')}）：{f.get('finding_id')}；"
                  "只能修复后 closed，或作者亲签 author-deferred", file=sys.stderr)
            return 1
    if args.new_info_hit == "yes" and not str(cur.get("new_info_proxy", "")).strip():
        print("⛔ new_info_hit=yes 必须事前登记至少一条 new_info_proxy", file=sys.stderr)
        return 1
    evidence_paths: list[Path] = []
    if args.new_info_hit in ("yes", "partial"):
        for raw in (args.new_info_evidence or []):
            p = Path(raw) if Path(raw).is_absolute() else ROOT / raw
            if not p.is_file() or not p.read_text(encoding="utf-8", errors="replace").strip():
                print(f"⛔ new-info-evidence 不存在或为空：{raw}", file=sys.stderr)
                return 1
            evidence_paths.append(p)
        if not evidence_paths:
            print("⛔ new_info_hit=yes/partial 需要 --new-info-evidence（可复核产物）",
                  file=sys.stderr)
            return 1
        blob = "\n".join(p.read_text(encoding="utf-8", errors="replace")
                         for p in evidence_paths)
        proxies = [x for x in str(cur.get("new_info_proxy", "")).split(";") if x]
        report_dir = Path(args.reports).resolve() if getattr(args, "reports", None) else None
        proxy_hit = any(proxy_ok(px, blob, db, doc_id, step, artifact,
                                 evidence_paths, report_dir) for px in proxies)
        if not proxy_hit:
            print("⛔ new-info-evidence 未命中（台账 ID/冻结引用/产物内真实 path:symbol）",
                  file=sys.stderr)
            return 1
        # 产物里的真实 path:symbol 自动登记为一条新的 doc_code_ref，
        # 使「本轮必须新增台账行」对章节步骤也可达，而不是架空计数守卫。
        sym = artifact_symbol(artifact)
        if sym and not any(r.get("code_path") == sym[0] and r.get("symbol") == sym[1]
                           for r in table_rows(db, "doc_code_ref")
                           if r.get("doc_id") == doc_id and r.get("step") == str(step)):
            ledger_append(db, "doc_code_ref", {
                "doc_id": doc_id, "step": str(step), "code_path": sym[0],
                "symbol": sym[1], "relation": "artifact"})
        m = re.search(r"baseline_findings=(\d+); baseline_refs=(\d+); "
                      r"baseline_decisions=(\d+)", str(cur.get("notes", "")))
        if m:
            bf, br, bd = (int(x) for x in m.groups())
            cf, cr, cd = ledger_counts(db, doc_id, step)
            if cf <= bf and cr <= br and cd <= bd:
                # D-R2 重跑死循环修复：真派发证据（绑当前 sha 的 dispatch/me 事件）
                # + finding closed 处置留痕，也算本轮新增，但不放松零欠账门。
                if not (rerun_has_dispatch_evidence(db, doc_id, step)
                        or rerun_has_fresh_gate_evidence(args, db, doc_id, step)):
                    print("⛔ 本轮没有新增 finding/doc_code_ref/decision，"
                          "也无真派发证据/本轮真跑的门输出；hit=yes/partial 不成立",
                          file=sys.stderr)
                    return 1
    if args.new_info_hit == "no":
        print("STOP: new_info_hit=no（本轮零新增有效结论；冻结后不再跑下一轮）",
              file=sys.stderr)
    if args.new_info_hit in ("yes", "partial") and step not in (5, 6):
        # 简化状态机：hit=yes/partial 必须证明产物相对本步开始真的变了。
        # 旧账没有 start_sha → fail closed（重开本步）；sha 相同 → 没干活。
        m0 = re.search(r"start_sha=([0-9a-f]*)", str(cur.get("notes", "")))
        start_sha = m0.group(1) if m0 else None
        now_sha = sha_file(artifact) if artifact and artifact.is_file() else ""
        if start_sha is None:
            print("⛔ 本步缺 start_sha（旧账或未按 start 记录）：无法证明产物相对"
                  "本步开始发生变化；请 --reopen 重开本步再跑", file=sys.stderr)
            return 1
        if not now_sha:
            print("⛔ 本步产物不存在或为空：hit=yes/partial 不成立", file=sys.stderr)
            return 1
        if now_sha == start_sha:
            print("⛔ 本步产物 sha 与开始时完全相同：没有产生任何文档/产物修改；"
                  "hit=yes/partial 不成立（改完再来，或 hit=no 停止）", file=sys.stderr)
            return 1
    if ledger_check(db) != 0:
        print("⛔ 账本 check 未过，拒绝冻结", file=sys.stderr)
        return 1
    if artifact is not None:
        if step in OUTLINE_STEPS:
            if run_gate(args, [sys.executable, str(OUTLINE), str(artifact)]) != 0:
                print("⛔ outline-contract-check 未过", file=sys.stderr)
                return 1
        if step == 10:
            if run_gate(args, [sys.executable, str(TESTCLAIM), "--doc", str(artifact),
                               "--root", str(ROOT)]) != 0:
                print("⛔ test-claim-check 未过（Ch5 机械层）", file=sys.stderr)
                return 1
        if step == 12:
            if run_gate(args, [sys.executable, str(CH6), str(artifact), "--strict"]) != 0:
                print("⛔ ch6-repro-check --strict 未过", file=sys.stderr)
                return 1
        if step in (5, 6):
            if run_gate(args, [sys.executable, str(CODE_EXCELLENCE), "--freeze", str(artifact),
                               "--strict"]) != 0:
                print("⛔ code-excellence-check --strict 未过（CE-01/03/04/07）",
                      file=sys.stderr)
                return 1
            for cmd in (["bash", "tools/pattern-gate.sh"],
                        ["bash", "tools/check-clippy-ratchet.sh"]):
                if run_gate(args, cmd) != 0:
                    print(f"⛔ step 6 门未过：{cmd[1]}", file=sys.stderr)
                    return 1
        if step == 13:
            for cmd in ([ "bash", "tools/doc-code-map.sh", "--check", str(artifact)],
                        ["bash", "tools/anchor-resolve.sh", "--check", str(artifact)],
                        [sys.executable, "tools/notes-link-check.py", str(artifact)]):
                if run_gate(args, cmd) != 0:
                    print(f"⛔ step 13 门未过：{cmd[1]}", file=sys.stderr)
                    return 1
        if step in (4, 8, 10, 12):
            # 只审本章范围：用 extract-chapter-slice.py 生成合并切片，四个门跑切片。
            rd = run_dir(args, doc_id, step)
            rd.mkdir(parents=True, exist_ok=True)
            slice_file = rd / "chapter-slice.md"
            parts = []
            for ch in STEP_CHAPTERS[step]:
                r = subprocess.run([sys.executable, str(SLICE_TOOL), str(artifact),
                                    "--chapter", str(ch), "--stdout"],
                                   cwd=ROOT, capture_output=True)
                if r.returncode != 0:
                    print(f"⛔ step {step} 取 Ch{ch} 切片失败：{r.stderr.decode(errors='replace')[:120]}",
                          file=sys.stderr)
                    return 1
                parts.append(r.stdout.decode(errors="replace"))
            slice_file.write_text("".join(parts), encoding="utf-8")
            gates = [
                [sys.executable, str(TUTORIAL), str(slice_file)],
                ["bash", str(DOCSTYLE), "--diff-file", str(slice_file)],
                ["bash", str(DENSITY), "--components", str(slice_file)],
                [sys.executable, str(DOCCITE), str(slice_file), "--root", str(ROOT)],
            ]
            for cmd in gates:
                if run_gate(args, cmd) != 0:
                    print(f"⛔ step {step}（章切片）文档门未过：{cmd[1] if len(cmd) > 1 else cmd[0]}",
                          file=sys.stderr)
                    return 1
            # 裁决 ⑤：构件落地门——大纲声明「需要」的构件，正文必须有功能形态
            #（legacy 大纲无逐章表 → WARN 跳过）。
            _stage, _base = doc_id.split("/", 1)
            _outline = (ROOT / "rewrite-notes" / "meta" / "outline" / _stage /
                        f"{_base}-{STEP_TO_UNIT[step]}.md")
            for _ch in STEP_CHAPTERS[step]:
                _ch_slice = rd / f"landing-ch{_ch}.md"
                _r = subprocess.run([sys.executable, str(SLICE_TOOL), str(artifact),
                                     "--chapter", str(_ch), "--stdout"],
                                    cwd=ROOT, capture_output=True)
                _ch_slice.write_text(_r.stdout.decode("utf-8", errors="replace"))
                _land = subprocess.run(
                    [sys.executable, str(OUTLINE_LANDING), "--outline", str(_outline),
                     "--chapter", str(_ch), "--slice", str(_ch_slice)],
                    cwd=ROOT, capture_output=True, text=True)
                if _land.returncode != 0:
                    print(f"⛔ step {step} Ch{_ch} 构件落地门未过：{_land.stdout[:300]}",
                          file=sys.stderr)
                    return 1
            # 记录各章切片 sha，便于下游按章失效传播。
            for ch in STEP_CHAPTERS[step]:
                r = subprocess.run([sys.executable, str(SLICE_TOOL), str(artifact),
                                    "--chapter", str(ch), "--stdout"],
                                   cwd=ROOT, capture_output=True)
                if r.returncode == 0:
                    (rd / f"ch{ch}.sha").write_text(
                        hashlib.sha256(r.stdout).hexdigest() + "\n", encoding="utf-8")
        if step == 1:
            if run_gate(args, [sys.executable, str(SCOPE), str(artifact)]) != 0:
                print("⛔ scope-check 未过", file=sys.stderr)
                return 1
        if step == 2:
            if run_gate(args, [sys.executable, str(ANCHORZERO), str(artifact)]) != 0:
                print("⛔ anchor-zero-check 未过（fact 无锚点）", file=sys.stderr)
                return 1
            scope_rows = [r for r in rows if safe_int(r.get("step")) == 1
                          and r.get("doc_id") == doc_id
                          and r.get("status") in DONE_STATUSES]
            if not scope_rows or not scope_rows[0].get("artifact_path"):
                print("⛔ 缺本步文档已冻结的 step1 scope 产物；scope↔fact 对账不可跳过",
                      file=sys.stderr)
                return 1
            sc = Path(scope_rows[0]["artifact_path"])
            if run_gate(args, [sys.executable, str(SCOPE), str(sc), "--root", str(ROOT),
                               "--fact", str(artifact)]) != 0:
                print("⛔ scope↔fact 主线对账未过（step1 主线未被 fact 覆盖）", file=sys.stderr)
                return 1
    if args.reports and not getattr(args, GATE_STUB_ATTR, False):
        manifest = Path(args.manifest) if args.manifest else (
            run_dir(args, doc_id, step) / "injection.json")
        if not manifest.is_file():
            print(f"⛔ 缺注入 manifest：{manifest}", file=sys.stderr)
            return 1
        if run_gate(args, [sys.executable, str(CITATION), "--report", args.reports,
                           "--manifest", str(manifest)]) != 0:
            print("⛔ 引用作废扫描未过，拒绝冻结", file=sys.stderr)
            return 1
        rerrs = check_reports(step, Path(args.reports), artifact,
                              db=db, doc_id=doc_id, require_dispatch=require_dispatch)
        # B1：报告头写的 sha / me-plan / 派发事件里的 plan_sha 必须与当前实况一致。
        # 这一层堵的是「POLISH sha 同步时直接改报告头」与「手改 plan.artifact_sha」。
        rerrs += report_binding_errors(step, Path(args.reports), artifact,
                                       db=db, doc_id=doc_id)
        # 裁决 ②A：语义步 complete 只认 verified receipt——每个审查角色与 me
        # 的登记事件必须绑定运行时记录（--session-id 反查真 token）。
        rerrs += receipt_errors(db, doc_id, step, artifact=artifact)
        # D-06：亮红 first-class——格式合法的 UNSOUND 报告在此阻断冻结
        #（而不是被当「缺 HARD: 0」的格式错误），处置路径 = 修复后重派该角色。
        # v2 D-P0：覆盖全部亮红角色（含 step13 mapping-auditor），不只 CODE_STEPS。
        for _br in [r for r in roles_for_step(step) if r in ROLE_BRIGHT_RED]:
            _trp = Path(args.reports) / f"{_br}.md"
            if _trp.is_file() and re.search(
                    r"(?m)^(?:VERDICT\s*[:：]\s*(?:UNSOUND|FAIL)"
                    r"|STRUCTURE-VERDICT\s*[:：]\s*UNSOUND)\s*$",
                    _trp.read_text(encoding="utf-8", errors="replace")):
                rerrs.append(f"{_br}.md 亮红未处置（UNSOUND/FAIL）："
                             "修对应问题后重派该角色")
    # 作者裁决（循环语义 · 无条件执行）：这两道门不依赖 --reports，也不受
    # GATE_STUB 豁免——它们只查账本事实（finding/事件），自测必须覆盖。
    if step in REPORT_STEPS:
        _loop_errs = step_recheck_errors(db, doc_id, step, artifact)
        _loop_errs += stale_role_reports(db, doc_id, step, artifact)
        if _loop_errs:
            for e in _loop_errs:
                print(f"[FAIL] {e}", file=sys.stderr)
            return 1
    if args.reports and not getattr(args, GATE_STUB_ATTR, False):
        if rerrs:
            for e in rerrs:
                print(f"[FAIL] {e}", file=sys.stderr)
            return 1
        if step in (5, 6):
            dr = Path(args.reports) / "design-review.md"
            if dr.is_file():
                cmds = ce_evidence_commands(
                    dr.read_text(encoding="utf-8", errors="replace"))
                if cmds:
                    eerrs = replay_evidence(cmds, ROOT, timeout=600)
                    if eerrs:
                        for e in eerrs:
                            print(f"[FAIL] CE evidence: {e}", file=sys.stderr)
                        return 1
        if step == 14 and artifact is not None:
            if run_gate(args, [sys.executable, str(FINALVIEW), str(artifact),
                               "--reports", args.reports]) != 0:
                print("⛔ final-view-check 未过（六份整篇报告）", file=sys.stderr)
                return 1
    sha = sha_file(artifact) if artifact and artifact.is_file() else ""
    asha = ""
    if artifact and artifact.is_file():
        res = subprocess.run([sys.executable, str(ASSERTION), "--sha", str(artifact)],
                             cwd=ROOT, capture_output=True, text=True)
        if res.returncode == 0:
            asha = res.stdout.strip()
    # B4：空断言集（纯叙述文本）不能作为失效传播的依据，登记即拒绝。
    # 否则「整篇换掉 scope」仍会判 POLISH-ONLY（21 行存量即此）。
    # step 6 的产物是 code-freeze.json（机器清单，本就不含叙述性断言）；
    # 空断言集判红只适用于文本产物。
    if (artifact and artifact.is_file() and asha == EMPTY_ASSERTION_SHA
            and step not in CODE_STEPS):
        print(f"⛔ 产物断言集合为空（{EMPTY_ASSERTION_SHA[:12]}…）：该产物没有任何可核对的"
              f"锚点/数字/结论词，无法支持后续失效传播。请补锚点后重试（B4）",
              file=sys.stderr)
        return 1
    # 启用派发出处门的语义步先落 provisional-frozen：机械门+me 预审已过，
    # 但按 unit ratify 后才算完成；provisional 不在完成态集合内，下游自然阻断。
    final_status = ("stopped" if args.new_info_hit == "no"
                    else ("provisional-frozen" if require_dispatch else "frozen"))
    stamp = now()
    notes = cur.get("notes", "") if cur else ""
    notes = (notes + " | " if notes else "") + f"{final_status} {stamp}" + (
        "; evidence=" + ",".join(str(p.relative_to(ROOT)) if p.is_absolute()
                                 and ROOT in p.parents else str(p)
                                 for p in evidence_paths)
        if evidence_paths else "")
    sets = {"status": final_status, "sha": sha,
            "artifact_path": str(artifact) if artifact else "",
            "assertion_set_sha": asha, "new_info_hit": args.new_info_hit,
            "notes": notes}
    if step in (5, 6):
        # w4-reuse：本步代码动作落账，让「零代码改动」在账本上不可隐藏
        # （pending-review 与 status 都可见）。复用步的完整声明与锚点在冻结产物里。
        sets["code_action"] = code_action
        sets["code_action_reason"] = code_action_reason
    if final_status == "frozen":
        sets["frozen_at"] = stamp
    else:
        sets["frozen_at"] = ""   # stopped 不写冻结时间（与 process.md 一致）
    if ledger_update(db, "doc_step", {"doc_id": doc_id, "step": str(step)}, sets) != 0:
        return 1
    if step == 5:
        # step6 已合并入 step5：只留一行 merged 标记，供状态/作者终态门识别。
        _st, _d = (doc_id.split("/", 1) + [""])[:2]
        _m6 = row_for(table_rows(db, "doc_step"), doc_id, 6)
        _m6vals = {"doc_id": doc_id, "stage": _st, "doc": _d, "step": "6",
                   "unit": "code", "status": "merged", "frozen_at": "",
                   "sha": sha, "artifact_path": str(artifact) if artifact else "",
                   "assertion_set_sha": asha, "expected_new_info": "",
                   "new_info_proxy": "", "new_info_hit": "",
                   "round": cur.get("round", "") if cur else "",
                   "notes": f"merged into step5 {stamp}"}
        if _m6:
            ledger_update(db, "doc_step", {"doc_id": doc_id, "step": "6"},
                          {k: v for k, v in _m6vals.items()
                           if k not in ("doc_id", "step")})
        else:
            ledger_append(db, "doc_step", _m6vals)
    review_event(db, doc_id, step, "complete", final_status,
                 str(cp), sha_file(cp), sha)
    if final_status == "provisional-frozen" and not _SELFTEST:
        # 裁决 ⑦：作者 checkpoint——案件卷+报告指针落索引，作者想看时一眼可及。
        # 反馈通道 = 既有 finding 子命令（author 权威，进零欠账门）。
        _case = run_dir(args, doc_id, step) / f"case-{step:02d}.md"
        _cp_dir = run_dir(args, doc_id, step) / "reports"
        CHECKPOINT_INDEX.parent.mkdir(parents=True, exist_ok=True)
        _first = not CHECKPOINT_INDEX.is_file()
        with CHECKPOINT_INDEX.open("a", encoding="utf-8") as _f:
            if _first:
                _f.write("# 作者 checkpoint 索引（想看时一眼可及；不看无成本；"
                         "反馈：workflow-run finding --author-evidence <session:…>）\n")
            _f.write(f"- {stamp} | {doc_id} step {step}（{STEP_NAMES.get(step, '')}）"
                     f"| 案件卷：{_case} | 报告目录：{_cp_dir}\n")
    label = {"stopped": "STOPPED", "provisional-frozen": "PROVISIONAL-FROZEN"}.get(
        final_status, "FROZEN")
    print(f"{label} {doc_id} step {step} — {STEP_NAMES.get(step, '')} "
          f"(unit={cur.get('unit','')}, hit={args.new_info_hit}, sha={sha[:12] or '-'})")
    return 0


def cmd_migrate_legacy(args) -> int:
    """裁决 ⑨（选A）：legacy frozen → legacy-frozen 一次性迁移 + 占位 finding 清理。

    - 无 verified receipt 的 frozen 步 → legacy-frozen（诚实：账本不再声称
      旧快照是「已完成」；重跑时 --reopen 逐个取代）。
    - doc_id 不在 doc_step 的占位 open finding → historical（对零欠账门本就
      不可见，账面如实）。
    - 幂等：重复执行无副作用。
    """
    db = Path(args.db)
    rows = table_rows(db, "doc_step")
    events = table_rows(db, "review_event")
    migrated = 0
    for r in rows:
        if r.get("status") != "frozen":
            continue
        doc_id, step = r.get("doc_id", ""), safe_int(r.get("step", 0))
        has_verified = False
        if step in REPORT_STEPS:
            for role in list(roles_for_step(step)) + ["me-agent"]:
                evs = [e for e in events
                       if e.get("review_type") == "dispatch-result"
                       and e.get("doc_id") == doc_id and str(e.get("seq")) == str(step)
                       and e.get("reviewer") == role and e.get("status") == "completed-pass"
                       and "evidence=verified" in (e.get("notes") or "")]
                if evs:
                    has_verified = True
                    break
        if has_verified:
            continue
        # C-2 P1（TOCTOU）：快照读 frozen 后，另一 agent 可能已把该行推进到
        # provisional-frozen——where 带 status 前置做条件更新，无匹配即不写。
        if ledger_update(db, "doc_step",
                         {"doc_id": doc_id, "step": str(step), "status": "frozen"},
                         {"status": "legacy-frozen"}) != 0:
            continue
        migrated += 1
    doc_ids = {r.get("doc_id") for r in rows}
    hist = 0
    for f in table_rows(db, "finding"):
        if (f.get("status") == "open" and f.get("doc_id") not in doc_ids):
            ledger_update(db, "finding", {"finding_id": f.get("finding_id", "")},
                          {"status": "historical"})
            hist += 1
    print(f"migrate-legacy：frozen → legacy-frozen {migrated} 步；"
          f"占位 open finding → historical {hist} 条")
    return 0


def cmd_status(args) -> int:
    db = Path(args.db)
    rows = table_rows(db, "doc_step")
    if args.doc:
        _, _, doc_id = doc_identity(args, db)
        rows = [r for r in rows if r.get("doc_id") == doc_id]
    print(f"{'doc_id':<42} {'step':>4} {'unit':<6} {'status':<12} {'hit':<8} {'round':>5} frozen_at")
    for r in sorted(rows, key=lambda x: (x.get("doc_id", ""), safe_int(x.get("step")))):
        print(f"{(r.get('doc_id') or ''):<42} {(r.get('step') or ''):>4} "
              f"{(r.get('unit') or ''):<6} {(r.get('status') or ''):<12} "
              f"{(r.get('new_info_hit') or ''):<8} {(r.get('round') or ''):>5} "
              f"{(r.get('frozen_at') or '')}")
    if args.doc:
        _, _, doc_id = doc_identity(args, db)
        ev = [r for r in table_rows(db, "review_event")
              if r.get("doc_id") == doc_id and r.get("review_type") == "author-read"]
        if ev:
            print(f"AUTHOR-READ: {ev[-1].get('status','')}（{ev[-1].get('report_path','')}）")
        else:
            print("AUTHOR-READ: -")
        # D-R1 ①：漂移可见性并入 status——冻结 sha 与当前文件 sha 不符即告警，
        # 不再只在终态门暴露。这是「当前文档 sha vs 14 步 sha」的最小总览。
        drift = []
        for r in rows:
            art = r.get("artifact_path") or ""
            want = r.get("sha") or ""
            if not art or not want:
                continue  # reopen/未完成步的 artifact_path 可为空，跳过（不崩溃）。
            ap = Path(art)
            if not ap.is_absolute():
                ap = ROOT / ap  # 与 _fresh_report_event 同口径：按 ROOT 解析，不依赖 cwd。
            if ap.is_file() and sha_file(ap) != want:
                drift.append(f"step {r.get('step')}")
        if drift:
            print(f"[DRIFT] 冻结 sha 与当前文件不符：{', '.join(drift)}"
                  "（内容已变须 re-open 重冻并重派发，否则终态门不可达）")
        # 终态证据计数摘要（按完成态分别计数，避免「全 frozen」的完成假象）。
        n_open = sum(1 for f in table_rows(db, "finding")
                     if f.get("doc_id") == doc_id and f.get("status") == "open")
        d_ev = [e for e in table_rows(db, "review_event") if e.get("doc_id") == doc_id]
        n_disp = sum(1 for e in d_ev if e.get("review_type") == "dispatch-result")
        n_me = sum(1 for e in d_ev if e.get("reviewer") == "me-agent")
        print(f"终态证据：open finding={n_open} dispatch-result={n_disp} me-agent={n_me}"
              "（author-read 须 14 步完成 + open=0 + 派发/me 齐备）")
        # w4-ev2：完成语义按事件口径显示——「作者签过」数 unit-ratify.reviewer=
        # ratified-by-author 的事件覆盖，不再维护 verified 状态。
        n_wai = sum(1 for r in rows if r.get("status") == "completed-waived")
        n_old = sum(1 for r in rows if r.get("status") in ("frozen", "legacy-frozen"))
        n_prov = sum(1 for r in rows if r.get("status") == "provisional-frozen")
        n_signed = sum(1 for e in d_ev if e.get("review_type") == "unit-ratify"
                       and e.get("reviewer") == "ratified-by-author")
        print(f"完成语义：waived={n_wai} legacy={n_old} "
              f"provisional={n_prov} author-signed-events={n_signed}"
              + ("（亲签以事件为准）" if n_wai else ""))
        if CHECKPOINT_INDEX.is_file():
            _n_cp = sum(1 for _ln in CHECKPOINT_INDEX.read_text(encoding="utf-8")
                        .splitlines() if _ln.startswith("- "))
            print(f"checkpoint 可看：{_n_cp} 处（{CHECKPOINT_INDEX}）")
        elif any(safe_int(r.get("step", 0)) in REPORT_STEPS for r in rows):
            # C-2 P2：tmp/ 被整目录清理后审计链静默丢失——至少说一声。
            print("checkpoint 索引不存在（tmp/ 可能已被清理；既往索引不可恢复）")
        _v, _lf, _sem = verified_step_count(db, doc_id)
        print(f"v4.1 完成度（verified receipt 口径）：{_v}/{_sem} 语义步"
              f"（legacy-frozen {_lf}——重跑逐个取代）")
    return 0


def cmd_pending_review(args) -> int:
    """作者早上一屏看全：哪些步骤待追认、每步的判词/产物/责任方（R3）。

    只读，不需要令牌（读不改变任何状态）。
    """
    db = Path(args.db)
    rows = table_rows(db, "doc_step")
    want = {"provisional-frozen", "completed-waived"}
    # w4-ev2：已被作者亲签事件覆盖的步骤出队（状态可仍是 waived——状态是账面，
    # 「作者签过」以 ratified-by-author 事件为准）。
    signed = {(e.get("doc_id", ""), s.strip())
              for e in table_rows(db, "review_event")
              if e.get("review_type") == "unit-ratify"
              and e.get("reviewer") == "ratified-by-author"
              for s in str(e.get("notes", "")).split(";")[0]
              .replace("steps=", "").split(",")}
    pend = [r for r in rows if r.get("status") in want
            and (r.get("doc_id", ""), str(r.get("step", ""))) not in signed]
    if args.doc:
        _, _, doc_id = doc_identity(args, db)
        pend = [r for r in pend if r.get("doc_id") == doc_id]
    if not pend:
        print("PENDING-REVIEW: 无（没有 provisional-frozen / completed-waived 的步骤）")
        return 0
    pend.sort(key=lambda r: (r.get("doc_id", ""), safe_int(r.get("step"))))
    print(f"PENDING-REVIEW: {len(pend)} 步代签放行记录（可查阅/可推翻/可无视；"
          "作者阅读自由——checkpoint 想看就看）")
    print(f"{'doc':38s} {'st':>3s} {'unit':6s} {'状态':18s} {'me':9s} 产物")
    by_unit: dict[tuple[str, str], list[dict]] = {}
    for r in pend:
        doc_id = r.get("doc_id", "")
        step = str(r.get("step", ""))
        vs = _me_verdicts(db, doc_id, step, str(r.get("sha", "") or ""))
        if vs:
            v = vs[-1]
        elif _me_verdict_history(db, doc_id, step):
            v = "(旧判决，需重派)"
        else:
            v = "(缺)"
        art = r.get("artifact_path", "")
        print(f"{doc_id[:38]:38s} {step:>3s} {str(r.get('unit','')):6s} "
              f"{str(r.get('status','')):18s} {v:9s} "
              f"{Path(art).name if art else '-'}")
        by_unit.setdefault((doc_id, str(r.get("unit", ""))), []).append(r)
    print("按 unit 追认（一条命令一批）：")
    for (doc_id, unit), rs in sorted(by_unit.items()):
        steps = ",".join(str(x.get("step")) for x in rs)
        q = _delegated_queue_path(doc_id, unit, db)
        digest_src = f"{doc_id}|{unit}|" + ",".join(
            f"{r['step']}:{r.get('sha', '')}" for r in sorted(rs, key=lambda x: x["step"]))
        if all(str(x.get("status")) == "completed-waived" for x in rs):
            # F1-E：waived 只能由作者亲签升级，不能再用 --delegated。
            print(f"  {doc_id} unit {unit}（step {steps}）【代签放行记录——作者可查阅/可推翻】")
            print(f"    作者确认后：workflow-run ratify --doc {doc_id} --stage "
                  f"{doc_id.split('/')[0]} --unit {unit} "
                  f"--author-evidence 'session:<msg-id>'（须含本次操作摘要串）")
            print(f"    （本夜摘要串，供事后审计：{digest_src}）")
        else:
            print(f"  {doc_id} unit {unit}（step {steps}）【待 me 代签推进】")
            print(f"    workflow-run ratify --doc {doc_id} --stage {doc_id.split('/')[0]} "
                  f"--unit {unit} --delegated")
        if q.is_file():
            print(f"    清单：{q}")
    print()
    print("推翻某步：workflow-run start --doc <doc> --stage <stage> --step <N> "
          "--reopen --reason <理由>")
    return 0


def cmd_next(args) -> int:
    db = Path(args.db)
    _, _, doc_id = doc_identity(args, db)
    rows = [r for r in table_rows(db, "doc_step") if r.get("doc_id") == doc_id]
    frozen = {safe_int(r["step"]) for r in rows if r.get("status") in DONE_STATUSES}
    for step in range(1, 15):
        if step not in frozen:
            print(step)
            return 0
    print("DONE")
    return 0


def cmd_invalidate(args) -> int:
    db = Path(args.db)
    if args.code_path:
        result = affected(db, args.code_path, None, None)
        pairs = [(x["doc_id"], safe_int(x["step"])) for x in result["affected"]]
    else:
        if not args.doc or args.step is None:
            print("⛔ invalidate 需要 --code-path 或 --doc + --step", file=sys.stderr)
            return 2
        _, _, doc_id = doc_identity(args, db)
        row = row_for(table_rows(db, "doc_step"), doc_id, args.step)
        if row and row.get("artifact_path") and row.get("assertion_set_sha"):
            p = Path(row["artifact_path"])
            if p.is_file():
                cur = subprocess.run([sys.executable, str(ASSERTION), "--sha", str(p)],
                                     cwd=ROOT, capture_output=True, text=True)
                cur_asha = cur.stdout.strip() if cur.returncode == 0 else ""
                # B4：空断言集不可作为 POLISH-ONLY 依据。
                # 空集与空集恒等，导致「整篇换掉 scope」也判纯润色（21 行存量即此）。
                if cur_asha == EMPTY_ASSERTION_SHA:
                    print(f"⛔ 断言集合为空（{EMPTY_ASSERTION_SHA[:12]}…）：无法判定是否纯润色，"
                          f"按实质变更处理（B4）", file=sys.stderr)
                elif cur_asha and cur_asha == row["assertion_set_sha"]:
                    print(f"POLISH-ONLY {doc_id} step {args.step}: 断言集合未变，不失效")
                    return 0
        result = affected(db, None, doc_id, args.step)
        pairs = [(doc_id, args.step)]
        pairs += [(doc_id, s) for s in result["affected_steps"]]
    ts = now()
    for doc_id, step in sorted(set(pairs)):
        row = row_for(table_rows(db, "doc_step"), doc_id, step)
        # P1-A修复（轨迹 02-higher-half-kernel 阶段A一致性审查 P1-2）：provisional-frozen
        # 处于 complete 与 ratify 之间，原先不在 invalidate 范围——代码/产物在这条窗口
        # 变动时该步不会被 stale，ratify 直接放行。纳入失效范围，gate 更严不放宽。
        if row and row.get("status") in (*DONE_STATUSES, "in-progress", "provisional-frozen"):
            ledger_update(db, "doc_step", {"doc_id": doc_id, "step": str(step)},
                          {"status": "stale", "notes": f"invalidated {ts}"})
    if args.code_path:
        for r in table_rows(db, "code_file"):
            if r.get("path") == args.code_path:
                ledger_update(db, "code_file", {"path": args.code_path},
                              {"sha": "", "frozen_at": ""})
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def freeze_integrity_errors(artifact: Path | None) -> list[str]:
    """P1-5（loop3 冷读）：code-freeze.json 完整性对账——aggregate 可由条目
    重算、每个条目的 sha 与磁盘当前内容一致。堵「冻结文件被手改」与
    「收敛期改了代码还拿旧冻结当本步产物（三报告走 carried）」两条通道。

    注意：本函数曾被同名旧版（fail-open：产物缺失返回空错误）静默覆盖，
    7769027cc 的 fail-closed 修复实际未生效。删除重复定义后此处是唯一真源；
    self-test 直接断言 None/缺失产物必须报错，并扫描模块级重复定义。"""
    errs: list[str] = []
    if artifact is None:
        return ["C1：无冻结产物（无法校验完整性）"]
    if not artifact.is_file():
        return [f"C1：冻结产物不存在：{artifact}"]
    try:
        data = json.loads(artifact.read_text(encoding="utf-8"))
    except Exception as e:
        return [f"C1：冻结产物非法 JSON：{e}"]
    files = data.get("files", [])
    agg_calc = hashlib.sha256("\n".join(
        f"{f.get('path', '')}\t{f.get('sha', '')}"
        for f in sorted(files, key=lambda x: str(x.get("path", "")))
    ).encode("utf-8")).hexdigest() if files else ""
    if files and agg_calc != str(data.get("aggregate_sha", "")):
        errs.append("C1：code-freeze.json 的 aggregate_sha 与条目重算不符"
                    "（冻结文件被手改）")
    for f in files:
        fp = Path(str(f.get("path", "")))
        if not fp.is_absolute():
            fp = ROOT / fp
        if not fp.is_file() or sha_file(fp) != str(f.get("sha", "")):
            errs.append(f"C1：冻结条目与磁盘不符：{f.get('path', '')}；先重跑 freeze-code")
    return errs


def code_step_evidence(db: Path, doc_id: str, step: int,
                       paths: list[str], artifact: Path | None = None
                       ) -> tuple[list[str], str, str]:
    """C1：代码步必须有本步窗口内的真实提交。没有任何豁免。

    实测历史：D02–D12 的 step5 中位耗时 1 秒、27 个注册文件里 23 个在窗口内
    零提交——「登记即产出」。旧实现开了一条 `code_step_action=reuse` 的口子
    （零改动 + reason + anchor 即可通过），实测 D01 step5 正是这样过的：
    三角色照着既有代码审一遍、SOUND、冻结。作者裁定 reuse 必须删除——
    它唯一的功能是给「本步没干活」发合法通行证。

    判据（唯一）：每个文件在本步 started 之后有触及它的 commit。
    任何文件没有 → 拒绝。要复用既有代码的正确做法是 `git commit --allow-empty`
    之外的显式记录：本步确实无代码可写时，**不应开 step5**，而应在 step 之前
    把这类情况裁掉（scope 阶段）。workflow 不接受「本步零产出但通过」。

    返回 (errs, code_action, code_action_reason)：通过时为 ("new", "")。
    """
    errs: list[str] = []
    if not paths:
        return ["C1：代码步没有注册任何代码文件"], "new", ""
    rows = table_rows(db, "doc_step")
    row = row_for(rows, doc_id, step) or {}
    m = re.search(r"started\s+([\dT:+\-]+)", str(row.get("notes", "")))
    started = m.group(1) if m else ""
    if not started:
        return ["C1：缺本步 started 时间（doc_step.notes），无法界定代码改动窗口"], "", ""
    for raw in paths:
        p = Path(raw) if Path(raw).is_absolute() else ROOT / raw
        rel = str(p.relative_to(ROOT)) if ROOT in p.resolve().parents else str(p)
        out = subprocess.run(["git", "log", "--oneline", "-1", f"--since={started}",
                              "--", rel], cwd=ROOT, capture_output=True,
                             text=True).stdout.strip()
        if out:
            continue
        errs.append(f"C1：{rel} 在本步窗口内（since {started}）没有任何提交——"
                    "代码步必须产出真实代码（reuse 已删除，无豁免）")
    return errs, "new", ""


def cmd_freeze_code(args) -> int:
    db = Path(args.db)
    _, _, doc_id = doc_identity(args, db)
    step = int(getattr(args, "step", 0) or 6)
    paths: list[str] = list(args.code_file)
    if args.related_code:
        rf = Path(args.related_code)
        if not rf.is_absolute():
            rf = ROOT / rf
        if not rf.is_file():
            print(f"⛔ 缺 related-code 清单：{rf}", file=sys.stderr)
            return 2
        for line in rf.read_text(encoding="utf-8").splitlines():
            s = line.split("#", 1)[0].strip()
            if s:
                paths.append(s)
    if not paths:
        print("⛔ freeze-code 需要 --code-file 或 --related-code", file=sys.stderr)
        return 2
    ts = now()
    # 修复：code_file 唯一键为 (path, doc_id)，多篇可共用同一代码文件而各自冻结。
    existing = {(r["path"], r.get("doc_id", "")): r for r in table_rows(db, "code_file")}
    n = 0
    frozen_files: list[dict[str, str]] = []
    for raw in paths:
        p = Path(raw) if Path(raw).is_absolute() else ROOT / raw
        if not p.is_file():
            print(f"⛔ 代码文件不存在：{raw}", file=sys.stderr)
            return 2
        # D-06c（loop3 交叉评审）：冻结须在提交之后——已跟踪文件有未提交改动
        # 即拒（否则「改代码→重跑 freeze-code」可洗白漂移）。未跟踪文件
        # （新文件/self-test 夹具）不受此约束。
        if subprocess.run(["git", "ls-files", "--error-unmatch", raw],
                          cwd=ROOT, capture_output=True).returncode == 0:
            st = subprocess.run(["git", "status", "--porcelain", "--", raw],
                                cwd=ROOT, capture_output=True, text=True).stdout.strip()
            if st:
                print(f"⛔ freeze-code：{raw} 有未提交改动；先提交再冻结"
                      "（冻结是已提交状态的指纹，不是工作树的）", file=sys.stderr)
                return 2
        sha = sha_file(p)
        lastc = subprocess.run(["git", "log", "--format=%H", "-1", "--", raw],
                               cwd=ROOT, capture_output=True, text=True).stdout.strip()
        entry: dict[str, str] = {"path": raw, "sha": sha, "last_commit": lastc}
        frozen_files.append(entry)
        if (raw, doc_id) in existing:
            ledger_update(db, "code_file", {"path": raw, "doc_id": doc_id},
                          {"sha": sha, "frozen_at": ts, "test_frozen_at": ts})
        else:
            ledger_append(db, "code_file", {
                "path": raw, "sha": sha, "frozen_at": ts, "test_frozen_at": ts,
                "doc_id": doc_id, "step": str(step)})
        n += 1
    frozen_files.sort(key=lambda x: x["path"])
    agg = hashlib.sha256(
        "\n".join(f"{x['path']}\t{x['sha']}" for x in frozen_files).encode("utf-8")
    ).hexdigest()
    rd = run_dir(args, doc_id, step)
    rd.mkdir(parents=True, exist_ok=True)
    (rd / "code-freeze.json").write_text(json.dumps({
        "doc_id": doc_id, "files": frozen_files, "aggregate_sha": agg,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"FREEZE-CODE {doc_id} step {step}: {n} files → {rd / 'code-freeze.json'}")
    return 0


def cmd_link_code(args) -> int:
    db = Path(args.db)
    _, _, doc_id = doc_identity(args, db)
    if not args.code_path:
        print("⛔ link-code 需要 --code-path", file=sys.stderr)
        return 2
    p = Path(args.code_path) if Path(args.code_path).is_absolute() else ROOT / args.code_path
    if not p.is_file():
        print(f"⛔ 代码文件不存在：{args.code_path}", file=sys.stderr)
        return 2
    ledger_append(db, "doc_code_ref", {
        "doc_id": doc_id, "step": str(args.step), "code_path": args.code_path,
        "symbol": args.symbol or "", "relation": args.relation or "reads"})
    print(f"LINK {doc_id} step {args.step} -> {args.code_path}:{args.symbol}")
    return 0


def finding_schema_errors(db: Path, doc_id: str, step: str) -> list[str]:
    """B5：finding 的 doc_id/step 必须能被阻断逻辑消费。

    存量 53 条 open 全部写成 `01-stage-kernel/01-stage-kernel` 这类占位值，
    而阻断逻辑按 `f.doc_id == doc_id` 过滤 → 0 条生效。写入时就该拦住。
    """
    errs: list[str] = []
    known = {r.get("doc_id", "") for r in table_rows(db, "doc_step")}
    if doc_id not in known:
        errs.append(f"B5：doc_id={doc_id!r} 不是任何真实 doc（阻断逻辑永远看不到这条）")
    s = str(step or "").strip()
    if not s:
        errs.append("B5：finding.step 不能为空（零欠账检查按 (doc_id, step) 过滤）")
    elif s not in {"1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12",
                   "13", "14", "post-14"}:
        errs.append(f"B5：finding.step={s!r} 非法（须 1..14 或 post-14）")
    return errs


def cmd_finding(args) -> int:
    db = Path(args.db)
    _, _, doc_id = doc_identity(args, db)
    if not args.id:
        print("⛔ finding 需要 --id", file=sys.stderr)
        return 2
    errs = finding_schema_errors(db, doc_id, str(args.step or ""))
    if errs:
        for e in errs:
            print(f"⛔ {e}", file=sys.stderr)
        return 2
    existing = [r for r in table_rows(db, "finding") if r.get("finding_id") == args.id]
    status = str(args.status or "open")
    if status not in ("open", "closed", "author-deferred"):
        print("⛔ finding 状态只有 open / closed / author-deferred；"
              "rejected/historical/deferred-*/delegated 已删除", file=sys.stderr)
        return 2
    if bool(getattr(args, "delegated", False)):
        print("⛔ finding 不接受 --delegated；delegated 关闭/豁免已删除。"
              "关闭必须原角色在新 artifact sha 上复验；豁免必须作者亲签。",
              file=sys.stderr)
        return 2
    sev = str(args.severity or (existing[0].get("severity") if existing else "P2"))
    if (existing and args.severity
            and str(args.severity) != str(existing[0].get("severity", ""))
            and status != "author-deferred"):
        print("⛔ severity 不能借 open/closed 修改；降级只能作者 author-deferred",
              file=sys.stderr)
        return 2
    ev_raw = str(args.evidence or "").strip()
    if status == "closed":
        ev_txt = re.sub(r"\s+", "", ev_raw)
        if (len(ev_txt) < 20 or FINDING_CLOSE_EMPTY_RE.search(ev_raw)
                or not FINDING_CLOSE_EVIDENCE_RE.search(ev_raw)
                or not re.search(r"(?:fixed_sha|commit)\s*[:=]\s*[0-9a-f]{7,64}",
                                 ev_raw, re.I)):
            print("⛔ closed 需实质修复证据：≥20 字符、含可复核形态，且带 "
                  "fixed_sha=<新产物 sha> 或 commit:<hash>", file=sys.stderr)
            return 2
    elif status == "author-deferred":
        ev_txt = re.sub(r"\s+", "", ev_raw)
        if len(ev_txt) < 20 or not str(args.defer_until or "").strip() \
                or not str(args.defer_consequence or "").strip():
            print("⛔ author-deferred 需 ≥20 字符理由 + defer-until + "
                  "defer-consequence", file=sys.stderr)
            return 2
        digest_src = f"{args.id}|{doc_id}|{args.step}|author-deferred|{sev}"
        ev_ok, ev_why = author_evidence_ok(
            getattr(args, "author_evidence", "") or "", doc_id,
            str(args.step or ""), digest=digest_src)
        if not ev_ok:
            print(f"⛔ author-deferred 只有作者亲签能授权（{ev_why}）；"
                  f"摘要串：{digest_src}", file=sys.stderr)
            return 2
    elif existing and not ev_raw:
        ev_raw = str(existing[0].get("evidence", "") or "")
    row = {
        "finding_id": args.id, "doc_id": doc_id, "step": str(args.step or ""),
        "severity": sev, "rule": args.rule, "location": args.location,
        "evidence": ev_raw,
        "status": status,
        "decision_id": args.decision_id or "",
        "defer_until": (args.defer_until or "") if status == "author-deferred" else "",
        "defer_consequence": ((args.defer_consequence or "")
                              if status == "author-deferred" else ""),
    }
    if existing:
        if ledger_update(db, "finding", {"finding_id": args.id}, row) != 0:
            return 1
    else:
        if ledger_append(db, "finding", row) != 0:
            return 1
    print(f"FINDING {args.id} {args.status} {doc_id} step {args.step}")
    return 0


def author_read_blockers(db: Path, doc_id: str) -> list[str]:
    """作者阅读是最终终态：14 步全部完成、全严重级 open=0、各语义步真实派发与 me 预审齐备。

    任何一步未达成都禁止登记 PASS/VETO——作者不为半成品阅读，这是作者 2026-11-26 裁决。
    """
    errs: list[str] = []
    rows = [r for r in table_rows(db, "doc_step") if r.get("doc_id") == doc_id]
    by_step = {int(r["step"]): r for r in rows if str(r.get("step", "")).isdigit()}
    for n in range(1, 15):
        r = by_step.get(n)
        if not r:
            errs.append(f"step {n} 无记录")
        elif r.get("status") not in DONE_STATUSES and not (
                n == 6 and r.get("status") == "merged"):
            errs.append(f"step {n} 状态={r.get('status')}（须 frozen / completed-waived；"
                        f"provisional-frozen=未追认）")
    for f in table_rows(db, "finding"):
        if f.get("doc_id") != doc_id:
            continue
        if not finding_resolved(f):
            errs.append(f"未解决 finding（{f.get('status')}）"
                        f"{f.get('severity')}：{f.get('finding_id')}")
    events = [r for r in table_rows(db, "review_event") if r.get("doc_id") == doc_id]
    # F1-D：作者 VETO sticky——同 doc_sha 下最后一条 author-read 为 VETO 即拦。
    doc_path = ROOT / "rewrite-notes" / f"{doc_id}.md"
    cur_sha = sha_file(doc_path) if doc_path.is_file() else ""
    reads = [e for e in events if e.get("review_type") == "author-read"
             and (not cur_sha or str(e.get("doc_sha", "")) == cur_sha)]
    reads.sort(key=lambda e: str(e.get("review_id", "")))
    if reads and reads[-1].get("status") == "VETO":
        errs.append(f"作者 VETO 未撤销：{reads[-1].get('review_id')}")
    for n in sorted(REPORT_STEPS):
        step_sha = str(by_step.get(n, {}).get("sha", ""))
        # W-R2 ①：与 cmd_ratify 同口径 sticky BLOCK——任一 fresh BLOCK/ESCALATE 即拦，
        # 后写 PROCEED 不能覆盖（旧实现用 _me_verdict 末条，可被 append 伪造骗过）。
        verdicts = _me_verdicts(db, doc_id, str(n), step_sha)
        if not verdicts:
            errs.append(f"step {n} 缺绑定当前产物的 me 预审 verdict")
        else:
            sticky = next((v for v in reversed(verdicts) if v in ("BLOCK", "ESCALATE")), "")
            if sticky:
                errs.append(f"step {n} me verdict={sticky}")
        roles = roles_for_step(n)
        for role in roles:
            # 派发回报必须绑定当前 step sha、报告文件仍在且 sha 未变（防旧证据复活）。
            ok = any(e.get("review_type") == "dispatch-result"
                     and str(e.get("seq")) == str(n)
                     and e.get("reviewer") == role
                     and e.get("status") == "completed-pass"
                     and _fresh_report_event(e, step_sha)
                     for e in events)
            if not ok:
                errs.append(f"step {n} 角色 {role} 缺绑定当前产物的真实派发回报")
    return errs


def cmd_author_read_eligibility(args) -> int:
    """终态资格查询。作者亲签用 --author-evidence；me-agent 代查用 --delegated（只读）。"""
    db = Path(args.db)
    _, _, doc_id = doc_identity(args, db)
    author_evidence = (getattr(args, "author_evidence", "") or "").strip()
    delegated = bool(getattr(args, "delegated", False))
    if not author_evidence and not delegated:
        print("⛔ author-read-eligibility 需要 --author-evidence（作者）或 --delegated（只读自查）",
              file=sys.stderr)
        return 2
    if author_evidence:
        ev_ok, ev_why = author_evidence_ok(author_evidence, doc_id)
        if not ev_ok:
            print(f"⛔ --author-evidence 校验失败：{ev_why}", file=sys.stderr)
            return 2
    errs = author_read_blockers(db, doc_id)
    # X 口径（裁决 ⑧⑨）：skip-audit 降为信息输出——legacy 历史告警不阻断作者
    # 阅读（作者看不看是自由）；结构性硬错由 author_read_blockers 本身承担。
    alarm = subprocess.run([sys.executable, str(ROOT / "tools" / "skip-audit.py"),
                            "--db", str(db), "--json"],
                           cwd=ROOT, capture_output=True, text=True)
    # v2 HungerG-8 收口：X 口径下作者阅读是自由——skip-audit 全部输出
    #（含结构性 legacy 欠账）只是信息；结构性消费面 = publish-gate（有 baseline 豁免）。
    if alarm.returncode == 0:
        try:
            res = json.loads(alarm.stdout)
            n_all = res.get("total_alarms", 0) + sum(res.get("_informational", {}).values())
            if n_all:
                print(f"[INFO] skip-audit 告警 {n_all} 项（X：作者阅读自由，不阻断；"
                      "结构性项在 publish-gate 消费）")
        except Exception:
            pass
    if errs:
        print(f"⛔ {doc_id} 未达作者阅读终态（{len(errs)} 项）")
        # D-R1 ②：删 errs[:40] 截断——分类计数完整，明细设上限防 O(n) 输出爆炸。
        _print_blockers(errs)
        return 1
    print(f"AUTHOR-READ ELIGIBLE {doc_id}: 14 步全部完成、全严重级 open=0、派发与预审齐备")
    return 0


def _print_blockers(errs: list[str], stream=None, detail_limit: int = 60) -> None:
    """D-R1 对抗复验：统一分类计数 + 明细上限（防 O(n) 输出爆炸），两消费方共用。"""
    out = stream or sys.stdout
    cats = {"finding": 0, "派发": 0, "me": 0, "状态": 0, "其他": 0}
    for e in errs:
        if e.startswith("open finding") or e.startswith("未批准延期"):
            cats["finding"] += 1
        elif "真实派发回报" in e:
            cats["派发"] += 1
        elif "me" in e:
            cats["me"] += 1
        elif e.startswith("step ") and "状态" in e:
            cats["状态"] += 1
        else:
            cats["其他"] += 1
    print("分类：" + " ".join(f"{k}={v}" for k, v in cats.items()), file=out)
    for e in errs[:detail_limit]:
        print(f"[BLOCK] {e}", file=out)
    if len(errs) > detail_limit:
        print(f"... 另有 {len(errs) - detail_limit} 项（已按分类计数汇总）", file=out)


def cmd_author_read(args) -> int:
    db = Path(args.db)
    _, _, doc_id = doc_identity(args, db)
    blockers = author_read_blockers(db, doc_id)
    # A-7 + X 口径：skip-audit 结果作为信息随 blockers 输出——legacy 历史告警
    # 不阻断作者阅读（作者看不看是自由）；结构性硬错由 author_read_blockers 承担。
    alarm = subprocess.run([sys.executable, str(ROOT / "tools" / "skip-audit.py"),
                            "--db", str(db), "--json"],
                           cwd=ROOT, capture_output=True, text=True)
    if alarm.returncode == 0:
        try:
            info = json.loads(alarm.stdout).get("_informational", {})
            n_info = sum(info.values())
            if n_info:
                print(f"[INFO] skip-audit 历史信息 {n_info} 项（不阻断）")
        except Exception:
            pass
    if blockers:
        print(f"⛔ 拒绝登记 author-read：{doc_id} 未达终态（{len(blockers)} 项）；"
              "作者只在 14 步收敛、报告齐备后才阅读", file=sys.stderr)
        _print_blockers(blockers, sys.stderr)
        return 2
    # A4：作者亲签须 best-effort 证据；git config 字符串不再接受。
    author_evidence = (getattr(args, "author_evidence", "") or "").strip()
    if not author_evidence:
        print("⛔ author-read 需要 --author-evidence（session:<message-id>，须含本次操作摘要串）",
              file=sys.stderr)
        return 2
    digest_src = f"{doc_id}|author-read|{args.result}"
    ev_ok, ev_why = author_evidence_ok(author_evidence, doc_id, str(args.result),
                                       digest=digest_src)
    if not ev_ok:
        print(f"⛔ --author-evidence 校验失败：{ev_why}"
              "（需有效作者证据：session:<message-id>，须含本次操作摘要串）", file=sys.stderr)
        return 2
    if args.result in ("pass", "veto") and not str(args.note).strip():
        print("⛔ author-read pass/veto 必须带非空 --note（读者记录）", file=sys.stderr)
        return 2
    doc_path = ROOT / "rewrite-notes" / f"{doc_id}.md"
    doc_sha = sha_file(doc_path) if doc_path.is_file() else ""
    note = Path(args.note) if args.note else None
    if note and not note.is_absolute():
        note = ROOT / note
    if note and not note.is_file():
        print(f"⛔ note 不存在：{note}", file=sys.stderr)
        return 2
    if note and not note.read_text(encoding="utf-8", errors="replace").strip():
        print(f"⛔ note 为空：{note}", file=sys.stderr)
        return 2
    if note:
        note_text = note.read_text(encoding="utf-8", errors="replace")
        # 「作者读了」的证据是读者记录本身：拒模板句与空洞串（SEAM 模板句同款教训）。
        if len(re.sub(r"\s+", "", note_text)) < 30 or AUTHOR_NOTE_EMPTY_RE.search(note_text):
            print("⛔ note 不构成读者记录：须 ≥30 字符的实质阅读记录，"
                  "不得只有「已读/没问题」类模板句", file=sys.stderr)
            return 2
    note_sha = sha_file(note) if note else ""
    ts = now()
    ledger_append(db, "review_event", {
        "review_id": f"AUTHOR-READ-{doc_id}-{ts}".replace("/", "_"),
        "doc_id": doc_id, "edition": "workflow-v4", "round": "", "review_type": "author-read",
        "unit_ids": "", "reviewer": "ratified-by-author", "target_commit": "",
        "doc_sha": doc_sha,
        "report_path": str(note or ""), "report_sha": note_sha,
        "status": args.result.upper(), "seq": "post-14", "unit_sha": "",
    })
    if args.result == "veto":
        ledger_append(db, "finding", {
            "finding_id": f"AUTHOR-VETO-{doc_id}-{ts}".replace("/", "_"),
            "doc_id": doc_id, "step": "post-14", "severity": "P0", "rule": "author-read",
            "location": "", "evidence": str(note or "author veto"), "status": "open",
            "decision_id": "", "defer_until": "", "defer_consequence": "",
        })
    print(f"AUTHOR-READ {doc_id}: {args.result.upper()}"
          + ("（已登记 open P0，不得出版）" if args.result == "veto" else ""))
    return 0


def _step_artifact(args, doc_id: str, step: int) -> Path | None:
    raw = getattr(args, "artifact", "") or ""
    if raw:
        return Path(raw)
    rows = table_rows(Path(args.db), "doc_step")
    r = row_for(rows, doc_id, step)
    if r and r.get("artifact_path"):
        return Path(r["artifact_path"])
    return None


PROBE_FIELDS = {
    "beginner-me": "未读懂处", "editor": "可删句", "navigator": "跳读点",
    "reference": "缺数字", "instructional": "未落地前置", "g18": "会困惑",
    # w4-code-review：三对抗角色探针（与文档六探针互斥）。
    "code-correctness": "反例", "test-audit": "变异", "design-subtraction": "删法",
    # 裁决 ④：Ch7 映射对账员（与六视角/三对抗互斥）。
    "mapping-auditor": "对账",
    # 本轮审计：此前零探针的 4 个角色补齐（与 report-provenance-check 同字段）。
    "ch5-test-claims": "失效主张", "instructional-outline": "前置缺口",
    "editor-outline": "结构冗余", "reader-b": "盲重建分歧",
    # step1/2 语义步（作者 2026-11-29）：scope/fact 的错会被下游继承。
    "scope-auditor": "越界项", "fact-auditor": "事实错误",
}


def _report_body_chars(text: str, code: bool = False,
                       step: int = 0) -> tuple[int, int]:
    """正文信息量计数。code=True（代码步报告）时发现坐标除 ChN.M/§N.M 外，
    还接受事实/契约条目号形态（Ch2.I4、01.Ch3.P-8）——代码发现的自然坐标是
    事实台账条目与 path:symbol，强造 §N.M 小节号只会催生假坐标。
    step1/2 的报告坐标是 `ML-N` 与 C 锚点（path:symbol），不是 §N.M。"""
    # 条目号收紧为全大写 ID 形态（Ch2.I4 / Ch3.P-8）：宽字符版连 "Ch1.Rust"
    # 都算坐标，≥3 门可凑数（loop3 冷读 P2-a）。
    # C2（轨迹 01-boot-shim-bootstrap §七 step5）：代码步发现的自然坐标是
    # `path:symbol`，本函数注释早已声明接受它，但正则里漏了——真派发的三份
    # 代码报告各带 4 条 `os/kernel/src/....rs:Symbol` 发现却被判「0 条节号发现」，
    # 逼 subagent 伪造 `Ch2.I4` 式假坐标。补上 path:symbol 分支，与注释对齐。
    if step in (1, 2):
        coord = (r"(?:ML-\d+|Ch\d+\.\d+|§\d+\.\d+"
                 r"|[A-Za-z0-9_./-]+\.(?:rs|c|h|md):[A-Za-z_][A-Za-z0-9_:]*)")
    else:
        coord = (r"(?:Ch\d+\.\d+|§\d+\.\d+|Ch\d+\.[A-Z][A-Z0-9]*(?:-\d+)?"
                 r"|[A-Za-z0-9_./-]+\.(?:rs|md):[A-Za-z_][A-Za-z0-9_:]*)") if code \
            else r"(?:Ch\d+\.\d+|§\d+\.\d+)"
    lines = [ln.strip() for ln in text.splitlines()
             if ln.strip() and not re.match(r"^\s*[A-Z][A-Z0-9_-]*\s*[:：]", ln)
             and not ln.lstrip().startswith("#")]
    chars = len(re.sub(r"\s+", "", "".join(lines)))
    findings = sum(1 for ln in lines if re.search(coord, ln))
    return chars, findings


def _v4_event(db: Path, doc_id: str, step: int, review_type: str, status: str,
              reviewer: str, unit_ids: str, unit_sha: str, doc_sha: str,
              report_path: str, notes: str = "") -> bool:
    ts = now().replace(":", "-")
    rc = ledger_append(db, "review_event", {
        "review_id": f"V4-{review_type}-{doc_id}-{step}-{ts}".replace("/", "_"),
        "doc_id": doc_id, "edition": "workflow-v4", "round": str(step),
        "review_type": review_type, "unit_ids": unit_ids, "reviewer": reviewer,
        "target_commit": "", "doc_sha": doc_sha, "report_path": report_path,
        "report_sha": "", "status": status, "seq": str(step), "unit_sha": unit_sha,
        "notes": notes,
    })
    if rc != 0:
        print(f"⛔ v4 事件写入失败（{review_type}）：{db}", file=sys.stderr)
    return rc == 0


def plan_integrity_errors(plan_path: Path, plan: dict,
                          db: Path | None = None) -> list[str]:
    """B1：plan.json 完整性。手改 `artifact_sha` 一律暴露。

    旧实现把 plan 当只读输入，从不校验；实测 65 份 plan.json 的
    `artifact_sha` 被事后改成新值，而 `plan_sha` 未重算，于是「陈旧报告 +
    新产物 sha」通过了绑定检查。

    判据：
      1) `plan_sha` 必须等于对 payload（去掉 plan_sha 自身）重算的哈希；
      2) 若给了 db，则账本里该 plan 的 dispatch-plan 事件必须记同一个 plan_sha。
    """
    errs: list[str] = []
    claimed = str(plan.get("plan_sha", ""))
    payload = {k: v for k, v in plan.items() if k != "plan_sha"}
    recomputed = hashlib.sha256(
        json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    if not claimed:
        errs.append("plan.json 缺 plan_sha")
    elif claimed != recomputed:
        errs.append(f"plan.json 被改写：plan_sha={claimed[:12]}… 与 payload 重算 "
                    f"{recomputed[:12]}… 不符（B1）")
    if db is not None:
        doc_id = str(plan.get("doc_id", ""))
        seq = str(plan.get("step", ""))
        events = [e for e in table_rows(db, "review_event")
                  if e.get("review_type") == "dispatch-plan"
                  and e.get("doc_id") == doc_id and e.get("seq") == seq
                  and str(e.get("report_path", "")) == str(plan_path)]
        if not events:
            errs.append(f"账本缺该 plan 的 dispatch-plan 事件（{plan_path}）")
        elif not any(str(e.get("unit_ids", "")) == claimed for e in events):
            errs.append(f"账本 dispatch-plan 记的 plan_sha 与文件不符（B1）")
    return errs


def cmd_dispatch_plan(args) -> int:
    """生成派发计划（含 nonce / 每角色 prompt_sha），写 dispatch-plan 事件。"""
    import secrets
    db = Path(args.db)
    _, _, doc_id = doc_identity(args, db)
    step = args.step
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "reports").mkdir(exist_ok=True)
    artifact = _step_artifact(args, doc_id, step)
    artifact_sha = sha_file(artifact) if artifact and artifact.is_file() else ""
    roles = roles_for_step(step)
    nonce = secrets.token_hex(16)  # 只写入 plan.json，不打印到主对话

    slices: dict[str, dict] = {}
    if step in STEP_CHAPTERS and artifact and artifact.is_file():
        for ch in STEP_CHAPTERS[step]:
            res = subprocess.run([sys.executable, str(SLICE_TOOL), str(artifact),
                                  "--chapter", str(ch), "--stdout"],
                                 cwd=ROOT, capture_output=True)
            if res.returncode == 0:
                slices[f"ch{ch}"] = {"sha": hashlib.sha256(res.stdout).hexdigest(),
                                     "bytes": len(res.stdout)}

    role_entries: dict[str, dict] = {}
    for role in roles:
        basis = "|".join([doc_id, str(step), role, nonce, artifact_sha,
                          json.dumps(slices, sort_keys=True, ensure_ascii=False)])
        psha = hashlib.sha256(basis.encode("utf-8")).hexdigest()
        # C3（轨迹 01-boot-shim-bootstrap §七 step5 第 2 次 complete）：
        # 代码步报告还必带 CODE-SHA256 / CODE-ACTION 两个头，step14 必带
        # SCOPE: SEAM-ONLY。这些义务原先只散落在 check_reports 实现里，
        # dispatch-plan 输出的 plan.json 一字不提，主 agent 派发时无法转告
        # subagent，导致真报告被 complete 拒、只能整批重派。把义务直接写进
        # 派发计划，让「计划→派发→登记」一条链自洽。
        extra_headers: list[str] = []
        if step in CODE_STEPS:
            extra_headers += ["CODE-SHA256: <artifact_sha>", "CODE-ACTION: new"]
        if step in SEAM_ONLY_STEPS:
            extra_headers.append("SCOPE: SEAM-ONLY")
        role_entries[role] = {
            "prompt_sha": psha,
            "out_path": str(out / "reports" / f"{role}.md"),
            "role_probe": PROBE_FIELDS.get(role, ""),
            "required_headers": extra_headers,
            # 作者 2026-11-29：输出格式与分级写进 plan.json，主 agent 派发时
            # 必须照抄；不靠「主 agent 记得转告」这种口头传递。
            "finding_format": FINDING_FORMAT_HINT,
        }
    plan: dict = {"doc_id": doc_id, "step": step, "nonce": nonce,
                  "artifact": str(artifact) if artifact else "",
                  "artifact_sha": artifact_sha, "slices": slices, "roles": role_entries}
    plan_sha = hashlib.sha256(
        json.dumps(plan, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    plan["plan_sha"] = plan_sha
    plan_path = out / "plan.json"
    plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")

    if not _v4_event(db, doc_id, step, "dispatch-plan", "planned", "workflow-run",
                     plan_sha, "", artifact_sha, str(plan_path), f"roles={','.join(roles)}"):
        return 1
    print(f"DISPATCH-PLAN {doc_id} step {step}: plan_sha={plan_sha[:12]}...")
    print(f"plan: {plan_path}")
    print("请由主 agent 用 harness Task 逐 role 真派发；子 agent 读 plan.json 取 nonce，"
          "把 DISPATCH-ID/PROMPT-SHA/角色探针写进报告头与正文。")
    return 0


# 报告发现行的机械识别（作者裁决：subagent 的输出必须被消费，不能跑完就扔）。
# 实测两种真实形态：
#   `1. **标题** (`path:symbol`)`           —— D01 trio 报告（数字列表 + 粗体 + 锚点）
#   `§1.1 | 现象 | 后果 | [sym](path)`      —— 文档步/条目号坐标
# 只识别「带位置锚点」的行：没有锚点的行无法处置，不算发现。
FINDING_NUM_RE = re.compile(
    r"^\s*(\d+)\.\s+(?:\[(?:HARD|SHOULD)\]\s*)?\*\*(.{2,200}?)\*\*")
# C4：真实报告里发现常写成 `### F1 §1.2 — …` 或 `- P1-1 §2.0：…`，
# 不是数字列表。旧提取器只认 `1. **…**` 与裸 `§` 行，导致这两类报告
# 「发现=0」，subagent 的输出被静默吞掉（本轮 r10 实测）。
FINDING_ID_RE = re.compile(
    r"^\s*(?:#{3,4}\s+|[-*+]\s+)"
    r"(?:F\d+|P\d-\d+)\s+"
    r"(?:\[(?:HARD|SHOULD)\]\s+)?"
    r"(§\d+\.\d+|Ch\d+\.\d+)\s*[—\-:：]?\s*(.*)$")
# 构件声明四项的判定行是「通过/FAIL」结论，不是缺陷；它们常写成
# `1. **小结声明的理由**：Pass。…§1.4…`，带节号就会被旧提取器误当发现。
# 只跳过明确写着 Pass/通过/成立 的构件声明行；写 FAIL 的仍然提取。
COMPONENT_DECL_RE = re.compile(
    r"^\s*\d+\.\s+\*\*(?:章首第|小结声明|术语候选|失败对照位置)")
# 作者 2026-11-29：每个角色必须给发现分级，且输出固定格式。
# `[HARD]` 阻断当前步；`[SHOULD]` 记欠账但不阻断冻结（step14 统一收口）。
# 无级别的发现行 = 格式错误，报告无效（否则一律落成 P1，13 轮不收口）。
FINDING_LEVEL_RE = re.compile(r"\[(HARD|SHOULD)\]")
SEV_FOR_LEVEL = {"HARD": "P1", "SHOULD": "P3"}
FINDING_ANCHOR_RE = re.compile(
    r"`([\w./-]+\.(?:rs|c|h|md|py|sh):[A-Za-z_][\w:]*)`"
    r"|(?:[\w./-]+\.(?:rs|c|h|md):(?:\d+|[A-Za-z_][\w]*))"
    r"|\[[\w:]+\]\(([\w./-]+\.(?:rs|c|h))\)"
    r"|((?:Ch|§)\d+\.\d+)")


def _finding_level(ln: str) -> str:
    """发现行的分级：优先取行内 `[HARD]`/`[SHOULD]`，其次 `(HARD)`/`（HARD）`。"""
    m = FINDING_LEVEL_RE.search(ln)
    if m:
        return m.group(1)
    m = re.search(r"[（(](HARD|SHOULD)[）)]", ln)
    return m.group(1) if m else ""


def extract_findings(text: str) -> list[dict[str, str]]:
    """从报告正文提取可处置的发现（必须有位置锚点 + 显式分级）。

    返回 [{"title", "location", "body", "level"}]。无锚点的行不提取。
    无 `[HARD]`/`[SHOULD]` 的行仍提取（level=""），由 report_finding_errors
    判格式错误——静默当 SHOULD 会重演「全落 P1、13 轮不收口」。
    """
    out: list[dict[str, str]] = []
    lines = text.splitlines()
    for i, ln in enumerate(lines):
        if COMPONENT_DECL_RE.match(ln) and re.search(r"(?i)\bpass\b|通过|成立", ln):
            continue
        m = FINDING_NUM_RE.match(ln)
        loc = ""
        title = ""
        if m:
            title = m.group(2).strip()
            rest = ln[m.end():]
            am = FINDING_ANCHOR_RE.search(rest) or FINDING_ANCHOR_RE.search(ln)
            loc = next((g for g in (am.groups() if am else ()) if g), "") if am else ""
            body = ln
        else:
            # 编号式标题/条目：`### F1 §1.2 — …`、`- P1-1 §2.0：…`
            mid = FINDING_ID_RE.match(ln)
            if mid:
                title = (mid.group(2) or "").strip()[:200] or mid.group(1)
                loc = mid.group(1)
                body = ln
            # 管道式发现行：`§1.1 | 现象 | 后果 | 锚点`
            elif ln.strip().startswith("§") or ln.strip().startswith("Ch"):
                parts = [x.strip() for x in ln.split("|")]
                if len(parts) >= 3:
                    title = parts[1][:200] if len(parts) > 1 else ""
                    am = FINDING_ANCHOR_RE.search(ln)
                    loc = next((g for g in (am.groups() if am else ()) if g), "") if am else ""
                    body = ln
                else:
                    continue
            else:
                continue
        if not loc:
            continue   # 无锚点 = 不可处置，不算发现
        if title:
            out.append({"title": title, "location": loc,
                        "body": body.strip()[:400], "level": _finding_level(ln)})
    return out


def report_finding_errors(text: str) -> list[str]:
    """报告「## 发现」节里每条发现都必须有锚点 **且带显式分级**。

    锚点缺失 = 无法处置（旧实现直接丢弃，等于输出被吞）。
    分级缺失（无 `[HARD]`/`[SHOULD]`）= 格式错误：旧实现把所有发现静默落成
    P1，角色写的「非阻断」被忽略，任何措辞级 SHOULD 都能永久阻断冻结
    （D01 step3 实测 83 条 open 里 66 条未标级）。
    """
    errs: list[str] = []
    in_find = False
    for ln in text.splitlines():
        # 真实报告的节标题常带序号：`## 4. 发现`、`## 发现`。
        if re.match(r"^\s*##\s*(?:\d+[.、)\s]+)?发现\b", ln):
            in_find = True
            continue
        if in_find and re.match(r"^\s*##\s", ln):
            break
        if not in_find:
            continue
        s = ln.strip()
        if not s:
            continue
        if (re.match(r"^(?:[-*+]\s+)?\d+[.、)]", s)
                or re.match(r"^(?:#{3,4}\s+|[-*+]\s+)(?:F\d+|P\d-\d+)\s+", s)
                or s.startswith("§") or s.startswith("Ch")):
            if not FINDING_ANCHOR_RE.search(s):
                errs.append(f"发现行缺锚点（无法处置）：{s[:90]}")
            elif not _finding_level(s):
                errs.append("发现行缺分级 `[HARD]`/`[SHOULD]`（决定是否阻断冻结）："
                            f"{s[:90]}")
    return errs


def register_report_findings(db: Path, doc_id: str, step: int, role: str,
                             text: str, report_sha: str) -> tuple[int, list[str]]:
    """把报告发现登记为 finding（作者裁决：subagent 输出必须进入处置链）。

    幂等：同一 (doc,step,role,title 前 60 字) 只登记一次（重跑同一报告不刷屏）。
    severity 上限 P1（subagent 报告的发现默认 P1，不擅自升 P0——P0 由 me/作者定级；
    severity 由报告里的 `[HARD]`/`[SHOULD]` 决定（作者 2026-11-29）：
    `[HARD]` → P1（零欠账门阻断冻结）；`[SHOULD]` → P3（记欠账，不阻断冻结）；
    无级别 → P1 + 证据前缀 `[UNGRADED]`，由 report_finding_errors 在登记前拒收。
    旧实现一律 P1，把「非阻断」的措辞建议也变成阻断项，step 因此没有不动点。
    """
    rows = table_rows(db, "finding")
    # 用 finding_id 做幂等键：它由 `location|title` 的哈希派生，关闭时
    # evidence 被改写也不会丢标题；同节两条不同发现各有各的 id，不会互吞。
    by_id: dict[str, dict] = {str(r.get("finding_id", "")): r for r in rows}
    added: list[str] = []
    for f in extract_findings(text):
        # PASS 报告里的 CONFIRMED 条目是“已修复确认”，不是新问题；不得登记为 open。
        if "CONFIRMED" in str(f.get("title", "")).upper() or \
                "确认已修复" in str(f.get("title", "")):
            continue
        suffix = hashlib.sha256(
            f"{f['location']}|{f['title']}".encode("utf-8")).hexdigest()[:6]
        fid = (f"{doc_id.split('/')[-1][:20].upper()}-S{step}-"
               f"{role[:12].upper()}-{suffix}").replace("_", "-")[:80]
        old = by_id.get(fid)
        if old:
            # 角色在复验里再次报同一问题：不能因为旧行已 closed 就吞掉。
            # 重新打开，重新进入零欠账门——这正是「不满意就继续循环」。
            if str(old.get("status", "")) != "open":
                if ledger_update(db, "finding", {"finding_id": old["finding_id"]}, {
                        "status": "open",
                        "evidence": f"RE-RAISED@{report_sha[:12]}: {f['title'][:240]}",
                        "decision_id": "", "defer_until": "",
                        "defer_consequence": ""}) == 0:
                    added.append(old["finding_id"])
            continue
        if ledger_append(db, "finding", {
                "finding_id": fid, "doc_id": doc_id, "step": str(step),
                "severity": SEV_FOR_LEVEL.get(f.get("level", ""), "P1"),
                "rule": f"report:{role}",
                "location": f["location"],
                "evidence": (f"[found:{report_sha[:12]}]"
                             + ("" if f.get("level") else "[UNGRADED]")
                             + f" {f['title'][:280]}"),
                "status": "open", "decision_id": "", "defer_until": "",
                "defer_consequence": ""}) == 0:
            added.append(fid)
            by_id[fid] = {"finding_id": fid, "status": "open"}
    return len(added), added


def step_recheck_errors(db: Path, doc_id: str, step: int,
                        artifact: Path | None) -> list[str]:
    """作者裁决（本 step 循环语义）：任何角色报出问题 → 本 step 必须重开一轮。

    语义（作者原话）：
      「X 角色输出，给出判断，当前哪里不对，立刻修复，重启本 step，
       X 角色再次拿到输入，给出输出，如果不过，继续修复，继续重启本 step」
      「只要任一角色要求本 step 修复问题，都应该循环本 step；
       多个角色都提出问题时一并全部修复」

    实现：
      · 每个 `report:<role>` finding 是「该角色要求本 step 修复」的凭据；
      · 该 finding 关闭后，必须有一次**晚于关闭、且报告绑定当前产物 sha 的
        该角色派发**——这才叫「重启本 step，让它再次拿到（修好的）输入」；
      · 全部角色的问题一并修完才允许一次复验（不是修一个验一个）。
    绑定当前产物 sha 是关键：证明它读到的是修复后的输入，不是旧报告换路径。
    """
    errs: list[str] = []
    findings = [f for f in table_rows(db, "finding")
                if f.get("doc_id") == doc_id and str(f.get("step")) == str(step)
                and str(f.get("rule", "")).startswith("report:")
                and not (str(f.get("status", "")) == "author-deferred"
                         and finding_resolved(f))]
    if not findings:
        return errs
    cur_sha = sha_file(artifact) if artifact and artifact.is_file() else ""
    events = table_rows(db, "review_event")

    def _rec(e: dict) -> str:
        m = re.search(r"recorded_at=([\dT:+\-]+)", e.get("notes", "") or "")
        return m.group(1) if m else ""

    for role in sorted({str(f.get("rule", "")).split(":", 1)[1] for f in findings
                        if ":" in str(f.get("rule", ""))}):
        r_disp = [e for e in events
                  if e.get("review_type") == "dispatch-result"
                  and e.get("doc_id") == doc_id and str(e.get("seq")) == str(step)
                  and e.get("reviewer") == role and e.get("status") == "completed-pass"]
        if not r_disp:
            errs.append(f"{role} 报出了本 step 的问题，但账本里没有它的派发记录"
                        "（无法证明修复后重读）")
            continue
        r_disp = sorted(r_disp, key=_rec)
        source = r_disp[0]
        src_sha = str(source.get("doc_sha", "") or "")
        src_ts = _rec(source)
        # 唯一出口：原角色在「与源派发不同的产物 sha」上重读，且复验晚于源派发。
        # 同一 sha 的 r2 只是重读同一版，不算修复后复验（D01 step4 的实测形态）。
        fresh = [e for e in r_disp[1:]
                 if cur_sha and str(e.get("doc_sha", "") or "") == cur_sha
                 and str(e.get("doc_sha", "") or "") != src_sha
                 and (not src_ts or _rec(e) > src_ts)]
        if not fresh:
            errs.append(f"{role} 报出了本 step 的问题，但修复后没有在新版本上重读"
                        f"（源派发 sha={src_sha[:12] or '?'}，当前 sha="
                        f"{cur_sha[:12] or '?'}；唯一合法路径：产物变化后重派该角色，"
                        "它读到新 sha 并重新判断）——本 step 必须循环")
    return errs


def stale_role_reports(db: Path, doc_id: str, step: int,
                       artifact: Path | None) -> list[str]:
    """GPT 第 2 条 / 作者裁定：**PASS 不是永久通行证**。

    修改了被审对象，就不能拿修改前的 PASS 充当修改后的 PASS。
    即使某角色上一轮就写了「CODE-SHA256: <当前 sha>」——若该角色报告的登记
    时间早于本步最后一次产物变更，它就**没有审查过当前版本**（它写下的 sha
    是当时那一版；后来的修改可能引入它负责领域的新问题）。

    判据：对每个必需角色，取它最后一次 completed-pass 派发的 recorded_at，
    必须晚于「本步产物最后一次变更时间」。产物变更时间取：
      · artifact 文件的 mtime（freeze-code/正文写入均刷新）；
      · 若本步有 finding 被关闭，取最后一条 finding 关闭之后的派发也必须存在
        （step_recheck_errors 已按角色核查，此处不重复）。
    报告缺失/时间无法判定 → 视为陈旧（fail-closed，宁可多跑一轮）。
    """
    errs: list[str] = []
    if artifact is None or not artifact.is_file():
        return errs
    art_mtime = artifact.stat().st_mtime
    events = table_rows(db, "review_event")
    for role in roles_for_step(step):
        disp = [e for e in events
                if e.get("review_type") == "dispatch-result"
                and e.get("doc_id") == doc_id and str(e.get("seq")) == str(step)
                and e.get("reviewer") == role and e.get("status") == "completed-pass"]
        if not disp:
            continue   # 缺报告由 check_reports 报
        stamps = []
        for e in disp:
            m = re.search(r"recorded_at=([\dT:+\-]+)", e.get("notes", "") or "")
            if m:
                stamps.append(m.group(1))
        if not stamps:
            errs.append(f"{role}: 派发事件无 recorded_at，无法判定是否审过当前版本")
            continue
        last = max(stamps)
        # ISO 秒级比较：产物 mtime 转 ISO
        from datetime import datetime, timezone
        art_iso = datetime.fromtimestamp(art_mtime, tz=timezone.utc).isoformat(
            timespec="seconds")
        if last < art_iso:
            errs.append(f"{role}: 最后一次审查（{last}）早于当前产物版本"
                        f"（{art_iso}）——修改后必须重新审查该角色负责的领域，"
                        "旧 PASS 不是永久通行证")
    return errs


def cmd_dispatch_result(args) -> int:
    """登记一份独立审查结果（plan_sha + report_sha 双绑定）。"""
    db = Path(args.db)
    plan_path = Path(args.plan)
    if not plan_path.is_file():
        print(f"⛔ 缺 plan.json：{plan_path}", file=sys.stderr)
        return 2
    try:
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"⛔ plan.json 非法：{e}", file=sys.stderr)
        return 2
    # B1：plan 被改写即拒绝（65 份手改 artifact_sha 的实测手法）。
    pierrs = plan_integrity_errors(plan_path, plan, db)
    if pierrs:
        for e in pierrs:
            print(f"⛔ {e}", file=sys.stderr)
        return 1
    role = args.role
    if role not in plan.get("roles", {}):
        print(f"⛔ role {role} 不在 plan 中：{list(plan.get('roles', {}))}", file=sys.stderr)
        return 2
    report = Path(args.report)
    if not report.is_file():
        print(f"⛔ 缺报告：{report}", file=sys.stderr)
        return 2
    text = report.read_text(encoding="utf-8", errors="replace")
    _ferrs = report_finding_errors(text)
    if _ferrs:
        for e in _ferrs:
            print(f"⛔ {e}", file=sys.stderr)
        return 1
    plan_sha = plan["plan_sha"]
    psha = plan["roles"][role]["prompt_sha"]
    errs: list[str] = []
    if not re.search(rf"DISPATCH-ID\s*[:：]\s*{re.escape(plan_sha)}", text):
        errs.append(f"报告缺 DISPATCH-ID: {plan_sha[:12]}...")
    if not re.search(rf"PROMPT-SHA\s*[:：]\s*{re.escape(psha)}", text):
        errs.append("报告缺 PROMPT-SHA（与 plan 不符）")
    # W-R3 对抗复验：step14 接缝审查套章级探针/信息量会让合法 seam 报告拿不到
    # dispatch-result 事件（provenance 分流白做）。按 step 分流，复用 provenance 的 seam_ok。
    step = int(plan["step"])
    if step in SEAM_ONLY_STEPS:
        import importlib.util
        spec = importlib.util.spec_from_file_location("_prov", PROVENANCE)
        prov = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(prov)
        if not prov.seam_ok(text):
            errs.append("step14 接缝判据不满足（须接缝发现行或 SEAM-FINDINGS:0 + 实质理由）")
    else:
        probe = PROBE_FIELDS.get(role)
        # 报告常把探针写成 `**盲重建分歧**: …`；`**` 不能把真报告判成缺探针。
        if probe and not re.search(rf"\**{re.escape(probe)}\**\s*[:：]\s*\S", text):
            errs.append(f"报告缺角色探针「{probe}:」或值为空")
        chars, findings = _report_body_chars(text, code=(step in CODE_STEPS), step=step)
        if chars < 600:
            errs.append(f"报告正文 {chars} 字符 < 600")
        if findings < 3:
            errs.append(f"报告带节号发现 {findings} 条 < 3")
    if errs:
        for e in errs:
            print(f"⛔ {e}", file=sys.stderr)
        return 1

    # R2：同一报告文件不得「改写后重新登记」（与 me-result 同一条漏洞的另一处）。
    # 报告一旦登记即只读；要纠错请开新 plan + 新报告文件。
    rp = str(report.resolve())
    prev = [e for e in table_rows(db, "review_event")
            if e.get("review_type") == "dispatch-result" and e.get("reviewer") == role
            and e.get("doc_id") == plan["doc_id"] and str(e.get("seq")) == str(plan["step"])
            and str(Path(str(e.get("report_path", ""))).resolve()) == rp]
    if prev:
        cur = sha_file(report)
        if cur not in {str(e.get("unit_sha", "")) for e in prev}:
            print(f"⛔ 该报告文件已登记过且随后被改写（{report.name}）：不得改写后重新登记；"
                  f"请开新 dispatch-plan 并派发新文件", file=sys.stderr)
            return 1
        # 内容未变的重复登记不产生新派发证据，但允许重新扫描发现：
        # 提取器修好后，旧报告里真实存在的发现不能被“已登记过”永久吞掉。
        _n_new, _ids = register_report_findings(
            db, plan["doc_id"], int(plan["step"]), role, text, cur)
        print(f"DISPATCH-RESULT {role}: 已登记过（内容未变），RE-SCAN findings={_n_new}"
              + (f"：{', '.join(_ids[:8])}" if _ids else ""))
        return 0
    # F2-A：派发真实性必须有 transcript 文件。tokens 不再由 CLI 自报，
    # 必须从 transcript 的 TOKENS-IN/TOKENS-OUT 行解析，且 transcript 必须
    # 回引本 plan 的 plan_sha（证明它在该 plan 之后产生）。
    invalid_receipt = ""
    transcript = getattr(args, "transcript", "") or ""
    tpath = Path(transcript) if transcript else None
    invalid_reason = ""
    tin = tout = "0"
    if tpath is None or not tpath.is_file():
        invalid_reason = "缺 transcript（F2-A：派发证据必须是 harness 落盘的会话记录）"
    else:
        tbody = tpath.read_text(encoding="utf-8", errors="replace")
        if plan_sha not in tbody:
            invalid_reason = "transcript 未回引本次 plan_sha"
        elif len(tbody.strip()) < 200:
            invalid_reason = "transcript 正文过短（<200 字符）"
        else:
            mi = re.search(r"TOKENS-IN\s*[:：]\s*(\d+)", tbody)
            mo = re.search(r"TOKENS-OUT\s*[:：]\s*(\d+)", tbody)
            if not mi or not mo or (int(mi.group(1)) == 0 and int(mo.group(1)) == 0):
                invalid_reason = "transcript 缺有效 TOKENS-IN/TOKENS-OUT"
            else:
                tin, tout = mi.group(1), mo.group(1)
    strength = "weak"
    if not invalid_reason and tpath is not None and \
            plan_path.stat().st_mtime <= tpath.stat().st_mtime <= report.stat().st_mtime + 60:
        strength = "strong"
    # 裁决 ②A：receipt 反查——--session-id 提供时验证运行时记录（真 token、时间窗），
    # 通过 → evidence=verified（语义步 complete 只认 verified）；失败/缺省 → 上限
    # strong/weak（complete 拒）。receipt 不可伪造：没有真实派发就没有库记录。
    session_id = str(getattr(args, "session_id", "") or "").strip()
    rec_tokens = (0, 0)
    if not invalid_reason and session_id:
        rec = runtime_session_record(session_id)
        if rec:
            rec_tokens = (rec["tokens_in"], rec["tokens_out"])
        r_ok, r_why = runtime_receipt_ok(session_id, plan_path.stat().st_mtime)
        # P1-1（loop-C）：transcript 声称的 token 必须与运行时记录一致——
        # 手写 transcript 的自填 token 与真库对不上即穿帮。
        if r_ok:
            try:
                t_in_c, t_out_c = int(tin), int(tout)
            except ValueError:
                r_ok, r_why = False, "transcript token 非整数"
            else:
                if t_in_c != rec_tokens[0] or t_out_c != rec_tokens[1]:
                    r_ok = False
                    r_why = (f"transcript token 与运行时记录不符"
                             f"（声称 {t_in_c}/{t_out_c}，库 {rec_tokens[0]}/{rec_tokens[1]}）")
        # session 一次性消费：一个 session 只能 verified 一份报告（防一号多用）。
        if r_ok:
            used = [e for e in table_rows(db, "review_event")
                    if e.get("review_type") == "dispatch-result"
                    and f";session={session_id}" in (e.get("notes") or "")
                    and "evidence=verified" in (e.get("notes") or "")]
            if used:
                r_ok = False
                r_why = (f"session 已被其他报告消费（{used[0].get('doc_id')} "
                         f"step {used[0].get('seq')}）")
        if r_ok:
            strength = "verified"
        else:
            strength = "weak"
            invalid_receipt = r_why
    rsha = sha_file(report)
    if invalid_reason:
        notes = (f"recorded_at={now()};evidence=invalid;task_id={args.task_id};"
                 f"tokens=0/0;reason={invalid_reason}")
        if not _v4_event(db, plan["doc_id"], int(plan["step"]), "dispatch-result",
                         "completed-invalid", role, plan_sha, rsha,
                         plan.get("artifact_sha", ""), str(report), notes):
            return 1
        print(f"DISPATCH-RESULT {role}: completed-invalid（{invalid_reason}）")
        return 1
    notes = (f"recorded_at={now()};evidence={strength};task_id={args.task_id};"
             f"tokens={tin}/{tout};transcript={tpath}")
    if session_id:
        notes += f";session={session_id}"
        if strength != "verified":
            notes += f";receipt_reject={invalid_receipt}"
    if not _v4_event(db, plan["doc_id"], int(plan["step"]), "dispatch-result",
                     "completed-pass", role, plan_sha, rsha,
                     plan.get("artifact_sha", ""), str(report), notes):
        return 1
    # 作者裁决：subagent 的输出必须被消费。每条带锚点的发现自动落 finding
    #（open finding 阻断 complete 的零欠账门——报告不再「跑完就扔」）。
    _n_new, _new_ids = register_report_findings(
        db, plan["doc_id"], int(plan["step"]), role, text, rsha)
    print(f"DISPATCH-RESULT {role}: plan_sha={plan_sha[:12]} "
          f"report_sha={sha_file(report)[:12]} evidence={strength} "
          f"findings={_n_new}")
    if _n_new:
        print(f"  已登记 {_n_new} 条发现（open，须处置后才可 complete）："
              + ", ".join(_new_ids[:5]))
        print(f"  ⚠ {role} 要求本 step（{plan['doc_id']} step {plan['step']}）修复上述问题："
              "全部修完后必须重派 cert 角色复验，否则本 step 不得冻结。")
    return 0


def ce_audit_block(db: Path, doc_id: str, step: int, reports: Path | None) -> list[str]:
    """作者裁决（SOUND 下发必须严肃）：把 design-review 的 CE-01..08 逐条
    塞进 me 案件卷，要求 me 逐条核——不能靠报告自报 `MUST-ITEMS: 8/8`。

    me 的职责从「读摘要给个 verdict」升级为「逐条核 CE：
    这条 PASS 的证据是否真的成立」。核不过是 me 的 BLOCK 来源之一。
    """
    if step != 6 or reports is None:
        return []
    dr = reports / "design-review.md"
    if not dr.is_file():
        return []
    text = dr.read_text(encoding="utf-8", errors="replace")
    rows = {m.group(1): (m.group(2), m.group(3))
            for m in CE_LINE_RE.finditer(text)}
    out = ["", "## CE-01..08 逐条核对（me 必须逐条判：报告的证据是否真的成立）"]
    out.append("| CE | 报告判词 | 报告给的证据 | me 判决 |")
    out.append("|---|---|---|---|")
    for cid in CE_IDS:
        v, ev = rows.get(cid, ("(缺)", "(缺)"))
        out.append(f"| {cid} | {v} | {ev[:120]} | |")
    out.append("")
    out.append("每行「me 判决」必须填 CONFIRM 或 REJECT + 一句理由"
               "（REJECT 即在报告里写明，并给出你重跑/重读得到的反证）。")
    out.append("任何一行 REJECT → PREJUDGE 必须是 BLOCK（不是 SOUND）。")
    return out


def _case_dossier(args, db: Path, doc_id: str, step: int, reports: Path | None) -> str:
    rows = table_rows(db, "doc_step")
    r = row_for(rows, doc_id, step) or {}
    lines = [f"# me-agent 案件卷：{doc_id} step {step}", ""]
    lines += [f"unit: {r.get('unit', '')}", f"status: {r.get('status', '')}",
              f"expected_new_info: {r.get('expected_new_info', '')}",
              f"new_info_hit: {r.get('new_info_hit', '')}", ""]
    art = _step_artifact(args, doc_id, step)
    if art and art.is_file():
        lines += [f"artifact: {art}", f"artifact_sha256: {sha_file(art)}", ""]
    opens = [f for f in table_rows(db, "finding")
             if f.get("doc_id") == doc_id and f.get("status") in ("open", "deferred-unapproved")]
    lines += [f"## 未决 findings（{len(opens)}）"]
    for f in opens[:20]:
        lines.append(f"- [{f.get('severity')}] {f.get('rule')} @ {f.get('location')}: {f.get('evidence', '')[:120]}")
    _summ_title = ("三对抗摘要" if step in CODE_STEPS and step == 5
                   else "design-review + 三对抗摘要" if step == 6
                   else "六视角摘要")
    lines += ["", f"## {_summ_title}（每角色取前 3 条带节号发现）"]
    if reports and reports.is_dir():
        for role in roles_for_step(step):
            p = reports / f"{role}.md"
            if not p.is_file():
                continue
            txt = p.read_text(encoding="utf-8", errors="replace")
            _, _n = _report_body_chars(txt)
            picks = [ln.strip() for ln in txt.splitlines()
                     if re.search(r"(?:Ch\d+\.\d+|§\d+\.\d+)", ln)][:3]
            lines.append(f"- {role}: " + (" / ".join(picks) if picks else "<无节号发现>"))
    else:
        lines.append("- <未提供 --reports，仅有机械门输出>")
    # 作者裁决（SOUND 下发必须严肃）：step6 的 CE-01..08 逐条塞进案件卷，
    # me 必须逐条 CONFIRM/REJECT——不能靠 design-review 自报 8/8。
    _ce_blk = ce_audit_block(db, doc_id, step, reports)
    if _ce_blk:
        lines += _ce_blk
    lines += ["", f"## 裁决边界（以下逐字引自 prompt/me.md 的「{ESC_SECTION.lstrip('# ')}」一节；"
                   "节内的「本文」指 prompt/me.md。工具里不另存一份边界。）",
              me_esc_block(),
              "",
              "ESCALATE 报告必含四个行内标签（逐字）：" + " / ".join(f"{x}：" for x in ESCALATE_REQUIRED)
              + "——缺任一或标签后不足两个字，me-result 拒绝登记；"
                "BLOCK 报告必须含 MUST-FIX，回退动作不得以「请作者…」开头。",
              "输出：PREJUDGE: PROCEED|BLOCK|ESCALATE + 每项 {决策,依据条款,evidence,反方最强论据,回退动作}。",
              "PROCEED 只表示未发现阻断项，不构成已追认的 PASS。"]
    return "\n".join(lines) + "\n"


def cmd_me_case(args) -> int:
    """生成 me-agent 案件卷 + me-plan（让 me-agent 进入同一派发证据链）。"""
    import secrets
    db = Path(args.db)
    _, _, doc_id = doc_identity(args, db)
    step = args.step
    # C5（轨迹 01-boot-shim-bootstrap §七 step13）：me 判决必须晚于本轮
    # `start` 的 started 时间戳（`_me_verdicts` 的 me 新鲜度门）。原先 me-case
    # 允许在 start 之前生成，subagent 真做完、me-result 也成功登记，直到
    # ratify 才静默失败「缺 me 预审记录」，白跑一整轮。把检查前移到案件卷入口。
    _cur = row_for(table_rows(db, "doc_step"), doc_id, step)
    _ok_status = ("in-progress", "frozen")  # frozen = 作者要求的 uniform-waived 再验收
    if not getattr(args, GATE_STUB_ATTR, False) and (not _cur or _cur.get("status") not in _ok_status):
        print(f"⛔ {doc_id} step {step} 状态须 in-progress/frozen 才能 me-case"
              "（me 判决须晚于本轮 started，否则 ratify 会拒绝）", file=sys.stderr)
        return 2
    out = Path(args.out) if getattr(args, "out", "") else run_dir(args, doc_id, step)
    # fail closed：裁决边界的唯一真源是 me.md，取不到或不完整就不生成案件卷。
    esc_errs = me_esc_block_errors()
    if esc_errs:
        for e in esc_errs:
            print(f"⛔ 案件卷无法逐字引用 me.md 的裁决边界：{e}", file=sys.stderr)
        return 1
    out.mkdir(parents=True, exist_ok=True)
    reports = Path(args.reports) if getattr(args, "reports", "") else None
    dossier = _case_dossier(args, db, doc_id, step, reports)
    case_path = out / f"case-{step:02d}.md"
    case_path.write_text(dossier, encoding="utf-8")

    nonce = secrets.token_hex(16)
    # W-R1 P0：me 预审事件必须绑定当前产物 sha，否则终态门 author_read_blockers
    # 用 step_sha 做新鲜度校验时永远匹配不上 → 作者阅读终态生产路径不可达。
    artifact = _step_artifact(args, doc_id, step)
    artifact_sha = sha_file(artifact) if artifact and artifact.is_file() else ""
    plan = {"doc_id": doc_id, "step": step, "role": "me-agent", "nonce": nonce,
            "case_path": str(case_path), "artifact_sha": artifact_sha}
    plan_sha = hashlib.sha256(
        json.dumps(plan, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    plan["plan_sha"] = plan_sha
    plan_path = out / f"me-plan-{step:02d}.json"
    plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    if not _v4_event(db, doc_id, step, "dispatch-plan", "planned", "me-agent",
                     plan_sha, "", "", str(plan_path), "me-agent case dossier"):
        return 1
    print(f"ME-CASE {doc_id} step {step}: {case_path}")
    print(f"me-plan: {plan_path}")
    print("请用 harness Task 冷启动 me-agent（输入仅 me.md + 案件卷），不要给主对话上下文。")
    return 0


ME_MD = ROOT / "prompt" / "me.md"
# ESCALATE 报告必含的四个行内标签；与 me.md「使用方法」的四项表逐字一致，自测校验两边不漂移。
ESCALATE_REQUIRED = ("我的倾向", "不判的原因", "还缺的证据", "已完成")
ESC_SECTION = "## 我不允许代裁的范围"
# 该节必须具备的内容与最小行数：缺任何一项说明 me.md 被改坏，或提取被截断。
ESC_BLOCK_ANCHORS = (ESC_SECTION, "真 `[ARCH]`", "批准新的 defer",
                     "改变项目定位、核心语义或长期维护责任", "事实问题取证后仍无答案",
                     "**以下都不是 ESCALATE 理由**", "含纯偏好问题")
ESC_BLOCK_MIN_LINES = 12
# 已下放给 me-agent 的类别。「不判的原因」只写了这些、没提四类中的任何一类 → 是转发。
DELEGATED_CATEGORIES = re.compile(
    r"教学叙事|教学顺序|教学重心|叙事重心|教学方向|范围|章节结构|术语表述|详略")
# 四类真理由的关键词：命中即豁免上面的负例。「延期对象是章节结构」这类合法 ESCALATE
# 不能因为顺带提到教学类词就被误拒——那会把只有作者能裁的 defer / ARCH 推成「自己判」。
ESC_REAL_REASONS = re.compile(
    # 明写「第 N 条/类」是最强的正向证据：me.md 要求回答命中哪一条。
    r"第\s*[一二三四1-4]\s*[条类]"
    r"|ARCH|defer|延期|TODO|欠账|项目方向|架构原则|设计路线|抽象层|模块边界"
    r"|核心语义|项目定位|维护责任"
    # 第 4 类（取证后无答案）必须体现「已经找过」；裸「证据不足」不算。
    r"|取证|查不到|读不到|取不到|无答案|找不到|已试|试过|跑过|已读|读过|已查|查过|已跑")
# 裸「证据不足」不是理由：第 4 类要求「取证后仍无答案」，没体现「已经找过」就是还没去查。
HOLLOW_EVIDENCE = re.compile(r"证据不足|信息不足|材料不足")
# BLOCK 的回退动作若把决定权交给作者，就是转发。条件句（「若作者…」「不强制…」）不算；
# 「由主对话补写」「等 §1.1 修完再复审」也不算——只拦「请/待/由 + 作者」与 PENDING-AUTHOR。
BLOCK_FORWARD = re.compile(
    r"^[ \t]*(?:[-*+][ \t]+|#+[ \t]*)?[*`]*回退动作[*`]*[ \t]*[：:][ \t]*[*`_]*[ \t]*"
    r"(?:(?:请|请示|待|等待|等|交由|交给|留给|由|上报)[ \t]*[*`_]*[ \t]*作者"
    r"|PENDING-AUTHOR|ESCALATE"
    r"|作者[*`_]*[ \t]*(?:决定|裁定|裁决|拍板|定夺|确认|批准|回来|定))", re.M)


def me_esc_block() -> str:
    """案件卷的裁决边界：逐字取自 prompt/me.md 的「## 我不允许代裁的范围」一节。

    边界只在 me.md 有一份；这里不转述。按二级标题取到下一个二级标题为止，
    所以节内列表缩进被改坏也不会把节截断。取不到时返回指向源文件的提示，
    由 me_esc_block_errors() 判为失败（me-case 拒绝生成案件卷）。
    """
    try:
        lines = ME_MD.read_text(encoding="utf-8").splitlines()
    except OSError:
        lines = []
    starts = [i for i, ln in enumerate(lines) if ln.strip() == ESC_SECTION]
    if len(starts) != 1:
        return (f"⚠ prompt/me.md 中「{ESC_SECTION.lstrip('# ')}」标题出现 {len(starts)} 次"
                "（必须恰好一次）。请直接读 prompt/me.md 的该节，不得凭记忆复述边界。")
    start = starts[0]
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
               len(lines))
    block = lines[start:end]
    while block and not block[-1].strip():
        block.pop()
    return "\n".join(block)


def me_esc_block_errors() -> list[str]:
    """案件卷生成前的 fail-closed 检查：边界节缺失或不完整就不生成。"""
    errs: list[str] = []
    if not ME_MD.is_file():
        return [f"读不到 {ME_MD}（裁决边界的唯一真源）"]
    n_head = sum(1 for ln in ME_MD.read_text(encoding="utf-8").splitlines()
                 if ln.strip() == ESC_SECTION)
    if n_head != 1:
        return [f"prompt/me.md 中「{ESC_SECTION.lstrip('# ')}」标题出现 {n_head} 次（必须恰好一次）"]
    body = me_esc_block()
    for a in ESC_BLOCK_ANCHORS:
        if a not in body:
            errs.append(f"prompt/me.md 的「我不允许代裁的范围」一节缺 `{a}`")
    n = len(body.splitlines())
    if n < ESC_BLOCK_MIN_LINES:
        errs.append(f"prompt/me.md 的「我不允许代裁的范围」只有 {n} 行 < {ESC_BLOCK_MIN_LINES}（疑被截断）")
    return errs


def _label_content(text: str, lab: str) -> str | None:
    """取行内标签后的内容；标签独占一行时取下一个非空行。认不出标签返回 None。

    认这些写法：`- 我的倾向：…`、顶格 `我的倾向：…`、`**我的倾向**：…`、
    `` `我的倾向：` …``、表格单元 `| 我的倾向： | … |`、编号 `1. 我的倾向：…`。
    """
    pat = (r"^[ \t]*(?:[-*+][ \t]+|#+[ \t]*|\d+[.、)][ \t]*|[|][ \t]*)?"
           r"[*`_]*[ \t]*" + re.escape(lab) + r"[ \t]*[*`_]*[ \t]*[：:][ \t]*[*`_]*[ \t]*(.*)$")
    m = re.search(pat, text, re.M)
    if not m:
        return None
    content = m.group(1).strip().strip("|").strip()
    if not content:
        tail = text[m.end():].lstrip("\n")
        nxt = next((ln.strip() for ln in tail.splitlines() if ln.strip()), "")
        content = nxt
    return content


def me_report_checks(text: str, verdict: str) -> list[str]:
    """A3：me 报告的实质判据。手写 18 字节 `PREJUDGE: PROCEED` 不得通过。

    要求：
      1) 首行必须是 PREJUDGE 行且与 --verdict 一致；
      2) 正文不得出现与首行矛盾的判词（签后改判的残留）；
      3) 正文信息量下限（去头后 >= 600 字符、>= 3 条带节号/条款的发现），
         与 report-provenance-check 对六视角报告的判据同口径；
      4) 必须回引 me-plan 的 plan_sha（DISPATCH-ID 或 PLAN-SHA），
         证明报告是读了案件卷之后写的。
    """
    errs: list[str] = []
    lines = text.splitlines()
    first = next((ln.strip() for ln in lines if ln.strip()), "")
    m_first = re.match(r"^PREJUDGE\s*[:：]\s*(PROCEED|BLOCK|ESCALATE)\b", first)
    if not m_first:
        errs.append("首行必须是 `PREJUDGE: PROCEED|BLOCK|ESCALATE`")
    elif m_first.group(1) != verdict:
        errs.append(f"首行 PREJUDGE={m_first.group(1)} 与 --verdict={verdict} 不符")
    body = [ln.strip() for ln in lines
            if ln.strip() and not re.match(r"^\s*[A-Z][A-Z0-9_-]*\s*[:：]", ln)]
    body_chars = len(re.sub(r"\s+", "", "".join(body)))
    if body_chars < 600:
        errs.append(f"正文 {body_chars} 字符 < 600（疑似只写头，A3）")
    section_hits = sum(1 for ln in body
                       if re.search(r"(?:Ch\d+\.\d+|§\d+(?:\.\d+)?|me\.md:\d+|判决[-\s]*\d+)", ln))
    if section_hits < 3:
        errs.append(f"带节号/条款/判决编号的正文行 {section_hits} < 3（无实质审查，A3）")
    # 签后改判：正文出现与首行不同的结论性判词
    others = [v for v in ("BLOCK", "ESCALATE", "PROCEED")
              if v != verdict and re.search(rf"PREJUDGE\s*[:：=]\s*{v}\b", text)]
    if others:
        errs.append(f"正文含与首行矛盾的判词 {others}（签后改判残留，A3）")
    # 标签只在「判决」区里找：报告开头引用 me.md 的四项表是常见写法，
    # 表里的反例列（「涉及教学方向」）不能污染真正的答案。
    scope = text
    m_j = re.search(r"^#{2,4}\s*判决", text, re.M)
    if m_j:
        scope = text[m_j.start():]
    # ESCALATE 是唯一需要作者出手的出口，交付物必须是「几乎做完的判断」而非转发。
    # 形式之外还验一条正向要件：「不判的原因」必须指向四类中的一类（me.md 要求写明第几条）。
    if verdict == "ESCALATE":
        for lab in ESCALATE_REQUIRED:
            content = _label_content(scope, lab)
            if content is None:
                errs.append(f"ESCALATE 报告缺标签 `{lab}：`（四项缺一即转发，不是 ESCALATE）")
            elif len(content) < 2:
                errs.append(f"ESCALATE 标签 `{lab}：` 后不足两个字")
        reason = _label_content(scope, "不判的原因") or ""
        if not ESC_REAL_REASONS.search(reason):
            if DELEGATED_CATEGORIES.search(reason):
                errs.append("「不判的原因」只写了已下放的类别（教学叙事/顺序/重心/方向、范围、章节结构/术语表述/详略）。"
                            "若实为契约偏离、教学取舍或方案取舍，自己判 PROCEED/BLOCK；"
                            "若确属 ARCH、defer 或方向问题，把真正命中的那一条写明"
                            "（如「批准新的 defer」），不要用教学类措辞作理由")
            elif HOLLOW_EVIDENCE.search(reason):
                errs.append("「不判的原因」只写了「证据不足」——那是还没去取证，不是 ESCALATE 理由。"
                            "先读源码、跑命令；确实取不到，写明已试过什么、还缺哪条证据")
            else:
                errs.append("「不判的原因」没有指向四类中的任何一类。me.md 要求写明命中哪一条："
                            "真 ARCH / 批准新 defer / 改项目定位·核心语义·维护责任 / 取证后无答案的事实问题。"
                            "「需要作者拍板」这类转述不是理由")
    # BLOCK 与 ESCALATE 的机械后果相同（都拦追认），所以同样不能是转发：
    # 必须有 MUST-FIX 和回退动作，且任何一条回退动作都不得交给作者。
    if verdict == "BLOCK":
        if "MUST-FIX" not in text:
            errs.append("BLOCK 报告必须含至少一条 `MUST-FIX`（具体缺陷 + 可执行修法）；"
                        "没有具体缺陷就不是 BLOCK：没问题判 PROCEED，需要作者判 ESCALATE")
        if not re.search(r"回退动作[*`_]*[ \t]*[：:]", scope):
            errs.append("BLOCK 报告必须给 `回退动作：`（主对话照着做的修法，或明确的"
                        "「不强制」/条件句），否则无法判断是不是转发")
        if BLOCK_FORWARD.search(scope):
            errs.append("BLOCK 的回退动作指向作者（转发）：给主对话照着做的修法；"
                        "确需作者决定就如实 ESCALATE 并写全四项")
    return errs


def cmd_me_result(args) -> int:
    """登记 me-agent 的 PREJUDGE 预审结论（不是已追认的 PASS）。"""
    db = Path(args.db)
    _, _, doc_id = doc_identity(args, db)
    step = args.step
    out = Path(args.out) if getattr(args, "out", "") else run_dir(args, doc_id, step)
    plan_path = out / f"me-plan-{step:02d}.json"
    if not plan_path.is_file():
        print(f"⛔ 缺 me-plan：{plan_path}（先跑 me-case）", file=sys.stderr)
        return 2
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    if str(plan.get("doc_id", "")) != doc_id or int(plan.get("step", -1)) != step:
        print(f"⛔ me-plan 属于 {plan.get('doc_id')} step {plan.get('step')}，"
              f"与本次 {doc_id} step {step} 不符", file=sys.stderr)
        return 2
    # 裁决 ⑥（B，防分裂）：案件卷捕获的产物 sha 必须与当前步骤登记 sha 一致——
    # 不一致即「me 预审跑在旧产物上」，登记后必然 sha 分裂、终态门判 (缺)。
    plan_asha = str(plan.get("artifact_sha", "") or "")
    cur_row = row_for(table_rows(db, "doc_step"), doc_id, step) or {}
    cur_sha = str(cur_row.get("sha", "") or "")
    if plan_asha and cur_sha and plan_asha != cur_sha:
        print(f"⛔ me-plan 的 artifact_sha 与当前步骤产物不符（{plan_asha[:12]}… ≠ "
              f"{cur_sha[:12]}…）：产物在 me-case 之后已变，先重跑 me-case",
              file=sys.stderr)
        return 2
    verdict = args.verdict.upper()
    if verdict not in ("PROCEED", "BLOCK", "ESCALATE"):
        print("⛔ --verdict 必须是 PROCEED|BLOCK|ESCALATE", file=sys.stderr)
        return 2
    # P1-2（loop-C）：me-plan 的 plan_sha 必须有对应的 me-case dispatch-plan 事件
    #（手改 me-plan 文件的 plan_sha/内容 → 无事件即穿帮）。
    me_plan_sha = str(plan.get("plan_sha", "") or "")
    me_plan_ev = [e for e in table_rows(db, "review_event")
                  if e.get("review_type") == "dispatch-plan"
                  and e.get("reviewer") == "me-agent"
                  and e.get("unit_ids") == me_plan_sha]
    if not me_plan_ev:
        print("⛔ me-plan 的 plan_sha 无对应的 me-case 事件（plan 文件被手改）",
              file=sys.stderr)
        return 2
    report = Path(args.report) if getattr(args, "report", "") else out / f"me-{step:02d}.md"
    if not report.is_file():
        print(f"⛔ 缺 me 预审报告：{report}", file=sys.stderr)
        return 2
    text = report.read_text(encoding="utf-8", errors="replace")
    _ferrs = report_finding_errors(text)
    if _ferrs:
        for e in _ferrs:
            print(f"⛔ {e}", file=sys.stderr)
        return 1
    if not re.search(rf"PREJUDGE\s*[:：]\s*{verdict}", text):
        print(f"⛔ 报告缺 PREJUDGE: {verdict}", file=sys.stderr)
        return 1
    # A3：手写 18 字节文件不得冒充满分预审。
    merrs = me_report_checks(text, verdict)
    if merrs:
        for e in merrs:
            print(f"⛔ {e}", file=sys.stderr)
        return 1
    # A3：报告必须回引本 plan（证明读过案件卷，主对话不读 plan 写不出 plan_sha）。
    plan_sha = str(plan.get("plan_sha", ""))
    if plan_sha and not re.search(
            rf"(?:DISPATCH-ID|PLAN-SHA|me-plan)\s*[:：=]?\s*`?{re.escape(plan_sha)}`?", text):
        print(f"⛔ 报告缺 PLAN-SHA/DISPATCH-ID: {plan_sha[:12]}…（A3：未绑定案件卷）",
              file=sys.stderr)
        return 1
    # R2：同一报告文件一旦登记过，不允许「改写后重新登记」覆盖旧判词。
    # 旧实现允许：写 BLOCK → 登记 → 把文件改成 PROCEED → 再登记（实测通过），
    # 这等于给了「签后改判」一条比 D04 更干净的路。正确做法见 me.md：
    # 重派一份新文件（me-XX-rereview.md），旧判词保留。
    rp = str(report.resolve())
    prev = [e for e in table_rows(db, "review_event")
            if e.get("reviewer") == "me-agent" and e.get("review_type") == "dispatch-result"
            and e.get("doc_id") == doc_id and str(e.get("seq")) == str(step)
            and str(Path(str(e.get("report_path", ""))).resolve()) == rp]
    if prev:
        prev_shas = {str(e.get("unit_sha", "")) for e in prev}
        cur = sha_file(report)
        if cur not in prev_shas:
            print(f"⛔ 该 me 报告文件已登记过且随后被改写（{report.name}）："
                  f"不得改写后重新登记。请重派一份新文件（me-XX-rereview.md），"
                  f"旧判词保留在账本里", file=sys.stderr)
            return 1
        print(f"⛔ 该 me 报告文件已登记过（{report.name}，判词未变）：重复登记不产生新证据",
              file=sys.stderr)
        return 1
    # F2-B：me 预审也必须有 transcript（含 plan_sha 与 token 行），
    # 防止主对话自己读 me-plan 后手写 600 字报告自演 me-agent。
    transcript = getattr(args, "transcript", "") or ""
    tp = Path(transcript) if transcript else None
    if tp is None or not tp.is_file():
        print("⛔ me-result 需要 --transcript（me-agent 会话记录）", file=sys.stderr)
        return 1
    tb = tp.read_text(encoding="utf-8", errors="replace")
    if plan_sha not in tb or not re.search(r"TOKENS-(?:IN|OUT)\s*[:：]\s*[1-9]\d*", tb):
        print("⛔ me transcript 未绑定 plan_sha 或 token 计数无效", file=sys.stderr)
        return 1
    status = "completed-pass" if verdict == "PROCEED" else "completed-fail"
    rsha = sha_file(report)
    # 裁决 ②A：me 预审同样绑定运行时 receipt（语义步 complete 只认 verified）。
    session_id = str(getattr(args, "session_id", "") or "").strip()
    me_ev = "weak"
    if session_id:
        r_ok, r_why = runtime_receipt_ok(session_id, plan_path.stat().st_mtime)
        # v2 Iceman-P1：me receipt 与 dispatch 同规格——token 交叉核对 +
        # 一次性消费（transcript 声称值 vs 运行库记录；一号不能两用）。
        if r_ok:
            rec = runtime_session_record(session_id)
            mi = re.search(r"TOKENS-IN\s*[:：]\s*(\d+)", tp.read_text(encoding="utf-8", errors="replace"))
            mo = re.search(r"TOKENS-OUT\s*[:：]\s*(\d+)", tp.read_text(encoding="utf-8", errors="replace"))
            if mi and mo and (int(mi.group(1)) != rec["tokens_in"]
                              or int(mo.group(1)) != rec["tokens_out"]):
                r_ok = False
                r_why = (f"transcript token 与运行时记录不符"
                         f"（{mi.group(1)}/{mo.group(1)} vs "
                         f"{rec['tokens_in']}/{rec['tokens_out']}）")
            if r_ok:
                used = [e for e in table_rows(db, "review_event")
                        if e.get("review_type") == "dispatch-result"
                        and e.get("reviewer") == "me-agent"
                        and f";session={session_id}" in (e.get("notes") or "")
                        and "evidence=verified" in (e.get("notes") or "")]
                if used:
                    r_ok = False
                    r_why = f"session 已被其他预审消费（{used[0].get('doc_id')} step {used[0].get('seq')}）"
        me_ev = "verified" if r_ok else "weak"
    notes = (f"recorded_at={now()};verdict={verdict};evidence={me_ev};"
             f"ratification=provisional;task_id={args.task_id};report_sha={rsha}")
    if session_id:
        notes += f";session={session_id}"
        if me_ev != "verified":
            notes += ";receipt_reject=runtime-lookup-failed"
    if not _v4_event(db, doc_id, step, "dispatch-result", status, "me-agent",
                     plan["plan_sha"], sha_file(report),
                     plan.get("artifact_sha", ""), str(report), notes):
        return 1
    # 输出必须被消费：me 报告里的发现也进 finding 表（open 会挡 ratify/后续 complete）。
    _n_me, _new_me = register_report_findings(
        db, doc_id, step, "me-agent", text, rsha)
    if _n_me:
        print(f"  已登记 {_n_me} 条 me 发现（open，须处置后才可 ratify）："
              + ", ".join(_new_me[:5]))
    print(f"ME-RESULT {doc_id} step {step}: PREJUDGE={verdict}（provisional，待作者按 unit 追认）")
    return 0


def _fresh_report_event(e: dict, want_sha: str) -> bool:
    """派发/预审事件必须绑定当前产物 sha，且报告文件仍在、sha 未变。"""
    if want_sha and str(e.get("doc_sha", "")) != want_sha:
        return False
    raw = str(e.get("report_path", "")).strip()
    if not raw:
        return False
    p = Path(raw)
    if not p.is_absolute():
        p = ROOT / p
    if not p.is_file():
        return False
    return bool(str(e.get("unit_sha", "")).strip()) and sha_file(p) == str(e.get("unit_sha", ""))


def _me_verdicts(db: Path, doc_id: str, step: str, want_sha: str = "") -> list[str]:
    """该步所有 me-agent 预审 verdict（PROCEED|BLOCK|ESCALATE）。

    W-R1 对抗复验修正：
    - want_sha 为空 → fail closed 返回 []（堵「空 sha 旁路」，别让空绑定事件成活 verdict）。
    - want_sha 非空 → BLOCK/ESCALATE 只按 doc_sha==step_sha 绑定判定（不依赖报告文件 sha，
      防「重写报告文件让旧 BLOCK 的 unit_sha 失配、被新鲜度过滤丢弃、后写 PROCEED 覆盖」）；
      PROCEED 仍需 _fresh_report_event 完整新鲜度（报告文件仍在且 sha 未变）。
    """
    if not want_sha:
        return []
    # me 判决必须属于本轮：产物 sha 未变的步骤（如大纲重跑）会让昨夜同 sha 的
    # me 事件看起来「新鲜」，ratify 因此用旧判决放行新轮——真实信任缺口。
    step_row = row_for(table_rows(db, "doc_step"), doc_id, int(step))
    started = ""
    if step_row:
        sm = re.search(r"started\s+([\dT:+\-]+)", str(step_row.get("notes", "")))
        started = sm.group(1) if sm else ""
    rows = [r for r in table_rows(db, "review_event")
            if r.get("doc_id") == doc_id and r.get("reviewer") == "me-agent"
            and r.get("review_type") == "dispatch-result" and r.get("seq") == str(step)
            and str(r.get("doc_sha", "") or "") == want_sha]
    if started:
        fresh = []
        for r in rows:
            rm = re.search(r"recorded_at=([\dT:+\-]+)", r.get("notes", ""))
            if rm and rm.group(1) >= started:
                fresh.append(r)
        rows = fresh
    out: list[str] = []
    for r in rows:
        m = re.search(r"verdict=(\w+)", r.get("notes", ""))
        if not m or m.group(1) not in ("PROCEED", "BLOCK", "ESCALATE"):
            continue
        v = m.group(1)
        # 阻断类只认 doc_sha 绑定（sticky，不因文件改写而消失——禁止弱化 sticky BLOCK）；
        # 放行类还要报告文件仍在且 sha 未变。
        if v in ("BLOCK", "ESCALATE") or _fresh_report_event(r, want_sha):
            out.append(v)
    return out


def _me_verdict_history(db: Path, doc_id: str, step: str) -> bool:
    """该步是否有过任何 me 判决事件（不论 sha/新鲜度）——区分「从未跑过」与
    「判决存在但被 sha/时间过滤」（deepseek-D-05：2/20 假阴性显示）。"""
    return any(e.get("review_type") == "dispatch-result"
               and e.get("reviewer") == "me-agent"
               and e.get("doc_id") == doc_id and str(e.get("seq")) == str(step)
               and re.search(r"verdict=(\w+)", e.get("notes") or "")
               for e in table_rows(db, "review_event"))


def me_integrity_errors(db: Path, doc_id: str, step: str, want_sha: str = "") -> list[str]:
    """B2：me 报告在登记后被改写 / 与账本判词不一致 → 视为篡改，一律拒绝。

    与 sticky BLOCK 互补：sticky 保证「BLOCK 不因后写 PROCEED 而消失」，
    本函数保证「已登记的报告文件不得在被读到时已经不是当初那份」。
    """
    errs: list[str] = []
    rows = [r for r in table_rows(db, "review_event")
            if r.get("doc_id") == doc_id and r.get("reviewer") == "me-agent"
            and r.get("review_type") == "dispatch-result" and r.get("seq") == str(step)
            and (not want_sha or str(r.get("doc_sha", "") or "") == want_sha)]
    # 与 _me_verdicts 同口径：只看本轮 started 之后登记的 me 事件。
    # 旧轮被改写的 me-10.md 不应阻断本轮的 me-10-rereview.md。
    step_row = row_for(table_rows(db, "doc_step"), doc_id, int(step))
    mstart = re.search(r"started\s+([\dT:+\-]+)", str((step_row or {}).get("notes", "")))
    if mstart:
        rows = [r for r in rows
                if (lambda m: m and m.group(1) >= mstart.group(1))(
                    re.search(r"recorded_at=([\dT:+\-]+)", r.get("notes", "")))]
    # 只看本步最后一次登记的 me 报告：被改写/被取代的旧文件不应永久阻断该 step，
    # 篡改事实仍留在账本里供事后审计（me-XX-rereview.md 是合法取代路径）。
    def _at(r):
        m = re.search(r"recorded_at=([\dT:+\-]+)", r.get("notes", ""))
        if m:
            return m.group(1)
        m2 = re.search(r"(\d{4}-\d\d-\d\dT\d\d)-(\d\d)-(\d\d)", r.get("review_id", ""))
        return f"{m2.group(1)}:{m2.group(2)}:{m2.group(3)}" if m2 else ""
    latest: dict[str, dict] = {}
    if rows:
        # now() 只有秒级分辨率：同秒并列时按账本插入序取后者（后登记的
        # me-XX-rereview.md 取代先登记的报告）。否则 max 取先出现者，会把
        # 已被取代的旧报告当「最新」而误判篡改（同秒三连注册即触发）。
        last = max(enumerate(rows), key=lambda t: (_at(t[1]), t[0]))[1]
        raw0 = str(last.get("report_path", "")).strip()
        if raw0:
            latest[raw0] = last
    for raw, r in latest.items():
        m = re.search(r"verdict=(\w+)", r.get("notes", ""))
        if not m:
            continue
        ledger_verdict = m.group(1)
        p = Path(raw) if Path(raw).is_absolute() else ROOT / raw
        if not p.is_file():
            errs.append(f"step {step}: me 报告已不存在（{raw}）")
            continue
        if sha_file(p) != str(r.get("unit_sha", "")):
            errs.append(f"step {step}: me 报告在登记后被改写（{p.name}），"
                        f"证据作废；须重派 me-agent 出新文件（me-XX-rereview.md）")
            continue
        first = next((ln.strip() for ln in
                      p.read_text(encoding="utf-8", errors="replace").splitlines()
                      if ln.strip()), "")
        fm = re.match(r"^PREJUDGE\s*[:：]\s*(PROCEED|BLOCK|ESCALATE)\b", first)
        if fm and fm.group(1) != ledger_verdict:
            errs.append(f"step {step}: me 报告首行 {fm.group(1)} 与账本 {ledger_verdict} "
                        f"不一致（签后改判），证据作废")
    return errs


def _me_verdict(db: Path, doc_id: str, step: str, want_sha: str = "") -> str:
    """兼容 wrapper：最新一条 verdict（终态门用，sticky 判定请用 _me_verdicts）。"""
    vs = _me_verdicts(db, doc_id, step, want_sha)
    return vs[-1] if vs else ""


def cmd_ratify(args) -> int:
    """按 unit 批量追认：provisional-frozen → completed-waived。

    A2/A4：两条互斥通道，账本上可区分——
      · 作者亲签：须 --author-evidence（session:<msg-id>，正文含本次操作摘要串），记 ratified-by-author；
      · 代签（作者明确授权的刚需）：无需证据，记 delegated-by-me-agent，
        并强制进入追认队列（delegated-review/<doc>-<unit>.md）供作者早上逐条处理。
    「代签」与「亲签」在账本用不同 reviewer 值，绝不写成同一个 author=xzhao。
    """
    db = Path(args.db)
    _, _, doc_id = doc_identity(args, db)
    unit = args.unit
    author_evidence = (getattr(args, "author_evidence", "") or "").strip()
    delegated = bool(getattr(args, "delegated", False))
    if not author_evidence and not delegated:
        print("⛔ ratify 需要二选一：--author-evidence <session:msgid>（亲签）或 "
              "--delegated（me-agent 代签，进追认队列）", file=sys.stderr)
        return 2
    if author_evidence and delegated:
        print("⛔ --author-evidence 与 --delegated 互斥", file=sys.stderr)
        return 2
    if delegated and (getattr(args, "author_sign", "") or "").strip():
        print("⛔ --delegated 不得同时给 --author-sign（代签不是作者亲签）",
              file=sys.stderr)
        return 2
    rows = table_rows(db, "doc_step")
    # C12：作者要求 14 步全为 completed-waived。非语义步（1/2）原先 complete 直接
    # 落 frozen、ratify 不认，导致它们永远到不了 waived。这里让 ratify 也接受
    # frozen（须同样有绑定当前 sha 的 me 预审），统一走代签通道。
    hits = [r for r in rows if r.get("doc_id") == doc_id and r.get("unit") == unit
            and r.get("status") in ("provisional-frozen", "completed-waived", "frozen")]
    if not hits:
        print(f"⛔ {doc_id} unit {unit} 无 provisional-frozen / frozen / completed-waived 步骤",
              file=sys.stderr)
        return 2
    waived = [r for r in hits if r.get("status") == "completed-waived"]
    fresh = [r for r in hits if r.get("status") in ("provisional-frozen", "frozen")]
    # 同一 unit 可有多步：已 waived 的步骤保持原状，新 provisional 的步骤
    # 仍应能继续 delegated ratify。旧实现见 waived 就整批拒绝，导致
    # 同 unit 的第二步（如 D01 ch12 的 step4）永远无法完成。
    if delegated and waived and not fresh:
        print("⛔ 该 unit 全部步骤已代签（completed-waived）："
              "如需作者亲签追认请用 --author-evidence", file=sys.stderr)
        return 2
    targets = fresh if delegated else hits
    if author_evidence and not waived and not any(
            r.get("status") == "provisional-frozen" for r in hits):
        print("⛔ 无可追认步骤", file=sys.stderr)
        return 2

    # 简化状态机：该 unit 仍有未关闭 finding → 不得 ratify。
    # deferred-approved 只有作者亲签才算关闭；带 delegated 前缀的旧豁免视为未关闭。
    unit_steps = {str(r["step"]) for r in hits}

    def _resolved_finding(f: dict) -> bool:
        return finding_resolved(f)

    open_f = [f for f in table_rows(db, "finding")
              if f.get("doc_id") == doc_id
              and str(f.get("step")) in unit_steps and not _resolved_finding(f)
              # 与 complete 同口径：只有 [HARD]（P0/P1）阻断 ratify；
              # [SHOULD] 由 step14 统一收口，不挡 unit 追认。
              and str(f.get("severity")) in ("P0", "P1")]
    if open_f:
        print("⛔ 该 unit 仍有未关闭 finding：" + ", ".join(
            f"{f.get('finding_id')}({f.get('status')})" for f in open_f[:8])
            + "；先修复并由原角色在新版本上复验，或作者亲签豁免", file=sys.stderr)
        return 2

    # 旧账里的 closed 不能直接当已验收：每个 report finding 必须能在
    # 「与源派发不同的 artifact sha」上找到原角色的复验派发。
    for r in hits:
        raw = str(r.get("artifact_path", "") or "")
        art = Path(raw) if raw else None
        if art is not None and not art.is_absolute():
            art = ROOT / art
        serrs = step_recheck_errors(
            db, doc_id, int(r["step"]),
            art if art is not None and art.is_file() else None)
        if serrs:
            print(f"⛔ unit 内 step {r['step']} 的 finding 没有在新版本上复验："
                  + "；".join(serrs[:3]) + "；先 --reopen 修复并重派原角色",
                  file=sys.stderr)
            return 2

    # 收紧口径（作者裁定 3）：me-agent 的 BLOCK/ESCALATE 必须有机械后果。
    # 正常 PROCEED 直接放行；BLOCK/ESCALATE 必须作者显式 --override-block --reason，
    # 并留 open P0。缺 me 预审记录也 fail closed。
    override = bool(getattr(args, "override_block", False))
    reason = (getattr(args, "reason", "") or "").strip()
    missing: list[str] = []
    blocking: list[tuple[str, str]] = []
    for r in hits:
        # W-R1 #2：用当前 step sha 做新鲜度绑定，只认绑定产物的 me 预审；
        # sticky BLOCK——同 sha 下任何一条 fresh BLOCK/ESCALATE 都拦截，
        # 后写 PROCEED 不能覆盖（堵 append 伪造 PROCEED 绕过 override）。
        step_sha = str(r.get("sha", "") or "")
        vs = _me_verdicts(db, doc_id, r["step"], step_sha)
        if not vs:
            missing.append(r["step"])
        else:
            sticky = next((v for v in reversed(vs) if v in ("BLOCK", "ESCALATE")), "")
            if sticky:
                blocking.append((r["step"], sticky))
    if missing:
        print(f"⛔ 缺 me 预审记录：unit {unit} 的 step {','.join(missing)}；先跑 me-case/me-result",
              file=sys.stderr)
        return 2
    # B2：判定前先查 me 报告完整性（登记后被改写 / 首行与账本不符 → 证据作废）
    integ: list[str] = []
    for r in hits:
        integ += me_integrity_errors(db, doc_id, r["step"], str(r.get("sha", "") or ""))
    if integ:
        for e in integ:
            print(f"⛔ {e}", file=sys.stderr)
        return 2
    if blocking:
        desc = ", ".join(f"step{s}:{v}" for s, v in blocking)
        if not override:
            print(f"⛔ me 判 BLOCK/ESCALATE，拒绝追认：{desc}", file=sys.stderr)
            print("确要放行：--override-block --reason <理由>（留 open P0，作者亲签证据）",
                  file=sys.stderr)
            return 2
        if not reason:
            print("⛔ --override-block 必须带 --reason（留痕）", file=sys.stderr)
            return 2
        # BLOCK 放行属于作者级决定：代签通道不得放行（me.md 不允许代裁的范围）。
        if delegated and not author_evidence:
            print("⛔ BLOCK/ESCALATE 的 override 只能由作者亲签（--author-evidence），"
                  "不得代签放行", file=sys.stderr)
            return 2

    # A4：亲签证据按 best-effort 校验，摘要串写入 notes 供事后审计。
    if author_evidence:
        digest_src = f"{doc_id}|{unit}|" + ",".join(
            f"{r['step']}:{r.get('sha', '')}" for r in sorted(hits, key=lambda x: x["step"]))
        ev_ok, ev_why = author_evidence_ok(author_evidence, doc_id, unit,
                                           digest=digest_src)
        if not ev_ok:
            print(f"⛔ --author-evidence 校验失败：{ev_why}"
                  "（需有效作者证据：session:<message-id>，须含本次操作摘要串）", file=sys.stderr)
            return 2

    signer = "ratified-by-author" if author_evidence else "delegated-by-me-agent"
    # waived 表示「经代签放行、待作者复核」，不得计作 14/14 已验证完成。
    # w4-ev2：完成态统一 completed-waived；「作者亲签」由本事件的 reviewer=
    # ratified-by-author 留痕（skip-audit 与 pending-review 按事件消警/出队）。
    new_status = "completed-waived"
    for r in targets:
        notes = (r.get("notes", "") + " | " if r.get("notes", "") else "") + \
                f"{signer} {now()}"
        if blocking and override:
            notes += "; me-override=" + ",".join(f"{s}:{v}" for s, v in blocking) + f"; reason={reason}"
        ledger_update(db, "doc_step", {"doc_id": doc_id, "step": r["step"]},
                      {"status": new_status, "notes": notes})
    if blocking and override:
        for step, verdict in blocking:
            ledger_append(db, "finding", {
                "finding_id": f"ME-OVERRIDE-{doc_id}-{step}".replace("/", "_"),
                "doc_id": doc_id, "step": step, "severity": "P0", "rule": "me-override",
                "location": "", "evidence": f"me PREJUDGE={verdict}; {signer} override: {reason}",
                "status": "open", "decision_id": "", "defer_until": "", "defer_consequence": "",
            })
    ratify_notes = f"steps={','.join(r['step'] for r in targets)}"
    if author_evidence and author_evidence.startswith("session:"):
        # D-01：亲签摘要串落事件，事后可对 session 消息正文逐条核对。
        ratify_notes += f";digest={digest_src}"
    if blocking and override:
        ratify_notes += ";override=" + ",".join(f"{s}:{v}" for s, v in blocking)
    if not _v4_event(db, doc_id, 0, "unit-ratify", "completed-pass", signer,
                     unit, "", "", args.note or "", ratify_notes):
        return 1
    if delegated:
        # 同一 unit 可能有多次代签（如 step3 之后又有 step4）：每次都按整个 unit
        # 重写队列，早先 waived 的步骤不能被后一次覆盖掉。
        _write_delegated_queue(db, doc_id, unit, hits)
    print(f"RATIFY {doc_id} unit {unit}: " + ",".join(r["step"] for r in hits)
          + f" → {new_status}（{signer}）"
          + ("（me override 已留 P0）" if blocking and override else ""))
    if delegated:
        print(f"  追认队列：{_delegated_queue_path(doc_id, unit, db)}")
    return 0


DELEGATED_DIR = ROOT / "tmp" / "delegated-review"
# 裁决 ⑦：作者 checkpoint 索引——非阻断、不请求、不看无成本。
# 每语义步 provisional-frozen 后追加一行（案件卷+报告指针），作者想看时一眼可及。
CHECKPOINT_INDEX = ROOT / "tmp" / "author-checkpoints" / "index.md"


def _delegated_queue_path(doc_id: str, unit: str, db: Path | None = None) -> Path:
    # self-test 不得写真实追认目录（否则夹具产物会混进作者早上的清单）。
    base = Path(os.environ["WORKFLOW_DELEGATED_DIR"]) \
        if os.environ.get("WORKFLOW_DELEGATED_DIR") else DELEGATED_DIR
    # F2-F：副本账本（评审/审计用）的代签不得污染作者早上的真实清单。
    suffix = ""
    if db is not None and db.resolve() != DEFAULT_DB.resolve():
        suffix = "-db" + hashlib.sha256(str(db.resolve()).encode()).hexdigest()[:10]
    return base / f"{doc_id.replace('/', '__')}-{unit}{suffix}.md"


def _write_delegated_queue(db: Path, doc_id: str, unit: str,
                            hits: list[dict]) -> None:
    """代签后落一份作者早上的追认清单（A2：可区分 + 可逐条处理）。"""
    _delegated_queue_path(doc_id, unit, db).parent.mkdir(parents=True, exist_ok=True)
    lines = [f"# 代签追认队列：{doc_id} / unit {unit}", "",
             "> 由 me-agent 代签（delegated-by-me-agent）。作者逐条读，",
             "> 追认 → 保持完成态；推翻 → `workflow-run start --reopen --reason`。", ""]
    for r in sorted(hits, key=lambda x: safe_int(x["step"])):
        step = r["step"]
        vs = _me_verdicts(db, doc_id, step, str(r.get("sha", "")))
        verdict = vs[-1] if vs else "(缺)"
        art = r.get("artifact_path", "")
        lines += [
            f"## step {step} — {STEP_NAMES.get(safe_int(step), '')}",
            f"- me 判决：**{verdict}**",
            f"- 产物：`{art}`",
            f"- 产物 sha：`{r.get('sha', '')}`",
            f"- 预期新信息：{r.get('expected_new_info', '')}",
            f"- 轮次：{r.get('round', '')}",
            "",
        ]
        # me 报告可能在运行目录，也可能由 me-result 指定到别处；
        # 先从账本里该步最近一条 me 事件取真实路径，取不到再退回运行目录。
        me_file: Path | None = None
        for e in reversed(table_rows(db, "review_event")):
            if (e.get("reviewer") == "me-agent"
                    and e.get("review_type") == "dispatch-result"
                    and e.get("doc_id") == doc_id and str(e.get("seq")) == str(step)):
                raw = str(e.get("report_path", "")).strip()
                if raw:
                    cand = Path(raw) if Path(raw).is_absolute() else ROOT / raw
                    if cand.is_file():
                        me_file = cand
                        break
        if me_file is None:
            cand = run_dir(type("A", (), {"runs": str(DEFAULT_RUNS)})(),
                           doc_id, safe_int(step)) / f"me-{safe_int(step):02d}.md"
            me_file = cand if cand.is_file() else None
        if me_file is not None:
            txt = me_file.read_text(encoding="utf-8", errors="replace").strip().splitlines()
            lines.append("<details><summary>me 预审摘录</summary>")
            lines += ["", "```"] + txt[:60] + ["```", "", "</details>", ""]
    path = _delegated_queue_path(doc_id, unit, db)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def cmd_dispatch(args) -> int:
    p = Path(args.package)
    if not p.is_file():
        print(f"⛔ 缺输入包：{p}", file=sys.stderr)
        return 2
    try:
        pkg = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"⛔ 输入包不是合法 JSON：{e}", file=sys.stderr)
        return 2
    required = ("position", "previous", "glossary", "decisions")
    missing = [k for k in required if k not in pkg]
    if missing:
        print(f"⛔ 输入包缺四项必填：{', '.join(missing)}（无效派发）", file=sys.stderr)
        return 2
    print(f"# 派发：step {args.step} / role {args.role}")
    print(f"本任务在全篇中的位置：{pkg['position']}")
    print(f"前一单元结论：{pkg['previous']}")
    print(f"相关术语表：{json.dumps(pkg['glossary'], ensure_ascii=False)}")
    print(f"已裁决事项：{json.dumps(pkg['decisions'], ensure_ascii=False)}")
    print("\n回报格式：id / location / severity / rule / evidence / one_line_fix；每条 ≤100 字。")
    return 0


def cmd_inject(args) -> int:
    cmd = [sys.executable, str(INJECT), "--layer", args.layer]
    if args.task:
        cmd += ["--task", args.task]
    for t in args.trigger:
        cmd += ["--trigger", t]
    for e in (args.extra or []):
        cmd += ["--extra", e]
    for b in (args.brief or []):
        cmd += ["--brief", b]
    if args.manifest:
        cmd += ["--manifest", "--out", args.manifest]
    return subprocess.run(cmd, cwd=ROOT).returncode


def _ns(**kw):
    base = dict(db=str(DEFAULT_DB), checklists=str(DEFAULT_CHECKLISTS), runs=str(DEFAULT_RUNS),
                doc="", stage="", doc_name="", step=1, expected_new_info="x",
                new_info_proxy=["root_cause"], reopen=False, reason="self-test",
                allow_parallel=False, d00=False, layer="all", task="", trigger=[],
                new_info_hit="yes", artifact="", reports="", manifest="",
                new_info_evidence=[], author_sign="SELF-TEST",
                code_path="", role="", package="", replay=False,
                code_file=[], related_code="", symbol="", relation="reads", force=False,
                delegated=False, author_evidence="", override_block=False, note="")
    base[GATE_STUB_ATTR] = True   # self-test 专用依赖注入，CLI 不可达
    base.update(kw)
    return argparse.Namespace(**base)


def _fix_ck(ck_templates: dict, ck_dir: Path, runs: Path, doc: str, step: int,
            art: Path | str) -> None:
    """self-test 夹具：把某 run_dir 的 checklist 重写为可过门、指向当步产物的形态。"""
    cp = runs / doc.replace("/", "__") / f"step-{step:02d}" / "checklist.md"
    cp.parent.mkdir(parents=True, exist_ok=True)
    cp.write_text(ck_templates[step].replace("{ARTIFACT}", str(art)), encoding="utf-8")


# ---------------------------------------------------------------------------
# 接线段：声明表驱动的 liveness + potency（me-decision-001）
# ---------------------------------------------------------------------------
WIRE_MARKER = "WIRE-INJECT"
_WIRE_HITS: dict[str, int] = {}


def _wire_hit(name: str) -> None:
    _WIRE_HITS[name] = _WIRE_HITS.get(name, 0) + 1


def _wire_gate_symbols(cmd) -> list[str]:
    """从 run_gate 的 argv 里认出命令门；SCOPE 带 --fact 记作 SCOPE--fact。"""
    vals = [str(x) for x in (cmd or [])]
    out: list[str] = []
    for sym, path in (("OUTLINE", OUTLINE), ("TESTCLAIM", TESTCLAIM),
                      ("CH6", CH6), ("CODE_EXCELLENCE", CODE_EXCELLENCE),
                      ("SCOPE", SCOPE), ("ANCHORZERO", ANCHORZERO),
                      ("CITATION", CITATION), ("FINALVIEW", FINALVIEW)):
        if str(path) not in vals:
            continue
        out.append("SCOPE--fact" if sym == "SCOPE" and "--fact" in vals else sym)
    return out


def _wire_benign(name: str):
    """与门真实返回类型一致的放行值；让流程能继续走到后面的门。"""
    if name == "validate_checklist":
        return [], []
    if name == "code_step_evidence":
        return [], "new", ""
    if name in ("ledger_check", "run_gate"):
        return 0
    return []


def _wire_benign_wrap(name: str):
    def inner(*_a, **_kw):
        _wire_hit(name)
        if name == "run_gate":
            cmd = _a[1] if len(_a) > 1 else _kw.get("cmd", [])
            for sym in _wire_gate_symbols(cmd):
                _wire_hit("run_gate:" + sym)
        return _wire_benign(name)
    inner.__name__ = f"wire_{name}"
    return inner


def _wire_inject_wrap(name: str):
    def inner(*_a, **_kw):
        _wire_hit(name)
        print(f"{WIRE_MARKER}:{name}", file=sys.stderr)
        val = _wire_benign(name)
        if isinstance(val, tuple):
            return [f"{WIRE_MARKER}:{name}"], *val[1:]
        if isinstance(val, int):
            return 1
        return [f"{WIRE_MARKER}:{name}"]
    inner.__name__ = f"wire_inject_{name}"
    return inner


def _wire_symbol_inject(sym: str):
    def inner(*_a, **_kw):
        cmd = _a[1] if len(_a) > 1 else _kw.get("cmd", [])
        _wire_hit("run_gate")
        syms = _wire_gate_symbols(cmd)
        for s in syms:
            _wire_hit("run_gate:" + s)
        if sym in syms:
            print(f"{WIRE_MARKER}:{sym}", file=sys.stderr)
            return 1
        return 0
    inner.__name__ = f"wire_run_gate_{sym}"
    return inner


def _wire_overrides(inject: str = "", symbol: str = "") -> dict:
    out: dict = {}
    for name in WIRE_GATES:
        if symbol and name == "run_gate":
            out[name] = _wire_symbol_inject(symbol)
        elif inject == name:
            out[name] = _wire_inject_wrap(name)
        else:
            out[name] = _wire_benign_wrap(name)
    return out


def _wire_apply(overrides: dict) -> dict:
    old: dict = {}
    for name, fn in overrides.items():
        old[name] = globals().get(name)
        globals()[name] = fn
    return old


def _wire_restore(old: dict) -> None:
    for name, fn in old.items():
        globals()[name] = fn


class _WireRc:
    returncode = 0
    stdout = ""
    stderr = ""


def _wire_subprocess_guard():
    """只拦重门/演示门；切片与 assertion-set 必须真跑。"""
    orig = subprocess.run

    def run(cmd, *a, **kw):
        text = (" ".join(str(x) for x in cmd)
                if isinstance(cmd, (list, tuple)) else str(cmd))
        if any(t in text for t in ("code-quality-ratchet.py",
                                   "outline-landing-check.py",
                                   "code-publication-check.py")):
            return _WireRc()
        return orig(cmd, *a, **kw)
    return orig, run


def _wiring_discovery_errors() -> list[str]:
    """新增门不填表即红：入口函数新增模块函数调用必须分类。"""
    tree = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    fns = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    mod_fns = set(fns)
    errs: list[str] = []
    # 同名模块级函数重复定义 = 后一个静默覆盖前一个。7769027cc 的
    # freeze_integrity_errors fail-closed 修复就是这样被旧版覆盖的。
    seen_defs: set[str] = set()
    for node in tree.body:
        if not isinstance(node, ast.FunctionDef):
            continue
        if node.name in seen_defs:
            errs.append(f"模块级函数 {node.name} 重复定义（行 {node.lineno}）："
                        "后一个会静默覆盖前一个，必须删除其中一个")
        seen_defs.add(node.name)
    for entry in ("cmd_complete", "cmd_dispatch_result", "cmd_ratify"):
        node = fns.get(entry)
        if node is None:
            errs.append(f"接线断言：入口 {entry} 不存在")
            continue
        called = {c.func.id for c in ast.walk(node)
                  if isinstance(c, ast.Call) and isinstance(c.func, ast.Name)}
        for name in sorted((called & mod_fns) - set(WIRE_GATES) - WIRE_NON_GATES):
            errs.append(f"{entry} 调用了未分类的模块函数 {name}：若它以错误"
                        "列表/returncode 直接决定命令失败，必须登记 WIRE_GATES "
                        "并补 liveness/potency；否则登记 WIRE_NON_GATES 并写理由")
    node = fns.get("cmd_complete")
    found: set[str] = set()
    if node is not None:
        for c in ast.walk(node):
            if (isinstance(c, ast.Call) and isinstance(c.func, ast.Name)
                    and c.func.id == "run_gate"):
                for arg in c.args[1:]:
                    for n in ast.walk(arg):
                        if (isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                                and n.func.id == "str" and n.args
                                and isinstance(n.args[0], ast.Name)):
                            # 只认工具路径常量（ROOT/artifact/sc 等变量不是门）。
                            val = globals().get(n.args[0].id)
                            if isinstance(val, Path) and val.parent == ROOT / "tools":
                                found.add(n.args[0].id)
    want = {s.replace("--fact", "") for s in WIRE_GATE_SYMBOLS}
    if found != want:
        errs.append(f"cmd_complete 的 run_gate 命令门与声明表不符："
                    f"缺 {sorted(want - found)}，多 {sorted(found - want)}")
    return errs


def _wiring_selftest(db: Path, root: Path, runs: Path) -> int:
    """声明表驱动的接线自测：命令入口是否真的走到门，门是否有否决力。"""
    import contextlib
    import io

    doc = "tmp/wire-fixture"
    art = root / "artifact.md"
    reports = root / "wire-reports"
    reports.mkdir(exist_ok=True)
    manifest = reports / "manifest.json"
    manifest.write_text("{}", encoding="utf-8")
    freeze_dir = root / "wire-freeze"
    freeze_dir.mkdir(exist_ok=True)
    freeze_art = freeze_dir / "code-freeze.json"
    freeze_art.write_text(json.dumps({"aggregate_sha": "", "files": []}),
                          encoding="utf-8")
    # step6 的 CE 证据重放门要有可解析的命令；liveness 只记调用点，
    # potency 注入错误后 complete 必须失败。
    (reports / "design-review.md").write_text(
        f"CE-01: PASS | evidence: python3 tools/code-excellence-check.py "
        f"--freeze {freeze_art}\n", encoding="utf-8")

    def _ensure(step: int, status: str = "in-progress", artifact: Path = art,
                unit: str = "") -> None:
        ckf = runs / doc.replace("/", "__") / f"step-{step:02d}" / "checklist.md"
        ckf.parent.mkdir(parents=True, exist_ok=True)
        ckf.write_text(
            f"- [x] S{step:02d}-1 | 结论：ok | 证据：python3 tools/scope-check.py "
            f"{artifact} | 位置：§1\n", encoding="utf-8")
        vals = {"doc_id": doc, "stage": "tmp", "doc": "wire-fixture",
                "step": str(step), "unit": unit or STEP_TO_UNIT[step],
                "status": status, "artifact_path": str(artifact),
                "sha": sha_file(artifact) if artifact.is_file() else "",
                "frozen_at": "", "assertion_set_sha": "",
                "expected_new_info": "x", "new_info_proxy": "", "new_info_hit": "",
                "round": "1", "notes": "started 2099-01-01T00:00:00"}
        if row_for(table_rows(db, "doc_step"), doc, step):
            sets = {k: v for k, v in vals.items() if k not in ("doc_id", "step")}
            ledger_update(db, "doc_step", {"doc_id": doc, "step": str(step)}, sets)
        else:
            ledger_append(db, "doc_step", vals)

    def _args(step: int, stub: bool, report_dir: Path | None,
              artifact: Path):
        a = _ns(db=str(db), doc="wire-fixture", stage="tmp", step=step,
                runs=str(runs), artifact=str(artifact),
                reports=str(report_dir) if report_dir else "",
                manifest=str(manifest) if report_dir else "",
                new_info_hit="no")
        a.__dict__[GATE_STUB_ATTR] = stub
        return a

    def _run_complete(step: int, *, stub: bool, report_dir: Path | None = None,
                      artifact: Path = art, inject: str = "",
                      symbol: str = ""):
        _ensure(step, artifact=artifact)
        if step == 2:
            _ensure(1, status="frozen", artifact=art, unit="scope")
        # step1/2 的审计门要求「绑定当前 sha 的 dispatch-result」；
        # 接线段也必须走同一条生产链（否则门在自测里不可达）。
        if AUDIT_ROLE_FOR_STEP.get(step) and _audit_step_ready(
                db, runs, doc, step, artifact) != 0:
            return 1, "audit dispatch failed"
        orig_sub = subprocess.run
        subprocess.run = _wire_subprocess_guard()[1]
        old = _wire_apply(_wire_overrides(inject=inject, symbol=symbol))
        err = io.StringIO()
        try:
            with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                rc = cmd_complete(_args(step, stub, report_dir, artifact))
        finally:
            _wire_restore(old)
            subprocess.run = orig_sub
        return rc, err.getvalue()

    def _fail(msg: str) -> int:
        print(f"SELF-TEST FAIL: {msg}")
        return 1

    disc = _wiring_discovery_errors()
    if disc:
        return _fail("接线声明表未覆盖入口调用：" + "；".join(disc))
    missing_defs = [n for n in WIRE_GATES if not callable(globals().get(n))]
    if missing_defs:
        return _fail(f"WIRE_GATES 登记了不存在的门：{missing_defs}")

    seen: set[str] = set()

    # Phase 1：stub 形态（--reports 缺省）。事故四的原始形态（把门重新嵌回
    # `args.reports and not GATE_STUB`）会让这些命中归零，因此必须走这条路径。
    _WIRE_HITS.clear()
    for step, artifact in ((1, art), (2, art), (3, art), (5, freeze_art),
                           (10, art), (12, art), (13, art), (14, art)):
        rc, err = _run_complete(step, stub=True, artifact=artifact)
        if rc != 0:
            return _fail(f"接线段 phase1 step {step} rc={rc}：{err[-500:]}")
    p1 = dict(_WIRE_HITS)
    for name in ("validate_checklist", "check_required_evidence",
                 "run_evidence_logged", "evidence_log_errors",
                 "run_must_cmd_checks", "ledger_check", "step_recheck_errors",
                 "stale_role_reports", "run_gate"):
        if not p1.get(name):
            return _fail(f"phase1（stub 形态）没有执行到门 {name}：装置没接上")
        seen.add(name)
    for sym in ("OUTLINE", "TESTCLAIM", "CH6", "CODE_EXCELLENCE", "SCOPE",
                "ANCHORZERO", "SCOPE--fact"):
        if not p1.get("run_gate:" + sym):
            return _fail(f"phase1 没有执行到命令门 {sym}：门被摘掉或条件被短路")
        seen.add("run_gate:" + sym)

    # Phase 2：--reports 分支（report 门与 CITATION/FINALVIEW）。
    _WIRE_HITS.clear()
    rc, err = _run_complete(14, stub=False, report_dir=reports)
    if rc != 0:
        return _fail(f"接线段 phase2（report 分支）rc={rc}：{err[-500:]}")
    p2 = dict(_WIRE_HITS)
    for name in ("check_reports", "report_binding_errors", "receipt_errors"):
        if not p2.get(name):
            return _fail(f"phase2 没有执行到门 {name}：报告分支没接上")
        seen.add(name)
    for sym in ("CITATION", "FINALVIEW"):
        if not p2.get("run_gate:" + sym):
            return _fail(f"phase2 没有执行到命令门 {sym}")
        seen.add("run_gate:" + sym)

    # Phase 3：代码步的冻结完整性/代码窗口门（stub 形态会跳过它们）。
    _WIRE_HITS.clear()
    rc, err = _run_complete(5, stub=False, report_dir=reports, artifact=freeze_art)
    if rc != 0:
        return _fail(f"接线段 phase3（step5）rc={rc}：{err[-500:]}")
    p3 = dict(_WIRE_HITS)
    for name in ("freeze_integrity_errors", "code_step_evidence",
                 "replay_evidence"):
        if not p3.get(name):
            return _fail(f"phase3 没有执行到门 {name}")
        seen.add(name)

    # 直接执行 freeze_integrity_errors 的函数体：它此前在自测里是死线
    # （gate-liveness 探针实测 0 次），死线等于没有回归防护。
    code = root / "wire-code.rs"
    code.write_text("pub fn wire() {}\n", encoding="utf-8")
    files = [{"path": str(code), "sha": sha_file(code)}]
    agg = hashlib.sha256("\n".join(
        f"{f['path']}\t{f['sha']}" for f in sorted(
            files, key=lambda x: x["path"])).encode("utf-8")).hexdigest()
    good_freeze = root / "wire-freeze-good" / "code-freeze.json"
    good_freeze.parent.mkdir(exist_ok=True)
    good_freeze.write_text(json.dumps({"aggregate_sha": agg, "files": files}),
                           encoding="utf-8")
    if freeze_integrity_errors(good_freeze):
        return _fail("freeze_integrity_errors 对合法冻结判红")
    bad_freeze = root / "wire-freeze-bad" / "code-freeze.json"
    bad_freeze.parent.mkdir(exist_ok=True)
    bad_freeze.write_text(json.dumps({"aggregate_sha": "f" * 64, "files": files}),
                          encoding="utf-8")
    if not freeze_integrity_errors(bad_freeze):
        return _fail("freeze_integrity_errors 未拦住被手改的 aggregate_sha")
    # fail-closed：产物缺失不能静默返回「无错误」（7769027cc 的修复曾被
    # 同名旧版覆盖；这里直接钉住，防止再次回归）。
    if not freeze_integrity_errors(None):
        return _fail("freeze_integrity_errors 对 None 产物 fail-open")
    if not freeze_integrity_errors(root / "wire-no-such-freeze.json"):
        return _fail("freeze_integrity_errors 对缺失产物 fail-open")

    # Phase 4：dispatch-result 的 plan_integrity_errors。
    _WIRE_HITS.clear()
    plan_path = root / "wire-plan.json"
    plan_path.write_text(json.dumps({
        "doc_id": doc, "step": 4, "plan_sha": "p" * 64,
        "roles": {"editor": {"prompt_sha": "s" * 64}}}), encoding="utf-8")
    wire_report = root / "wire-report.md"
    wire_report.write_text("x", encoding="utf-8")
    old = _wire_apply(_wire_overrides())
    try:
        cmd_dispatch_result(_ns(db=str(db), plan=str(plan_path), role="editor",
                                report=str(wire_report), task_id="wire",
                                transcript="", tokens_in="1", tokens_out="1"))
    finally:
        _wire_restore(old)
    if not _WIRE_HITS.get("plan_integrity_errors"):
        return _fail("dispatch-result 没有执行到 plan_integrity_errors")
    seen.add("plan_integrity_errors")
    if not _WIRE_HITS.get("report_finding_errors"):
        return _fail("dispatch-result 没有执行到 report_finding_errors")
    seen.add("report_finding_errors")

    # Phase 5：ratify 的 me_integrity_errors（sticky BLOCK 已有专项用例）。
    _WIRE_HITS.clear()
    rdoc = "tmp/wire-ratify"
    if not row_for(table_rows(db, "doc_step"), rdoc, 4):
        ledger_append(db, "doc_step", {
            "doc_id": rdoc, "stage": "tmp", "doc": "wire-ratify", "step": "4",
            "unit": "ch12", "status": "provisional-frozen",
            "artifact_path": str(art), "sha": sha_file(art)})
    old = _wire_apply({
        "me_integrity_errors": _wire_benign_wrap("me_integrity_errors"),
        "_me_verdicts": lambda *_a, **_kw: ["PROCEED"],
    })
    try:
        cmd_ratify(_ns(db=str(db), doc="wire-ratify", stage="tmp", unit="ch12",
                       delegated=True, author_evidence="", author_sign="",
                       note="", reason="", override_block=False))
    finally:
        _wire_restore(old)
    if not _WIRE_HITS.get("me_integrity_errors"):
        return _fail("ratify 没有执行到 me_integrity_errors")
    seen.add("me_integrity_errors")

    unseen = set(WIRE_GATES) - seen
    if unseen:
        return _fail(f"声明表里的门没有被任何 liveness 夹具覆盖：{sorted(unseen)}")

    # Potency：逐门注入一条错误，命令必须失败且错误可见。
    def _pot(name: str, step: int, *, stub: bool,
             report_dir: Path | None = None, artifact: Path = art) -> int:
        rc, err = _run_complete(step, stub=stub, report_dir=report_dir,
                                artifact=artifact, inject=name)
        if rc == 0 or f"{WIRE_MARKER}:{name}" not in err:
            return _fail(f"门 {name} 没有否决力（rc={rc}，未见注入错误）："
                         f"{err[-300:]}")
        return 0

    for name in ("validate_checklist", "check_required_evidence",
                 "run_evidence_logged", "evidence_log_errors",
                 "run_must_cmd_checks", "ledger_check"):
        if _pot(name, 1, stub=True):
            return 1
    for name in ("step_recheck_errors", "stale_role_reports"):
        if _pot(name, 14, stub=True):
            return 1
    for name in ("freeze_integrity_errors", "code_step_evidence",
                 "replay_evidence"):
        if _pot(name, 5, stub=False, report_dir=reports, artifact=freeze_art):
            return 1
    for name in ("check_reports", "report_binding_errors", "receipt_errors"):
        if _pot(name, 14, stub=False, report_dir=reports):
            return 1

    def _pot_symbol(sym: str, step: int, *, stub: bool,
                    report_dir: Path | None = None,
                    artifact: Path = art) -> int:
        rc, err = _run_complete(step, stub=stub, report_dir=report_dir,
                                artifact=artifact, symbol=sym)
        if rc == 0 or f"{WIRE_MARKER}:{sym}" not in err:
            return _fail(f"命令门 {sym} 没有否决力（rc={rc}）：{err[-300:]}")
        return 0

    for sym, step, stub, art_ in (
            ("SCOPE", 1, True, art), ("ANCHORZERO", 2, True, art),
            ("SCOPE--fact", 2, True, art), ("OUTLINE", 3, True, art),
            ("CODE_EXCELLENCE", 5, True, freeze_art),
            ("TESTCLAIM", 10, True, art), ("CH6", 12, True, art)):
        if _pot_symbol(sym, step, stub=stub, artifact=art_):
            return 1
    for sym in ("CITATION", "FINALVIEW"):
        if _pot_symbol(sym, 14, stub=False, report_dir=reports):
            return 1

    # plan_integrity_errors / me_integrity_errors 的 potency。
    old = _wire_apply({"plan_integrity_errors":
                       _wire_inject_wrap("plan_integrity_errors")})
    try:
        rc = cmd_dispatch_result(_ns(db=str(db), plan=str(plan_path), role="editor",
                                     report=str(wire_report), task_id="wire",
                                     transcript="", tokens_in="1", tokens_out="1"))
    finally:
        _wire_restore(old)
    if rc == 0:
        return _fail("plan_integrity_errors 注入错误后 dispatch-result 仍成功")
    old = _wire_apply({
        "report_finding_errors": _wire_inject_wrap("report_finding_errors"),
        "plan_integrity_errors": _wire_benign_wrap("plan_integrity_errors")})
    try:
        rc = cmd_dispatch_result(_ns(db=str(db), plan=str(plan_path), role="editor",
                                     report=str(wire_report), task_id="wire",
                                     transcript="", tokens_in="1", tokens_out="1"))
    finally:
        _wire_restore(old)
    if rc == 0:
        return _fail("report_finding_errors 注入错误后 dispatch-result 仍成功")
    old = _wire_apply({"me_integrity_errors":
                       _wire_inject_wrap("me_integrity_errors"),
                       "_me_verdicts": lambda *_a, **_kw: ["PROCEED"]})
    try:
        rc = cmd_ratify(_ns(db=str(db), doc="wire-ratify", stage="tmp",
                            unit="ch12", delegated=True, author_evidence="",
                            author_sign="", note="", reason="",
                            override_block=False))
    finally:
        _wire_restore(old)
    if rc == 0:
        return _fail("me_integrity_errors 注入错误后 ratify 仍成功")

    print(f"WIRING OK: {len(WIRE_GATES)} gates, {len(WIRE_GATE_SYMBOLS)} symbols "
          f"（liveness + potency）")
    return 0


def _audit_step_ready(db: Path, runs: Path, doc: str, step: int,
                      artifact: Path) -> int:
    """self-test 夹具：按生产路径给 step1/2 的审计角色真派发一次。

    complete 的审计门（AUDIT_ROLE_FOR_STEP）要求「绑定当前产物 sha 的
    dispatch-result」，夹具必须走同一条链，不能直接写账本。
    返回 0 = 成功。
    """
    role = AUDIT_ROLE_FOR_STEP.get(step)
    if not role:
        return 0
    # 幂等：同一产物 sha 已有新鲜派发 → 直接复用，不重复登记
    # （重复登记会改报告文件而被 R2 判「改写后重登记」）。
    _sha = sha_file(artifact) if artifact and artifact.is_file() else ""
    _ev = table_rows(db, "review_event")
    if any(e.get("doc_id") == doc and str(e.get("seq")) == str(step)
           and e.get("review_type") == "dispatch-result"
           and e.get("reviewer") == role
           and e.get("status") == "completed-pass"
           and _fresh_report_event(e, _sha) for e in _ev):
        return 0
    plan_dir = runs / doc.replace("/", "__") / f"audit-{step:02d}"
    if cmd_dispatch_plan(_ns(db=str(db), doc=doc.split("/")[-1], stage="tmp",
                             step=step, out=str(plan_dir),
                             artifact=str(artifact))) != 0:
        print(f"SELF-TEST FAIL: dispatch-plan step {step}")
        return 1
    plan = json.loads((plan_dir / "plan.json").read_text(encoding="utf-8"))
    rep = plan_dir / "reports" / f"{role}.md"
    rep.parent.mkdir(parents=True, exist_ok=True)
    rep.write_text(
        f"DISPATCH-ID: {plan['plan_sha']}\n"
        f"PROMPT-SHA: {plan['roles'][role]['prompt_sha']}\n"
        f"INPUT-SHA256: {sha_file(artifact)}\n"
        "REVIEWER-MODEL: fixture\nISOLATION: fresh-context\n"
        "HARD-REJECTIONS: 0\nVERDICT: PASS\n"
        f"{PROBE_FIELDS[role]}: §1.1 夹具审计结论，具体可复核。\n"
        "## 发现\n"
        "1. [SHOULD] **夹具确认项一** (§1.1)：审计通过，无阻断。\n"
        "2. [SHOULD] **夹具确认项二** (§1.2)：范围与事实一致。\n"
        "3. [SHOULD] **夹具确认项三** (§2.1)：锚点可核对。\n"
        + "说明段落。" * 130, encoding="utf-8")
    tf = plan_dir / "reports" / f"{role}.txt"
    tf.write_text(f"# harness transcript\nPLAN-SHA: {plan['plan_sha']}\n"
                  f"TOKENS-IN: 100\nTOKENS-OUT: 20\n" + "会话输出片段。" * 30,
                  encoding="utf-8")
    if cmd_dispatch_result(_ns(db=str(db), plan=str(plan_dir / "plan.json"),
                               role=role, report=str(rep),
                               task_id=f"audit-{doc}-{step}", transcript=str(tf),
                               tokens_in="100", tokens_out="20")) != 0:
        print(f"SELF-TEST FAIL: dispatch-result step {step}")
        return 1
    return 0


def self_test() -> int:
    global _AUTH_SELFTEST, _SELFTEST, _SESSION_DB_OVERRIDE, _RECEIPT_DB_OVERRIDE
    _AUTH_SELFTEST = True
    _SELFTEST = True
    # F1-A：不再通过环境变量开豁免；夹具全部在本进程内完成。
    # 夹具的追认队列不得写进真实 tmp/delegated-review（作者早上的清单）
    _delegated_tmp = tempfile.mkdtemp(prefix="wf-delegated-")
    os.environ.setdefault("WORKFLOW_DELEGATED_DIR", _delegated_tmp)
    # C1：session: 证据的存在性核验查 stub 会话库（真实库同 schema：message.id + data.role）。
    # 全程指向 stub，夹具的亲签证据一律引用其中的真实用户消息。
    _session_tmp = tempfile.mkdtemp(prefix="wf-session-")
    sdb = Path(_session_tmp) / "session-db.sqlite"
    import sqlite3 as _sq3
    scon = _sq3.connect(str(sdb))
    scon.execute("CREATE TABLE message (id TEXT PRIMARY KEY, data TEXT)")
    scon.execute("CREATE TABLE part (id TEXT PRIMARY KEY, message_id TEXT, session_id TEXT, time_created INTEGER, time_updated INTEGER, data TEXT)")
    scon.execute("INSERT INTO message VALUES ('msg_selftest_user_0001', ?)",
                 (json.dumps({"role": "user", "text": "作者确认"}),))
    scon.execute("INSERT INTO message VALUES ('msg_selftest_asst_0001', ?)",
                 (json.dumps({"role": "assistant", "text": "代答"}),))
    scon.commit()
    scon.close()
    # D-01：session: 证据的正文摘要绑定——作者确认消息必须包含本次操作摘要串。
    # 夹具经 _stub_sign_part 为每次亲签补一条含当前摘要的 part（与真实库同 schema）。
    _sign_seq = [0]
    def _stub_sign_part(digest: str) -> None:
        _sign_seq[0] += 1
        con2 = _sq3.connect(str(sdb))
        con2.execute(
            "INSERT INTO part (id, message_id, session_id, time_created, time_updated, data) "
            "VALUES (?, 'msg_selftest_user_0001', 'sess_stub', 0, 0, ?)",
            (f"part-selftest-{_sign_seq[0]}",
             json.dumps({"type": "text", "text": f"作者确认 {digest}"})))
        con2.commit()
        con2.close()

    def _stub_sign_rows(sign_db: Path, doc: str, unit: str) -> None:
        """按 cmd_ratify 的 digest 口径（该 unit 全部 provisional/waived 步）补摘要。"""
        rows_u = [r for r in table_rows(sign_db, "doc_step")
                  if r.get("doc_id") == doc and r.get("unit") == unit
                  and r.get("status") in ("provisional-frozen", "completed-waived")]
        digest = f"{doc}|{unit}|" + ",".join(
            f"{r['step']}:{r.get('sha', '')}"
            for r in sorted(rows_u, key=lambda x: str(x["step"])))  # 字符串序：与 cmd_ratify 的 digest 排序逐字一致
        _stub_sign_part(digest)
    _SESSION_DB_OVERRIDE = sdb
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        db = root / "db"
        ck = root / "checklists"
        runs = root / "runs"
        ck.mkdir(parents=True)
        # 夹具产物需要真实章节结构：step 4/8/10/12 会跑 extract-chapter-slice。
        (root / "artifact.md").write_text(
            "".join(f"## {n}. 章 {n}\n\n第 {n} 章正文，含 `os/kernel/src/lib.rs:kmain` 锚点。\n\n"
                    for n in range(1, 8)),
            encoding="utf-8")
        (root / "code.rs").write_text("pub fn boot() {}\n", encoding="utf-8")
        subprocess.run([sys.executable, str(LEDGER), "--db", str(db), "init", "--force"],
                       cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
        # 每步 checklist 的证据必须覆盖该步 REQUIRED_EVIDENCE 且指向产物。
        # A1 修复后没有 skip 旁路，夹具因此必须写真实形态的证据行
        # （命令本身由 GATE_STUB_ATTR 注入返回 0，不真的跑重门）。
        art = root / "artifact.md"
        # 证据行用 {ARTIFACT} 占位；每轮按当步实际产物重建（step6 的产物 freeze 后才有）。
        ck_templates: dict[int, str] = {}
        for step in range(1, 15):
            ev = ["python3 tools/scope-check.py"]
            for spec in REQUIRED_EVIDENCE.get(step, ()):
                ev.append(" ".join(spec))
            lines = [f"- [x] S{step:02d}-{i} | 结论：ok | 证据：{e} {{ARTIFACT}} | 位置：§{step}"
                     for i, e in enumerate(ev, 1)]
            ck_templates[step] = "\n".join(lines) + "\n"
            # start 需要模板存在；先写一份占位，complete 前再用 ck_templates 重建
            (ck / f"step-{step:02d}.md").write_text(ck_templates[step], encoding="utf-8")
        for step in range(1, 15):
            if step == 6:
                continue   # 已合并入 step5；step5 complete 会写 merged 标记
            args = _ns(db=str(db), checklists=str(ck), runs=str(runs), doc="fixture-01",
                       stage="tmp", step=step, expected_new_info="x")
            # 第 1 步写清单时还不知道 step6 的产物，此处按步替换占位符
            if cmd_start(args) != 0:
                print(f"SELF-TEST FAIL: start step {step}")
                return 1
            step_art = root / "artifact.md"
            if step in (5, 6):
                # w4-reuse：代码步自产冻结（step5 冻结供三角色报告绑定 aggregate_sha；
                # step6 收敛冻结。C1 的窗口/复用判据由 GATE_STUB 注入跳过，另有专项用例）。
                if cmd_freeze_code(_ns(db=str(db), doc="fixture-01", stage="tmp",
                                       runs=str(runs), step=step,
                                       code_file=[str(root / "code.rs")])) != 0:
                    print("SELF-TEST FAIL: freeze-code")
                    return 1
                step_art = runs / "tmp__fixture-01" / f"step-{step:02d}" / "code-freeze.json"
            # 夹具要走到 frozen 才能验顺序：给每步一条真实台账行（finding）
            # + 与之匹配的根因证据，走 hit=yes 的真实分支（不绕过 new-info 门）。
            fid = f"F-FIXTURE-{step:02d}"
            ev_file = root / f"evidence-{step:02d}.txt"
            ev_file.write_text(f"FINDING: {fid}\n", encoding="utf-8")
            ledger_append(db, "finding", {
                "finding_id": fid, "doc_id": "tmp/fixture-01", "step": str(step),
                "severity": "P2", "rule": "fixture", "location": "§1",
                "evidence": "self-test fixture", "status": "closed",
                "decision_id": "", "defer_until": "", "defer_consequence": ""})
            args.new_info_hit = "yes"
            args.new_info_evidence = [str(ev_file)]
            args.artifact = str(step_art)
            if _audit_step_ready(db, runs, "tmp/fixture-01", step, step_art) != 0:
                return 1
            # 真正被 validate_checklist 读的是 run_dir 下的 checklist.md（start 从模板拷入）
            ckf = run_dir(args, doc_id="tmp/fixture-01", step=step) / "checklist.md"
            ckf.write_text(ck_templates[step].replace("{ARTIFACT}", str(step_art)),
                           encoding="utf-8")
            if cmd_complete(args) != 0:
                print(f"SELF-TEST FAIL: complete step {step}")
                return 1
            if step in (5, 6):
                # w4-reuse 落账断言：代码步的 code_action 必须真写进行（空值不许发生）。
                rowc = row_for(table_rows(db, "doc_step"), "tmp/fixture-01", step) or {}
                if str(rowc.get("code_action", "") or "") != "new":
                    print(f"SELF-TEST FAIL: step {step} 的 code_action 未落账"
                          f"（{rowc.get('code_action')!r}）")
                    return 1
            # A1/A2 后的正确语义：语义步落 provisional-frozen，须经 ratify 才 frozen。
            # 夹具用 delegated 通道（无作者令牌）验证代签链路，而不是伪装作者亲签。
            st = row_for(table_rows(db, "doc_step"), "tmp/fixture-01", step)["status"]
            if step in REPORT_STEPS:
                if st != "provisional-frozen":
                    print(f"SELF-TEST FAIL: 语义步 {step} 未落 provisional-frozen（{st}）")
                    return 1
                # 代签链路：me-case → me-result（真实实质报告）→ delegated ratify
                me_out = runs / "tmp__fixture-01" / f"me-{step:02d}"
                if cmd_me_case(_ns(db=str(db), doc="fixture-01", stage="tmp", step=step,
                                   out=str(me_out), artifact=str(step_art))) != 0:
                    print(f"SELF-TEST FAIL: me-case step {step}")
                    return 1
                # me 边界单一真源：案件卷逐字引用 me.md 整节，不得残留工具里的转述。
                # 完整性用独立判据（锚短语 + 行数下限）判，不拿函数自己的输出比自己。
                case_txt = (me_out / f"case-{step:02d}.md").read_text(encoding="utf-8")
                if me_esc_block_errors():
                    print("SELF-TEST FAIL: me.md 的边界节不完整：", me_esc_block_errors())
                    return 1
                esc_blk = me_esc_block()
                if esc_blk not in case_txt or "## 裁决边界（以下逐字引自" not in case_txt:
                    print(f"SELF-TEST FAIL: 案件卷未逐字引用 me.md 的「我不允许代裁的范围」（step {step}）")
                    return 1
                # 引用必须止于下一个二级标题；越界会把「我是谁」等无关章节也塞进边界。
                if re.search(r"^## ", esc_blk.split("\n", 1)[-1], re.M):
                    print("SELF-TEST FAIL: 边界节提取越界（引用了下一个二级标题之后的内容）")
                    return 1
                for stale in ("可裁：技术事实", "必须 ESCALATE：[ARCH]、教学叙事", "拿不准优先判 BLOCK"):
                    if stale in case_txt:
                        print(f"SELF-TEST FAIL: 案件卷残留工具内的旧转述「{stale}」")
                        return 1
                # 四标签：章程表格行与工具常量逐字一致，且常量本身就是四项。
                if ESCALATE_REQUIRED != ("我的倾向", "不判的原因", "还缺的证据", "已完成"):
                    print(f"SELF-TEST FAIL: ESCALATE_REQUIRED 被改成 {ESCALATE_REQUIRED}")
                    return 1
                me_txt = ME_MD.read_text(encoding="utf-8")
                for lab in ESCALATE_REQUIRED:
                    if not re.search(rf"^\| `{re.escape(lab)}：` \|", me_txt, re.M):
                        print(f"SELF-TEST FAIL: me.md 四项表缺表格行 `{lab}：`（与 ESCALATE_REQUIRED 漂移）")
                        return 1
                # 以下全是纯函数断言，无副作用。
                PAD = "\n" + "。".join(["实质审查正文"] * 80) + "\n"
                def _esc(reason="命中「批准新的 defer」", extra="§1.1 已核，§1.2 已核"):
                    return ("PREJUDGE: ESCALATE\nPLAN-SHA: x\n\n## 判决 1\n"
                            "- 我的倾向：倾向 A，依据 me.md:128 代码审美\n"
                            f"- 不判的原因：{reason}\n- 还缺的证据：无，不缺证据\n"
                            f"- 已完成：{extra}\n" + PAD)
                # 合法 ESCALATE：四类各一，且顺带提到教学类词也不能被误拒。
                for reason in ("命中第 1 条真 ARCH（替换了 Minix3 机制本身）",
                               "批准新的 defer，延期对象是章节结构的调整",
                               "批准新的 defer，延期对象是范围调整",
                               "改变核心语义，连带术语表述改名",
                               "事实问题，源码取证后查不到，涉及教学顺序",
                               "第 4 类：已读 proc.c 与 Makefile，仍找不到该字段来源，涉及教学叙事",
                               "这与教学叙事无关，是项目方向问题"):
                    e = me_report_checks(_esc(reason), "ESCALATE")
                    if e:
                        print(f"SELF-TEST FAIL: 合法 ESCALATE 被误拒（{reason}）：{e}")
                        return 1
                # 转发式 ESCALATE：缺标签 / 标签后不足两字 / 原因只写已下放类别。
                for bad, why in (
                        (_esc().replace("- 我的倾向：", "- 倾向："), "缺『我的倾向』"),
                        (_esc(extra="无"), "标签后不足两字"),
                        (_esc("涉及教学叙事重心与范围，超出代裁边界"), "原因只写已下放类别"),
                        (_esc("涉及本次范围与教学重心"), "原因只写范围/教学重心"),
                        (_esc("证据不足"), "原因只写证据不足"),
                        (_esc("这个需要作者自己拍板"), "原因只说需要作者拍板"),
                        (_esc("详见正文分析"), "原因不指向任何一类")):
                    e = me_report_checks(bad, "ESCALATE")
                    if not e:
                        print(f"SELF-TEST FAIL: {why} 的 ESCALATE 未被拒绝")
                        return 1
                # 报告开头抄了 me.md 的四项表（反例列含「涉及教学方向」）：
                # 标签必须从「## 判决」区取，不能被引用表误判成转发。
                quoted = ("PREJUDGE: ESCALATE\nPLAN-SHA: x\n\n"
                          "附：me.md 要求的样子\n"
                          "| `不判的原因：` | 命中哪一条？ | 「涉及教学方向」——不是理由 |\n"
                          "| `还缺的证据：` | 一条可执行证据 | 「更多上下文」 |\n\n"
                          "## 判决 1\n- 我的倾向：倾向 A，依据 me.md:128 代码审美\n"
                          "- 不判的原因：命中第 1 条真 ARCH\n"
                          "- 还缺的证据：无，不缺证据\n- 已完成：§1.1 已核，§1.2 已核\n" + PAD)
                e = me_report_checks(quoted, "ESCALATE")
                if e:
                    print(f"SELF-TEST FAIL: 引用四项表导致合法 ESCALATE 被误拒：{e}")
                    return 1
                # 标签写法宽容：加粗、反引号、表格、编号、标签独占一行，都要认。
                for v in range(5):
                    tail_ = "，依据 me.md:128 代码审美"
                    if v == 0:
                        body = ("- **我的倾向：** 倾 A" + tail_ + "\n- **不判的原因：** 命中新增 defer\n"
                                "- **还缺的证据：** 无，不缺证据\n- **已完成：** §1.1 已核，§1.2 已核")
                    elif v == 1:
                        body = ("- `我的倾向：` 倾 A" + tail_ + "\n- `不判的原因：` 新增 defer\n"
                                "- `还缺的证据：` 无，不缺证据\n- `已完成：` §1.1 已核，§1.2 已核")
                    elif v == 2:
                        body = ("| 我的倾向： | 倾 A" + tail_ + " |\n| 不判的原因： | 新增 defer |\n"
                                "| 还缺的证据： | 无，不缺证据 |\n| 已完成： | §1.1 已核，§1.2 已核 |")
                    elif v == 3:
                        body = ("1. 我的倾向：倾 A" + tail_ + "\n2. 不判的原因：新增 defer\n"
                                "3. 还缺的证据：无，不缺证据\n4. 已完成：§1.1 已核，§1.2 已核")
                    else:
                        body = ("我的倾向：\n倾 A" + tail_ + "\n不判的原因：\n命中新增 defer\n"
                                "还缺的证据：\n无，不缺证据\n已完成：\n§1.1 已核，§1.2 已核")
                    e = me_report_checks("PREJUDGE: ESCALATE\nPLAN-SHA: x\n\n## 判决 1\n" + body + PAD,
                                         "ESCALATE")
                    if e:
                        print(f"SELF-TEST FAIL: 合法标签写法（变体 {v}）被误拒：{e}")
                        return 1
                # BLOCK：真实形态（MUST-FIX + 可执行修法 + 条件句回退）必须通过；
                #       转发形态（没有 MUST-FIX、回退动作以「请作者…」开头）必须被拒。
                PADB = "\n" + "。".join(["实质审查正文"] * 80) + "\n"
                blk_ok = ("PREJUDGE: BLOCK\nPLAN-SHA: x\n\n## 判决 1\n- 决策：**MUST-FIX**（§1.1 事实错误）\n"
                          "- 回退动作：把 §1.1 的 4060 改成 5273\n"
                          "- 回退动作：由主对话补写 §2.4 的术语表\n"
                          "- 回退动作：等 §1.1 修完再复审\n"
                          "- 回退动作：若作者坚持保留历史口径，须显式标版本\n"
                          "## 判决 2\n- 决策：PROCEED（§1.2 不强制）\n"
                          "- 回退动作：不强制。若主对话愿意，可在 §1.2 加一句\n" + PADB)
                if me_report_checks(blk_ok, "BLOCK"):
                    print("SELF-TEST FAIL: 真实形态的 BLOCK 被误拒：", me_report_checks(blk_ok, "BLOCK"))
                    return 1
                blk_fwd = ("PREJUDGE: BLOCK\nPLAN-SHA: x\n\n## 判决 1\n- 决策：**MUST-FIX**（§1.1 有问题）\n"
                           "- 回退动作：请作者决定 A/B\n- 依据：§1.1 与 §2.3 对照" + PADB)
                blk_fwd2 = ("PREJUDGE: BLOCK\nPLAN-SHA: x\n\n## 判决 1\n- 决策：**MUST-FIX**（§1.1 有问题）\n"
                            "- 回退动作：由作者裁决 A/B\n- 依据：§1.1 与 §2.3 对照" + PADB)
                blk_wait = ("PREJUDGE: BLOCK\nPLAN-SHA: x\n\n## 判决 1\n- 决策：**MUST-FIX**（§1.1）\n"
                            "- 回退动作：等待作者裁决 A/B\n- 依据：§1.1 与 §2.3 对照" + PADB)
                blk_bold = ("PREJUDGE: BLOCK\nPLAN-SHA: x\n\n## 判决 1\n- 决策：**MUST-FIX**（§1.1）\n"
                            "- 回退动作：请**作者**决定 A/B\n- 依据：§1.1 与 §2.3 对照" + PADB)
                blk_noaction = ("PREJUDGE: BLOCK\nPLAN-SHA: x\n\n## 判决 1\n- 决策：**MUST-FIX**（§1.1）\n"
                                "- 依据：§1.1 与 §2.3 对照" + PADB)
                blk_nomust = ("PREJUDGE: BLOCK\nPLAN-SHA: x\n\n## 判决 1\n- 决策：有问题（§1.1）\n"
                              "- 回退动作：见上\n- 依据：§1.1 与 §2.3 对照" + PADB)
                for bad, why in ((blk_fwd, "回退动作指向作者"), (blk_fwd2, "回退动作交由作者裁决"),
                                 (blk_wait, "回退动作等待作者裁决"), (blk_bold, "回退动作请作者决定"),
                                 (blk_noaction, "缺少回退动作"), (blk_nomust, "没有 MUST-FIX")):
                    e = me_report_checks(bad, "BLOCK")
                    if not e:
                        print(f"SELF-TEST FAIL: {why} 的 BLOCK 未被拒绝")
                        return 1
                # fail closed：边界节被截断 / 标题被改 / me.md 缺失时，me-case 必须拒绝生成。
                real_md = globals()["ME_MD"]
                try:
                    full = real_md.read_text(encoding="utf-8")
                    head, rest = full.split(ESC_SECTION, 1)
                    sec_lines = ESC_SECTION + rest.split("\n## ", 1)[0].splitlines()[0] + "\n"
                    for k, (mut, why) in enumerate((
                            (head + sec_lines + "\n## 判决方式\n", "边界节被截断成一行"),
                            (full.replace(ESC_SECTION, "## 我不允许代裁之范围"), "标题被改名"),
                            (full + "\n" + ESC_SECTION + "\n\n重复的一节。\n", "标题出现两次"),
                            (None, "me.md 缺失"))):
                        tmp_md = runs / f"me-mut-{step:02d}-{k}.md"
                        if mut is not None:
                            tmp_md.write_text(mut, encoding="utf-8")
                        globals()["ME_MD"] = tmp_md
                        if not me_esc_block_errors():
                            print(f"SELF-TEST FAIL: {why} 时 me_esc_block_errors 未报错")
                            return 1
                        out_bad = runs / "tmp__fixture-01" / f"me-bad-{step:02d}-{k}"
                        if cmd_me_case(_ns(db=str(db), doc="fixture-01", stage="tmp", step=step,
                                           out=str(out_bad), artifact=str(step_art))) == 0:
                            print(f"SELF-TEST FAIL: {why} 时 me-case 仍然成功")
                            return 1
                        if (out_bad / f"case-{step:02d}.md").exists():
                            print(f"SELF-TEST FAIL: {why} 时仍然写出了案件卷")
                            return 1
                finally:
                    globals()["ME_MD"] = real_md
                me_plan = json.loads((me_out / f"me-plan-{step:02d}.json")
                                     .read_text(encoding="utf-8"))
                me_report = me_out / f"me-{step:02d}.md"
                me_report.write_text(
                    f"PREJUDGE: PROCEED\nPLAN-SHA: {me_plan['plan_sha']}\n\n"
                    f"## 判决 1：Ch1.1 的锚点与事实一致\n"
                    f"- 决策：NON-BLOCKING（me.md:112 术语稳定）\n"
                    f"- evidence：§1.1 与源码逐条对照，无矛盾\n"
                    f"## 判决 2：Ch1.2 的术语入口已给（me.md:114）\n"
                    f"## 判决 3：§1.3 的锚点可解析\n"
                    + "。".join(["实质审查正文"] * 80) + "\n",
                    encoding="utf-8")
                me_tf = me_out / f"transcript-{step:02d}.txt"
                me_tf.write_text(f"# me-agent transcript\nPLAN-SHA: {me_plan['plan_sha']}\n"
                                 f"TOKENS-IN: 200\nTOKENS-OUT: 50\n"
                                 f"冷启动 me-agent 会话输出。" * 12, encoding="utf-8")
                if cmd_me_result(_ns(db=str(db), doc="fixture-01", stage="tmp", step=step,
                                     out=str(me_out), verdict="PROCEED",
                                     report=str(me_report), task_id="fixture",
                                     transcript=str(me_tf))) != 0:
                    print(f"SELF-TEST FAIL: me-result step {step}")
                    return 1
                # F1-E：同一 unit 的后续步骤走作者亲签通道（stub 会话库的真实用户消息），
                # 代签闭环由后段专项夹具验证。
                _stub_sign_rows(db, "tmp/fixture-01", STEP_TO_UNIT[step])
                if cmd_ratify(_ns(db=str(db), doc="fixture-01", stage="tmp",
                                  unit=STEP_TO_UNIT[step], delegated=False,
                                  author_evidence="session:msg_selftest_user_0001",
                                  author_sign="")) != 0:
                    print(f"SELF-TEST FAIL: ratify step {step}")
                    return 1
            elif st not in (*DONE_STATUSES, "provisional-frozen"):
                print(f"SELF-TEST FAIL: 非语义步 {step} 状态异常（{st}）")
                return 1
        rows = [r for r in table_rows(db, "doc_step") if r["doc_id"] == "tmp/fixture-01"]
        if len(rows) != 14 or any(
                r["status"] not in DONE_STATUSES
                and not (str(r["step"]) == "6" and r["status"] == "merged")
                for r in rows):
            print(f"SELF-TEST FAIL: 14 步未全部 frozen："
                  f"{[(r['step'], r['status']) for r in rows]}")
            return 1
        inj14 = json.loads((runs / "tmp__fixture-01" / "step-14" / "injection.json")
                           .read_text(encoding="utf-8"))
        paths14 = [f["path"] for f in inj14.get("files", [])]
        if any("/briefs/" in p and not p.endswith("seam-review.md") for p in paths14):
            print(f"SELF-TEST FAIL: step14 仍注入章级 brief：{paths14}")
            return 1
        inj6 = json.loads((runs / "tmp__fixture-01" / "step-05" / "injection.json")
                          .read_text(encoding="utf-8"))
        paths6 = [f["path"] for f in inj6.get("files", [])]
        for need in ("code-excellence.md", "test-audit.md", "design-review.md"):
            if not any(p.endswith(need) for p in paths6):
                print(f"SELF-TEST FAIL: step5（合并后）注入缺 {need}")
                return 1
        # w4-code-review：step5 注入必须含三对抗 brief；step6 必须含三份（design-review+trio）。
        inj5 = json.loads((runs / "tmp__fixture-01" / "step-05" / "injection.json")
                          .read_text(encoding="utf-8"))
        paths5 = [f["path"] for f in inj5.get("files", [])]
        for need in ("code-correctness.md", "test-audit.md", "design-subtraction.md",
                     "code-excellence.md"):
            if not any(p.endswith(need) for p in paths5):
                print(f"SELF-TEST FAIL: step5 注入缺 {need}")
                return 1
        for need in ("code-correctness.md", "test-audit.md", "design-subtraction.md"):
            if not any(p.endswith(need) for p in paths6):
                print(f"SELF-TEST FAIL: step6 注入缺三对抗 {need}")
                return 1
        # status 不再崩
        if cmd_status(_ns(db=str(db), doc="fixture-01", stage="tmp")) != 0:
            print("SELF-TEST FAIL: status")
            return 1
        # 越序：fixture-02 step 2 无 step 1 不得 start
        if cmd_start(_ns(db=str(db), checklists=str(ck), runs=str(runs), doc="fixture-02",
                         stage="tmp", step=2, expected_new_info="x",
                         new_info_proxy=["root_cause"])) == 0:
            print("SELF-TEST FAIL: 越序 start 未拦截")
            return 1
        # 未批准延期：fixture-03 step 1 complete 拒绝
        if cmd_start(_ns(db=str(db), checklists=str(ck), runs=str(runs), doc="fixture-03",
                         stage="tmp", step=1, expected_new_info="x",
                         new_info_proxy=["root_cause"])) != 0:
            print("SELF-TEST FAIL: fixture-03 start")
            return 1
        ledger_append(db, "finding", {
            "finding_id": "F-DEFER", "doc_id": "tmp/fixture-03", "step": "1",
            "severity": "P1", "rule": "r", "location": "l", "evidence": "e",
            "status": "deferred-unapproved", "decision_id": "",
            "defer_until": "", "defer_consequence": "",
        })
        if _audit_step_ready(db, runs, "tmp/fixture-03", 1,
                             root / "artifact.md") != 0:
            return 1
        args = _ns(db=str(db), checklists=str(ck), runs=str(runs), doc="fixture-03",
                   stage="tmp", step=1, new_info_hit="yes",
                   artifact=str(root / "artifact.md"))
        if cmd_complete(args) == 0:
            print("SELF-TEST FAIL: deferred-unapproved 仍被冻结")
            return 1
        # 失效传播：step 8 引用代码文件，改它只 stale 8/13/14
        subprocess.run([sys.executable, str(LEDGER), "--db", str(db), "append",
                        "--table", "doc_code_ref",
                        "--row", json.dumps({"doc_id": "tmp/fixture-01", "step": "8",
                                             "code_path": str(root / "code.rs"),
                                             "symbol": "boot", "relation": "reads"},
                                            ensure_ascii=False)],
                       cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
        if cmd_invalidate(_ns(db=str(db), code_path=str(root / "code.rs"))) != 0:
            print("SELF-TEST FAIL: invalidate 失败")
            return 1
        rows = {safe_int(r["step"]): r["status"] for r in table_rows(db, "doc_step")
                if r["doc_id"] == "tmp/fixture-01"}
        if any(rows.get(s) != "stale" for s in (8, 13, 14)) \
                or rows.get(7) not in DONE_STATUSES:
            print(f"SELF-TEST FAIL: 失效传播越界/不足：{rows}")
            return 1
        # 纯润色：恢复 step 1，改 artifact 但不改断言集合 -> invalidate 不 stale
        ledger_update(db, "doc_step", {"doc_id": "tmp/fixture-01", "step": "1"},
                      {"status": "frozen"})
        if cmd_invalidate(_ns(db=str(db), doc="fixture-01", stage="tmp", step=1)) != 0:
            print("SELF-TEST FAIL: polish invalidate")
            return 1
        st = row_for(table_rows(db, "doc_step"), "tmp/fixture-01", 1)["status"]
        if st != "frozen":
            print(f"SELF-TEST FAIL: 纯润色被误判 stale（{st}）")
            return 1
        # 重开：step 4 重开 -> 下游 stale
        if cmd_start(_ns(db=str(db), checklists=str(ck), runs=str(runs), doc="fixture-01",
                         stage="tmp", step=4, expected_new_info="x",
                         new_info_proxy=["root_cause"],
                         allow_parallel=True, reopen=True, reason="test reopen")) != 0:
            print("SELF-TEST FAIL: reopen")
            return 1
        if row_for(table_rows(db, "doc_step"), "tmp/fixture-01", 8)["status"] != "stale":
            print("SELF-TEST FAIL: reopen 未 stale 下游")
            return 1
        # hit=no 写 STOPPED，且下一步不得 start
        _fix_ck(ck_templates, ck, runs, "tmp/fixture-05", 1, root / "artifact.md")
        if cmd_start(_ns(db=str(db), checklists=str(ck), runs=str(runs), doc="fixture-05",
                         stage="tmp", step=1, expected_new_info="x",
                         new_info_proxy=["root_cause"],
                         allow_parallel=True)) != 0:
            print("SELF-TEST FAIL: fixture-05 start")
            return 1
        if _audit_step_ready(db, runs, "tmp/fixture-05", 1,
                             root / "artifact.md") != 0:
            return 1
        if cmd_complete(_ns(db=str(db), checklists=str(ck), runs=str(runs), doc="fixture-05",
                            stage="tmp", step=1, new_info_hit="no",
                            artifact=str(root / "artifact.md"))) != 0:
            print("SELF-TEST FAIL: hit=no complete")
            return 1
        if row_for(table_rows(db, "doc_step"), "tmp/fixture-05", 1)["status"] != "stopped":
            print("SELF-TEST FAIL: hit=no 未写 STOPPED")
            return 1
        if cmd_start(_ns(db=str(db), checklists=str(ck), runs=str(runs), doc="fixture-05",
                         stage="tmp", step=2, expected_new_info="x",
                         new_info_proxy=["root_cause"],
                         allow_parallel=True)) == 0:
            print("SELF-TEST FAIL: STOPPED 后仍可 start 下一步")
            return 1
        # 非 skip 的 complete 端到端：真实 scope 产物 + 真实 Gate + 证据
        ck_real = root / "ck-real"
        ck_real.mkdir()
        scope_ok = root / "scope-ok.md"
        scope_ok.write_text(
            "# scope\n\n"
            "- **本篇主线**：从引导器交接到内核初始化（`minix3/minix/kernel/main.c:cstart`）。\n"
            "- **rerank 来源**：`rewrite-notes/12-stage-input/doc_rerank_HY4.md`\n"
            "- **纳入范围**：Ch1 与 Ch2；至少 3 个入口。\n"
            "- **排除范围**：不写调度与 IPC。\n"
            "- **越界检查**：不把 Ch3 设计取舍拉进来。\n",
            encoding="utf-8")
        (ck_real / "step-01.md").write_text(
            f"- [ ] S01-1 | 结论：ok | 证据：python3 tools/scope-check.py {scope_ok} | 位置：§1\n",
            encoding="utf-8")
        if cmd_start(_ns(db=str(db), checklists=str(ck_real), runs=str(runs),
                         doc="fixture-06", stage="tmp", step=1,
                         expected_new_info="x", new_info_proxy=["root_cause"], allow_parallel=True)) != 0:
            print("SELF-TEST FAIL: fixture-06 start")
            return 1
        if _audit_step_ready(db, runs, "tmp/fixture-06", 1, scope_ok) != 0:
            return 1
        if cmd_complete(_ns(db=str(db), checklists=str(ck_real), runs=str(runs),
                            doc="fixture-06", stage="tmp", step=1, new_info_hit="no",
                            artifact=str(scope_ok))) != 0:
            print("SELF-TEST FAIL: 非 skip complete 端到端")
            return 1
        ev = root / "new-info.txt"
        ev.write_text("FINDING: F-NOPE\n", encoding="utf-8")
        if cmd_start(_ns(db=str(db), checklists=str(ck_real), runs=str(runs),
                         doc="fixture-07", stage="tmp", step=1,
                         expected_new_info="x", new_info_proxy=["root_cause"], allow_parallel=True)) != 0:
            print("SELF-TEST FAIL: fixture-07 start")
            return 1
        if _audit_step_ready(db, runs, "tmp/fixture-07", 1, scope_ok) != 0:
            return 1
        if cmd_complete(_ns(db=str(db), checklists=str(ck_real), runs=str(runs),
                            doc="fixture-07", stage="tmp", step=1, new_info_hit="yes",
                            artifact=str(scope_ok), new_info_evidence=[str(ev)])) == 0:
            print("SELF-TEST FAIL: 本轮零新增台账仍接受 hit=yes")
            return 1
        # start_sha：产物与开始时完全相同 → hit=yes 必须被拒（禁止零改动过步）。
        _nddoc = "fixture-nodelta"
        _nd = _ns(db=str(db), checklists=str(ck), runs=str(runs), doc=_nddoc,
                  stage="tmp", step=1, expected_new_info="x",
                  new_info_proxy=["root_cause"], allow_parallel=True)
        if cmd_start(_nd) != 0:
            print("SELF-TEST FAIL: nodelta start")
            return 1
        _fix_ck(ck_templates, ck, runs, f"tmp/{_nddoc}", 1, root / "artifact.md")
        ledger_update(db, "doc_step", {"doc_id": f"tmp/{_nddoc}", "step": "1"},
                      {"notes": "started 2099-01-01T00:00:00; "
                                f"start_sha={sha_file(root / 'artifact.md')}"})
        if _audit_step_ready(db, runs, f"tmp/{_nddoc}", 1, root / "artifact.md") != 0:
            return 1
        _ndc = _ns(db=str(db), checklists=str(ck), runs=str(runs), doc=_nddoc,
                   stage="tmp", step=1, new_info_hit="yes",
                   artifact=str(root / "artifact.md"),
                   new_info_evidence=[str(ev)])
        if cmd_complete(_ndc) == 0:
            print("SELF-TEST FAIL: 零改动 step 仍以 hit=yes 通过")
            return 1
        # check_reports：合法六视角通过；HARD>0、缺位置证据、sha 不符被拦
        doc14 = root / "doc14.md"
        doc14.write_text("# doc14\n", encoding="utf-8")
        rep14 = root / "rep14"
        rep14.mkdir()
        dsha = sha_file(doc14)
        body14 = (f"DOC: doc14.md\nDOC-SHA256: {dsha}\nSCOPE: SEAM-ONLY\n"
                  f"REVIEWER-MODEL: fixture\nISOLATION: fresh-context\n"
                  f"HARD-REJECTIONS: 0\nVERDICT: PASS\n## 衔接\n"
                  f"SEAM-FINDINGS: 0\nSEAM-JUSTIFICATION: Ch1.1 → Ch2.1 的术语 `boot` 与指针已逐条对表。\n"
                  + "证据段落。\n" * 80)
        for role in ROLE6:
            (rep14 / f"{role}.md").write_text(body14, encoding="utf-8")
        if check_reports(14, rep14, doc14):
            print("SELF-TEST FAIL: 合法整篇报告被判红")
            return 1
        (rep14 / "g18.md").write_text(
            body14.replace("HARD-REJECTIONS: 0", "HARD-REJECTIONS: 1"), encoding="utf-8")
        if not any("HARD-REJECTIONS" in e for e in check_reports(14, rep14, doc14)):
            print("SELF-TEST FAIL: HARD>0 未被拦截")
            return 1
        (rep14 / "g18.md").write_text(
            body14.replace("SEAM-JUSTIFICATION: Ch1.1 → Ch2.1 的术语 `boot` 与指针已逐条对表。",
                           "SEAM-JUSTIFICATION: 未给位置。"), encoding="utf-8")
        if not any("SEAM-JUSTIFICATION" in e for e in check_reports(14, rep14, doc14)):
            print("SELF-TEST FAIL: 缺两章坐标/实质理由未被拦截")
            return 1
        # step6 design-review 头与 CODE-SHA
        freeze = root / "freeze.json"
        freeze.write_text(json.dumps({"aggregate_sha": "a" * 64, "files": [
            {"path": "os/kernel/src/lib.rs", "sha": ""}]}), encoding="utf-8")
        rep6 = root / "rep6"
        rep6.mkdir()
        body6 = (f"DOC: fixture\nCHAPTER: 6\nCODE-SHA256: {'a' * 64}\n"
                 f"REVIEWER-MODEL: fixture\nISOLATION: fresh-context\n"
                 f"MUST-ITEMS: 8/8\nHARD-REJECTIONS: 0\n"
                 f"DESIGN-VERDICT: SOUND\nVERDICT: PASS\n## CE\n"
                 + "".join(f"CE-0{i}: PASS | evidence: os/kernel/src/lib.rs:boot\n"
                           for i in range(1, 9))
                 + "证据段落。\n" * 80)
        (rep6 / "design-review.md").write_text(body6, encoding="utf-8")
        # w4-code-review：step6 现要求三对抗报告——本夹具补齐结构合法的三份（无 db，
        # 走纯结构校验路径；沿用路径由 trio-fixture 专项覆盖）。
        for _role in ROLE_CODE:
            _t = (f"DOC: fixture\nCHAPTER: 6\nCODE-SHA256: {'a' * 64}\n"
                  f"CODE-ACTION: new\nREVIEWER-MODEL: fixture\nISOLATION: fresh-context\n"
                  f"HARD-REJECTIONS: 0\nVERDICT: SOUND\n## 发现\n"
                  f"{PROBE_FIELDS[_role]}: §1.1 探针内容具体可复核。\n"
                  + "\n".join(f"[SHOULD] §1.{i + 1} {_role} 实质发现叙述，含 os/kernel/src/lib.rs:boot。"
                              * 2 for i in range(3))
                  + "\n证据段落。\n" * 80)
            (rep6 / f"{_role}.md").write_text(_t, encoding="utf-8")
        if check_reports(6, rep6, freeze):
            print("SELF-TEST FAIL: 合法 design-review 被判红",
                  check_reports(6, rep6, freeze)[:3])
            return 1
        stamp6 = body6.split("## CE")[0] + "## CE\nCE-01..08 均 PASS。\n" + "空话。\n" * 80
        (rep6 / "design-review.md").write_text(stamp6, encoding="utf-8")
        if not any("CE-01" in e and "缺" in e for e in check_reports(6, rep6, freeze)):
            print("SELF-TEST FAIL: 无逐条 CE 的盖章报告未被拦截")
            return 1
        fake6 = body6.replace("os/kernel/src/lib.rs:boot", "rc=0")
        (rep6 / "design-review.md").write_text(fake6, encoding="utf-8")
        if not any("不可复核" in e for e in check_reports(6, rep6, freeze)):
            print("SELF-TEST FAIL: rc=0 假证据未被拦截")
            return 1
        fail6 = body6.replace("CE-08: PASS", "CE-08: FAIL")
        (rep6 / "design-review.md").write_text(fail6, encoding="utf-8")
        if not any("CE FAIL" in e for e in check_reports(6, rep6, freeze)):
            print("SELF-TEST FAIL: FAIL 与 HARD=0/SOUND 矛盾未被拦截")
            return 1
        fake_sym = body6.replace(":boot", ":totally_fake_zzz")
        (rep6 / "design-review.md").write_text(fake_sym, encoding="utf-8")
        if not any("不可复核" in e for e in check_reports(6, rep6, freeze)):
            print("SELF-TEST FAIL: 伪造符号未被拦截")
            return 1
        dup6 = body6 + "\nCE-01: FAIL | evidence: os/kernel/src/lib.rs:boot\n"
        (rep6 / "design-review.md").write_text(dup6, encoding="utf-8")
        if not any("重复 CE" in e for e in check_reports(6, rep6, freeze)):
            print("SELF-TEST FAIL: 重复 CE 行未被拦截")
            return 1
        dup_head = body6 + "\nHARD-REJECTIONS: 1\n"
        (rep6 / "design-review.md").write_text(dup_head, encoding="utf-8")
        if not any("重复" in e for e in check_reports(6, rep6, freeze)):
            print("SELF-TEST FAIL: 重复头字段未被拦截")
            return 1
        (rep6 / "design-review.md").write_text(body6, encoding="utf-8")
        if EVIDENCE_RE.search("CE-01\n") or EVIDENCE_RE.search("§1.1\n"):
            print("SELF-TEST FAIL: 裸 CE/§ 被当作位置证据")
            return 1
        # step 14：只有 §1.1 空话的六份报告必须被拦
        stamp14 = (f"DOC: doc14.md\nDOC-SHA256: {dsha}\nSCOPE: SEAM-ONLY\n"
                   f"REVIEWER-MODEL: fixture\nISOLATION: fresh-context\n"
                   f"HARD-REJECTIONS: 0\nVERDICT: PASS\n## 总体\n§1.1 结构合理。\n"
                   + "空话。\n" * 80)
        for role in ROLE6:
            (rep14 / f"{role}.md").write_text(stamp14, encoding="utf-8")
        if not any("缺五类接缝发现行" in e for e in check_reports(14, rep14, doc14)):
            print("SELF-TEST FAIL: 空话接缝报告未被拦截")
            return 1
        just14 = (f"DOC: doc14.md\nDOC-SHA256: {dsha}\nSCOPE: SEAM-ONLY\n"
                  f"REVIEWER-MODEL: fixture\nISOLATION: fresh-context\n"
                  f"HARD-REJECTIONS: 0\nVERDICT: PASS\n## 衔接\n"
                  f"SEAM-FINDINGS: 0\nSEAM-JUSTIFICATION: Ch1.1 / Ch2.1 无需改动，衔接自然。\n"
                  + "空话。\n" * 80)
        for role in ROLE6:
            (rep14 / f"{role}.md").write_text(just14, encoding="utf-8")
        if not any("模板句" in e for e in check_reports(14, rep14, doc14)):
            print("SELF-TEST FAIL: 模板 SEAM-JUSTIFICATION 未被拦截")
            return 1
        badfind = (f"DOC: doc14.md\nDOC-SHA256: {dsha}\nSCOPE: SEAM-ONLY\n"
                   f"REVIEWER-MODEL: fixture\nISOLATION: fresh-context\n"
                   f"HARD-REJECTIONS: 1\nVERDICT: FAIL\n## 衔接\n"
                   f"SEAM-FINDINGS: 1\n"
                   f"术语漂移 | Ch1.1 | Ch2.1 | 未发现问题，衔接自然\n"
                   + "空话。\n" * 80)
        for role in ROLE6:
            (rep14 / f"{role}.md").write_text(badfind, encoding="utf-8")
        if not any("不可复核" in e for e in check_reports(14, rep14, doc14)):
            print("SELF-TEST FAIL: 接缝假证据未被拦截")
            return 1
        for role in ROLE6:
            (rep14 / f"{role}.md").write_text(body14, encoding="utf-8")
        # 证据绑定：任意 cargo test 不能顶替 final-view-check
        if not check_required_evidence(14, ["cargo test"]):
            print("SELF-TEST FAIL: 任意命令顶替 Gate 未被拦")
            return 1
        if check_required_evidence(
                14, [f"python3 tools/final-view-check.py {doc14} --reports {rep14}"], doc14):
            print("SELF-TEST FAIL: 正确 Gate 证据被判红")
            return 1
        if not check_required_evidence(
                1, ["rg --version # scope-check.py"], root / "artifact.md"):
            print("SELF-TEST FAIL: 注释绕过证据未被拦")
            return 1
        if not check_required_evidence(
                1, ["python3 tools/scope-check.py --self-test"], root / "artifact.md"):
            print("SELF-TEST FAIL: --self-test 冒充证据未被拦")
            return 1
        if not check_required_evidence(
                1, [f"python3 tools/scope-check.py {root / 'artifact.md'} --help"],
                root / "artifact.md"):
            print("SELF-TEST FAIL: --help 空转证据未被拦")
            return 1
        if not replay_evidence(["cargo --version"], ROOT):
            print("SELF-TEST FAIL: --version 空转证据未被拒")
            return 1
        if replay_evidence(["cargo locate-project --message-format plain"], ROOT):
            print("SELF-TEST FAIL: cargo 证据未在 os/ 下执行")
            return 1
        # B3：checklist 里写了命令但执行记录里没有 → 必须判红
        _ckpath = root / "b3-checklist.md"
        _ckpath.write_text(
            "- [x] S | 结论：门已跑通 | 证据：python3 tools/scope-check.py /nope.md | 位置：§1\n",
            encoding="utf-8")
        _nolog = root / "b3-empty-log.json"
        _nolog.write_text(json.dumps({"records": []}), encoding="utf-8")
        if not any("B3" in e for e in evidence_log_errors(_ckpath, _nolog)):
            print("SELF-TEST FAIL: 无执行记录的证据未被 B3 拦截")
            return 1
        # B3 正例：执行记录里有同名命令且 exit=0 → 放行
        _goodlog = root / "b3-good-log.json"
        _goodlog.write_text(json.dumps({"records": [
            {"command": "python3 tools/scope-check.py /nope.md", "exit": 0}]}),
            encoding="utf-8")
        if evidence_log_errors(_ckpath, _goodlog):
            print("SELF-TEST FAIL: 有执行记录的证据被 B3 误拦")
            return 1
        # 真实 CLI 驱动：start/complete 不得依赖 _ns 的默认字段。
        # A1 修复后 CLI 没有 --skip-gates，本夹具走真实门（scope-check）端到端。
        cli_db = root / "cli-db"
        cli_runs = root / "cli-runs"
        subprocess.run([sys.executable, str(LEDGER), "--db", str(cli_db),
                        "init", "--force"], check=True, stdout=subprocess.DEVNULL)
        env = os.environ.copy()
        base = [sys.executable, str(ROOT / "tools/workflow-run.py"),
                "--db", str(cli_db)]
        cli_ck = root / "cli-ck"
        cli_ck.mkdir()
        cli_scope = root / "cli-scope.md"
        cli_scope.write_text(
            "# scope\n\n"
            "- **本篇主线**：从引导器交接到内核初始化（`minix3/minix/kernel/main.c:cstart`）。\n"
            "- **rerank 来源**：`rewrite-notes/12-stage-input/doc_rerank_HY4.md`\n"
            "- **纳入范围**：Ch1 与 Ch2；至少 3 个入口。\n"
            "- **排除范围**：不写调度与 IPC。\n"
            "- **越界检查**：不把 Ch3 设计取舍拉进来。\n",
            encoding="utf-8")
        (cli_ck / "step-01.md").write_text(
            f"- [x] S01-1 | 结论：ok | 证据：python3 tools/scope-check.py {cli_scope} | 位置：§1\n",
            encoding="utf-8")
        common = ["--doc", "cli-fixture", "--stage", "tmp",
                  "--checklists", str(cli_ck), "--runs", str(cli_runs)]
        # A1 负例：--skip-gates 必须已是未知参数
        r = subprocess.run(base + ["start", "--step", "1",
                                   "--expected-new-info", "x",
                                   "--new-info-proxy", "root_cause",
                                   "--skip-gates"] + common,
                           cwd=ROOT, env=env, capture_output=True, text=True)
        if r.returncode == 0 or "unrecognized arguments" not in r.stderr:
            print(f"SELF-TEST FAIL: --skip-gates 未被删除（rc={r.returncode}）")
            return 1
        r = subprocess.run(base + ["start", "--step", "1",
                                   "--expected-new-info", "x",
                                   "--new-info-proxy", "root_cause"] + common,
                           cwd=ROOT, env=env, capture_output=True, text=True)
        if r.returncode != 0:
            print(f"SELF-TEST FAIL: CLI start rc={r.returncode}: {r.stderr[-300:]}")
            return 1
        if not (cli_runs / "tmp__cli-fixture" / "step-01" / "injection.md").is_file():
            print("SELF-TEST FAIL: CLI start 未落盘 injection.md")
            return 1
        # CLI 形态也要过 step1 的审计门：用同一个 cli_db 真派发一次。
        if _audit_step_ready(cli_db, cli_runs, "tmp/cli-fixture", 1, cli_scope) != 0:
            return 1
        r = subprocess.run(base + ["complete", "--step", "1",
                                   "--new-info-hit", "no",
                                   "--artifact", str(cli_scope)] + common,
                           cwd=ROOT, env=env, capture_output=True, text=True)
        # hit=no 落 STOPPED（不是 frozen），但 complete 本身必须成功穿过真实门
        if r.returncode != 0:
            print(f"SELF-TEST FAIL: CLI complete rc={r.returncode}: {r.stderr[-300:]}")
            return 1
        # C1 负例：窗口内无提交且无 last_commit 声明的代码文件必须被判红
        _c1 = code_step_evidence(db, "no-standing-start-record", 5,
                                 ["os/kernel/src/lib.rs"])
        if not any("C1" in e for e in _c1[0]):
            print("SELF-TEST FAIL: 「登记即产出」未被 C1 拦截")
            return 1
        # ---- 裁决 ⑥：me-result 防分裂 + pending-review 三态显示 ----
        ledger_append(db, "doc_step", {
            "doc_id": "tmp/fixture-me6", "stage": "tmp", "doc": "fixture-me6",
            "step": "4", "unit": "ch12", "status": "provisional-frozen", "frozen_at": "",
            "sha": sha_file(root / "artifact.md"), "artifact_path": str(root / "artifact.md"),
            "assertion_set_sha": "", "expected_new_info": "x", "new_info_proxy": "",
            "new_info_hit": "", "round": "1", "notes": "started 2099-01-01T00:00:00"})
        me6_out = root / "me6-fixture"
        if cmd_me_case(_ns(db=str(db), doc="fixture-me6", stage="tmp", step=4,
                           out=str(me6_out), artifact=str(root / "artifact.md"))) != 0:
            print("SELF-TEST FAIL: me-case fixture-me6")
            return 1
        plan6m = json.loads((me6_out / "me-plan-04.json").read_text(encoding="utf-8"))
        me6_rep = me6_out / "me-04.md"
        me6_rep.write_text(
            "PREJUDGE: PROCEED\nPLAN-SHA: " + plan6m["plan_sha"] + "\n"
            + "\n".join(f"§1.{i} 实质审查叙述 {i}，长度足以通过信息量门。" * 8
                        for i in range(1, 5)) + "\n" + "说明段落。" * 130 + "\n",
            encoding="utf-8")
        _tf6m = me6_out / "transcript-04.txt"
        _tf6m.write_text("# me transcript\nPLAN-SHA: " + plan6m["plan_sha"] +
                         "\nTOKENS-IN: 100\nTOKENS-OUT: 20\n" + "会话输出片段。" * 30,
                         encoding="utf-8")
        # 防分裂：me-case 之后产物 sha 变了 → me-result 必须拒（否则登记即分裂）。
        _real_sha = sha_file(root / "artifact.md")
        ledger_update(db, "doc_step", {"doc_id": "tmp/fixture-me6", "step": "4"},
                      {"sha": "2" * 64})
        if cmd_me_result(_ns(db=str(db), doc="fixture-me6", stage="tmp", step=4,
                             out=str(me6_out), verdict="PROCEED", report=str(me6_rep),
                             task_id="me6", transcript=str(_tf6m))) != 2:
            print("SELF-TEST FAIL: me-result 防分裂未被拒（裁决 ⑥）")
            return 1
        ledger_update(db, "doc_step", {"doc_id": "tmp/fixture-me6", "step": "4"},
                      {"sha": _real_sha})
        # 三态显示：me 事件绑定错 sha → 「(旧判决，需重派)」而非「(缺)」。
        if cmd_me_result(_ns(db=str(db), doc="fixture-me6", stage="tmp", step=4,
                             out=str(me6_out), verdict="PROCEED", report=str(me6_rep),
                             task_id="me6b", transcript=str(_tf6m))) != 0:
            print("SELF-TEST FAIL: 修复 sha 后 me-result 未放行")
            return 1
        ledger_update(db, "doc_step", {"doc_id": "tmp/fixture-me6", "step": "4"},
                      {"sha": "3" * 64})
        import io as _io6
        import contextlib as _ctx6
        _buf6 = _io6.StringIO()
        with _ctx6.redirect_stdout(_buf6):
            cmd_pending_review(_ns(db=str(db)))
        _pout = _buf6.getvalue()
        if "(旧判决，需重派)" not in _pout:
            print("SELF-TEST FAIL: 旧判决未按三态显示", _pout[:200])
            return 1
        ledger_update(db, "doc_step", {"doc_id": "tmp/fixture-me6", "step": "4"},
                      {"sha": _real_sha})
        # C1 正例：文件在 git 里被真实提交过（用 repo 内既有文件 + 宽松 since）
        _c1ok = subprocess.run(
            ["git", "log", "--oneline", "-1", "--", "tools/workflow-run.py"],
            cwd=ROOT, capture_output=True, text=True).stdout.strip()
        if not _c1ok:
            print("SELF-TEST FAIL: 夹具前提不成立（tools/ 无提交）")
            return 1
        # path_symbol 代理：本步产物里的真实 path:symbol 无需先 link-code
        art = root / "artifact-with-symbol.md"
        art.write_text("事实见 `minix3/minix/kernel/main.c:cstart`。\n", encoding="utf-8")
        if artifact_symbol(art) != ("minix3/minix/kernel/main.c", "cstart"):
            print("SELF-TEST FAIL: artifact_symbol 未提取真实 path:symbol")
            return 1
        if not proxy_ok("path_symbol", "无台账证据", db, "tmp/any", 9, art):
            print("SELF-TEST FAIL: 产物内真实 path:symbol 未满足 path_symbol 代理")
            return 1
        fake = root / "artifact-fake.md"
        fake.write_text("事实见 `minix3/minix/kernel/no_such_file_zzz:cstart`。\n",
                        encoding="utf-8")
        if artifact_symbol(fake) is not None or proxy_ok(
                "path_symbol", "无台账证据", db, "tmp/any", 9, fake):
            print("SELF-TEST FAIL: 不存在文件的假符号满足了 path_symbol 代理")
            return 1
        outside = root / "outside.md"
        outside.write_text("`../../etc/passwd:root`\n", encoding="utf-8")
        if artifact_symbol(outside) is not None:
            print("SELF-TEST FAIL: 仓库外路径满足了 path_symbol 代理")
            return 1
        # 章切片 sha：brief 要求的切片 sha 与全文 sha 都应被接受
        two_ch = root / "two-chapters.md"
        two_ch.write_text("""# doc

## 1. 概述

本章讲的是一件事，足够长的散文开头，确保 TR-0 通过。

### 1.1 细节

内容。

## 2. 实现

本章讲另一件事，足够长的散文开头，确保 TR-0 通过。

### 2.1 细节

内容。
""", encoding="utf-8")
        shas = chapter_slice_shas(two_ch, 4)
        full = sha_file(two_ch)
        if len(shas) < 3:
            print("SELF-TEST FAIL: chapter_slice_shas 未给出各章切片与合并切片 sha")
            return 1
        slice_sha = next(iter(shas))
        repdir = root / "slice-reports"
        repdir.mkdir(exist_ok=True)
        for role in ROLE6:
            (repdir / f"{role}.md").write_text(
                "DOC: doc\nCHAPTER: 1\nINPUT-SHA256: " + slice_sha +
                "\nREVIEWER-MODEL: x\nISOLATION: fresh-context\nHARD-REJECTIONS: 0\n"
                "VERDICT: READABLE\n## 发现\n§1.1 已核对，内容充分。\n" + "说明。\n" * 130,
                encoding="utf-8")
        if check_reports(4, repdir, two_ch):
            print("SELF-TEST FAIL: 章切片 sha 的报告被判红")
            return 1
        # ---- subagent P0：派发出处门的三负例（integration） ----
        pdir = root / "dispatch-fixture"
        pdir.mkdir(exist_ok=True)
        parg = _ns(db=str(db), doc="fixture-01", stage="tmp", step=4,
                   out=str(pdir), artifact=str(root / "artifact.md"))
        if cmd_dispatch_plan(parg) != 0:
            print("SELF-TEST FAIL: dispatch-plan")
            return 1
        plan = json.loads((pdir / "plan.json").read_text(encoding="utf-8"))
        psha = plan["plan_sha"]
        # 用夹具报告：头 + 正文够长 + 3 条节号发现 + 角色探针 + DISPATCH-ID/PROMPT-SHA。
        for role, psha_role in plan["roles"].items():
            probe = PROBE_FIELDS.get(role, "未读懂处")
            txt = (f"DISPATCH-ID: {psha}\nPROMPT-SHA: {psha_role['prompt_sha']}\n"
                   f"INPUT-SHA256: {sha_file(root / 'artifact.md')}\n"
                   f"HARD-REJECTIONS: 0\nVERDICT: PASS\n## 发现\n"
                   f"{probe}: Ch1.1 具体探针。\n"
                   + "\n".join(f"[SHOULD] §1.{i + 1} {role} 第{i}条实质发现。".ljust(46, "。")
                               for i in range(3))
                   + "\n" + "说明段落。" * 130 + "\n")
            (pdir / "reports" / f"{role}.md").write_text(txt, encoding="utf-8")
            # F2-A：self-test 也必须提供真实 transcript 夹具（含 plan_sha 与 token 行）。
            tdir = pdir / "transcripts"; tdir.mkdir(exist_ok=True)
            tf = tdir / f"{role}.txt"
            tf.write_text(f"# harness transcript\nPLAN-SHA: {psha}\nTOKENS-IN: 100\n"
                          f"TOKENS-OUT: 20\n" + ("subagent 会话输出片段。" * 30) + "\n",
                          encoding="utf-8")
            rarg = _ns(db=str(db), plan=str(pdir / "plan.json"), role=role,
                       report=str(pdir / "reports" / f"{role}.md"),
                       task_id=f"fixture-{role}", transcript=str(tf), tokens_in="100",
                       tokens_out="20")
            if cmd_dispatch_result(rarg) != 0:
                print(f"SELF-TEST FAIL: dispatch-result {role}")
                return 1
        # me-agent 预审记录（verdict 不作门，只要求存在）
        (pdir / "me-04.md").write_text("# me\nverdict=PROCEED\n", encoding="utf-8")
        _v4_event(db, "tmp/fixture-01", 4, "dispatch-result", "completed-pass",
                  "me-agent", psha, sha_file(pdir / "me-04.md"),
                  sha_file(root / "artifact.md"), str(pdir / "me-04.md"),
                  "verdict=PROCEED;ratification=provisional")
        _me_rows = [r for r in table_rows(db, "review_event")
                    if r.get("reviewer") == "me-agent" and r.get("seq") == "4"]
        if not _me_rows or _me_rows[-1].get("doc_sha") != sha_file(root / "artifact.md"):
            print("SELF-TEST FAIL: me 预审事件未绑定当前产物 sha（终态门将永远不可达）")
            return 1
        _diag = check_reports(4, pdir / "reports", root / "artifact.md", db=db,
                              doc_id="tmp/fixture-01", require_dispatch=True)
        if _diag:
            print("SELF-TEST FAIL: 合法 provenance 被判红", _diag)
            return 1
        # B1 正例：未被改写的 plan 应无绑定错误
        if report_binding_errors(4, pdir / "reports", root / "artifact.md",
                                 db=db, doc_id="tmp/fixture-01"):
            print("SELF-TEST FAIL: 合法 plan 被判绑定错误",
                  report_binding_errors(4, pdir / "reports", root / "artifact.md",
                                        db=db, doc_id="tmp/fixture-01"))
            return 1
        # B1 负例：手改 plan.json 的 artifact_sha（65 份的实测手法）必须被拦
        _plan_path = pdir / "plan.json"
        _orig_plan = _plan_path.read_text(encoding="utf-8")
        _tampered = json.loads(_orig_plan)
        _tampered["artifact_sha"] = "f" * 64
        _plan_path.write_text(json.dumps(_tampered, ensure_ascii=False, indent=2),
                              encoding="utf-8")
        _b1 = report_binding_errors(4, pdir / "reports", root / "artifact.md",
                                    db=db, doc_id="tmp/fixture-01")
        if not any("B1" in e for e in _b1):
            print("SELF-TEST FAIL: 手改 plan.artifact_sha 未被拦（B1 未生效）")
            return 1
        _b1r = cmd_dispatch_result(_ns(db=str(db), plan=str(_plan_path), role="editor",
                                       report=str(pdir / "reports" / "editor.md"),
                                       task_id="t", transcript="", tokens_in="1",
                                       tokens_out="1"))
        if _b1r == 0:
            print("SELF-TEST FAIL: 手改 plan 后 dispatch-result 仍被接受（B1 未生效）")
            return 1
        _plan_path.write_text(_orig_plan, encoding="utf-8")   # 还原，后续用例仍用原 plan
        # R2：报告一旦登记，改写后重登记必须被拒（me-result 与 dispatch-result 同一条）
        _r2rep = pdir / "reports" / "editor.md"
        _r2body = _r2rep.read_text(encoding="utf-8")
        _r2rep.write_text(_r2body + " 改写一行\n", encoding="utf-8")
        _r2rc = cmd_dispatch_result(_ns(db=str(db), plan=str(_plan_path), role="editor",
                                        report=str(_r2rep), task_id="t2", transcript="",
                                        tokens_in="1", tokens_out="1"))
        if _r2rc == 0:
            print("SELF-TEST FAIL: 报告改写后重登记被接受（R2 未生效）")
            return 1
        _r2rep.write_text(_r2body, encoding="utf-8")
        # 负例 1：删一条 dispatch-result → 缺结果事件必红。
        ev = (db / "review_event.csv").read_text(encoding="utf-8").splitlines()
        keep = [ln for ln in ev if not ("dispatch-result" in ln and ",g18," in ln)]
        (db / "review_event.csv").write_text("\n".join(keep) + "\n", encoding="utf-8")
        errs = check_reports(4, pdir / "reports", root / "artifact.md", db=db,
                             doc_id="tmp/fixture-01", require_dispatch=True)
        if not any("dispatch-result" in e for e in errs):
            print("SELF-TEST FAIL: 缺 dispatch-result 未被拦")
            return 1
    # ---- 裁定 3：ratify 对 me BLOCK/ESCALATE 的收紧口径 ----
        rdb = root / "ratify-db"
        subprocess.run([sys.executable, str(LEDGER), "--db", str(rdb), "init", "--force"],
                       cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
        rdoc = "tmp/fixture-ratify"
        ledger_append(rdb, "doc_step", {
            "doc_id": rdoc, "stage": "tmp", "doc": "fixture-ratify", "step": "4",
            "unit": "ch12", "status": "provisional-frozen",
            "artifact_path": str(root / "artifact.md"), "sha": sha_file(root / "artifact.md")})
        # 绑定当前 step sha + 真实报告文件，使新鲜度过滤保留 BLOCK（W-R1 #2）。
        # B2 后 BLOCK 也要报告文件 sha 未变才算 fresh，所以这里登记后不再改文件。
        (root / "me-04.md").write_text("PREJUDGE: BLOCK\n", encoding="utf-8")
        _v4_event(rdb, rdoc, 4, "dispatch-result", "completed-fail", "me-agent",
                  "m" * 64, sha_file(root / "me-04.md"), sha_file(root / "artifact.md"),
                  str(root / "me-04.md"), "verdict=BLOCK;ratification=provisional")
        # A2/A4：override 只能作者亲签（--author-evidence），代签不得放行 BLOCK。
        rarg = _ns(db=str(rdb), doc="fixture-ratify", stage="tmp", unit="ch12",
                   author_evidence="", delegated=True, author_sign="",
                   reason="", note="", override_block=False)
        if cmd_ratify(rarg) != 2:
            print("SELF-TEST FAIL: me BLOCK 未被 ratify 拒绝")
            return 1
        # B2：改写已登记的报告 → 证据作废（既不产生 PROCEED，也保住原 BLOCK 的粘滞）。
        # 这是 D04 s8 的手法，修复后必须被拦，而不是被当作「覆盖成功」。
        (root / "me-04.md").write_text("PREJUDGE: PROCEED\n", encoding="utf-8")
        _v4_event(rdb, rdoc, 4, "dispatch-result", "completed-pass", "me-agent",
                  "m" * 64, sha_file(root / "me-04.md"), sha_file(root / "artifact.md"),
                  str(root / "me-04.md"), "verdict=PROCEED;ratification=provisional")
        rarg.delegated = False
        # A4：任意非空字符串不得冒充作者亲签（旧实现 tuple 恒真，校验形同虚设）。
        rarg.author_evidence = "self-test-token"
        rarg.override_block = False
        if cmd_ratify(rarg) != 2:
            print("SELF-TEST FAIL: 无效作者证据未被拒绝（A4）")
            return 1
        rarg.author_evidence = "session:msg_selftest_user_0001"
        if cmd_ratify(rarg) != 2:
            print("SELF-TEST FAIL: 改写 me 报告后仍被放行（B2 未生效）")
            return 1
        # 正确纠错路径：重派一份**新文件**（D12 的 me-rereview 做法），不碰旧判词。
        # 注意这里**不**把 me-04.md 改回 BLOCK——它已被改写，B2 会一直把它判为篡改；
        # 这正是修复后的意图：被改过的证据不能靠「再改回去」复活。
        rereview = root / "me-04-rereview.md"
        rereview.write_text("PREJUDGE: PROCEED\n", encoding="utf-8")
        _v4_event(rdb, rdoc, 4, "dispatch-result", "completed-pass", "me-agent",
                  "m" * 64, sha_file(rereview), sha_file(root / "artifact.md"),
                  str(rereview), "verdict=PROCEED;ratification=provisional")
        if cmd_ratify(rarg) != 2:
            print("SELF-TEST FAIL: 新 PROCEED 未经 override 就放行了原 BLOCK")
            return 1
        # 亲签通道：有 reason + 令牌（self-test 豁免）→ 放行并留 open P0
        rarg.override_block = True
        if cmd_ratify(rarg) != 2:
            print("SELF-TEST FAIL: override 缺 reason 未拒绝")
            return 1
        rarg.reason = "作者确认该 BLOCK 为误报，实测证据见 tmp/x"
        _stub_sign_rows(rdb, "tmp/fixture-ratify", "ch12")
        if cmd_ratify(rarg) != 0:
            print("SELF-TEST FAIL: 作者显式 override 未放行")
            return 1
        p0 = [f for f in table_rows(rdb, "finding")
              if f.get("rule") == "me-override" and f.get("severity") == "P0"
              and f.get("status") == "open"]
        if not p0:
            print("SELF-TEST FAIL: me override 未留 open P0")
            return 1
        # 简化状态机：该 unit 仍有 open finding → ratify 必须拒绝。
        _ordoc = "tmp/fixture-ratify-open"
        ledger_append(db, "doc_step", {
            "doc_id": _ordoc, "stage": "tmp", "doc": "fixture-ratify-open",
            "step": "4", "unit": "ch12", "status": "provisional-frozen",
            "artifact_path": str(root / "artifact.md"), "sha": sha_file(root / "artifact.md")})
        ledger_append(db, "finding", {
            "finding_id": "OPEN-RATIFY-1", "doc_id": _ordoc, "step": "4",
            "severity": "P1", "rule": "report:test-audit",
            "location": "os/x.rs:foo", "evidence": "real defect",
            "status": "open", "decision_id": "", "defer_until": "",
            "defer_consequence": ""})
        if cmd_ratify(_ns(db=str(db), doc="fixture-ratify-open", stage="tmp",
                          unit="ch12", delegated=True, author_evidence="",
                          author_sign="", note="", reason="",
                          override_block=False)) != 2:
            print("SELF-TEST FAIL: unit 仍有 open finding 却放行 ratify")
            return 1
    # ---- 代签队列：同一 unit 多次代签必须累积，后一次不能覆盖早先步骤 ----
        qdb = root / "queue-db"
        subprocess.run([sys.executable, str(LEDGER), "--db", str(qdb), "init", "--force"],
                       cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
        qdoc = "tmp/fixture-queue"
        qart = root / "artifact.md"
        qsha = sha_file(qart)
        def _mk_queue_step(n: int) -> None:
            ledger_append(qdb, "doc_step", {
                "doc_id": qdoc, "stage": "tmp", "doc": "fixture-queue", "step": str(n),
                "unit": "ch12", "status": "provisional-frozen",
                "artifact_path": str(qart), "sha": qsha})
            rp = root / f"qm-{n}.md"
            rp.write_text(f"PREJUDGE: PROCEED\nPLAN-SHA: {'q' * 12}\n", encoding="utf-8")
            _v4_event(qdb, qdoc, n, "dispatch-result", "completed-pass", "me-agent",
                      "q" * 64, sha_file(rp), qsha, str(rp),
                      "verdict=PROCEED;ratification=provisional")
        qarg = _ns(db=str(qdb), doc="fixture-queue", stage="tmp", unit="ch12",
                   delegated=True, author_evidence="", author_sign="",
                   note="", reason="", override_block=False)
        _mk_queue_step(3)
        if cmd_ratify(qarg) != 0:
            print("SELF-TEST FAIL: 第一次代签 ratify 失败")
            return 1
        _mk_queue_step(4)
        if cmd_ratify(qarg) != 0:
            print("SELF-TEST FAIL: 同 unit 第二次代签 ratify 失败")
            return 1
        qfile = _delegated_queue_path(qdoc, "ch12", qdb)
        qtxt = qfile.read_text(encoding="utf-8") if qfile.is_file() else ""
        if "## step 3" not in qtxt or "## step 4" not in qtxt:
            heads = [ln for ln in qtxt.splitlines() if ln.startswith("## ")]
            print(f"SELF-TEST FAIL: 代签队列未累积同 unit 两步：{heads}")
            return 1
    # ---- w4-code-review：step5 三对抗派发 + step6 沿用/重派 ----
        # 接线断言已升级为行为级（me-decision-001）：见 _wiring_selftest。
        # 旧的「源码片段存在」正则只挡字面删除，挡不住 re-nesting（M2 实证），已删除。

        # GPT 第 2 条：修改被审对象后，旧 PASS 失效（所有必需角色须重审）。
        _sdoc = "tmp/fixture-stale"
        _sart = root / "artifact.md"
        import os as _os, time as _time
        ledger_append(db, "doc_step", {
            "doc_id": _sdoc, "stage": "tmp", "doc": "fixture-stale",
            "step": "4", "unit": "ch12", "status": "provisional-frozen",
            "frozen_at": "", "sha": "", "artifact_path": str(_sart),
            "assertion_set_sha": "", "expected_new_info": "", "new_info_proxy": "",
            "new_info_hit": "", "round": "1", "notes": "started 2099-01-01T00:00:00"})
        # 派发时间设成很久以前 → 必判陈旧
        _v4_event(db, _sdoc, 4, "dispatch-result", "completed-pass",
                  "editor", "p" * 64, "u" * 64, "",
                  str(root / "old.md"), "recorded_at=2000-01-01T00:00:00+00:00")
        if not any("editor" in e and "永久通行证" in e
                   for e in stale_role_reports(db, _sdoc, 4, _sart)):
            print("SELF-TEST FAIL: 旧 PASS 未被判陈旧")
            return 1
        # 派发时间设为未来 → 通过
        _v4_event(db, _sdoc, 4, "dispatch-result", "completed-pass",
                  "editor", "p" * 64, "v" * 64, "",
                  str(root / "new.md"), "recorded_at=2099-06-01T00:00:00+00:00")
        if any("editor" in e and "永久通行证" in e
               for e in stale_role_reports(db, _sdoc, 4, _sart)):
            print("SELF-TEST FAIL: 新 PASS 仍被判陈旧")
            return 1

        # 作者裁决：角色复验闭环——报了发现→必须处置→同一角色必须重读。
        _rdoc = "tmp/fixture-recheck"
        ledger_append(db, "doc_step", {
            "doc_id": _rdoc, "stage": "tmp", "doc": "fixture-recheck",
            "step": "5", "unit": "code", "status": "provisional-frozen",
            "frozen_at": "", "sha": "", "artifact_path": "",
            "assertion_set_sha": "", "expected_new_info": "", "new_info_proxy": "",
            "new_info_hit": "", "round": "1", "notes": "started 2099-01-01T00:00:00"})
        ledger_append(db, "finding", {
            "finding_id": "RECHECK-1", "doc_id": _rdoc, "step": "5",
            "severity": "P1", "rule": "report:code-correctness",
            "location": "os/kernel/src/lib.rs:kmain", "evidence": "夹具发现",
            "status": "closed", "decision_id": "", "defer_until": "",
            "defer_consequence": ""})
        _v4_event(db, _rdoc, 5, "dispatch-result", "completed-pass",
                  "code-correctness", "p" * 64, "sha_A" * 16, "", "/r1.md", "e=verified")
        # 用真实 artifact（sha 可绑定）验证循环语义
        _art = root / "artifact.md"
        _asha = sha_file(_art)
        _rc = step_recheck_errors(db, _rdoc, 5, _art)
        if not _rc:
            print("SELF-TEST FAIL: 发现已处置但未让该角色重读，未报错")
            return 1
        if not any("code-correctness" in e and "重读" in e for e in _rc):
            print("SELF-TEST FAIL: 复验错误未点名角色", _rc)
            return 1
        # 复验派发必须绑定当前产物 sha（证明读到修好的输入）
        _v4_event(db, _rdoc, 5, "dispatch-result", "completed-pass",
                  "code-correctness", "p" * 64, "sha_B" * 16, _asha, "/r2.md", "e=verified")
        if step_recheck_errors(db, _rdoc, 5, _art):
            print("SELF-TEST FAIL: 绑定当前 sha 的复验仍报错",
                  step_recheck_errors(db, _rdoc, 5, _art))
            return 1
        # 「多个角色都提问题 → 全部一并修」：再加一个角色的问题，
        # 只复验了 code-correctness → 仍必须报错（test-audit 未复验）。
        ledger_append(db, "finding", {
            "finding_id": "RECHECK-2", "doc_id": _rdoc, "step": "5",
            "severity": "P1", "rule": "report:test-audit",
            "location": "os/kernel/src/lib.rs:boot", "evidence": "第二角色发现",
            "status": "closed", "decision_id": "", "defer_until": "",
            "defer_consequence": ""})
        _rc2 = step_recheck_errors(db, _rdoc, 5, _art)
        if not any("test-audit" in e for e in _rc2):
            print("SELF-TEST FAIL: 第二角色的复验缺失未报错（未做到一并修复）", _rc2)
            return 1
        # 同一 sha 的 r2 只是重读同一版，不算修复后复验。
        _ssdoc = "tmp/fixture-samesha"
        ledger_append(db, "doc_step", {
            "doc_id": _ssdoc, "stage": "tmp", "doc": "fixture-samesha",
            "step": "4", "unit": "ch12", "status": "provisional-frozen",
            "frozen_at": "", "sha": "", "artifact_path": "",
            "assertion_set_sha": "", "expected_new_info": "", "new_info_proxy": "",
            "new_info_hit": "", "round": "1", "notes": "started 2099-01-01T00:00:00"})
        ledger_append(db, "finding", {
            "finding_id": "SS-1", "doc_id": _ssdoc, "step": "4",
            "severity": "P1", "rule": "report:editor", "location": "§1.1",
            "evidence": "同 sha 复读", "status": "closed", "decision_id": "",
            "defer_until": "", "defer_consequence": ""})
        _v4_event(db, _ssdoc, 4, "dispatch-result", "completed-pass", "editor",
                  "p" * 64, "u1" * 32, _asha, "/ss1.md",
                  "recorded_at=2099-01-01T00:00:00+00:00")
        _v4_event(db, _ssdoc, 4, "dispatch-result", "completed-pass", "editor",
                  "p" * 64, "u2" * 32, _asha, "/ss2.md",
                  "recorded_at=2099-01-02T00:00:00+00:00")
        if not any("editor" in e and "新版本" in e
                   for e in step_recheck_errors(db, _ssdoc, 4, _art)):
            print("SELF-TEST FAIL: 同一 sha 的 r2 被当成修复后复验")
            return 1

        # 简化状态机：delegated 不能关闭/豁免；closed 必须 fixed_sha；
        # rejected/deferred/historical 只能作者亲签。
        _smdoc = "tmp/fixture-state"
        ledger_append(db, "doc_step", {
            "doc_id": _smdoc, "stage": "tmp", "doc": "fixture-state",
            "step": "4", "unit": "ch12", "status": "in-progress",
            "frozen_at": "", "sha": "", "artifact_path": "",
            "assertion_set_sha": "", "expected_new_info": "", "new_info_proxy": "",
            "new_info_hit": "", "round": "1", "notes": "started 2099-01-01T00:00:00"})
        ledger_append(db, "finding", {
            "finding_id": "SM-1", "doc_id": _smdoc, "step": "4",
            "severity": "P1", "rule": "report:test-audit",
            "location": "os/x.rs:foo", "evidence": "real defect",
            "status": "open", "decision_id": "", "defer_until": "",
            "defer_consequence": ""})

        def _sm(**kw):
            a = _ns(db=str(db), doc="fixture-state", stage="tmp", step=4,
                    id="SM-1", severity="P1", rule="report:test-audit",
                    location="os/x.rs:foo", evidence="", status="open",
                    decision_id="", defer_until="", defer_consequence="",
                    author_evidence="", delegated=False)
            for k, v in kw.items():
                setattr(a, k, v)
            return cmd_finding(a)

        if _sm(status="closed", delegated=True,
               evidence="fixed_sha=" + "a" * 64 + "；§1.1") != 2:
            print("SELF-TEST FAIL: delegated 仍能关闭 finding")
            return 1
        if _sm(status="rejected",
               evidence="§1.1 复核命令 python3 tools/x.py") != 2:
            print("SELF-TEST FAIL: rejected 无需作者证据")
            return 1
        if _sm(status="deferred-approved", delegated=True,
               evidence="§1.1 复核命令 python3 tools/x.py",
               defer_until="2099-01-01", defer_consequence="x") != 2:
            print("SELF-TEST FAIL: delegated 仍能批准 defer")
            return 1
        if _sm(status="closed",
               evidence="§1.1 已修复；复跑命令 python3 tools/x.py") != 2:
            print("SELF-TEST FAIL: closed 无 fixed_sha 仍被接受")
            return 1
        if _sm(status="closed",
               evidence="§1.1 已修复；fixed_sha=" + "a" * 64
                        + "；复跑命令 python3 tools/x.py") != 0:
            print("SELF-TEST FAIL: 带 fixed_sha 的 closed 被误拒")
            return 1

        # 作者裁决：subagent 输出必须被消费——发现提取 + 自动登记 finding。
        _rep = ("DOC: d\nCODE-ACTION: new\nHARD-REJECTIONS: 0\nVERDICT: SOUND\n"
                "## 发现\n"
                "1. **标题甲** (`os/kernel/src/lib.rs:kmain`): 现象。\n"
                "2. **标题乙** (`os/kernel/src/lib.rs:boot`): 现象。\n"
                "## 总评\n"
                "3. 无锚点的总体评价，不应算发现。\n")
        _fs = extract_findings(_rep)
        if len(_fs) != 2:
            print(f"SELF-TEST FAIL: 发现提取应为 2（有锚点），实得 {len(_fs)}")
            return 1
        _rep_pass = ("## 构件声明\n"
                     "1. **小结声明的理由**：Pass。§1.4 可对照。\n"
                     "2. **术语候选**：通过。§1.1 有用。\n")
        if extract_findings(_rep_pass):
            print("SELF-TEST FAIL: 构件声明的 PASS/通过 行被误提取为发现")
            return 1
        if not report_finding_errors("## 发现\n1. **无锚点缺陷**：现象。\n"):
            print("SELF-TEST FAIL: 「## 发现」里的无锚点行未被拒收")
            return 1
        if not all(f["location"] for f in _fs):
            print("SELF-TEST FAIL: 提取的发现缺 location")
            return 1
        # 登记幂等：同一报告登记两遍只产生一次 finding。
        _fdoc = "tmp/fixture-findings"
        ledger_append(db, "doc_step", {
            "doc_id": _fdoc, "stage": "tmp", "doc": "fixture-findings",
            "step": "5", "unit": "code", "status": "provisional-frozen",
            "frozen_at": "", "sha": "", "artifact_path": "",
            "assertion_set_sha": "", "expected_new_info": "", "new_info_proxy": "",
            "new_info_hit": "", "round": "1", "notes": "started 2099-01-01T00:00:00"})
        _n1, _ids1 = register_report_findings(db, _fdoc, 5, "code-correctness", _rep, "x")
        _n2, _ids2 = register_report_findings(db, _fdoc, 5, "code-correctness", _rep, "x")
        if _n1 != 2 or _n2 != 0:
            print(f"SELF-TEST FAIL: 发现登记非幂等（{_n1}/{_n2}）")
            return 1
        _open = [f for f in table_rows(db, "finding")
                 if f.get("doc_id") == _fdoc and f.get("status") == "open"]
        if len(_open) != 2:
            print(f"SELF-TEST FAIL: 发现未落 open finding（{len(_open)}）")
            return 1
        if not all(f.get("severity") == "P1" for f in _open):
            print("SELF-TEST FAIL: 发现默认 severity 应为 P1")
            return 1
        # 角色在复验里再次报同一问题：不能因为旧行 closed 就吞掉，必须重新打开。
        _reopen_id = _ids1[0]
        ledger_update(db, "finding", {"finding_id": _reopen_id},
                      {"status": "closed",
                       "evidence": "fixed_sha=" + "a" * 64 + "；§1.1"})
        _n3, _ids3 = register_report_findings(
            db, _fdoc, 5, "code-correctness", _rep, "y")
        _after = [f for f in table_rows(db, "finding")
                  if f.get("finding_id") == _reopen_id]
        if _n3 != 1 or not _after or _after[0].get("status") != "open":
            print("SELF-TEST FAIL: 复验再次报告同一问题未重新打开 finding")
            return 1

        # 分级（作者 2026-11-29）：报告必须显式 `[HARD]`/`[SHOULD]`；
        # 分级决定落账 severity，进而决定是否阻断冻结。三件事都要钉住：
        # ① 缺分级=格式错误；② SHOULD→P3、HARD→P1；③ 只有 P0/P1 阻断。
        if not report_finding_errors("## 发现\n1. **无分级** (§1.1)：现象。\n"):
            print("SELF-TEST FAIL: 发现行缺分级未被拒收")
            return 1
        if report_finding_errors(
                "## 发现\n1. [SHOULD] **有分级** (§1.1)：现象。\n"):
            print("SELF-TEST FAIL: 带分级的合法发现被误拒")
            return 1
        _lvl_fs = extract_findings(
            "## 发现\n1. [HARD] **甲项** (§1.1)：x\n2. [SHOULD] **乙项** (§1.2)：y\n")
        if [f["level"] for f in _lvl_fs] != ["HARD", "SHOULD"]:
            print(f"SELF-TEST FAIL: 分级提取错误：{_lvl_fs}")
            return 1
        _lvl_doc = "tmp/fixture-level"
        # 用 step3：REQUIRED_EVIDENCE 只有 outline-contract-check 一条，
        # 夹具可以走完整 complete 路径；用 step4 会被四道文档门挡住，
        # 「P1 阻断」断言就会因错误原因通过（空转）。
        _lvl_ck = runs / "tmp__fixture-level" / "step-03" / "checklist.md"
        _lvl_ck.parent.mkdir(parents=True, exist_ok=True)
        _lvl_ck.write_text(
            f"- [x] S | 结论：ok | 证据：python3 tools/outline-contract-check.py "
            f"{root / 'artifact.md'} | 位置：§1\n", encoding="utf-8")
        ledger_append(db, "doc_step", {
            "doc_id": _lvl_doc, "stage": "tmp", "doc": "fixture-level",
            "step": "3", "unit": "ch12", "status": "in-progress",
            "assertion_set_sha": "", "expected_new_info": "",
            "new_info_proxy": "", "new_info_hit": "", "round": "1",
            "notes": "started 2099-01-01T00:00:00"})
        _n_lv, _ids_lv = register_report_findings(
            db, _lvl_doc, 3, "editor",
            "## 发现\n1. [HARD] **甲项** (§1.1)：x\n2. [SHOULD] **乙项** (§1.2)：y\n",
            "z" * 64)
        if _n_lv != 2:
            print(f"SELF-TEST FAIL: 分级发现未全部登记（{_n_lv}）")
            return 1
        _sev = {f["finding_id"]: f.get("severity") for f in table_rows(db, "finding")
                if f.get("doc_id") == _lvl_doc}
        if sorted(_sev.values()) != ["P1", "P3"]:
            print(f"SELF-TEST FAIL: 分级未映射到 severity：{_sev}")
            return 1
        # ③ 阻断行为单独用一套「非 report」finding 验零欠账门本身：
        # report:<role> 会额外触发 step_recheck（要求原角色重读），那是另一道门，
        # 混在一起就测不出「P3 不阻断」这一条。
        _blk_doc = "tmp/fixture-sev-gate"
        _blk_ck = runs / "tmp__fixture-sev-gate" / "step-03" / "checklist.md"
        _blk_ck.parent.mkdir(parents=True, exist_ok=True)
        _blk_ck.write_text(
            f"- [x] S | 结论：ok | 证据：python3 tools/outline-contract-check.py "
            f"{root / 'artifact.md'} | 位置：§1\n", encoding="utf-8")
        ledger_append(db, "doc_step", {
            "doc_id": _blk_doc, "stage": "tmp", "doc": "fixture-sev-gate",
            "step": "3", "unit": "ch12", "status": "in-progress",
            "assertion_set_sha": "", "expected_new_info": "",
            "new_info_proxy": "", "new_info_hit": "", "round": "1",
            "notes": "started 2099-01-01T00:00:00"})
        for _fid, _sev in (("SEV-HARD", "P1"), ("SEV-SHOULD", "P3")):
            ledger_append(db, "finding", {
                "finding_id": _fid, "doc_id": _blk_doc, "step": "3",
                "severity": _sev, "rule": "fixture", "location": "§1.1",
                "evidence": "分级阻断夹具", "status": "open",
                "decision_id": "", "defer_until": "", "defer_consequence": ""})
        _lvl_art = root / "artifact.md"
        _lvl_args = _ns(db=str(db), checklists=str(ck), runs=str(runs),
                        doc="fixture-sev-gate", stage="tmp", step=3,
                        new_info_hit="no", artifact=str(_lvl_art))
        if cmd_complete(_lvl_args) == 0:
            print("SELF-TEST FAIL: open P1（[HARD]）未阻断 complete")
            return 1
        # 第一次 complete 若未被 P1 阻断会把状态推进；先复位再验 P3 放行。
        ledger_update(db, "doc_step", {"doc_id": _blk_doc, "step": "3"},
                      {"status": "in-progress"})
        for _f in table_rows(db, "finding"):
            if _f.get("doc_id") == _blk_doc and _f.get("severity") == "P1":
                ledger_update(db, "finding", {"finding_id": _f["finding_id"]}, {
                    "status": "closed",
                    "evidence": "fixed_sha=" + "a" * 64 + "；§1.1"})
        if cmd_complete(_lvl_args) != 0:
            print("SELF-TEST FAIL: 只剩 open P3（[SHOULD]）却仍阻断 complete")
            return 1

        # 接线断言：step1/2 的审计门必须真挂在 complete 上。
        # 变异实测（去掉 AUDIT_ROLE_FOR_STEP 后自测仍绿）暴露过：装置造了
        # 没有断言，门被摘掉也不会红。
        if set(AUDIT_ROLE_FOR_STEP) != {1, 2} or \
                roles_for_step(1) != ("scope-auditor",) or \
                roles_for_step(2) != ("fact-auditor",):
            print(f"SELF-TEST FAIL: step1/2 审计角色被改动："
                  f"{AUDIT_ROLE_FOR_STEP} / {roles_for_step(1)} / {roles_for_step(2)}")
            return 1
        # 行为侧：没有审计派发时 complete 必须失败。
        _ag_doc = "tmp/fixture-nodispatch"
        _ag_ck = runs / "tmp__fixture-nodispatch" / "step-01" / "checklist.md"
        _ag_ck.parent.mkdir(parents=True, exist_ok=True)
        _ag_ck.write_text(
            f"- [x] S | 结论：ok | 证据：python3 tools/scope-check.py "
            f"{root / 'artifact.md'} | 位置：§1\n", encoding="utf-8")
        ledger_append(db, "doc_step", {
            "doc_id": _ag_doc, "stage": "tmp", "doc": "fixture-nodispatch",
            "step": "1", "unit": "scope", "status": "in-progress",
            "assertion_set_sha": "", "expected_new_info": "",
            "new_info_proxy": "", "new_info_hit": "", "round": "1",
            "notes": "started 2099-01-01T00:00:00"})
        if cmd_complete(_ns(db=str(db), checklists=str(ck), runs=str(runs),
                            doc="fixture-nodispatch", stage="tmp", step=1,
                            new_info_hit="no",
                            artifact=str(root / "artifact.md"))) == 0:
            print("SELF-TEST FAIL: step1 无 scope-auditor 派发却放行 complete")
            return 1

        # C4：真实报告的两种写法必须进入提取器，且同一节下的两条不同
        # 发现不能因 location 相同而互吞（r10 实测）。
        _rep_heading = ("## 4. 发现\n"
                        "### F1 [SHOULD] §1.2 — 前向引用\n"
                        "### F2 [SHOULD] §1.2 — 生产者外溢\n"
                        "- P1-1 [SHOULD] §2.0：机制泄漏\n")
        _fs2 = extract_findings(_rep_heading)
        if len(_fs2) != 3:
            print(f"SELF-TEST FAIL: 标题/条目式发现应提取 3 条，实得 {len(_fs2)}")
            return 1
        if report_finding_errors(_rep_heading):
            print("SELF-TEST FAIL: 带序号的「## 4. 发现」被误判为无锚点")
            return 1
        _n4, _ids4 = register_report_findings(
            db, _fdoc, 5, "test-audit", _rep_heading, "z")
        if _n4 != 3:
            print(f"SELF-TEST FAIL: 同节不同标题的发现应登记 3 条，实得 {_n4}")
            return 1

        # C-2 遗产：MUST 正则设防断言（恒真/嵌套量词拒，安全正则过）。
        if not unsafe_must_rx(".*"):
            print("SELF-TEST FAIL: 恒真正则 .* 未被拒")
            return 1
        if not unsafe_must_rx("(a+)+$"):
            print("SELF-TEST FAIL: 嵌套量词 (a+)+$ 未被拒")
            return 1
        if unsafe_must_rx("(?m)^反例:\\s*\\S"):
            print("SELF-TEST FAIL: 安全正则被误拒")
            return 1
        # 角色集合冻结断言：删角色即红（变异自测——「装置没接」的最后一道）。
        # 刻意用字面量而非 ROLE_CODE 常量：与常量互比是同义反复，删常量成员仍绿
        # （本变异演练实测抓到过）。角色集合变更必须显式改这里 + 改 brief/must-items。
        if roles_for_step(5) != ("design-review", "code-correctness", "test-audit",
                                 "design-subtraction") or \
                roles_for_step(6) != ("design-review", "code-correctness", "test-audit",
                                      "design-subtraction"):
            print("SELF-TEST FAIL: roles_for_step 代码步角色集合被改动")
            return 1
        freeze5 = runs / "tmp__fixture-01" / "step-05" / "code-freeze.json"
        s5dir = root / "trio-fixture"
        s5dir.mkdir(exist_ok=True)
        if cmd_dispatch_plan(_ns(db=str(db), doc="fixture-01", stage="tmp", step=5,
                                 out=str(s5dir), artifact=str(freeze5))) != 0:
            print("SELF-TEST FAIL: dispatch-plan step5")
            return 1
        plan5 = json.loads((s5dir / "plan.json").read_text(encoding="utf-8"))
        if set(plan5["roles"]) != {"design-review", *ROLE_CODE}:
            print("SELF-TEST FAIL: step5 plan 角色集合与合并后的四角色不符")
            return 1
        agg5 = json.loads(freeze5.read_text(encoding="utf-8"))["aggregate_sha"]
        # runtime stub：receipt 反查的库（zcode turn_usage schema）。
        # started_at 刷新到 dispatch-plan 之后（receipt 的时间窗判据要求
        # session 晚于 plan——先写报告后补派发必须被拒）。
        _rt_db = root / "runtime-db.sqlite"
        con_rt = _sq3.connect(str(_rt_db))
        con_rt.execute("CREATE TABLE turn_usage (session_id TEXT, turn_id TEXT, "
                       "input_tokens INTEGER, output_tokens INTEGER, started_at INTEGER)")
        for _i in (1, 2, 3, 4):
            con_rt.execute(
                "INSERT INTO turn_usage VALUES (?, ?, 100, 20, ?)",
                (f"sess_subagent_fixture_{_i}", f"t{_i}",
                 int(datetime.now(timezone.utc).timestamp() * 1000)))
        con_rt.commit()
        con_rt.close()
        _RECEIPT_DB_OVERRIDE = _rt_db
        _code5 = str(root / "code.rs")

        def _role_text(role: str, ri: dict, tag: str) -> str:
            if role == "design-review":
                return (f"DOC: fixture-01\nCHAPTER: 5\nCODE-SHA256: {agg5}\n"
                        f"REVIEWER-MODEL: x\nISOLATION: fresh-context\n"
                        f"MUST-ITEMS: 8/8\nHARD-REJECTIONS: 0\n"
                        f"DESIGN-VERDICT: SOUND\nVERDICT: SOUND\n"
                        f"DISPATCH-ID: {plan5['plan_sha']}\n"
                        f"PROMPT-SHA: {ri['prompt_sha']}\n"
                        + "".join(f"CE-0{i}: PASS | evidence: [boot]({_code5})\n"
                                  for i in range(1, 9))
                        + "## 发现\n"
                        + "\n".join(f"[SHOULD] §1.{i} design-review {tag} 实质发现，足够长。"
                                    * 2 for i in range(1, 4))
                        + "\n" + "说明段落。" * 130 + "\n")
            _probe = PROBE_FIELDS[role]
            return (f"DOC: fixture-01\nCODE-SHA256: {agg5}\nCODE-ACTION: new\n"
                    f"REVIEWER-MODEL: x\nISOLATION: fresh-context\nHARD-REJECTIONS: 0\n"
                    f"VERDICT: SOUND\nDISPATCH-ID: {plan5['plan_sha']}\n"
                    f"PROMPT-SHA: {ri['prompt_sha']}\n## 发现\n"
                    f"{_probe}: §1.1 {role} 的探针内容，具体且可复核。\n"
                    + "\n".join(f"[SHOULD] §1.{i + 1} {role} {tag} 第{i}条实质发现与取证说明，"
                                "足够长以通过信息量门。" * 2 for i in range(3))
                    + "\n" + "说明段落。" * 130 + "\n")

        for _role, _ri in plan5["roles"].items():
            _txt = _role_text(_role, _ri, "step5")
            _rp = s5dir / "reports" / f"{_role}.md"
            _rp.parent.mkdir(exist_ok=True)
            _rp.write_text(_txt, encoding="utf-8")
            _tf = s5dir / "transcripts" / f"{_role}.txt"
            _tf.parent.mkdir(exist_ok=True)
            _tf.write_text(f"# harness transcript\nPLAN-SHA: {plan5['plan_sha']}\n"
                           f"TOKENS-IN: 100\nTOKENS-OUT: 20\n" + ("会话输出片段。" * 30) + "\n",
                           encoding="utf-8")
            if cmd_dispatch_result(_ns(db=str(db), plan=str(s5dir / "plan.json"),
                                       role=_role, report=str(_rp),
                                       task_id=f"trio-{_role}", transcript=str(_tf),
                                       tokens_in="100", tokens_out="20")) != 0:
                print(f"SELF-TEST FAIL: step5 dispatch-result {_role}")
                return 1
        # 裁决 ②A 负例：无 session-id（evidence=strong）→ complete 层的
        # receipt_errors 必须逐一点名（未绑定运行时记录 = 未证明真实执行）。
        _miss = receipt_errors(db, "tmp/fixture-01", 5)
        for _role in ROLE_CODE:
            if not any(_role in e and "verified receipt" in e for e in _miss):
                print(f"SELF-TEST FAIL: receipt_errors 未点名 {_role}", _miss[:3])
                return 1
        # 正例：传 --session-id（runtime stub 已建）→ evidence=verified。
        _sess = {r: f"sess_subagent_fixture_{i + 1}"
                 for i, r in enumerate(plan5["roles"])}
        for _role, _ri in plan5["roles"].items():
            _rp2 = s5dir / "reports2" / f"{_role}.md"
            _rp2.parent.mkdir(exist_ok=True)
            _rp2.write_text(_role_text(_role, _ri, "step5r2"), encoding="utf-8")
            if cmd_dispatch_result(_ns(db=str(db), plan=str(s5dir / "plan.json"),
                                       role=_role, report=str(_rp2),
                                       task_id=f"trio2-{_role}", transcript=str(_tf),
                                       tokens_in="100", tokens_out="20",
                                       session_id=_sess[_role])) != 0:
                print(f"SELF-TEST FAIL: step5 verified dispatch-result {_role}")
                return 1
        # me 预审走 cmd_me_case/cmd_me_result（receipt 与三对抗同规格）。
        if cmd_me_case(_ns(db=str(db), doc="fixture-01", stage="tmp", step=5,
                           out=str(s5dir / "me-05"), artifact=str(freeze5),
                           reports=str(s5dir / "reports"))) != 0:
            print("SELF-TEST FAIL: me-case step5 trio")
            return 1
        # me-case 之后刷新 stub session 的 started_at（receipt 时间窗判据：
        # session 须晚于 plan——先有 plan 才有派发）。
        con_rt2 = _sq3.connect(str(_rt_db))
        con_rt2.execute("UPDATE turn_usage SET started_at = ? WHERE session_id = ?",
                        (int(datetime.now(timezone.utc).timestamp() * 1000) + 2000,
                         "sess_subagent_fixture_1"))
        con_rt2.commit()
        con_rt2.close()
        plan5m = json.loads((s5dir / "me-05" / "me-plan-05.json").read_text(encoding="utf-8"))
        _me5 = s5dir / "me-05" / "me-05.md"
        _me5.write_text(
            "PREJUDGE: PROCEED\nPLAN-SHA: " + plan5m["plan_sha"] + "\n"
            + "\n".join(f"§1.{i} me 实质审查叙述 {i}，长度足以通过信息量门。" * 8
                        for i in range(1, 5)) + "\n" + "说明段落。" * 130 + "\n",
            encoding="utf-8")
        _tf5m = s5dir / "me-05" / "transcript-05.txt"
        _tf5m.write_text("# me transcript\nPLAN-SHA: " + plan5m["plan_sha"] +
                         "\nTOKENS-IN: 100\nTOKENS-OUT: 20\n" + "会话输出片段。" * 30,
                         encoding="utf-8")
        if cmd_me_result(_ns(db=str(db), doc="fixture-01", stage="tmp", step=5,
                             out=str(s5dir / "me-05"), verdict="PROCEED",
                             report=str(_me5), task_id="trio-me",
                             transcript=str(_tf5m),
                             session_id="sess_subagent_fixture_1")) != 0:
            print("SELF-TEST FAIL: step5 me-result verified")
            return 1
        if receipt_errors(db, "tmp/fixture-01", 5):
            print("SELF-TEST FAIL: verified 后 receipt_errors 仍报红",
                  receipt_errors(db, "tmp/fixture-01", 5)[:3])
            return 1
        _diag5 = check_reports(5, s5dir / "reports2", freeze5, db=db,
                               doc_id="tmp/fixture-01", require_dispatch=True)
        if _diag5:
            print("SELF-TEST FAIL: step5 三对抗合法 provenance 被判红", _diag5[:3])
            return 1
        # 负例：UNSOUND 却 HARD=0（自相矛盾）必须被拦。
        _badcc = s5dir / "reports" / "code-correctness.md"
        _goodcc = _badcc.read_text(encoding="utf-8")
        _badcc.write_text(_goodcc.replace("VERDICT: SOUND", "VERDICT: UNSOUND"),
                          encoding="utf-8")
        if not any("自相矛盾" in e for e in check_reports(
                5, s5dir / "reports", freeze5, db=db, doc_id="tmp/fixture-01")):
            print("SELF-TEST FAIL: UNSOUND+HARD=0 未被拦")
            return 1
        _badcc.write_text(_goodcc, encoding="utf-8")
        # D-06 正例：UNSOUND+HARD=1 是合法格式（亮红阻断在 complete 层，非格式错误）。
        _badcc.write_text(_goodcc.replace("VERDICT: SOUND", "VERDICT: UNSOUND").replace(
            "HARD-REJECTIONS: 0", "HARD-REJECTIONS: 1"), encoding="utf-8")
        if any("自相矛盾" in e or "缺 HARD" in e for e in check_reports(
                5, s5dir / "reports", freeze5, db=db, doc_id="tmp/fixture-01")):
            print("SELF-TEST FAIL: UNSOUND+HARD=1 仍被判格式非法（D-06 未生效）")
            return 1
        _badcc.write_text(_goodcc, encoding="utf-8")
        # step6 沿用：aggregate 未变 → 三对抗报告可沿用 step5（reports 目录只放 design-review）。
        # step6 合并后，最终 code freeze 就是 step5 的产物。
        freeze6 = runs / "tmp__fixture-01" / "step-05" / "code-freeze.json"
        agg6 = json.loads(freeze6.read_text(encoding="utf-8"))["aggregate_sha"]
        if agg6 != agg5:
            print("SELF-TEST FAIL: 夹具前提不成立（step5/6 aggregate 不一致）")
            return 1
        s6dir = root / "trio-fixture-6"
        s6dir.mkdir(exist_ok=True)
        if cmd_dispatch_plan(_ns(db=str(db), doc="fixture-01", stage="tmp", step=6,
                                 out=str(s6dir), artifact=str(freeze6))) != 0:
            print("SELF-TEST FAIL: dispatch-plan step6")
            return 1
        plan6 = json.loads((s6dir / "plan.json").read_text(encoding="utf-8"))
        if set(plan6["roles"]) != {"design-review", *ROLE_CODE}:
            print("SELF-TEST FAIL: step6 plan 角色集合不符")
            return 1
        _dri = plan6["roles"]["design-review"]
        _code_abs = str(root / "code.rs")
        _drtxt = (f"DOC: fixture-01\nCHAPTER: 6\nCODE-SHA256: {agg6}\n"
                  f"REVIEWER-MODEL: x\nISOLATION: fresh-context\nMUST-ITEMS: 8/8\n"
                  f"HARD-REJECTIONS: 0\nDESIGN-VERDICT: SOUND\nVERDICT: SOUND\n"
                  f"DISPATCH-ID: {plan6['plan_sha']}\nPROMPT-SHA: {_dri['prompt_sha']}\n"
                  + "".join(f"CE-0{i}: PASS | evidence: [boot]({_code_abs})\n"
                            for i in range(1, 9))
                  + "## 发现\n" + "\n".join(f"[SHOULD] §1.{i} design-review 实质发现叙述，足够长以复核。" * 2
                                            for i in range(1, 4))
                  + "\n" + "说明段落。" * 130 + "\n")
        (s6dir / "reports").mkdir(exist_ok=True)
        (s6dir / "reports" / "design-review.md").write_text(_drtxt, encoding="utf-8")
        _tf6 = s6dir / "transcripts" / "design-review.txt"
        _tf6.parent.mkdir(exist_ok=True)
        _tf6.write_text(f"# harness transcript\nPLAN-SHA: {plan6['plan_sha']}\n"
                        f"TOKENS-IN: 100\nTOKENS-OUT: 20\n" + ("会话输出片段。" * 30) + "\n",
                        encoding="utf-8")
        if cmd_dispatch_result(_ns(db=str(db), plan=str(s6dir / "plan.json"),
                                   role="design-review",
                                   report=str(s6dir / "reports" / "design-review.md"),
                                   task_id="dr-6", transcript=str(_tf6),
                                   tokens_in="100", tokens_out="20")) != 0:
            print("SELF-TEST FAIL: step6 dispatch-result design-review")
            return 1
        _me6 = s6dir / "me-06.md"
        _me6.write_text("# me\nverdict=PROCEED\n", encoding="utf-8")
        _v4_event(db, "tmp/fixture-01", 6, "dispatch-result", "completed-pass",
                  "me-agent", plan6["plan_sha"], sha_file(_me6), sha_file(freeze6),
                  str(_me6), "verdict=PROCEED;ratification=provisional")
        _diag6 = check_reports(6, s6dir / "reports", freeze6, db=db,
                               doc_id="tmp/fixture-01", require_dispatch=True)
        if not any("缺报告" in e for e in _diag6):
            print("SELF-TEST FAIL: step6 未重派三对抗却未报缺报告", _diag6[:4])
            return 1
        # 报告沿用已删除：step6 必须像 step5 一样重新派发三对抗。
        for _role in ROLE_CODE:
            _ri = plan6["roles"][_role]
            _txt6 = (f"DOC: fixture-01\nCHAPTER: 6\nCODE-SHA256: {agg6}\n"
                     f"CODE-ACTION: new\nREVIEWER-MODEL: x\nISOLATION: fresh-context\n"
                     f"HARD-REJECTIONS: 0\nVERDICT: SOUND\n"
                     f"DISPATCH-ID: {plan6['plan_sha']}\n"
                     f"PROMPT-SHA: {_ri['prompt_sha']}\n## 发现\n"
                     f"{PROBE_FIELDS[_role]}: §1.1 {_role} 探针，具体可复核。\n"
                     + "\n".join(f"[SHOULD] §1.{i + 1} {_role} step6 复验发现，"
                                 "足够长以通过信息量门。" * 2 for i in range(3))
                     + "\n" + "说明段落。" * 130 + "\n")
            _rp6 = s6dir / "reports" / f"{_role}.md"
            _rp6.write_text(_txt6, encoding="utf-8")
            _tf6r = s6dir / "transcripts" / f"{_role}.txt"
            _tf6r.write_text(f"# harness transcript\nPLAN-SHA: {plan6['plan_sha']}\n"
                             f"TOKENS-IN: 100\nTOKENS-OUT: 20\n"
                             + ("会话输出片段。" * 30) + "\n", encoding="utf-8")
            if cmd_dispatch_result(_ns(
                    db=str(db), plan=str(s6dir / "plan.json"), role=_role,
                    report=str(_rp6), task_id=f"s6-{_role}", transcript=str(_tf6r),
                    tokens_in="100", tokens_out="20")) != 0:
                print(f"SELF-TEST FAIL: step6 重派 {_role}")
                return 1
        _diag6 = check_reports(6, s6dir / "reports", freeze6, db=db,
                               doc_id="tmp/fixture-01", require_dispatch=True)
        if _diag6:
            print("SELF-TEST FAIL: step6 重派三对抗后仍判红", _diag6[:4])
            return 1
        # 变异：收敛期改代码 → aggregate 变 → 旧报告失效，必须重派。
        (root / "code.rs").write_text("pub fn boot() {}\npub fn extra() {}\n",
                                      encoding="utf-8")
        cmd_freeze_code(_ns(db=str(db), doc="fixture-01", stage="tmp", runs=str(runs),
                            step=5, code_file=[str(root / "code.rs")]))
        _diag6b = check_reports(6, s6dir / "reports", freeze6, db=db,
                                doc_id="tmp/fixture-01", require_dispatch=True)
        if not any(("CODE-SHA" in e or "缺报告" in e) for e in _diag6b):
            print("SELF-TEST FAIL: 代码变更后旧报告未失效", _diag6b[:3])
            return 1
        (root / "code.rs").write_text("pub fn boot() {}\n", encoding="utf-8")
        cmd_freeze_code(_ns(db=str(db), doc="fixture-01", stage="tmp", runs=str(runs),
                            step=5, code_file=[str(root / "code.rs")]))
    # ---- D-136：author-pass 终态门 ----
        adb = root / "author-db"
        subprocess.run([sys.executable, str(LEDGER), "--db", str(adb), "init", "--force"],
                       cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
        adoc = "tmp/author-read"
        asha = sha_file(root / "artifact.md")
        for n in range(1, 15):
            ledger_append(adb, "doc_step", {
                "doc_id": adoc, "stage": "tmp", "doc": "author-read", "step": str(n),
                "unit": "u", "status": "frozen", "sha": asha, "artifact_path": str(root / "artifact.md")})
        anote = root / "author-note.md"
        anote.write_text("终态读者记录：全篇读完，接缝一致，术语稳定，锚点全部可解析；"
                         "两处措辞批注已记入 marginalia。\n", encoding="utf-8")
        # C1：session: 证据变异断言（stub 会话库已在 self_test 开头挂好）。
        if not author_evidence_ok("session:msg_selftest_user_0001")[0]:
            print("SELF-TEST FAIL: stub 用户消息未被接受")
            return 1
        for bad_ev in ("session:abc12345", "session:msg_selftest_asst_0001",
                       "session:msg_missing000001"):
            ok, why = author_evidence_ok(bad_ev)
            if ok:
                print(f"SELF-TEST FAIL: session 证据未拒伪造引用（{bad_ev}）：{why}")
                return 1
        _SESSION_DB_OVERRIDE = root / "no-such-session-db.sqlite"
        if author_evidence_ok("session:msg_selftest_user_0001")[0]:
            print("SELF-TEST FAIL: 会话库缺失未 fail-closed")
            return 1
        _SESSION_DB_OVERRIDE = sdb
        # A4：证据校验必须在终态/阻断检查之前，且任意字符串不得冒充亲签。
        for bad_ev in ("self-test-token", "gpg:" + "0" * 40, "session:short"):
            if cmd_author_read_eligibility(
                    _ns(db=str(adb), doc="author-read", stage="tmp",
                        author_evidence=bad_ev, delegated=False)) != 2:
                print(f"SELF-TEST FAIL: eligibility 未拒无效证据（{bad_ev}）")
                return 1
        aarg = _ns(db=str(adb), doc="author-read", stage="tmp", result="pass",
                   author_evidence="", author_sign="SELF-TEST", note=str(anote))
        before = (len(table_rows(adb, "review_event")), len(table_rows(adb, "finding")))
        if not author_read_blockers(adb, adoc):
            print("SELF-TEST FAIL: 无派发证据却判作者阅读可达")
            return 1
        if cmd_author_read(aarg) != 2:
            print("SELF-TEST FAIL: 中途 author-read 未被拒")
            return 1
        if (len(table_rows(adb, "review_event")), len(table_rows(adb, "finding"))) != before:
            print("SELF-TEST FAIL: 被拒的 author-read 仍写了账")
            return 1
        # 全严重级 open=0：连 open P2 也挡作者阅读（D01 的 clippy 欠账即此类）。
        ledger_append(adb, "finding", {
            "finding_id": "SELFTEST-OPEN-P2", "doc_id": adoc, "step": "5",
            "severity": "P2", "rule": "clippy-ratchet", "location": "test.rs:1",
            "evidence": "fixture", "status": "open", "decision_id": "",
            "defer_until": "", "defer_consequence": ""})
        if not any("SELFTEST-OPEN-P2" in e for e in author_read_blockers(adb, adoc)):
            print("SELF-TEST FAIL: open P2 未挡作者阅读终态门")
            return 1
        ledger_update(adb, "finding", {"finding_id": "SELFTEST-OPEN-P2"}, {"status": "closed"})
        # 旧证据（doc_sha 不符 + 报告不存在）不得放行。
        _v4_event(adb, adoc, 4, "dispatch-result", "completed-pass", "beginner-me",
                  "p" * 64, asha, "0" * 64, str(root / "no-such-report.md"), "evidence=stale")
        if not author_read_blockers(adb, adoc):
            print("SELF-TEST FAIL: 旧 sha/不存在报告的派发证据被接受")
            return 1
        # 齐备且绑定当前 sha 的证据 → 可达。
        for n in sorted(REPORT_STEPS):
            for role in roles_for_step(n):
                rp = root / f"report-{n}-{role}.md"
                rp.write_text(f"# {role}\n绑定当前产物的真实报告。\n", encoding="utf-8")
                rs = sha_file(rp)
                _v4_event(adb, adoc, n, "dispatch-result", "completed-pass", role,
                          "p" * 64, rs, asha, str(rp), "evidence=test")
            rp = root / f"me-{n}.md"
            rp.write_text(f"# me {n}\n", encoding="utf-8")
            _v4_event(adb, adoc, n, "dispatch-result", "completed-pass", "me-agent",
                      "p" * 64, sha_file(rp), asha, str(rp), "verdict=PROCEED")
        errs = author_read_blockers(adb, adoc)
        if errs:
            print("SELF-TEST FAIL: 齐备终态证据仍被拦", errs[:3])
            return 1
        # C1 正路径：stub 用户消息亲签 + 实质读者记录 → author-read PASS 落账。
        _stub_sign_part("tmp/author-read|author-read|pass")
        # A-7 后 author-read 消费 skip-audit：夹具先补齐亲签覆盖（免追认告警）。
        _v4_event(adb, adoc, 0, "unit-ratify", "completed-pass", "ratified-by-author",
                  "u", "", "", "",
                  "steps=" + ",".join(str(n) for n in range(1, 15)))
        aok = _ns(db=str(adb), doc="author-read", stage="tmp", result="pass",
                  author_evidence="session:msg_selftest_user_0001",
                  author_sign="SELF-TEST", note=str(anote))
        if cmd_author_read(aok) != 0:
            print("SELF-TEST FAIL: 合法亲签 author-read 未放行")
            return 1
        # 模板句 note 不得冒充读者记录。
        emptynote = root / "author-note-empty.md"
        emptynote.write_text("已读，没问题。", encoding="utf-8")
        aempty = _ns(db=str(adb), doc="author-read", stage="tmp", result="pass",
                     author_evidence="session:msg_selftest_user_0001",
                     author_sign="SELF-TEST", note=str(emptynote))
        if cmd_author_read(aempty) != 2:
            print("SELF-TEST FAIL: 模板句/空洞 note 被当成读者记录")
            return 1
        _SESSION_DB_OVERRIDE = None
        # A4：author-read 本身也要拒无效证据（不能靠前面的阻断检查兜底）。
        aarg.author_evidence = "self-test-token"
        if cmd_author_read(aarg) != 2:
            print("SELF-TEST FAIL: author-read 未拒无效作者证据")
            return 1
        # D-R1 对抗复验：status DRIFT 告警（cwd 无关）+ 分类计数 helper 的机械门。
        ledger_update(adb, "doc_step", {"doc_id": adoc, "step": "4"}, {"sha": "0" * 64})
        import io as _io
        import contextlib as _ctx
        buf = _io.StringIO()
        with _ctx.redirect_stdout(buf):
            cmd_status(_ns(db=str(adb), doc="author-read", stage="tmp"))
        if "DRIFT" not in buf.getvalue() or "step 4" not in buf.getvalue():
            print("SELF-TEST FAIL: status 未报 sha 漂移")
            return 1
        cbuf = _io.StringIO()
        _print_blockers(["open finding P2: X", "step 3 角色 beginner-me 缺绑定当前产物的真实派发回报",
                         "step 4 缺绑定当前产物的 me 预审 verdict"], cbuf)
        if "finding=1" not in cbuf.getvalue() or "派发=1" not in cbuf.getvalue() \
                or "me=1" not in cbuf.getvalue():
            print("SELF-TEST FAIL: blocker 分类计数错误", cbuf.getvalue())
            return 1
        # me-decision-001：声明表驱动的接线 liveness + potency。
        # 必须放在临时目录仍有效时执行（夹具要写 db/runs/产物）。
        if _wiring_selftest(db, root, runs) != 0:
            return 1
    print("SELF-TEST OK workflow-run")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Workflow v4 14 步编排器")
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")

    def doc_args(p):
        for k in ("doc", "stage", "doc-name"):
            p.add_argument(f"--{k}", default="")

    p = sub.add_parser("start"); doc_args(p)
    p.add_argument("--step", type=int, required=True)
    p.add_argument("--expected-new-info", required=True)
    p.add_argument("--new-info-proxy", action="append", default=[],
                   choices=["root_cause", "path_symbol", "overturned_decision",
                            "contract_delta", "test_delta", "subtraction_adopted"])
    p.add_argument("--task", default="")
    p.add_argument("--trigger", action="append", default=[])
    p.add_argument("--layer", default="all", choices=["L0", "L1", "L2", "all"])
    p.add_argument("--checklists", default=str(DEFAULT_CHECKLISTS))
    p.add_argument("--runs", default=str(DEFAULT_RUNS))
    p.add_argument("--d00", action="store_true")
    p.add_argument("--reopen", action="store_true")
    p.add_argument("--reason", default="")

    p = sub.add_parser("complete"); doc_args(p)
    p.add_argument("--step", type=int, required=True)
    p.add_argument("--new-info-hit", required=True, choices=["yes", "no", "partial"])
    p.add_argument("--new-info-evidence", action="append", default=[],
                   help="本轮新增结论的可复核产物（yes/partial 必填）")
    p.add_argument("--artifact", default="")
    p.add_argument("--reports", default="")
    p.add_argument("--manifest", default="")
    p.add_argument("--checklists", default=str(DEFAULT_CHECKLISTS))
    p.add_argument("--runs", default=str(DEFAULT_RUNS))
    p.add_argument("--replay", action="store_true")
    p.add_argument("--reason", default="")

    p = sub.add_parser("status"); doc_args(p)
    p = sub.add_parser("migrate-legacy")
    p.add_argument("--db", default=str(DEFAULT_DB))

    p = sub.add_parser("pending-review"); doc_args(p)
    p = sub.add_parser("next"); doc_args(p)

    p = sub.add_parser("invalidate"); doc_args(p)
    p.add_argument("--step", type=int)
    p.add_argument("--code-path", default="")
    p.add_argument("--force", action="store_true")

    p = sub.add_parser("freeze-code"); doc_args(p)
    p.add_argument("--step", type=int, default=6)
    p.add_argument("--code-file", action="append", default=[])
    p.add_argument("--related-code", default="")
    p.add_argument("--runs", default=str(DEFAULT_RUNS))

    p = sub.add_parser("author-read-eligibility"); doc_args(p)
    p.add_argument("--author-evidence", default="")
    p.add_argument("--delegated", action="store_true")
    p.add_argument("--author-sign", default="", help=argparse.SUPPRESS)
    p = sub.add_parser("author-read"); doc_args(p)
    p.add_argument("--result", required=True, choices=["pass", "veto", "not-read"])
    p.add_argument("--note", default="")
    p.add_argument("--author-evidence", default="")
    p.add_argument("--author-sign", default="", help=argparse.SUPPRESS)

    p = sub.add_parser("link-code"); doc_args(p)
    p.add_argument("--step", type=int, required=True)
    p.add_argument("--code-path", required=True)
    p.add_argument("--symbol", default="")
    p.add_argument("--relation", default="reads")

    p = sub.add_parser("finding"); doc_args(p)
    p.add_argument("--step", type=int)
    p.add_argument("--id", required=True)
    p.add_argument("--severity", default="", help="省略则沿用已有 severity；新 finding 默认 P2")
    p.add_argument("--rule", default="")
    p.add_argument("--location", default="")
    p.add_argument("--evidence", default="")
    p.add_argument("--status", default="open",
                   choices=["open", "closed", "author-deferred"])
    p.add_argument("--decision-id", default="")
    p.add_argument("--defer-until", default="")
    p.add_argument("--defer-consequence", default="")
    p.add_argument("--author-evidence", default="",
                   help="关闭/降级 finding 时作者亲签证据")
    p.add_argument("--delegated", action="store_true",
                   help="me-agent 代裁关闭/降级 finding（诚实标注 delegated-by-me-agent）")

    p = sub.add_parser("dispatch")
    p.add_argument("--step", type=int, required=True)
    p.add_argument("--role", required=True)
    p.add_argument("--package", required=True)

    # subagent P0 修复：派发计划 / 派发结果 / me-agent / 作者追认
    p = sub.add_parser("dispatch-plan"); doc_args(p)
    p.add_argument("--step", type=int, required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--artifact", default="")

    p = sub.add_parser("dispatch-result")
    p.add_argument("--plan", required=True)
    p.add_argument("--role", required=True)
    p.add_argument("--report", required=True)
    p.add_argument("--task-id", required=True)
    p.add_argument("--transcript", default="")
    p.add_argument("--tokens-in", default="0")
    p.add_argument("--tokens-out", default="0")
    p.add_argument("--session-id", default="",
                   help="subagent 的运行时 session id（反查真实用量 → evidence=verified）")

    p = sub.add_parser("me-case"); doc_args(p)
    p.add_argument("--step", type=int, required=True)
    p.add_argument("--out", default="")
    p.add_argument("--runs", default="")
    p.add_argument("--reports", default="")
    p.add_argument("--artifact", default="")

    p = sub.add_parser("me-result"); doc_args(p)
    p.add_argument("--step", type=int, required=True)
    p.add_argument("--verdict", required=True)
    p.add_argument("--report", default="")
    p.add_argument("--out", default="")
    p.add_argument("--runs", default="")
    p.add_argument("--task-id", default="")
    p.add_argument("--transcript", default="",
                   help="me-agent 会话记录（含 PLAN-SHA 与 TOKENS-IN/OUT）")
    p.add_argument("--session-id", default="",
                   help="me-agent 的运行时 session id（反查真实用量 → evidence=verified）")

    p = sub.add_parser("ratify"); doc_args(p)
    p.add_argument("--unit", required=True)
    p.add_argument("--author-evidence", default="",
                   help="作者亲签证据（session:<message-id>，须含本次操作摘要串）")
    p.add_argument("--delegated", action="store_true",
                   help="me-agent 代签（进追认队列，账本记 delegated-by-me-agent）")
    p.add_argument("--author-sign", default="", help=argparse.SUPPRESS)
    p.add_argument("--note", default="")
    p.add_argument("--reason", default="")
    p.add_argument("--override-block", action="store_true")


    p = sub.add_parser("inject")
    p.add_argument("--layer", default="L0", choices=["L0", "L1", "L2", "all"])
    p.add_argument("--task", default="")
    p.add_argument("--trigger", action="append", default=[])
    p.add_argument("--extra", action="append", default=[])
    p.add_argument("--brief", action="append", default=[])
    p.add_argument("--manifest", default="")

    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if args.cmd == "start":
        return cmd_start(args)
    if args.cmd == "complete":
        return cmd_complete(args)
    if args.cmd == "status":
        return cmd_status(args)
    if args.cmd == "migrate-legacy":
        return cmd_migrate_legacy(args)
    if args.cmd == "pending-review":
        return cmd_pending_review(args)
    if args.cmd == "next":
        return cmd_next(args)
    if args.cmd == "invalidate":
        return cmd_invalidate(args)
    if args.cmd == "freeze-code":
        return cmd_freeze_code(args)
    if args.cmd == "author-read-eligibility":
        return cmd_author_read_eligibility(args)
    if args.cmd == "author-read":
        return cmd_author_read(args)
    if args.cmd == "link-code":
        return cmd_link_code(args)
    if args.cmd == "finding":
        return cmd_finding(args)
    if args.cmd == "dispatch":
        return cmd_dispatch(args)
    if args.cmd == "dispatch-plan":
        return cmd_dispatch_plan(args)
    if args.cmd == "dispatch-result":
        return cmd_dispatch_result(args)
    if args.cmd == "me-case":
        return cmd_me_case(args)
    if args.cmd == "me-result":
        return cmd_me_result(args)
    if args.cmd == "ratify":
        return cmd_ratify(args)
    if args.cmd == "inject":
        return cmd_inject(args)
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
