<!-- wf5 {"body_sha": "8a0d9d6bc3664a4b97964a6f75d875737af219c5da1e115a7b7677380820f49e", "commit": "f67129e9464ae8e238abeb0d8719fadbed24f45b", "dispatch": "ses_wf502highebodych144instru4d4af1e6353f", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r44-db0079fb/artifact/body-ch12-f9d43cb7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r44-db0079fb/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r44", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "1dd77959724a07fa21e4823239c3439edbfc37e28fdec63cc2903ce1537e5b85"}} -->
## Findings
（无）

## Verdicts
- §1 OK — outline-ch12:§1.0, outline-ch12:§1.1, outline-ch12:§1.2, outline-ch12:§构件声明
- §1.0 OK — outline-ch12:§1.0, outline-ch12:§Ch1 大纲（理论）
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1, fact:fact#F3
- §1.2 OK — outline-ch12:§1.0, outline-ch12:§1.1
- §1.3 OK — outline-ch12:§1.0, outline-ch12:§2.3, fact:fact#F3
- §1.4 OK — outline-ch12:§1.2, outline-ch12:§构件声明
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§构件声明, fact:pre
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§2.1, outline-ch12:§2.2, outline-ch12:§2.3, outline-ch12:§2.4, outline-ch12:§2.7, outline-ch12:§2.8
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.2, outline-ch12:§2.4, fact:fact#F1, fact:fact#F3
- §2.3 RESOLVED — F-6e80db3a30f3 — "全铺是达成它的廉价手段，不是它本身的要求。"
- §2.4 OK — outline-ch12:§2.4, fact:fact#F2, fact:fact#F3
- §2.5 OK — outline-ch12:§2.4, fact:fact#F1, fact:fact#F3
- §2.7 OK — outline-ch12:§2.7, outline-ch12:§本质 / 大纲原则
- §2.8 OK — outline-ch12:§2.8, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4

## Probes
- 概念依赖: Ch1 §1.1 先立 VMA/LMA、恒等映射、高半与四时刻，§1.2 收成 J1–J4；Ch2 §2.1–§2.5 逐项落 C 源，§2.7 对照入口，§2.8 回收，依赖顺序成立。
- 章末掌握物: §1.4 回收四时刻、J1–J4 与“符号值/可访问地址”；§2.8 用四时刻表和 J1–J4 索引回收 C 落点，掌握物齐备。
- 结构判定: §2.1→§2.2/§2.2A→§2.3→§2.4→§2.5→§2.7→§2.8 与“链接→装载→映射→进入”主线一致；先建表后入口的节序安排已在 §2.0 说明，无需调整。
- 未落地前置: §1.0 以“页目录项直接指向 4MB 大页”作分页直觉，未标注这是 x86-32 形态（ARM32 为 1MB section），跨架构读者可能先入为主。
- 未读懂处: §2.5 末段 `bootstrap_start`/`bootstrap_len` 与 `add_memmap` 一段落在“k_initial_stktop 落在哪一段”标题下，初次读需回读才能看出它在回答“初始栈不会被交回空闲内存”。
- 可删句: §2.0 “§2.6 无独立内容，编号从 §2.5 直接到 §2.7”是内部编号说明，读者按节号阅读不受影响。
- 回读: §2.4 开头先讲压栈调 `pre_init`，低半临时栈 `load_stack` 到本节末段才交代，`%ebp` 清零也嵌在 `push $0` 的解释里，首次读需回读拼装入口前半段。
- 工作记忆: §2.2A.2 用两张表把“输出文件名前缀”与“符号前缀”分开，§2.3.1 用常量表收束位定义，密度虽高但可查表，不构成超载。
- 三架构对照: §2.2A.3、§2.4、§2.7、§2.8 的架构差异段都先给共同语义或共同原则再列实现差异（§2.7 明写“两架构语义同一”，§2.8 明写“两边的语义相同”），未见只堆细节。
- 构件声明: 大纲声明 Ch1/Ch2 失败对照为“无”、Ch3 不写；正文无“失败对照”标题或等价整节，§2.2 的“失败形态”是单句局部教学反例，符合大纲“局部失败形态可作教学反例”。

SUBAGENT WORK END
