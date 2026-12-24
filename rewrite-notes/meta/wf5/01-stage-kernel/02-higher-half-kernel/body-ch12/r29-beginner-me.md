<!-- wf5 {"body_sha": "a3308f95f48655b66926e7ebf027820ee051aec5989921151ca437f38e1eb654", "commit": "8a10c37ae382edc4f932aec2851a14d607afd4ac", "dispatch": "ses_wf502highebodych129beginn9e901e6b0add", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r29-854de161/artifact/body-ch12-9e5579ee.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r29-854de161/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r29", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P0] §2.2A 两段式布局：unpaged 段与高半段 — ARM32 映射粒度句标注 `ARM_SECTION_SIZE` 见 `minix3/minix/kernel/arch/earm/include/vm.h`，该路径实际不存在，符号定义在 `minix3/minix/include/arch/earm/include/vm.h` — 最小修法：将路径改为 `minix3/minix/include/arch/earm/include/vm.h`（可写成 `[ARM_SECTION_SIZE](minix3/minix/include/arch/earm/include/vm.h)`） — 依据: §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§2.2, fact:fact#F1
- [P2] §2.1 — 「`AT()` 缺失时 LMA 退化成高半 VMA」缺少「高半普通段」限定，与本节表格“不给 `AT()` → LMA 与 VMA 相同”的 `.unpaged_text` 表面矛盾，初学者会误以为无 `AT()` 的段都落在高半 — 最小修法：改为「高半普通段漏写 `AT()` 时，LMA 退化成高半 VMA，外部装载器按 `p_paddr` 向 0xF04xxxxx 一段写段体」 — 依据: §2.1, outline-ch12:§2.1, fact:fact#F1
- [P3] §2.1 — 末段开头「五处 `AT()` 减的是同一个常量……每个带 `AT()` 段的『虚拟地址 − 装载地址』相等」与上一段重复同一结论 — 最小修法：删去末段这半句，直接从「改为 `AT(_kern_phys_base)`……」接续 — 依据: §2.1, outline-ch12:§2.1
- [P3] §2.4 — §2.4.1 表后的「`I386_VM_USER` 条目在 Ring 0 可用以 `CR4.SMAP = 0` 为前提：SMAP 禁止内核访问用户页数据，SMEP 只管取指、不拦数据访问」与 §2.4 正文同一说明重复，且「可用以……为前提」不通顺 — 最小修法：删去该句，或改为只指回正文的括注 — 依据: §2.4, outline-ch12:§2.4, fact:fact#F3

## Verdicts
- §1 OK — 依据: §1. 概述, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — 依据: §1.0, outline-ch12:§1.0
- §1.1 OK — 依据: §1.1, outline-ch12:§1.1, fact:fact#F1, fact:fact#F2
- §1.2 OK — 依据: §1.2, outline-ch12:§1.0, fact:fact#F3
- §1.3 OK — 依据: §1.3, outline-ch12:§Ch1 大纲（理论）
- §1.4 OK — 依据: §1.4, outline-ch12:§1.2
- §2 OK — 依据: §2, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 依据: §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OPEN — 依据: §2.1, outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — 依据: §2.2, outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OPEN — 依据: §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§2.2, fact:fact#F1
- §2.3 OK — 依据: §2.3, outline-ch12:§2.3, fact:fact#F2, fact:fact#F3
- §2.4 RESOLVED — F-bc685f507a64 — "把高半基址 `0xF0400000` 映射到内核物理基址 `0x00400000`"
- §2.5 RESOLVED — F-5f8a183af595 — "`kmain` 在 `system_init()` 之后调用 `add_memmap(&kinfo, kinfo.bootstrap_start, kinfo.bootstrap_len)` 把该区间交回空闲链"
- §2.7 OK — 依据: §2.7, outline-ch12:§2.7
- §2.8 OK — 依据: §2.8, outline-ch12:§2.8, fact:fact#F3

## Probes
- 未读懂处: §2.3 第 2 条解码「回溯链实际止于 pre_init 返回时仍为 0 的 %ebp 保存槽」——没有栈回溯背景的初学者仍要读 §4.4 才能把它和换栈判据连起来。
- 可删句: §2.4.1 表后 SMAP 说明与正文重复（已在 Findings 记为 P3）；§2.1 平移一致结论亦前后重复。
- 结构判定: Ch1 用四时刻与 J1–J4 建总纲，Ch2 按同一顺序给 C 源落点并在 §2.8 回收，初学者路径连续。

SUBAGENT WORK END
