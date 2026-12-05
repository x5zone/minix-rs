# v4 重构输入材料（归档）

> 归档于 2026-12-05。这四份文件是 2026-11-25 那次 workflow 重构的输入与台账。
> **它们描述的架构已被 12-01 起的 `tools/wf` 完全取代**，日常不再引用；
> 归档是为了保住 `rewrite-notes/meta/deputy-log.md` 与
> `rewrite-notes/meta/coordination/review-eval/DECISIONS.md` 里
> 「当时依据了哪份文件」的引用链。

## 文件与本目录的判定

| 文件 | 原用途 | 归档理由 |
|---|---|---|
| `WORKFLOW-REFACTOR-PENDING.md` | 六项待定事项的案件卷 | 六项已由 `WORKFLOW-REFACTOR-PLAN.md` §2.11 全部裁决；同文件 §2.8.1 明写「已被 2.11 取代，仅存历史」 |
| `WORKFLOW-REFACTOR-REVIEWS.md` | 三份第三方 AI 评论（HY4 / DeepSeek / GPT） | 作为 §2.11 裁决的输入已用完，结论已固化进 `DECISIONS.md`（D-125～D-130） |
| `WORKFLOW-REFACTOR-KICKOFF.md` | 重构启动的任务说明（给新会话的开场指令） | 它要求的事已完成（`tools/wf` 已建、14 步已定义、D01 在跑） |
| `WORKFLOW-REFACTOR-EXECUTION.md` | 11-25 重构收口期的执行台账 | 记录的是旧架构（`workflow-run.py` / publish-gate / ledger 校验），与现行 `tools/wf` 无关 |

## 仍然留在 `prompt/` 的两份

- **`WORKFLOW-REFACTOR-DIALOGUE.md`**：作者 2026-11-25 的原始对话（62 条逐字）。
  **最高真值源，作者要求不动。**
- **`WORKFLOW-REFACTOR-PLAN.md`**：原分两部分；第二部分（调研与实施计划，约 1100 行）
  已删除（架构被 `tools/wf` 取代），**只保留第一部分：作者需求 R-1..R-32（已冻结，仍是真值）**。

## 逐项判定依据

见 `tmp/workflow-wf/d01-review/refactor_files_audit.md`（会话取证，不入库）。
