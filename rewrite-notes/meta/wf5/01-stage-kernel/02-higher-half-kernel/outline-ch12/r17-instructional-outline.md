<!-- wf5 {"body_sha": "c4aa6887abddbbb085719774e8d10a5a12b7af65d625b5723e3831d5ec1fb54f", "commit": "e507ae4537f870e38a4725f743dd15d2d44d661b", "dispatch": "ses_wf502higheoutline17instru14097180d39b", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r17-15d24930/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r17", "rules": "bd09d2a4b7ff84ca", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
（无）

## Verdicts
- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — §本质 / 大纲原则, §构件声明, scope:scope#本篇主线, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §本质 / 大纲原则 OK — §02-higher-half-kernel — Ch1&&Ch2 大纲, scope:scope#本篇主线, scope:scope#越界检查
- §构件声明 OK — §02-higher-half-kernel — Ch1&&Ch2 大纲, §本质 / 大纲原则, §Ch3（不在本篇）
- §Ch1 大纲（理论） OK — §1.0, §1.1, §1.2, fact:fact#F1
- §1.0 OK — §1.1, §2.1, §2.3, §2.4, scope:scope#排除范围
- §1.1 OK — §1.0, §2.1, §2.2, §2.3, §2.4
- §1.2 OK — §1.0, §1.1, §Ch2 大纲（C 源码分析）
- §Ch2 大纲（C 源码分析） OK — §2.1, §2.2, §2.3, §2.4, §2.7, §2.8, fact:fact#F1, fact:fact#F4
- §2.1 OK — fact:fact#F1, §1.0, §2.2, §2.3
- §2.2 OK — fact:fact#F4, §1.0, §2.1
- §2.3 OK — fact:fact#F1, fact:fact#F3, §1.0, §2.4
- §2.4 OK — fact:fact#F2, fact:fact#F3, §1.0, §2.3, §2.7
- §2.7 OK — fact:fact#F2, fact:fact#F3, §2.4, scope:scope#越界检查
- §2.8 OK — §2.1, §2.2, §2.3, §2.4, §2.7, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §Ch3（不在本篇） OK — §构件声明, scope:scope#越界检查, scope:scope#排除范围

## Probes
- 前置缺口: §2.2 的 LOADADDR 公式只标注正常路径 offset=0，正文需补一句 offset 来自 marks[MARK_START]，便于读者核对一般情形。
- 结构判定: SOUND。最强结构风险是 §1.0 把 J1–J4 四条不变量集中在一段，工作记忆负荷偏高；但 §1.1 用四时刻给每条不变量定位，§2.1–§2.4 逐项落到 C 源与失败形态，§1.2 与 §2.8 两次回收，依赖边闭合，因此结构成立。
- 三架构判定: §2.7 的对照落在 x86-32 与 ARM32 的 C 源入口与换栈事实，并明确写出「实现各异、语义同一」；riscv64 只标示意，未展开移植细节。

SUBAGENT WORK END
