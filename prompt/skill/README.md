# prompt/skill — Workflow v4 任务入口

每个子目录是一份 `SKILL.md`，是用户命令与 14 步编排的薄入口。规则正文在
`prompt/review-rules/`；技能只负责「加载哪一层 + 用哪个工具 + 输出什么」。

| 技能 | 触发 |
|---|---|
| `workflow` | 推进单篇的 14 步、start/complete/status/invalidate/dispatch |
| `doc-review` | 正式文档/章的可读性、结构、文风、锚点审查 |
| `code-review` | Rust 实现与测试的代码审查 |
| `test-audit` | 测试专项五维审查 |
| `outline-review` | 大纲五字段与三视角 gate |

修复不设技能：修复必须留主对话，按 `review-rules/triggers/fix.md` 执行。
