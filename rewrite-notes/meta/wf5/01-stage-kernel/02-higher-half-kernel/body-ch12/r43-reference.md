<!-- wf5 {"body_sha": "1f8bb9d2961f617ccbe6df4f1379c6d26bc8db17603dbb2622111a911ff5cef3", "commit": "e22bf5aff811448fe48028b3351fc1675629ebc9", "dispatch": "ses_wf502highebodych143refere7c1783ddebc3", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r43-2d670ecc/artifact/body-ch12-9b4274ab.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r43-2d670ecc/reference.prompt.md": 1.0}, "role": "reference", "round": "r43", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "1dd77959724a07fa21e4823239c3439edbfc37e28fdec63cc2903ce1537e5b85"}} -->
## Findings
- [P3] §2.8 — 本章小结的「C 源落点索引」只列节号、未给文件/符号锚点，且装载行的「Makefile.inc 的改名规则」未指向 §2.2A，速查需二次跳转 — 给 J1–J4 索引各补一个 `[symbol](path)` 锚点，并在装载行改名规则后补「（§2.2A）」 — 依据: §2.8, outline-ch12:§2.8, fact:fact#F1, fact:fact#F4

## Verdicts
- §1 OK — 对照 §1. 概述, §1.0, outline-ch12:§构件声明, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — 对照 §1.0, outline-ch12:§1.0
- §1.1 OK — 对照 §1.1, outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — 对照 §1.2, outline-ch12:§1.0, fact:fact#F1, fact:fact#F2, fact:fact#F3
- §1.3 OK — 对照 §1.3, outline-ch12:§1.0
- §1.4 OK — 对照 §1.4, outline-ch12:§1.2
- §2 OK — 对照 §2. C 源码分析, outline-ch12:§Ch2 大纲（C 源码分析）, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §2.0 OK — 对照 §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照 outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — 对照 outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§2.1, outline-ch12:§2.2, fact:fact#F1
- §2.3 OK — 对照 outline-ch12:§2.3, fact:fact#F1, fact:fact#F3
- §2.4 OK — 对照 outline-ch12:§2.4, fact:fact#F2, fact:fact#F3
- §2.5 OK — 对照 §2.5, outline-ch12:§2.3, outline-ch12:§2.4, fact:fact#F3
- §2.7 OK — 对照 outline-ch12:§2.7, fact:fact#F2, fact:fact#F3
- §2.8 OK — 对照 outline-ch12:§2.8, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4

## Probes
- 缺数字: §2.2A.2 — 只给 27 个改名对象合计，未给 MINLIB/SYS/MINC 三份清单各自条数，核对需翻 Makefile.inc。
- 回读: §2.4 与 §2.5 对 §2.1 分组偏移的依赖均带 § 指路，未发现无指针的强制回读节。
- 结构判定: §1.2 不变量表与 §2.3.1 常量表可作速查；§2.8 索引缺符号锚点（见 Finding）。
- 未读懂处: §2.7 表「跳转」行写 `ldr r2, =kmain`，§2.4 代码块为 `ldr r2, =_C_LABEL(kmain)`，两处写法不同但语义等价。

SUBAGENT WORK END
