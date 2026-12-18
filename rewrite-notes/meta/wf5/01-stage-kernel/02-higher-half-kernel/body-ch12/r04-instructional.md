<!-- wf5 {"body_sha": "b57190c82d048a22d19872c3d77a5d5d951638309863fdf09edbec1407e74d65", "commit": "638471817921b611f9d4f712f5be08a4ce3bec9d", "dispatch": "ses_wf502highebodych104instrud49774de0136", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r04-d3a6f4c8/artifact/body-ch12-020a00ab.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r04-d3a6f4c8/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r04", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.3 — 入口一节排在建表（§2.4）与栈归属（§2.5）之前，与 §1.1/§2.6 的四时刻次序（映射先于进入）相反，§2.0 却称「按四时刻顺序」，本节自己也有两处前向引用（五步见 §2.4、判据见 §2.5） — 把 pre_init 返回之后的换栈与 call 分析移到 §2.5 之后（入口约定可留在 §2.4 之前），或改掉 §2.0 的次序声明并说明先读入口的理由 — 依据: §1.1, §1.2, §2.6
- [P3] §1.2 — J3 的可观测判据要求按「恒等映射→内核映射→设备窗口→开分页」核对，而 §2.4 落地的五步是 pg_clear→pg_identity→pg_mapkernel→pg_load→vm_enable_paging，设备窗口没有独立落点、pg_load 也不在判据里 — 把判据改成与五步一致的次序，或在 J3 行注明设备窗口由恒等映射的非缓存区间覆盖 — 依据: §1.1, §2.4
- [P3] §1.4 — 小结三句都在回收，没有按大纲声明指出 Ch2 将逐项给出 C 落点 — 末句后补一行指向 Ch2 的指路（如「Ch2 按四时刻逐项给出 C 落点」） — 依据: outline-ch12:§1.2, §2
- [P3] §2.1 — §1.1 已定义 VMA/LMA，本节又给一次英文全称定义，同一术语出现两次「首次定义」 — 本节只回指 §1.1 的定义并沿用缩略语，不再重述 — 依据: §1.1
- [P3] §2.6 — §2.6 归纳表与紧随的 §2.7 小结连续收尾，J4/J3/J2 的结论重复，而 ARM 的两处差异只在 §2.6、§2.7 只留一句判定，掌握物被拆在两处 — 合并两节，或让 §2.7 只保留 J1–J4 路由并指回 §2.6 的对照 — 依据: §2.7

## Verdicts
- §1 OK — §1. 概述, outline-ch12:§1.0
- §1.0 OK — outline-ch12:§1.0, §1.1
- §1.1 OK — outline-ch12:§1.1, §1.2
- §1.2 OK — outline-ch12:§1.0, §2.4
- §1.3 OK — outline-ch12:§1.0, §2. C 源码分析
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）, fact:pre
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — §2.2, outline-ch12:§2.2
- §2.3 OPEN — 依据: §1.1, §1.2, §2.6
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F1
- §2.6 OK — outline-ch12:§2.8, §2.5
- §2.7 OK — outline-ch12:§2.8

## Probes
- 新概念: ELF 程序头/PT_LOAD → VMA/LMA → AT() 平移 → 页目录/4MB 大页 → CR0/CR4 位 → 换栈与相对 call → 栈段归属；概念都在首次使用处或紧随其后的解码里定义。
- 依赖图: §1.1 四时刻 → §1.2 J1–J4 → §2.1 链接 → §2.2 装载 → §2.2A 两段式 → §2.4 映射 → §2.5 栈 → §2.3 进入；现稿把 §2.3 放在 §2.4/§2.5 之前，图上有两条回边（§2.3→§2.4、§2.3→§2.5）。
- 节序建议: §2.3 前半（multiboot 入口约定）留在 §2.4 之前；后半（pre_init 返回后的换栈与 call kmain）移到 §2.5 之后，§2.0 的路线句同步改正。
- 工作记忆负荷: §2.4 单节承载五步流程、三个完整函数与两张位表，偏高；§2.4.1 的位表与逐条解码能把负荷分摊，尚可读。
- 章末掌握物: §2.7 覆盖 J1–J4 与各节路由；大纲要求「并列说出 ARM 两处差异」的掌握物一半在 §2.6，需要两节合看。
- 构件声明核对: Ch1/Ch2 声明「失败对照：无」「小结：需要」；正文无独立失败对照节（逐节「会怎样」是大纲末行允许的局部教学反例），Ch1 §1.4 与 Ch2 §2.7 两份小结都在。
- 三架构对照: §2.2A 的 ARM 段以「同一形状」、§2.3 以「分工相同」点明共同语义，§2.6/§2.7 另有显式判定；不判堆细节。
- 幽灵概念: kernel_boot_stack_top（§1.3/§2.5）与 BOOT_IDENTITY_MAP_END（§2.4）只点名未在本篇定义，均给了去向；PT_LOAD、VMA/LMA、恒等映射、高半都有首次定义。
- 未落地前置: §2.4 / BOOT_IDENTITY_MAP_END · 它是「只覆盖 boot footprint」论证的关键量，但 VA 上限语义要到 §4.3 才给出，本节读者无从判断它与 4GiB 铺满的关系。

SUBAGENT WORK END
