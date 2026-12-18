<!-- wf5 {"body_sha": "ac00092e08264186d1606c79249478297d53eefc0cfc4feed60dc02932e74bab", "commit": "5340bb9f1984a10d94be768763955dce8713c727", "dispatch": "ses_wf502highebodych108beginnfa5b87a214b7", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r08-3d54c0c9/artifact/body-ch12-bd52c5bd.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r08-3d54c0c9/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r08", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §1.1 — 大纲要求每个时刻给出「展开位置」，但四时刻表只有判据 J1–J4，没有指向 §2.1/§2.2/§2.3/§2.4 的指针，初学者读完表格不知道去 Ch2 哪节展开。 — 在表末加一列「展开」或在每行判据后补（§2.1）等节号。 — 依据: outline-ch12:§1.1, §1.2
- [P3] §2.3 — 两处措辞让初学者卡住：「本仓两侧的回溯器」没说明是哪两侧，「精确的低 16 位取决于…」把位移的可变位数说少了（低侧总长与高侧偏移可超过 64KiB）。 — 分别改为「本仓 C 与 Rust 两份回溯器」与「位移的低位」。 — 依据: outline-ch12:§2.4, §1.2
- [P3] §2.4 — 「`vm_enable_paging` 只清 `PGE|PSE`」漏掉了同一函数也清 `CR0.PG`，与本节后文「先清 `PG`、清 `PGE|PSE`」不一致，初学者会以为 `PG` 不受影响。 — 改为「在 `CR4` 里只清 `PGE|PSE`（`CR0.PG` 也在同一函数里先清）」。 — 依据: outline-ch12:§2.3, §2.4

## Verdicts
- §1 OK — outline-ch12:§本质 / 大纲原则, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — outline-ch12:§1.0, §1.1
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.0, outline-ch12:§1.1
- §1.3 OK — outline-ch12:§1.0, §1. 概述
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）, §2.1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.2, fact:fact#F1
- §2.3 OK — outline-ch12:§2.4, outline-ch12:§2.7, fact:fact#F2
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F3
- §2.6 OK — outline-ch12:§2.8, outline-ch12:§2.7

## Probes
- 未读懂处: §2.1 的「NOBITS 尾段」与 §2.4 的「W^X」未解释，需要外部 ELF/安全知识。
- 未读懂处: §2.4 的「细表按条目记录保留区，粗档按粗粒度区间记录」指 01 篇的两种 memmap 表示，本章没有展开。
- 回读: §2.3 的 call 位移补码推导与 §2.5 的三条证据表各读了两遍才跟上。
- 可删句: §2.5 关于 `.short 0x526F` 与文件头注释「不是同一个位置」的对照可压缩，与本节结论无关。
- 结构判定: §2.3 入口先于 §2.4 建表讲解，与四时刻语义次序相反；§2.0 已给出理由，可接受。

SUBAGENT WORK END
