# P0 修复迁移裁定（subagent independence）

> 关联方案：`tmp/HY4-P0-FINAL-PLAN.md`（两轮 bagging 定稿）。本文件是过程留痕，不是规则。

## 裁定 1：旧事件账 vs 新事件账

- `meta/review/events.csv`（361 行）标 legacy，只供 `review-units.py`（V3.12）读取。
- v4 唯一事件源：`meta/db/review_event.csv`（417 行，已加 `notes` 列）。
- `chapter-freeze-check.py:604` 默认值已切到新账；不迁移旧账内容。

## 裁定 2：D01（`01-stage-kernel/01-boot-shim-bootstrap`）——作者已裁

- 14 步的 `frozen` 是在**旧信任模型**下取得的：44 份报告由主对话同上下文写成，
  `REVIEWER-MODEL: hy4-flash-free` / `ISOLATION: fresh-context` 均为自填，账本无
  `dispatch-plan` / `dispatch-result` 事件。按新门 `report-provenance-check.py` 必红。
- **作者裁决（2026-11-26）：D01 继续当实验场，作者会重新派发任务；workflow 仍需修复与
  迭代，这 14 步可能存在不完善，不要求一次收敛，也不是出版候选。**
- 执行含义：
  1. 现有 14 行 doc_step 保持 `frozen`（旧模型快照），不静默改写；
  2. `legacy-frozen` 状态作为诚实标记保留在枚举中，供新流程重跑时区分旧快照；
  3. **不实现 `--legacy-ack` 豁免口**——不给旧产物开后门；
  4. 重跑的每一轮按新门（dispatch-plan/result + 信息量 + 探针 + me 预审）验收；
  5. 出版门 `--require-me-pass` 对 D01 保持关闭，直到它真正走完新流程。
- 作者已在旧版 218 行稿上给出 `AUTHOR-READ: VETO`；1760 行改写稿尚未 author-read。

## 裁定 2b：报告布局 / chapter-freeze-check

- `chapter-freeze-check.py` 的 `chapters/chN/<role>.md` + manifest 布局是 V3.13 装置，
  只在 `prompt/README.md:74` 被标为「旧工具保留自测」，**不在任何 v4 门/CI 路径上**。
- 放弃「v4 复用 chapter-freeze-check 做报告对账」的说法（DS 第二轮指出布局不兼容，
  成立）。v4 的出处门改为独立工具 `tools/report-provenance-check.py`，报告直接落
  `<out>/reports/<role>.md`。
- 仅把 `chapter-freeze-check.py:604` 的 `--events` 默认值切到 v4 账，避免它误读旧账；
  不改其报告布局。

## 裁定 3：`provisional-frozen` 状态 + 追认收紧——作者已裁

- 语义：语义步已完成机械门与 me-agent 预审，但作者尚未按 unit 追认。
  下游 step 的 `cmd_start` 要求上游 `status == "frozen"`，故 `provisional-frozen`
  天然阻断下游（无需额外门）。`me.md:17`「未追认判决无约束力」因此得到满足。
- **作者裁决（2026-11-26）：收紧——me 判 BLOCK/ESCALATE 必须有机械后果。**
  1. `ratify` 先读该 unit 各步最新 me verdict（`review_event.notes` 的 `verdict=`）；
     `PROCEED` 正常放行；缺 me 预审记录 → fail closed。
  2. `BLOCK`/`ESCALATE` → `ratify` 拒绝，除非作者显式
     `--override-block --reason <理由>`；override 写 `open` P0（`rule=me-override`）
     并在 doc_step notes 留 `me-override=<step>:<verdict>; reason=<理由>`。
  3. 最终决定权仍在作者（署名由 `author_sign_ok` 校验）；me 只拦、不替作者放行。
- 实施落点：`tools/workflow-run.py` 的 `_me_verdict()` / `cmd_ratify()` 与
  `workflow-run --self-test` 的三负例（BLOCK 拒 / override 缺 reason 拒 / override 留 P0）。
