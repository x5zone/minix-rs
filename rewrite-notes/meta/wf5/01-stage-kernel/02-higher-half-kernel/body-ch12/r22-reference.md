<!-- wf5 {"body_sha": "cc4bd2aeab5e7eba5ed8f4060077b9df4efbc284abf634a54e38cb688f4de632", "commit": "351c50ce550231f86747013a11cab34cfa7d517a", "dispatch": "ses_wf502highebodych122refere425eb091e491", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r22-1e2e8234/artifact/body-ch12-51e5f132.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r22-1e2e8234/reference.prompt.md": 1.0}, "role": "reference", "round": "r22", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.4 — 「清单先于建表」的保证被推给 get_parameters 的调用序，本章没有它的锚点或章节指针 — 在该句后补 [get_parameters](minix3/minix/kernel/arch/i386/pre_init.c) 锚点（或指向 01-boot-shim-bootstrap.md） — 依据: §2.4, fact:fact#F3
- 缺数字: §2.3 call 位移只给公式 0xF0000000 + 小量，没有具体数值或 nm 命令，读者要自己复核。

## Verdicts
- §1 OK — §1. 概述, outline-ch12:§本质 / 大纲原则
- §1.0 OK — §1.0, outline-ch12:§1.0
- §1.1 OK — §1.1, outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — §1.2, outline-ch12:§1.2
- §1.3 OK — §1.3, outline-ch12:§本质 / 大纲原则
- §1.4 OK — §1.4, outline-ch12:§Ch1 大纲（理论）
- §2 OK — §2. C 源码分析, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — §2.1, outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — §2.2, outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§2.2, fact:fact#F1
- §2.3 OK — §2.3, outline-ch12:§2.3, outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — §2.4, outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — §2.5, outline-ch12:§2.3, fact:fact#F1
- §2.7 OK — §2.7, outline-ch12:§2.7, fact:fact#F2
- §2.8 OK — §2.8, outline-ch12:§2.8

## Probes
- 回读: §2.4 把「清单先于建表」的保证推给 get_parameters 的调用序，本章没有它的锚点或章节指针。
- 前跳: §2.3 的 mov 立即数落点交给 §2.5 判定，§2.5 又复用 §2.2A.2 的 mpx.o 结论；两跳都在文内可到。
- 结构判定: 小节次序与 §2.0 导读一致；抽查 §2.4 下标 961 与 §2.5 栈落点，均在节内给出答案与证据表。

SUBAGENT WORK END
