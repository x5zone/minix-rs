<!-- wf5 {"body_sha": "dba74fcfb9776fe864a1da68a5098cbc439341864db483752723cadcf02a6dc7", "commit": "9ef679186d3fcc4e80aae296dace5b621fef9701", "dispatch": "ses_wf502highebodych137instru9a2b200cc5b7", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r37-31d9c56a/artifact/body-ch12-6ff54d84.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r37-31d9c56a/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r37", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.2A 两段式布局：unpaged 段与高半段 — §2.2A.1 末条对 `head.S` 的 `call _C_LABEL(kmain)` 连写两句，重复“经 objcopy 后引用名与 `main.c` 定义同名”这一信息 — 合并为一句：先说 `_C_LABEL` 在 ELF 构建下是恒等宏，再说经 objcopy 后引用名同为 `__k_unpaged_kmain`、与 `main.c` 的定义名相同 — 依据: §2.2A 两段式布局：unpaged 段与高半段

## Verdicts
- §1 OK — 依据: §1, §1.0
- §1.0 OK — 依据: §1.0, outline-ch12:§1.0
- §1.1 OK — 依据: §1.1, outline-ch12:§1.1
- §1.2 RESOLVED — F-b0be01bb7cc2 — "镜像跨距（末段 `paddr + memsz` − 首段 `paddr`，推导与对账见 §2.4/§2.5）"
- §1.3 OK — 依据: §1.3, outline-ch12:§1.0
- §1.4 OK — 依据: §1.4, outline-ch12:§1.2
- §2 OK — 依据: §2, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 依据: §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 依据: §2.1, outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — 依据: §2.2, outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 依据: §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§2.1, fact:fact#F1
- §2.3 OK — 依据: §2.3, outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — 依据: §2.4, outline-ch12:§2.3, fact:fact#F3
- §2.5 RESOLVED — F-b5ecd79120cb — "`pg_mapkernel` 的镜像跨距映射按 4MB 向上取整并覆盖它"
- §2.7 OK — 依据: §2.7, outline-ch12:§2.7
- §2.8 OK — 依据: §2.8, outline-ch12:§2.8

## Probes
- 未落地前置: §1.0 — 章首两条前置（ELF 程序头、分页直觉）已覆盖 §2.2/§2.4 所需，无悬空前置。
- 概念依赖: §1.1 四时刻→§1.2 J1–J4→§2.1–§2.5 C 落点→§2.7/§2.8 回收，链路完整。
- 节序建议: §2.3 入口先于 §2.4 映射已在 §2.0 说明理由，保留现序即可。
- 工作记忆: §2.4 位常量集中，§2.4.1 两表兜底，负荷可接受。
- 章末掌握: §1.4 与 §2.8 均能复述四时刻与 J1–J4，掌握物明确。
- 结构判定: 大纲构件声明中 Ch1/Ch2 小结均落地，无“失败对照”构件标题。

SUBAGENT WORK END
