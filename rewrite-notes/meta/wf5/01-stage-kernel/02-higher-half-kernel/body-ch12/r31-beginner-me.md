<!-- wf5 {"body_sha": "a5b39c13fca7ea2e7d07cca120e802468bb62f1f59aac3c1cbd0f63458a3a95e", "commit": "a0787e3e7f5baae72924b80bc922070623b1fdb2", "dispatch": "ses_wf502highebodych131beginne58abc289c1f", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r31-1b529851/artifact/body-ch12-1e248517.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r31-1b529851/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r31", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §1.0 — 括注把页目录说成“存放页表项或大页项的表”，实际页目录存的是页目录项，每项指向页表或直接指向大页 — 改为“页目录：每一项指向一个页表、或直接指向一个 4MB 大页的表” — 依据: §1.0, §2.4
- [P3] §1.1 — SP/PC 首次出现未展开，初学者需自行补外部知识 — 首次出现写成“栈指针（SP）与程序计数器（PC）” — 依据: §1.1, §1.2
- [P3] §2.1 — 末尾“两段输入对象”一句用“与……以及……”串起两节来源，读者要读到最后才分清哪个对象进哪一节 — 拆成两句分别说明 `.usermapped_glo` 与 `.usermapped` 的来源 — 依据: §2.1, fact:fact#F1
- [P3] §2.2A 两段式布局：unpaged 段与高半段 — 注释说 `USE_BITCODE=yes` 分支“先转 bitcode 再改名”，源码实际是把 LLVM bitcode 转为对象再改名 — 改为“先把 LLVM bitcode 转为对象再改名” — 依据: §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§2.2
- [P3] §2.8 — 说“除 §2.7 表列的入口寄存器、调用、返回与换栈差异外”又列“跳转指令的写法”，而 §2.7 表已有“跳转”一行，表述自相矛盾 — 改为“§2.7 表列的是指令序列；其背后的架构差异还有……”或把跳转差异并入“除……外”列表 — 依据: §2.8, §2.7

## Verdicts
- §1 OK — 对照 outline-ch12:§本质 / 大纲原则、outline-ch12:§Ch1 大纲（理论）、fact:fact#F1
- §1.0 OK — 对照 outline-ch12:§1.0、fact:fact#F1
- §1.1 OK — 对照 outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — 对照 outline-ch12:§1.0、outline-ch12:§1.2
- §1.3 OK — 对照 outline-ch12:§构件声明、outline-ch12:§1.0
- §1.4 OK — 对照 outline-ch12:§1.2、outline-ch12:§构件声明
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、fact:fact#F1
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、§2.0
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F1
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 outline-ch12:§2.2、fact:fact#F1
- §2.3 OK — 对照 outline-ch12:§2.3、outline-ch12:§2.4、fact:fact#F2
- §2.4 OK — 对照 outline-ch12:§2.3、fact:fact#F3
- §2.5 OK — 对照 outline-ch12:§2.3、fact:fact#F3
- §2.7 OK — 对照 outline-ch12:§2.7、fact:fact#F2
- §2.8 OK — 对照 outline-ch12:§2.8、fact:fact#F1、fact:fact#F3

## Probes
- 未读懂处: 无阻断卡点；四时刻与 J1–J4 定义可一次跟读，§2.3 相对位移与 §2.5 落段排除表各回读一次即可跟上。
- 卡点行号: 无读不下去的段落；§1.0 页目录括注与 §1.1 SP/PC 首次出现两处小卡点已按 P3 记录。
- 可删句: 未发现可删句；§2.4.1 常量表与 §2.2A.2 名单都服务于后文论证。
- 回读: §2.3 的 call 位移推导与 §2.5 的三证据表需要回读一遍，但文内已给算式与排除表。
- 结构判定: Ch1 总纲→Ch2 四时刻 C 落点→§2.7/§2.8 回收，理解路径连续。

SUBAGENT WORK END
