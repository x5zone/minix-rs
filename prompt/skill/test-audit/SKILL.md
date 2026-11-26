---
name: test-audit
description: 测试专项审查入口。五维：完备性、测试自身正确性、冗余、无效/空转、虚构（文档↔代码双向对账）。用户说「测试审查」「测试质量」「有没有虚构测试」时使用。
---
# test-audit

## 加载

- `python3 tools/rule-inject.py --layer all --task test-audit`。
- Ch5 的测试主张另读 `prompt/review-rules/doc-review.md` 的 Ch5 条目与 Ch5 brief。

## 五个维度

1. **完备性**：每个机制要证明什么；不变量/错误分支/边界/三架构差异有没有证据。
2. **测试自身正确性**：断言是否恒真；是否测实现细节；mock 是否让测试失去意义。
3. **冗余**：同一断言重复、改名测试、数量膨胀覆盖不变。
4. **无效/空转**：只调用不断言、`#[ignore]`、静默 skip、`should_panic` 过宽。
5. **虚构**：文档声称的测试不存在/不证明机制；测试缺口「已关闭」无证据。

## 工具

- `cargo test -p <crate>`；内核宿主测 `cargo test -p minix-kernel --features mock`。
- `python3 tools/test-claim-check.py --doc <doc> --root .`（Ch5 主张机械层：
  函数存在 + 有断言 + 关键词命中；语义层由 Ch5 brief 复核）。
- 测试名对账：文档 §5 的每个测试函数必须 grep 命中；数量对账。

## 纪律

- 测试代码是实现的一部分，第 6 步与实现同轮收敛；不把测试当下游补丁。
- 缺的测试是 P0-test-missing；不允许 defer。
- 修复留主对话；本命令默认只报不改。

## 输出

每条发现：`id / location / severity / rule / evidence / one_line_fix`，≤100 字。
