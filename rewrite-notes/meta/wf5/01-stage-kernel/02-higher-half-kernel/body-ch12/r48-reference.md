<!-- wf5 {"body_sha": "cacee2aeb8bb50681cc3c1453cbca778c1f589150c6e1aec954f5b8d526cfc1c", "commit": "be2d2a9a1bddb1635f08b53aefdbf09b3ee39b6d", "dispatch": "ses_wf502highebodych148refere77a15a606f59", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r48-dce4eabe/artifact/body-ch12-20e70579.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r48-dce4eabe/reference.prompt.md": 1.0}, "role": "reference", "round": "r48", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "1dd77959724a07fa21e4823239c3439edbfc37e28fdec63cc2903ce1537e5b85"}} -->
## Findings
- [P3] §2.1 — `kernel.lds` 在 §2.1 多处只以行内代码给出路径/符号（首处全路径与 `_kern_offset`），没有可跳转的源码链接，查 `AT()` 原表要手抄路径 — 首处写成 `[kernel.lds](minix3/minix/kernel/arch/i386/kernel.lds)`，并在 `AT()` 对照表与 `_kern_offset` 处复用该链接 — 依据: §2.1, outline-ch12:§2.1
- [P3] §2.2A — §2.2A 的 `i386/Makefile.inc`、`earm/Makefile.inc`、`sys/arch/i386/include/asm.h` 等是缩写或非链接路径，且“mpx.S 只出现在同一个文件”要回读前段才知所指 — 统一改成仓库全路径链接，并把“同一个文件”改写为 `i386/Makefile.inc` — 依据: §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§2.2
- [P3] §2.3 — §2.3.1 表中 `I386_VM_GLOBAL` 行的「本篇哪一步用到」栏只写“正文 `pgeok` 与 G 位的说明”，无节号/函数名，从速查表跳不到落点 — 该格改为“§2.3 `vm_enable_paging`（`pgeok`/PGE）” — 依据: §2.3, outline-ch12:§2.3
- [P3] §2.8 — 总结表「链接布局」行是四行中唯一未标节号的（其余三行已给 §2.2/§2.2A、§2.3、§2.5/§2.4/§2.7），查表读者需回找 §2.1 — 该行补“（§2.1）” — 依据: §2.8, outline-ch12:§2.8
缺数字: §2.2A.2 — 只给 9 个显式对象加三个库清单合计 27 个改名对象的总数，未列逐项名单与各库计数，速查需打开 Makefile.inc 自行清点。

## Verdicts
- §1 OK — §1, §1. 概述, outline-ch12:§构件声明
- §1.0 OK — §1.0, outline-ch12:§1.0
- §1.1 OK — §1.1, outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — §1.2, outline-ch12:§1.0
- §1.3 OK — §1.3, outline-ch12:§1.0, fact:fact#F3
- §1.4 OK — §1.4, outline-ch12:§1.2
- §2 OK — §2, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — §2.1, outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — §2.2, outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§2.2, fact:fact#F4
- §2.3 OK — §2.3, outline-ch12:§2.3, fact:fact#F3
- §2.4 OK — §2.4, outline-ch12:§2.4, fact:fact#F2
- §2.5 OK — §2.5, outline-ch12:§2.4, fact:fact#F1
- §2.7 OK — §2.7, outline-ch12:§2.7, fact:fact#F2
- §2.8 OK — §2.8, outline-ch12:§2.8, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4

## Probes
- 结构判定: 16 个节各有明确的定位与跳转，四时刻、J1–J4、位/常量表、对象落点表与 J1–J4 落点索引均可直接查得，未发现需要大段回读前文才能理解的断点。
- 回读: 唯一需要回指前段的是 §2.2A.2 的“同一个文件”，已按 P3 记录。
- 缺数字: §2.2A.2 只给 27 个改名对象总数，未列逐项名单与各库计数。

SUBAGENT WORK END
