<!-- wf5 {"body_sha": "fc7f9a70db928672ff5f5cc145b2e723e7831cb4bb1f0619714da03949b06680", "commit": "a0787e3e7f5baae72924b80bc922070623b1fdb2", "dispatch": "ses_wf502highebodych131naviga3bc0593b5f74", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r31-1b529851/artifact/body-ch12-1e248517.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r31-1b529851/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r31", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
（无）
跳读点: §2.3 用绝对立即数与相对 `call` 的对照表收束“两种寻址”，读者可据此跳读到 §2.5 判定栈落点。

## Verdicts
- §1 OK — 依据: outline-ch12:§Ch1 大纲（理论）, fact:pre
- §1.0 OK — 依据: outline-ch12:§1.0, §1. 概述
- §1.1 OK — 依据: outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — 依据: outline-ch12:§1.0, fact:fact#F1
- §1.3 OK — 依据: outline-ch12:§1.0, fact:fact#F3
- §1.4 OK — 依据: outline-ch12:§1.2, fact:pre
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）, fact:pre
- §2.1 OK — 依据: outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — 依据: outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 依据: outline-ch12:§2.1, outline-ch12:§2.2, fact:fact#F1
- §2.3 OK — 依据: outline-ch12:§2.3, outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — 依据: outline-ch12:§2.3, fact:fact#F1, fact:fact#F3
- §2.7 OK — 依据: outline-ch12:§2.7, fact:fact#F2
- §2.8 OK — 依据: outline-ch12:§2.8, fact:fact#F1
- §2.0 RESOLVED — F-0e7af3938eb6 — "§2.7 汇总；§2.2A.3 与 §2.3 另有 ARM32 说明"

## Probes
- 结构判定: Ch1 以四时刻与 J1–J4 建总纲，Ch2 由 §2.0 导读给出小节路线，章末 §2.8 回收并交接 Ch3。
- 回读: 无孤儿概念；入口先于映射讲解、ARM32 内容分布两处，均已在导读中说明。

SUBAGENT WORK END
