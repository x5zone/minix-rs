# 04-platform-discovery 轨迹（HY4 夜七，2026-11-29，全新重跑）

> 起点：全部 14 步 pending（前夜 reset）。本篇在派发前先跑全部严格门（test-claim / ch6-repro --strict / components），把文档缺陷一次性修完，避免判决窗口内改产物。

## 一、14 步逐行表

| 步 | status | 轮次 | 门（命令+输出摘要） | 派发（plan id + report） | me 判词 | diff 统计 |
|---|---|---|---|---|---|---|
| 1 | completed-waived | 2 | scope-check reranks=1 failures=0 | 非语义 + me-uniform | PROCEED | 补可核对锚点 |
| 2 | completed-waived | 1 | anchor-zero failures=0 WARN=1 | 非语义 + me-uniform | PROCEED | — |
| 3 | completed-waived | 1 | outline-contract PASS | 3视角 plan 9375195d | PROCEED | 9 SHOULD 处置 |
| 4 | completed-waived | 1 | 四门 rc=0（components 0 FAIL） | 六视角 plan 6a45c6de | PROCEED | 18 SHOULD 处置 |
| 5 | completed-waived | 1 | CE+clippy+test 4 passed | 三对抗 plan a572cfd3 | PROCEED | 真提交 acd0a5d1e |
| 6 | in-progress | 1 | CE strict/pattern-gate/clippy-ratchet | design-review 8/8 + 三对抗 plan 0ac36f7c | 待 me | 真提交 7c1449cee 等 |

## 二、每步循环历史

### 派发前 preflight（关键经验）
- `test-claim-check` 失败：Ch5 首表是 `文件|条数`，缺「机制/测试」列 → 加「机制→测试函数→断言」索引表
  （三条 minix-platform 宿主测试，关键词逐条对齐断言）。
- `ch6-repro-check --strict` 失败：两个 bash 围栏缺 EXPECT 标注 → 在围栏后加 `预期：…` 行。
- `doc-code-density-check --components` 6 FAIL：Ch1/Ch2 逐章出现「前置概念/本篇范围/最小示例/失败对照」，
  违反 R-18/R-29 → 改为「阅读前提/一个小例子/错因辨析/边界与跳读」，并把「本篇范围」提到文档头部。
- `doc-style-lint` SL-12=2：「射程」→「适用范围」。
- 结论：全部在 step4 派发前修完，避免 D03 那种「窗口内改正文 → 整批重派」。

### step5/6（真实代码变更）
- 真缺陷：`parse_clint` 用 `clint_base + 0x4000/0xBFF8` 裸加法；固件给的 reg 基址若接近 usize::MAX，
  release 构建会回绕成看似合理的 MMIO 地址。
- 修法：抽出纯函数 `clint_timer_addrs` 用 `checked_add`，新增 `DtParseError::ClintRegOverflow`，
  宿主可测的边界回归 `test_clint_timer_addrs_checked`。step6 再补全 `DtParseError` 变体覆盖表。
- 真提交（窗口内）：acd0a5d1e、7c1449cee、47b3face8、675d47712。4 device_tree tests pass、clippy rc=0。
- 三对抗均 SOUND/HARD=0 零发现；design-review MUST-ITEMS 8/8、CE-01..08 可 replay。

## 三、上游回退记录

（本篇 1–6 步无 R-7 回退。）

## 四、REPEATED-DEFECT

| 缺陷 | 出现在 | 表现 | 修复 |
|---|---|---|---|
| 严格门未前置 | D03 step10/12 | 判决窗口内改正文/缺 EXPECT → 整批重派 | 本篇派发前全跑 strict 门（已执行） |
| 报告注册后被改写 | D03 step12 r2 | 整批重派 | 派发时要求「写完不再改」 |
| cfg 门控覆盖缺口 | step5/6 | 宿主只跑 4 条，真 DTB 解析在 riscv64/aarch64 | 登记为 SHOULD，真机门覆盖 |

## 五、gaps

| 步 | gap | 严重度 | 处置 |
|---|---|---|---|
| 5/6 | 真 DTB 解析与 PLIC/CLINT/GIC 提取是 cfg 门控，宿主 0 覆盖 | P2 | 记为 SHOULD，真机门属后续篇 |

## 六、阶段 A 修复记录

（待本篇 14 步完成后做三方审查。）

## 七、真实代码变更

| 文件 | 变更性质 | 对应步 |
|---|---|---|
| os/libs/minix-platform/src/device_tree.rs | CLINT 地址 checked_add fail-closed + 错误变体全覆盖（4 提交） | 5/6 |
