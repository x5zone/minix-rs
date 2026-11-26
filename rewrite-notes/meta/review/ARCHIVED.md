# meta/review 已归档

`events.csv` 与 `state/` 已迁入 `rewrite-notes/meta/db/`：

- `events.csv` → `rewrite-notes/meta/db/review_event.csv`（360 行数据）
- 单元状态 → `doc_step` / `code_file` / `doc_code_ref` / `finding` / `decision`

原文件保留为只读历史存档，不再更新。新流程只经 `tools/workflow-ledger.py` 读写
`meta/db/*.csv`；不要直接改本目录的文件。
