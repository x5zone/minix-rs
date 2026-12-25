<!-- wf5 {"body_sha": "e52bdd27ce797b128ad7e2f11576a85d61fd123487c5b654007de434a63ffb82", "commit": "42f288cab45a0a90297572e799faa69b98dc4b74", "dispatch": "ses_wf502higheoutline16instrua44c194d8f34", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r16-0372ab7f/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r16", "rules": "bd09d2a4b7ff84ca", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
- [P3] §1.0 — 概念引入顺序：J1 先用「高半组」「unpaged 组」与 `vaddr − paddr`，而高半/VMA/LMA 的定义在 §1.1、分组在 §2.1，首次出现处未让读者认识这些术语 — 在 §1.0 首次出现处加一句括注（如「高半＝内核链接后的高地址虚拟区间；unpaged＝不参与高半平移的段组」），或把 §1.1 的高半/VMA/LMA 定义前移到 §1.0 — 依据: §1.0, §1.1, §2.1
- [P3] §2.3 — 锚点覆盖：代码锚点未列定义 `_kern_size` 的 `kernel.lds`，与「学会什么」要求「指出映射长度来源」不闭合（§2.1 已把 `_kern_size`/`_end` 归 §2.3） — 在 §2.3 代码锚点补 `minix3/minix/kernel/arch/i386/kernel.lds:_kern_size`（可连同 `_end`） — 依据: §2.3, §2.1, fact:fact#F1

## Verdicts
- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — 依据: §本质 / 大纲原则, §构件声明, scope:scope#本篇主线
- §本质 / 大纲原则 OK — 依据: §本质 / 大纲原则, scope:scope#本篇主线, scope:scope#越界检查
- §构件声明 OK — 依据: §构件声明, §本质 / 大纲原则, scope:scope#越界检查
- §Ch1 大纲（理论） OK — 依据: §Ch1 大纲（理论）, §1.0, §1.1, §1.2
- §1.0 OK — 依据: §1.0, §1.1, §2.1, fact:fact#F1
- §1.1 OK — 依据: §1.1, §2.1, §2.2, §2.3, §2.4
- §1.2 OK — 依据: §1.2, §1.1, fact:fact#F1, fact:fact#F3
- §Ch2 大纲（C 源码分析） OK — 依据: §Ch2 大纲（C 源码分析）, §2.1, §2.2, §2.3, §2.4, §2.7, §2.8
- §2.1 OK — 依据: §2.1, §1.0, fact:fact#F1
- §2.2 OK — 依据: §2.2, §2.1, fact:fact#F4
- §2.3 OK — 依据: §2.3, §2.1, §2.4, fact:fact#F1, fact:fact#F3
- §2.4 OK — 依据: §2.4, §2.3, fact:fact#F2, fact:fact#F3
- §2.7 OK — 依据: §2.7, §2.3, §2.4, scope:scope#越界检查
- §2.8 OK — 依据: §2.8, §2.1, §2.2, §2.3, §2.4, §2.7
- §Ch3（不在本篇） OK — 依据: §Ch3（不在本篇）, §构件声明, scope:scope#越界检查

## Probes
- 前置缺口: §1.0 的 J1 先使用「高半组」「unpaged 组」与 vaddr−paddr，而高半/VMA/LMA 的定义在 §1.1、分组在 §2.1，读者需读到后文才能完全对号。
- 最强结构风险: §2.3/§2.4 的失败形态分别落在 J3（映射先于开分页）与入口魔术值上，J2 跨距/粒度与 J4 换栈跳转自身未单列失败形态；仍成立因为 §1.0 已把 J2/J4 写成可核对不变量，§2.3/§2.4 给出具体代码（`_kern_size` 按 4MB 大页、换栈后 `push`/`call`）与边界（栈落点见 §2.4、KernelInfo 归 01 篇），读者能据此判断失败。
- 结构判定: 依赖边 §1.1→§2.1→§2.2→§2.3→§2.4→§2.7→§2.8 顺序成立；§1.2/§2.8 明确章末掌握物，未见悬空核心概念。
- 三架构检查: §2.7 与文末「三架构」行均写明「实现各异、语义同一」；riscv64 只标示意，未出现 Ch3/Rust 路径命名或 os/ 锚点。
- 章末掌握物: §1.2 要求复述四时刻/J1–J4/展开位置，§2.8 要求按四时刻说出 C 源位置与不变量落点，可检查。
- 教学深度: §2.1–§2.4 均给具体代码构造（AT()、LOADADDR 掩码、4MB 大页、换栈指令）与失败形态，非只列结论。

SUBAGENT WORK END
