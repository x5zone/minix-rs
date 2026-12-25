<!-- wf5 {"body_sha": "e572f561ecb420a23fae494f8ca25eccab1c59d0af166e8250fe09eae8d80c12", "commit": "a86c1ccfb7d8c2474a00078b3b0201a49fe3398a", "dispatch": "ses_wf502highebodych145instru3371ddbd3c09", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r45-cae223fb/artifact/body-ch12-60136eb6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r45-cae223fb/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r45", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "1dd77959724a07fa21e4823239c3439edbfc37e28fdec63cc2903ce1537e5b85"}} -->
## Findings
- [P3] §2.0 — “§2.6 无独立内容，编号从 §2.5 直接到 §2.7”是编号元注释，不属于教学内容 — 删去该句，保留前后路线表 — 依据: outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§2.7
- [P3] §2.1 — `.usermapped` 的共享对象 `kinfo` 与 §2.3 `pre_init` 的启动信息 `kinfo_t kinfo` 同名不同对象，正文未消歧 — 在 §2.1 首次提到 `.usermapped` 的 `kinfo` 时加括注，或在 §2.3 代码前加一句同名消歧 — 依据: outline-ch12:§2.1, outline-ch12:§2.3
- [P3] §2.1 — 表头“本脚本里的例子”下列了脚本中不存在的 `AT(_kern_phys_base)` 反例行 — 把列名改为“本脚本里的写法/对照”或将该行移出该列 — 依据: outline-ch12:§2.1, fact:fact#F1
- [P3] §2.3 — `pre_init` 代码中的 `kinfo.freepde_start` 未在逐条解码里对应到 `pg_mapkernel` 的返回值 — 在返回值解码句补“存入 `kinfo.freepde_start`” — 依据: outline-ch12:§2.3, fact:fact#F1

## Verdicts
- §1 OK — §1. 概述, outline-ch12:§Ch1 大纲（理论）, outline-ch12:§1.0, outline-ch12:§构件声明, fact:fact#F1
- §1.0 OK — §1.0, outline-ch12:§1.0, outline-ch12:§本质 / 大纲原则, fact:fact#F1
- §1.1 OK — §1.1, outline-ch12:§1.1, outline-ch12:§本质 / 大纲原则, fact:fact#F1, fact:fact#F2, fact:fact#F3
- §1.2 OK — §1.2, outline-ch12:§1.0, outline-ch12:§本质 / 大纲原则, fact:fact#F1, fact:fact#F3
- §1.3 OK — §1.3, outline-ch12:§1.0, outline-ch12:§Ch1 大纲（理论）, fact:pre, fact:fact#F3
- §1.4 OK — §1.4, outline-ch12:§1.2, outline-ch12:§构件声明, fact:fact#F1
- §2 OK — §2, outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§构件声明, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §2.0 OK — §2.0, outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§2.1, outline-ch12:§2.2, outline-ch12:§2.3, outline-ch12:§2.4, outline-ch12:§2.7, outline-ch12:§2.8
- §2.1 OK — §2.1, outline-ch12:§2.1, outline-ch12:§构件声明, fact:fact#F1
- §2.2 OK — §2.2, outline-ch12:§2.2, fact:fact#F1, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.2, outline-ch12:§2.7, fact:fact#F1, fact:fact#F4
- §2.3 OK — §2.3, outline-ch12:§2.3, outline-ch12:§2.1, fact:fact#F1, fact:fact#F3
- §2.4 OK — §2.4, outline-ch12:§2.4, outline-ch12:§2.7, fact:fact#F2, fact:fact#F3
- §2.5 OK — §2.5, outline-ch12:§2.3, outline-ch12:§2.4, outline-ch12:§2.7, fact:fact#F1, fact:fact#F3
- §2.7 OK — §2.7, outline-ch12:§2.7, outline-ch12:§本质 / 大纲原则, fact:fact#F2, fact:fact#F3
- §2.8 OK — §2.8, outline-ch12:§2.8, outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§构件声明, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4

## Probes
- 未落地前置: §2.3 对 `I386_VM_USER` 的安全前提 `CR4.SMAP=0`、`CR4.SMEP=0` 只作声明，未交代启动路径上由谁保证。
- 结构判定: Ch1 按总问题→四时刻→J1–J4→范围→小结，Ch2 按链接→装载→映射→进入→栈落点→ARM 对照→小结展开，构件声明逐项兑现，未发现构件功能违规或三架构堆机制。
- 节序建议: 维持现序；§2.3 先于 §2.4、§2.5 独立成节分别服务 J3 与 J2，顺序合理。
- 引入顺序: 主要概念在首次出现处定义或由紧邻的逐行解码落地；`k_initial_stktop` 的落点判定显式延后到 §2.5。
- 回读: §1.1 第 30 行一句串起四个时刻，信息密但可顺读；§2.4 低半临时栈到末段才交代，前后跨度稍大但不影响理解。
- 三架构对照: §2.2A.3、§2.4、§2.7、§2.8 的对照段均点明共同语义（结构/分工相同或语义同一），无只并列机制之段。

SUBAGENT WORK END
