<!-- wf5 {"body_sha": "945241ef21e9dc663a97ca8bc2adb1203eddcd4309e3ca3841c08a26d0615378", "commit": "8714a91a226658cabd9f309e4d017cc77c22b14a", "dispatch": "ses_wf502highebodych114naviga2671f1a1df0f", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r14-35603e1c/artifact/body-ch12-f6cc4e10.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r14-35603e1c/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r14", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
（无）

## Verdicts
- §1 OK — outline-ch12:§本质 / 大纲原则
- §1.0 OK — outline-ch12:§1.0, outline-ch12:§Ch1 大纲（理论）
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1, fact:fact#F2
- §1.2 OK — outline-ch12:§1.0, fact:fact#F1, fact:fact#F3
- §1.3 OK — outline-ch12:§1.0
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — §2.1, fact:fact#F1
- §2.3 OK — outline-ch12:§2.3, outline-ch12:§2.4, fact:fact#F2, fact:fact#F3
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F1
- §2.7 RESOLVED — F-9d3afe143e29 — "两者入口寄存器与换栈指令各异，语义同一：先设栈、再跳转。"
- §2.6 OK — outline-ch12:§2.8, fact:fact#F3

## Probes
- 跳读点: §2.6 本章小结 —— 四时刻对照表把链接、装载、映射、进入各自的 C 产物与 J1–J4 落点汇在一处，读完 §2.1–§2.5 后从这里回收全章即可，不必回读正文。
- 结构判定: 标题层级（1 → 1.0–1.4；2 → 2.0–2.5、2.7、2.6）与 §2.0 导读声明的路线一致；§2.7 先于 §2.6 的编号倒序已在导读里交代，按导读读不会迷路。

SUBAGENT WORK END
