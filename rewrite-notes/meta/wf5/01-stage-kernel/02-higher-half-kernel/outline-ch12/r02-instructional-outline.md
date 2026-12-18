<!-- wf5 {"body_sha": "29373861bfd1ee7235dfa8f83120067f0a642f2c294ff40c1202f9fbe4e3d7d6", "commit": "8071c3d7f03bc1aef081246e6432315fb865288c", "dispatch": "ses_wf502higheoutline02instru2ddebc8c4c8e", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r02-821b2dad/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r02", "rules": "cfea16e1578182cf", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
- [P2] §2.3 — ① 只写「`pg_identity` 建立恒等映射覆盖范围」：没有覆盖范围（整张页目录 4MB 大页恒等映射，`mem_high_phys` 以上的项标非缓存），也没有失败形态，读者无法核对恒等映射到底覆盖什么。 — 最小修法：① 后补「整张页目录（1024×4MB）恒等映射；`mem_high_phys` 以上的项标 PWT/PCD 非缓存」，并给失败形态「恒等映射缺项时 `vm_enable_paging` 后取指即缺页」。 — 依据: fact:fact#F3
- [P3] §2.7 — 对照节只给 ARM32 侧锚点 `earm/head.S:multiboot_init`，x86-32 侧主张（`%ebx`/`%eax` 压栈后 `call pre_init`）在本节没有锚点。 — 最小修法：代码锚点补 `minix3/minix/kernel/arch/i386/head.S:multiboot_init`。 — 依据: fact:fact#F2
- [P3] §1.0 — J2 的括注「镜像跨距对齐与引导栈落末段」太压缩：跨距以什么为准（`_kern_size`）、粒度是多少（4MB 大页、向上取整）、栈为何必须在末段，都读不出。 — 最小修法：J2 写成可判定的两句：「镜像跨距 `_kern_size` 按 4MB 大页向上取整映射；引导栈 `k_initial_stktop` 落在被映射的末段，换栈后不缺页」。 — 依据: fact:fact#F1

## Verdicts
- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — 依据: §02-higher-half-kernel — Ch1&&Ch2 大纲, §本质 / 大纲原则
- §本质 / 大纲原则 OK — 依据: scope:scope#本篇主线
- §构件声明 RESOLVED — F-0aa391361cb8 — "高半：内核最终运行的地址区间（在 C 源中逐一定位）"
- §构件声明 RESOLVED — F-4a1cd88878da — "本篇承接 01 篇的交接载荷，回到镜像自身的地址身份"
- §Ch1 大纲（理论） OK — 依据: fact:fact#F1, fact:fact#F3
- §1.0 RESOLVED — F-281d202b9bcc — "J1 平移一致（同一组可加载段 `vaddr − paddr` 相等）"
- §1.1 RESOLVED — F-0ce12943ab30 — "`minix3/sys/lib/libsa/loadfile_elf32.c:loadfile`、`minix3/minix/kernel/arch/i386/pre_init.c:pre_init`"
- §Ch2 大纲（C 源码分析） RESOLVED — F-4f991e6d8358 — "本章覆盖 §2.1–§2.4 与 §2.7"
- §2.1 RESOLVED — F-fb6e6174e787 — "`_kern_phys_base = 0x00400000`、`_kern_vir_base = 0xF0400000`"
- §2.2 RESOLVED — F-63e797eca701 — "`%eax` 放 `MULTIBOOT_INFO_MAGIC`（`0x2BADB002`）"
- §2.3 RESOLVED — F-7c103aa72c54 — "④ `head.S` 末段换到 `k_initial_stktop` 并跳 `kmain`"
- §2.3 OPEN — 依据: fact:fact#F3
- §2.4 OK — 依据: fact:fact#F4
- §2.7 RESOLVED — F-cf46811815d4 — "x86-32 `head.S` 把 `%ebx`/`%eax` 压栈后 `call pre_init`"
- §Ch3（不在本篇） OK — 依据: scope:scope#越界检查

## Probes
- 前置缺口: §1.0 的 J2 在 Ch1 没有可核对锚点，跨距靠 §2.1 的 kernel.lds、栈靠 §2.3 的 k_initial_stktop，读者要到 Ch2 才能验证。
- 最强结构风险: §2.3 ① 的恒等映射范围不明；之所以仍不判 H1：②–④ 给了映射长度来源（_kern_size）、开分页次序与换栈目标（k_initial_stktop → kmain），控制流主干可重建，缺的是①的覆盖面。
- 结构判定: 节序成立（§2.1 链接 → §2.2 入口 → §2.3 运行期 → §2.4 装载回指 §2.1 → §2.7 对照）；§2.4 时间上早于 §2.2/§2.3，但只依赖已讲的 §2.1 AT()，无依赖倒置。

SUBAGENT WORK END
