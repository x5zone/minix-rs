<!-- wf5 {"body_sha": "9b9d7f6f677be40da3036265b5e6d3bd885007d0272f51adf5cadaeb601046d5", "commit": "0b0e1833f42664ed475bc139ce1c1ddb5e210043", "dispatch": "ses_wf502higheoutline13reader9c57af2605cd", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r13-7f1c6802/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r13", "rules": "bd09d2a4b7ff84ca", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
- [P1] §2.3 — 换栈与跳转段先用 `_kern_size` 覆盖与“换栈后不缺页”前提，而 `pg_identity`/`pg_mapkernel` 的建表与开分页次序要到 §2.4 才给，依赖出现在使用之后 — 把 §2.4 的建表/开分页提前到 §2.3 之前，或把 §2.3 的换栈与 `call kmain` 移到 §2.4 之后，并同步 §Ch2 首段节序与跨节指路 — 依据: §2.3, §2.4, §1.0
- [P1] §2.1 — 本节靠 `.text` 的 `AT(ADDR(.text) - _kern_offset)` 与 `.unpaged_*` 分组兑现“能核对符号值与物理摆放的对账”，但代码锚点只列三个基址符号、缺 `kernel.lds:SECTIONS`，锚点不支持该节学会什么 — 在代码锚点补 `minix3/minix/kernel/arch/i386/kernel.lds:SECTIONS`（一并覆盖 `_kern_size`/`_end` 定义） — 依据: §2.1, fact:fact#F1
- [P2] §2.7 — ARM32 入口序列漏掉 `ldr r2, =_C_LABEL(kmain)`，导致 `bx r2` 的跳转目标没有来源，读者无法据此复述换栈跳转差异 — 在 `push {r1}` 后补 `ldr r2, =_C_LABEL(kmain)` 再 `bx r2` — 依据: §2.7, §2.3
- [P2] §1.1 — 学会什么要求标出地址来源（VMA/LMA、映射后地址、入口 SP/PC），但 VMA/LMA 未在 §1.1 定义，LMA 直到 §2.2 教学要点才出现，术语候选也未收 — 在 §1.1 讲什么或术语候选补 VMA（链接虚拟地址）/LMA（装载物理地址）的首次定义 — 依据: §1.1, §2.2
- [P3] §1.0 — J2 说引导栈“落点见 §2.4”，但 §2.4 只讲建表与开分页，栈在 `.bss`/`_kern_size` 覆盖中的落点在 §2.3 — 把该处指路改为 §2.3（映射长度仍指 §2.4） — 依据: §1.0, §2.3, §2.4
- [P3] §2.4 — `_kern_size`/`_end` 处写“见 §2.1”，而 §2.1 教学要点把它们“归 §2.4”，两节互相指路 — 去掉“见 §2.1”或明确把 `_kern_size`/`_end` 定义归入其中一节并改指路 — 依据: §2.4, §2.1

## Verdicts
- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — §本质 / 大纲原则, §构件声明, scope:scope#本篇主线, scope:scope#越界检查, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §本质 / 大纲原则 OK — §构件声明, §Ch1 大纲（理论）, scope:scope#本篇主线, fact:fact#F1, fact:fact#F3
- §构件声明 OK — §本质 / 大纲原则, §1.2, §2.8, scope:scope#越界检查
- §Ch1 大纲（理论） OK — §1.0, §1.1, §1.2, fact:fact#F1, fact:fact#F2, fact:fact#F3
- §1.0 OK — §1.0, fact:fact#F1, fact:fact#F3, scope:scope#本篇主线
- §1.1 OPEN — 依据: §1.1, §2.2, fact:fact#F2
- §1.2 OK — §1.0, §1.1, fact:fact#F1, fact:fact#F2, fact:fact#F3
- §Ch2 大纲（C 源码分析） OK — §2.1, §2.2, §2.3, §2.4, §2.7, §2.8, scope:scope#本篇主线
- §2.1 OPEN — 依据: §2.1, fact:fact#F1
- §2.2 OK — §2.2, §2.1, fact:fact#F1, fact:fact#F4
- §2.3 OPEN — 依据: §2.3, §2.4, §1.0
- §2.4 OK — §2.4, §2.1, fact:fact#F1, fact:fact#F3
- §2.7 OPEN — 依据: §2.7, §2.3
- §2.8 OK — §2.1, §2.2, §2.3, §2.4, §2.7, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §Ch3（不在本篇） OK — §构件声明, scope:scope#越界检查, scope:scope#排除范围

## Probes
- 盲重建: 从本质与知识点清单可重建为 Ch1 四时刻总纲（§1.0–§1.2），再到 Ch2 链接 §2.1 → 装载 §2.2 → 运行期映射/开分页 → 换栈跳转 → ARM32 对照 §2.7 → 回收 §2.8。
- 盲重建分歧: 实际节序把 §2.3 放在 §2.4 前，但换栈“不缺页”所依赖的高半映射与 `_kern_size` 覆盖要到 §2.4 才给。
- 依赖边: 检验 Ch1.1 → Ch2.1（VMA 与 `_kern_offset` 对账成立）、Ch2.2 → Ch2.1（`AT()` 对账成立）、Ch2.3 → Ch2.4（依赖成立但目标在源节之后）。
- 大纲读者问句: §2.3 读到这里我以为已经知道哪些内存已映射、`_kern_size` 覆盖到哪里，但答案在 §2.4。
- 越界检查: 未发现越界：未展开 01 篇交接载荷与 07 篇 Direct Map 机制，失败对照只指向 Ch3，riscv64 仅标注示意。
- 结构判定: 构件声明四项通过；Ch2 节序存在 §2.3→§2.4 依赖后置，§2.1 锚点缺 `SECTIONS`，§2.7 少 `ldr r2`，§1.1 缺 VMA/LMA 定义。

SUBAGENT WORK END
