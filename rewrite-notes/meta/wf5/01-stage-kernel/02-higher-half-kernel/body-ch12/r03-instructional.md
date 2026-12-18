<!-- wf5 {"body_sha": "d2e3b3c29155ebd3884cddbcda8421c95bb145b9e1247acff7c3fddbdc320b86", "commit": "bebf4849fdd63993d3aefca2394429a0442c7ae0", "dispatch": "ses_wf502highebodych103instrua68e323f6589", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r03-c55163c7/artifact/body-ch12-9e67c743.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r03-c55163c7/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r03", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §1.1 — `vaddr`/`paddr`/`memsz` 首次出现时未与同段 VMA/LMA 及后文 `p_vaddr`/`p_paddr` 对齐释义，读者要自己建等价关系 — 补一句：`vaddr`/`paddr` 即 ELF 程序头的 `p_vaddr`/`p_paddr`，`memsz` 是段在内存中的长度 — 依据: §1.1, §1.2
- [P3] §2.2A 两段式布局：unpaged 段与高半段 — 对象表列了源文件名 `memory.c`、`protect.c`，与表头「对象」和其他行的 `.o` 不一致 — 改成 `memory.o`、`protect.o`（或把表头改成「源文件/对象」） — 依据: §2.2A 两段式布局：unpaged 段与高半段
- [P3] §2.3 — 「切栈发生在任何压栈之前」与下文矛盾：`mov` 与 `call` 之间还有两条 `push`，它们已经在新栈上 — 改成「对旧栈的任何压栈之前」，或补明后两条 `push` 在新栈上 — 依据: §1.2, §2.3
- [P3] §2.4 — 括注「`vm_enable_paging` 只清 `PGE|PSE`」不准确：代码还清 `PG`，随后又置 `PSE`/`PGE` — 改成「它在 `CR4` 里只清 `PGE|PSE`」，或直接说「不改 `SMEP`/`SMAP`」 — 依据: §1.2, §2.4

## Verdicts
- §1 OK — 依据: §1, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — 依据: §1.0, outline-ch12:§1.0
- §1.1 RESOLVED — F-0b8059196bcb — "`PT_LOAD` 即可加载段"
- §1.2 OK — 依据: §1.2, outline-ch12:§1.0
- §1.3 OK — 依据: §1.3
- §1.4 OK — 依据: §1.4, outline-ch12:§1.2
- §2 OK — 依据: §2, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 依据: §2.0
- §2.1 OK — 依据: §2.1, outline-ch12:§2.1
- §2.2 RESOLVED — F-cda06b230cdb — "`marks` 是装载器记录各区起止地址的数组"
- §2.2A 两段式布局：unpaged 段与高半段 RESOLVED — F-b0f1173c7cf6 — "§2.1 里 `.unpaged_text` 收 `unpaged_*.o`"
- §2.3 RESOLVED — F-91e65d1a75c6 — "`call kmain` 的相对位移要加上运行时的 PC 才成为目标地址"
- §2.4 OK — 依据: §2.4, outline-ch12:§2.3
- §2.5 RESOLVED — F-3597b9047460 — "由此 J2 的第二半成立：`k_initial_stack` 在 `.bss` 内、`_end` 之前"
- §2.6 OK — 依据: §2.6, outline-ch12:§2.7
- §2.7 RESOLVED — F-76a41fb6d144 — "§2.2 ELF 装载：`PT_LOAD` 过滤、`p_vaddr` 读入与 `LOADADDR(p_vaddr)`/`p_paddr` 对账。"

## Probes
- 未落地前置: §1.2 J2 先用了「大页」「引导栈」，具体尺寸与落点分别到 §2.4、§2.5 才展开；导读以「后文详述」带过，读者需暂存这两个名词。
- 概念依赖: ELF 程序头 → PT_LOAD → VMA/LMA/AT() → J1；恒等映射 → J3 → 五步建表 → CR0/CR4；改名名单 → unpaged 布局 → 栈落点(J2) → 换栈跳转(J4)。
- 章末掌握物: §1.4 回收四时刻、J1–J4 与符号值/可访问性；§2.6 归纳表 + §2.7 小结回收四时刻的 C 落点，大纲的「学会什么」已覆盖。
- 工作记忆: §2.4 峰值最高（五步 + 两张位表）；§2.4.1 汇总表已起回收作用，不建议再加细节。
- 节序建议: §2.3 的换栈跳转排在 §2.4 建表、§2.5 栈落点之前，两处前置都指向后文；若不动结构，§2.3 开头加一句前置摘要即可。
- 三架构: §2.3 与 §2.6 明说「分工相同/语义相同」；§2.2A 以「同一形状」开头、三个 bullet 只列差异，补一句共同语义更稳。
- 结构判定: 构件声明核对通过：无独立失败对照节；Ch1 §1.4、Ch2 §2.7 小结都在；PT_LOAD、p_vaddr/p_paddr、恒等映射、高半四个术语候选全部落地。

SUBAGENT WORK END
