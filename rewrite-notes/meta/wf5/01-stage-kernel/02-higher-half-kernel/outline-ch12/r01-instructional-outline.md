<!-- wf5 {"body_sha": "c8e09f2b31a424ba8a68ab9a4ac97948e98fee51cd852c2884773ffa30370ba9", "commit": "55f8d2359786d3a3b33986e5fa1ea0e72d7555d6", "dispatch": "ses_wf502higheoutline01instru0888ce933119", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r01-9407978d/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r01", "rules": "cfea16e1578182cf", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
- [P1] §1.0 — 讲什么直接使用 J1–J4 四个标签，但本篇大纲从 §1.0 到 §2.7 没有任何一节引入它们，读者在第一节就遇到四个悬空概念（H1 依赖倒置）。 — 在 §1.0 用一句中文写出四条不变量（平移一致、跨距与粒度、映射先于进入、换栈成对不返回），或删掉标签改成直白描述。 — 依据: §1.0, §本质 / 大纲原则
- [P1] §1.1 — 学会什么要求「把一个 ELF 文件对应到四个不同时刻」，但唯一锚点 kernel.lds:_kern_phys_base 只落在链接时刻，装载、运行期、入口三个时刻没有锚点可核（H2 锚点不成立）。 — 为 §1.1 补三个时刻的锚点（loadfile_elf32.c:loadfile、pre_init.c:pre_init、head.S:multiboot_init），或把 §1.1 收窄为「链接时刻的符号身份」并把其余时刻交给 Ch2 各节。 — 依据: §1.1, §本质 / 大纲原则
- [P1] §2.1 — 教学要点只写「先讲两个基址的含义，再讲 AT() 的装载偏移」，没有具体数值例子、失败形态与边界，核心概念无法被检查（H1 缺核心判据）。 — 用 kernel.lds 的真实值（_kern_phys_base = 0x00400000、_kern_vir_base = 0xF0400000、_kern_offset）走一遍 .text 的 AT()，并给失败形态（漏写 AT() 时段被装到虚拟地址）和边界（_kern_size/_end 归 §2.3）。 — 依据: §2.1, fact:fact#F1
- [P1] §2.2 — 讲什么只提「%eax 魔术值、%ebx 信息地址」，没有具体值、失败形态与边界，读者无法判断入口约定是否成立（H1）。 — 写出 MULTIBOOT_INFO_MAGIC 与 %ebx 指向 multiboot_info，给失败形态（魔术值不符时 pre_init 断言失败），并声明 KernelInfo 内容归 01 篇、这里只讲指针。 — 依据: §2.2, fact:fact#F2
- [P1] §2.3 — 讲什么把 pg_identity/pg_mapkernel 与换栈跳 kmain 压成一句，没有栈的位置（镜像尾/_end）、没有 pg_mapkernel 的长度来源 _kern_size、没有失败形态，也没有声明 Direct Map 归 07 篇的边界（H1）。 — 按「恒等映射覆盖什么 → 高半映射覆盖什么 → 为何映射必须先于 vm_enable_paging → 换到哪个栈、跳到 kmain」四步展开，补 main.c:kmain 锚点，并写明 Direct Map 只在衔接处给指针。 — 依据: §2.3, fact:fact#F1, fact:fact#F3
- [P1] §2.7 — 讲什么只写「ARM32 入口与 x86-32 的同构差异」，没有一对具体对照、没有失败形态与边界；三架构行还把 §1.1、§2.1–§2.3 算作对照节，但这些节只讲 x86-32，riscv64 也只在总结行出现（H1）。 — 在 §2.7 给一对真实对照（x86 push %ebx/%eax 后 call pre_init 对 ARM r0 传入后 bl pre_init），明确 riscv64 只作「示意」且不展开移植细节，并把三架构行改成实际节号。 — 依据: §2.7, §本质 / 大纲原则
- [P1] §Ch2 大纲（C 源码分析） — fact F4（ELF 程序头与段装载：PT_LOAD、p_vaddr/p_paddr、marks[MARK_DATA]）覆盖 ML-2，但 Ch2 没有任何一节落到 loadfile_elf32.c，「装载段体」时刻在 §1.1 被承诺、在 Ch2 无落点（H1）。 — 补一节（如 §2.4）「ELF 程序头与段装载」，锚点 loadfile_elf32.c:loadfile / internalize_phdr，讲 PT_LOAD 过滤、p_vaddr 读入目标、p_paddr 与 AT() 的对账。 — 依据: fact:fact#F4, scope:scope#本篇主线
- [P1] §构件声明 — 术语候选四条都写成「词：定义」（PT_LOAD：可装载段…），没有一条说明「为何需要」，不符合模板的「词：为何」（H3 构件声明）。 — 每条补一句为何需要：PT_LOAD 是装载器唯一处理的段类型；p_vaddr/p_paddr 是链接与装载对账的两端；恒等映射是开分页前取指的前提；高半是内核最终运行的地址区间。 — 依据: §构件声明, §本质 / 大纲原则
- [P2] §构件声明 — 章首第一句只写了「从 ELF 出发追问四时刻」，没有点明本篇在链条中的位置（承接 01 篇的交接载荷、为 03 篇的地址空间设计留问题），不完全是链条角色。 — 在两句内补上「承接 01 篇的交接载荷、回到镜像自身的地址身份」，或明确说明前后章关系。 — 依据: scope:scope#排除范围, §本质 / 大纲原则
- [P3] §构件声明 — 失败对照位置只写「无」，读者无法分辨是「本篇没有失败对照」还是「没检查」。 — 改成「无（失败对照归 Ch3 设计章）」。 — 依据: §构件声明

## Verdicts
- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — §本质 / 大纲原则, scope:scope#本篇主线
- §本质 / 大纲原则 OK — scope:scope#本篇主线, fact:fact#F1
- §构件声明 OPEN — 依据: §构件声明, §本质 / 大纲原则
- §Ch1 大纲（理论） OK — §本质 / 大纲原则, §1.0, §1.1
- §1.0 OPEN — 依据: §1.0, §本质 / 大纲原则
- §1.1 OPEN — 依据: §1.1, §本质 / 大纲原则
- §Ch2 大纲（C 源码分析） OPEN — 依据: fact:fact#F4, scope:scope#本篇主线
- §2.1 OPEN — 依据: §2.1, fact:fact#F1
- §2.2 OPEN — 依据: §2.2, fact:fact#F2
- §2.3 OPEN — 依据: §2.3, fact:fact#F1, fact:fact#F3
- §2.7 OPEN — 依据: §2.7, §本质 / 大纲原则

## Probes
- 前置缺口: §2.2 讲入口寄存器前，§1.1 的四时刻模型没有说明「入口时刻」交接的是什么；读者到 §2.2 才第一次见到魔术值与信息指针。
- 最强结构风险: §Ch2 的「装载段体」时刻没有落点（fact#F4 无对应节），且 §2.7 的三架构对照实际只到 ARM32；两条都触到 H1/H2，已写成 [P1]。
- 回读: §2.3 的「换栈跳高半」：栈在镜像尾的哪个位置、为什么要换，教学要点没有交代，读者需要回读 §1.1。
- 可删句: §1.0 的 J1–J4 标签在未定义时只是记忆负担，可换成四条不变量的中文短句。

SUBAGENT WORK END
