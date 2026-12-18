<!-- wf5 {"body_sha": "53a79ef998e0d17a9b2fedfe372e9c869192f26234dd6c3df7ddb578b6152537", "commit": "a60fd4796a6c1789a7b19dfa9fc6c19e5c57805d", "dispatch": "ses_wf502highebodych105refere7324d062af40", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r05-02c2e272/artifact/body-ch12-250c946c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r05-02c2e272/reference.prompt.md": 1.0}, "role": "reference", "round": "r05", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.6 — 汇总表按四时刻分行，没有 J1–J4 编号索引：按“J4 的 C 落点”速查时只能从 §1.2 的定义自行推断到 §2.3 的换栈段。 — 在表后补一行「J1→§2.2、J2→§2.5、J3→§2.4、J4→§2.3」的索引。 — 依据: §1.2, §2.3

## Verdicts
- §1 OK — 依据: §1.0, outline-ch12:§本质 / 大纲原则
- §1.0 OK — 依据: outline-ch12:§1.0, §1.1
- §1.1 OK — 依据: outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — 依据: outline-ch12:§1.0, outline-ch12:§1.1
- §1.3 OK — 依据: outline-ch12:§本质 / 大纲原则, §1.0
- §1.4 OK — 依据: outline-ch12:§1.2, §1.2
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）, fact:fact#F3
- §2.0 RESOLVED — F-4a0d54b7d3c3 — "链接（§2.1）→装载（§2.2/§2.2A）→入口（§2.3）→运行期映射（§2.4/§2.5）"
- §2.1 OK — 依据: outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — 依据: outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 依据: outline-ch12:§2.1, fact:fact#F1
- §2.3 OK — 依据: outline-ch12:§2.7, fact:fact#F2
- §2.4 OK — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.6 OK — 依据: §2.1, §2.3, §2.4, §2.5

## Probes
- 缺数字: §2.6 的汇总表没有 J 编号列，J4 只在 §1.2 定义、在 §2.3 换栈段叙述，查“J4”时没有编号入口。
- 回读: §2.1 的 VMA/LMA 定义在 §1.1，随机翻到 §2.1 需要回读 §1.1 一次。
- 回读: §2.6“成对进入”行指向 §2.5 的证据，确认 i386 落点要回读 §2.5。
- 可删句: §1.1 表格前的“判据列引用 §1.2 的 J1–J4（定义见 §1.2）”与表头“（定义见 §1.2）”重复。
- 结构判定: 章节顺序与 §2.0 路线一致（入口 §2.3 在映射 §2.4/§2.5 之前）；§1/§2 引用全部有落点，§3–§5 引用均为后文前向引用。

SUBAGENT WORK END
