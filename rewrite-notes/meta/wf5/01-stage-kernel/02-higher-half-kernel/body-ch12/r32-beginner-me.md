<!-- wf5 {"body_sha": "adbb3b89e8cad45c76d2228d942bf3fb9c83feecd9a066d9bbe8a08538324391", "commit": "b8e58ec410f9141e38de1cadb843edb7e127a34e", "dispatch": "ses_wf502highebodych132beginnd227f37e7d06", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r32-f7aa6c64/artifact/body-ch12-b44995ae.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r32-f7aa6c64/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r32", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §1.0 — 导读的页目录解释是嵌套长句，「或直接指向一个 4MB 大页的表」句读歧义，初学者读不清 PDE 的两种指向 — 拆成短句，改为「每一项要么指向一个页表，要么直接指向一个 4MB 大页（称页目录项 PDE）」 — 依据: §1.0, outline-ch12:§1.0
- [P2] §1 — 章首段直接从「同一份内核文件」起句，未按 outline 构件声明承接 01 篇的交接载荷，读者从上一篇转入时缺少接口 — 首句前补「本篇承接 01 篇的交接载荷，」 — 依据: outline-ch12:§构件声明, §1.3
- [P2] §2.3 — 第 2 条解码先说 `push $0` 的 0 不在帧指针链上，又用「`pre_init` 返回时其 `%ebp` 保存槽为 0」解释回溯链终止，读者接不上两者关系 — 改为「`call pre_init` 前置 `%ebp=0`，返回后 `%ebp` 仍为 0，故 `kmain` 保存的 `%ebp` 槽为 0；`push $0` 是栈顶哨兵」 — 依据: §1.2, outline-ch12:§2.3
- [P3] §2.1 — 段末「`.bss` 是 `.data` 所在 RW 段的 NOBITS 尾段…」与上文 `AT()` 讨论无关，话题悬空 — 移到 §2.2 装载段或加一句引语 — 依据: §2.1
- [P3] §2.2A — 「只有物理基址不同」紧接列出 `_kern_offset = 0x70200000`（与 i386 的 0xF0000000 不同），表述自相矛盾 — 改为「物理基址不同，`_kern_offset` 随之变为 0x70200000」 — 依据: §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§2.7
- [P3] §2.3 — `multiboot_info` 与 `kinfo` 首次出现只说「指针」，未说明它们是引导器传入的启动信息结构 — 首次出现处各加半句括注（`kinfo` 内容见 01 篇） — 依据: §2.3, outline-ch12:§2.4
- [P3] §2.4 — 「未登记空洞走可缓存、窗口外未映射」用了读者未见的 §4.3 术语（「窗口」「未登记空洞」），本节不能自解释 — 补一句「只映射实际需要的恒等窗口」或删去该分句只留指针 — 依据: §2.4
- [P3] §2.5 — 括注「文件头注释讲的是 text 段常量放在文件开头，好让只读第一个扇区的监视器读到」缺上下文，「监视器」与两处位置的对照读者接不上 — 简化为「文件头注释说的是另一处（text 段开头的启动常量，供引导监视器读取）」或删去 — 依据: §2.5

## Verdicts
- §1 OPEN — 依据: outline-ch12:§构件声明
- §1.0 OPEN — 依据: §1.0, outline-ch12:§1.0
- §1.1 OK — 对照: §1.1, outline-ch12:§1.1
- §1.2 OK — 对照: §1.2, outline-ch12:§1.0
- §1.3 OK — 对照: §1.3, outline-ch12:§1.0
- §1.4 OK — 对照: §1.4, outline-ch12:§1.2
- §2 OK — 对照: §2, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 对照: §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照: §2.1, outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — 对照: §2.2, outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照: §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§2.1, fact:fact#F1
- §2.3 OPEN — 依据: §1.2, outline-ch12:§2.3
- §2.4 OK — 对照: §2.4, outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — 对照: §2.5, outline-ch12:§2.3, fact:fact#F3
- §2.7 OK — 对照: §2.7, outline-ch12:§2.7
- §2.8 OK — 对照: §2.8, outline-ch12:§2.8, fact:fact#F1

## Probes
- 未读懂处: §1.3 范围表的 GDT/TSS/IDT、VBAR、stvec 与 §2.5 的 tss_init 没有行内说明，虽已标明归别篇，初学者仍会停顿。
- 结构判定: 正文 §2.3（head.S 入口）先于 §2.4（pre_init 建表），与 outline-ch12 的 §2.3/§2.4 内容顺序相反；§2.0 已说明「先交代控制流起点」，阅读路径成立。
- 回读: §2.3 的 call 位移推导与 §2.4 的 vm_enable_paging 清位/置位次序各回读一遍可跟上，未构成阻断。
- 外部知识缺口: Multiboot 约定与 `kinfo` 结构内容需从 01 篇补足，正文只把它们当指针传递。

SUBAGENT WORK END
