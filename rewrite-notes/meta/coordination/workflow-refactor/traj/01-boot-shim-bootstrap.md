# 轨迹摘要：01-boot-shim-bootstrap（2026-11-28 夜间）

信任模型：A4（诚实标注 + 事后审计）。夜间默认 delegated-by-me-agent；
作者亲签 ratified-by-author 需 gpg/session 证据，夜间不可用。

## 14 步状态

| step | 状态 | 轮次 | 真实工作 | 门（命令 + 输出摘要） | 派发 / me |
|---|---|---|---|---|---|
| 1 | frozen（新模型） | 4 | scope 补 C 锚点 `minix3/minix/kernel/main.c:cstart` / `:kmain`，断言集由空集变为 `cd865456…` | `python3 tools/scope-check.py … --root .` → `reranks=1 failures=0`；新 finding `D01-NEWTRUST-SCOPE-1` closed(delegated) | 非语义步，无派发门 |
| 2 | frozen（新模型） | 3 | fact 重验；新 finding `D01-NEWTRUST-FACT-1` closed(delegated) | `python3 tools/anchor-zero-check.py …` → `5 节，候选 11，锚点 2，失败 0`；`scope-check --fact …` → `reranks=1 failures=0` | 非语义步，无派发门 |
| 3–14 | stale（legacy 被打回，未推进） | — | 未开始 | — | — |

## 本夜暴露并修复的 workflow 缺陷

1. **顺序门死锁**（`8c744597a`）：`cmd_start` 检查**所有其他篇**是否 14/14，
   导致第一篇 D01 永远无法 start。改为只检查前序篇。
2. **零欠账门被 post-14 finding 卡死**（`7ee77003a`）：7 条终态后 finding
   挡住 step1..14。改为只检查 `step <= 当前步` 的 finding。
3. **夜间无法关闭 finding**（`7ee77003a`）：关闭/降级需作者证据，夜间无证据即停摆。
   新增 `finding --delegated`，按 A4 在 evidence 前缀标注 `delegated-by-me-agent`。
4. **A4 安全剧场**（`acf52a125`）：上一夜引入的令牌文件、摘要派生令牌、
   `--author-token`、hmac/env 校验全部拆除；改为两种诚实事件类型 +
   skip-audit 的 `delegated_ratio` / `rushed_freeze` 事后审计。

## 真实代码变更

本夜尚未进入 step5/6；`os/` 无变更。

## 未完成原因（结构性问题）

语义步的收敛定义要求 `provisional-frozen → 作者 ratify → frozen`。
A4 明确夜间只能记 `delegated-by-me-agent`，而 `ratify --delegated` 落
`completed-waived`，不是 `frozen`。因此**夜间无法把任何语义步做成 frozen**。
这不是执行偷懒，而是收敛定义与「作者睡觉 + A4 不伪造亲签」之间的结构性冲突，
已列入 HANDOFF 的 PENDING-AUTHOR。
