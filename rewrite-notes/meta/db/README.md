# meta/db — 文本数据库

CSV 是唯一真相源（可 git diff、可人工审阅）；DuckDB 是读写接口，不落 `.duckdb` 文件。
读写都经 `tools/workflow-ledger.py`：读全量 → union 新行 → `COPY ... TO` 整体写出。
不要手写 CSV。

## 七张表

| 表 | 一行代表 | 关键字段 |
|---|---|---|
| `doc_step` | 一篇文档的某一步 | `doc_id`、`step`、`status`、`frozen_at`、`sha`、`assertion_set_sha`、`expected_new_info`、`new_info_hit` |
| `code_file` | 一个 Rust 文件 | `path`、`sha`、`frozen_at`、`test_frozen_at`、`doc_id`、`step` |
| `doc_code_ref` | 文档步骤引用代码（外键） | `doc_id`、`step`、`code_path`、`symbol`、`relation` |
| `review_event` | 一次审查 | 沿用 `events.csv` 的 14 列 |
| `finding` | 一条发现/待办/延期 | `finding_id`、`doc_id`、`step`、`severity`、`status`、`decision_id`、`defer_until`、`defer_consequence` |
| `step_dep` | 步骤依赖（上游 → 下游） | `doc_id`、`upstream_step`、`downstream_step` |
| `decision` | 一条裁决 | `decision_id`、`date`、`scope`、`ruling`、`evidence`、`source`、`status`、`superseded_by` |

## 失效传播

- 代码文件变更：`SELECT DISTINCT doc_id, step FROM doc_code_ref WHERE code_path = ?`，
  只作废这些步骤。
- 文档步骤变更：按 `step_dep` 递归展开下游，只作废受影响步骤。
- 纯文字润色：`assertion_set_sha` 不变则不失效。
- 上游发现明显错误/主线遗漏：按 R-7 的唯一出口定向回改。

## 状态

- `doc_step.status`：`pending` / `in-progress` / `frozen` / `stale` / `blocked`。
- `finding.status`：`open` / `closed` / `rejected` / `deferred-approved` /
  `deferred-unapproved` / `historical`。`deferred-unapproved` 不得使步骤 frozen。
