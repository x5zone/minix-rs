#!/usr/bin/env python3
"""workflow-ledger.py — Workflow v4 文本数据库读写（R-5 / R-22 / R-27）

CSV 是唯一真相源；DuckDB 是读写接口。写入走「读全量 → union 新行 → COPY 整体写出」，
不手写 CSV；查询走 DuckDB 直挂 CSV，不落 .duckdb 文件。

子命令：
  init            建七张 CSV（可 --force 重建；默认种 step_dep 21 条边）
  append          追加一行（--table + --row JSON）
  query           执行 SQL（表名已注册为视图；--sql）
  affected        失效传播（--doc/--step 或 --code-path）
  check           结构/外键/状态/延期检查
  migrate         迁移 events.csv / todo-ledger / DECISIONS.md（--report）
  --self-test     临时目录全链路自测

用法示例：
  python3 tools/workflow-ledger.py init
  python3 tools/workflow-ledger.py append --table doc_step \
      --row '{"doc_id":"01-stage-kernel/01-boot-shim-bootstrap","stage":"01-stage-kernel","doc":"01-boot-shim-bootstrap","step":"1","status":"pending"}'
  python3 tools/workflow-ledger.py affected --code-path os/kernel/src/lib.rs
  python3 tools/workflow-ledger.py check
  python3 tools/workflow-ledger.py migrate --report rewrite-notes/meta/db/migration-report.md
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import duckdb
except ImportError:  # pragma: no cover - CI 明确报错，不静默降级
    print("workflow-ledger: 缺少 duckdb（python3 -m pip install duckdb）", file=sys.stderr)
    raise SystemExit(2)

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT / "rewrite-notes" / "meta" / "db"

SCHEMAS: dict[str, list[str]] = {
    "doc_step": ["doc_id", "stage", "doc", "step", "unit", "status", "frozen_at", "sha",
                 "artifact_path", "assertion_set_sha", "expected_new_info", "new_info_proxy",
                 "new_info_hit", "round", "notes", "code_action", "code_action_reason"],
    "code_file": ["path", "sha", "frozen_at", "test_frozen_at", "doc_id", "step",
                  # w4-reuse：复用声明在冻结时落账（freeze-code 校验后写入），
                  # C1 对账以账本为准——手改 code-freeze.json 无法伪造本记录。
                  "code_action", "reuse_reason", "reuse_anchor"],
    "doc_code_ref": ["doc_id", "step", "code_path", "symbol", "relation"],
    "review_event": ["review_id", "doc_id", "edition", "round", "review_type", "unit_ids",
                     "reviewer", "target_commit", "doc_sha", "report_path", "report_sha",
                     "status", "seq", "unit_sha", "notes"],
    "finding": ["finding_id", "doc_id", "step", "severity", "rule", "location", "evidence",
                "status", "decision_id", "defer_until", "defer_consequence",
                # ME-DECISION-BACKLOG-20261130：P2/P3 的可见 backlog id。
                # 新列必须追加在末尾（cmd_check 按表头全等比较）。
                "backlog_id"],
    "step_dep": ["doc_id", "upstream_step", "downstream_step"],
    "decision": ["decision_id", "date", "scope", "ruling", "evidence", "source",
                 "status", "superseded_by"],
}

# 14 步依赖展开成边；doc_id='*' 是全局模板（任何篇都适用），可按篇覆盖。
STEP_DEPS: list[tuple[str, str, str]] = [
    ("*", "1", "2"), ("*", "1", "3"),
    ("*", "2", "3"), ("*", "2", "4"), ("*", "2", "5"),
    ("*", "3", "4"),
    ("*", "4", "5"),
    ("*", "5", "6"),
    ("*", "6", "7"), ("*", "6", "8"), ("*", "6", "9"),
    ("*", "6", "10"), ("*", "6", "11"), ("*", "6", "12"),
    ("*", "7", "8"),
    ("*", "8", "13"),
    ("*", "9", "10"),
    ("*", "10", "13"),
    ("*", "11", "12"),
    ("*", "12", "13"),
    ("*", "13", "14"),
]

STATUS_DOC_STEP = {"pending", "in-progress", "frozen", "stale", "blocked", "stopped",
                   "provisional-frozen", "legacy-frozen",
                   # step6 合并入 step5 后只留 merged 标记行。
                   "merged",
                   # C4/w4-ev2：完成态统一 completed-waived；「作者签过」是
                   # unit-ratify.reviewer=ratified-by-author 事件，不是状态。
                   "completed-waived"}
STATUS_FINDING = {"open", "closed", "author-deferred", "withdrawn",
                  # 旧账兼容；新入口只写 open/closed/author-deferred。
                  "rejected", "deferred-approved",
                  "deferred-unapproved", "historical"}
# v4 事件枚举（与 review-units.py 的 V3.12 封闭集合隔离，各管各的账）。
EVENT_TYPES_V4 = {
    "dispatch-plan", "dispatch-result", "me-agent", "unit-ratify", "step-start",
    "finding-reclassify", "upstream-reopen",
    "step-complete", "author-read", "publication-gate", "author-read-surrogate",
    # V3.12 事件迁入 v4 账本后的兼容类型
    "T1-chapter", "T2-section", "full", "confirmation", "student-cold-read",
    "chinese-edit", "chapter-review", "summary-faithful", "chapter-freeze",
}
# 只覆盖 v4 新事件实际写入的状态；旧账的 FAIL/PASS/VETO 等仍在原账自管。
# completed-invalid 是合法状态：transcript 缺失等诚实失败会登记为它（F2-A），
# 必须入枚举——否则一次诚实失败永久毒化 check（loop3 交叉评审 M-05 实测）。
EVENT_STATUS_V4 = {"planned", "completed-pass", "completed-fail", "completed-invalid"}

NEW_DECISIONS = [
    ("WORKFLOW-v4-SL-12", "2026-11-25", "workflow",
     "禁用词机械阻断：SL-12 error 级，词表独立文件", "KICKOFF §二.6 / §2.11.7", "author", "active", ""),
    ("WORKFLOW-v4-TERM-WARN", "2026-11-25", "workflow",
     "术语 TR-6 降 WARN（作者追认）", "KICKOFF §二.6 / §2.11.7", "author", "active", ""),
    ("WORKFLOW-v4-TERM-INLINE", "2026-11-25", "workflow",
     "术语行内首次定义为主（形式由编辑 agent 回答；me-agent provisional）", "me-agent 2026-11-25 裁决", "me-agent", "provisional", ""),
    ("WORKFLOW-v4-EDITOR-IDIOM", "2026-11-25", "workflow",
     "editor brief 增加中文惯用法职责，计入 HARD-REJECTIONS", "KICKOFF §二.6 / §2.11.8", "author", "active", ""),
    ("WORKFLOW-v4-SCOPE-NO-D01", "2026-11-25", "workflow",
     "本次完成整个 workflow；D01 跑通与轨迹记录属后验数据，另行安排", "作者 2026-11-25 会话", "author", "active", ""),
    ("WORKFLOW-v4-L0-FIRST-PRINCIPLE", "2026-11-25", "workflow",
     "第一原则管代码也管教学；Ch2/Ch4 讲机制是本职，三架构对照须点明语义同一", "me-agent 2026-11-25 裁决", "me-agent", "provisional", ""),
    ("WORKFLOW-v4-CH4-SUMMARY", "2026-11-25", "workflow",
     "Ch4 小结收成一句，保留标题、删五条 bullet；Ch3 不动", "me-agent 2026-11-25 裁决", "me-agent", "provisional", ""),
    ("WORKFLOW-v4-OUTLINE-VIEWS", "2026-11-25", "workflow",
     "大纲 gate = instructional + editor + reader-b 三份 3/3；reader-b 为附加报告", "me-agent 2026-11-25 裁决", "me-agent", "provisional", ""),
]


def q(path: Path | str) -> str:
    """DuckDB SQL 字符串字面量。"""
    return str(path).replace("'", "''")


def table_path(db: Path, table: str) -> Path:
    return db / f"{table}.csv"


def connect(db: Path) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    for table in SCHEMAS:
        p = table_path(db, table)
        if p.is_file():
            con.execute(
                f"CREATE OR REPLACE VIEW {table} AS "
                f"SELECT * FROM read_csv('{q(p)}', all_varchar=true, header=true)"
            )
    return con


def create_header(db: Path, table: str, force: bool) -> Path:
    p = table_path(db, table)
    if p.exists() and not force:
        return p
    cols = ", ".join(f"{c} VARCHAR" for c in SCHEMAS[table])
    con = duckdb.connect()
    con.execute(f"CREATE TABLE t ({cols})")
    con.execute(f"COPY (SELECT * FROM t WHERE false) TO '{q(p)}' (HEADER, DELIMITER ',')")
    con.close()
    return p


def append_rows(db: Path, table: str, rows: list[dict[str, object]]) -> int:
    if table not in SCHEMAS:
        sys.exit(f"workflow-ledger: 未知表 {table}")
    cols = SCHEMAS[table]
    p = table_path(db, table)
    if not p.is_file():
        sys.exit(f"workflow-ledger: {p} 不存在，先跑 init")
    con = duckdb.connect()
    temp = "new_rows"
    con.execute(f"CREATE TEMP TABLE {temp} (" + ", ".join(f"{c} VARCHAR" for c in cols) + ")")
    for row in rows:
        unknown = set(row) - set(cols)
        if unknown:
            sys.exit(f"workflow-ledger: 表 {table} 未知列 {sorted(unknown)}")
        vals = [row.get(c) for c in cols]
        con.execute(f"INSERT INTO {temp} VALUES (" + ", ".join("?" for _ in cols) + ")",
                    [None if v is None else str(v) for v in vals])
    con.execute(
        f"COPY (SELECT * FROM read_csv('{q(p)}', all_varchar=true, header=true) "
        f"UNION ALL BY NAME SELECT * FROM {temp}) "
        f"TO '{q(p)}' (HEADER, DELIMITER ',')"
    )
    con.close()
    return len(rows)


def cmd_init(db: Path, force: bool) -> int:
    db.mkdir(parents=True, exist_ok=True)
    # R2：--force 会清空全部表。对默认账本（真实项目账本）必须显式二次确认，
    # 否则一条命令即可抹掉 2,600 条事件（实测可清空）。自测/临时库不受限。
    if force and db.resolve() == DEFAULT_DB.resolve():
        if os.environ.get("WORKFLOW_LEDGER_ALLOW_RESET") != "1":
            print("ledger: ⛔ 拒绝对默认账本执行 init --force（会清空全部事件）。"
                  "确需重置：设 WORKFLOW_LEDGER_ALLOW_RESET=1（作者显式操作）",
                  file=sys.stderr)
            return 2
    for table in SCHEMAS:
        create_header(db, table, force)
    seed = force
    if not seed:
        p = table_path(db, "step_dep")
        con = duckdb.connect()
        n = con.execute(
            f"SELECT count(*) FROM read_csv('{q(p)}', all_varchar=true, header=true)"
        ).fetchone()[0]
        con.close()
        seed = (n == 0)
    if seed:
        append_rows(db, "step_dep", [
            {"doc_id": d, "upstream_step": u, "downstream_step": w} for d, u, w in STEP_DEPS
        ])
    print(f"init OK {db}（{len(SCHEMAS)} 表；step_dep {'已种' if seed else '未动'}）")
    return 0


def _finding_shape_errors(row: dict) -> list[str]:
    """B5：finding 的 doc_id/step 必须能被阻断逻辑消费。

    存量 53 条 open 全写成 `01-stage-kernel/01-stage-kernel` 这类占位值，
    阻断逻辑按 `f.doc_id == doc_id` 过滤 → 0 条生效。写入路径就要拦住，
    否则任何绕过 workflow-run 的直接 append 都会重新制造「看不见的 finding」。
    """
    errs: list[str] = []
    doc_id = str(row.get("doc_id", "") or "")
    parts = doc_id.split("/")
    if len(parts) < 2 or not parts[0] or not parts[1] or parts[0] == parts[1]:
        errs.append(f"finding.doc_id={doc_id!r} 形如占位值（真实形态如 "
                    f"'01-stage-kernel/01-boot-shim-bootstrap'）")
    step = str(row.get("step", "") or "").strip()
    if not step:
        errs.append("finding.step 不能为空")
    elif step not in {"1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12",
                      "13", "14", "post-14"}:
        errs.append(f"finding.step={step!r} 非法（须 1..14 或 post-14）")
    return errs


# F1-B：事件账本不可变；受保护字段只能由 workflow-run 在进程内推进。
# 环境变量不是安全边界（同一账户的调用者可设置），因此彻底移除 env 后门。
PROTECTED_UPDATE_COLUMNS: dict[str, set[str]] = {
    "doc_step": {"status", "sha", "artifact_path", "assertion_set_sha",
                 "frozen_at", "round", "unit", "notes", "code_action",
                 "code_action_reason"},
    "finding": {"status", "severity", "doc_id", "step", "rule", "location",
                "evidence", "decision_id", "defer_until", "defer_consequence",
                "backlog_id"},
    # w4-reuse：声明列只能由 freeze-code 写（loop3 交叉评审 M-08：公开口可伪造声明）。
    "code_file": {"sha", "frozen_at", "test_frozen_at", "code_action",
                  "reuse_reason", "reuse_anchor"},
    "review_event": {"*"},   # 整表不可 update
}


def _auto_backlog_id(row: dict) -> dict:
    """ME-DECISION-BACKLOG-20261130：P2/P3（非 withdrawn）自动派生 backlog_id。

    backlog_id 不是第二状态机，只是 finding_id 的可见别名；这样 complete/ratify/
    author-read 可以用同一张表机械检查“每条 P2/P3 都有 backlog”。
    """
    if str(row.get("severity", "")) in ("P2", "P3") \
            and str(row.get("status", "")) != "withdrawn" \
            and not str(row.get("backlog_id", "") or "").strip() \
            and str(row.get("finding_id", "") or "").strip():
        row = dict(row)
        row["backlog_id"] = "BL-" + str(row["finding_id"])
    return row


def apply_append(db: Path, table: str, row: dict, internal: bool = False) -> tuple[int, str]:
    if table not in SCHEMAS:
        return 2, f"未知表 {table}"
    if not isinstance(row, dict):
        return 2, "--row 必须是 JSON 对象"
    if table == "doc_step" and not internal:
        return 2, "doc_step 只能由 workflow-run 的 complete/ratify 推进，禁止通用 append"
    if table == "review_event" and not internal:
        # 只放行出版门这一窄事件（publish-gate.sh 需要）；追认/作者阅读/派发
        # 等授权事件一律只能由 workflow-run 在进程内写。
        if (row.get("review_type") != "publication-gate"
                or row.get("status") not in ("PASS", "FAIL")
                or not str(row.get("reviewer", "")).startswith("author:")):
            return 2, ("review_event 的授权事件（unit-ratify/author-read/"
                       "dispatch-result 等）只能由 workflow-run 写入")
    if (table == "code_file" and not internal
            and {"code_action", "reuse_reason", "reuse_anchor"} & set(row)):
        return 2, ("code_file 的复用声明列只能由 workflow-run 的 freeze-code "
                   "--reuse-decl 写入")
    if table == "finding":
        if not internal:
            # P1-7：公共 append 不接受非法 severity / 旧状态 / withdrawn；
            # 这些只能由 workflow-run 的专用命令或迁移脚本（internal）写。
            sev_raw = str(row.get("severity", "") or "")
            if sev_raw not in ("P0", "P1", "P2", "P3"):
                return 2, (f"finding.severity 必须是 P0/P1/P2/P3"
                           f"（实得 {row.get('severity')!r}；小写/空格也拒收）")
            row = dict(row)
            row["severity"] = sev_raw
            st_raw = str(row.get("status", "open") or "open")
            if st_raw not in ("open", "closed", "author-deferred"):
                return 2, (f"finding.status={st_raw!r} 不允许经公共 append 写入"
                           "（只允许 open/closed/author-deferred）")
        row = _auto_backlog_id(row)
        errs = _finding_shape_errors(row)
        if errs:
            return 2, "；".join(errs)
    try:
        n = append_rows(db, table, [row])
    except Exception as e:
        return 1, f"append 失败：{e}"
    return 0, f"append OK {table} +{n}"


def cmd_append(db: Path, table: str, raw: str) -> int:
    try:
        row = json.loads(raw)
    except json.JSONDecodeError as e:
        sys.exit(f"workflow-ledger: --row 不是合法 JSON：{e}")
    rc, msg = apply_append(db, table, row, internal=False)
    print(("ledger: ⛔ " if rc else "") + msg, file=sys.stderr if rc else sys.stdout)
    return rc


def apply_update(db: Path, table: str, where: dict, sets: dict,
                 internal: bool = False) -> tuple[int, str]:
    if table not in SCHEMAS:
        return 2, f"未知表 {table}"
    if not isinstance(where, dict) or not where or not isinstance(sets, dict) or not sets:
        return 2, "--where/--set 必须是非空 JSON 对象"
    unknown = (set(where) | set(sets)) - set(SCHEMAS[table])
    if unknown:
        return 2, f"表 {table} 未知列 {sorted(unknown)}"
    protected = PROTECTED_UPDATE_COLUMNS.get(table, set())
    if not internal:
        if "*" in protected:
            return 2, f"{table} 是事件账本，整表禁止 update"
        bad = sorted(set(sets) & protected)
        if bad:
            return 2, (f"{table} 的 {bad} 是受保护字段，只能通过 workflow-run "
                       f"的 complete/ratify/invalidate/freeze-code 推进")
    if table == "finding" and "backlog_id" not in sets:
        fid = str(where.get("finding_id", "") or "")
        sev = str(sets.get("severity", "") or "")
        st = str(sets.get("status", "") or "")
        if fid and sev in ("P2", "P3") and st != "withdrawn":
            sets = dict(sets)
            sets["backlog_id"] = "BL-" + fid
    p = table_path(db, table)
    if not p.is_file():
        return 2, f"{p} 不存在，先跑 init"
    con = duckdb.connect()
    try:
        con.execute(f"CREATE TEMP TABLE t AS SELECT * FROM read_csv('{q(p)}', all_varchar=true, header=true)")
        # 惰性列迁移：SCHEMAS 新增列后，旧 CSV 头缺列会让 UPDATE 直接失败。
        # 缺列补成空 VARCHAR 并随本次写回，旧数据不变（新列旧行为空 = 未声明）。
        have = {d[0] for d in con.execute("SELECT * FROM t LIMIT 0").description}
        for c in SCHEMAS[table]:
            if c not in have:
                con.execute(f'ALTER TABLE t ADD COLUMN "{c}" VARCHAR')
        cond = " AND ".join(f"{k} = ?" for k in where)
        n = con.execute(f"SELECT count(*) FROM t WHERE {cond}", list(where.values())).fetchone()[0]
        if n == 0:
            return 1, f"update: {table} 无匹配行 {where}"
        set_clause = ", ".join(f"{k} = ?" for k in sets)
        con.execute(f"UPDATE t SET {set_clause} WHERE {cond}",
                    list(sets.values()) + list(where.values()))
        con.execute(f"COPY (SELECT * FROM t) TO '{q(p)}' (HEADER, DELIMITER ',')")
    finally:
        con.close()
    return 0, f"update OK {table} rows={n}"


def cmd_update(db: Path, table: str, where_raw: str, set_raw: str) -> int:
    try:
        where = json.loads(where_raw); sets = json.loads(set_raw)
    except json.JSONDecodeError as e:
        sys.exit(f"workflow-ledger: --where/--set 不是合法 JSON：{e}")
    rc, msg = apply_update(db, table, where, sets, internal=False)
    print(("ledger: ⛔ " if rc else "") + msg, file=sys.stderr if rc else sys.stdout)
    return rc


def cmd_query(db: Path, sql: str, fmt: str) -> int:
    # F1-B：query 只读。禁止 COPY/ATTACH/写操作覆盖源 CSV。
    if re.search(r"\b(COPY|ATTACH|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER)\b", sql,
                 re.IGNORECASE):
        print("ledger: ⛔ query 只读，禁止写 SQL（含 COPY/ATTACH）", file=sys.stderr)
        return 2
    con = connect(db)
    cur = con.execute(sql)
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    if fmt == "json":
        print(json.dumps([dict(zip(cols, r)) for r in rows], ensure_ascii=False, indent=2))
    else:
        w = csv.writer(sys.stdout)
        w.writerow(cols)
        w.writerows(rows)
    return 0


def cmd_affected(db: Path, doc: str | None, step: str | None, code_path: str | None) -> int:
    con = connect(db)
    result: dict[str, object] = {}
    if code_path:
        refs = con.execute(
            "SELECT DISTINCT doc_id, CAST(step AS INTEGER) FROM doc_code_ref WHERE code_path = ?",
            [code_path],
        ).fetchall()
        affected = set()
        for d, s in refs:
            rows = con.execute(
                """
                WITH RECURSIVE affected(step) AS (
                    SELECT CAST(downstream_step AS INTEGER) FROM step_dep
                     WHERE doc_id IN (?, '*') AND CAST(upstream_step AS INTEGER) = ?
                    UNION
                    SELECT CAST(d.downstream_step AS INTEGER) FROM step_dep d
                      JOIN affected a ON CAST(d.upstream_step AS INTEGER) = a.step
                     WHERE d.doc_id IN (?, '*')
                )
                SELECT step FROM affected
                """,
                [d, s, d],
            ).fetchall()
            affected.add((d, s))
            affected.update((d, int(r[0])) for r in rows)
        result = {"code_path": code_path,
                  "affected": [{"doc_id": d, "step": s} for d, s in sorted(affected)]}
    else:
        if not doc or step is None:
            sys.exit("workflow-ledger: affected 需要 --code-path 或 --doc + --step")
        rows = con.execute(
            """
            WITH RECURSIVE affected(step) AS (
                SELECT CAST(downstream_step AS INTEGER) FROM step_dep
                 WHERE doc_id IN (?, '*') AND CAST(upstream_step AS INTEGER) = ?
                UNION
                SELECT CAST(d.downstream_step AS INTEGER) FROM step_dep d
                  JOIN affected a ON CAST(d.upstream_step AS INTEGER) = a.step
                 WHERE d.doc_id IN (?, '*')
            )
            SELECT step FROM affected ORDER BY step
            """,
            [doc, step, doc],
        ).fetchall()
        result = {"doc_id": doc, "changed_step": int(step),
                  "affected_steps": [int(r[0]) for r in rows]}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def _read_header(p: Path) -> list[str]:
    with p.open(newline="", encoding="utf-8") as f:
        return next(csv.reader(f), [])


def migrate_headers(db: Path) -> list[str]:
    """表头惰性迁移：SCHEMAS 新增列后，旧 CSV 头缺列会卡住 check/complete
    （迁移只发生在首次 update——鸡生蛋死锁，loop3 交叉评审 M-01 实测）。
    缺列补空列写回（既有数据不变，语义同 apply_update 的回填）；
    未知列不迁移、报人工处理。"""
    msgs: list[str] = []
    for table, cols in SCHEMAS.items():
        p = table_path(db, table)
        if not p.is_file():
            continue
        header = _read_header(p)
        missing = [c for c in cols if c not in header]
        unknown = [c for c in header if c not in cols]
        if unknown:
            msgs.append(f"{table} 表头含未知列 {unknown}（不迁移，需人工处理）")
            continue
        if not missing:
            continue
        con = duckdb.connect()
        try:
            con.execute(
                f"CREATE TEMP TABLE t AS SELECT * FROM read_csv('{q(p)}', "
                f"all_varchar=true, header=true)")
            for c in missing:
                con.execute(f'ALTER TABLE t ADD COLUMN "{c}" VARCHAR')
            con.execute(f"COPY (SELECT * FROM t) TO '{q(p)}' (HEADER, DELIMITER ',')")
        finally:
            con.close()
        msgs.append(f"{table} 迁移：补列 {missing}")
    return msgs


def cmd_check(db: Path) -> int:
    errs: list[str] = []
    for msg in migrate_headers(db):
        print(f"MIGRATE {msg}", file=sys.stderr)
    for table, cols in SCHEMAS.items():
        p = table_path(db, table)
        if not p.is_file():
            errs.append(f"缺表 {p}")
            continue
        header = _read_header(p)
        if header != cols:
            errs.append(f"{table} 表头不符：{header} != {cols}")
    if errs:
        for e in errs:
            print(f"FAIL {e}", file=sys.stderr)
        return 2

    con = connect(db)
    for status in [r[0] for r in con.execute("SELECT DISTINCT status FROM doc_step").fetchall()]:
        if status and status not in STATUS_DOC_STEP:
            errs.append(f"doc_step 非法 status={status}")
    for status in [r[0] for r in con.execute("SELECT DISTINCT status FROM finding").fetchall()]:
        if status and status not in STATUS_FINDING:
            errs.append(f"finding 非法 status={status}")
    for sev in [r[0] for r in con.execute("SELECT DISTINCT severity FROM finding").fetchall()]:
        if sev and str(sev) not in ("P0", "P1", "P2", "P3"):
            errs.append(f"finding 非法 severity={sev}（只允许 P0–P3）")
    for fid, sev, ev, dec in con.execute(
            "SELECT finding_id, severity, evidence, decision_id FROM finding "
            "WHERE status = 'withdrawn'").fetchall():
        # 评审 F13：withdrawn 是无签名的“洗掉 finding”出口；只允许 P3 非缺陷、
        # 带 NON-FINDING: 前缀、作者/me 的 decision_id 与 source_line 源行。
        # P0/P1 永远不能 withdrawn（真缺陷只能修）。
        if (str(sev or "") != "P3" or not str(ev or "").startswith("NON-FINDING:")
                or not str(dec or "").strip() or "source_line=" not in str(ev or "")):
            errs.append(f"withdrawn 只允许 P3 + NON-FINDING: + decision_id + "
                        f"source_line=（{fid}）")

    # ME-DECISION-BACKLOG-20261130：finding_id 唯一；P0/P1 不得 author-deferred；
    # P2/P3（非 withdrawn）必须有可见 backlog_id + location，状态合法；
    # author-deferred 的日期必须可解析且未过期。
    for (fid, n) in con.execute(
            "SELECT finding_id, count(*) FROM finding GROUP BY finding_id "
            "HAVING count(*) > 1").fetchall():
        errs.append(f"finding_id 重复：{fid}（{n} 行）")
    for (fid,) in con.execute(
            "SELECT finding_id FROM finding WHERE status = 'author-deferred' "
            "AND severity IN ('P0','P1')").fetchall():
        errs.append(f"P0/P1 不允许 author-deferred：{fid}")
    from datetime import date as _date
    today = _date.today().isoformat()
    seen_backlog: dict[str, str] = {}
    for fid, sev, st, bid, loc, until in con.execute(
            "SELECT finding_id, severity, status, backlog_id, location, defer_until "
            "FROM finding WHERE status <> 'withdrawn' "
            "AND severity IN ('P2','P3')").fetchall():
        bid = str(bid or "").strip()
        if not bid:
            errs.append(f"P2/P3 缺 backlog_id：{fid}")
        elif bid != "BL-" + fid:
            errs.append(f"P2/P3 backlog_id 格式不符（应 BL-{fid}）：{bid}")
        elif bid in seen_backlog:
            errs.append(f"backlog_id 重复：{bid}（{seen_backlog[bid]} / {fid}）")
        else:
            seen_backlog[bid] = fid
        if (not str(loc or "").strip()
                or str(loc).strip() in ("[UNRECOVERABLE]", "[UNKNOWN]")):
            errs.append(f"P2/P3 缺可定位 location（无法定位 backlog）：{fid}")
        if str(st or "") not in ("open", "closed", "author-deferred"):
            errs.append(f"P2/P3 非法 status={st}：{fid}")
        if str(st or "") == "author-deferred":
            raw = str(until or "").strip()
            try:
                if len(raw) == 10:
                    due = raw
                else:
                    due = _date.fromisoformat(raw.replace("Z", "+00:00")[:10]).isoformat()
            except ValueError:
                errs.append(f"P2/P3 author-deferred 日期非法：{fid} ({raw!r})")
                continue
            if due < today:
                errs.append(f"P2/P3 author-deferred 已过期：{fid} ({due})")

    # v4 新事件（dispatch-plan/dispatch-result/me-agent）单独校验枚举；
    # 旧账事件（step-*/T1-*/author-read 等）与 skip-gates 的自定义 status 保持原样，
    # 避免把 V3.12 语义塞进新类型（两轮 bagging 的 DS 反驳已采纳）。
    v4_types = EVENT_TYPES_V4 & {"dispatch-plan", "dispatch-result", "me-agent", "unit-ratify"}
    for rt, st in con.execute(
            "SELECT DISTINCT review_type, status FROM review_event").fetchall():
        if rt in v4_types and st and st not in EVENT_STATUS_V4:
            errs.append(f"review_event 非法 v4 status={st}（{rt}）")

    bad_steps = con.execute(
        "SELECT doc_id, upstream_step, downstream_step FROM step_dep "
        "WHERE TRY_CAST(upstream_step AS INTEGER) NOT BETWEEN 1 AND 14 "
        "   OR TRY_CAST(downstream_step AS INTEGER) NOT BETWEEN 1 AND 14"
    ).fetchall()
    for row in bad_steps:
        errs.append(f"step_dep 步骤越界：{row}")

    bad_defers = con.execute(
        "SELECT finding_id FROM finding WHERE status = 'deferred-approved' AND ("
        "decision_id IS NULL OR decision_id = '' OR defer_until IS NULL OR defer_until = '' "
        "OR defer_consequence IS NULL OR defer_consequence = '')"
    ).fetchall()
    for row in bad_defers:
        errs.append(f"deferred-approved 缺 decision/until/consequence：{row[0]}")

    # R-3：deferred-approved 必须有真实 decision 行、decision 有日期；到期未完成回到阻断。
    from datetime import date as _date
    today = _date.today()
    for fid, did, until in con.execute(
        "SELECT finding_id, decision_id, defer_until FROM finding "
        "WHERE status = 'deferred-approved'"
    ).fetchall():
        if not did:
            continue  # 已由 bad_defers 报
        dec = con.execute("SELECT date FROM decision WHERE decision_id = ?", [did]).fetchone()
        if not dec:
            errs.append(f"deferred-approved 的 decision 不存在：{fid} -> {did}")
        elif not (dec[0] or "").strip():
            errs.append(f"deferred-approved 的 decision 缺日期：{did}")
        try:
            d = _date.fromisoformat(str(until))
        except ValueError:
            errs.append(f"deferred-approved 的 defer_until 不是 YYYY-MM-DD：{fid} -> {until}")
        else:
            if d <= today:
                errs.append(f"deferred-approved 已到期，回到阻断：{fid}（until={until}）")

    frozen_bad = con.execute(
        "SELECT f.finding_id FROM finding f JOIN doc_step d "
        " ON f.doc_id = d.doc_id AND TRY_CAST(f.step AS INTEGER) = TRY_CAST(d.step AS INTEGER) "
        " WHERE f.status = 'deferred-unapproved' "
        " AND d.status IN ('frozen', 'completed-waived')"
    ).fetchall()
    for row in frozen_bad:
        errs.append(f"deferred-unapproved 却冻结：{row[0]}")

    # 按 step 粒度：冻结 step N 要求「step<=N 且非 post-14」的 P0 都已解决；
    # 下游 step 的 P0 不阻止上游先冻结（14 步顺序推进的正常形态）。
    # 旧实现按 doc 全局 join，任何 open P0 都让已冻结的上游步全部 FAIL。
    open_p0 = con.execute(
        "SELECT DISTINCT f.doc_id FROM finding f JOIN doc_step d "
        " ON f.doc_id = d.doc_id "
        " AND CAST(f.step AS INTEGER) <= CAST(d.step AS INTEGER) "
        " AND f.step != 'post-14' "
        " WHERE f.status = 'open' AND f.severity = 'P0' "
        " AND d.status IN ('frozen', 'completed-waived')"
    ).fetchall()
    for row in open_p0:
        errs.append(f"open P0 与完成态并存（step<=冻结步）：{row[0]}")

    # 冻结行必须有产物与指纹；artifact 变了说明绕过 invalidate。
    for doc_id, step, apath, sha, asha, _ in con.execute(
        "SELECT doc_id, step, artifact_path, sha, assertion_set_sha, status "
        "FROM doc_step WHERE status IN ('frozen', 'completed-waived')"
    ).fetchall():
        if not apath:
            errs.append(f"完成步缺 artifact_path：{doc_id} step {step}")
            continue
        p = Path(apath) if Path(apath).is_absolute() else ROOT / apath
        if not p.is_file():
            errs.append(f"完成步 artifact 不存在：{doc_id} step {step} -> {apath}")
        elif sha and sha != hashlib.sha256(p.read_bytes()).hexdigest():
            # D-06c（loop3 交叉评审）：代码产物不做「纯润色」豁免——
            # assertion-set 对 .rs 新增整函数无感，追加 backdoor 也能洗白。
            # 直接比 sha；文本产物才保留断言集合豁免。
            # 作用域：漂移是该 (doc,step) 的运营状态（status 已显 [DRIFT]、
            # 终态门按 doc 硬拦），在本全局 check 里降为 WARN——若计硬错，
            # 一个篇的漂移会卡住所有其他篇的 complete（与 skip-audit 的
            # 全局告警死锁同病）。
            warn = (f"完成步 artifact 已变（须 re-open 重冻）：{doc_id} step {step}")
            if p.suffix in (".rs", ".c", ".h"):
                warn = (f"代码 artifact 已变（绕过 invalidate）：{doc_id} step {step}")
            else:
                cur_asha = ""
                r = subprocess.run(["python3", str(ROOT / "tools/assertion-set.py"),
                                    "--sha", str(p)], cwd=ROOT, capture_output=True,
                                   text=True)
                if r.returncode == 0:
                    cur_asha = r.stdout.strip()
                if asha and cur_asha == asha:
                    warn = ""
            if warn:
                print(f"WARN {warn}", file=sys.stderr)

    bad_supersede = con.execute(
        "SELECT decision_id FROM decision WHERE status = 'superseded' AND "
        "(superseded_by IS NULL OR superseded_by = '')"
    ).fetchall()
    for row in bad_supersede:
        errs.append(f"superseded 缺 superseded_by：{row[0]}")

    # style-baseline 不能是账外豁免：每个 .allow 必须有 defer-approved finding 与四要素。
    # 只对正式账本做（临时夹具库没有这些 finding）。
    for bp in (sorted((ROOT / "tools" / "style-baseline").rglob("*.allow"))
               if db.resolve() == DEFAULT_DB.resolve() else []):
        rel = bp.relative_to(ROOT / "tools" / "style-baseline").as_posix()
        doc_id = rel[:-len(".allow")].removeprefix("rewrite-notes/").removesuffix(".md")
        head = bp.read_text(encoding="utf-8", errors="replace")
        for key in ("decision:", "finding:", "until:", "author:"):
            if key not in head:
                errs.append(f"style-baseline 缺 {key}：{rel}")
        found = con.execute(
            "SELECT finding_id FROM finding WHERE doc_id = ? AND rule = 'style-baseline' "
            "AND status = 'deferred-approved'", [doc_id]).fetchall()
        if not found:
            errs.append(f"style-baseline 无 defer-approved finding：{doc_id}")

    refs = con.execute("SELECT DISTINCT code_path FROM doc_code_ref").fetchall()
    for (p,) in refs:
        if p and not (ROOT / p).exists():
            errs.append(f"doc_code_ref 代码路径不存在：{p}")

    for table, key in [("doc_step", "doc_id, step"), ("code_file", "path, doc_id"),
                       ("step_dep", "doc_id, upstream_step, downstream_step"),
                       ("decision", "decision_id")]:
        dups = con.execute(
            f"SELECT {key}, count(*) FROM {table} GROUP BY {key} HAVING count(*) > 1"
        ).fetchall()
        for row in dups:
            errs.append(f"{table} 重复键：{row}")

    if errs:
        for e in errs:
            print(f"FAIL {e}", file=sys.stderr)
        return 2
    print(f"check OK {len(SCHEMAS)} 表")
    return 0


def _load_yaml(path: Path):
    import yaml
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data or []


def _todo_rows(todo_dir: Path) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for p in sorted(todo_dir.glob("*.yaml")):
        data = _load_yaml(p)
        if not isinstance(data, list):
            continue
        for item in data:
            if not isinstance(item, dict) or not item.get("id"):
                continue
            defer = item.get("defer") if isinstance(item.get("defer"), dict) else {}
            status = str(item.get("status", "open"))
            if status == "defer-approved":
                status = "deferred-approved"
            doc = str(item.get("doc", ""))
            stage = str(item.get("stage", ""))
            doc_id = f"{stage}/{doc}" if stage and doc else (doc or str(item["id"]))
            loc = ""
            if item.get("origin_file"):
                loc = str(item["origin_file"])
                if item.get("origin_line"):
                    loc += f":{item['origin_line']}"
            rows.append({
                "finding_id": str(item["id"]),
                "doc_id": doc_id,
                "step": "",
                "severity": str(item.get("severity", "")),
                "rule": str(item.get("kind", "todo-ledger")),
                "location": loc,
                "evidence": str(item.get("title", "")),
                "status": status,
                "decision_id": str(defer.get("decision", "")),
                "defer_until": str(defer.get("until", "")),
                "defer_consequence": str(defer.get("consequence", "")),
            })
    return rows


def _decision_rows(decisions_md: Path) -> list[dict[str, object]]:
    """解析 DECISIONS.md 的两种形态：散文节（D-001..D-012）与八字段表（D-013 起）。

    表头：decision_id | reviewer_verdict | user_decision | decision_reason | scope |
          implementation_status | evidence | reopen_condition
    """
    text = decisions_md.read_text(encoding="utf-8")
    rows_by_id: dict[str, dict[str, object]] = {}

    # 1) 散文节
    parts = re.split(r"(?m)^##\s+(D-\d+)\s*(.*)$", text)
    for i in range(1, len(parts) - 1, 3):
        did = parts[i].strip()
        heading = parts[i + 1].strip()
        body = parts[i + 2].strip()
        m = re.search(r"(20\d{2}-\d{2}-\d{2})", body)
        rows_by_id.setdefault(did, {
            "decision_id": did,
            "date": m.group(1) if m else "",
            "scope": "workflow",
            "ruling": heading,
            "evidence": re.sub(r"\s+", " ", body)[:800],
            "source": decisions_md.name,
            "status": "active",
            "superseded_by": "",
        })

    # 2) 八字段表
    for line in text.splitlines():
        if not line.startswith("| D-"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 8:
            continue
        m = re.match(r"(D-\d+)", cells[0])
        if not m:
            continue
        did = m.group(1)
        date = re.search(r"(20\d{2}-\d{2}-\d{2})", line)
        # 前 6 列本应稳定，但旧表有个别行在 reason/evidence 内写了未转义的 |
        # （D-065/072/077）。用 scope 的取值定位分界：scope 列是第一格匹配
        # cross-crate/in-scope/stage-wide/... 的单元格；其后一格是 status。
        scope_idx = next(
            (i for i in range(1, len(cells) - 1)
             if re.match(r"(cross-crate|in-scope|stage-wide|cross-stage|workflow|doc)\b", cells[i])),
            4,
        )
        scope = cells[scope_idx]
        status = cells[scope_idx + 1] if scope_idx + 1 < len(cells) else ""
        evidence_text = (" | ".join(cells[scope_idx + 2:-1])
                         if len(cells) > scope_idx + 2 else "")
        rows_by_id.setdefault(did, {
            "decision_id": did,
            "date": date.group(1) if date else "",
            "scope": scope,
            "ruling": " | ".join(cells[1:scope_idx]),
            "evidence": f"{evidence_text} | reopen: {cells[-1]}"[:2000],
            "source": f"{decisions_md.name}#R18-判决账",
            "status": status,
            "superseded_by": "",
        })

    return list(rows_by_id.values())


def cmd_migrate(db: Path, report: Path, do_events: bool, do_todo: bool, do_decisions: bool) -> int:
    lines: list[str] = ["# 迁移报告（workflow-ledger.py）", ""]
    con = duckdb.connect()

    if do_events:
        src = ROOT / "rewrite-notes" / "meta" / "review" / "events.csv"
        if not src.is_file():
            sys.exit(f"migrate: 缺 {src}")
        # 旧文件是 CRLF，DuckDB 嗅探会失败；一次性迁移用标准库 csv 读入，
        # 写出仍经 append_rows（DuckDB）。迁移后新文件统一 LF。
        with src.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            data = []
            for raw in reader:
                row = {c: (raw.get(c) or "") for c in SCHEMAS["review_event"]}
                if any(raw.get(k) for k in raw if k not in SCHEMAS["review_event"]):
                    sys.exit(f"migrate: events.csv 出现未知列：{sorted(set(raw) - set(SCHEMAS['review_event']))}")
                data.append(row)
        append_rows(db, "review_event", data)
        lines += [f"- review_event: {len(data)} 行 ← {src.relative_to(ROOT)}（CRLF 源，一次性 csv 读入）"]

    if do_todo:
        # ME-DECISION-BACKLOG-20261130 / 评审 P1-7：todo YAML 没有 finding_id/
        # step/location，status 还含 historical/rejected/defer-approved；灌进
        # finding 表等于重建逃逸状态。review 债务只走 finding 表，通用 TODO 留在
        # todo-ledger，不再迁移。
        print("⛔ migrate --todo 已停用：review 债务只走 finding 表；"
              "todo-ledger 只服务非 review 的通用 TODO", file=sys.stderr)
        return 2

    if do_decisions:
        src = ROOT / "rewrite-notes" / "meta" / "coordination" / "review-eval" / "DECISIONS.md"
        if not src.is_file():
            sys.exit(f"migrate: 缺 {src}")
        data = _decision_rows(src)
        for row in data:
            if row["decision_id"] == "D-005":
                row["status"] = "superseded"
                row["superseded_by"] = "WORKFLOW-v4-SL-12"
        append_rows(db, "decision", data)
        append_rows(db, "decision", [
            dict(zip(SCHEMAS["decision"], r)) for r in NEW_DECISIONS
        ])
        lines += [f"- decision: {len(data)} 行 ← {src.name}；新增 {len(NEW_DECISIONS)} 行 v4 裁决",
                  "- D-005（腿是受控术语）→ superseded by WORKFLOW-v4-SL-12"]

    lines += ["", "## 迁移后计数", ""]
    dbcon = connect(db)
    for table in SCHEMAS:
        n = dbcon.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
        lines.append(f"- {table}: {n}")
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"migrate OK → {report}")
    return 0


def self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        db = Path(td) / "db"
        assert cmd_init(db, True) == 0
        # 七表存在且 step_dep 21 边
        for table in SCHEMAS:
            assert table_path(db, table).is_file(), table
        con = connect(db)
        assert con.execute("SELECT count(*) FROM step_dep").fetchone()[0] == len(STEP_DEPS)
        # append / query
        art = Path(td) / "artifact.md"
        art.write_text("fixture\n", encoding="utf-8")
        append_rows(db, "doc_step", [{
            "doc_id": "fixture-01", "stage": "tmp", "doc": "fixture-01",
            "step": "1", "unit": "scope", "status": "frozen", "frozen_at": "2026-11-25",
            "sha": hashlib.sha256(b"fixture\n").hexdigest(),
            "artifact_path": str(art), "assertion_set_sha": "def",
            "expected_new_info": "x", "new_info_proxy": "root_cause",
            "new_info_hit": "yes", "round": "1", "notes": "",
        }])
        con = connect(db)
        assert con.execute("SELECT count(*) FROM doc_step").fetchone()[0] == 1
        art = Path(td) / "artifact.md"
        art.write_text("fixture\n", encoding="utf-8")
        # R2 负例：不经内部通道直接改受保护字段必须被拒
        assert cmd_update(db, "doc_step",
                          '{"doc_id":"fixture-01","step":"1"}',
                          '{"status":"completed-waived"}') == 2, \
            "受保护字段未拦截"
        # update：状态从 frozen 改成 stale，再改回 frozen（进程内内部通道）
        assert apply_update(db, "doc_step", {"doc_id": "fixture-01", "step": "1"},
                            {"status": "stale"}, internal=True)[0] == 0
        con = connect(db)
        assert con.execute("SELECT status FROM doc_step WHERE doc_id='fixture-01'").fetchone()[0] == "stale"
        assert apply_update(db, "doc_step", {"doc_id": "fixture-01", "step": "1"},
                            {"status": "frozen"}, internal=True)[0] == 0
        # w4-reuse：旧 CSV（无新列）的惰性列迁移——在独立库构造旧头 CSV，
        # update 补列写回，既有值不变（不污染主夹具库）。
        legacy_db = Path(td) / "legacy-db"
        assert cmd_init(legacy_db, True) == 0
        legacy = table_path(legacy_db, "doc_step")
        legacy.write_text(
            "doc_id,stage,doc,step,unit,status,frozen_at,sha,artifact_path,"
            "assertion_set_sha,expected_new_info,new_info_proxy,new_info_hit,round,notes\n"
            "legacy-doc,tmp,legacy-doc,5,code,frozen,2026-11-01,abc,/tmp/a.md,,,,,1,n\n",
            encoding="utf-8")
        assert apply_update(legacy_db, "doc_step", {"doc_id": "legacy-doc", "step": "5"},
                            {"code_action": "reuse", "code_action_reason": "迁移夹具"},
                            internal=True)[0] == 0
        con = connect(legacy_db)
        _r = con.execute("SELECT code_action, code_action_reason, status FROM doc_step "
                         "WHERE doc_id='legacy-doc'").fetchone()
        assert _r == ("reuse", "迁移夹具", "frozen"), _r
        con.close()
        # F1-B：review_event 整表禁止 update，append 也不允许授权事件
        assert apply_update(db, "review_event", {}, {"status": "X"})[0] == 2
        assert apply_append(db, "review_event", {"review_type": "unit-ratify"})[0] == 2
        # affected：代码路径 → 步骤 4，再按 step_dep 递归到 5..14
        append_rows(db, "doc_code_ref", [{
            "doc_id": "fixture-01", "step": "4",
            "code_path": "os/kernel/src/lib.rs", "symbol": "kernel_main", "relation": "reads",
        }])
        import io
        from contextlib import redirect_stdout
        buf = io.StringIO()
        with redirect_stdout(buf):
            cmd_affected(db, None, None, "os/kernel/src/lib.rs")
        out = json.loads(buf.getvalue())
        steps = [x["step"] for x in out["affected"]]
        assert 4 in steps and 5 in steps and 14 in steps, steps
        # deferred-unapproved 冻结必须被 check 抓住
        append_rows(db, "finding", [{
            "finding_id": "F-1", "doc_id": "fixture-01", "step": "1",
            "severity": "P0", "rule": "r", "location": "l", "evidence": "e",
            "status": "deferred-unapproved", "decision_id": "",
            "defer_until": "", "defer_consequence": "",
        }])
        assert cmd_check(db) == 2
        # 清掉该 finding 后 check 应过
        p = table_path(db, "finding")
        assert p.is_file()
        rows = p.read_text(encoding="utf-8").splitlines()
        p.write_text("\n".join([rows[0]]) + "\n", encoding="utf-8")
        assert cmd_check(db) == 0
        # B5：占位 doc_id / 空 step 的 finding 必须被 append 拒绝
        assert _finding_shape_errors({"doc_id": "01-stage-kernel/01-stage-kernel",
                                      "step": "1"}), "占位 doc_id 未被判红"
        assert _finding_shape_errors({"doc_id": "fixture-01", "step": ""}), "空 step 未被判红"
        assert not _finding_shape_errors({
            "doc_id": "01-stage-kernel/01-boot-shim-bootstrap", "step": "4"})
        bad = json.dumps({"finding_id": "F-BAD", "doc_id": "x/x", "step": "4",
                          "severity": "P2", "rule": "r", "location": "",
                          "evidence": "", "status": "open", "decision_id": "",
                          "defer_until": "", "defer_consequence": ""})
        assert cmd_append(db, "finding", bad) == 2, "占位 doc_id 的 append 未被拒绝"
    print("SELF-TEST OK workflow-ledger")
    return 0


def cmd_backlog_backfill(db: Path, manifest: Path, apply: bool) -> int:
    """一次性迁移：为现有 P2/P3（非 withdrawn）行补 backlog_id。

    只写 backlog_id，不碰 severity/status/rule/location/evidence；dry-run 默认。
    manifest 记 fid/old/new/severity/status/csv_sha，供事后对账。
    """
    p = db / "finding.csv"
    if not p.is_file():
        print(f"⛔ 缺账本：{p}", file=sys.stderr)
        return 2
    csv_sha = hashlib.sha256(p.read_bytes()).hexdigest()
    rows = list(csv.DictReader(p.open(newline="", encoding="utf-8")))
    plan: list[dict] = []
    for r in rows:
        if str(r.get("severity", "")) not in ("P2", "P3"):
            continue
        if str(r.get("status", "")) == "withdrawn":
            continue
        if str(r.get("backlog_id", "") or "").strip():
            continue
        fid = str(r.get("finding_id", "") or "")
        if not fid:
            continue
        plan.append({"finding_id": fid, "old_backlog_id": "",
                     "new_backlog_id": "BL-" + fid,
                     "severity": r.get("severity", ""),
                     "status": r.get("status", ""), "csv_sha": csv_sha})
    print(f"{'APPLY' if apply else 'DRY-RUN'} backlog-backfill: {len(plan)} 行待补")
    if apply:
        manifest.parent.mkdir(parents=True, exist_ok=True)
        with manifest.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(plan[0].keys()) if plan else
                               ["finding_id", "old_backlog_id", "new_backlog_id",
                                "severity", "status", "csv_sha"])
            w.writeheader()
            w.writerows(plan)
        for item in plan:
            rc, msg = apply_update(db, "finding",
                                   {"finding_id": item["finding_id"]},
                                   {"backlog_id": item["new_backlog_id"]},
                                   internal=True)
            if rc != 0:
                print(f"⛔ {item['finding_id']}: {msg}", file=sys.stderr)
                return 1
        print(f"manifest: {manifest}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Workflow v4 文本数据库")
    ap.add_argument("--db", type=Path, default=DEFAULT_DB)
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")

    p = sub.add_parser("init")
    p.add_argument("--force", action="store_true")

    p = sub.add_parser("append")
    p.add_argument("--table", required=True, choices=sorted(SCHEMAS))
    p.add_argument("--row", required=True)

    p = sub.add_parser("update")
    p.add_argument("--table", required=True, choices=sorted(SCHEMAS))
    p.add_argument("--where", required=True)
    p.add_argument("--set", required=True)

    p = sub.add_parser("query")
    p.add_argument("--sql", required=True)
    p.add_argument("--format", choices=["csv", "json"], default="csv")

    p = sub.add_parser("affected")
    p.add_argument("--doc")
    p.add_argument("--step")
    p.add_argument("--code-path")

    sub.add_parser("check")

    p = sub.add_parser("migrate")
    p.add_argument("--report", type=Path, default=DEFAULT_DB / "migration-report.md")
    p.add_argument("--events", action="store_true")
    p.add_argument("--todo", action="store_true")
    p.add_argument("--decisions", action="store_true")

    p = sub.add_parser("backlog-backfill")
    p.add_argument("--manifest", type=Path,
                   default=ROOT / "tmp" / "workflow-refactor" / "backlog-backfill-manifest.csv")
    p.add_argument("--apply", action="store_true")

    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if args.cmd == "init":
        return cmd_init(args.db, args.force)
    if args.cmd == "append":
        return cmd_append(args.db, args.table, args.row)
    if args.cmd == "update":
        return cmd_update(args.db, args.table, args.where, args.set)
    if args.cmd == "query":
        return cmd_query(args.db, args.sql, args.format)
    if args.cmd == "affected":
        return cmd_affected(args.db, args.doc, args.step, args.code_path)
    if args.cmd == "check":
        return cmd_check(args.db)
    if args.cmd == "migrate":
        any_flag = args.events or args.todo or args.decisions
        return cmd_migrate(args.db, args.report,
                           args.events or not any_flag,
                           bool(args.todo),   # 显式 --todo 在 cmd_migrate 内报错
                           args.decisions or not any_flag)
    if args.cmd == "backlog-backfill":
        return cmd_backlog_backfill(args.db, args.manifest, args.apply)
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
