# D01 未收敛报告（R4 / D-122 受控重写后）

DOC: 01-boot-shim-bootstrap.md
DOC-SHA256: 5fc84ca33d8a1c6930778aea87fff8d2ca22567e65da16440d69ed489889a80d
STATUS: NOT CONVERGING
DATE: 2026-11-25
DECISION: D-122 已用尽；不开启第二次 exception

## 结论

D01 在 D-122 批准的唯一一次受控重写后仍未达到章级 6/6，不能进入确认轮，也不能宣告 `CONVERGED`。按 V3.8 的轮次硬上限与 D-122 的“只有一次 exception”条款，本轮回填 `NOT CONVERGING`，不把未修项塞进 STOPPED-LIST，也不以任何形式把状态字改成通过。

## 已经成立的部分

- 63/63 单元完成独立全量复审并冻结；逐单元证据在 `v312/r4/unit-evidence/`，审计报告在 `v312/r4/unit-audit/`。
- 整篇 full 轮 R4 已记录，证据 `v312/r4/full-r4.md` 覆盖全部 63 个 `UNIT`。
- R4 轨迹复核 `v312/r4/trajectory-r4.md` 判 `PASS`，确认 63 个单元冻结、逐单元证据只点名一个单元、事件新鲜、台账 open=0。
- 六章摘要已按当前切片重写并通过锚点门；Ch3、Ch6 的摘要返修后由独立 verifier 判 `VERDICT: FAITHFUL`。
- Ch1、Ch2、Ch4、Ch5、Ch6 的 `beginner-me`、`g18`、`instructional`、`reference` 四类报告均无 HARD 拒收。

## 阻断项：Ch3 的初学者冷读为 `NOT-READABLE`

报告：`v312/chapters/ch3/beginner-me.md`
头部：`HARD-REJECTIONS: 3`、`VERDICT: NOT-READABLE`。

三条硬拒收都指向章级教学结构，而不是单句措辞：

1. **入口计数过载**。§3.0 第 7 行与第 15 行连续抛出“三条 v1 腿”“两个直核腿”“五条生产腿”“三组”“六条链”“四条有门链的腿”“三种交接形态”，并让读者到 §3.6 才能换算；读者在第 15 行已经失去“腿”与“链”的主语。
2. **核心类型先使用、后定义**。`BootHandoffV1`、wire、arena 在第 32 行出现，wire 到第 94 行、arena 到第 221 行才定义；`BootReport<'_>` 与 `BootStorage` 在第 76、123 行承担论证，本章直到第 597 行术语表才解释；`land_and_store` 在第 123 行直接使用且本章无定义。
3. **主线被台账与版本史埋住**。字段退场史（第 85、95、146–172 行）、GET_KINFO 布局（第 179 行）、`param_buf` 十条分歧（第 200–213 行）、wire 偏移表（第 225–263 行）、四份依赖清单（第 439–446 行）连续占据主线；第 573 行的失败对照没有重述主线，第 579 行的最小示例只有一句 `cargo test -p minix-boot --lib`，无法展示一次交接的发送到接收形状。

只要这 3 条 HARD 存在，Ch3 就不可能达到 6/6；章级 6/6 的定义是六份报告同时满足 `VERDICT ∈ {PASS, READABLE, READY}` 且 `HARD-REJECTIONS: 0`。因此其余角色的 READABLE 票不能抵消这一票。

## 为什么不在本轮继续修

- D-122 的授权范围写明用于“Ch1/Ch2/Ch5/Ch6 结构与 R7/R8”，没有授权重写 Ch3 的入口与类型定义顺序。上面三条 HARD 若要修复，需要改 Ch3 的章首结构、类型定义位置与示例，属于新的结构重写，超出 D-122。
- D-122 明确“只批准一次”，并规定“重写后只跑一轮 full + 确认轮”。full 轮 R4 已经记录，确认轮尚未开始；此时再用一次结构重写就是第二次 exception，规则不允许。
- 3 个修改轮的跨 edition 累计已经用满；继续打补丁会把 D01 拉回“每轮修一点、永远不收敛”的旧循环。本轮的价值在于把问题收敛成一个可复核的章级阻断，而不是继续制造局部通过。

## 未完成的状态

- `CHAPTER-FREEZE.md` 没有更新为当前正文的冻结凭证；旧的 `REPAIR-STALE` 文件只作历史证据。
- 没有 `chapter-review`、`summary-faithful`、`chapter-freeze` 事件覆盖当前正文。
- 没有开始确认轮；没有 `confirmation` 事件；没有 `gate --pass`。
- `review-units.py stats` 的当前读数是 `frozen=63/63`、`full_rounds=4`、`trajectory_reviews=4`、`t3=FAIL`；这是“单元审完、章级未过”的诚实状态，不是收敛。

## 建议的下一步（需要作者裁决）

1. **重新授权一次 Ch3 结构重写**：只改 Ch3 的章首入口、类型定义顺序与示例，不改 Ch1/Ch2/Ch4/Ch5/Ch6 的已冻结正文；重写后按 D-122 的同一模式只跑一轮 full + 确认轮。
2. **或接受 `NOT CONVERGING`**：把 D01 停在当前状态，D02 继续 `BLOCKED`，不进入确认轮，也不宣告 `CONVERGED`。

在上述裁决之前，不修改 `minix3/`、02/03 stage，不新增 defer，不把本报告的阻断项记入 `STOPPED-LIST`。

## 证据路径

- 单元审计：`rewrite-notes/meta/coordination/review-eval/runs/01-stage-kernel/01-boot-shim-bootstrap/v312/r4/unit-audit/`
- 逐单元证据：`.../v312/r4/unit-evidence/`
- full 轮：`.../v312/r4/full-r4.md`
- 轨迹：`.../v312/r4/trajectory-r4.md`
- 章级六视角：`.../v312/chapters/ch1` … `ch6`
- 摘要与验证：`.../v312/r4/summaries/`
- 当前状态：`rewrite-notes/meta/review/state/01-stage-kernel/01-boot-shim-bootstrap.yaml`
- 事件账本：`rewrite-notes/meta/review/events.csv`
