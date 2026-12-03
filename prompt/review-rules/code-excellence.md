# code-excellence — 设计卓越 L1（step 6 专用）

> **强制默认**：本文件未标 MUST 的条目为 SHOULD。MUST 条目见 `must-items.tsv` 的
> `item_id` 与 `<!-- must: ... -->` 标记；只有 MUST 失败与 P0 计入 `HARD-REJECTIONS`。
> 本包只在第 6 步（代码 + 测试收敛）注入，由 `design-review` 报告逐条判；
> 不新增用户命令，不改 `code-review.md` 的正文。

## 8 条 Approval Bar

每条判据给出 `verdict: PASS|FAIL` + 证据（命令输出或 `[symbol](path)`）。只写「不够优雅」
无效；FAIL 必须给一句修法或具体反例。

| id | 判据 | 机械 / AI | 证据形态 |
|---|---|---|---|
| CE-01 <!-- must: CE-01 --> | **no_std 边界**：非 test 代码不出现 `std::`/`println!`/未走 alloc 的 `String`/`Vec`；crate 根有 `#![no_std]`（含 `#![cfg_attr(not(test), no_std)]` 这类合法写法）；`#[cfg(test)]`/mock 例外显式。`build.rs` 是宿主构建脚本（跑在 std 上，`println!` 是它与 cargo 的通信方式），不在 CE-01 的目标代码范围。 | 机械 + AI | `code-excellence-check.py --only CE-01` + `#![no_std]` grep + 例外清单 |
| CE-02 <!-- must: CE-02 --> | **错误映射 Minix errno**：对外错误/错误码只用 `minix3/include/errno.h` 的集合；不自造错误码；新增映射有 C 源锚点。 | 机械 + AI | 表 `Error \| errno \| C anchor` + rg |
| CE-03 <!-- must: CE-03 --> | **通用层无硬件机制**：非 `os/arch/**`、非启动契约的接口不出现 `CR3/CR4/TSS/PTE/MSR/GIC/CSR/EFER/IDT/IOAPIC` 等硬件名或编码；arch trait 自身与启动契约豁免。 | 机械 + AI 边界 | rg 命中 + 允许目录 diff + 边界说明 |
| CE-04 <!-- must: CE-04 --> | **执行模型**：内核无 `Rc`/`RefCell` 跨 CPU；BKL 临界区无 `sleep/schedule/IPC`；用户态单线程假设不推广为全系统规则；共享数据用 `Arc/Mutex/Atomic`。 | 机械（Rc/RefCell）+ AI（BKL） | `rg 'Rc<|RefCell<' os/kernel` + BKL 区间表 |
| CE-05 <!-- must: CE-05 --> | **设计决策可追溯**：每个非平凡设计选择/与 C 的偏离，有「保留 / 重设计 / `[ARCH]` 改进」三档之一 + C 源锚点 + 理由 + 备选与否决理由（或说明只有一个可行方案）；并写「与上轮 delta」——本轮改变了什么、为什么更好，而不只是 PASS/FAIL 状态。 | AI/report | 表 `[symbol](path) \| C anchor \| 三档 \| reason \| alternative \| verdict \| delta` |
| CE-06 <!-- must: CE-06 --> | **抽象必要性/深模块/死代码**：新增 `pub` trait 有 ≥2 个行为不同的实现或测试替身 + 真实调用点；单实现 + 单导入者的 trait 判内联；新增 newtype/状态类型封住可命名非法态；新增间接层/配置证明减少总复杂度；无过渡实现/注释掉的代码/无主 TODO；新增抽象记教学概念账。`## SUBTRACTION-TABLE` 数据行数 = 新增抽象数，占位行 FAIL。 | AI/report + 机械计数 | 表 `新增项 \| 实现/调用点 \| 封住的非法态/消除的重复 \| 教学概念账 \| verdict` + `SUBTRACTION-TABLE` |
| CE-07 <!-- must: CE-07 --> | **代码即文档 + 五元组契约**：模块级 `//!` 首句说清「替读者解决什么问题」，不是机制清单；新增 `pub` 项/机制带 `@semantic` / `@c-anchor` / `@owner` / `@failure` / `@test` 五标签（errno 映射与 C 锚点可解析）；`unsafe` 的 SAFETY 须写「不变量由谁建立」，禁用「caller ensures / pointer is valid」空话；注释解释「为什么」。 | 机械（标签/空话）+ AI（质量） | 五标签覆盖 + 3 条 `path:line` + 金样本引用一段 |
| CE-08 <!-- must: CE-08 --> | **测试真断言与同期收敛**：第 5/6 步同轮收敛；每条不变量/错误路径有具名测试；测试真断言且期望值由被测代码之外的推导得出；写明「哪个生产改动会让它红」（变异），禁镜像断言与 mock-only 断言；`TEST-DELTA: +N` 计入正向代理量；测试名与后续 §5 可对账。 | 机械（cargo test + delta 行）+ AI（变异/镜像） | `cargo test` + 表 `test \| mechanism \| assertion \| mutation \| verdict` |

## 报告

`design-review` 报告在 `## Findings` 下写 8 行 CE 判定（形态见 `prompt/briefs/design-review.md`）：
`- CE-01: PASS — evidence: <可复核的命令输出或 [symbol](path)>`；八行缺一、evidence 为空、
或写 FAIL 却没有对应的 [P0]/[P1] finding：整份报告作废（`tools/wf/must.py` 的 `ce_gaps`）。
CE-05/06/08 的语义判断由 `design-review` 做；机械层（CE-01/03/04）由
`tools/code-excellence-check.py --freeze <代码集清单> --only CE-01,CE-03,CE-04` 做
（清单由 `tools/wf` 的 `code` 单元从本篇设计声明的代码集派生）。旧输出头
`MUST-ITEMS` / `DESIGN-VERDICT` / `HARD-REJECTIONS` 在 tools/wf 下没有对应字段，不要写。
`--strict` 参数只为兼容旧调用保留，当前无效果。

## 来源

- CE-01 ← 旧 `review-code-checklist.md` §12；
- CE-02 ← 旧 §3/§14 + `AGENTS.md` 硬约束；
- CE-03 ← 旧 §2 + `review-code-excellence.md` §16.7 + 第一原则；
- CE-04 ← 旧 §4.2 + L0 第 3 条；
- CE-05 ← 旧 §1.5/§14 + 旧 §16.5 design-first + 旧命令的「多方案对比」；
- CE-06 ← 旧 §16.6 非法态封堵 + §17 表达力 + §19.5.1 教学概念账 + 旧命令的「死代码消除」；
- CE-07 ← 旧 §19 + §9；
- CE-08 ← 旧 §20/§21 + `test-audit.md`。
