<!-- wf5 {"body_sha": "fb286f3bafefd679b891487f706b7ce81da28fddf4fec8ee0f7a278df93bde0a", "commit": "d5837e73d35a31a49af452ddfc6740d64a6b95fe", "dispatch": "ses_wf502higheoutline01instrudd71c36bb69b", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch34/r01-55e4613d/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "outline-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P1] §构件声明 — 术语候选只列「装载地址 LMA；自举根；成对跳转；跨距收口」四个词，没有模板要求的「词：为何」，章首第一句也只写篇级主题（C 与 Rust 的镜像语义）而没有写本章 Ch3 设计 / Ch4 实现的分工，四项声明里两项只是形式填充。最小修法：每个术语补一句为何需要，章首句点名本章在链条中的角色。依据: §构件声明, §本质 / 大纲原则
- [P1] §3.1 — 三类脚本形态没有被命名，也没有具体例子、失败形态与边界，「按谁按装载地址摆放」这句本身读不出分类维度，读者无法完成「判断某形态由谁负责 LMA」。最小修法：把「按谁按装载地址摆放」改成一句可读的划分标准，三形态各给一行（基址常量、VMA 约定、谁写 AT()），并给一个判错的失败形态。依据: §3.1, code:§Ch3. 决策清单
- [P1] §3.2 — 代码锚点指向 `load_segments_into_phys_memory`，它是解析器的消费方；解析器本体是 `minix_elf::segment_iter`/`parse_ehdr`（design M-3 的落点在 minix-elf），锚点不支撑「说出自建解析器的边界」，全节也没有失败形态（输入无对齐保证、错误变体）。最小修法：锚点换到 minix-elf 的解析入口，补一条边界与一条失败。依据: §3.2, code:§Ch3. 决策清单
- [P1] §3.6/3.7/3.8 映射与跳转契约 — 「自举根与映射建立」没有写出 J3 的五步（Step1 恒等 / Step2 内核 / Step2b 仅 aarch64 / Step2c / Step3 enable），M-5（HugePages）、M-10（分配器换手）、M-11（Step 1 窗口与 PDE 标志）在大纲里没有落点，「能说明 J3/J4 如何落地」没有判据。最小修法：按 J3 五步列顺序，并给 M-5/M-10/M-11 各一个落点。依据: §3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- [P1] §4.3/4.4 建根与成对跳转 — 「开分页」没有给出顺序约束的具体步骤与失败形态（J3 的失败落点是开分页后取指 fault），锚点只有 `resume_additive`（建根恢复），不覆盖成对换栈跳转，「能重建从低地址到高半的控制流」缺判据。最小修法：写出 Step1→Step3 的顺序与对应失败，锚点补 `HigherHalf::jump_to_kmain`。依据: §4.3/4.4 建根与成对跳转, code:§Ch2. 四条不变量
- [P2] §Ch3 大纲（Rust 设计决策） — `higher_half.rs` 的文档注释引用「§3.4 and §4.3」，大纲的 Ch3 却没有 §3.4（只有 3.1、3.2、3.3/3.5、3.6/3.7/3.8），正文写出来会留下指向不存在小节的引用。最小修法：恢复 §3.4 或统一改号并说明与代码注释的差异。依据: §Ch3 大纲（Rust 设计决策）, code:§Ch3. 决策清单
- [P2] §3.3/3.5 栈顶派生与跨距收口 — 失败对照只写「在 Ch3.5 展开」，但大纲没有 §3.5 的实质内容，失败形态实际缺席；跨度来源（字面量以 `KERN_SIZE` 为准）与链接期 ASSERT（M-6）也没写，读者只记住「2MiB 对齐」。最小修法：在此写一句失败形态，点明跨度来自 `KERN_SIZE`，并提一句 ASSERT 兜底。依据: §3.3/3.5 栈顶派生与跨距收口, code:§Ch2. 四条不变量
- [P2] §4.1/4.2 脚本落地与 ELF 摆放 — 「能把链接符号对应到运行时读值」没有给出任何具体符号对（如 `kernel_boot_stack_top == __bss_end`、`_kern_size`、`KERN_SIZE`），也没有失败形态。最小修法：列 2–3 个符号→读值对并给一个错配失败。依据: §4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F1
- [P2] §4.5/4.6 完整路径与 C 对照 — 全篇掌握物只有「能点明实现各异、语义同一」一句口号，没有说「同一」的语义是哪几条（J1–J4），也没有完整路径的骨架与失败形态；锚点只有 C 侧 `cstart`，不支撑「从装载到 kmain 的完整调用链」。最小修法：按阶段列路径（装载→建根→跳转→kmain），C 对照给 2–3 个语义点，掌握物写成 J1–J4 清单。依据: §4.5/4.6 完整路径与 C 对照, fact:fact#F3
- [P3] §本质 / 大纲原则 — J1–J4 只在本质处出现，后文只落 J3/J4；J1、J2 没有对应节，读者会找不到它们讲在哪里。最小修法：在 §3.1 标 J1、§3.3/3.5 标 J2。依据: §本质 / 大纲原则, code:§Ch2. 四条不变量

## Verdicts

- §02-higher-half-kernel — Ch3&&Ch4 大纲 OK — §本质 / 大纲原则, code:§Ch1. 核心抽象, code:§Ch2. 四条不变量
- §本质 / 大纲原则 OK — §02-higher-half-kernel — Ch3&&Ch4 大纲, code:§Ch2. 四条不变量
- §构件声明 OPEN — 依据: §构件声明, §本质 / 大纲原则
- §Ch3 大纲（Rust 设计决策） OPEN — 依据: §Ch3 大纲（Rust 设计决策）, code:§Ch3. 决策清单
- §3.1 OPEN — 依据: §3.1, code:§Ch3. 决策清单
- §3.2 OPEN — 依据: §3.2, code:§Ch3. 决策清单
- §3.3/3.5 栈顶派生与跨距收口 OPEN — 依据: §3.3/3.5 栈顶派生与跨距收口, code:§Ch2. 四条不变量
- §3.6/3.7/3.8 映射与跳转契约 OPEN — 依据: §3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §Ch4 大纲（实现详解） OK — §本质 / 大纲原则, code:§Ch4. 衔接声明
- §4.1/4.2 脚本落地与 ELF 摆放 OPEN — 依据: §4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F1
- §4.3/4.4 建根与成对跳转 OPEN — 依据: §4.3/4.4 建根与成对跳转, code:§Ch2. 四条不变量
- §4.5/4.6 完整路径与 C 对照 OPEN — 依据: §4.5/4.6 完整路径与 C 对照, fact:fact#F3

## Probes

- 前置缺口: §3.3/3.5 → Ch3.5 的失败对照没有内容，正文写失败形态时没有大纲依据。
- 未读懂处: §3.1「按谁按装载地址摆放」读不出三类形态的划分维度。
- 可删句: §4.5/4.6 的「能点明实现各异、语义同一」与本质里的三架构行重复。
- 回读: §3.6/3.7/3.8 的「接收侧两条路径」在 Ch4 之前没有定义，读到 §4.3/4.4 要回查。
- 结构判定: 最强结构风险是 §3.1 的三形态只给了分类动作而没有形态名；节序（脚本→解析→栈顶→映射与跳转→落地→全程）仍是单向依赖，没有后节使用未讲概念，所以整体结构成立而局部判据不足。

SUBAGENT WORK END
