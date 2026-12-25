<!-- wf5 {"body_sha": "4f6f86b19dfeca6e48d36b778eec7dfe77ba34eee576c151c7c23d2f291e6d4d", "commit": "dd0e23183a30be9c2986b47d0f391333eb8bef9f", "dispatch": "ses_wf502highebodych146instrud8f74102bd51", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r46-9c137d5d/artifact/body-ch12-72878319.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r46-9c137d5d/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r46", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "1dd77959724a07fa21e4823239c3439edbfc37e28fdec63cc2903ce1537e5b85"}} -->
## Findings
- [P3] §2.0 — 导读把 §2.5 归入“运行期映射”并排在 §2.4 之前，与“按 C 源码的实际小节顺序展开”的表述易生错位 — 改为按正文小节顺序列出 §2.3 映射、§2.4 入口、§2.5 初始栈落点（或明说 §2.5 按时刻归入映射） — 依据: §2.3, §2.4, §2.5

## Verdicts
- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）、outline-ch12:§构件声明、§1.0
- §1.0 OK — 对照 outline-ch12:§1.0、§2.2
- §1.1 OK — 对照 outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — 对照 outline-ch12:§1.0、outline-ch12:§1.2
- §1.3 OK — 对照 outline-ch12:§本质 / 大纲原则、§2. C 源码分析
- §1.4 OK — 对照 outline-ch12:§1.2、§1. 概述
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、§2.0
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、§2.8
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F1
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 outline-ch12:§2.1、outline-ch12:§2.2
- §2.3 OK — 对照 outline-ch12:§2.3、fact:fact#F3
- §2.4 OK — 对照 outline-ch12:§2.4、fact:fact#F2
- §2.5 OK — 对照 outline-ch12:§2.4、outline-ch12:§2.3
- §2.7 OK — 对照 outline-ch12:§2.7、outline-ch12:§本质 / 大纲原则
- §2.8 OK — 对照 outline-ch12:§2.8、outline-ch12:§Ch2 大纲（C 源码分析）

## Probes
- 未落地前置: §2.5 末尾引用的 kinfo.bootstrap_start/bootstrap_len 与 add_memmap 依赖 01 篇的启动内存账模型，本章只给一句语义说明，未展开字段定义与释放机制
- 概念依赖: §1.1 的四时刻与 VMA/LMA/恒等映射是总纲，§1.2 J1–J4 承接之；§2.1→§2.2→§2.2A→§2.3→§2.4→§2.5 依次落点，§2.7 复用 §2.4 做 ARM32 对照，§2.8 回收
- 引入顺序: 双地址与 AT() 在 §2.1 先于 §2.2 的 LOADADDR 对账；unpaged 改名机制在 §2.2A 先于 §2.5 的 mpx.o 段归属判定，依赖链完整
- 章末掌握物: §1.4 回收四时刻、J1–J4 与符号值/可访问性；§2.8 按四时刻给 C 源落点并单列 J1–J4 索引，两章“学会什么”均有落点
- 负荷评估: §2.3 概念最密（五步建表、三函数解码、两张位表），已用步骤表、逐条解码和 §2.3.1 位表分段，负荷可控
- 悬空概念: 未发现未定义即使用的幽灵概念；§1.2/§1.3/§2.1/§2.4 的 §3.1/§3.3/§4.1/§4.4/§5.0/§5.2 属后续章前向引用
- 节序建议: 保持 §2.1→§2.2→§2.2A→§2.3→§2.4→§2.5 的现有节序，§2.3 先于 §2.4 符合“映射先于进入”的前提教学顺序
- 结构判定: 对照构件声明，Ch1/Ch2 均有小结且无失败对照/问题入口/最小复算/术语表独立构件，术语均行内首次定义，三架构对照两处均点明语义同一

SUBAGENT WORK END
