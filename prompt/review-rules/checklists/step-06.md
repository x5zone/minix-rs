# Step 06 — Rust 代码+测试收敛

> Gate（complete 自动执行）：`cargo test -p <crate>`；`cargo clippy -p <crate>`；
> `bash tools/pattern-gate.sh`；`bash tools/check-clippy-ratchet.sh`；
> `python3 tools/code-excellence-check.py --freeze <code-freeze.json> --strict`；`freeze-code`。
> cargo 证据命令在 `os/` 下执行（`complete --replay` 自动切换工作目录）。
> 本表 8 条 CE 与 `design-review` 报告的 `MUST-ITEMS: 8/8` 一一对应。
> 完成时逐项填「结论：/证据：/位置：」；空项不得 PASS。证据填实际命令与输出摘要；
> `complete --replay` 会重跑以 python3/bash/cargo/rg/git/./ 开头的证据命令。

- [ ] S06-0 `code-freeze.json` 的 aggregate_sha 与 `design-review` 的 `CODE-SHA256` 一致 | 结论： | 证据： | 位置：
- [ ] CE-01 非 test 代码无 std/println，crate 根有 `#![no_std]` | 结论： | 证据： | 位置：
- [ ] CE-02 错误映射 Minix errno，不自造错误码 | 结论： | 证据： | 位置：
- [ ] CE-03 通用层接口无 CR3/PTE/MSR 等硬件名 | 结论： | 证据： | 位置：
- [ ] CE-04 内核无 Rc/RefCell；BKL 临界区无 sleep/schedule/IPC | 结论： | 证据： | 位置：
- [ ] CE-05 设计取舍可追溯到 decision 或 `[ARCH: ...]` | 结论： | 证据： | 位置：
- [ ] CE-06 抽象必要、深模块、无死代码/无提前扩展点 | 结论： | 证据： | 位置：
- [ ] CE-07 代码即文档：模块级 `//!`、`pub` 项 `///`、安全前提具体 | 结论： | 证据： | 位置：
- [ ] CE-08 测试真断言、同轮收敛、与 §5 声称一致；每条不变量有具名测试并写明该测试能抓住的变异，禁镜像断言与 mock-only 断言 | 结论： | 证据： | 位置：
- [ ] S06-9 `python3 tools/code-quality-ratchet.py --check --doc-id <本篇 doc_id> --source freeze --freeze <code-freeze.json>` 通过；`python3 tools/code-publication-check.py --gate <冻结文件集>` 通过（未完成归零） | 结论： | 证据： | 位置：
- [ ] S06-10 design-review 写「与上轮 delta」与「引用金样本一段」；金样本为本篇 2–3 个小而好的已达标文件，从 doc_id 派生，不用规模最大的文件 | 结论： | 证据： | 位置：
- [ ] S06-11 `## SUBTRACTION-TABLE`：新增 trait/newtype/间接层数量 = 表数据行数；单实现 + 单导入者的 trait 判内联；占位行 FAIL | 结论： | 证据： | 位置：
- [ ] S06-12 三对抗报告复核状态：aggregate_sha 与 step5 一致 → 沿用 step5 报告（账本可见沿用）；不一致（收敛期改了代码）→ 三角色重派并绑定新 sha | 结论： | 证据： | 位置：
