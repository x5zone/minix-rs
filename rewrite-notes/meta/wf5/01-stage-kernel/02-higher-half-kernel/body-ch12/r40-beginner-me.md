<!-- wf5 {"body_sha": "cab32672bc96738e50487fd66b6a971498d81a5e30d9b6b5fffc035d7be54a02", "commit": "828ecc2df42ee9c61df9e59ede359a0e4c8af067", "dispatch": "ses_wf502highebodych140beginne1998349ed6e", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r40-a3a0217a/artifact/body-ch12-e516ec9e.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r40-a3a0217a/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r40", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §1.3 — “第一次从低半临时栈进入 `pre_init`（属 01）”把这次入口跳转整段划归 01，但本篇 §2.3 展开该入口约定、outline 也把 head.S 入口寄存器列在 Ch2（02 讲进入高半的控制流） — 改为“第一次从低半临时栈进入 `pre_init`（载荷接收属 01，入口约定与建表属 02）” — 依据: outline-ch12:§2.4, §2.3

## Verdicts
- §1 OK — outline-ch12:§构件声明, outline-ch12:§Ch1 大纲（理论）, §1.1, §1.2, §1.3
- §1.0 OK — outline-ch12:§1.0, outline-ch12:§本质 / 大纲原则, §1.1
- §1.1 OK — outline-ch12:§1.1, §1.2, §2.1, §2.2
- §1.2 OK — outline-ch12:§1.0, §2.1, §2.3, §2.4, §2.5, §2.7
- §1.3 OK — outline-ch12:§1.0, outline-ch12:§Ch3（不在本篇）, §1.4
- §1.4 OK — outline-ch12:§1.2, §1.2, §1.3
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§构件声明, fact:pre
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）, §2.1, §2.8
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1, §1.2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4, §1.2
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.2, fact:fact#F1, §2.5
- §2.3 OK — outline-ch12:§2.3, outline-ch12:§2.4, fact:fact#F2, fact:fact#F3, §2.7
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3, §1.2
- §2.5 OK — outline-ch12:§2.3, fact:fact#F3, §2.3, §2.8
- §2.7 OK — outline-ch12:§2.7, outline-ch12:§本质 / 大纲原则, §2.3, §2.2A 两段式布局：unpaged 段与高半段
- §2.8 OK — outline-ch12:§2.8, fact:pre, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4

## Probes
- 未读懂处: §2.4/§2.5 的“Rust 侧对照”把窗口策略与栈顶来源指向 §4.3/§3.3，Ch1–Ch2 内不展开，属后续章指路而非理解断裂
- 回读: §1.2 的 J1–J4 在 §2.1/§2.2、§2.3/§2.7、§2.4、§2.5 均能对上具体 C 落点
- 结构判定: Ch1 理论章无代码块且小结回收四时刻与 J1–J4；Ch2 有章首承接、逐节 C 事实与 §2.8 回收，符合结构判据
- 可删句: 未发现可删的重复段；§2.0 的 §2.6 编号说明用于解释跳号

SUBAGENT WORK END
