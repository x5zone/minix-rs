<!-- wf5 {"body_sha": "99796000a65d23151cde796ddccf7d2d3fc9d1ccbd159dde98a1687c9a56e8bf", "commit": "4590151d309084cbd418462eea6001290da5c87f", "dispatch": "ses_wf502higheoutline06instru4306c8bd3ee2", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r06-1761d9ad/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r06", "rules": "cfea16e1578182cf", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
- [P2] §1.0 — 一段里连续定义 J1–J4，并同时引用 `_kern_offset`、`_kern_size`、`k_initial_stktop` 三个到 §2.1/§2.3 才出现的符号，读者在进入 §1.1 前要同时保持四个不变量和三个未讲符号，工作记忆负荷偏高。 — 最小修法：拆成四条（或一张表），每条先给一句不带符号的不变量陈述，符号值统一加「（见 §2.1/§2.3）」回指。 — 依据: fact:fact#F1, §1.0, §2.1
- [P2] §2.3 — J2 的「引导栈 `k_initial_stktop` 落在被映射的末段，换栈后不缺页」在本节只写了换栈目标，没有说明该栈位于 `_kern_size` 覆盖范围内（`k_initial_stack` 定义在 `mpx.S` 的 `.bss`），而 §1.0 声称其 C 落点在 §2.3，读者无法在该节核对。 — 最小修法：§2.3 补一句「`k_initial_stack` 位于 `.bss`，`_kern_size` 覆盖到 `.bss` 末」，并把 `minix3/minix/kernel/arch/i386/mpx.S:k_initial_stack` 加入代码锚点。 — 依据: fact:fact#F3, §1.0, §2.3

## Verdicts
- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — 依据: scope:scope#本篇主线, scope:scope#越界检查, fact:fact#F1
- §本质 / 大纲原则 OK — 依据: scope:scope#本篇主线, fact:fact#F3
- §构件声明 OK — 依据: §Ch1 大纲（理论）, §Ch2 大纲（C 源码分析）, §Ch3（不在本篇）
- §Ch1 大纲（理论） OK — 依据: scope:scope#本篇主线, §1.0, §1.1
- §1.0 OPEN — 依据: fact:fact#F1, §2.1
- §1.1 OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §Ch2 大纲（C 源码分析） OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §2.1 OK — 依据: fact:fact#F1, §1.0
- §2.2 OK — 依据: fact:fact#F2, §2.3
- §2.3 OPEN — 依据: fact:fact#F3, §1.0
- §2.4 OK — 依据: fact:fact#F4, §2.1
- §2.7 OK — 依据: scope:scope#本篇主线, §2.2, §2.3
- §Ch3（不在本篇） OK — 依据: scope:scope#越界检查, §构件声明

## Probes
- 前置缺口: §2.7 讲 ARM32 以 `r0`/`r1` 传 `argc`/`argv` 给 `pre_init`，但该节代码锚点只有 `head.S`；参数语义目前只能由调用约定补足。
- 最强结构风险: §2.4 的掩码等式 `(p_vaddr & 0x07ffffff) + offset = p_paddr` 只给结论；仍判 OK，因为 §2.1 已用 `AT()` 走过链接/装载对账，且该等式可代入 `_kern_offset = 0xF0000000` 做数值核对。
- 可删句: §2.7 开头的「riscv64 仅作示意，不展开移植细节」与讲什么末句、三架构行重复；因作者边界要求明示示意，保留不删。

SUBAGENT WORK END
