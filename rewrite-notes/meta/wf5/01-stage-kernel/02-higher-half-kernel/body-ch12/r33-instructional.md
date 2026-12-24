<!-- wf5 {"body_sha": "2bf336d23d17c7bcf2abdaec006856adb0aa0953176e13a6627aed9fcb4d9b45", "commit": "28f1fdd1a8d3ce50cdf9875c07a36bbc0dbaf483", "dispatch": "ses_wf502highebodych133instru32f02fd0c599", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r33-9222bbe5/artifact/body-ch12-b13ab53f.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r33-9222bbe5/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r33", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P1] §1 — Ch1 章首段把交接载荷写成 `KernelInfo`，在理论章引入项目/Rust 标识符，`tools/chapter-contract-check.py` 报「Ch1 含禁用项目标识符：KernelInfo」 — 删去 `KernelInfo` 一项，改用 §1.3 已用的「来源记录、内存账、引导资源与发送侧」或泛称「交接载荷」，篇首引文同句一并删 — 依据: outline-ch12:§构件声明, outline-ch12:§1.0
- [P1] §2.5 — Ch2 出现 Rust 项目名 `KernelInfo::kern_stack_top()`，`tools/chapter-contract-check.py` 报「Ch2 含 Rust 项目名/路径：KernelInfo」，C 源码分析章不该引入 Rust 类型 API — 删去该 API 名，只留「Rust 侧从 `kern_virt_base + kern_size` 现算栈顶（决策见 §3.3）」，或把整句 Rust 侧说明移到 §3.3 — 依据: outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§2.3
- [P3] §2.3 — 末段直接以 `load_stack` 指低半临时栈，而前文只给出栈顶标签 `load_stack_start`，读者要自行把它认成同一栈 — 首次出现处写成「低半临时栈 `load_stack`（栈顶 `load_stack_start`）」，或把该句改成「低半临时栈」 — 依据: outline-ch12:§2.3
- [P3] §2.7 — 末句「§2.6 无独立内容；编号从 §2.5 直接跳到 §2.7。」是编号元注释，属于正文不该保留的结构说明 — 删去该句，让标题直接从 §2.5 过渡到 §2.7（编号沿用上游大纲，无需在正文解释） — 依据: outline-ch12:§2.7, outline-ch12:§2.8

## Verdicts
- §1 OPEN — 依据: outline-ch12:§构件声明, outline-ch12:§1.0
- §1.0 OK — outline-ch12:§1.0, outline-ch12:§Ch1 大纲（理论）
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.0, fact:fact#F1
- §1.3 OK — outline-ch12:§1.0
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.3, fact:fact#F1
- §2.3 OK — outline-ch12:§2.3, outline-ch12:§2.4, fact:fact#F2, fact:fact#F3
- §2.4 OK — outline-ch12:§2.3, fact:fact#F1, fact:fact#F3
- §2.5 OPEN — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.7 OK — outline-ch12:§2.7, fact:fact#F2, fact:fact#F3
- §2.8 OK — outline-ch12:§2.8, outline-ch12:§2.1, outline-ch12:§2.2, outline-ch12:§2.3, outline-ch12:§2.4, outline-ch12:§2.7

## Probes
- 未落地前置: §1.0 只列 ELF 程序头与分页直觉两条前置，未给 01 篇交接载荷字段（§2.4 用 kinfo.mem_high_phys，§2.5 用 kinfo.bootstrap_start/bootstrap_len）的一页回顾，读者需回查 01 篇。
- 结构判定: 正文把入口（§2.3）放在运行期映射（§2.4/§2.5）之前，§2.0 已说明「先交代控制流起点」；依赖链 §2.1→§2.2/§2.2A→§2.3→§2.4→§2.5 成立，节序可保留。
- 新概念依赖: 四时刻→J1–J4→链接/装载落点→两段式段归属→入口→建表→栈落点逐层承接，未发现除 §2.3 的 load_stack 之外的悬空概念。
- 章末掌握物: §1.4 回收四时刻与 J1–J4 并交接 Ch2，§2.8 用四时刻表与 J1–J4 索引回收 C 源落点，覆盖 outline-ch12:§1.2 与 §2.8 的「学会什么」。
- 构件声明: Ch1/Ch2 声明失败对照为无，正文没有「失败对照」标题或整节；各节失败形态是 outline 教学要点明确要求的局部反例，术语行内定义，无术语表。
- 三架构对照: §2.2A.3、§2.3、§2.7、§2.8 的架构对照都点明共同语义（同一形状、分工相同、两架构语义同一、两边语义相同），不是只并列机制。
- 工作记忆: 最重的是 §2.3 的 call 位移推导与 §2.4.1 位表，前者分步推导、后者限定为论证用到的位，负荷可接受。
- 回读: 能复述四时刻、J1–J4、§2.1 的 AT() 对账、§2.4 五步次序与 §2.5 的栈落点证据。

SUBAGENT WORK END
