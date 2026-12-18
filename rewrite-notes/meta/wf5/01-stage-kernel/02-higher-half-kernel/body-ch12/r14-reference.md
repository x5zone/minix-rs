<!-- wf5 {"body_sha": "237a974d200541ffb7771fbe9f3c8c322fccbf0e4ff82f0a72e373993f1818be", "commit": "8714a91a226658cabd9f309e4d017cc77c22b14a", "dispatch": "ses_wf502highebodych114refere4a5741520748", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r14-35603e1c/artifact/body-ch12-f6cc4e10.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r14-35603e1c/reference.prompt.md": 1.0}, "role": "reference", "round": "r14", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.6 — 小结排在 §2.7 之后且编号为 §2.6，与大纲的 §2.8 不一致，按编号速查会先落到 ARM32 对照。最小修法：把小结编号改回 §2.8 并同步 §2.0 的路线行。依据: outline-ch12:§2.8, §2.7

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, §1.0, §1.4
- §1.0 OK — outline-ch12:§1.0, outline-ch12:§1.1
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.0, outline-ch12:§2.1, outline-ch12:§2.3
- §1.3 OK — outline-ch12:§1.0, §1. 概述
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）, §2.0
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.2, fact:fact#F1
- §2.3 OK — outline-ch12:§2.3, outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — outline-ch12:§2.3, fact:fact#F1, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F3
- §2.7 OK — outline-ch12:§2.7
- §2.6 OK — outline-ch12:§2.8

## Probes
- 缺数字: §2.6 只有 J1–J4 索引，没有符号速查；查 `_kern_size`、`k_initial_stktop`、`load_stack` 的定义与讨论位置要逐节回翻 §2.1/§2.3/§2.4/§2.5。
- 回读: §2.7 仅一段复述，ARM32 的代码、寄存器与依据都在 §2.3；核对细节必须回读 §2.3。

SUBAGENT WORK END
