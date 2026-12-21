<!-- wf5 {"body_sha": "1517f06678f2eebb2fdc55abac09170a1dd5e4de09f95954de79bdf4647e2b39", "commit": "62f540b892bc0c3d8dcfc5691a806067685914b7", "dispatch": "ses_wf502higheoutline02editor2ee7697924f1", "reads": {"prompt/briefs/editor-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch34/r02-f84866ff/editor-outline.prompt.md": 1.0}, "role": "editor-outline", "round": "r02", "rules": "96a31eba71f10e3f", "unit": "outline-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §3.3 — 教学要点「先推公式，再用未对齐反例说明 2 MiB 收口」与 §3.5 的同一句重复，而「讲什么」已经把跨距失败推给 §3.5，节界因此不清。 — 最小修法：§3.3 只保留 `kern_virt_base + kern_size` 推导与「为何不能只靠符号」，未对齐反例和 2 MiB 收口全部归 §3.5。 — 依据: §02-higher-half-kernel — Ch3&&Ch4 大纲, §本质 / 大纲原则
- [P2] §3.5 — 「三份 `.ld` 的 ASSERT」只给 `aarch64.ld:__image_end` 与 `riscv64.ld:__image_end` 两个锚点，x86_64 没有对应锚点，读者无法核对「三份」同判。 — 最小修法：补 `x86_64.ld` 的对应 ASSERT 符号锚点，或把主张缩到已给的两份并说明第三份同判。 — 依据: §02-higher-half-kernel — Ch3&&Ch4 大纲, code:§Ch2. 四条不变量
- [P2] §3.6/3.7/3.8 映射与跳转契约 — Ch3 的范围声明写「本章覆盖 M-1–M-11」，本节只点名 M-10/M-11（教学要点也只列 M-5/M-10/M-11），M-7/M-8/M-9 没有落点，尤其 M-9 的 riscv64 条件 delta 无处裁决。 — 最小修法：逐条补 M-7/M-8/M-9 的落点，或把 M-9 明确交给 §4.3/4.4 并说明为何不在设计章裁决。 — 依据: §02-higher-half-kernel — Ch3&&Ch4 大纲, code:§Ch3. 决策清单
- [P2] §4.1/4.2 脚本落地与 ELF 摆放 — 把 `KERN_SIZE` 与 `__image_end` 的 ASSERT 列为「运行时读值」的示例，但 ASSERT 是链接期上界兜底，§3.5 已讲设计，本节应讲 ELF 摆放的运行时符号对账。 — 最小修法：删去 ASSERT 例子，只留 `kernel_boot_stack_top == __bss_end` 等运行时读值；链接期 ASSERT 归 §3.5。 — 依据: code:§Ch2. 四条不变量, §02-higher-half-kernel — Ch3&&Ch4 大纲
- [P2] §4.3/4.4 建根与成对跳转 — 「讲什么」承诺三架构 `HigherHalf` 换栈跳转，代码锚点却只有 x86_64 的 `jump_to_kmain`，aarch64/riscv64 的差异无法核对。 — 最小修法：补 aarch64、riscv64 的对应跳转锚点，或把三架构对照收回共同 trait 并说明差异由哪份证据支撑。 — 依据: code:§Ch3. 决策清单, §02-higher-half-kernel — Ch3&&Ch4 大纲
- [P2] §4.5/4.6 完整路径与 C 对照 — 标题与「讲什么」要给「从装载到 kmain」的完整路径和三架构语义同一，锚点却全是 C 侧（`head.S`、`pre_init`），Rust 路径没有一个可核锚点。 — 最小修法：补装载、建根/开分页、换栈跳转各一个 Rust 锚点，或把本节明确缩成纯 C 对照并把完整路径结论收回。 — 依据: fact:fact#F3, code:§Ch4. 衔接声明

## Verdicts
- §02-higher-half-kernel — Ch3&&Ch4 大纲 OK — 对照 §02-higher-half-kernel — Ch3&&Ch4 大纲, §本质 / 大纲原则
- §本质 / 大纲原则 OK — 对照 §本质 / 大纲原则, code:§Ch2. 四条不变量
- §Ch3 大纲（Rust 设计决策） OK — 对照 §Ch3 大纲（Rust 设计决策）, code:§Ch3. 决策清单
- §3.1 OK — 对照 §3.1, code:§Ch3. 决策清单, fact:fact#F1
- §3.2 OK — 对照 §3.2, code:§Ch3. 决策清单, fact:fact#F4
- §3.3 OPEN — 依据: §02-higher-half-kernel — Ch3&&Ch4 大纲
- §3.4 OK — 对照 §3.4, code:§Ch3. 决策清单
- §3.5 OPEN — 依据: §02-higher-half-kernel — Ch3&&Ch4 大纲, code:§Ch2. 四条不变量
- §3.6/3.7/3.8 映射与跳转契约 OPEN — 依据: §02-higher-half-kernel — Ch3&&Ch4 大纲, code:§Ch3. 决策清单
- §Ch4 大纲（实现详解） OK — 对照 §Ch4 大纲（实现详解）, code:§Ch4. 衔接声明
- §4.1/4.2 脚本落地与 ELF 摆放 OPEN — 依据: code:§Ch2. 四条不变量, §02-higher-half-kernel — Ch3&&Ch4 大纲
- §4.3/4.4 建根与成对跳转 OPEN — 依据: code:§Ch3. 决策清单, §02-higher-half-kernel — Ch3&&Ch4 大纲
- §4.5/4.6 完整路径与 C 对照 OPEN — 依据: fact:fact#F3, code:§Ch4. 衔接声明
- §构件声明 RESOLVED — F-38a3376f9634 — "装载地址 LMA：区分 VMA 与 LMA 才能读 AT()"

## Probes
- 结构冗余: §3.3 与 §3.5 的教学要点都落到「未对齐反例」，已在 Findings 中作为 §3.3 的 P2 单列。

SUBAGENT WORK END
