<!-- wf5 {"body_sha": "26d5776726f6bdf7b03509666ad19a7e2c8936e75a8c1a1da52eafc61500e071", "commit": "e402821118dfcdd7dbdf823ac16fa9a552bcf838", "dispatch": "ses_wf502highebodych127refere09a9ee27e5eb", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r27-5db8ae01/artifact/body-ch12-030e5d35.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r27-5db8ae01/reference.prompt.md": 1.0}, "role": "reference", "round": "r27", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.7 — §2.6 缺号说明只在 §2.0，直接跳到 §2.7 的读者需回读前文才能确认不是漏节 — 在 §2.7 开头补一句「§2.6 无独立内容，编号从 §2.5 直接到 §2.7」 — 依据: §2.0
- [P3] §2.2A 两段式布局：unpaged 段与高半段 — ARM32 基址条只给 `_kern_phys_base = 0x80200000`，未列 `_kern_vir_base = 0xF0400000` 与 `_kern_offset = 0x70200000`，查 ARM 装载地址时须回 §2.1/§2.3 取数 — 在该条的基址行补出这两个数值 — 依据: §2.1, §2.3

## Verdicts
- §1 OK — 对照: §1, §1.0, fact:fact#F1
- §1.0 OK — 对照: §1.0, §1.1, outline-ch12:§1.0
- §1.1 OK — 对照: §1.1, §1.2, fact:fact#F1, fact:fact#F3
- §1.2 OK — 对照: §1.2, §1.0, §2.4
- §1.3 OK — 对照: §1.3, §1.0, outline-ch12:§1.0
- §1.4 OK — 对照: §1.4, §1.2, outline-ch12:§1.2
- §2 OK — 对照: §2, fact:fact#F1, fact:fact#F3, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 对照: §2.0, §2.1, §2.8, outline-ch12:§2.1
- §2.1 OK — 对照: §2.1, fact:fact#F1, outline-ch12:§2.1
- §2.2 OK — 对照: §2.2, fact:fact#F4, outline-ch12:§2.2
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照: §2.2A 两段式布局：unpaged 段与高半段, §2.1, outline-ch12:§2.2
- §2.3 OK — 对照: §2.3, §2.7, fact:fact#F2, outline-ch12:§2.4
- §2.4 OK — 对照: §2.4, fact:fact#F3, outline-ch12:§2.3
- §2.5 OK — 对照: §2.5, §2.1, §2.4, outline-ch12:§2.3
- §2.7 OK — 对照: §2.7, §2.3, outline-ch12:§2.7
- §2.8 OK — 对照: §2.8, §1.2, outline-ch12:§2.8

## Probes
- 缺数字: §2.2A — ARM32 只给了 `_kern_phys_base = 0x80200000`，同组 `_kern_vir_base`/`_kern_offset` 的数值未就地列出。
- 回读: §2.7 — §2.6 缺号理由只在 §2.0；其余各节可经 §1.1、§1.2、§2.0 的路由与表内锚点在少量跳转内查到答案。

SUBAGENT WORK END
