<!-- wf5 {"body_sha": "08d40d42bae9031d8aaf24a07e4e4ab9c53dec13cd9a8809638502bde8b48471", "commit": "f8de10c5bd382f6f3594d218a452dedbe9880a9c", "dispatch": "ses_wf502highebodych128instru46c017b07004", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r28-108e4a84/artifact/body-ch12-cc83de2c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r28-108e4a84/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r28", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.4 — “高半基址被解释为物理地址之差 `_kern_offset = 0xF0000000` 之外的位置”一句难以解析，未说清倒序后恒等条目把高半基址映射到物理 0xF0400000（与正确物理地址相差 _kern_offset） — 改为“高半基址 0xF0400000 会被映射到物理 0xF0400000（比正确的 0x00400000 差 _kern_offset = 0xF0000000）” — 依据: §2.4
- [P3] §2.5 — 结论句里的 `bootstrap_start`/`bootstrap_len` 与 `add_memmap` 在本章无定义与指路，且整句与上一段结论重复 — 加一句“区间字段见 01 篇”的指路并删去重复结论，或径改为“不在低半 `.unpaged_bss` 覆盖的引导期内存区间内，不会被交回空闲内存” — 依据: §2.5, outline-ch12:§2.3
- [P3] §2.2A 两段式布局：unpaged 段与高半段 — “不逐字抄录脚本”“三值照列”是写作过程元注释，不是读者需要的内容 — 删去这两处括注，直接列三条差异 — 依据: §2.2A 两段式布局：unpaged 段与高半段
- [P3] §2.7 — “§2.6 无独立内容，编号从 §2.5 直接跳到 §2.7（与 §2.0 的说明一致）”与 §2.0 中的同一说明重复 — 两处保留一处即可 — 依据: §2.7, §2.0

## Verdicts
- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）、outline-ch12:§构件声明、fact:fact#F1
- §1.0 OK — 对照 outline-ch12:§1.0、fact:pre
- §1.1 OK — 对照 outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — 对照 outline-ch12:§1.0、fact:fact#F3
- §1.3 OK — 对照 outline-ch12:§本质 / 大纲原则、fact:fact#F3、fact:fact#F4
- §1.4 OK — 对照 outline-ch12:§1.2、outline-ch12:§Ch1 大纲（理论）
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、outline-ch12:§构件声明、fact:fact#F1
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、outline-ch12:§2.1、outline-ch12:§2.7
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F4
- §2.7 OK — 对照 outline-ch12:§2.7、outline-ch12:§本质 / 大纲原则
- §2.8 OK — 对照 outline-ch12:§2.8、outline-ch12:§2.1、outline-ch12:§2.4
- §2.3 RESOLVED — F-144749c43b56 — "换栈只能前置在 `call` 之前的入口汇编里，不能挪进 `kmain` 内部"
- §2.1 RESOLVED — F-2155c906efd7 — "改为 `AT(_kern_phys_base)` 会让多个段共用 0x00400000 的装载地址"
- §2.5 RESOLVED — F-5615c9fab2e5 — "不会被 `add_memmap` 交回空闲内存"
- §2.4 RESOLVED — F-767ac30e4489 — "`pre_init` 的次序是先 `pg_identity(&kinfo)` 再 `pg_mapkernel()`"
- §2.2A 两段式布局：unpaged 段与高半段 RESOLVED — F-dcb59f511571 — "改名名单：ARM 侧没有 `io_inb.o`/`io_outb.o`"

## Probes
- 未落地前置: 无；§1.0 已用一句交代 ELF 程序头与分页直觉两项前置。
- 新概念依赖: Ch1 四时刻与 J1–J4 先立总纲，Ch2 按 §2.1→§2.2→§2.2A→§2.3→§2.4→§2.5→§2.7→§2.8 展开，顺序与 §2.0 声明一致。
- 章末掌握物: §1.4 与 §2.8 分别回收四时刻、J1–J4 与 C 源落点，目标可核对。
- 工作记忆负荷: §2.4 位定义最密，已由 §2.4.1 两张表承接，未见超载。
- 悬空概念: 除 Findings 所列 §2.5 两个字段外，未见其他未定义即使用的新概念。
- 三架构对照: §2.2A.3、§2.3 ARM 段、§2.7、§2.8 均点明共同语义与实现差异。
- 结构判定: 章首段、行内术语、小结与范围衔接符合构件声明，未保留禁止构件。
- 回读: 五条旧 finding 的修复原文已逐条复核并在 Verdicts 写 RESOLVED。

SUBAGENT WORK END
