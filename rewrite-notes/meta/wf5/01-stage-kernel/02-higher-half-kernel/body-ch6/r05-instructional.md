<!-- wf5 {"body_sha": "c58ec268e2b319c9b52779fdc11d7d7ac71a49025b89e693d3a1a951fd474284", "commit": "584548183c9ca9a0ed88d4914d83c5de804df32f", "dispatch": "ses_wf502highebodych605instrucb7bffa86665", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r05-84644a05/artifact/body-ch6-32c03c1d.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r05-84644a05/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r05", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch6", "upstream": {"code": "179299e21d51b55fcc1b3949a35f0e1d9b821b4317f22c61040c6c5e9d947afc", "outline-ch6": "5dcea0f94223e2c2c915158db19c5ffa0d376d4f43255c5d9fdee1dda05282ab"}} -->
## Findings
- [P3] §6.1 — 表第 4 行「栈仍在低侧别名上」的「低侧别名」全章仅此一见且未定义，与 §4.5 已立的「物理视图别名」不是同一个名字，读者只能靠猜 — 最小修法：改为「栈仍在低半恒等映射的别名（§4.5 的物理视图别名）上」，或统一使用「物理视图别名」 — 依据: §6.1, outline-ch6:§6.1

## Verdicts
- §6 OK — outline-ch6:§构件声明、outline-ch6:§本质 / 大纲原则、code:§Ch1. 核心抽象
- §6.0 OK — outline-ch6:§Ch6 大纲（诊断）、outline-ch6:§构件声明、code:§Ch2. 四条不变量
- §6.1 OK — outline-ch6:§6.1、outline-ch6:§本质 / 大纲原则、code:§Ch2. 四条不变量
- §6.2 OK — outline-ch6:§6.2、code:§Ch3. 决策清单、code:§Ch4. 衔接声明
- §小结 OK — outline-ch6:§构件声明、outline-ch6:§6.1、outline-ch6:§6.2
- §术语 OK — outline-ch6:§构件声明、outline-ch6:§6.1

## Probes
- 未落地前置: §6.0 前置清单只列四个时刻/J1–J4/测试证据边界与 QEMU 日志读法；§6.1 第 7 行另依赖 §4.4 的清帧指针结论与 §5.3 的 `fp_zero` 判据，正文只在括注回指。
- 新概念: 本章不引入新实现机制；术语只增故障地址、恒等映射移除、LMA 重叠、阶段路标，均挂在第 1–5 章的四时刻/J1–J4/布局断言与 QEMU 日志之上。
- 结构判定: 节序 6.0→6.1→6.2→小结→术语 与 Ch6「使用说明→分诊表→可复制命令→现象路由表」的章角色一致，无节序建议。
- 三架构对照: §6.2 第一/三/五组的 L4 平移量、PC/SP 读数均点明「三架构语义同一、常量/指令各异」；§6.1 第 7 行以「§4.4 的清帧指针」标出共同语义。
- 回读: §6.1 表首行三个故障时刻的区分要回看正文第 30 行才完整，单看表格括注仍需跳到 §4.3/§4.4。

SUBAGENT WORK END
