<!-- wf5 {"body_sha": "f7e3448407cecc537e3042ff274a018cc16e3b9e7dcc57a6086ec300c8f02dbc", "commit": "893a9edfe354b6ee8d2d767fe78edbf13aac7b57", "dispatch": "ses_wf502highebodych111instru4c7b4615bf81", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r11-e2c8d00b/artifact/body-ch12-c96e249f.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r11-e2c8d00b/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r11", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.2A — 「前缀命名的两半合起来才闭合」句里 kmain 的宏改名出现两遍，第二遍是残句。最小修法：删去第二个「kmain 的定义由 kernel/proto.h 的宏改名」括注。
- [P3] §2.3 — 「推演一」末尾先说「直接症状是停机而非页错误」，紧接着又写「直接症状是停机，不是页错误。」。最小修法：删去末尾重复句。

## Verdicts
- §1 OK — §1, outline-ch12:§1.0
- §1.0 OK — §1.0, outline-ch12:§1.0
- §1.1 OK — §1.1, outline-ch12:§1.1
- §1.2 OK — §1.2, outline-ch12:§1.0
- §1.3 OK — §1.3, fact:pre
- §1.4 OK — §1.4, outline-ch12:§1.2
- §2 OK — §2, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — §2.1, fact:fact#F1
- §2.2 OK — §2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.7, fact:fact#F1
- §2.3 OK — §2.3, outline-ch12:§2.4
- §2.4 OK — §2.4, outline-ch12:§2.3
- §2.5 OK — §2.5, fact:fact#F3
- §2.6 OK — §2.6, outline-ch12:§2.8

## Probes
- 未落地前置: §2.3 的「帧指针链 / 回溯器」依赖外部背景，Ch1–Ch2 未定义；它只出现在终止槽旁注，不承担主线。
- 概念依赖: §1.1 四时刻 → §1.2 J1–J4 → §2.1 VMA/LMA → §2.2 PT_LOAD → §2.2A 两套命名 → §2.3 绝对/相对寻址 → §2.4 页表与 CR 位 → §2.5 栈落点 → §2.6 汇总；无环、无悬空。
- 结构判定: §2.3 先入口控制流、§2.4 再建表，与 §2.0 的理由一致；先拿到「跳到哪」再拿到「怎么建表」，顺序成立。
- 节序建议: §2.3 的 ARM 栈落点与 §2.5 的 i386 栈落点分处两节；§2.6 已集中回收架构差异，暂不必改，若再增 ARM 内容建议并回 §2.5。
- 三架构对照: §2.2A「同一形状……原则相同」、§2.3「分工相同」、§2.6「语义相同」都点明了共同语义；riscv64 未出现，按大纲「只作示意」不算缺口。
- 回读: §2.4 的 pg_identity 缓存位长段（上界取整方向）需要回读一次；内容正确，只是密度高。

SUBAGENT WORK END
