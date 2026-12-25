<!-- wf5 {"body_sha": "415f3ed4e9262b9ca44bd9b6fc94246a9994f861881a2fba719816208536e1bc", "commit": "a86c1ccfb7d8c2474a00078b3b0201a49fe3398a", "dispatch": "ses_wf502highebodych145refere6707efea3366", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r45-cae223fb/artifact/body-ch12-60136eb6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r45-cae223fb/reference.prompt.md": 1.0}, "role": "reference", "round": "r45", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "1dd77959724a07fa21e4823239c3439edbfc37e28fdec63cc2903ce1537e5b85"}} -->
## Findings
（无）

## Verdicts
- §1 OK — §1. 概述, outline-ch12:§Ch1 大纲（理论）, fact:pre
- §1.0 OK — outline-ch12:§1.0, §1.1
- §1.1 OK — outline-ch12:§1.1, §1.2, fact:fact#F1
- §1.2 OK — outline-ch12:§1.0, §2.1, fact:fact#F1
- §1.3 OK — outline-ch12:§Ch1 大纲（理论）, §1.3
- §1.4 OK — outline-ch12:§1.2, §1.2, §1.4
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）, fact:pre
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）, §2.1, §2.8
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1, §1.2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4, §2.1
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, §2.2, fact:fact#F1, §2.3
- §2.3 OK — outline-ch12:§2.3, fact:fact#F1, fact:fact#F3, §1.2
- §2.4 OK — outline-ch12:§2.4, fact:fact#F2, fact:fact#F3, §2.2
- §2.5 OK — outline-ch12:§2.3, outline-ch12:§2.4, fact:fact#F1, §2.2A 两段式布局：unpaged 段与高半段
- §2.7 OK — outline-ch12:§2.7, §2.4, §2.2A 两段式布局：unpaged 段与高半段
- §2.8 OK — outline-ch12:§2.8, §1.2, §2.3

## Probes
- 结构判定: 四时刻与 J1–J4 有 §1.1/§1.2 速查表，常量与 CR0/CR4 位在 §2.3.1 集中成表，§2.8 给 J1–J4 到小节与 C 锚点的落点索引；随机抽查 §2.3/§2.5/§2.7 均一到两跳可答。
- 回读: §2.5 判定 k_initial_stktop 落点须回读 §2.2A.2（mpx.o 不在改名名单）与 §2.3（_kern_size 来源），两处均有指针。
- 回读: §2.4 的 call 位移推导依赖 §2.1 的 _kern_offset 分组偏移；§2.8 四时刻汇总表依赖 §2.1–§2.7 各节，文中已互链。
- 缺数字: §2.3.1 的 CR4 表只列 PSE/PGE，正文以 CR4.SMAP=0 与 CR4.SMEP=0 为前提却未给这两位位号（二者非 vm.h 常量，属外部位号）。
- 缺数字: §2.5 只给 k_initial_stktop 落在 0xF04xxxxx 一段，未给具体数值（由链接期决定，不列数值合理）。
- 可删句: §1.4 与 §2.8 的回收条目与 §1.2/§2.3 有少量重复，作为小结回收可保留。

SUBAGENT WORK END
