<!-- wf5 {"body_sha": "5888cca0598418e22fa13df0a7405c04ce1b9e2daa37e2d49caae78ca0cd6fa4", "commit": "f67129e9464ae8e238abeb0d8719fadbed24f45b", "dispatch": "ses_wf502highebodych144beginn30d9d0715a28", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r44-db0079fb/artifact/body-ch12-f9d43cb7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r44-db0079fb/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r44", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "1dd77959724a07fa21e4823239c3439edbfc37e28fdec63cc2903ce1537e5b85"}} -->
## Findings
- [P3] §2.1 — 三写法对照表的“反例”行写“见下文 `AT(_kern_phys_base)` 对比段”，但下文没有名为“对比段”的段落，读者只能自行在后一段寻找 — 改为“见下文对 `AT(_kern_phys_base)` 与 `AT(ADDR(sec) - _kern_offset)` 的比较” — 依据: outline-ch12:§2.1, fact:fact#F1
- [P3] §2.2 — “对 `.unpaged_*` 段 `p_vaddr = p_paddr`，掩码是恒等映射”把位掩码说成“恒等映射”，与 §1.1 已定义的“恒等映射（虚拟=物理）”混名 — 改为“对 `.unpaged_*` 段 `p_vaddr = p_paddr`，掩码后地址不变” — 依据: outline-ch12:§2.2, fact:fact#F4
- [P3] §2.3 — 五步表把 `pg_mapkernel` 返回值写成“第一个空闲页目录下标”，与同节“`pg_identity` 已把全部 1024 项填满”“第一个未被内核镜像映射占用的页目录下标”相抵；同段又把 `vm_enable_paging` 归入“三个建表函数” — 分别改为“第一个未被内核镜像映射占用的页目录下标”和“建表与开分页的三个函数” — 依据: outline-ch12:§2.3, fact:fact#F3
- [P3] §2.5 — 证据表第 3 行写“留给第 3 行的收段规则判断”，“收段规则”是临时简写，前文没有定义 — 改为“留给第 3 行的输出段收集规则判断” — 依据: outline-ch12:§2.4, fact:fact#F3

## Verdicts
- §1 OK — outline-ch12:§本质 / 大纲原则, outline-ch12:§构件声明, outline-ch12:§Ch1 大纲（理论）, fact:pre
- §1.0 OK — outline-ch12:§1.0, outline-ch12:§本质 / 大纲原则, fact:pre
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1, fact:fact#F3
- §1.2 OK — outline-ch12:§1.0, fact:fact#F1, fact:fact#F3
- §1.3 OK — outline-ch12:§1.0, outline-ch12:§Ch1 大纲（理论）, fact:pre, fact:fact#F3
- §1.4 OK — outline-ch12:§1.2, outline-ch12:§构件声明, fact:fact#F1
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§本质 / 大纲原则
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§2.1, outline-ch12:§2.2, outline-ch12:§2.3, outline-ch12:§2.4, outline-ch12:§2.7
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.4, fact:fact#F1
- §2.3 OK — outline-ch12:§2.3, fact:fact#F1, fact:fact#F3
- §2.4 OK — outline-ch12:§2.4, fact:fact#F2, fact:fact#F3
- §2.5 OK — outline-ch12:§2.4, outline-ch12:§2.3, fact:fact#F3
- §2.7 OK — outline-ch12:§2.7, fact:fact#F2, fact:fact#F3
- §2.8 OK — outline-ch12:§2.8, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4

## Probes
- 未读懂处: §2.4 `push $0` 的“栈顶哨兵槽”只说与帧指针链无关，没说明谁消费它；后一句又把回溯终止条件归到 `%ebp == 0`，初读需要回读才分清两条线索。
- 可删句: §2.3.1 末尾再次重复 §2.3 正文的 `I386_VM_USER` 前提（`CR4.SMAP = 0` 且 `CR4.SMEP = 0`），可在表后省略以免同一限定讲两遍。
- 回读: §2.1 的三行常量、`AT()` 与位置计数器关系需要对照 §2.2 的 `LOADADDR` 掩码解释回读一次，才能把 J1 的装载侧闭合。
- 结构判定: Ch1 四时刻与 J1–J4 总纲清楚，Ch2 按链接→装载→建表→入口展开，每节都有“逐条解码”和 J1–J4 回指；主线“四个时刻靠什么不脱节”在读完后可复述。

SUBAGENT WORK END
