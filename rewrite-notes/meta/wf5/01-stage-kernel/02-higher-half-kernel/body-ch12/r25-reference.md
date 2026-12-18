<!-- wf5 {"body_sha": "fc2375bcf03164ab069da5386981a5e070c67c0ff1f66e3769e9bd13d9825545", "commit": "dd642d0c81eab9ac2fcd5ecdde93082f2662b38f", "dispatch": "ses_wf502highebodych125refere8d561050c242", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r25-11b0519c/artifact/body-ch12-a8064086.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r25-11b0519c/reference.prompt.md": 1.0}, "role": "reference", "round": "r25", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
（无）

## Verdicts
- §1 OK — §1.1, §1.2, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — §1.1, outline-ch12:§1.0
- §1.1 OK — §1.2, outline-ch12:§1.1
- §1.2 OK — §1.1, outline-ch12:§1.0, outline-ch12:§1.2
- §1.3 OK — §1.1, outline-ch12:§1.0
- §1.4 OK — §1.2, outline-ch12:§1.2
- §2 OK — §2.0, outline-ch12:§Ch2 大纲（C 源码分析）, fact:pre
- §2.0 OK — §2.1, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — §1.2, outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — §2.1, outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — §2.1, §2.5, outline-ch12:§2.1, fact:fact#F1
- §2.3 OK — §2.4, §2.5, outline-ch12:§2.4, fact:fact#F2, fact:fact#F3
- §2.4 OK — §1.2, outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — §2.2A, §2.3, outline-ch12:§2.3, fact:fact#F3
- §2.7 OK — §2.3, §2.5, outline-ch12:§2.7
- §2.8 OK — §2.1, §2.7, outline-ch12:§2.8

## Probes
- 结构判定: Ch1–Ch2 切片完整：§1 给四时刻与 J1–J4，§2 按链接→装载→入口→映射→ARM 对照展开，§2.6 缺号已在 §2.0 说明
- 缺数字: §2.2A.3 ARM32 改名名单 — 「另多若干 compiler_rt 除法辅助对象」没有对象数，参考读者无法核对 ARM 侧未分页集合的规模
- 回读: §2.3 位移推导 — 依据「. += _kern_offset 排在 .unpaged_bss 之后」，而 §2.1 的脚本节选只到 .text 段头；需跳到 §2.5 证据表第 3 行才能核对段次序
- 缺速查: 全章 — 链接符号（_kern_phys_base、_kern_vir_base、_kern_offset、_kern_size、k_initial_stktop）的值或来源分散在 §2.1、§2.2A.2、§2.4、§2.5，没有统一速查表
- 缺速查: §2.5→§2.7 边界 — §2.6 缺号的说明只在 §2.0 导读，直接打开 §2.7 的读者看不到

SUBAGENT WORK END
