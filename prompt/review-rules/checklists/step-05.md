# Step 05 — Rust 代码撰写

> Gate（complete 自动执行）：`cargo test -p <crate>`；`cargo clippy -p <crate>`。
> cargo 证据命令在 `os/` 下执行（`complete --replay` 自动切换工作目录）。
> 完成时逐项填「结论：/证据：/位置：」；空项不得 PASS。证据填实际命令与输出摘要；
> `complete --replay` 会重跑以 python3/bash/cargo/rg/git/./ 开头的证据命令。

- [ ] S05-1 对照 C 语义，保留/重设计/`[ARCH]` 三档已注明 | 结论： | 证据： | 位置：
- [ ] S05-2 通用层接口只表达 OS 语义，硬件机制留在架构层 | 结论： | 证据： | 位置：
- [ ] S05-3 错误映射 Minix errno，内核无 Rc/RefCell | 结论： | 证据： | 位置：
- [ ] S05-4 测试与实现同轮，不是事后补丁 | 结论： | 证据： | 位置：
- [ ] S05-5 新增 pub 项/机制带五元组契约（`@semantic` / `@c-anchor` / `@owner` / `@failure` / `@test`）；不可失败点写明理由；无 unsafe 洁癖但 SAFETY 须指出不变量由谁建立 | 结论： | 证据： | 位置：
- [ ] S05-6 正向质量棘轮 `python3 tools/code-quality-ratchet.py --check --doc-id <本篇 doc_id>` 通过：成本计数器只降、能力计数器只升；文件集由 doc_id 动态派生，不得写死篇名 | 结论： | 证据： | 位置：
- [ ] S05-7 冻结前提交（commit 先于冻结：冻结是已提交状态的指纹，脏树守卫会拒绝）；本步冻结 `freeze-code --step 5`（**本步每个代码文件必须在 start 之后有真实提交**——reuse 已删除，无豁免）；三对抗报告（code-correctness/test-audit/design-subtraction）真派发齐备且绑定本步 aggregate_sha，报告的每条带锚点发现自动落 open finding（须处置后才可 complete） | 结论： | 证据： | 位置：
