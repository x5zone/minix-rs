# trigger: fix-guard（本轮含修复动作时加载）

## 动手前五件事（每次修复都必须）

1. **读目标行 ±5 行**：不从记忆或报告直接改。
2. **grep 确认当前状态**：`rg "PATTERN" FILE -n`。
3. **一次只改一条**：改完读结果确认。
4. **写 fix-status**：追加到报告的修复清单。
5. **文档修复不留过程痕迹**：过程信息写报告；改完跑 `tools/doc-style-lint.sh --diff` 零 error。

## 阶段豁免（R-11）

- 第 5–6 步（Rust 代码与测试收敛）**不关注 Ch3/Ch4**：这两章尚未撰写，
  「文档-代码同步」强制门在该阶段不适用。代码改动只对已存在的文档生效。
- 第 5–6 步之后写 Ch3–Ch6 时，代码已冻结；改代码只作废 `doc_code_ref` 命中的步骤。

## Fix Status Format（追加到报告修复清单）

```
### ✅ Fix #N: P0 — <description>
- **File**: `path/to/file`
- **Before**: `old line content`
- **After**: `new line content`
- **Verified**: `rg "PATTERN" FILE` → 1 match, correct
```

## 禁止

- 未读先改；批量修复未经确认；改完不验证；想替换却删掉内容；猜替换文本。
- 标 ② 然后写「下一轮修」——要么本轮改；跨 crate 协调只能走作者亲笔
  `defer-approved`（唯一出口），不得自行立独立项或结转。
- 改代码不改文档（文档-代码同步是硬门）；改文档不跑门。

## 重构

- 先写取舍（改哪些文件、为什么、替代方案、拒绝理由），一行也算。
- 确认 API 面：`rg "pub fn|pub struct|pub trait"`。
- 改前跑测试记基线；一次一个 crate；改完跑该 crate 的测试与 clippy。
- 修复不派 subagent：修复要评估跨章影响，干净上下文在此是劣势。
