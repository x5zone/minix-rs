<!-- wf5 {"body_sha": "f23174de782959bbd1331231fd028e10cebb1f3097224885c8d26f4dbadd514f", "commit": "638471817921b611f9d4f712f5be08a4ce3bec9d", "dispatch": "ses_wf502highebodych104editor43e384cffa67", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r04-d3a6f4c8/artifact/body-ch12-020a00ab.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r04-d3a6f4c8/editor.prompt.md": 1.0}, "role": "editor", "round": "r04", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.0 — 导读称「四个时刻（按四时刻顺序）」，但列出的顺序是链接、装载、入口、运行期映射，与 §1.1 的四时刻（链接、摆放、映射、进入）相比把映射与进入颠倒了。 — 删去「四个时刻」与「（按四时刻顺序）」，改为「按链接（§2.1）、装载（§2.2/§2.2A）、入口（§2.3）、运行期映射（§2.4/§2.5）的顺序读 C 源码」。 — 依据: §1.1, §2.6

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, outline-ch12:§构件声明
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1
- §1.2 OK — outline-ch12:§1.0
- §1.3 OK — outline-ch12:§1.0, outline-ch12:§本质 / 大纲原则
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§构件声明
- §2.0 OK — §1.1, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 RESOLVED — F-1aca12350e0f — "所以本节只保留“该在低侧的对象被留在高侧”这一方向的推演。"
- §2.3 OK — outline-ch12:§2.3, outline-ch12:§2.7, fact:fact#F2, fact:fact#F3
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 RESOLVED — F-f9ec6b68a909 — "合并结论：栈的可用性依赖恒等映射在切根前仍有效"
- §2.6 OK — outline-ch12:§2.8
- §2.7 OK — outline-ch12:§2.8

## Probes
- 可删句: §2.1 的「每个输出段有两个地址，下文按链接器术语写成 VMA（virtual memory address，链接器解析符号时用的地址）与 LMA（load memory address，装载器写段体时用的地址）」重复 §1.1 已给的缩略语定义，可删或压成一句。
- 回读: §2.3 第 4 条位移推导与 §2.4 把 pg_identity 排后的反事实各是一整段长链；线索连续、无插入打断，第一遍需回读一次但不至于读不下去。
- 结构判定: 按 Ch2 角色（用必要 C 代码讲理论）判讲透；构件声明里「不需要」的失败对照没有以独立小节或别名保留。

SUBAGENT WORK END
