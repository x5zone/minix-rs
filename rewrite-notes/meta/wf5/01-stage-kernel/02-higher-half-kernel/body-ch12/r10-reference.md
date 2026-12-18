<!-- wf5 {"body_sha": "b2aad4857b29868feb8d7d1e4ef2c975ee3eac8459be8d7c9ca93f8c7ee4b4a8", "commit": "94a25d642477a560f5cb351490d9ac46e5d3da47", "dispatch": "ses_wf502highebodych110refere263ef0f35dbf", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r10-94c6c984/artifact/body-ch12-37bf0eb3.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r10-94c6c984/reference.prompt.md": 1.0}, "role": "reference", "round": "r10", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.3 — 「call kmain」的位移推导挤在一个长段里，公式与代入过程埋在散文中，查「为什么负位移能回绕到高半」要整段重读。 — 把 `位移 = S − (P + 5) = 0xF0000000 + (低侧总长 + 高侧段内偏移 − 调用点偏移 − 5)` 单独成行，散文只留结论与量级。 — 依据: §2.3
- [P3] §2.4 — `I386_VM_USER` 的安全前提用三层括注讲 SMAP/SMEP，查「USER 位为什么不出事」时要逐层拆括号。 — 把括注拆成两句：Ring 0 下 USER 不参与判定；SMAP/SMEP 的前提与 `vm_enable_paging` 的位操作各起一句。 — 依据: §2.4

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, fact:pre
- §1.0 OK — outline-ch12:§1.0, §1.1
- §1.1 OK — outline-ch12:§1.1, §1.2
- §1.2 OK — outline-ch12:§1.1, outline-ch12:§2.3, fact:fact#F1
- §1.3 OK — outline-ch12:§1.0, fact:pre
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）, fact:fact#F1
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — §2.1, §2.5, fact:fact#F1
- §2.3 OK — outline-ch12:§2.3, outline-ch12:§2.4, outline-ch12:§2.7
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, outline-ch12:§2.7, §2.2A
- §2.6 OK — outline-ch12:§2.8, §1.2

## Probes
- 缺数字: §2.2 LOADADDR 的掩码 0x07ffffff 未说明数值含义（27 位，即 128MB 地址窗口），读者无法从本章判断该对账桥的适用范围。
- 回读: §2.5 的「mpx.o 不在改名名单」判据需回看 §2.2A；§2.5 已给一句机制摘要与指路，一跳可达。
- 结构判定: §2.6 的 J1–J4 → 小节索引可用，随机打开 §2.x 可从该表回到 J 定义，不必回读 §1。

SUBAGENT WORK END
