---
name: code-review
description: Rust 代码审查入口。用于审查 os/ 下的实现与测试：Rewrite 质量、硬件抽象、执行模型、unsafe、错误映射、设计-代码一致性。用户说「代码 review」「审查这个 crate」「看 Rust 实现」时使用。
---
# code-review

## 加载

- `python3 tools/rule-inject.py --layer all --task code-review --trigger unsafe`（触及 unsafe 时）。
- 修复动作另加载 `--trigger fix`；修复必须留主对话。

## 输入

- 当前 `os/` 代码与测试、相关 `minix3/` C 源、设计契约/`DECISIONS.md`、文档 §3–§5。
- 判断并发前先确认执行模型：用户态服务器单线程；内核 SMP + BKL。

## 工具

- `cargo test -p <crate>`、`cargo clippy -p <crate>`。
- 内核宿主测：`cargo test -p minix-kernel --features mock`。
- `bash tools/pattern-gate.sh`（模式门）、`bash tools/check-clippy-ratchet.sh`。
- 文档-代码同步：`doc-symbol-drift.sh`、`doc-citation-check.py`、`doc-code-map.sh`。
- Ch5 测试主张：`python3 tools/test-claim-check.py --doc <doc> --root .`。

## 判据

- 不是翻译：理解 C 解决的问题，用 Rust 语义重新表达；行为保持是底线。
- 硬件抽象：通用层只表达 OS 语义；arch trait 自身可谈硬件名；启动契约不在适用范围。
- 三架构一致：同一语义同一接口；机制差异留在架构层。
- 类型/unsafe/错误：类型编码真有编译期保证；unsafe 前提具体；错误映射 errno。
- 测试与实现同期收敛；测试必须真正断言，不是只调用。
- 设计取舍不在代码里：Ch3 的备选与否决理由必须带证据锚点。

## 输出

每条发现：`id / location / severity / rule / evidence / one_line_fix`，≤100 字。
