<!-- wf5 {"body_sha": "3542de18ab2602dc5e1355b099ae6ec5c9f6fdea0bc5689a0bfe9f0d272d33af", "commit": "43829b60159c1dbaa01b1be5b34abd97baa3b62b", "dispatch": "ses_wf502highebodych120referea22d6c2738ff", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r20-cf4c045e/artifact/body-ch12-4fce422e.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r20-cf4c045e/reference.prompt.md": 1.0}, "role": "reference", "round": "r20", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.1 — 第 123 行把「`AT(ADDR(sec) - _kern_offset)` 与 `AT(_kern_phys_base)`」重复粘贴了一次，成了「这 X 与 Y 只在…」的残句。 — 删掉重复的前半段，只保留一次。 — 依据: outline-ch12:§2.1

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, outline-ch12:§1.0
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.0, fact:fact#F3
- §1.3 OK — outline-ch12:§1.0, fact:pre
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）, fact:pre
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.2
- §2.3 OK — outline-ch12:§2.3, outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F1
- §2.7 OK — outline-ch12:§2.7
- §2.8 OK — outline-ch12:§2.8

## Probes
- 缺数字: §2.5:k_initial_stktop 只给到 0xF04xxxxx 一段，没有具体数值；读者对账时要自己跑 nm，速查表里没有可对照的数字。
- 回读: §2.5 的「假设栈定义落在 .unpaged_bss」段用 bootstrap_start/len 指代低半区间；这层对应在 §2.2A/§2.4 才建立，单独翻到 §2.5 的读者要回读一次。

SUBAGENT WORK END
