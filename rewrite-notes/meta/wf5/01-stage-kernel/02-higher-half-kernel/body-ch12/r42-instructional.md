<!-- wf5 {"body_sha": "613d9d2e18b88a80df67555e9639a17e7d9bdba0d6ec3c42486bcf9d950c3ee1", "commit": "d416928139080db4e3f02eb90dc50f532cbbf731", "dispatch": "ses_wf502highebodych142instrub557d4e97b9a", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r42-02139e9d/artifact/body-ch12-2a076a3c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r42-02139e9d/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r42", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "1dd77959724a07fa21e4823239c3439edbfc37e28fdec63cc2903ce1537e5b85"}} -->
## Findings
- [P3] §2.0 — 路线句仍把「入口见 §2.4」列在「运行期映射见 §2.3/§2.5」之前，与正文先映射后入口的节序相反 — 对调为「运行期映射见 §2.3/§2.5，入口见 §2.4」 — 依据: §2.0, outline-ch12:§Ch2 大纲（C 源码分析）

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, outline-ch12:§1.0, fact:fact#F3
- §1.0 OK — outline-ch12:§1.0, outline-ch12:§1.1
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1, fact:fact#F3
- §1.2 OK — outline-ch12:§1.0, outline-ch12:§1.2, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §1.3 OK — outline-ch12:§1.0, outline-ch12:§本质 / 大纲原则
- §1.4 OK — outline-ch12:§1.2, outline-ch12:§Ch1 大纲（理论）, outline-ch12:§构件声明
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§2.1, outline-ch12:§2.2, fact:fact#F1, fact:fact#F4
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.2, fact:fact#F1
- §2.3 OK — outline-ch12:§2.3, fact:fact#F3
- §2.4 OK — outline-ch12:§2.4, fact:fact#F2, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, outline-ch12:§2.4, fact:fact#F1, fact:fact#F3
- §2.7 OK — outline-ch12:§2.7, outline-ch12:§本质 / 大纲原则
- §2.8 OK — outline-ch12:§2.8, outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§构件声明
- §2.0 RESOLVED — F-5b0126990f24 — "本章先讲建表与开分页（§2.3）再讲入口换栈跳转（§2.4）"

## Probes
- 未落地前置: §2.3 的 kinfo.mem_high_phys 与 §2.5 的 bootstrap_start/bootstrap_len 属 01 篇交接载荷，§1.3 已划界、本章不重述。
- 概念依赖: PT_LOAD/VMA/LMA（§1.1）→ AT()/LOADADDR（§2.1/§2.2）→ unpaged 两段布局（§2.2A）→ 恒等与高半映射（§2.3）→ 换栈与相对 call（§2.4）→ 栈落点（§2.5），无反向依赖。
- 引入顺序: 四时刻与 J1–J4 先立总纲（§1.1/§1.2），再按链接→装载→映射→入口展开；§2.3 恒等先于高半与开分页，符合大纲教学要点。
- 章末掌握物: §2.8 表与 J1–J4 索引逐条回收 §2.1/§2.2、§2.3/§2.5、§2.3、§2.4/§2.7，覆盖各节「学会什么」。
- 工作记忆负荷: §2.3 位常量集中到 §2.3.1 表回收，§2.7 用对照表回收两种寻址，未见单段超载。
- 悬空概念: 未发现自造且后文无落点的概念；§3/§4/§5 的前向指针均标明后续章。
- 构件声明: Ch1/Ch2 小结在 §1.4/§2.8，无独立失败对照标题，失败形态仅作局部反例，符合大纲「失败对照归 Ch3」。
- 三架构对照: §2.7 明写「两架构语义同一」与「各异，语义同一」，§2.2A.3 写「结构相同…分组原则相同」、§2.4 写「分工相同」，均有共同语义句。
- 节序建议: 无需调整；§2.2A 为 §2.3/§2.5 预置段归属，§2.5 紧随 §2.4 收栈落点。

SUBAGENT WORK END
