<!-- wf5 {"body_sha": "2ec60694b0f30367aacb13e4a857b3a89d64f92f8d43e8e1fee8a52f5594bdff", "commit": "8071c3d7f03bc1aef081246e6432315fb865288c", "dispatch": "ses_wf502higheoutline02readerc290032e6406", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r02-821b2dad/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r02", "rules": "cfea16e1578182cf", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
- [P2] §2.2 — 讲什么与学会什么含「pre_init 断言魔术值不符即失败」，但本节代码锚点只有 `head.S:multiboot_init`；断言在 `pre_init.c:pre_init`，且 pre_init 到 §2.3 才展开，读者在此核对不了失败形态。 — 最小修法：§2.2 补 `minix3/minix/kernel/arch/i386/pre_init.c:pre_init` 锚点，或句末写「失败形态见 §2.3」。 — 依据: §02-higher-half-kernel — Ch1&&Ch2 大纲, fact:fact#F2
- [P2] §2.7 — 三架构总结行称「§1.1/§2.1–§2.4/§2.7 对照 x86-32 与 ARM32 两条真实路径」，并把「链接与装载双基址」「恒等映射到高半的控制流」也列为对照语义，但 §2.1–§2.4 只有 x86-32 事实，ARM32 仅在 §2.7 的入口寄存器出现。 — 最小修法：总结行收窄为入口寄存器与栈的 ARM32 对照（其余标 x86-32 事实），或在 §2.1/§2.3/§2.4 补 ARM32 同构锚点。 — 依据: §02-higher-half-kernel — Ch1&&Ch2 大纲, fact:fact#F1, fact:fact#F3

## Verdicts
- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — 对照 §本质 / 大纲原则, scope:scope#本篇主线, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §本质 / 大纲原则 RESOLVED — F-0d4754148464 — "x86-32 与 ARM32 两条真实路径的布局与进入机制各异，riscv64 只作示意"
- §构件声明 OK — 对照 §02-higher-half-kernel — Ch1&&Ch2 大纲, §本质 / 大纲原则
- §Ch1 大纲（理论） OK — 对照 §1.0, §1.1
- §1.0 RESOLVED — F-2b3717bae75c — "范围边界：本篇不重复 01 篇的交接载荷机制；Direct Map 归 07 篇，本篇只在接口处给指针。"
- §1.0 RESOLVED — F-a4e3a4087a87 — "J1 平移一致（同一组可加载段 `vaddr − paddr` 相等）、J2 跨距与粒度（镜像跨距对齐与引导栈落末段）、J3 映射先于进入（进入高半前取指、栈、数据已映射）、J4 换栈与跳转成对且不返回"
- §1.1 RESOLVED — F-8e7b668b2b3f — "第三、四态怎么建立见 §2.3"
- §Ch2 大纲（C 源码分析） RESOLVED — F-7ff17849880b — "（本章覆盖 §2.1–§2.4 与 §2.7；装载侧见 §2.4。）"
- §2.1 OK — 对照 fact:fact#F1
- §2.2 OPEN — 依据: fact:fact#F2（失败形态无本节锚点）
- §2.3 RESOLVED — F-bdbc4677aecb — "③ 映射先于 `vm_enable_paging` 开分页；④ `head.S` 末段换到 `k_initial_stktop` 并跳 `kmain`"
- §2.4 OK — 对照 fact:fact#F4
- §2.7 RESOLVED — F-9913de4c8830 — "§2.5–§2.6 不设节，本章对照节沿用 §2.7"
- §2.7 RESOLVED — F-bb84348825e9 — "riscv64 仅作示意，不展开移植细节"
- §2.7 OPEN — 依据: fact:fact#F1, fact:fact#F3（三架构总结行超出本节内容）
- §Ch3（不在本篇） OK — 对照 scope:scope#越界检查

## Probes
- 盲重建: 与大纲一致到章级；检验的依赖边 §2.1 → §2.4（AT() 先于 p_paddr 对账）与 §2.2 → §2.3（入口寄存器先于换栈控制流）均成立。
- 节序对比: 我的重建顺序是 §2.1 → §2.4 → §2.2 → §2.3，实际为 §2.1 → §2.2 → §2.3 → §2.4；分叉后果仅是 §2.4 的 p_paddr 对账延后，而 §2.4 只依赖 §2.1，无阻断。
- 读者问句 §1.0: J2 的「跨距对齐」落到 §2.1 的 ldscript 还是 §2.3 的映射长度？建议正文点名一处。
- 读者问句 §1.1: 第三、四态怎么建立？§1.1 已指路 §2.3，依赖有交代。
- 读者问句 §2.4: p_paddr 与 AT() 怎么对账？§2.1 在前，依赖满足。
- 读者问句 §2.7: riscv64 细节？只在示意句出现，不展开。
- 越界: 无；01 篇交接载荷与 Direct Map 只给指针（§1.0/§2.2/§2.3），失败对照只在 Ch3。

SUBAGENT WORK END
