<!-- wf5 {"body_sha": "cc27428ab88e297f4fa05cadff9b3ab32010fb96bfba44d8b5756c668a79bdab", "commit": "b8e58ec410f9141e38de1cadb843edb7e127a34e", "dispatch": "ses_wf502highebodych132editorb16008a4f6c2", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r32-f7aa6c64/artifact/body-ch12-b44995ae.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r32-f7aa6c64/editor.prompt.md": 1.0}, "role": "editor", "round": "r32", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §1.0 — 章首导读的分页基础句句子残缺（“每一项指向一个页表、或直接指向一个 4MB 大页的表”缺谓语，“建表代码修改它”指代不明，多层分句挤进一个括号），读者在入口处读不清页目录与 PDE 的关系 — 最小修法：拆成“页目录的每一项（PDE）要么指向一张页表，要么直接指向一个 4MB 大页；建表代码修改的是页目录。访问无映射或权限不符的地址会触发页错误。” — 依据: §1.0, outline-ch12:§1.0
- [P2] §2.3 — 解释新栈上的 `push $0` 时插入低半临时栈里 `pre_init` 的 `%ebp` 保存槽，两条栈混在一句，读者无法把 `push $0` 与回溯链终止对起来（高半栈上 `kmain` 的保存槽同样为 0，由调用前清零 `%ebp` 决定） — 最小修法：先写“`push $0` 是栈顶哨兵、不在帧指针链上”，再另起一句说明 `head.S` 在调用 `pre_init` 前清零 `%ebp`，`pre_init` 与 `kmain` 保存的 `%ebp` 槽均为 0，回溯链在保存槽终止（§4.4） — 依据: §1.2, §2.3, outline-ch12:§2.4
- [P3] §2.1 — “三种写法得到的两套地址各不相同”主谓搭配不顺，“各不相同”指代不明 — 最小修法：改为“三种写法对两个地址的处理对照如下：” — 依据: §2.1, outline-ch12:§2.1
- [P3] §2.3 — “两个原因叠在一起”后只给出 `bl` 立即数范围不足一条原因，紧接的 `ldr`/`bx` 是机制说明而非第二个原因 — 最小修法：改成“这里不用 `bl kmain` 有两个原因：一是 `bl` 的立即数范围只有 ±32MB；二是这条路径要携带符号的绝对值，不依赖执行地址等于链接地址。” — 依据: §2.3, outline-ch12:§2.7
- [P3] §2.5 — “落段”是生硬缩略，且同篇 §2.7/§2.8 已用通行说法“段归属”，同一概念换名 — 最小修法：§2.5 与 §2.3 的“落段”统一改为“段归属”或“落在哪一段” — 依据: §2.5, §2.7, outline-ch12:§2.3
- [P3] §2.7 — “§2.6 无独立内容，编号从 §2.5 直接跳到 §2.7。”是编号说明而非教学内容，摆在节首打断读者进入对照表 — 最小修法：删去该句，或并入 §2.0 的路线说明 — 依据: §2.0, outline-ch12:§2.7

## Verdicts
- §1 OK — §1, §1. 概述, outline-ch12:§Ch1 大纲（理论）
- §1.0 OPEN — 依据: §1.0, outline-ch12:§1.0
- §1.1 OK — §1.1, outline-ch12:§1.1, fact:fact#F1, fact:fact#F3
- §1.2 OK — §1.2, outline-ch12:§1.0, fact:fact#F3
- §1.3 OK — §1.3, outline-ch12:§本质 / 大纲原则, outline-ch12:§构件声明
- §1.4 OK — §1.4, outline-ch12:§1.1, outline-ch12:§1.2
- §2 OK — §2, §2. C 源码分析, outline-ch12:§Ch2 大纲（C 源码分析）, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §2.0 OK — §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — §2.1, outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — §2.2, outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§2.2, fact:fact#F1
- §2.3 OPEN — 依据: §2.3, §1.2, outline-ch12:§2.4
- §2.4 OK — §2.4, outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — §2.5, outline-ch12:§2.3, fact:fact#F3
- §2.7 OK — §2.7, outline-ch12:§2.7, fact:fact#F2
- §2.8 OK — §2.8, outline-ch12:§2.8, fact:fact#F1, fact:fact#F3, fact:fact#F4

## Probes
- 结构判定: Ch1 讲本质建模（四时刻与 J1–J4），Ch2 用必要 C 代码逐段讲理论；章首段、小结、术语行内定义与局部失败形态均落地，无失败对照标题。
- 未读懂处: §1.0 分页基础句与 §2.3 `push $0`/帧指针回溯句已在 Findings 记为 P2。
- 可删句: §2.5 第 540 行「`.data` 起头那两行是另一个话题…」偏离“`k_initial_stktop` 落在哪一段”的主问题，可删或移入脚注。
- 取证腔: §2.5 的「三处证据各排除一种可能」表读起来像取证记录，但承担排除法的教学功能，可保留。
- 超载段落: §2.2 第 142 行 `LOADADDR` 位运算推导与 §2.3 第 262 行执行视图段信息密集，可拆句，事实完整。
- 回读: §1.1 四时刻表与 §2.8 小结表首尾呼应，J1–J4 的 C 落点在 §2.8 有索引。
- 重复: CR3 释义在 §1.2 与 §2.4 各出现一次，属可接受的跨节复述。

SUBAGENT WORK END
