<!-- wf5 {"body_sha": "8af66b5d53f59aa23ed41b7d1dd514b2eab9c9490bca86913008d606766b72fc", "commit": "87ff43cc746f7c20980de43efb16a7825aff6a7f", "dispatch": "ses_wf502highebodych101refere74dec168cec2", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r01-c9c6c29f/artifact/body-ch12-86a4a3d7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r01-c9c6c29f/reference.prompt.md": 1.0}, "role": "reference", "round": "r01", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P1] §2.2 — 大纲 §2.2 的装载器分析（`loadfile`/`internalize_phdr`/`LOADADDR`）未落点，只有 §2.6 一行指到 01 篇。最小修法：补回该节，或声明归属并同步大纲。依据: outline-ch12:§2.2, fact:fact#F4
- [P3] §1.1 — 判据列引用 J1–J4（定义在 §1.2）且无「展开位置」列，从表里跳不到展开节。最小修法：表前加「J1–J4 见 §1.2」。依据: outline-ch12:§1.1
- [P3] §2.3 — `head.S` 从 `pre_init` 返回后讲起，入口 `%eax`/`%ebx` 约定无可查段落，只在 §2.4 的签名与断言里隐含。最小修法：补两行或指向 01 篇。依据: outline-ch12:§2.4
- [P3] §2.4 — 「见 §2.4 的表」实指 §2.4.1 的位表，在 §2.4 内部自查会绕一圈。最小修法：改为「见 §2.4.1」。

## Verdicts
- §1 OK — 依据: outline-ch12:§Ch1 大纲（理论）, outline-ch12:§本质 / 大纲原则
- §1.0 OK — 依据: outline-ch12:§1.0（J1–J4 与范围分落在 §1.2/§1.3，结构重排但内容都在篇内）
- §1.1 OK — 依据: outline-ch12:§1.1（P3 指路问题见 Findings）
- §1.2 OK — 依据: outline-ch12:§1.0, fact:fact#F1
- §1.3 OK — 依据: outline-ch12:§Ch1 大纲（理论）, fact:pre
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§构件声明
- §2.0 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 依据: outline-ch12:§2.1, fact:fact#F1
- §2.2 OPEN — 依据: outline-ch12:§2.2, fact:fact#F4
- §2.3 OK — 依据: outline-ch12:§2.3, outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.6 OK — 依据: outline-ch12:§2.7, outline-ch12:§2.8

## Probes
- 缺数字: §2.4 `pg_mapkernel` 循环 — 只给了页目录起点 961，没有给映射的 PDE 个数（`ceil(kern_size/4MB)`），读者无法从本章估出高半映射跨度。
- 回读: §2.5 的落点判定要连读 §2.1（`. += _kern_offset` 的次序）与 §2.2（`mpx.o` 不在改名名单）；单看 §2.5 的证据表无法复核。
- 回读: §2.4 的 `pg_identity` 解码引用 §1.2 的 J1–J4；§2.3 的 ARM 跳转与 §2.6 的 ARM 栈段归属分居两节，查 ARM 对照要读两处。
- 结构判定: 两段「失败现场如下」都排在最后一个编号小节之后、不属于任何 §N.M，按节号速查时只能靠全文搜索。
- 密度: §2.4 的 `I386_VM_USER` 条目同时带 SMEP/SMAP、CR4.PGE/PSE 与 CR0.PG，第一遍要回读两次。

SUBAGENT WORK END
