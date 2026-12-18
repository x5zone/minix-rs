<!-- wf5 {"body_sha": "9aa47aeef038f691b520152b081249429c67702d70ebe86f1a7f5beb4228c780", "commit": "e359d005be0980094ff703766f20581355ddba4a", "dispatch": "ses_wf502highebodych123instru5dbf4beb06ba", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r23-66536edb/artifact/body-ch12-fea3186b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r23-66536edb/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r23", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.3 — `push $0` 的解码把「回溯器」定义了两遍（先「回溯器（栈回溯器）」，后「栈回溯器即…」），且 `%ebp` 首次出现没有点明它是帧指针寄存器。 — 改成「`%ebp` 是帧指针；本仓两侧的回溯器沿帧指针链逐帧走，链在保存槽的 0 处终止」。 — 依据: outline-ch12:§2.3, outline-ch12:§2.4
- [P3] §2.8 — 末段「影响进入时刻的架构差异有三处」与紧邻的 §2.7 表不是同一组差异：表的入口寄存器/调用/返回/换栈不在三处之列，而 `.startup` 段名不在表里，读者对「差异有几处」会得到两个答案。 — 对齐两组清单，或注明 §2.8 按「影响四时刻判据」筛选、§2.7 表按指令逐行。 — 依据: outline-ch12:§2.7, outline-ch12:§2.8

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）；章首段陈述总问题，四时刻与 J1–J4 的路线完整。
- §1.0 OK — outline-ch12:§1.0；前置基础两条、路线覆盖 §1.1–§1.4。
- §1.1 OK — outline-ch12:§1.1；四时刻表逐行给「谁决定/产物/判据」，PT_LOAD、VMA/LMA、恒等映射、高半均在首次使用处定义。
- §1.2 OK — outline-ch12:§1.0；J1–J4 的定义、可观测判据与破坏后的第一现场齐全。
- §1.3 OK — outline-ch12:§1.0；范围归属表与衔接五条不重复上游机制。
- §1.4 OK — outline-ch12:§1.2；小结只回收四时刻、J1–J4 与符号值/可访问性，不引入新事实。
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）；章首段承接 Ch1 并交代本章产出（外部行为与内部实现分开）。
- §2.0 OK — outline-ch12:§2.1；导读列全小节路线，并说明 §2.3 先于 §2.4 的排序理由。
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1；位置计数器、AT() 与两组平移量按段展开，两处反例服务 J1。
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4；筛选、读入目标、对账三步齐全，LOADADDR 例与 §2.1 的 AT() 对上。
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.3；改名规则、两套命名机制、对象落点表与 ARM32 对照依次展开，段归属结论在 §2.5 复用。
- §2.3 OK — outline-ch12:§2.4, fact:fact#F2；入口约定、换栈四条指令、相对 call 位移与三条推演完整；P3 见 Findings。
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3；五步建表、三个函数逐条解码与位定义表齐全，PSE/PG 次序讲清。
- §2.5 OK — outline-ch12:§2.3；三条证据各排除一种可能，结论与 J2 第二半对接，Rust 侧指路清楚。
- §2.7 OK — outline-ch12:§2.7；两架构并列后明写「语义同一：先设栈、再跳转」。
- §2.8 OK — outline-ch12:§2.8；四时刻回收表与 J→小节索引齐全；P3 见 Findings。

## Probes
- 未落地前置: §2.3 的 load_stack/load_stack_start 只在「只跳不切」的推演里出现一次，前文没有独立介绍；读者要在假想情景里同时记住它们与 k_initial_stktop。
- 结构判定: 大纲声明 Ch1/Ch2 无失败对照；§2.2A.4「失败推演」与各处「会怎样」都绑定本节机制，属局部教学反例（大纲 §Ch3 行明确允许），未构成独立的失败对照构件。
- 负荷: §2.4 是本章负荷最高的一节（五步、三函数、两组常量表），表格与逐条解码分担了记忆，未到需要拆节的程度。

SUBAGENT WORK END
