# 03-kmain-cstart 轨迹（HY4 夜七，2026-11-29，全新重跑）

> 起点：全部 14 步 pending（前夜 reset）。所有 subagent 输出逐条处置；reuse 已删除，代码步为真提交。

## 一、14 步逐行表

| 步 | status | 轮次 | 门（命令+输出摘要） | 派发（plan id + report） | me 判词 | diff 统计 |
|---|---|---|---|---|---|---|
| 1 | completed-waived | 1 | scope-check reranks=1 failures=0 | 非语义 + me-uniform | PROCEED | — |
| 2 | completed-waived | 1 | anchor-zero 4节/锚点2/失败0/WARN0 | 非语义 + me-uniform | PROCEED | — |
| 3 | completed-waived | 1 | outline-contract PASS | 3视角 plan 5be8db4b | PROCEED | 9 SHOULD 处置 |
| 4 | completed-waived | 1 | 四门 rc=0 | 六视角 plan 8c87b593 | PROCEED | 18 SHOULD 处置 |
| 5 | completed-waived | 1 | CE+clippy+ratchet PASS | 三对抗 plan dde1e245 | PROCEED | 真提交 4130e0f0c（alloc fail-closed） |
| 6 | completed-waived | 1 | CE strict/pattern-gate/clippy-ratchet PASS | design-review 8/8 + 三对抗 plan 5751ed0e | PROCEED | 真提交 41e6b76e4（cursor unchanged） |
| 7 | completed-waived | 1 | outline-contract PASS | 3视角 plan cf8c2eb7 | PROCEED | 9 SHOULD 处置 |
| 8 | completed-waived | 1 | 四门 rc=0 | 六视角 plan 4b3c8a41 | PROCEED | 18 SHOULD 处置 |
| 9 | completed-waived | 1 | outline-contract PASS | 3视角 plan e00d45de | PROCEED | 9 SHOULD 处置 |
| 10 | completed-waived | 2 | test-claim claims=7 failures=0 + 四门 rc=0 | 七视角 plan 8b05f807 | PROCEED | r1 因改正文作废 |
| 11 | completed-waived | 1 | outline-contract PASS | 3视角 plan 186d3d16 | PROCEED | 9 SHOULD 处置 |
| 12 | completed-waived | 3 | ch6-repro --strict commands=2 failures=0 | 六视角 plan 31b864ea | PROCEED | r1 缺 EXPECT / r2 报告被改写 |
| 13 | completed-waived | 1 | doc-code-map/anchor-resolve/notes-link rc=0 | mapping-auditor plan cc1f23d5 | PROCEED | 8 跨篇指针+26C+23Rust 全解析 |
| 14 | completed-waived | 1 | final-view PASS | 六视角 SEAM-ONLY plan 5c69d67b | PROCEED | 接缝 |

## 二、每步循环历史

### step5/6（真实代码变更）
- 真缺陷：`BootAlloc::alloc()` 从 atomics 重建 `BumpRegion` 后直接调 `alloc_pages` +
  unsafe 零填，未做 `init/resume/region` 都做的 `is_consistent()` 检查；跨镜像游标被破坏
  （next > end）时可在越界地址上零填。
- 修法：alloc 入口 fail-closed 返回 `PageTableError::AllocationFailed`；新增回归测试
  `test_alloc_fails_closed_on_corrupted_cursor`；step6 再补 cursor-unchanged 断言。
- 真提交（窗口内）：4130e0f0c、41e6b76e4。验证：11 boot_alloc tests pass；clippy rc=0；
  变异审计（删守卫）红 / 还原绿。
- 三对抗均 SOUND/HARD=0 零发现；design-review MUST-ITEMS 8/8、CE-01..08 可 replay。

### step10（2 轮）
- r1：补 Ch5「机制→测试函数→断言」索引表使 test-claim-check 通过；reference 发现
  §5.1 把系统调用/IPC 向量号写反（正文 33/32，C 真值 `interrupt.h:28-31` 为 32/33）。
  按真值序修正文 → 文档 sha 变化 → r1 七份报告全部作废（判决窗口内改产物）。
- r2：新 sha `ac9d0463...` 重派七视角，全部 READABLE/HARD=0，21 SHOULD 逐条处置。
- 教训（REPEATED-DEFECT）：判决窗口内不得改被审产物；要改先改完再审。

## 三、上游回退记录

（本篇 1–10 步无 R-7 回退；step8 instructional 发现大纲 §3.6 锚点 `boot_validate_and_prepare`
为陈旧符号名，但正文 §3.6 已落地 cstart A/B 拆分的同一主题，判 SHOULD 而非 R-7。）

## 四、REPEATED-DEFECT

| 缺陷 | 出现在 | 表现 | 阶段 A 是否修复 |
|---|---|---|---|
| 判决窗口内改被审产物 | step10 r1 | 七份报告作废重派 | 操作纪律：改完再审（已写入本节） |
| checklist Gate 命令不全 | step6/10 complete | 缺 pattern-gate/check-clippy-ratchet/doc-citation | 操作纪律：按 REQUIRED_EVIDENCE 全填 |
| ch5-test-claims 探针名错 | step10 | 用「断言边界」被拒，须「失效主张」 | brief 模板需固化字段（PENDING） |
| test-claim-check 扫 tmp 克隆 | step10 | find_fn 命中过期副本误报无断言 | **已修**（排除相对 tmp/） |
| test-claim-check 花括号计数含字符串 | step10 | 断言消息里的 `{` 使函数体被截断 | **已修**（跳过字符串/注释） |

## 五、gaps

| 步 | gap | 严重度 | 处置 |
|---|---|---|---|
| 5 | 跨镜像坏游标只在 fail-closed 后返回错误，无恢复路径 | P2 | 记为 SHOULD，硬件真值未要求恢复 |
| 10 | §5.1 `266/0`、`355` 计数当前工具链无法复算（rustc 1.94 缺 offset_of） | P2 | 记为 SHOULD，历史读数 + 口径说明 |

## 六、阶段 A 修复记录

### 第 1 轮（三方审查，只读写本轨迹 + workflow-run.py 门）
- 缺陷猎手 P1：判决窗口内改被审产物（step10 7 派发作废）；strict/REQUIRED_EVIDENCE
  漏填（step6/10 complete 返工）；ch5-test-claims 探针名错（用「断言边界」而非「失效主张」）；
  报告注册后被改写（step12 r2 触发整批重派）；test-claim-check tmp/花括号两处已修。
- 成本审计：约 20 次浪费派发；最高杠杆是「产物不可变登记」（同一修复覆盖改正文与改报告）。
- 一致性审查 P1：`DONE_STATUSES` 含 `frozen`，`completed-waived` 并非门的 14 步完成不变量；
  `ratify --delegated` 无需作者证据；证据门只 token+exit 可被 `--help` 欺骗（属既有 wf 域，
  本夜未改，PENDING）。步 6 允许 carried 三对抗报告，轨迹未区分真派发与沿用（fail-closed）。
- **本夜已落机械修复**（前序）：`test-claim-check.py` 排除 tmp 克隆 + 字符串感知花括号
  （D03 §七）；`workflow-run.py` 的 invalidate 纳入 provisional-frozen、SOUND+HARD>0 拒绝
  （D02 §六）。其余 PENDING 项需作者/wf owner 裁决，不在此夜改门语义。

## 七、真实代码变更

| 文件 | 变更性质 | 对应步 |
|---|---|---|
| os/kernel/src/boot_alloc.rs | alloc fail-closed + cursor-unchanged 回归测试（2 提交） | 5/6 |
| tools/test-claim-check.py | 排除 tmp 克隆、字符串感知花括号匹配（1 提交） | 10 |
| rewrite-notes/01-stage-kernel/03-kmain-cstart.md | Ch5 索引表 + 向量号事实更正（2 处） | 10 |
