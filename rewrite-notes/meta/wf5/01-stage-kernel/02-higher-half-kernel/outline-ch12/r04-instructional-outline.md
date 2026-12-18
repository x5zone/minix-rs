<!-- wf5 {"body_sha": "ec77eb68d30af3de30accf40473e77457dc170ca1d9fe6429a3b00ddd6e88093", "commit": "5532da131a6f8d9c463e6e6238450c0af9119209", "dispatch": "ses_wf502higheoutline04instru8714f5a005ff", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r04-e0caca09/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r04", "rules": "cfea16e1578182cf", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
- [P2] §2.1 — 本节要教「双地址与 AT() 对账」，代码锚点却只有 `_kern_phys_base`，`_kern_vir_base`、`_kern_offset` 与 `AT(...)` 都没有锚点，读者无法按锚点复核对账。 — 补 `_kern_vir_base`、`_kern_offset`（或 `SECTIONS` 与 `.text` 的 `AT(...)`）锚点。 — 依据: fact#F1
- [P2] §2.3 — 第④步只写「换到 k_initial_stktop 并跳 kmain」，漏掉 `head.S:multiboot_init` 末段的 `push $0`、`push %eax`（kinfo）与 `call kmain`，第四时刻的交接无法重建。 — 第④步写明「换栈后压入终止栈 0 与 kinfo，`call kmain`，不返回」。 — 依据: fact#F3
- [P2] §2.7 — 对照不对称：ARM32 一侧讲到 kinfo 传入 kmain，x86-32 一侧停在 `call pre_init`，而「学会什么」只写「能点明实现各异、语义同一」，同一语义不可检查。 — 补齐 x86 侧 `push %eax; call kmain`，并把学会什么写成可检查问句（共同四步与寄存器差异）。 — 依据: fact#F2, §本质 / 大纲原则
- [P3] §1.0 — J2 定义使用了 `_kern_size` 与 `k_initial_stktop`，两者到 §2.3 才出现，§1.0 没有转见提示。 — 在 J2 后加「（符号定义见 §2.3）」，或先用「镜像总长」「初始栈」描述再给符号名。 — 依据: fact#F3

## Verdicts
- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — scope#ML-1, §本质 / 大纲原则
- §本质 / 大纲原则 OK — scope#ML-1, §02-higher-half-kernel — Ch1&&Ch2 大纲
- §构件声明 OK — §本质 / 大纲原则, scope#ML-2
- §Ch1 大纲（理论） OK — §本质 / 大纲原则, fact#F1
- §1.0 OK — fact#F3, §本质 / 大纲原则
- §1.1 OK — fact#F1, fact#F2, fact#F3
- §Ch2 大纲（C 源码分析） OK — fact#F1, fact#F2, fact#F3, fact#F4
- §2.1 OPEN — 依据: fact#F1
- §2.2 OK — fact#F2
- §2.3 OPEN — 依据: fact#F3
- §2.4 OK — fact#F4
- §2.7 OPEN — 依据: fact#F2, §本质 / 大纲原则
- §Ch3（不在本篇） OK — §本质 / 大纲原则, scope#ML-1

## Probes
- 前置缺口: §2.2 → §2.7：ARM32 入口对照用到的寄存器语义已在 §2.2 讲清；本节无未讲前置，依赖边成立。
- 最强结构风险: §2.3 一节承载恒等映射、高半映射、开分页、换栈四步，是全篇工作记忆负荷最高处；四步由 pre_init 一次调用串起，各有独立锚点且顺序不可交换，故仍可教，不构成 H1。
- 结构判定: Ch1 先立四时刻与 J1–J4（§1.0 → §1.1），Ch2 按 J1（§2.1、§2.4）、J2–J4（§2.3）、三架构（§2.7）落地；未发现后节使用未讲概念。
- 构件声明: 四项均非模板句：章首句写链条角色，小结理由点名带走物，术语每条给出理由，失败对照统一归 Ch3；Ch1/Ch2 术语列共用一组词由表下说明解释。
- 掌握物: Ch1 的「四时刻模型 + J1–J4」与 Ch2 的「四条不变量的 C 落点」由 §构件声明 的小结理由声明，章末掌握物明确。

SUBAGENT WORK END
