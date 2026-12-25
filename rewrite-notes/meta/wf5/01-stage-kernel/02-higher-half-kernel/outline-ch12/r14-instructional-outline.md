<!-- wf5 {"body_sha": "50033e57b9c40dbe644d2ef86b2d9e26b1c7bb8ed1167d095992591c15c45520", "commit": "0811761e2924aa78537a585959ff973069819484", "dispatch": "ses_wf502higheoutline14instru4187050b50eb", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r14-d53cdc03/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r14", "rules": "bd09d2a4b7ff84ca", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
- [P3] §2.3 — 「段归属证据见 §2.5」指向本大纲不存在的节（全篇只有 §2.1–§2.4、§2.7、§2.8），读者按指路找不到证据 — 把括注改为指向本节锚点 `mpx.S:k_initial_stack` 与 §2.1 的 `.unpaged_*`/高半分组说明，或补一句 `mpx.S` 归高半 `.bss` 的证据 — 依据: §02-higher-half-kernel — Ch1&&Ch2 大纲, §2.1
- [P3] §2.4 — 「栈落点见 §2.3/§2.5」同样引用不存在的 §2.5 — 改为「栈落点见 §2.3」或指向补出的证据位置 — 依据: §02-higher-half-kernel — Ch1&&Ch2 大纲, §2.3
- 前置缺口: §1.1 → §2.2 — 装载器地址来源依赖 §2.1 的 `_kern_offset`/`AT()` 与 §2.2 的 `LOADADDR` 掩码对账，两节均已给出具体例子与失败形态，无悬空前置。

## Verdicts
- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — 对照 scope:scope#本篇主线, scope:scope#越界检查, §本质 / 大纲原则
- §本质 / 大纲原则 OK — 对照 scope:scope#本篇主线, fact:fact#F1, fact:fact#F3
- §构件声明 OK — 对照 scope:scope#越界检查, §Ch3（不在本篇）, §2.8
- §Ch1 大纲（理论） OK — 对照 scope:scope#本篇主线, §1.0, §1.1, §1.2
- §1.0 OK — 对照 scope:scope#本篇主线, fact:fact#F1, fact:fact#F3
- §1.1 OK — 对照 scope:scope#本篇主线, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §1.2 OK — 对照 scope:scope#本篇主线, §1.1, §2.8
- §Ch2 大纲（C 源码分析） OK — 对照 scope:scope#本篇主线, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §2.1 OK — 对照 fact:fact#F1, §2.2, §2.4
- §2.2 OK — 对照 fact:fact#F4, §2.1
- §2.4 OK — 对照 fact:fact#F1, fact:fact#F3, §2.3
- §2.7 OK — 对照 fact:fact#F2, fact:fact#F3, §2.3, §2.4
- §2.8 OK — 对照 scope:scope#本篇主线, §2.1, §2.2, §2.3, §2.4, §2.7
- §Ch3（不在本篇） OK — 对照 scope:scope#排除范围, scope:scope#越界检查, §Ch3（不在本篇）
- §2.3 RESOLVED — F-9fc49b853c0a — "两种寻址分别为：`mov $k_initial_stktop, %esp` 携带绝对地址"

## Probes
- 结构判定: 检查过的最强结构风险是 §2.3 与 §2.4 的栈归属/落点依赖边指向不存在的 §2.5（已记 P3）；但 §2.3 已给出 `mpx.S:k_initial_stack` 锚点与「定义在 `mpx.S` 的 `.bss`」、§2.4 已说明 `_kern_size` 覆盖到 `.bss` 尾段，依赖边 §1.1→§2.1→§2.2→§2.3→§2.4 完整，不依赖 §2.5 即可成立。
- 未读懂处: 无（J1–J4 与四时刻在 §1.0、§1.1 有定义，各概念首次出现处均给定义或指向展开节）。
- 可删句: 无（§1.2 与 §2.8 重复前节锚点属小结回收，可保留）。
- 回读: §1.1 的「身份—地址来源—展开位置」三列均可回指 §2.1/§2.2/§2.3/§2.4，章末 §2.8 掌握物与 §1.0 的 J1–J4 对账闭环。

SUBAGENT WORK END
