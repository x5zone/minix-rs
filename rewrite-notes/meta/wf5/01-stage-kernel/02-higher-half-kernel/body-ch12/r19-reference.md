<!-- wf5 {"body_sha": "b75079bdbdbc7246378accd01dbdc45cea02eb6b205411d54e0acd389252a5f5", "commit": "b9a4b067771be7159f8383d01e9374f965f69882", "dispatch": "ses_wf502highebodych119refere64070abdce3a", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r19-51243973/artifact/body-ch12-32d86e6e.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r19-51243973/reference.prompt.md": 1.0}, "role": "reference", "round": "r19", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §1.2 — J3、J4 两行没有像 J1、J2 那样给出 C 源落点指针，查它们的源码位置只能翻到 §2.8 的索引。 — J3 行加「（落点见 §2.4）」、J4 行加「（落点见 §2.3/§2.7）」。 — 依据: outline-ch12:§1.0
- [P3] §2.2A 两段式布局：unpaged 段与高半段 — 本节约 70 行、含五六个话题，没有子标题或段首索引；从 §2.5 回来查「mpx.o 为何不在名单」只能逐段扫。 — 节首加一行路线，或给「改名规则 / 两套名字与落点 / ARM 对照与反例」三段加粗小标题。 — 依据: outline-ch12:§2.2
- [P3] §2.3 — `_C_LABEL` 在代码与解码里直接使用，本节没有解释；定义要回到 §2.2A（恒等宏）或 §2.5（三跳展开）。 — 首次出现处加括注「（`_C_LABEL` 在 ELF 下为恒等宏，见 §2.2A）」。 — 依据: outline-ch12:§2.4

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, outline-ch12:§本质 / 大纲原则
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1
- §1.2 OK — outline-ch12:§1.0
- §1.3 OK — outline-ch12:§1.0
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.2
- §2.3 OK — outline-ch12:§2.4, outline-ch12:§2.3, fact:fact#F2
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F1
- §2.7 OK — outline-ch12:§2.7, fact:fact#F2
- §2.8 OK — outline-ch12:§2.8, fact:fact#F1

## Probes
- 缺数字: §2.5 的 `k_initial_stktop` 只给到 0xF04xxxxx 一段，没有页目录下标或可复核的 nm 值；§2.4 已算出 961，两节没有接上。
- 需回读: §2.3 的 `_C_LABEL` 要回 §2.2A/§2.5 才有解释；§2.7 的 `ldr`/`bx` 语义只在 §2.3 展开。
- 速查: §2.8 的 J1–J4 → 小节索引最有用，但 §1.2 定义处没有回指它。

SUBAGENT WORK END
