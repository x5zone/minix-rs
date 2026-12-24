<!-- wf5 {"body_sha": "cb286060a86072598d85f9b5bc1013c8f7b49c5343a623f0a770fc9a4ead793c", "commit": "f8de10c5bd382f6f3594d218a452dedbe9880a9c", "dispatch": "ses_wf502highebodych128editor8c1ec0032e91", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r28-108e4a84/artifact/body-ch12-cc83de2c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r28-108e4a84/editor.prompt.md": 1.0}, "role": "editor", "round": "r28", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.4 — 解释建表次序的句子残缺，“高半基址被解释为物理地址之差 `_kern_offset = 0xF0000000` 之外的位置”读不出倒序的真实后果 — 改写为“若倒过来，高半虚拟地址会被恒等映射到同地址的物理位置，而不是减去 `_kern_offset` 后的内核物理位置” — 依据: §2.4, outline-ch12:§2.3, fact:fact#F3
- [P3] §2.8 — 收尾段的“ARM 侧按 §2.3 的同构依据成立”里“同构依据”没有可核对的落点，读者无法确认两架构的栈和跳转目标都在高半 — 改为直述两架构都把 SP 与跳转目标指向高半地址，删去“同构依据” — 依据: §2.7, outline-ch12:§2.7

## Verdicts
- §1 OK — 依据: §1.0, §1.1, outline-ch12:§1.0
- §1.0 OK — 依据: §1.1, outline-ch12:§1.0
- §1.1 OK — 依据: §1.2, §2.4, fact:fact#F1
- §1.2 OK — 依据: §2.4, §2.5, outline-ch12:§1.0
- §1.3 OK — 依据: §1.4, outline-ch12:§1.0
- §1.4 OK — 依据: §1.2, outline-ch12:§1.2
- §2 OK — 依据: §2.0, outline-ch12:§2.1, fact:fact#F3
- §2.0 OK — 依据: §2.1, §2.8, outline-ch12:§2.8
- §2.1 OK — 依据: §2.2, fact:fact#F1, outline-ch12:§2.1
- §2.2 OK — 依据: §2.1, fact:fact#F4, outline-ch12:§2.2
- §2.2A 两段式布局：unpaged 段与高半段 OK — 依据: §2.1, §2.5, outline-ch12:§2.2
- §2.3 OK — 依据: §1.2, fact:fact#F2, outline-ch12:§2.4
- §2.4 OPEN — 依据: §2.4, outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — 依据: §1.2, §2.4, outline-ch12:§2.3
- §2.7 OK — 依据: §2.3, outline-ch12:§2.7, fact:fact#F2
- §2.8 OK — 依据: §1.2, outline-ch12:§2.8, fact:fact#F3

## Probes
- 结构判定: Ch1 与 Ch2 均按大纲给出章首段与小结，术语在 §1.1 行内首次定义，未见保留“失败对照”独立构件的段落。
- 可删句: §2.1 第 130 行开头“五处 AT() 减的是同一个常量…”与上一段重复，可删。
- 未读懂处: §2.4 两个函数写同一张 pagedir[] 段的因果句表述不通；§2.8 收尾段的“同构依据”无落点。
- 回读: 全章按链接、装载、映射、进入四时刻顺序读通，J1–J4 都能回落到 C 源位置。

SUBAGENT WORK END
