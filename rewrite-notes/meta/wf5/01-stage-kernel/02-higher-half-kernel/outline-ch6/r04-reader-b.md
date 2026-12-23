<!-- wf5 {"body_sha": "4cea016e4538f3fb2441d5f4bc96d8aebda67df88cfb145a887dd4e74da58fb2", "commit": "b62faf5023ca8a8c701ef69043bfe8c28b8c916b", "dispatch": "ses_wf502higheoutline04reader13e413f98a08", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch6/r04-38e7d65e/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r04", "rules": "96a31eba71f10e3f", "unit": "outline-ch6", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-higher-half-kernel — Ch6 大纲 OK — 对照 §本质 / 大纲原则、§构件声明、§6.1、§6.2、code:§Ch2. 四条不变量、fact:fact#F1，五字段齐全，锚点符号均真实存在，未发现新的事实或契约偏差。
- §本质 / 大纲原则 OK — 对照 §6.1、§6.2、code:§Ch2. 四条不变量、fact:fact#F3，三层排查顺序与「语义同一、读数因架构而异」的表述和正文一致。
- §构件声明 OK — 对照 §6.1、§6.2、code:§Ch4. 衔接声明，章首第一句给出章角色，小结理由与失败现场的三层顺序对得上，术语候选四条都有正文落点，失败对照为「无」。
- §Ch6 大纲（诊断） OK — 对照 §6.1、§6.2、code:§Ch3. 决策清单、fact:fact#F1，分诊表覆盖链接、映射、进入三类故障，命令组给出工件、命令与预期读数。
- §6.1 OK — 对照 code:§Ch2. 四条不变量、code:§Ch4. 衔接声明、fact:fact#F3，七行分诊各有症状、怀疑对象与确认命令，三个故障时刻有回指。
- §6.2 OK — 对照 code:§Ch2. 四条不变量、code:§Ch4. 衔接声明、fact:fact#F1、fact:fact#F4，五组命令的目标工件与预期读数可复算，FAIL 行与源码一致。

## Probes
- 盲重建: 只给本质与知识点（症状、可疑落点、复核手段、失败现场），我重建为两节：§6.1 分诊表（症状含故障时刻 → 怀疑对象 → 确认动作），§6.2 五组可复制命令与预期读数。
- 依赖边: Ch6.1 → Ch6.2（分诊表每条确认动作按编号落到 §6.2 的命令组）。
- 盲重建分歧: 无（§6.1 → §6.2 的重建顺序与实际一致，没有知识点被放到其依赖之后）。
- 节序对比: Ch6.1 实际在 6.1、依赖图要求 6.1；Ch6.2 实际在 6.2、要求 6.2；无分叉后果。
- 大纲读者问句: §6.1 读「§6.2 第四/五组」时分组尚未出现，要到 §6.2 才见；作为索引读完即闭合。§6.2 读 `delta` 时已有 §4.4 的反例（§6.1 ① 回指），无悬空概念。
- 最强结构风险: §6.1 的编号引用（L3b/L5、第四/五组）依赖 §6.2 的定义；仍成立，因为 §6.1 只做分类与指路，判据细节本来属于 §6.2。
- 越界: 无（未搬入 01 篇或 §2–§5 的内容；⑦ 指向 01 篇 4.4 是比对动作的跨章指路）。
- 回读: §6.2 第五组的 delta 算式要回看 §4.4 的 riscv64 反例，§6.1 ① 已给回指。

SUBAGENT WORK END
