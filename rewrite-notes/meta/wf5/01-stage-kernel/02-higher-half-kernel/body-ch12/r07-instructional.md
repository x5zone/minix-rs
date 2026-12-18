<!-- wf5 {"body_sha": "9a367fd771b2a4328f9d7786f9f8fe118b2579233d82a3257936892ff4eb3179", "commit": "59929f12e9d2b5f6cb947c3f0f32dabb937587de", "dispatch": "ses_wf502highebodych107instru84fcd1a4c1ef", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r07-70750681/artifact/body-ch12-311219f0.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r07-70750681/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r07", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §1.1 — 「设备窗口（设备 MMIO 映射）」只在四时刻表出现一次，§2.4 讲同一件事时改称「设备寄存器或空洞的区间」，同一概念换了名字。 — 在 §2.4 的 PWT/PCD 处补一句「即 §1.1 所称的设备窗口」，或把 §1.1 的括注改为「非 DRAM 区间」并删去「设备窗口」。 — 依据: outline-ch12:§1.1, outline-ch12:§2.3

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, outline-ch12:§本质 / 大纲原则
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.0, outline-ch12:§1.1
- §1.3 OK — outline-ch12:§本质 / 大纲原则, fact:pre
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）, fact:pre
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.2
- §2.3 OPEN — F-61065cb4ce24
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F3
- §2.6 OK — outline-ch12:§2.8, outline-ch12:§2.7

## Probes
- 未落地前置: §2.3 的 `pg_identity`「铺满 4 GiB」在 §2.4 才展开；三条推演先把它当已知，此处只有指路没有回顾。
- 概念图: 四时刻与符号值/可访问性 → J1–J4 → Ch2 的链接、装载、入口、映射、栈；J1→§2.1/§2.2，J2→§2.4/§2.5，J3→§2.4，J4→§2.3。
- 序建议: 保留现序；§2.3 先给控制流起点是合理的，但首次引用 `pg_identity` 时值得在「见 §2.4」之外补一句回顾。
- 负荷: §2.2A 与 §2.4 是两个负荷高峰；§2.4.1 的位表适合当查表，不必背。
- 结构判定: 大纲「构件声明」Ch1/Ch2 的小结=需要（§1.4/§2.6 均在），失败对照=无（只有各节局部失败形态，没有独立失败对照节）。
- 三架构: §2.2A「分组原则相同」、§2.3「分工相同」、§2.6「两边的语义相同」都点明了；§2.5 的 ARM 括注只给差异，属证据格，不单独判。
- finding 处置: F-61065cb4ce24 仍成立——§2.3 新增句只断言「SP 16 字节对齐」，没有给出 `k_initial_stktop` 的对齐来源，也没有核算两条 `push` 与 `call` 之后的 SP 偏移；若栈顶 16 字节对齐，入口 SP 反而不满足 i386 ABI 的 (ESP+4)≡0 (mod 16)。§1.4 的 J4 收束也只写「成对」。

SUBAGENT WORK END
