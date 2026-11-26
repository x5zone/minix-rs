# meta/review/events.csv — legacy 事件账（只读）

- 状态：**legacy**，`tools/review-units.py`（V3.12 封闭枚举 `EVENT_TYPES`/`EVENT_STATUS`）的
  唯一输入，保留不删。
- 行数：361（`rewrite-notes/meta/review/events.csv`）。
- v4 唯一事件源已切换为 `rewrite-notes/meta/db/review_event.csv`：
  `tools/chapter-freeze-check.py` 的 `--events` 默认值、`tools/workflow-run.py`、
  `tools/doc-publication-check.py` 均读后者。
- 两套账表头相同但语义不同：旧账含 `step-*` / `author-read` 等 V3.12 类型与
  `planned/completed-pass` 以外的状态；新账另有 `dispatch-plan/dispatch-result/me-agent`
  类型。两者**隔离**，互不迁移、互不校验。
- 不要再向本文件写入任何 v4 事件；新事件一律写 `meta/db/review_event.csv`。
