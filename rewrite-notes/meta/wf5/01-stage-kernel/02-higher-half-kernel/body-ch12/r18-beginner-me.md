<!-- wf5 {"body_sha": "a1bd6a64e5f88bbf84230ffcdc89fa7015d1a38c0e207f304e459e86c2337035", "commit": "987aa3f387bb7186601a67ca822b7dfa6bfb6a40", "dispatch": "ses_wf502highebodych118beginn6d5b4265a160", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r18-2bc3acc0/artifact/body-ch12-0f4b29a7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r18-2bc3acc0/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r18", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings

- [P3] §1.2 — J3 判据首次出现 `CR3`，只有作用描述「把页目录基址写入 CR3」，没有行内说明它是页目录基址寄存器（正式定义在 §2.4 开头）。 — 在首次出现处加括注「CR3（页目录基址寄存器）」。 — 依据: outline-ch12:§1.0, outline-ch12:§Ch1 大纲（理论）
- [P3] §2.1 — 「两个 `AT()` 表达式只在某段虚拟地址恰好为 0xF0400000 时相等」没有指名是哪两个，读者要读到本节末的反例才拼出来。 — 写全 `AT(ADDR(sec) - _kern_offset)` 与 `AT(_kern_phys_base)`。 — 依据: outline-ch12:§2.1, fact:fact#F1
- [P3] §2.2 — 「减法保留低 28 位、掩码保留低 27 位」里的 28 没有来历（前句只说 0xF0000000 低 27 位为 0）。 — 补一句「0xF0000000 的低 28 位全为 0，故减法不改变低 28 位」。 — 依据: outline-ch12:§2.2, fact:fact#F4
- [P3] §2.4 — 「除以 4MB 得下标 961」只给结果，读者无法自查。 — 补算式 `0xF0400000 ÷ 0x400000 = 0xF04 ÷ 4 = 961`。 — 依据: outline-ch12:§2.3, fact:fact#F3

## Verdicts

- §1 OK — 对照: outline-ch12:§本质 / 大纲原则, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — 对照: outline-ch12:§1.0
- §1.1 OK — 对照: outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — 对照: outline-ch12:§1.0, outline-ch12:§Ch1 大纲（理论）
- §1.3 OK — 对照: outline-ch12:§1.0
- §1.4 OK — 对照: outline-ch12:§1.2
- §2 OK — 对照: outline-ch12:§本质 / 大纲原则, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 对照: outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照: outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — 对照: outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照: outline-ch12:§2.1, outline-ch12:§2.2
- §2.3 OK — 对照: outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — 对照: outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — 对照: outline-ch12:§2.3, fact:fact#F3
- §2.7 OK — 对照: outline-ch12:§2.7, fact:fact#F2
- §2.8 OK — 对照: outline-ch12:§2.8

## Probes

- 未读懂处: §2.4 的「除以 4MB 得下标 961」我停了一下，只能用 0xF04 ÷ 4 心算核对。
- 回读: §2.1 的「两个 AT() 表达式」我回读到本节末的反例才确定指哪两个。
- 结构判定: Ch1 四时刻与 Ch2 各节的对应在 §1.1 与 §2.0 两处都有交代，路线没有断裂。
- 外部知识缺口: §1.2 J3 的 CR3 在 Ch1 没有行内定义，正式定义要到 §2.4。

SUBAGENT WORK END
