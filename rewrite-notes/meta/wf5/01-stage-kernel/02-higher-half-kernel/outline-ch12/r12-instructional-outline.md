<!-- wf5 {"body_sha": "d7fe6064a0ff1bf4dc93222c7ae4f9d419b6c43264e185433403d5b547b671ed", "commit": "5f6d7c7988de651319229ec75f59af08cc1ffbec", "dispatch": "ses_wf502higheoutline12instru40df4fd82e24", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r12-3acac611/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r12", "rules": "cfea16e1578182cf", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
（无）

## Verdicts
- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — scope:scope#本篇主线, scope:scope#纳入范围, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §本质 / 大纲原则 OK — scope:scope#本篇主线, fact:fact#F3
- §构件声明 OK — §02-higher-half-kernel — Ch1&&Ch2 大纲, scope:scope#越界检查
- §Ch1 大纲（理论） OK — §1.0, §1.1, §1.2, scope:scope#本篇主线
- §1.0 OK — scope:scope#本篇主线, scope:scope#排除范围, §1.1
- §1.1 OK — fact:fact#F2, fact:fact#F3, §2.1, §2.2, §2.3, §2.4
- §1.2 OK — §1.1, fact:fact#F1
- §Ch2 大纲（C 源码分析） OK — fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, §2.7
- §2.1 OK — fact:fact#F1
- §2.2 OK — fact:fact#F4
- §2.3 OK — fact:fact#F1, fact:fact#F3
- §2.4 OK — fact:fact#F2, §2.3
- §2.7 OK — fact:fact#F2, fact:fact#F3
- §2.8 OK — fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §Ch3（不在本篇） OK — scope:scope#越界检查

## Probes
- 前置缺口: §1.0 的 J2 首次使用「引导栈」，其坐标直到 §2.3④ 才给出；正文在 J2 处补半句「引导栈 = 换入的内核初始栈」即可，不影响节序。
- 锚点核对: kernel.lds 的 _kern_phys_base/_kern_vir_base/_kern_offset、loadfile_elf32.c 的 ELFNAMEEND(loadfile)（展开为 loadfile_elf32）/internalize_phdr、loadfile_machdep.h 的 LOADADDR、pre_init.c:pre_init、pg_utils.c 的 pg_identity/pg_mapkernel/pg_load/vm_enable_paging、mpx.S:k_initial_stack、head.S:multiboot_init、main.c:kmain、earm/head.S:multiboot_init、earm/pre_init.c:pre_init 均可在 C 源中定位，且支撑对应节的「学会什么」。
- 依赖边: §1.0 J1–J4 → §1.1 四时刻 → §2.1/§2.2（J1）、§2.3（J2–J4）；§2.4 → §2.3④（pre_init 返回后换栈）。
- 最强结构风险: §2.3④ 与 §2.4 把「入口时刻」拆成换栈与寄存器两半并互相指路；仍成立，因为 §1.1 已把两个入口分别指向 §2.4 与 §2.3④，§2.4 又明写返回后回到 §2.3④，环闭合且没有未讲概念。
- 结构判定: SOUND。Ch1 用四时刻与 J1–J4 建总纲，Ch2 按链接→装载→运行期映射→入口展开，§2.7 是唯一三架构对照节并点明「实现各异、语义同一」。
- 回读: J1 落在 §2.1/§2.2，J2/J3/J4 落在 §2.3；§2.8 回收后仍能按四时刻对上 §2.1–§2.4 与 §2.7，没有悬空概念。

SUBAGENT WORK END
