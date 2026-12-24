<!-- wf5 {"body_sha": "ac94cdc9d8d6cc59c4a420765fae88f6be6457de4e65314e8d4fbaa0cb4da59c", "commit": "d6eb97159d6bc660a45bb97d0a789f6c4d1ac5b2", "dispatch": "ses_wf502highebodych136beginn37d74e61e3f4", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r36-7c19a288/artifact/body-ch12-0dd5a0d2.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r36-7c19a288/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r36", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.2A 两段式布局：unpaged 段与高半段 — §2.2A.1 把 `pre_init.c` 的 `UNPAGED`、`main.c` 的 `kmain` 定义与 `head.S` 的 `objcopy` 引用压在一句里，未说明 `pre_init.c` 并不引用 `kmain`，且“定义侧与 objcopy 改过的引用同名”主语不明 — 拆成两句，点明 `pre_init.c` 定义 `UNPAGED` 只为保持其 `kmain` 原型不被宏改名，并写明 `main.c` 的定义 `__k_unpaged_kmain` 与 `head.o` 经 `objcopy` 改过的引用同名 — 依据: §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§Ch2 大纲（C 源码分析）
- [P3] §1.3 — “五条路径的计数以 01 篇 §3.6 为准”中的“五条路径”在本篇没有定义，初学者不知道指哪五条 — 加一句括注“三条生产链加两条直核辅助面”，或删去该分句 — 依据: §1.3, outline-ch12:§1.0
- [P3] §2.0 — 路线说明是一句约 200 字的长句，五个箭头与多处括注叠在一起，初学者难以一次读出顺序 — 拆成三句：路线一句、§2.6 编号缺口一句、入口先讲的理由一句 — 依据: §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- [P3] §2.4 — “清单已切完/清单先于建表”中的“清单”在本章未定义，读者要读到下一句括注才知道指内存图条目 — 首次出现改为“内存图条目收集完毕”，或把定义提前 — 依据: §2.4, fact:fact#F3
- [P3] §2.7 — 末句“其余差异（`.startup` 段名、`k_initial_stack` 段归属、ARM 跳转理由）见 §2.3 与 §2.8”把 `.startup` 与 `k_initial_stack` 指到不含其细节的 §2.3/§2.8，而本节前文刚说见 §2.2A/§2.5 — 改为“见 §2.2A.3、§2.3、§2.5 与 §2.8” — 依据: §2.7, §2.2A 两段式布局：unpaged 段与高半段
- [P3] §2.8 — 小结“成对进入”行给 x86-32 列了“设栈、压终止槽、压参数、相对 `call`”四项，给 ARM32 只写“设栈 + `ldr`/`bx`”，漏了 §2.7 表里的压终止槽 — ARM32 列补“压终止槽”，或注明此处只列设栈与跳转 — 依据: §2.8, §2.7

## Verdicts
- §1 OK — §1, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — §1.0, outline-ch12:§1.0
- §1.1 OK — §1.1, outline-ch12:§1.1
- §1.2 OK — §1.2, outline-ch12:§1.0
- §1.3 OK — §1.3, outline-ch12:§1.0
- §1.4 OK — §1.4, outline-ch12:§1.2
- §2 OK — §2, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — §2.1, outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — §2.2, outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OPEN — 依据: §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.3 OK — §2.3, outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — §2.4, outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — §2.5, outline-ch12:§2.3, fact:fact#F1
- §2.7 OK — §2.7, outline-ch12:§2.7
- §2.8 OK — §2.8, outline-ch12:§2.8

## Probes
- 未读懂处: §1.3 的“五条路径”在本篇没有定义，不知道指哪五条。
- 未读懂处: §2.5 的 `.short 0x526F` 被说成“树内自引导路径读的魔术字”，但本章只引了 `mpx.S` 注释，读者无法确认谁读它。
- 未读懂处: §2.2A.1 的 `pre_init.c` 定义 `UNPAGED` 分句与 `kmain` 链接对账的关系。
- 可删句: §2.4.1 关于 `I386_CR0_WP` 注释错误的括注可留可删，不影响主线。
- 回读: §2.1 的 `AT(ADDR(sec) - _kern_offset)` 与 `AT(_kern_phys_base)` 等价条件处回读两次，例子读通后清楚。
- 结构判定: §2.7 只对照 x86-32 与 ARM32 两条真实 C 路径，未出现 riscv64，与大纲“只作示意”不冲突。
- 自评: 四时刻与 J1–J4 主线清楚，C 代码逐行解码对初学者友好；主要卡点是 §2.2A 的命名对账。

SUBAGENT WORK END
