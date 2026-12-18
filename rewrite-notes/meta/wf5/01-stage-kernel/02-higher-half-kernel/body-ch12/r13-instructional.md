<!-- wf5 {"body_sha": "809cbd7ecc0f9b7ae445d60da584a376cf66b41a6259f1a7aab3cfe059eb6c8e", "commit": "0eb414c0535946b6981ebe73ef86d8623e674f98", "dispatch": "ses_wf502highebodych113instrud55fb1f1abc2", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r13-b7451471/artifact/body-ch12-a85c4f69.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r13-b7451471/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r13", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.6 — 本章小结排在小结之后的 §2.7 之前，章末停在一节细节复述与代码锚点清单上，读者拿不到收束；§2.0 路线也只列到 §2.7、未提 §2.6。 — 把 §2.7 移到 §2.6 之前（或并进 §2.6 的 ARM 行），并同步 §2.0 路线。 — 依据: outline-ch12:§2.7, outline-ch12:§2.8
- [P2] §2.7 — 入口寄存器与 `ldr sp`/`bx r2` 序列已在 §2.3 的 ARM32 段逐条讲过，本节再次复述，没有新增对照信息。 — 压成一张两架构对照表（入口寄存器、设栈、跳转、共同语义各一行），细节指回 §2.3。 — 依据: outline-ch12:§2.7
- [P3] §2.3 — 同一动作先叫「换栈」，三条推演里又叫「切栈」。 — 统一为「换栈」。 — 依据: outline-ch12:§2.3
- [P3] §1 — 「不设独立失败对照节」是写作策略说明，且后文每节都有失败形态推演，读者会困惑；§2 开头又重复一次。 — 两处删去，若要点明范围就写「失败形态随各节给出」。 — 依据: outline-ch12:§1.0

## Verdicts
- §1 OK — 依据: outline-ch12:§Ch1 大纲（理论）, outline-ch12:§本质 / 大纲原则
- §1.0 OK — 依据: outline-ch12:§1.0, outline-ch12:§1.1
- §1.1 OK — 依据: outline-ch12:§1.1
- §1.2 OK — 依据: outline-ch12:§1.0, outline-ch12:§1.1
- §1.3 OK — 依据: outline-ch12:§1.0
- §1.4 OK — 依据: outline-ch12:§1.2
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 依据: outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — 依据: outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 依据: outline-ch12:§2.1, fact:fact#F1
- §2.3 OK — 依据: outline-ch12:§2.3, outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — 依据: outline-ch12:§2.3, fact:fact#F1, fact:fact#F3
- §2.5 OK — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.6 OPEN — 依据: outline-ch12:§2.7, outline-ch12:§2.8
- §2.7 OPEN — 依据: outline-ch12:§2.7

## Probes
- 未落地前置: §2.3 的补码位移推演默认读者熟悉 EIP 相对寻址与 32 位补码，而 §1.0 只声明了 ELF 程序头与分页两项基础。
- 概念依赖: §2.5 同时依赖 §2.2A 的改名名单与 §2.4 的 `pg_mapkernel` 映射跨度；§2.3 的 `mov` 立即数落点依赖 §2.5，文中均已显式指路。
- 架构对照: §2.2A、§2.3、§2.7 的 x86 与 ARM 并列段各有共同语义句（同一形状 / 分工相同 / 语义同一）。
- 构件声明: 小结两处到位，没有独立失败对照节，术语均为行内首次定义。
- 可删句: §2.7 第二句起的逐条复述与 §2.3 的 ARM32 段重复。

SUBAGENT WORK END
