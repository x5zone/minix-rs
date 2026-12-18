<!-- wf5 {"body_sha": "fe9d69cad1808f83081ae5e6e275b85766fad2cd8a6f170bb775f84106c36b14", "commit": "4771337a52a48eaeece3454a7d7bccf897e64b78", "dispatch": "ses_wf502higheoutline07instruda0040ef5071", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r07-2dd644f5/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r07", "rules": "cfea16e1578182cf", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
- [P2] §2.1 — §1.0 的 J1 写明「高半组与 unpaged 组各自组内一致，分组见 §2.1」，但本节只走 `.text` 的 `AT()` 对账，没有讲 `.unpaged_*` 段组（在 `. += _kern_offset` 之前，`vaddr − paddr = 0`）与其余段（偏移之后，`vaddr − paddr = _kern_offset`）的分界，「unpaged 组」成为只在 §1.0 出现一次的悬空概念。 — 最小修法：在 §2.1 的讲什么里补这两组的分界与各自平移值，并把 `minix3/minix/kernel/arch/i386/kernel.lds:__k_unpaged__kern_unpaged_start` 与 `__k_unpaged__kern_unpaged_end` 加入代码锚点。 — 依据: §1.0, fact:fact#F1
- [P3] §2.3 — 讲什么新增的「`k_initial_stack` 定义在 `mpx.S` 的 `.bss`」是没有对应锚点的事实断言。 — 最小修法：把 `minix3/minix/kernel/arch/i386/mpx.S:k_initial_stack` 加入 §2.3 代码锚点。 — 依据: §2.3, fact:fact#F3

## Verdicts
- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — 依据: scope:scope#本篇主线, fact:fact#F1, fact:fact#F3
- §本质 / 大纲原则 OK — 依据: §02-higher-half-kernel — Ch1&&Ch2 大纲, scope:scope#本篇主线
- §构件声明 OK — 依据: §02-higher-half-kernel — Ch1&&Ch2 大纲, §本质 / 大纲原则
- §Ch1 大纲（理论） OK — 依据: §02-higher-half-kernel — Ch1&&Ch2 大纲, fact:fact#F1
- §1.0 RESOLVED — F-f781f756d0d9 — "界定四时刻与 J1–J4 四条对账不变量"
- §1.1 OK — 依据: §Ch1 大纲（理论）, fact:fact#F1
- §Ch2 大纲（C 源码分析） OK — 依据: §02-higher-half-kernel — Ch1&&Ch2 大纲, fact:fact#F3
- §2.1 OPEN — 依据: §1.0, fact:fact#F1
- §2.2 OK — 依据: §Ch2 大纲（C 源码分析）, fact:fact#F2
- §2.3 RESOLVED — F-ba5f320c24da — "该栈 `k_initial_stack` 定义在 `mpx.S` 的 `.bss`，位于 `_kern_size` 覆盖的末段，换栈后不缺页"
- §2.4 OK — 依据: §02-higher-half-kernel — Ch1&&Ch2 大纲, fact:fact#F4
- §2.7 OK — 依据: scope:scope#本篇主线, §2.2, §2.3
- §Ch3（不在本篇） OK — 依据: scope:scope#越界检查, §构件声明

## Probes
- 前置缺口: §2.7 讲 ARM32 以 `r0`/`r1` 传 `argc`/`argv` 给 `pre_init`，但该节代码锚点只有 `head.S`；参数语义目前只能由调用约定补足。
- 最强结构风险: §2.3 一节同时承担 J2/J3/J4 三条不变量与两类失败形态，读者要并行保持映射长度、开分页次序与换栈；仍判可读，因为①–④编号给了固定顺序，每步都有函数锚点。
- 可删句: §2.7 开头的「riscv64 仅作示意，不展开移植细节」与同节末句、三架构行重复；因作者边界要求明示示意，保留。
- 回读: §2.3 的 J3 只标在③开分页，④换栈处的映射前提由 J2 的「换栈后不缺页」承担；正文展开时需说明 J3 是否也覆盖栈与数据。

SUBAGENT WORK END
