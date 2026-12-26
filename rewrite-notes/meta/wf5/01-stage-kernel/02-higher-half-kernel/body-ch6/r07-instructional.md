<!-- wf5 {"body_sha": "ec68268a73ede19d46ded9c263a3cf83cc7ebc54c21403626c64263ed2a0483d", "commit": "52c6298778723b7f5657251b6f7ec4318eb2cbe8", "dispatch": "ses_wf502highebodych607instrud222446b300f", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r07-ca27df5e/artifact/body-ch6-7cfa8669.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r07-ca27df5e/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r07", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch6", "upstream": {"code": "5680681a282b687c08fdb2a3fa3895c13a939b68661701e674b6e778bf74e70a", "outline-ch6": "3cae697da05f327e2c0ecdc35b38917dcd8cf19b3b1ef720b6fc1a074194df49"}} -->
## Findings
（无）

## Verdicts
- §6 OK — outline-ch6:§构件声明、outline-ch6:§本质 / 大纲原则、code:§Ch2. 四条不变量
- §6.0 OK — outline-ch6:§Ch6 大纲（诊断）、§6.1、§6.2
- §6.1 OK — outline-ch6:§6.1、code:§Ch2. 四条不变量、code:§Ch3. 决策清单
- §6.2 OK — outline-ch6:§6.2、code:§Ch2. 四条不变量、code:§Ch3. 决策清单、code:§Ch4. 衔接声明
- §小结 OK — outline-ch6:§构件声明、outline-ch6:§Ch6 大纲（诊断）、§6.1、§6.2
- §术语 OK — outline-ch6:§构件声明、outline-ch6:§Ch6 大纲（诊断）、§6.1、§6.2

## Probes
- 未落地前置: §6.1 第 1 行三个故障时刻的区分依赖 §4.3/§4.4 与 §2.3/§2.4 的前章内容，本章第 30 行只给「故障地址 + 日志位置」速查。
- 结构判定: §6.0→§6.1→§6.2→§小结→§术语 节序与大纲一致，§小结路由表覆盖 §6.1 全部 8 行，无节序调整建议。
- 概念依赖: 四个术语（故障地址/恒等映射移除/LMA 重叠/阶段路标）在 §6.1/§6.2 使用后于 §术语 收口；§6.2 第三、五组的三架构对照均点明语义同一、读数因架构而异。
- 可删句: 未发现新的可删句。
- 回读: §6.2 第五组的 GDB 流程依赖 §4.4 的 delta 与 §5.3 的入口面判据，读者需先读这两节。

SUBAGENT WORK END
