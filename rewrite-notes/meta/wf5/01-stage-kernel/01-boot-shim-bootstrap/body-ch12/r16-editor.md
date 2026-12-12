<!-- wf5 {"body_sha": "403b22faf80eb345c3743a71bdc4d33160ce638f259634fedeab95d00ca2bfb8", "commit": "7c0839c8ae2003103e00a90a78deb918b36dd6df", "dispatch": "ses_wf501bootbodych116editor95aaa727ec53", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r16-e7540e47/artifact/body-ch12-51651918.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r16-e7540e47/editor.prompt.md": 1.0}, "role": "editor", "round": "r16", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1 — 章首段第三句提前给出 §1.1 的问题答案（`image[]` 不是引导器载荷）并回指 §1.1，打断「交接」开场 — 删去该句；§1.1 已用「为什么内核自带表不是引导器载荷？」引入同一结论，章首段只留三问与范围 — 依据: outline-ch12:§本质 / 大纲原则, outline-ch12:§1.1
- [P3] §1.1 — 首段「…复制到 `.usermapped` 全局 [kinfo](minix3/minix/kernel/usermapped_data.c:kinfo) 后。」句末「后」悬空，句子不成句，读者要回读 — 删去「后」，改为「…全局 [kinfo](minix3/minix/kernel/usermapped_data.c:kinfo)。」 — 依据: outline-ch12:§1.1, fact:fact#F1
- [P3] §1.2 — 「构造侧`pre_init`」缺空格，与全文「构造侧 `pre_init`」不一致（§1.4 表 I4 行、§2.1 首段同形） — 三处统一为「构造侧 `pre_init`」 — 依据: outline-ch12:§1.2

## Verdicts
- §1 OK — outline-ch12:§本质 / 大纲原则, fact:fact#F1
- §1.0 OK — outline-ch12:§1.0, fact:fact#F1
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — outline-ch12:§1.3, fact:fact#F2
- §1.4 OK — outline-ch12:§1.4, outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）, fact:fact#F1
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2
- §2.2 RESOLVED — F-2fc8c961ccc5 — "earm 由其 `pre_init`/`get_parameters` 走另一套参数来源写入暂存 `kinfo`，riscv64 无 C 实现；本节不展开逐路径 memmap 构造差异"
- §2.3 OK — outline-ch12:§2.3, fact:fact#F2

## Probes
- 结构判定: Ch1 按理论章收 ML-1/ML-2/ML-3 的概念建模，Ch2 用 `kmain` 接收段的 C 代码逐条兑现 I1–I4；章首段、小结、概念自检表与代码接收清单与大纲一致，未把 Ch1 的构件强加给 Ch2。
- 可删句: §2.2 末段「「构造侧」沿用 §1.2 的定义；发送侧指 Ch3 设计章里 Rust 重写中产生并交出引导数据的一侧」——发送侧在 §2.2 未再出现，定义与 §1.2 重复。
- 重复: 「`image[]` 不是引导器载荷」在 §1.1、§1.2、§1.4、§2.1、§2.2 反复重述；作为主线纠偏基本可接受，最伤结构的是 §1 章首段那次提前（已记 finding）。
- 读者操作指令: §1.4「遮住答案要点自答」与 §2.3「填不出来时回到 §2.0–§2.2」是教学装置，按大纲保留，不判问题。
- 取证腔: 无；「判据」「兑现」是本章接收模型自己的用语，不是 review 工具术语泄漏。
- 超载段落: 无；修后 §2.2 首段约一百七十字，全章没有需要回读的长段。
- 反事实: §1.2 表的「破坏形态」列与 §1.2、§2.1 正文互相呼应，未见被打断的位置。
- 未读懂处: 无；riscv64 行在表、正文与小结三处都标了「示意」，不会被误读成 Minix3 C 实现。
- 三架构: §1.3 明写「实现各异」「语义同一」，两条真实 C 构造路径加一条示意路径收敛到同一 `kinfo_t`，符合 L0 的三架构对照要求。

SUBAGENT WORK END
