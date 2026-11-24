# y11 — D-122 受控重写后的收敛判定：NOT CONVERGING

日期：2026-11-25
文档：`rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md`
最终正文 sha256：`5fc84ca33d8a1c6930778aea87fff8d2ca22567e65da16440d69ed489889a80d`

## 这一轮做了什么

1. 按 D-122 的唯一一次受控 rewrite-exception 重写并修复 D01；正文从 1986 行增至 2008 行。
2. 对当前正文重新切出六章切片，逐章做 63 个单元的独立复审（T1 章级 + T2 节级）。最终六份复审报告全部 PASS，63/63 单元冻结。
3. 记录 full 轮 R4（覆盖全部 63 个 `UNIT`），并用一次受控复位把旧的确认轮、旧 R4 trajectory 与旧 T3 作废；新的 R4 trajectory 复核 PASS。
4. 重写六章摘要，机械锚点门全部 PASS；Ch3、Ch6 摘要经独立 verifier 判 `DEFICIENT` 后返修，复验为 `FAITHFUL`。
5. 修复 `review-units.py` 的一个阻断性工具缺口：确认轮完成后，`full-round --rewrite-exception` 原本无法复位账户，D-122 的“一轮 full + 确认轮”实际不可执行。修复后补了自测，并把语义写进 `review-units.md`。

## 已经成立的部分

- 63/63 单元有独立 PASS 证据；`review-units.py audit` 全部 `open=0`。
- `full_rounds=4`、`trajectory_reviews=4`、`units_review_lt2=63`、`units_post_freeze_0=63`。
- Ch1、Ch2、Ch4、Ch5、Ch6 的 `beginner-me`、`g18`、`instructional`、`reference` 四类章级报告均 `HARD-REJECTIONS: 0`。
- 章级六视角的已产出报告全部绑定当前切片 sha；旧章报告已移入 `superseded/pre-r4/`。

## 阻断项：Ch3 的章级冷读

`v312/chapters/ch3/beginner-me.md`：

- `HARD-REJECTIONS: 3`
- `VERDICT: NOT-READABLE`

三条硬拒收：

1. **入口计数过载**：§3.0 第 7、15 行连续抛出多条腿/链/形态的计数，读者在进入 §3.1 之前已经失去主语；换算表要到 §3.6 才出现。
2. **核心类型先使用、后定义**：`BootHandoffV1`、wire、arena、`BootReport<'_>`、`BootStorage`、`land_and_store` 都在定义之前承担论证；wire/arena 到第 94/221 行才解释，`BootStorage` 到第 597 行术语表才解释。
3. **主线被台账埋住**：字段退场史、GET_KINFO 布局、`param_buf` 十条分歧、wire 偏移表、四份依赖清单连续占据主线；失败对照没有重述主线，最小示例只有一句 `cargo test -p minix-boot --lib`，不能展示一次交接的发送到接收形状。

章级 6/6 的单一定义是六份报告同时 `VERDICT ∈ {PASS, READABLE, READY}` 且 `HARD-REJECTIONS: 0`。这一票已经使 Ch3 不可能 6/6；其余角色的 READABLE 不能抵消。

## 为什么不在本轮继续修

- D-122 的授权范围是“Ch1/Ch2/Ch5/Ch6 结构与 R7/R8”，没有授权重写 Ch3 的章首结构、类型定义顺序与示例。上述三条 HARD 的修复正是 Ch3 的结构重写。
- D-122 明确只批准一次 exception；full 轮 R4 已记录，确认轮尚未开始。再开一次结构重写就是第二次 exception，规则不允许。
- 跨 edition 的 3 个修改轮已经用满；继续局部打补丁会回到“每轮修一点、永不收敛”的循环，而不是提高质量。

## 当前状态

- 单元账户：`frozen=63/63`，`t3=FAIL`（未过章级门，符合预期）。
- `CHAPTER-FREEZE.md`：没有更新为当前正文的冻结凭证；旧文件仍是 `REPAIR-STALE`。
- 章级事件：没有当前正文的 `chapter-review`、`summary-faithful`、`chapter-freeze`。
- 确认轮：没有开始；没有 `confirmation` 事件；没有 `gate --pass`。
- 全局 `event verify` 仍会报 16 条 2026-11-24 的旧 `chapter-freeze` 行 `report_sha` 重复/不符；这些旧行本来应由新的 doc-level `chapter-freeze` 事件取代，但本轮没有写新的冻结事件，所以没有掩盖它们。R4 的 63 个单元事件全部新鲜。

## 建议的下一步（需要作者裁决）

1. **授权一次只针对 Ch3 的结构重写**：只改 Ch3 的章首入口、类型定义顺序、主线与示例；不动 Ch1/Ch2/Ch4/Ch5/Ch6 的已冻结正文。重写后按 D-122 的同一模式只跑一轮 full + 确认轮。
2. **或接受 `NOT CONVERGING`**：D01 停在当前状态，D02 继续 `BLOCKED`，不进入确认轮，不宣告 `CONVERGED`。

在上述裁决之前，不修改 `minix3/`、02/03 stage，不新增 defer，不把本报告的阻断项记入 `STOPPED-LIST`。

## 提交

- `a09a84a75`：D-122 重写与 63 单元修复。
- `6297bb898`：R4 全 63 单元证据、冻结与轨迹。
- `a352b0dd1`：章级六视角与 `NOT CONVERGING` 判决。
