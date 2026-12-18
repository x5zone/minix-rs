<!-- wf5 {"body_sha": "a73482a99e27082fed9da52187901632a734ae3a638355af2a9564026440ede3", "commit": "5fa5fa4fa56c23e9232ebfda5d99865369df005c", "dispatch": "ses_wf502highebodych121editor0ec5b811e546", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r21-2ae94f45/artifact/body-ch12-ca8c8c72.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r21-2ae94f45/editor.prompt.md": 1.0}, "role": "editor", "round": "r21", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §1.3 — 「五条生产通路」与 01 篇的术语不一致（01 篇称「五条路径」，其中三条生产链、两条直核辅助面），读者会以为五条都是生产链。最小修法：改为「五条路径」。

## Verdicts
- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）、§1. 概述；四时刻模型、范围与小节承诺均落地。
- §1.0 OK — 对照 outline-ch12:§1.0；阅读基础与路线齐全，没有先列链接脚本细节。
- §1.1 OK — 对照 outline-ch12:§1.1；四个时刻各自的地址来源、产物与 J 判据一一对应。
- §1.2 OK — 对照 outline-ch12:§1.0 的 J1–J4 定义；不变量、可观测判据与第一现场齐全。
- §1.3 OK — 对照 outline-ch12:§本质 / 大纲原则；01 篇与 07 篇的边界交代清楚。
- §1.4 OK — 对照 outline-ch12:§1.2；只回收四时刻与 J1–J4，不新增事实。
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、fact:fact#F1；章首段说明本章职责与真值来源。
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）；展开顺序与入口先于映射的理由已说明。
- §2.1 RESOLVED — F-00772c45c3b4 — "`AT(ADDR(sec) - _kern_offset)` 与 `AT(_kern_phys_base)` 只在某段虚拟地址恰好为 0xF0400000 时相等"
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F4；筛选、读入目标与对账三步与源码一致。
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 outline-ch12:§2.2、outline-ch12:§2.3；改名名单、两套命名机制与 mpx.o 落点均有源码依据。
- §2.3 OK — 对照 outline-ch12:§2.4、fact:fact#F2；入口寄存器约定与两种寻址方式的推演完整。
- §2.4 OK — 对照 outline-ch12:§2.3、fact:fact#F3；五步建表、三个函数与位定义逐项落地。
- §2.5 OK — 对照 outline-ch12:§2.3；k_initial_stktop 的段归属用三处证据判定，结论与链接脚本一致。
- §2.7 OK — 对照 outline-ch12:§2.7；两架构入口与换栈并列，并点明实现各异、语义同一。
- §2.8 OK — 对照 outline-ch12:§2.8；只回收四时刻与 J1–J4 的 C 源落点。

## Probes
- 未读懂处: 无；§2.4 的反序推演一段较长，但每一步都能对上源码。
- 可删句: §2.5 第一段「i386 上是 I386_PAGE_SIZE，即 4096 字节」——上一句刚引用 #define K_STACK_SIZE I386_PAGE_SIZE，信息重复。
- 回读: §2.3 的 call 位移公式需要回读一次才能对上括号内各项，结论与源码一致。
- 结构判定: Ch1 理论、Ch2 C 源分析的章型分工成立；§2.2A 插在 §2.2 与 §2.3 之间未打断「链接→装载→入口→映射」主线。

SUBAGENT WORK END
