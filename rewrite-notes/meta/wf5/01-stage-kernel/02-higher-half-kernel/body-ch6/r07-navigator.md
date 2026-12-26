<!-- wf5 {"body_sha": "d1c9167bab1ef6ccad6463b0c7e7e20c4fbe2b06d9ed5c7a871d28a4f1825c75", "commit": "52c6298778723b7f5657251b6f7ec4318eb2cbe8", "dispatch": "ses_wf502highebodych607naviga74ef46f00edf", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r07-ca27df5e/artifact/body-ch6-7cfa8669.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r07-ca27df5e/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r07", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch6", "upstream": {"code": "5680681a282b687c08fdb2a3fa3895c13a939b68661701e674b6e778bf74e70a", "outline-ch6": "3cae697da05f327e2c0ecdc35b38917dcd8cf19b3b1ef720b6fc1a074194df49"}} -->
## Findings
- [P3] §6.1 — 同一份 01 篇的交叉引用在表第 8 行、诊断注记、§6.2 与 §小结出现「01 篇的 4.4 节」「01 篇 §6.1」「01 篇 4.4 节」「`01-boot-shim-bootstrap.md` §6.4」四种写法，读者要自行判断是否同一指路 — 统一成「01 篇 §4.4 / §6.1 / §6.4」一种写法 — 依据: §6.1, outline-ch6:§Ch6 大纲（诊断）

## Verdicts
- §6 OK — 对照 §6. 诊断, outline-ch6:§本质 / 大纲原则, outline-ch6:§构件声明
- §6.0 OK — 对照 outline-ch6:§构件声明, outline-ch6:§本质 / 大纲原则
- §6.1 OK — 对照 outline-ch6:§6.1, outline-ch6:§Ch6 大纲（诊断）, §6. 诊断
- §6.2 OK — 对照 outline-ch6:§6.2, code:§Ch2. 四条不变量, §6. 诊断
- §小结 OK — 对照 outline-ch6:§构件声明, outline-ch6:§Ch6 大纲（诊断）
- §术语 OK — 对照 outline-ch6:§构件声明, outline-ch6:§6.1

## Probes
- 跳读点: §6.1 表第 4 行 → §6.2 第五组（GDB 断在 kmain 读 $sp 对照 kern_virt_base 与 kern_stack_top()），可跳过前四组直达换栈确认。
- 结构判定: 标题、章首段与 §6.0 导读搭起 §6.1 分诊表 → §6.2 五组命令 → §小结路由表的三段地图，小节可跳读。

SUBAGENT WORK END
