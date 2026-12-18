<!-- wf5 {"body_sha": "f0c1ea52a36929bd24f96759b1ca5993c3fd39b81b14d85d33177444dc8e100e", "commit": "b9a4b067771be7159f8383d01e9374f965f69882", "dispatch": "ses_wf502highebodych119editor98c66bc43e23", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r19-51243973/artifact/body-ch12-32d86e6e.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r19-51243973/editor.prompt.md": 1.0}, "role": "editor", "round": "r19", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.2 — 第 3 步写「故 p_vaddr 低 27 位为 0」，与紧随的例子 `p_vaddr = 0xF0410000` 矛盾：它的低 27 位是 `0x00410000`。 — 改为「p_vaddr 的 bit 27 为 0、低 27 位等于 p_paddr 的低 27 位」。 — 依据: §2.2, fact:fact#F4
- [P2] §2.2 — 第 3 步一段话同时承担筛选、读入目标、`internalize_phdr`、掩码推导与对账桥，句子超载，读者难以分段复述。 — 拆成「筛选 / 读入目标 / 对账与掩码」三条短段或列表，掩码推导单独成段。 — 依据: §2.2, outline-ch12:§2.2
- [P3] §2.4 — 「细表按条目记录保留区，粗档按粗粒度区间记录」中的「细表/粗档」没有定义，读者不知道指什么。 — 删去这半句、只留「差异见 01 篇 §2.3 的推演」，或先用一句话说明两者所指。 — 依据: §2.4, fact:fact#F3
- [P3] §2.7 — 小节编号从 §2.5 直接跳到 §2.7，缺 §2.6，正文没有说明，读者会以为漏了一节。 — 在 §2.7 开头补一句编号说明，或统一重编号并同步全篇引用。 — 依据: §2.7, outline-ch12:§Ch2 大纲（C 源码分析）

## Verdicts
- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — 对照 outline-ch12:§1.0
- §1.1 OK — 对照 outline-ch12:§1.1、outline-ch12:§Ch1 大纲（理论）
- §1.2 OK — 对照 outline-ch12:§1.0、outline-ch12:§Ch1 大纲（理论）
- §1.3 OK — 对照 outline-ch12:§Ch1 大纲（理论）
- §1.4 OK — 对照 outline-ch12:§1.2、outline-ch12:§Ch1 大纲（理论）
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、fact:fact#F1
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F1
- §2.2 OPEN — 依据: §2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 outline-ch12:§2.2、outline-ch12:§构件声明
- §2.3 OK — 对照 outline-ch12:§2.4、fact:fact#F2
- §2.4 OK — 对照 outline-ch12:§2.3、fact:fact#F3
- §2.5 OK — 对照 outline-ch12:§2.3、fact:fact#F3
- §2.7 OK — 对照 outline-ch12:§2.7、outline-ch12:§Ch2 大纲（C 源码分析）
- §2.8 OK — 对照 outline-ch12:§2.8、outline-ch12:§Ch2 大纲（C 源码分析）

## Probes
- 可删句: §2.5「同一个 `mpx.o` 里的这几处栈定义落点相同。」——结论已由前三行证据给出，删去不损论证。
- 结构判定: Ch1 的理论建模与 Ch2 的 C 源落点齐备；章内失败推演是局部教学反例，不构成独立的「失败对照」构件。
- 回读: §2.1 的 AT() 对账、§2.4 的五步建表、§2.5 的栈落点三段证据，都能在不回看源码时复述。

SUBAGENT WORK END
