<!-- wf5 {"body_sha": "7c3eddd745b1cddd25ab3ffd15a51ddf1d0269200aad8524ecc65e9efe0342f7", "commit": "79bd5faa584eff641cb367ad97c1af64abf4d6ee", "dispatch": "ses_wf502highebodych141naviga917e86274bbc", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r41-a4a258cf/artifact/body-ch12-46a311cc.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r41-a4a258cf/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r41", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
（无）

## Verdicts
- §1 OK — 对照 §1、§1.0、outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — 对照 §1.1、§2.2、outline-ch12:§1.0
- §1.1 OK — 对照 §1.2、§2.1、§2.3、outline-ch12:§1.1
- §1.2 OK — 对照 §2.1、§2.3、§2.4、§2.5、outline-ch12:§1.0、fact:fact#F1
- §1.3 OK — 对照 §1.4、§2.3、§2.5、outline-ch12:§1.0
- §1.4 OK — 对照 §1.1、§1.2、outline-ch12:§1.2
- §2 OK — 对照 §2.0、outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 对照 §2.1、§2.2、§2.2A 两段式布局：unpaged 段与高半段、§2.3、§2.4、§2.5、§2.7、§2.8、outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照 §1.2、§2.2、outline-ch12:§2.1、fact:fact#F1
- §2.2 OK — 对照 §1.1、§2.1、outline-ch12:§2.2、fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 §2.1、§2.5、§2.8、outline-ch12:§2.1
- §2.3 OK — 对照 §1.2、§2.4、§2.5、§2.7、outline-ch12:§2.4、fact:fact#F2
- §2.4 OK — 对照 §1.2、§2.5、outline-ch12:§2.3、fact:fact#F3
- §2.5 OK — 对照 §1.2、§2.2A 两段式布局：unpaged 段与高半段、§2.4、outline-ch12:§2.3、fact:fact#F1
- §2.7 OK — 对照 §2.2A 两段式布局：unpaged 段与高半段、§2.3、§2.5、§2.8、outline-ch12:§2.7
- §2.8 OK — 对照 §1.2、§2.1、§2.2、§2.3、§2.4、§2.5、§2.7、outline-ch12:§2.8

## Probes
- 跳读点: §2.4.1 建表位与常量 — 位号与常量速查表，主线读者可跳过，按 §2.4 正文位名回查
- 结构判定: 四时刻地图在 §1.1 与 §2.8 首尾闭环，§2.3 入口先于 §2.4 映射的次序已在 §2.0 说明
- 回读: §2.3 的 call 位移推导与 §2.5 的栈落段结论分别有 §1.2 的 J4/J2 回收，不必回读前文

SUBAGENT WORK END
