<!-- wf5 {"body_sha": "e95e576c29da161e780b189e935639862a2bd7de598031d3c1dbc6bfa5ecbdcb", "commit": "987aa3f387bb7186601a67ca822b7dfa6bfb6a40", "dispatch": "ses_wf502highebodych118refere5944be8a00e4", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r18-2bc3acc0/artifact/body-ch12-0f4b29a7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r18-2bc3acc0/reference.prompt.md": 1.0}, "role": "reference", "round": "r18", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
（无）

## Verdicts
- §1 OK — outline-ch12:§构件声明、outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1、§1.2
- §1.2 OK — outline-ch12:§1.0、§2.5
- §1.3 OK — outline-ch12:§1.0、fact:fact#F3
- §1.4 OK — outline-ch12:§Ch1 大纲（理论）、§1.2
- §2 OK — outline-ch12:§构件声明、outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1、fact:fact#F1
- §2.2 OK — outline-ch12:§2.2、fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1、§2.5
- §2.3 OK — outline-ch12:§2.3、fact:fact#F2
- §2.4 OK — outline-ch12:§2.3、fact:fact#F3
- §2.5 OK — outline-ch12:§2.3、fact:fact#F3
- §2.7 OK — outline-ch12:§2.7
- §2.8 OK — outline-ch12:§2.8、outline-ch12:§2.7

## Probes
- 缺数字: §2.1 的 `_kern_offset` 没有独立数值行，0xF0000000 只在 `. += _kern_offset` 的解码句与 `_kern_vir_base − _kern_phys_base` 两处出现，查常数要拼两处。
- 回读: §2.3 的 `call` 位移推导引用 §2.1 的 `. += _kern_offset` 位置；正文括号内已复述，实际不必回翻。
- 缺数字: §2.7 只对照入口寄存器与换栈，ARM32 其余差异散在 §2.2A、§2.3、§2.5，§2.8 只汇总结论，没有一张 ARM32 差异索引。
- 结构判定: §2.4.1 是全文唯一四级标题，与 §2.4 的「见 §2.4.1」指路一致；§2.6 空缺只在 §2.0 交代，从 §2.5 直接跳到 §2.7 时需回想那句。

SUBAGENT WORK END
