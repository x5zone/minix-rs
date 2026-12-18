<!-- wf5 {"body_sha": "4203d82c59d559fc635b2f65d56b2871dd8541fb51b65a0d6881d3f6ee4bd3de", "commit": "bebf4849fdd63993d3aefca2394429a0442c7ae0", "dispatch": "ses_wf502highebodych103refere96b87165f0ab", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r03-c55163c7/artifact/body-ch12-9e67c743.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r03-c55163c7/reference.prompt.md": 1.0}, "role": "reference", "round": "r03", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.4 — 「上面涉及的四位」漏了本节刚讲过的 `CR0.WP`（§2.4.1 的表列了 PE/WP/PG/PSE/PGE 五项） — 改成「五位」并补 `CR0.WP`（bit 16，写保护，开 `PG` 之后单独置起） — 依据: §2.4, outline-ch12:§2.3
- [P3] §2.4 — 「它们由 1.2 那两条讲过」缺 `§`，也没点名是哪两条不变量，读者只能把 §1.2 的表整个重扫 — 写成 `§1.2` 的具体条目（J 编号或条目名） — 依据: §1.2, §2.4

## Verdicts
- §1 OK — 依据: §1. 概述, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — 依据: §1.0, outline-ch12:§1.0
- §1.1 OK — 依据: §1.1, outline-ch12:§1.1
- §1.2 OK — 依据: §1.2, outline-ch12:§1.0
- §1.3 OK — 依据: §1.3, outline-ch12:§1.0
- §1.4 OK — 依据: §1.4, outline-ch12:§1.2
- §2 OK — 依据: §2. C 源码分析, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 依据: §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 依据: §2.1, outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — 依据: §2.2, outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 依据: §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§2.1, fact:fact#F1
- §2.3 RESOLVED — F-ddcd92db0263 — "4. `call _C_LABEL(kmain)`：跳转。"
- §2.4 OK — 依据: §2.4, outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — 依据: §2.5, outline-ch12:§2.3, fact:fact#F1
- §2.6 OK — 依据: §2.6, outline-ch12:§2.8, fact:fact#F3
- §2.7 OK — 依据: §2.7, outline-ch12:§2.8

## Probes
- 缺数字: §2.4 `pg_mapkernel` 的循环只给出 `ceil(kern_kernlen/4MB)` 与起点 961，没有给出一个示例条目数；读者要自己链接后用 `nm` 求 `_kern_size` 才能估算内核映射占几个 4MB 条目。
- 回读: §1.2 J2 行的「引导栈」在 §2.5 才以「初始栈」/`k_initial_stack` 的名字出现，按 J2 回查时要自带两套名字的对照。

SUBAGENT WORK END
