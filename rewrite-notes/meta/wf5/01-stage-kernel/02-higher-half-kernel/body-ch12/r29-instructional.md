<!-- wf5 {"body_sha": "83519e8530de4c810b692127ed0fcd22f8257734f96c581b47dfaa1fe55d65b6", "commit": "8a10c37ae382edc4f932aec2851a14d607afd4ac", "dispatch": "ses_wf502highebodych129instru343f793454e9", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r29-854de161/artifact/body-ch12-9e5579ee.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r29-854de161/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r29", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.3 — J4 的「不返回」只断言未授证：x86/ARM 两段 head.S 引文都在跳转处截断，删掉了源码紧随其后的 `/* not reached */ hang` — 引文或逐行解码中保留并说明 `/* not reached */` 的 `hang`/`b hang`（kmain 不返回）— 依据: outline-ch12:§本质 / 大纲原则, outline-ch12:§2.3, §1.2
未落地前置: §2.3 / §1.3 — 首次用到 01 篇的 `kinfo` 指针与 `multiboot_info` 时未给一句结构回顾，读者要靠 01 篇记忆接住。

## Verdicts
- §1 OK — §1, §1.0, outline-ch12:§Ch1 大纲（理论）, outline-ch12:§本质 / 大纲原则
- §1.0 OK — §1.0, outline-ch12:§1.0, outline-ch12:§构件声明
- §1.1 OK — §1.1, outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — §1.2, outline-ch12:§1.0, fact:fact#F3
- §1.3 OK — §1.3, outline-ch12:§1.0
- §1.4 OK — §1.4, outline-ch12:§1.2, outline-ch12:§构件声明
- §2 OK — §2, outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§本质 / 大纲原则
- §2.0 OK — §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — §2.1, outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — §2.2, outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.2, fact:fact#F4
- §2.3 OPEN — 依据: outline-ch12:§本质 / 大纲原则, outline-ch12:§2.3, §1.2
- §2.4 OK — §2.4, outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — §2.5, outline-ch12:§2.3, fact:fact#F1
- §2.7 OK — §2.7, outline-ch12:§2.7, outline-ch12:§本质 / 大纲原则
- §2.8 OK — §2.8, outline-ch12:§2.8, outline-ch12:§构件声明

## Probes
- 结构判定: Ch1 建立四时刻+J1–J4 总纲，Ch2 按链接→装载→布局→入口→映射→落栈逐段给 C 证据，依赖闭合，无悬空主线概念。
- 概念依赖: §1.1 先立 VMA/LMA、PT_LOAD、恒等/高半，§2.1 才展开 AT()；§1.2 先给 CR3 与建表次序，§2.4 才展开五步，引入顺序合理。
- 章末掌握: §1.4 回收四时刻、J1–J4 与符号值/可访问性；§2.8 用四时刻表与 J1–J4→C 源索引回收，兑现大纲的学会什么。
- 节序建议: 维持现行节序；§2.0 已交代 §2.3 入口先于 §2.4 映射的理由，且 §2.5 落栈论证要借 §2.4 的跨距推导，不宜前移。
- 三架构对照: §2.2A.3、§2.3、§2.7 的 x86-32/ARM32 对照都点明同一语义（分组原则相同/先设栈再跳转/语义同一），非堆细节。
- 工作记忆: §2.4 概念最密，但五步表、三个函数分块与 §2.4.1 常量表已分担负荷；§2.2A.2 全列 27 个对象名偏参考，可再精简。
- 可删句: §2.1 行 132 的「承载 minix_ipcvecs_* IPC 向量对象」括注不服务主线论证，删去不损对账。
- 回读: §1.3 的 GDT/TSS/IDT、VBAR、stvec 是范围路标，未解释但不影响本章主线，读者可跳过。
- 未读懂处: 通读无卡点，§2.4 主要靠五步表定位后再读三个函数。
- 主线覆盖: 四时刻与 J1–J4 均有 C 源落点（J1→§2.1/§2.2，J2→§2.4/§2.5，J3→§2.4，J4→§2.3/§2.7），唯 §2.3 的「不返回」缺证据。

SUBAGENT WORK END
