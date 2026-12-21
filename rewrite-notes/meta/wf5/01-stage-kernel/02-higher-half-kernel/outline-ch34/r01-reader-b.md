<!-- wf5 {"body_sha": "6bcaf0a2489069cbd98122d585fac3a5b9582fb3dec331f35d6f706eed07dc1a", "commit": "d5837e73d35a31a49af452ddfc6740d64a6b95fe", "dispatch": "ses_wf502higheoutline01readerbf247924921e", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch34/r01-55e4613d/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "outline-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P1] §构件声明 — 构件声明只有一组不分章的条目：章首第一句写「本篇…」而不是 Ch3/Ch4 各自的章角色，小结、术语、失败对照也只有一份，且术语候选没有「为何」；模板要求逐章一行四列，一份声明表达不了两章各自的取舍。 — 改成 Ch3、Ch4 两行的四列表格：每行写本篇章角色句、小结（需要/不需要 + 理由）、术语「词：为何」、失败对照（Ch3 写 §3.5，Ch4 写无）。 — 依据: §构件声明, §本质 / 大纲原则
- [P1] §3.2 — 锚点 load_segments_into_phys_memory 是把已解析段写入物理内存的消费侧，不能单独支持「说出自建解析器的边界」；解析器本体在 os/libs/minix-elf/src/lib.rs（segment_iter/parse_ehdr）。 — 补锚点 os/libs/minix-elf/src/lib.rs:segment_iter（错误臂与 PT_LOAD 枚举都在这里），loader 锚点可留作消费侧。 — 依据: §3.2, code:§Ch3. 决策清单
- [P2] §3.1 — 三形态只给 aarch64.ld:KERNEL_PHYS_BASE 一个锚点，x86_64（VMA 含物理基址、AT 减 KERNEL_HIGH_BASE）与 riscv64 的形态无从对照，「判断某形态由谁负责 LMA」不完整。 — 补 os/kernel-image/x86_64.ld:KERNEL_HIGH_BASE 与 os/kernel-image/riscv64.ld:KERNEL_PHYS_BASE 两个锚点。 — 依据: §3.1, code:§Ch3. 决策清单
- [P2] §3.1 — 「按谁按装载地址摆放分三类脚本形态」句子不通，读者要回读才知道分类维度是「LMA 由谁负责」。 — 改为「按装载地址（LMA）由谁负责来分三类脚本形态」。 — 依据: §3.1, §本质 / 大纲原则
- [P2] §3.3/3.5 栈顶派生与跨距收口 — 构件声明把失败对照指定在 Ch3.5，本节却只写「失败对照在 Ch3.5 展开」，没有写对照哪个失败形态与后果。 — 在讲什么里写明失败形态与后果（如栈不落 .bss 尾、跨距不 2 MiB 对齐 → NoKernelPageSize 或映射错位）。 — 依据: §3.3/3.5 栈顶派生与跨距收口, code:§Ch2. 四条不变量
- [P3] §3.3/3.5 栈顶派生与跨距收口 — 节号从 3.3/3.5 直接跳到 3.6，3.4 没有归属，而标题又把「跨距收口」并进来，读者无法判断 3.4 是并入还是漏掉。 — 把节号写成 3.3/3.4/3.5（若跨距收口就是 3.4），或单列 3.4 并写讲什么。 — 依据: §3.3/3.5 栈顶派生与跨距收口, §02-higher-half-kernel — Ch3&&Ch4 大纲

## Verdicts
- §02-higher-half-kernel — Ch3&&Ch4 大纲 OK — 依据: §本质 / 大纲原则, §构件声明；主线与 J1–J4 对齐，节序无反向依赖。
- §本质 / 大纲原则 OK — 依据: §02-higher-half-kernel — Ch3&&Ch4 大纲；一句话主线成立，三架构处写明「实现各异、语义同一」。
- §构件声明 OPEN — 依据: §构件声明, §本质 / 大纲原则
- §Ch3 大纲（Rust 设计决策） OK — 依据: §3.1, §3.2, §3.3/3.5 栈顶派生与跨距收口, §3.6/3.7/3.8 映射与跳转契约；设计线按脚本→解析→栈顶→映射/跳转排列，依赖顺序成立。
- §3.1 OPEN — 依据: §3.1, code:§Ch3. 决策清单
- §3.2 OPEN — 依据: §3.2, code:§Ch3. 决策清单
- §3.3/3.5 栈顶派生与跨距收口 OPEN — 依据: §3.3/3.5 栈顶派生与跨距收口, code:§Ch2. 四条不变量
- §3.6/3.7/3.8 映射与跳转契约 OK — 依据: §3.6/3.7/3.8 映射与跳转契约, code:§Ch4. 衔接声明；J3/J4 均有落点，接收侧锚点成立。
- §Ch4 大纲（实现详解） OK — 依据: §4.1/4.2, §4.3/4.4, §4.5/4.6；从落地到建根跳转到完整路径递进。
- §4.1/4.2 脚本落地与 ELF 摆放 OK — 依据: §4.1/4.2 脚本落地与 ELF 摆放, §3.1, fact:fact#F1, fact:fact#F4；锚点存在且对应装载路径。
- §4.3/4.4 建根与成对跳转 OK — 依据: §4.3/4.4 建根与成对跳转, §3.3/3.5 栈顶派生与跨距收口, §3.6/3.7/3.8 映射与跳转契约；resume_additive 锚点存在。
- §4.5/4.6 完整路径与 C 对照 OK — 依据: §4.5/4.6 完整路径与 C 对照, fact:fact#F3；cstart 锚点在 C 源存在。

## Probes
- 盲重建: 只给「本质 + 知识点」重建的节序是 Ch3 先分类脚本形态、再自建解析器、再派生栈顶与跨距收口、最后映射与跳转契约；Ch4 依次落地脚本与 ELF 摆放、建根与成对跳转、完整路径与 C 对照。
- 盲重建分歧: 无；重建节序与实际节序一致。
- 依赖边: 实际检验 Ch4.3/4.4 → Ch3.3/3.5（跳转前必须有栈顶派生）与 Ch4.1/4.2 → Ch3.1/3.2（先定脚本形态与解析边界，再写落地）。
- 节序对比: 3.1 → 3.2 → 3.3/3.5 → 3.6/3.7/3.8 → 4.1/4.2 → 4.3/4.4 → 4.5/4.6；实际位置与依赖图要求的位置一致，无分叉后果。
- 大纲读者问句: §3.1 的 LMA 是否已在 Ch2 有定义；§3.2 的 PT_LOAD 解析边界要等本节；§3.3/3.5 的 kern_size 来源依赖 §3.2；§3.6/3.7/3.8 的「接收侧两条路径」是哪两条、判据是什么，大纲没有命名；§4.1/4.2 的链接符号到运行时读值依赖 §3.1；§4.3/4.4 的建根依赖 §4.1/4.2 的布局；§4.5/4.6 的完整路径依赖 §4.3/4.4。
- 越界: 无；未发现大纲写入契约禁止的内容，Ch4 的三架构对照已点明「实现各异、语义同一」。
- 结构判定: 节序无反向依赖；3.6–3.8 合并后只有一个「学会什么」，J3 与 J4 拆开更可检查（不构成缺陷）。
- 可删句: 教学要点多为写作提示（先讲动机再讲结构、按装载路径分记），对作者有用，暂无主张删除的句子。

SUBAGENT WORK END
