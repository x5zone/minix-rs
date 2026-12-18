<!-- wf5 {"body_sha": "25c38bb7f310ef2f9c8e0a2d9320378d0f59a5aec7582bba10f6b95d98545cfa", "commit": "63b6ec5648b0e786b4a40bbe779384c0d260e3f1", "dispatch": "ses_wf502highebodych112instru78f1a3ed1c7e", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r12-7c46dc19/artifact/body-ch12-f9eb2510.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r12-7c46dc19/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r12", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
（无）

## Verdicts
- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — 对照 outline-ch12:§1.0
- §1.1 OK — 对照 outline-ch12:§1.1
- §1.2 OK — 对照 outline-ch12:§1.0、outline-ch12:§1.2
- §1.3 OK — 对照 outline-ch12:§1.0
- §1.4 OK — 对照 outline-ch12:§1.2
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F1
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 outline-ch12:§2.1、fact:fact#F1
- §2.3 OK — 对照 outline-ch12:§2.3、outline-ch12:§2.4、fact:fact#F2
- §2.4 OK — 对照 outline-ch12:§2.3、fact:fact#F3
- §2.5 OK — 对照 outline-ch12:§2.3、fact:fact#F3
- §2.6 OK — 对照 outline-ch12:§2.8、fact:fact#F1、fact:fact#F2、fact:fact#F3、fact:fact#F4

## Probes
- 新概念(§1): 四时刻（链接/摆放/映射/进入）、VMA/LMA、恒等映射、高半/低半、符号值 vs 可访问地址、J1–J4。
- 新概念(§2): 位置计数器与 AT()、p_paddr/LOADADDR、objcopy 改名（文件名前缀 vs 符号前缀）、PDE/4MB 大页、CR0/CR3/CR4（PE/PG/PSE/PGE/WP）、k_initial_stktop。
- 依赖图: ELF 程序头→PT_LOAD→VMA/LMA→AT()→p_paddr→LOADADDR→段装载；页表→恒等映射→高半映射→CR3→开分页；改名名单→unpaged 段→mpx.o→k_initial_stktop→J2。
- 引入顺序: 大体单调；前向引用都有显式指路（§1.1 的 J 列→§1.2、§2.3→§2.4/§2.5、§2.1→§2.2A），不构成悬空。
- 工作记忆: 峰值在 §2.3 的位移推导与 §2.4 的三函数合节；表格、代码块与复算命令承担了大部分记忆负担，未到读不下去。
- 掌握物: §1.4 与 §2.6 覆盖大纲的「学会什么」；§2.6 的 J→节索引可直接作章末自检。
- 悬空概念: `.lrodata.*`→§4.1 以及 §3.1/§3.3/§4.3/§4.4/§5.2 都是跨章前向指针，本单元内无法核验其落点。
- 节序建议: 保持现序；先入口骨架（§2.3）后建表细节（§2.4/§2.5）已在 §2.0 说明理由，唯一长悬念 k_initial_stktop 被两处指路。
- 构件声明: 对照 outline-ch12:§构件声明，Ch1/Ch2 声明「失败对照=无」；正文无独立失败对照节或同名标题，仅有随节失败形态（大纲教学要点本身要求）。
- 三架构对照: §2.2A/§2.3/§2.6 的 i386↔ARM32 段落都先给共同语义（同一形状/语义相同/同构）再列差异，未堆细节；riscv64 未出现，大纲只要求示意。
- 未落地前置: §2.4 位表 — 页目录/页表两级结构与 CR0/CR3/CR4 的最小模型只有行内解释，完整定义按 §1.3 归 ../02-stage-vm/07-pagetable-struct.md。
- 回读: §2.3 的位移公式含四个加项，建议读者用 nm 实际值代一遍；正文已写明可复核。
- 可删句: 无必修句；§2.5 的 k_boot_stack/k_stacks_start 括注属背景，删或不删都不影响主线。

SUBAGENT WORK END
