<!-- wf5 {"body_sha": "fff7bc7a946fafc2d4ec5f19012090c6fde6ff44254b24348acbcac700ee4853", "commit": "e402821118dfcdd7dbdf823ac16fa9a552bcf838", "dispatch": "ses_wf502highebodych127beginn50e5b960c0b3", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r27-5db8ae01/artifact/body-ch12-030e5d35.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r27-5db8ae01/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r27", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §1.0 — 导读只声明“虚拟地址经页表才能访问物理页”两样基础，后文（§1.2 J3、§2.4）直接使用的“页目录”“页错误”无最小定义，初学者会卡在这两个概念上 — 在 §1.0 的“分页的最小直觉”后补一句：“x86 两级分页的顶层数组叫页目录（条目指向页表，4MB 大页时直接指向物理块）；访问未映射地址会触发页错误。” — 依据: §1.2, §2.4
- [P2] §1.1 — 概览把装载动作写成“装载器读 ELF 的 `p_paddr`”，与 §2.2 树内装载器 `READ(fd, p_vaddr, ...)` 经 `LOADADDR(p_vaddr)` 掩出 LMA 的说法不一致，读者会问到底读哪个字段 — 改为“装载器把段体放到 LMA（外部装载器按 `p_paddr`，树内路径用 `p_vaddr` 经 `LOADADDR`，见 §2.2）” — 依据: §2.2, outline-ch12:§2.2
- [P3] §2.1 — “五处 `AT()` 都写成物理基址”的反例说“装载器按每段的 `p_paddr` 与 `p_filesz` 逐个写字节”，未限定外部装载器，与 §2.2 树内路径按 `LOADADDR(p_vaddr)` 落字节相混 — 在“装载器”前加“外部”两字 — 依据: §2.2, fact:fact#F4
- [P3] §2.3 — 第 259 行说“C 侧入口段在换栈前用 `mov $0, %ebp` 清零”，该指令实际在 `head.S` 汇编入口调用 `pre_init` 前执行，“C 侧入口段”“换栈前”都易误导位置 — 改为“汇编入口在调用 `pre_init` 前用 `mov $0, %ebp` 清零” — 依据: §2.3, fact:fact#F2
- [P3] §2.4 — 第 393 行的“Ring 0”与第 440 行的“PAE 能力检查”在篇内没有最小定义，初学者读到这两处会断一下 — Ring 0 首次出现加“（内核态特权级）”，PAE 处加“（物理地址扩展，本篇不涉及）”或删去该括注 — 依据: §2.4, §1.0

## Verdicts
- §1 OK — §1, outline-ch12:§构件声明
- §1.0 OPEN — 依据: §1.0, §1.2
- §1.1 OPEN — 依据: §1.1, §2.2
- §1.2 OK — §1.2, fact:fact#F1
- §1.3 OK — §1.3, outline-ch12:§本质 / 大纲原则
- §1.4 OK — §1.4, outline-ch12:§1.2
- §2 OK — §2, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — §2.1, fact:fact#F1
- §2.2 OK — §2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§2.2
- §2.3 OK — §2.3, fact:fact#F2
- §2.4 OK — §2.4, fact:fact#F3
- §2.5 OK — §2.5, outline-ch12:§2.3
- §2.7 OK — §2.7, outline-ch12:§2.7
- §2.8 OK — §2.8, outline-ch12:§2.8

## Probes
- 未读懂处: §2.1 第 132 行 NOBITS 括注并列“合段尾段”与“独立成段”两种情形，反例里走哪种布局要回读才知
- 可删句: §2.4 第 494 行的 Rust 侧对照段对 Ch2 读者缺少前置，留一句指针即可
- 回读: §2.4 第 430–434 行 pg_identity 与 pg_mapkernel 互换后的条目覆盖计算回读了 §2.4.1 位表
- 结构判定: 四时刻→J1–J4→C 落点的骨架清楚，§2.0 已说明 §2.3/§2.4 的编排与 §2.6 空缺

SUBAGENT WORK END
