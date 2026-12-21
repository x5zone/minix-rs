<!-- wf5 {"body_sha": "5ec0c0a0d8826b0c232b2c33adbf73e231ea535fd8c11c5c50282117e4c4996e", "commit": "c356b7fbdca651e754bd5805c752a5dc1d839f2f", "dispatch": "ses_wf502higheoutline12instrufd6825b9c669", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch34/r12-60448f9a/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r12", "rules": "96a31eba71f10e3f", "unit": "outline-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §3.6/3.7/3.8 映射与跳转契约 — 「Step2b 仅 aarch64」只给了架构限定，没有说这一步映射什么，而同组的 Step2c 标了「设备窗口」，读者分不清两步的分工，教学要点「按五步讲顺序约束与对应失败」在 Step2b 上没有可讲的内容。 — 最小修法：补一句 Step2b 的内容（仅 aarch64：把设备 MMIO 窗口映射到内核高半），与 Step2c 的「设备窗口」区分开。 — 依据: code:§Ch2. 四条不变量

## Verdicts
- §02-higher-half-kernel — Ch3&&Ch4 大纲 OK — §本质 / 大纲原则, code:§Ch2. 四条不变量
- §本质 / 大纲原则 OK — code:§Ch1. 核心抽象, code:§Ch2. 四条不变量
- §构件声明 OK — §本质 / 大纲原则, code:§Ch3. 决策清单
- §Ch3 大纲（Rust 设计决策） OK — code:§Ch3. 决策清单
- §3.1 OK — fact:fact#F1, code:§Ch3. 决策清单
- §3.2 OK — fact:fact#F4, code:§Ch3. 决策清单
- §3.3 OK — code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §3.4 OK — code:§Ch3. 决策清单
- §3.5 OK — code:§Ch2. 四条不变量, code:§Ch3. 决策清单, fact:fact#F1
- §3.6/3.7/3.8 映射与跳转契约 OPEN — 依据: code:§Ch2. 四条不变量
- §Ch4 大纲（实现详解） OK — code:§Ch4. 衔接声明
- §4.1/4.2 脚本落地与 ELF 摆放 OK — fact:fact#F1, fact:fact#F4, code:§Ch3. 决策清单
- §4.3/4.4 建根与成对跳转 OK — fact:fact#F3, code:§Ch3. 决策清单
- §4.5/4.6 完整路径与 C 对照 OK — fact:fact#F3, code:§Ch4. 衔接声明

## Probes
- 前置缺口: 无（J1–J4 出自 Ch2，M 编号与 Step1–Step3 在 Ch3 前节及 §3.6/3.7/3.8 就地引入）
- 回读: §3.6/3.7/3.8 的 Step2b 需要回读源码注释才知道它映射设备 MMIO 高半别名
- 结构判定: 节序成立（链接形态→解析器→栈顶→大页→跨距→映射跳转→实现→全路径）
- 掌握物: Ch3 分散在各节「学会什么」，Ch4 的总掌握物在 §4.5/4.6 的 J1–J4 清单
- 三架构: 本质行与 §4.5/4.6 都写明「实现各异、语义同一」，§3.1 的三份脚本对照同属这一语义
- 可删句: 无（各节讲什么都有独立信息）

SUBAGENT WORK END
