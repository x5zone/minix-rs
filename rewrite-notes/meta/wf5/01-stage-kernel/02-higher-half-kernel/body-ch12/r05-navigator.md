<!-- wf5 {"body_sha": "98b34dfaa0dd483b28b193a64d5b022a343de0f064eb9871b142dfa377f3c1bb", "commit": "a60fd4796a6c1789a7b19dfa9fc6c19e5c57805d", "dispatch": "ses_wf502highebodych105navigad7b6ef8c9944", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r05-02c2e272/artifact/body-ch12-250c946c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r05-02c2e272/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r05", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.3 — J4 在 Ch2 没有落点：§1.4 承诺“Ch2 将逐项给出这些不变量的 C 源码落点”，而 §2.3 讲完换栈与跳转后 Ch2 再未出现 J4，读者按 J1–J4 追索会在这里断线。 — 在 §2.3“两种架构的两个动作在这里分工相同……”段首补一句“这对动作正是 J4 的 C 落点：换栈与跳转成对且不返回。” — 依据: outline-ch12:§2.3, outline-ch12:§Ch2 大纲（C 源码分析）

## Verdicts
- §1 OK — outline-ch12:§本质 / 大纲原则, outline-ch12:§构件声明
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.0, outline-ch12:§1.1
- §1.3 OK — outline-ch12:§1.0
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）, §2.1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — §2.1, §2.5
- §2.3 OPEN — 依据: outline-ch12:§2.3, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F3
- §2.6 OK — outline-ch12:§2.8, §1.4

## Probes
- 跳读点: §2.2A 的改名名单复算可跳读；只需记住 mpx.o 不在名单里，§2.5 会用到。
- 结构判定: 标题加 §1.0/§2.0 两条路线足以建立地图；J4 标签断线是唯一孤儿概念。
- 回读: §2.3 的“mov 携带绝对值 / call 携带相对位移”对照表值得回读。

SUBAGENT WORK END
