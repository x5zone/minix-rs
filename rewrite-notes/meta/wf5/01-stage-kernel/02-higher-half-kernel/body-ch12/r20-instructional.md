<!-- wf5 {"body_sha": "aae4ba9f11fb98326c681ce17cccb97e81edc4a5eb5195c3074ac1c027e9567d", "commit": "43829b60159c1dbaa01b1be5b34abd97baa3b62b", "dispatch": "ses_wf502highebodych120instruf6287ca3168b", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r20-cf4c045e/artifact/body-ch12-4fce422e.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r20-cf4c045e/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r20", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.1 — 第 123 行的句子把「`AT(ADDR(sec) - _kern_offset)` 与 `AT(_kern_phys_base)`」连写了两遍（「…这`AT(ADDR(sec) - _kern_offset)` 与…」），句子读不通。 — 删掉「这」及其后的重复片段，只保留一遍「`AT(ADDR(sec) - _kern_offset)` 与 `AT(_kern_phys_base)` 只在某段虚拟地址恰好为 0xF0400000 时相等」。 — 依据: §2.1、outline-ch12:§2.1
- [P3] §2.2A — 子标题与内容不符：2.2A.1「段落点」不成词（应为「对象落点」）；2.2A.2 在 mpx.o 之后还讲两套命名机制、对象落点表与常量双名，标题盖不住。 — 2.2A.1 改为「对象落点」；2.2A.2 改为「名单计数、mpx.o 落点与两套命名」。
- [P3] §2.7 — 「（编号按上游大纲：§2.6 留空。）」里的「留空」易读成存在一个空的 §2.6，而正文并没有这一节。 — 改为「（编号按上游大纲：不设 §2.6。）」。

## Verdicts
- §1 OK — 对照 §1、outline-ch12:§Ch1 大纲（理论）、outline-ch12:§构件声明
- §1.0 OK — 对照 §1.0、outline-ch12:§1.0
- §1.1 OK — 对照 §1.1、outline-ch12:§1.1
- §1.2 OK — 对照 §1.2、outline-ch12:§1.2
- §1.3 OK — 对照 §1.3、outline-ch12:§1.0
- §1.4 OK — 对照 §1.4、outline-ch12:§Ch1 大纲（理论）
- §2 OK — 对照 §2、outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 对照 §2.0、outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OPEN — 依据: §2.1、outline-ch12:§2.1
- §2.2 OK — 对照 §2.2、outline-ch12:§2.2、fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 §2.2A 两段式布局：unpaged 段与高半段、outline-ch12:§2.2
- §2.3 OK — 对照 §2.3、outline-ch12:§2.3、outline-ch12:§2.4、fact:fact#F2
- §2.4 RESOLVED — F-fad46c6b30c5 — "**Rust 侧对照**：恒等映射不置 USER，避免依赖上述前提；`pg_mapkernel` 也不置 USER（内核地址 supervisor-only）。"
- §2.5 OK — 对照 §2.5、outline-ch12:§2.3、fact:fact#F1、fact:fact#F3
- §2.7 OK — 对照 §2.7、outline-ch12:§2.7
- §2.8 OK — 对照 §2.8、outline-ch12:§2.8

## Probes
- 未落地前置: §2.5 的假设推演依赖「kmain 之后切换页目录」这个动作，但本篇 Ch1–Ch2 没有交代它在哪里发生、由哪段代码完成。
- 节序判定: 正文把入口（§2.3）排在运行期映射（§2.4）之前，与 outline-ch12:§Ch2 大纲（C 源码分析）的 映射→入口 次序相反；§2.0 已说明理由（先交代控制流起点），按控制流读更顺，判为可接受。
- 工作记忆: §2.4 是全章最重的一节（五步建表、三个函数、两张大表），最长的单段反例约 659 字符；§2.4.1 的位表在节末提供查表缓冲，负荷可接受。

SUBAGENT WORK END
