# P0 修复迁移裁定（subagent independence）

> 关联方案：`tmp/HY4-P0-FINAL-PLAN.md`（两轮 bagging 定稿）。本文件是过程留痕，不是规则。

## 裁定 1：旧事件账 vs 新事件账

- `meta/review/events.csv`（361 行）标 legacy，只供 `review-units.py`（V3.12）读取。
- v4 唯一事件源：`meta/db/review_event.csv`（417 行，已加 `notes` 列）。
- `chapter-freeze-check.py:604` 默认值已切到新账；不迁移旧账内容。

## 裁定 2：D01（`01-stage-kernel/01-boot-shim-bootstrap`）

- 14 步的 `frozen` 是在**旧信任模型**下取得的：44 份报告由主对话同上下文写成，
  `REVIEWER-MODEL: hy4-flash-free` / `ISOLATION: fresh-context` 均为自填，账本无
  `dispatch-plan` / `dispatch-result` 事件。按新门 `report-provenance-check.py` 必红。
- 裁定：D01 标 **`legacy-frozen`**（新增 doc_step 状态，已在
  `workflow-ledger.py` `STATUS_DOC_STEP` 登记）。语义：保留已产出正文，但**不得视为
  通过新独立性门**；任何 re-open / 出版都要求：
  1. 重新生成 `dispatch-plan`，由真 subagent 派发并登记 `dispatch-result`；或
  2. 作者在 `author-read` 时显式 `--legacy-ack` 并留 VETO/P0 记录（人工兜底）。
- 本裁定不自动改写 D01 现有 14 行 doc_step（避免破坏已冻结产物）；
  标记通过本文件 + 后续 re-open/出版时的门强制生效，不靠静默放行。
- 作者已在旧版 218 行稿上给出 `AUTHOR-READ: VETO`；1760 行改写稿尚未 author-read。

## 裁定 2b：报告布局 / chapter-freeze-check

- `chapter-freeze-check.py` 的 `chapters/chN/<role>.md` + manifest 布局是 V3.13 装置，
  只在 `prompt/README.md:74` 被标为「旧工具保留自测」，**不在任何 v4 门/CI 路径上**。
- 放弃「v4 复用 chapter-freeze-check 做报告对账」的说法（DS 第二轮指出布局不兼容，
  成立）。v4 的出处门改为独立工具 `tools/report-provenance-check.py`，报告直接落
  `<out>/reports/<role>.md`。
- 仅把 `chapter-freeze-check.py:604` 的 `--events` 默认值切到 v4 账，避免它误读旧账；
  不改其报告布局。

## 裁定 3：`provisional-frozen` 状态

- 语义：语义步已完成机械门与 me-agent `PREJUDGE: PROCEED`，但作者尚未按 unit 追认。
  下游 step 的 `cmd_start` 要求上游 `status == "frozen"`，故 `provisional-frozen`
  天然阻断下游（无需额外门）。
- 作者 `ratify --unit <unit>` 后转为 `frozen`；`me.md:17`「未追认判决无约束力」
  因此得到满足：未追认的 me 判决只作预审记录，不作冻结依据。
