<!-- wf5 {"body_sha": "d3c2b6ba3a4cd2a959815a13c57906d869d964191805e1e18dbc785710b9f6be", "commit": "78e462fd6121c1c8c78c7639bde6645338479e4e", "dispatch": "ses_wf502highebodych102beginne7625a70f720", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r02-0f7bfef9/artifact/body-ch12-8b13cf57.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r02-0f7bfef9/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r02", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings

- [P2] §1.0 — 导读只剩一句，而 §1.1 的表格直接使用 `PT_LOAD`、`memsz`、`p_paddr`，文档开头没有前置概念，初学者在入口处没有定义可查。最小修法：在 §1.0 补一句最小前置（ELF 程序头即可加载段清单、分页的最小直觉），或在 §1.1 首次出现处各补半句解释。依据: §1.1, outline-ch12:§1.0
- [P2] §2.2 — 整节只有一段，`marks[MARK_DATA]`、`offset` 与“掩码后的值等于 `p_paddr`”都没有解释，读者无法按文复算。最小修法：拆成两段，补一句 `marks` 是装载器的记录数组、`offset` 是装载起点，并用一个具体地址演算掩码。依据: outline-ch12:§2.2, fact:fact#F4
- [P2] §2.3 — 逐行解码从 4 条扩成 6 条后，下文“第 4 条的相对位移”仍指 `call`，但第 4 条现在是“回溯边界”，按编号找不到讨论对象。最小修法：把第 3、4 条并回第 2 条的子注，或把“第 4 条”改成正确编号。依据: §2.3
- [P3] §2.3 — 入口约定首句“入口约定（来自 `head.S` 的 `multiboot_init`） 把…”缺主语且括号后多一个空格，同一句 ARM32 寄存器约定又在 §2.3 末尾重复一次。最小修法：首句改为“入口约定：`multiboot_init` 把…”，ARM 那句只保留一处。依据: §2.3
- [P3] §2.4 — “`pre_init()` 的函数体共八条语句：…：…”双重冒号，且“下面说的…指中间那六条”在文中没有对应的后续说明；“本篇 1.2 那次序列表述”也读不通。最小修法：两处各改写为一句直述。依据: §2.4
- [P3] §1.3 — “L0–L10 的权威清单只在本篇 §5.2”里 L0–L10 在 Ch1 没有定义，读者不知道它指布局检查。最小修法：改写为“布局检查的权威清单”或补半句说明。依据: §1.3
- [P3] §2.6 — 归纳段写“物理基址取值与改名名单（§2.2）”，改名名单实际在 §2.2A。最小修法：引用改为 §2.2A。依据: §2.2A

## Verdicts

- §1 OK — §1. 概述, outline-ch12:§Ch1 大纲（理论）
- §1.0 OPEN — 依据: §1.1
- §1.1 RESOLVED — F-f40ee9096904 — "SP/PC 成对切换到高半入口"
- §1.2 RESOLVED — F-100dc30a0e64 — "镜像跨距按大页向上取整映射；引导栈跨度落在被映射的末段"
- §1.3 RESOLVED — F-ba52faaf0216 — "本篇反复出现“高地址”这个词，它在两处含义不同：链接期算出的符号值，与运行期可访问的地址。"
- §1.4 OK — §1.3, §1.4, outline-ch12:§1.2
- §2 OK — §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — §2.1, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — §2.1, outline-ch12:§2.1, fact:fact#F1
- §2.2 RESOLVED — F-8b36a6e5e403 — "`loadfile_elf32.c` 按 ELF 程序头装载段体"
- §2.2 OPEN — 依据: outline-ch12:§2.2
- §2.2A 两段式布局：unpaged 段与高半段 OK — §2.2A, outline-ch12:§2.2
- §2.3 RESOLVED — F-02614cb97df9 — "`pre_init` 的 `assert(magic == MULTIBOOT_INFO_MAGIC)` 失败即断言失败；返回时 `%eax` = `kinfo` 指针"
- §2.3 OPEN — 依据: §2.3
- §2.4 OK — §2.4, outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — §2.5, outline-ch12:§2.3, fact:fact#F3
- §2.6 OK — §2.6, outline-ch12:§2.8, fact:fact#F3
- §2.7 OK — §2.7, outline-ch12:§2.8

## Probes

- 未读懂处: §2.2 首段的 marks[MARK_DATA] 与 LOADADDR 掩码关系没有解释
- 可删句: §2.4「下面说的“前一条收集、后五条建表与开启”指中间那六条」
- 回读: §2.3 逐行解码编号与「第 4 条」对不上，需要回读确认指代
- 结构判定: Ch1 先立四时刻与 J1–J4，Ch2 逐段给 C 落点，结构符合大纲

SUBAGENT WORK END
