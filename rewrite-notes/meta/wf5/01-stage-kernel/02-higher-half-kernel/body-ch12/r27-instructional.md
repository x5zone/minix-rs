<!-- wf5 {"body_sha": "75819cbf7cd2d6b2a706adc27697881cd39ca1cbf07104aaa2401f6c819a2fa3", "commit": "e402821118dfcdd7dbdf823ac16fa9a552bcf838", "dispatch": "ses_wf502highebodych127instrub8f54699c724", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r27-5db8ae01/artifact/body-ch12-030e5d35.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r27-5db8ae01/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r27", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P1] §2.1 — 大纲「构件声明」Ch2 行声明失败对照为无（归 Ch3），正文却以“把五处 `AT()` 都写成 `AT(_kern_phys_base)` 会怎样”与“只删掉 `AT()`、保留高地址的 VMA 会怎样”两段完整反事实推演保留其功能 — 压成一句局部失败形态或删除，完整失败推演留 Ch3 — 依据: outline-ch12:§构件声明, outline-ch12:§2.1
- [P1] §2.2A 两段式布局：unpaged 段与高半段 — 小节 §2.2A.4 以“失败推演：`pg_utils.o` 移出改名名单”整节保留大纲声明为无的失败对照功能 — 删除该小节，失败对照留 Ch3 — 依据: outline-ch12:§构件声明, outline-ch12:§2.2
- [P1] §2.3 — “三条推演（只换栈不跳、只跳不切、把换栈挪进 `kmain` 内部）”是完整失败对照，违反 Ch2 失败对照声明为无 — 压成一句 J4 失败形态或删除 — 依据: outline-ch12:§构件声明, outline-ch12:§2.4
- [P1] §2.4 — “把 `pg_identity()` 排到 `pg_mapkernel()` 之后会怎样”及其三点推演以另一标题保留被删的失败对照构件功能 — 压成一句顺序后果或删除，§2.8 表中复述同步收敛为结论 — 依据: outline-ch12:§构件声明, outline-ch12:§2.3
- [P1] §2.5 — “假设栈定义落在 `.unpaged_bss`（低半）会怎样”及两重后果是完整失败对照，违反构件声明 — 压成一句掉段后果或删除 — 依据: outline-ch12:§构件声明, outline-ch12:§2.3

## Verdicts
- §1 OK — 依据: outline-ch12:§构件声明, outline-ch12:§Ch1 大纲（理论）, fact:fact#F1
- §1.0 OK — 依据: outline-ch12:§1.0, outline-ch12:§构件声明
- §1.1 OK — 依据: outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — 依据: outline-ch12:§Ch1 大纲（理论）, outline-ch12:§1.0
- §1.3 OK — 依据: outline-ch12:§1.0, fact:pre
- §1.4 OK — 依据: outline-ch12:§1.2, outline-ch12:§构件声明
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§构件声明
- §2.0 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OPEN — 依据: outline-ch12:§构件声明, outline-ch12:§2.1
- §2.2 OK — 依据: outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OPEN — 依据: outline-ch12:§构件声明, outline-ch12:§2.2
- §2.3 OPEN — 依据: outline-ch12:§构件声明, outline-ch12:§2.4
- §2.4 OPEN — 依据: outline-ch12:§构件声明, outline-ch12:§2.3
- §2.5 OPEN — 依据: outline-ch12:§构件声明, outline-ch12:§2.3
- §2.7 OK — 依据: outline-ch12:§2.7, outline-ch12:§构件声明
- §2.8 OK — 依据: outline-ch12:§2.8, outline-ch12:§构件声明

## Probes
- 未落地前置: §2.1 使用 ELF 程序头的 `p_paddr` 时，程序头字段布局要到 §2.2 才展开，§1.0 只给了“程序头给出可加载段清单”一句基础。
- 概念依赖: §1.1 四时刻 → §1.2 J1–J4 → §2.1 链接/AT() → §2.2/§2.2A 装载与改名 → §2.3 入口 → §2.4 建表 → §2.5 栈落点 → §2.7 架构对照 → §2.8 回收；无悬空概念。
- 引入顺序: §2.0 已声明入口先于映射的节序调整，并指回 §1.1 的四时刻次序；VMA/LMA、PT_LOAD、CR3 等先定义后使用。
- 章末掌握物: §1.4 回收四时刻、J1–J4 与符号值/可访问性；§2.8 以四时刻表加 J1–J4 索引给出 C 落点，呼应大纲的“学会什么”。
- 工作记忆: §2.1 概念密度最高（SECTIONS、AT()、孤儿段、NOBITS），但按节选—逐行解码—对照表分层，未构成读不下去。
- 结构判定: 对照大纲「构件声明」表，Ch1/Ch2 的失败对照声明为无；正文在 §2.1、§2.2A、§2.3、§2.4、§2.5 以“会怎样/失败推演/三条推演/假设”保留其功能，已列 P1。
- 三架构句: §2.7 首尾两句均写“语义同一/指令各异”，§2.2A.3 与 §2.3 各自写明“同一形状”“分工相同”，共同语义有点明。
- 节序建议: 维持现有“链接→装载→入口→映射”次序；§2.0 已交代与 §1.1 语义次序的差别，不宜再调。

SUBAGENT WORK END
