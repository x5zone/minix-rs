<!-- wf5 {"body_sha": "72a88143d5e68bbf2ef5a9180659304a2b2643d586d3794408afbf6c6463e289", "commit": "f04ca21524014a08fa93cab9053c6570d99a7a23", "dispatch": "ses_wf502highebodych124instruf7310778ab16", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r24-07483881/artifact/body-ch12-a0a9ff63.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r24-07483881/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r24", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
（无）

## Verdicts
- §1 OK — 对照 outline-ch12:§本质 / 大纲原则、outline-ch12:§Ch1 大纲（理论）；章首提出总问题并给出四时刻总纲。
- §1.0 OK — 对照 outline-ch12:§1.0；导读给前置基础与路线，不预支正文。
- §1.1 OK — 对照 outline-ch12:§1.1、outline-ch12:§本质 / 大纲原则；四时刻各给身份、地址来源与展开位置。
- §1.2 OK — 对照 outline-ch12:§1.0、outline-ch12:§1.1；J1–J4 各有不变量、可观测判据与第一现场。
- §1.3 OK — 对照 outline-ch12:§1.0；范围边界逐项给归属，并交代与 01 篇的衔接。
- §1.4 OK — 对照 outline-ch12:§1.2；小结只回收四时刻、J1–J4 与符号值/可访问性。
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、outline-ch12:§本质 / 大纲原则；C 源为真值来源，承接 Ch1 四时刻。
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）；路线与语义次序都有说明。
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F1；AT() 三写法表与两组平移一致讲清。
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F4；筛选、读入、对账三步齐全，LOADADDR 桥到位。
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 outline-ch12:§2.1、outline-ch12:§2.3、fact:fact#F1；改名规则、两套命名、ARM 差异与失败推演齐全。
- §2.3 OK — 对照 outline-ch12:§2.4、fact:fact#F2；入口寄存器、两种寻址、ARM 对照与三条推演齐全。
- §2.4 OK — 对照 outline-ch12:§2.3、fact:fact#F1、fact:fact#F3；五步次序、位表与倒序推演齐全。
- §2.5 OK — 对照 outline-ch12:§2.3、fact:fact#F1、fact:fact#F3；栈落点三证据与 J2 结论成立。
- §2.7 OK — 对照 outline-ch12:§2.7；入口、调用、返回、换栈、跳转逐项对照并点明语义同一。
- §2.8 OK — 对照 outline-ch12:§2.8；按四时刻回收并给 J1–J4 落点索引。

## Probes
- 未落地前置: §2.5 — bootstrap_start/bootstrap_len 的回收语义属 01 篇的 kinfo 内容，本章只用到 add_memmap 的 C 行为，未重建。
- 新概念依赖图: Ch1 四时刻 → J1–J4；Ch2 AT() → LOADADDR → unpaged 改名 → head.S 调用 → pre_init 五步 → 栈落点，正向指针（§2.2A.2→§2.5、§2.3→§2.4/§2.5）都有落点，无悬空概念。
- 引入顺序: VMA/LMA、PT_LOAD、恒等映射、高半在 §1.1 首次定义；§1.1 表对 J1–J4 的前向引用带「定义见 §1.2」标注，可接受。
- 章末掌握物: §1.4 回收理论，§2.8 按四时刻给 C 产物与 J 索引，对应大纲各节「学会什么」。
- 工作记忆负荷: Ch2 长，但 §2.0 给路线、各节有表或对照、位定义集中到 §2.4.1，负荷可控。
- 节序建议: 维持现序；链接→装载→入口→映射→栈，入口先讲的理由已在 §2.0 写明。
- 三架构对照: §2.2A.3、§2.3、§2.7、§2.8 的对照段都有同一语义的句子（「同一形状」「分工相同」「语义同一」），无堆细节；riscv64 按主线声明只作示意，正文未展开。
- 构件声明: 小结在 §1.4/§2.8；失败对照无独立构件，行内反例属大纲末行明许的「局部失败形态」，不判 HARD。

SUBAGENT WORK END
