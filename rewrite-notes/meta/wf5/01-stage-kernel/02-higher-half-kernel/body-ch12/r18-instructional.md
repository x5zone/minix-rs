<!-- wf5 {"body_sha": "48b13435c0c8dd54b25e1da7745d298be376a4603771641616f28cc5c0925c03", "commit": "987aa3f387bb7186601a67ca822b7dfa6bfb6a40", "dispatch": "ses_wf502highebodych118instrub36835f23bd2", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r18-2bc3acc0/artifact/body-ch12-0f4b29a7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r18-2bc3acc0/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r18", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §1.1 — 「unpaged 段」首现未定义，Ch1 术语候选无它，读者到 §2.2A 才认识。最小修法：改「低半段」或加括注「见 §2.2A」。依据: outline-ch12:§1.1
- [P3] §2.0 — 「§2.6 不设节」是编号缺口的元信息，正式文档不宜解释不存在的节。最小修法：删去该括注。依据: outline-ch12:§Ch2 大纲（C 源码分析）
- [P3] §2.2A 两段式布局：unpaged 段与高半段 — ARM 名单里的 `${BSP_OBJS_UNPAGED}` 未定义，属参考手册式细节。最小修法：删去或加一句说明。依据: outline-ch12:§2.1
- [P3] §2.5 — `k_stacks_start`/`k_stacks_end` 提过即弃，增加工作记忆负担。最小修法：删去，只留与栈顶判定有关的 `k_boot_stack`/`k_boot_stktop`。依据: outline-ch12:§2.3
- [P3] §2.8 — 小结首现具体装载器名「GRUB 等」，小结不应新增事实。最小修法：改「外部装载器」。依据: outline-ch12:§2.8

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1
- §1.2 OK — outline-ch12:§1.0
- §1.3 OK — outline-ch12:§1.0
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, fact:fact#F1
- §2.3 OK — outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F3
- §2.7 OK — outline-ch12:§2.7
- §2.8 OK — outline-ch12:§2.8

## Probes
- 未落地前置: §1.2 J3 用「页目录」「CR3」作可观测判据，而 §1.0 的前置只承诺「虚拟地址经页表访问物理页」；页目录是 x86 两级页表的上层，正文到 §2.4 才解释，Ch1 读者在这里没有落点。
- 依赖图: Ch1 的新概念（PT_LOAD、VMA/LMA、恒等映射、高半、符号值/可访问性、J1–J4）在 §1.1–§1.2 成链；Ch2 从 §2.1 的 VMA/LMA 出发，分叉到 §2.2/§2.2A（装载与命名）、§2.3（入口与寻址）、§2.4（建表）、§2.5（栈落点），§2.7 对照 ARM32，§2.8 回收；没有只出现不再使用的关键概念。
- 结构判定: Ch2 的节序是链接→装载→入口→映射，与大纲的链接→装载→映射→入口不同；§2.0 说明了理由，§1.1 与 §2.8 各给一次四时刻对照，读者不必同时持有两套编号，可接受。
- 工作记忆: §2.4 集中了三个函数、五步与两张位表，是本章负荷峰值；有 §2.4.1 分节和代码块支撑，仍可跟随，不建议再拆。

SUBAGENT WORK END
