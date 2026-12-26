<!-- wf5 {"body_sha": "b513c4e62a616e31d420971267e14bdac14d4506a698415b046258a7032bb97e", "commit": "4ed031f750ffacfce34066d0f897e39391422a65", "dispatch": "ses_wf502highebodych608instru11c6f8afd52d", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r08-64a54acf/artifact/body-ch6-7cfa8669.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r08-64a54acf/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r08", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch6", "upstream": {"code": "5680681a282b687c08fdb2a3fa3895c13a939b68661701e674b6e778bf74e70a", "outline-ch6": "3cae697da05f327e2c0ecdc35b38917dcd8cf19b3b1ef720b6fc1a074194df49"}} -->
## Findings
- [P3] §6.1 — 症状列第 1/2 行与 §6.2 复核段把故障地址落点写成「低地址/高地址」，本章其余处和 §小结 路由表都说「低半/高半」，而 §6.2 的「低地址」又专指载体链接地址，同一词组指两件事 — §6.1 第 1/2 行与 §6.2 复核段统一改说「低半/高半」，「低地址」只留给链接地址读数 — 依据: outline-ch6:§6.1, §术语

## Verdicts
- §6 OK — 对照 outline-ch6:§构件声明 与 outline-ch6:§本质 / 大纲原则，章首第一句逐字一致，无新增阻断问题
- §6.0 OK — 对照 outline-ch6:§Ch6 大纲（诊断）与 outline-ch6:§6.1，导读两层与前置清单和本章任务相符
- §6.1 OK — 对照 outline-ch6:§6.1，八行分诊表与诊断注记逐项对应大纲要点，仅余一条术语统一 P3
- §6.2 OK — 对照 outline-ch6:§6.2 与 outline-ch6:§本质 / 大纲原则，五组命令、预期读数与三架构共同语义齐全
- §小结 OK — 对照 outline-ch6:§构件声明 与 outline-ch6:§Ch6 大纲（诊断），小结已落为现象→小节路由表
- §术语 OK — 对照 outline-ch6:§构件声明 与 outline-ch6:§本质 / 大纲原则，四条术语候选均有落点

## Probes
- 未落地前置: §6.1 第 2 行「`map_huge` 的范围」与 §6.2 第三组 L4 判据依赖前章 §3.4 大页能力与 §3.5 跨距收口，本章只作回指、不展开前置机制。
- 三架构对照: §6.2 第三组注释点明 L4 判据三架构语义同一、仅平移量常量按架构不同；第五组预期以「跳转与切栈都已生效」收束三架构共同语义。
- 结构判定: 对照 outline-ch6:§构件声明，章首第一句与大纲逐字一致，小结有「现象→小节」路由表，§术语 四条与候选对应，全章无独立失败对照小节。
- 节序建议: 保持 §6.1 分诊表 → §6.2 五组命令 → §小结路由表 → §术语 的现有顺序；读者可按「遇症状查表 → 复算读数 → 小结回查」完成一轮诊断。

SUBAGENT WORK END
