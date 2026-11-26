# todo-ledger 已归档

`*.yaml` 已迁入 `rewrite-notes/meta/db/finding.csv`（115 行）：
`open`/`closed`/`rejected`/`defer-approved`/`historical` 按原状态映射，
延期项保留 decision / until / consequence。

原 YAML 保留为只读历史存档，不再更新。新流程的待办/发现/延期只经
`tools/workflow-ledger.py` 写 `meta/db/finding.csv`；不要直接改本目录的 YAML。
