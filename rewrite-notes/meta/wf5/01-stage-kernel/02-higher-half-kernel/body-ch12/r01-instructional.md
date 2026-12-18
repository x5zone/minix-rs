<!-- wf5 {"body_sha": "561877572f0eceabded52268dd67cc230971d9e59b38451d6f71272c6107bf35", "commit": "87ff43cc746f7c20980de43efb16a7825aff6a7f", "dispatch": "ses_wf502highebodych101instru40eee2a003c1", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r01-c9c6c29f/artifact/body-ch12-86a4a3d7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r01-c9c6c29f/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r01", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P1] §1 — 大纲「构件声明」Ch1 行声明失败对照「无」，而 §1 末的「失败现场如下」+ 复算块以别名保留了它的功能。最小修法：删独立块，只留各小节一句失败形态。依据: outline-ch12:§构件声明
- [P1] §2 — 同型：大纲「构件声明」Ch2 行声明失败对照「无」，而 §2 末的「失败现场如下」块保留了该功能。最小修法：删块或并入 §2.1 的失败形态。依据: outline-ch12:§构件声明
- [P1] §2.2 — 大纲 §2.2 的 ELF 段装载主线未兑现：正文讲对象改名，loadfile、PT_LOAD、p_vaddr 读入目标与 p_paddr 对账只剩 §2.6 一句。最小修法：补装载对账或留痕改大纲。依据: outline-ch12:§2.2, fact:fact#F4
- [P1] §2.3 — 大纲 §2.4/§2.7 的入口寄存器约定未兑现：正文从 pre_init 返回讲起，缺 %eax=0x2BADB002、%ebx=multiboot_info、断言失败与 ARM 侧 r0/r1→bl pre_init 对照。最小修法：补一节或留痕改大纲。依据: outline-ch12:§2.4, outline-ch12:§2.7, fact:fact#F2
- [P2] §1.1 — 四时刻表在定义前使用 J1–J4，并首次使用 VMA/LMA、恒等窗口、换栈（定义在 §1.2、§2.1/§2.4 与术语）。最小修法：J1–J4 前移 §1.0，其余首次出现处行内定义。依据: outline-ch12:§1.0, outline-ch12:§1.1
- [P2] §1.2 — 理论章的不变量表引入未介绍、后续章才展开的实现名：check-layout L4/L5/L9（§5.2）、kernel_boot_stack_*、三份 HigherHalf（Ch4）、.unpaged_*/AT()（§2.1–§2.2）。最小修法：只留不变量语义，细节移到对应小节。依据: outline-ch12:§1.2, fact:fact#F1
- [P3] §2.1 — 「在它的来源是链接脚本的第一行常量」是病句，应为「它的来源是…」。

## Verdicts
- §1 OPEN — 依据: outline-ch12:§构件声明
- §1.0 OK — 对照 outline-ch12:§1.0、fact:pre
- §1.1 OPEN — 依据: outline-ch12:§1.0、outline-ch12:§1.1
- §1.2 OPEN — 依据: outline-ch12:§1.2、fact:fact#F1
- §1.3 OK — 对照 outline-ch12:§1.0、fact:pre
- §2 OPEN — 依据: outline-ch12:§构件声明
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、fact:pre
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F1（P3 另记）
- §2.2 OPEN — 依据: outline-ch12:§2.2、fact:fact#F4
- §2.3 OPEN — 依据: outline-ch12:§2.4、outline-ch12:§2.7、fact:fact#F2
- §2.4 OK — 对照 outline-ch12:§2.3、fact:fact#F1、fact:fact#F3
- §2.5 OK — 对照 outline-ch12:§2.3、fact:fact#F1、fact:fact#F3
- §2.6 OK — 对照 outline-ch12:§2.8、fact:fact#F1、fact:fact#F3

## Probes
- 未落地前置: §2.4 的 kern_kernlen 源自 _kern_size，正文只指向 01 篇 §3.5，没给出 outline §2.3 要求的 .bss 内 __k_unpaged__kern_size 与段末 _end。
- 结构判定: §1.3 归属表没有 Direct Map/07-cross-space-init 一行；outline §1.0/§2.3 说本篇只在接口处给指针。
- 节序建议: §1.1 的四时刻表可后移到 J1–J4 定义之后；§2.5 的栈落点判定可移到 §2.3 之前或并入 §2.3。
- 可删句: §2.0 的「问题入口」与 Ch2 章首段近重复，可合成一段。
- 三架构对照: 本切片没有独立的三架构对照段；x86-32/ARM32 的两架构对照在 §2.2「同一形状」、§2.3「分工相同」、§2.6「两边的语义相同」都点明了共同语义。
- 回读: §2.1 的 AT() 长段负荷最高，建议回读 §1.1 的「符号值 vs 可访问地址」。

SUBAGENT WORK END
