<!-- wf5 {"body_sha": "9ad0c5f12ec62091b16a2a7f1e3477512f5a73350d12707a4dc95a8148061183", "commit": "59929f12e9d2b5f6cb947c3f0f32dabb937587de", "dispatch": "ses_wf502highebodych107naviga76b3b6897c95", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r07-70750681/artifact/body-ch12-311219f0.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r07-70750681/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r07", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.6 — 本章小结收在架构差异上，没有把读者交给下一章，而 outline 的 §2.8 写明小结要「交给 Ch3 设计对照」。 — 末行补一句「这些事实交给 Ch3：从设计契约重看链接、摆放、映射、进入的取舍。」 — 依据: outline-ch12:§2.8

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, outline-ch12:§构件声明, fact:pre
- §1.0 OK — outline-ch12:§1.0, outline-ch12:§1.1
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.0, outline-ch12:§1.1
- §1.3 OK — outline-ch12:§1.0, §1
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§构件声明, fact:pre
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.3, fact:fact#F1
- §2.3 OK — outline-ch12:§2.3, outline-ch12:§2.4, outline-ch12:§2.7, fact:fact#F2
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F3
- §2.6 OK — outline-ch12:§2.8

## Probes
跳读点: §2.4.1 的两张位表 — 只用于查 §2.4 解码里出现的常量；第一遍读 §2.4 可跳过，核对 CR0/CR4 位号或掩码时再回来。
结构判定: Ch1 是总纲（四时刻 + J1–J4），Ch2 按链接→装载→入口→映射展开；§2.3 先于 §2.4/§2.5 的倒装已在 §2.0 说明理由，可接受。
回读: §2.3 的补码位移推导与 §2.5 的段归属三行证据各需回读一次；其余小节读首段即可定位。

SUBAGENT WORK END
