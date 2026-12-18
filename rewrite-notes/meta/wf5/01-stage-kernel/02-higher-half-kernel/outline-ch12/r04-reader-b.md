<!-- wf5 {"body_sha": "c0655fa9a2961f28d67063dc95ed91dc1de01b0ec6f7f1e16e6fc5ec8989cc71", "commit": "5532da131a6f8d9c463e6e6238450c0af9119209", "dispatch": "ses_wf502higheoutline04reader6f42d9cdef2a", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r04-e0caca09/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r04", "rules": "cfea16e1578182cf", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
- [P2] §2.4 — 讲什么把读入目标写成裸 `p_vaddr`，但 x86 的 `READ` 展开为 `LOADADDR(p_vaddr)`＝`(p_vaddr & 0x07ffffff) + offset`（正常路径 offset=0），掩码后的值才等于 `p_paddr`，这一步正是与 `AT()` 对账的桥。 — §2.4 讲什么补一句掩码关系，代码锚点补 `minix3/sys/arch/x86/include/loadfile_machdep.h:LOADADDR`。 — 依据: fact:fact#F4, §2.1
- [P3] §本质 / 大纲原则 — 本质句称 x86-32 与 ARM32 的「布局与进入机制」各异、两条真实路径都要回答 J1–J4，但 §2.7 只对照入口寄存器与栈，ARM32 的布局与 J1/J2 落点没有下文。 — 把本质句收窄为「进入机制各异」，或在 §2.7 补一句两架构 kernel.lds 同构（双基址 + AT() + 高半，仅物理基址不同）并点明同语义。 — 依据: §02-higher-half-kernel — Ch1&&Ch2 大纲, §本质 / 大纲原则
- [P3] §1.1 — 四时刻按「链接→装载→运行期→入口」列举，Ch2 节序却是 §2.1→§2.2→§2.3→§2.4（链接→入口→运行期→装载），且前两个时刻没有像第三、四时刻那样给出展开位置。 — 前两个时刻分别补「（§2.1）」「（§2.4）」，并在教学要点说明 Ch2 的排序依据（进入路径优先、装载侧单列）。 — 依据: §Ch1 大纲（理论）, §Ch2 大纲（C 源码分析）
- [P3] §2.1 — 本节讲双基址与 `AT()`，代码锚点只有 `_kern_phys_base`。 — 补 `_kern_vir_base`、`_kern_offset` 两个锚点（`AT()` 在 kernel.lds 的 SECTIONS 内）。 — 依据: fact:fact#F1
- [P3] §2.7 — 「学会什么」只写「能点明『实现各异、语义同一』」，是口号而不是可检查的学习结果。 — 改成能说出 x86-32（`%eax` 魔术值、`%ebx` 信息指针）与 ARM32（`r0`/`r1` 即 argc/argv）各自怎么传参，并指出共同语义（`pre_init` 返回 kinfo、交给 `kmain`）。 — 依据: §本质 / 大纲原则, §2.7

## Verdicts
- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — scope:scope#本篇主线, §本质 / 大纲原则
- §本质 / 大纲原则 OK — §02-higher-half-kernel — Ch1&&Ch2 大纲, §本质 / 大纲原则
- §构件声明 OK — scope:scope#越界检查, §Ch3（不在本篇）
- §Ch1 大纲（理论） OK — §1.0, §1.1
- §1.0 OK — scope:scope#本篇主线
- §1.1 OK — fact:fact#F1
- §Ch2 大纲（C 源码分析） OK — §2.1, §2.4
- §2.1 OK — fact:fact#F1
- §2.2 OK — fact:fact#F2
- §2.3 OK — fact:fact#F3
- §2.4 OPEN — 依据: fact:fact#F4, §2.1
- §2.7 OK — fact:fact#F2, §本质 / 大纲原则
- §Ch3（不在本篇） OK — scope:scope#越界检查

## Probes
- 盲重建: 只给本质与各节知识点清单，我会重建为「范围与 J1–J4 → 四时刻身份 → C 侧事实（链接、入口、运行期、装载）→ 三架构对照」。
- 依赖边: 实际检验 §2.1 → §2.4（`AT()` 的链接侧对账先于 `p_vaddr/p_paddr` 的装载侧）；另检 §1.0 → §1.1、§2.2 → §2.3 均成立。
- 节序对比: §2.4（装载）排在 §2.2/§2.3 之后不违反任何依赖边，§2.4 只依赖 §2.1；分叉后果仅是 §1.1 的列举顺序与 Ch2 节序不一致。
- 盲重建分歧: §2.4 的实际位置与 §1.1 四时刻的列举顺序相反（装载第二却排最后），但不是依赖倒置。
- 构件声明判定: 章首句给了章角色、小结理由可核对、术语四项对全篇必要、失败对照只在 Ch3；Ch2 各节「失败形态」按概念反例理解，不算失败对照。
- 结构判定: 无依赖倒置、无越界；最强结构风险是 §2.4 的 `p_paddr` 对账缺 `LOADADDR` 掩码（P2），其余为 P3。
- 大纲读者问句: §2.3 的恒等映射是为哪段代码保留（pre_init 自身在未分页段运行）？若属 01 篇的 bootstrap 资源，建议一句指路。
- 越界: 无；01 篇交接载荷与 07 篇 Direct Map 都只留接口指针，riscv64 均标「示意」，未见 Ch3/Rust 侧命名或 os/ 锚点。

SUBAGENT WORK END
