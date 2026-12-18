<!-- wf5 {"body_sha": "cbb080f9a86c0b2ea7b8d8a78b83c8ccdb56cd2a141e33cabde2c6a666e56f2c", "commit": "8714a91a226658cabd9f309e4d017cc77c22b14a", "dispatch": "ses_wf502highebodych114beginn0d4791779aae", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r14-35603e1c/artifact/body-ch12-f6cc4e10.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r14-35603e1c/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r14", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.2A 两段式布局：unpaged 段与高半段 — “`#ifndef UNPAGED` 下 `#define kmain __k_unpaged_kmain`” 这处括注读起来反直觉：普通编译反而把 `kmain` 改名，读者会以为它在低半，而括注没有说明 `UNPAGED` 由哪条编译规则定义。 — 最小修法：补一句“名字带 `unpaged` 不代表它在低半（见 §2.5）”，或删掉宏细节只留“定义与 objcopy 改过的引用同名”。
- [P3] §2.4 — 术语引入次序不稳：`CR0`/`CR4` 在五步表和解码段里先当已知词用、解释却放在本节末尾的引用块，`TLB` 与 `W^X` 首次出现时没有解释，而 §1.0 只承诺“分页的最小直觉”。 — 最小修法：把 `CR0`/`CR4` 的引用块前移到五步表之前，并在 `TLB`/`W^X` 首次出现处各补半句定义。
- [P3] §2.6 — 本章小结编号为 §2.6，却排在 §2.7 ARM32 对照之后，编号与阅读顺序不一致，按编号回查的读者会以为漏了一节。 — 最小修法：把小结改回大纲编号 §2.8，或把 §2.7 改为 §2.6、小结改为 §2.7。

## Verdicts
- §1 OK — outline-ch12:§本质 / 大纲原则, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1
- §1.2 OK — outline-ch12:§1.0, fact:fact#F1
- §1.3 OK — outline-ch12:§1.0
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.2, fact:fact#F1
- §2.3 OK — outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F3
- §2.7 OK — outline-ch12:§2.7, fact:fact#F2
- §2.6 OK — outline-ch12:§2.8, fact:fact#F3

## Probes
- 未读懂处: §2.2A（L167）的 `kmain` 宏括注：为什么 `#ifndef UNPAGED` 时反而改成 `__k_unpaged_kmain`，读完不确定 `main.o` 属于哪一份副本。
- 回读: §2.4 的位表与 §2.5 的两重后果各回读一次后能接上，没有需要跳过的段落。
- 结构判定: 主线“四时刻 → J1–J4 → C 落点”一路成立；唯一的结构卡点是 §2.7 排在 §2.6 之前。
- 可删句: §2.7 的 ARM32 叙述与 §2.3 的 ARM32 段重复，可只留差异表与“语义同一”的结论。

SUBAGENT WORK END
