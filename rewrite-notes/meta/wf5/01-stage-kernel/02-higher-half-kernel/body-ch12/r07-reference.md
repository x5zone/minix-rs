<!-- wf5 {"body_sha": "bf5aa076b9b15da5dc5a42048f3305f4a3acf4511606f83a161d67f823181fad", "commit": "59929f12e9d2b5f6cb947c3f0f32dabb937587de", "dispatch": "ses_wf502highebodych107referea78518b304c2", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r07-70750681/artifact/body-ch12-311219f0.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r07-70750681/reference.prompt.md": 1.0}, "role": "reference", "round": "r07", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §1.2 — 「J1–J4 到具体小节的映射表」在第 5 章与 §2.6 各指一份，同一措辞两处指路，读者无法判断哪份是权威。最小修法：§1.2 改为「到第 5 章测试声明的映射」，或在 §2.6 标注「C 源落点索引」。依据: §1.2, §2.6
- [P3] §2.1 — 「低侧 `.unpaged_*` 三段」首次出现处未列段名，三段名散在 §2.2A、§2.4、§2.5。最小修法：此处括注（`.unpaged_text`、`.unpaged_data`、`.unpaged_bss`）。依据: §2.1, outline-ch12:§2.1
- [P3] §2.3 — 「其三」一段三次重述两条 `push` 在新栈上，且结论「必须排在 `call` 之前」先于论证出现，读者要回读一遍。最小修法：删去重复的括注与破折号从句，按「序言先写旧栈 → 切栈只能前置到 `call` 前 → `head.S` 已如此」三句重写。依据: §2.3
- [P3] §2.4 — 五步表第 2 行写「把低地址全部映射成恒等（VA = PA）」，与本节后文「一次把 1024 项全部填完」「4 GiB 全部置为 PRESENT」不一致，读者会以为只映射低地址。最小修法：改为「把整个 4 GiB 按 4MB 大页恒等映射（VA = PA）」。依据: §2.4
缺数字: §1.2 J4 只写「SP 按 ABI 对齐」，没有给 i386 的 16 字节对齐值；该数要到 §2.3 才查得到。

## Verdicts
- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）、§1.1、§1.2
- §1.0 OK — 对照 outline-ch12:§1.0
- §1.1 OK — 对照 outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — 对照 outline-ch12:§1.0
- §1.3 OK — 对照 outline-ch12:§1.0
- §1.4 OK — 对照 outline-ch12:§1.2
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、fact:pre
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F1
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 outline-ch12:§2.1、fact:fact#F1
- §2.3 OK — 对照 outline-ch12:§2.4、fact:fact#F2
- §2.4 OK — 对照 outline-ch12:§2.3、fact:fact#F3
- §2.5 OK — 对照 outline-ch12:§2.3、fact:fact#F3
- §2.6 OK — 对照 outline-ch12:§2.7、outline-ch12:§2.8

## Probes
- 回读: §2.5 证据表第 3 行引用 `. += _kern_offset` 判落点，该符号在 §2.1 定义，行内没有节号指针。
- 结构判定: 15 个位置标题齐全；§2.6 汇总表同时回收四时刻与 J1–J4，可当本章索引用。

SUBAGENT WORK END
