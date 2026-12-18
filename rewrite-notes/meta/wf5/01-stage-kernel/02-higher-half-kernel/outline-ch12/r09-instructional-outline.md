<!-- wf5 {"body_sha": "8388147ac98d5c30148d76f99f4fbed6316cb5c2868e00297cb0233414fdf45e", "commit": "65639daaa8ed5e9b4b44021196d21422d4af763b", "dispatch": "ses_wf502higheoutline09instrufaf664efd660", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r09-8cce4684/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r09", "rules": "cfea16e1578182cf", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
- [P2] §构件声明 — Ch2 行的章首第一句以来源枚举（链接脚本、入口汇编、pre_init、ELF 装载器）代替了本章在链条中的角色陈述，读者看不出 Ch2 是「把 Ch1 的四时刻模型落到 C 源、为 Ch3 设计对照提供事实」。 — 改成一句角色陈述，把来源列表移到 Ch2 引言。 — 依据: §02-higher-half-kernel, §本质 / 大纲原则
- [P2] §2.4 — §2.4 的装载器排在 §2.3（运行期映射并已 call kmain）之后，四时刻的顺序在 Ch2 被打断，且 §2.4 还要回指 §2.1 才能完成 AT() 对账。 — 把 §2.4 移到 §2.1 之后，或在 Ch2 引言写明「先读进入路径，最后回到装载器完成对账」的理由。 — 依据: §2.4, §1.1, §本质 / 大纲原则
- [P2] §2.4 — 「只处理 p_type == PT_LOAD 且带 PF_W|PF_X 的段」会被读成两个标志都要置位，而 C 条件是 (p_flags & (PF_W|PF_X)) == 0 才跳过，即 W 或 X 至少其一。 — 改成「PT_LOAD 且带 PF_W 或 PF_X 至少其一」。 — 依据: §2.4, fact:fact#F4
- [P2] §2.7 — 「r0/r1 传入 pre_init（int argc, char **argv）」没有可核对的锚点：本节只列两处 head.S，argc/argv 的语义来自 earm/pre_init.c。 — 补 `minix3/minix/kernel/arch/earm/pre_init.c:pre_init` 锚点。 — 依据: §2.7, fact:pre
- [P3] §1.0 — 讲什么写「界定四时刻与 J1–J4」，但四时刻在 §1.1 才展开，§1.0 实际只界定了 J1–J4。 — 改成「界定 J1–J4（四时刻见 §1.1）」。 — 依据: §1.0, §1.1
- [P3] §1.1 — 恒等映射与高半只作为名称出现并指向 §2.3，Ch1 内没有让读者认识它们的一句定义，J3 在 Ch1 无法自查。 — 各补半句语义定义（恒等：虚拟地址等于物理地址；高半：内核运行在 0xF0400000 起的区间），机制仍留 §2.3。 — 依据: §1.1, fact:fact#F3
- [P3] §1.2 — 代码锚点只重复 _kern_phys_base，而学会什么是四时刻、J1–J4 与各态展开位置的复述，单个重复锚点不提供新依据。 — 改为「无新增（回收 §1.1 的四个锚点）」。 — 依据: §1.2, §1.1
- [P3] §2.8 — 只重复 multiboot_init，只覆盖入口态，支撑不了「按四时刻说出各自 C 源位置与不变量落点」。 — 改为「无新增（回收 §2.1–§2.4、§2.7）」。 — 依据: §2.8, §2.1, §2.2, §2.3, §2.4, §2.7

## Verdicts
- §02-higher-half-kernel OK — §02-higher-half-kernel, §本质 / 大纲原则, scope:scope#本篇主线
- §本质 / 大纲原则 OK — §02-higher-half-kernel, scope:scope#本篇主线, fact:pre
- §构件声明 OPEN — 依据: §02-higher-half-kernel, §本质 / 大纲原则
- §Ch1 大纲（理论） OK — §Ch1 大纲（理论）, scope:scope#本篇主线
- §1.0 OK — §1.0, fact:fact#F3
- §1.1 OK — §1.1, fact:fact#F1, fact:fact#F2, fact:fact#F3
- §1.2 OK — §1.2, §1.1
- §Ch2 大纲（C 源码分析） OK — §Ch2 大纲（C 源码分析）, fact:fact#F1, fact:fact#F4
- §2.1 OK — §2.1, fact:fact#F1
- §2.2 OK — §2.2, fact:fact#F2
- §2.3 OK — §2.3, fact:fact#F3
- §2.4 OPEN — 依据: §2.4, fact:fact#F4
- §2.7 OPEN — 依据: §2.7, fact:pre
- §2.8 OK — §2.8, §2.1, §2.3
- §Ch3（不在本篇） OK — §Ch3（不在本篇）, §构件声明

## Probes
- 前置缺口: §2.7（minix3/minix/kernel/arch/earm/head.S、minix3/minix/kernel/arch/earm/pre_init.c）—— fact 的 F1–F4 只覆盖 x86-32，ARM32 入口寄存器与 argc/argv 没有上游事实条目，正文需自行从 C 源取证。
- 结构判定: 最强结构风险是 §2.4 的节序折回（运行期之后又回装载器）；依赖边 §2.1→§2.4（AT() 对账）仍然成立，所以整体结构判 OK，局部按 finding 修。
- 回读: §2.3 把恒等映射、高半映射、开分页、换栈跳转四步压在一节，读者可能需回读 _kern_size 与 k_initial_stktop 的关系才能接上 §2.4。

SUBAGENT WORK END
