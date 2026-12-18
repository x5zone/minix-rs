<!-- wf5 {"body_sha": "0408b545c717b457cfa2f84c10c940542fe7691831ede91e6fa4c6caee4be11a", "commit": "e23e3287d0b3201b38bf82448db63bf0cafa66a5", "dispatch": "ses_wf502highebodych106instru4e913e4a5c82", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r06-e4bc9749/artifact/body-ch12-604af658.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r06-e4bc9749/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r06", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.3 — §1.1 的「进入」行把「对齐（SP 按 ABI 要求对齐）」列为 J4 判据，但 §1.2 的 J4 定义与 §2.3 的逐行解码都只讲了成对与不返回，对齐既没有来源也没有核对。 — 在 §2.3 补一句对齐核对：`k_initial_stktop` 的对齐来源，加上两条 `push` 与 `call` 之后的 SP 偏移对照 i386 ABI；若判定它不属于 J4，则同步从 §1.1 该行删去。 — 依据: §1.1, §1.2
- [P3] §2.2A 两段式布局：unpaged 段与高半段 — 引导句称「4MB 对齐判据语义相同」，紧接着的基址条目却说「映射粒度与基址约束不同，不能直接套用 i386 的判据」，二者互相矛盾；同一处「4MiB」与全文「4MB」写法不一致。 — 引导句收窄为「两架构的 VMA/LMA 分组判据语义相同；映射粒度与基址约束见下」，并统一写作 4MB。 — 依据: §2.2A

## Verdicts
- §1 OK — §1.1, §1.4, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — §1.0, outline-ch12:§1.0
- §1.1 OK — §1.1, outline-ch12:§1.1
- §1.2 OK — §1.2, outline-ch12:§Ch1 大纲（理论）
- §1.3 OK — §1.3, outline-ch12:§本质 / 大纲原则
- §1.4 OK — §1.4, outline-ch12:§1.2
- §2 OK — §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — §2.1, outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — §2.2, outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 RESOLVED — F-f68fc6707868 — "两架构的 VMA/LMA 分组与 4MB 对齐判据语义相同，差异只在基址数值、段名与改名名单"
- §2.3 OPEN — 依据: §1.1, §1.2
- §2.4 RESOLVED — F-3107a8e8902d — "Rust 侧的恒等窗口策略与 C 不同，见 §4.3。"
- §2.5 OK — §2.5, outline-ch12:§2.3, fact:fact#F3
- §2.6 RESOLVED — F-007108e575cc — "J1 → §2.1/§2.2；J2 → §2.4/§2.5；J3 → §2.4；J4 → §2.3（编号索引）。"

## Probes
- 未落地前置: §2.4 页目录/两级分页 — 本节直接以 `pagedir[1024]`、页目录下标与 PDE 展开建表，但 §1.0 只声明 ELF 程序头与分页直觉两样基础，多级结构定义又被 §1.3 交给 `../02-stage-vm/07-pagetable-struct.md`，读者手里没有最小铺垫。
- 结构判定: 概念依赖链 §2.1 链接 → §2.2/§2.2A 装载 → §2.3 入口控制流 → §2.4 建表 → §2.5 栈落点 → §2.6 回收成立；§2.0 已说明入口先于映射的取舍，不需要调整节序。
- 回读: §1.2 说 J1–J4 的映射表在「第 5 章开头」，而 §2.6 现在已给出 J1→§2.1/§2.2 的编号索引；若二者是同一张表，§1.2 的指路应更新，若不同（C 落点对测试落点），建议在 §1.2 注明区别。

SUBAGENT WORK END
