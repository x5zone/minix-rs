<!-- wf5 {"body_sha": "332dbbd8d98b0ba9fdd6ead64cff0aa8141664255498bfbd439dbeac5135672e", "commit": "1bf9202721d35c73051aedfd513d01f6dc8d23e5", "dispatch": "ses_wf502highebodych149beginnf24310bb3ea6", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r49-d1b9fc08/artifact/body-ch12-3d9f0535.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r49-d1b9fc08/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r49", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "1dd77959724a07fa21e4823239c3439edbfc37e28fdec63cc2903ce1537e5b85"}} -->
## Findings
- [P2] §2.2 — 第 141 行声明 `internalize_phdr` 在“逐项筛选之前”执行，但第 145–148 行的三步清单把它列在第 3 步“对账”下，读者按编号读会以为字节序转换发生在筛选与读入目标之后 — 把 `internalize_phdr` 这一条移到第 1 步之前单列（如“0. 字节序转换”），三步清单只保留筛选、读入目标、对账 — 依据: §2.2, fact:fact#F4
- [P2] §2.3 — 第 343 行把 `_kern_size = . - _kern_vir_base` 直接括注为“即 J2 的镜像跨距 `末段 paddr + memsz − 首段 paddr`”，没有写出从 VMA 到 LMA 的换算一步，而 §1.2 的 J2 行承诺“推导与对账见 §2.3/§2.5” — 在该处补一行 `. - _kern_vir_base = (末段 VMA − _kern_offset) − _kern_phys_base = 末段 LMA − 首段 LMA`，并点明 `_kern_vir_base = _kern_phys_base + _kern_offset` — 依据: §1.2, §2.3, outline-ch12:§2.3
- [P3] §2.1 — 第 128–131 行要论证“本脚本里没有虚拟地址恰为 0xF0400000 的段”，但结论句只明确给出 `.text` 的虚拟/装载地址大于基址，没有点明同带 `AT()` 的 `.usermapped_glo`/`.usermapped` 两段也严格大于基址 — 把结论句改为“因此 `.usermapped_glo`、`.usermapped` 与 `.text` 三段的虚拟地址都严格大于 0xF0400000，装载地址也都严格大于 0x00400000” — 依据: §2.1, fact:fact#F1
- [P3] §2.3 — 第 421 行的位与常量表把 `I386_VM_GLOBAL` 的“本篇哪一步用到”写成 `vm_enable_paging`（`pgeok` 置 `CR4.PGE`），但解码的代码只置 `CR4.PGE`、未在任何页表项里置 G 位，初学者会以为该常量被该函数直接使用 — 把该格改为“本篇未在表项中置 G 位；`vm_enable_paging` 只置 `CR4.PGE` 使带 G 位的项生效” — 依据: §2.3
- [P3] §2.5 — 第 548 行“`.bss` 之后是初始栈”可读成栈在 `.bss` 段之后，与本节“栈定义在 `.bss` 段里”的结论相冲突 — 改为“`.bss` 段内接着是初始栈”或“`.bss` 伪指令之后是初始栈（仍在 `.bss` 段内）” — 依据: §2.5

## Verdicts
- §1 OK — 对照 §1, §1.0, §1.1, §1.2, §1.3, §1.4, outline-ch12:§1.0
- §1.0 OK — 对照 §1.0, outline-ch12:§1.0
- §1.1 OK — 对照 §1.1, outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — 对照 §1.2, outline-ch12:§1.0, outline-ch12:§本质 / 大纲原则
- §1.3 OK — 对照 §1.3, outline-ch12:§1.0
- §1.4 OK — 对照 §1.4, outline-ch12:§1.2
- §2 OK — 对照 §2, §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 对照 §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照 §2.1, fact:fact#F1
- §2.2 OPEN — 依据: §2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§2.1, fact:fact#F1
- §2.3 OPEN — 依据: §1.2, §2.3, outline-ch12:§2.3
- §2.4 OK — 对照 §2.4, fact:fact#F2, fact:fact#F3
- §2.5 OK — 对照 §2.5, outline-ch12:§2.4, fact:fact#F1
- §2.7 OK — 对照 §2.7, outline-ch12:§2.7
- §2.8 OK — 对照 §2.8, outline-ch12:§2.8

## Probes
- 未读懂处: §2.3 第 343 行把 `_kern_size = . - _kern_vir_base` 直接等同于 J2 的镜像跨距，没有写出从 VMA 到 LMA 的换算一步。
- 回读: §2.2 第 145–148 行的 `internalize_phdr` 被列在“对账”第 3 步下，与第 141 行“在逐项筛选之前”的次序声明冲突。
- 结构判定: Ch1 有概述、导读、四时刻、J1–J4、范围与小结；Ch2 有章首段、导读、链接/装载/建表/入口/栈落点/ARM32 对照/小结，主线闭合，没有读不下去的段落。
- 可删句: 未发现必须删除的段落；§2.4 的反例推演与 §2.3 的 PWT/PCD 取舍解释都服务理解。

SUBAGENT WORK END
