<!-- wf5 {"body_sha": "604a67255e6cf8871f66f546e3db1a22168153d002b46709008e7f16a75e32da", "commit": "6f43a4ba9f238c16d3d6d66b5ff2e403c9bbb2f5", "dispatch": "ses_wf502higheoutline05editor6ac51b59774a", "reads": {"prompt/briefs/editor-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r05-73066b7a/editor-outline.prompt.md": 1.0}, "role": "editor-outline", "round": "r05", "rules": "cfea16e1578182cf", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
- [P2] §2.7 — 讲什么把 §2.2 的 x86-32 入口寄存器与 §2.3 的换栈跳转完整重讲一遍，相邻节重复同一件事，对照节的重点被稀释。x86-32 一侧压成一句回指「见 §2.2/§2.3」，只保留对照必需的寄存器名，篇幅交给 ARM32 的 r0/r1 与 kinfo 交接。依据: §2.7, §2.2, §2.3, fact:fact#F2, fact:fact#F3
- [P3] §1.1 — 四态与展开位置的对应写法不一致：第三态写成「§2.3 的恒等/高半映射（§2.3）」重复括注，第四态标成「§2.3 的换栈跳转（§2.2/§2.3）」却把 §2.2 藏在括注里。每态只写一个主节号，第四态写成「§2.2 的入口寄存器 + §2.3 的换栈跳转」，删去重复括注。依据: §1.1, §2.2, §2.3
- [P3] §2.7 — 节号说明「§2.5–§2.6 不设节，本章对照节沿用 §2.7」留下编号缺口和「沿用」这种过程措辞，读者会去找不存在的 §2.5/§2.6。若 §2.7 是固定编号，在章首一次性说明对应关系；否则把对照节改为 §2.5 并删去该说明。依据: §2.7, §Ch2 大纲（C 源码分析）
- [P3] §Ch3（不在本篇） — 「Ch1/Ch2 只做概念反例」与构件声明「失败对照归 Ch3」、各节「失败形态」三处说法没有对齐，读者不知道 Ch1/Ch2 允许写到哪一层。统一措辞为「局部失败形态可作教学反例；失败对照只在 Ch3」。依据: §Ch3（不在本篇）, §构件声明

## Verdicts
- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — §本质 / 大纲原则, scope:scope#本篇主线
- §本质 / 大纲原则 OK — scope:scope#本篇主线
- §构件声明 OK — scope:scope#纳入范围, scope:scope#排除范围
- §Ch1 大纲（理论） OK — §1.0, §1.1, scope:scope#本篇主线
- §1.0 OK — §1.1, scope:scope#本篇主线
- §1.1 OK — §1.0, fact:fact#F1
- §Ch2 大纲（C 源码分析） OK — §2.1, §2.4, fact:fact#F1
- §2.1 OK — fact:fact#F1
- §2.2 OK — fact:fact#F2
- §2.3 OK — fact:fact#F3
- §2.4 OK — fact:fact#F4
- §2.7 OPEN — 依据: §2.7, §2.2, §2.3, fact:fact#F2, fact:fact#F3
- §Ch3（不在本篇） OK — scope:scope#越界检查

## Probes
- 结构冗余: §2.7 与 §2.2/§2.3 在 x86-32 入口寄存器、换栈跳转上重复；对照节只需回指，主体应放在 ARM32 差异。
- 最强结构风险: §2.7 重复 §2.2/§2.3 的 x86-32 路径；为什么仍成立：四时刻主线由 §1.0→§2.4 完整闭环，§2.7 只承担对照，重复不改变语义，修法也只是回指。

SUBAGENT WORK END
