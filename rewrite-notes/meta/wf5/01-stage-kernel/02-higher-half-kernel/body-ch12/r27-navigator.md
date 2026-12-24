<!-- wf5 {"body_sha": "620e9192d86aaabbaf5b8feb3c1da83db2cc0db20c48867da2c31cb2d9e0d0ae", "commit": "e402821118dfcdd7dbdf823ac16fa9a552bcf838", "dispatch": "ses_wf502highebodych127navigafa21f183e2e8", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r27-5db8ae01/artifact/body-ch12-030e5d35.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r27-5db8ae01/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r27", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §1.1 — 术语“高半”“恒等映射”已在章题、首段与四时刻表先出现，表前术语注只释 VMA/LMA/PT_LOAD、定义句反而排在表后，且首句冒号被该注隔断 — 把表后三句定义并入表前术语注，并让首句冒号直接接表 — 依据: §1.0, §1.1, outline-ch12:§1.1

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, §1.2
- §1.0 OK — §1.0, §1.1, §1.2, §1.3, §1.4
- §1.1 OPEN — 依据: §1.0, §1.1, outline-ch12:§1.1
- §1.2 OK — §1.1, §1.2, outline-ch12:§1.0
- §1.3 OK — §1.3, outline-ch12:§1.0
- §1.4 OK — §1.2, §1.4, outline-ch12:§1.2
- §2 OK — §2, outline-ch12:§Ch2 大纲（C 源码分析）, fact:fact#F1
- §2.0 OK — §2.0, §2.1, §2.2, §2.2A 两段式布局：unpaged 段与高半段, §2.3, §2.4, §2.5, §2.7, §2.8
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.2, fact:fact#F1
- §2.3 OK — §1.2, §2.3, outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — §1.2, §2.4, outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — §1.2, §2.5, outline-ch12:§2.3
- §2.7 OK — §2.7, outline-ch12:§2.7
- §2.8 OK — §2.8, outline-ch12:§2.8, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4

## Probes
- 跳读点: §2.4.1 建表位与常量——逐项列出页表位与控制寄存器位及一处头文件注释错误，主线只需记住清 PG/PSE、开 PG、按能力置 PGE 的次序，可跳读。
- 结构判定: 章题、章首段、§1.0/§2.0 路线图与 §1.4/§2.8 小结首尾闭合；§2.3 先于 §2.4 的次序已在 §2.0 说明，可按标题重建四时刻地图。
- 回读: 读完 §1.4 可用四时刻与 J1–J4 复述总纲，§2.8 的 J1→§2.1/§2.2 等索引可逐条回查。

SUBAGENT WORK END
