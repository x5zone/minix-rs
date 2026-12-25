<!-- wf5 {"body_sha": "4b328a7964a06aa27c23df8e8bd92fcbc26cce1da1e3da2953afc8bdda4ad41f", "commit": "dd0e23183a30be9c2986b47d0f391333eb8bef9f", "dispatch": "ses_wf502highebodych146editorf68dcb87c7f1", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r46-9c137d5d/artifact/body-ch12-72878319.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r46-9c137d5d/editor.prompt.md": 1.0}, "role": "editor", "round": "r46", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "1dd77959724a07fa21e4823239c3439edbfc37e28fdec63cc2903ce1537e5b85"}} -->
## Findings
- [P2] §2.1 — 称 `kinfo_t kinfo` 为“§2.3 `pre_init` 的局部变量”有误：它是 `pre_init.c` 的文件级变量（objcopy 后为 `__k_unpaged_kinfo`），不是函数内局部变量 — 改为“与 `pre_init.c` 的文件级变量 `kinfo_t kinfo`（objcopy 后为 `__k_unpaged_kinfo`）同名但不同对象” — 依据: outline-ch12:§2.1, fact:fact#F3
- [P3] §2.3 — §2.3.1 表下“`I386_VM_USER` 条目的可用前提为 `CR4.SMAP = 0` 且 `CR4.SMEP = 0`”应限定为内核态访问/取指的前提；`I386_CR0_WP` 注释段“从相邻行复制”“WP 含义看置位时机”是推测且推理不成立 — 改为“内核在 Ring 0 下使用带 `I386_VM_USER` 条目的前提是 SMAP=0 且 SMEP=0”，删去复制推测、改述 WP 是 bit 16 写保护位 — 依据: outline-ch12:§2.3, fact:fact#F3

## Verdicts
- §1 OK — §1. 概述, outline-ch12:§Ch1 大纲（理论）, outline-ch12:§1.0
- §1.0 OK — outline-ch12:§1.0, §1. 概述
- §1.1 OK — outline-ch12:§1.1, §1.1
- §1.2 OK — outline-ch12:§1.0, outline-ch12:§1.1, §1.2
- §1.3 OK — outline-ch12:§1.0, §1. 概述
- §1.4 OK — outline-ch12:§1.2, §1.4
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）, §2. C 源码分析
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）, §2.0
- §2.1 OPEN — 依据: outline-ch12:§2.1, fact:fact#F3
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.2, fact:fact#F1
- §2.3 OK — outline-ch12:§2.3, fact:fact#F1, fact:fact#F3
- §2.4 OK — outline-ch12:§2.4, fact:fact#F2, fact:fact#F3
- §2.5 OK — outline-ch12:§2.4, fact:fact#F1, fact:fact#F3
- §2.7 OK — outline-ch12:§2.7, §2.4
- §2.8 OK — outline-ch12:§2.8, §2.8

## Probes
- 可删句: §2.4 末句“ARM 侧的栈段归属证据见 §2.5，这里不重复。”只重复指路，删去不影响论证。
- 未读懂处: 无；四时刻、J1–J4 与 C 源落点的对应关系在首读时清楚。
- 回读: §2.3 的建表次序与 §2.5 的栈落点都能顺读，无需中断回读。
- 结构判定: Ch1 完成理论建模，Ch2 用必要 C 节选讲清理论；构件声明中的小结与术语均已落地。

SUBAGENT WORK END
