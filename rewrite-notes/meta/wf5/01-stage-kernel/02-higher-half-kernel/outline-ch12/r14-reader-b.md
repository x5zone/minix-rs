<!-- wf5 {"body_sha": "d52dac89ee72db8484354c4a64d50166dfffab79b3fc282f95ef18940b88082d", "commit": "0811761e2924aa78537a585959ff973069819484", "dispatch": "ses_wf502higheoutline14reader12c1700369a3", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r14-d53cdc03/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r14", "rules": "bd09d2a4b7ff84ca", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
- [P1] §2.3 — F-caa94ea943ec 仍成立：换栈与 `call kmain` 仍排在 §2.4 的 `pg_identity`/`pg_mapkernel` 建表与开分页次序之前，修复只改措辞未调整节序，依赖仍出现在使用之后（H1） — 把 §2.4 的建表/开分页提前到 §2.3 之前，或把 §2.3 的换栈与 `call kmain` 移到 §2.4 之后，并同步 §Ch2 首段节序与跨节指路 — 依据: scope:scope#本篇主线, fact:fact#F3
- [P2] §2.3 — 「定义在 `mpx.S` 的 `.bss`（段归属证据见 §2.5）」指向本大纲不存在的 §2.5，读者无法按指路核对 `k_initial_stack` 的 `.bss` 归属 — 把该括注改指实际承载证据的节（§2.3 的 `mpx.S:k_initial_stack` 锚点与 §2.1 的 `kernel.lds:SECTIONS`，或 §2.4 的 `_kern_size`/`_end`），或删去 — 依据: fact:fact#F1, scope:scope#本篇主线
- [P2] §2.4 — 「栈落点见 §2.3/§2.5」中的 §2.5 在本大纲不存在，J2 的栈落点指路断链 — 删去 §2.5，或改为 §2.3 与 §2.1（`kernel.lds:SECTIONS`） — 依据: fact:fact#F1, fact:fact#F3
- [P2] §1.0 — 「学会什么」要求「能复述四时刻与 J1–J4」，但本节只界定问题与 J1–J4、四时刻明说在 §1.1 才展开，学习目标超出本节讲授内容 — 把 §1.0 的「学会什么」收回到问题边界与 J1–J4（如「能复述 J1–J4 并说出本篇不覆盖的 01/07 范围」），四时刻复述留给 §1.1/§1.2 — 依据: §1.0, §1.1

## Verdicts
- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — §02-higher-half-kernel — Ch1&&Ch2 大纲, §本质 / 大纲原则, scope:scope#本篇主线
- §本质 / 大纲原则 OK — §02-higher-half-kernel — Ch1&&Ch2 大纲, §本质 / 大纲原则, scope:scope#本篇主线
- §构件声明 OK — §02-higher-half-kernel — Ch1&&Ch2 大纲, §本质 / 大纲原则, fact:fact#F1
- §Ch1 大纲（理论） OK — §02-higher-half-kernel — Ch1&&Ch2 大纲, §本质 / 大纲原则, scope:scope#本篇主线
- §1.0 OPEN — 依据: §1.0, §1.1
- §1.1 RESOLVED — F-01f14de297dc — "VMA 指虚拟地址、LMA 指装载地址"
- §1.2 OK — §02-higher-half-kernel — Ch1&&Ch2 大纲, §本质 / 大纲原则, scope:scope#本篇主线
- §Ch2 大纲（C 源码分析） OK — §02-higher-half-kernel — Ch1&&Ch2 大纲, §本质 / 大纲原则, fact:fact#F1
- §2.1 RESOLVED — F-15943b2a80f5 — "minix3/minix/kernel/arch/i386/kernel.lds:SECTIONS"
- §2.2 OK — §02-higher-half-kernel — Ch1&&Ch2 大纲, §本质 / 大纲原则, fact:fact#F4
- §2.3 OPEN — F-caa94ea943ec
- §2.4 OPEN — 依据: fact:fact#F1, scope:scope#本篇主线
- §2.7 RESOLVED — F-1a53648aee88 — "ldr r2, =_C_LABEL(kmain)"
- §2.8 OK — §02-higher-half-kernel — Ch1&&Ch2 大纲, §本质 / 大纲原则, fact:fact#F1
- §Ch3（不在本篇） OK — §02-higher-half-kernel — Ch1&&Ch2 大纲, §本质 / 大纲原则, scope:scope#越界检查

## Probes
- 盲重建: 从本质与知识点清单重建节序为 Ch1 问题→四时刻→小结，Ch2 链接→装载→运行期映射→入口换栈跳转→ARM32 对照→小结；实际 §2.3/§2.4 顺序与之相反。
- 盲重建分歧: Ch2.3/Ch2.4 — 入口换栈跳转依赖建表与开分页次序，实际把 §2.3 放在 §2.4 之前；检验依赖边 Ch2.4 → Ch2.3。
- 大纲读者问句: §1.0 要复述四时刻而四时刻在 §1.1；§2.3 换栈与 call kmain 需 §2.4 的建表与开分页；§2.4 的 §2.5 指路无对应节；§1.0 J2 的映射末段依据实际在 §2.4。
- 越界检查: 未越界；01 篇交接载荷与 07 篇 Direct Map 只留接口指针，无 Ch3 展开、无 os/ 锚点，三架构标明实现各异、语义同一且 riscv64 标示意。
- 结构判定: 最强结构风险是 §2.3 依赖 §2.4 的建表与开分页次序（H1 依赖倒置），未修复，不能判 SOUND。

SUBAGENT WORK END
