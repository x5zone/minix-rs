<!-- wf5 {"body_sha": "3bf025a10e6adc56fe8cdac8133dfa513d5c83695d50ad262df225d3a0a81776", "commit": "7118b191b37eeb305cff23773a05919160996ef9", "dispatch": "ses_wf502highebodych134editor32655e02febe", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r34-1faa2243/artifact/body-ch12-febfb850.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r34-1faa2243/editor.prompt.md": 1.0}, "role": "editor", "round": "r34", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
DISPATCH-ID: ses_wf502highebodych134editor32655e02febe

## Findings
- [P2] §2.3 — 逐行解码第 2 条把哨兵槽、帧指针链、`%ebp` 清零来源与低半临时栈细节塞进同一句，`call` 位移推导整段也无断句，超载段落打断换栈与跳转主线 — 把低半临时栈括注移到入口约定段（或只留 §4.4 指针），位移推导拆成“公式—补码范围—回绕”三句 — 依据: §1.2, outline-ch12:§2.4
- [P3] §2.4 — 末尾 Rust 对照句用未译英文 `supervisor-only`、同一句两次指向 §4.3，且前文“全铺”是生硬缩写 — 改为“仅内核态可访问”、合并重复指路、“全铺”改“全部铺开” — 依据: §2.4, outline-ch12:§2.3
- [P3] §2.5 — 证据表第 1 行复述 §2.2A.2 的 `mpx.o` 改名名单推导，同一知识点让读者第二次付费 — 压成“见 §2.2A.2：`mpx.o` 不在改名名单”，只保留收段次序与栈定义标签两条证据 — 依据: §2.5, outline-ch12:§2.3

## Verdicts
- §1 OK — §1. 概述, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — §1.0, outline-ch12:§1.0
- §1.1 OK — §1.1, outline-ch12:§1.1
- §1.2 OK — §1.2, outline-ch12:§1.0
- §1.3 OK — §1.3, outline-ch12:§本质 / 大纲原则
- §1.4 OK — §1.4, outline-ch12:§1.2
- §2 OK — §2. C 源码分析, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — §2.1, outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — §2.2, outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§2.1
- §2.3 OPEN — 依据: §1.2, outline-ch12:§2.4
- §2.4 OK — §2.4, outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — §2.5, outline-ch12:§2.3
- §2.7 OK — §2.7, outline-ch12:§2.7
- §2.8 OK — §2.8, outline-ch12:§2.8

## Probes
- 可删句: §2.0 本章导读整段以箭头罗列节号路线（链接→装载→入口→映射→ARM32→小结），与 §1.0 末句及各级标题重复，删去不影响论证。
- 结构判定: 按章型判 Ch1（四时刻+J1–J4+小结）与 Ch2（必要 C 源+逐段解码+小结）均讲透，未参考手册化，三架构对照点明“实现各异、语义同一”。
- 回读: 各节都能说出“为什么需要这些机制”：链接双地址、装载对账、先恒等后高半、先建表后开分页、换栈与跳转成对。
- 未读懂处: 除 §2.3 第 2 条括注外无；换栈与两种寻址的对照表可复核。

SUBAGENT WORK END
