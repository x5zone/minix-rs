<!-- wf5 {"body_sha": "475f999ef56cd0152eb5dc608b3ab30cbf64a687385299e53d7c9139c247bc54", "commit": "a0e1fd30e850033ae10da9f1242b319bf84e273c", "dispatch": "ses_wf502highebodych109refere1b9ff734dd86", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r09-0202b5d2/artifact/body-ch12-4e7d263f.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r09-0202b5d2/reference.prompt.md": 1.0}, "role": "reference", "round": "r09", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §1.2 — J1 行的「低侧组与高侧组」依赖 §2.1 才展开的分组边界（`. += _kern_offset` 之前/之后），随机打开的读者没有指路。 — J1 行末补「（分组依据见 §2.1）」。 — 依据: §1.1, outline-ch12:§1.0
- [P3] §2.4 — 五步表（以及 §2.2A/§2.3/§2.5）共 12 处源码链写成 `[符号](路径:符号)`，链接目标带 `:符号`，不是正典 `[符号](路径)`；anchor-resolve 认这种旧形态，但链接目标不是真实文件路径。 — 统一去掉链接目标末尾的 `:符号`。 — 依据: §2.1, §2.2
- [P3] §2.5 — 「名字上带 `__k_unpaged_` 字样不是判据」依赖 §2.2A 的 objcopy 改名机制，本节只写「objcopy 加的」，未指回。 — 该句补「（改名机制见 §2.2A）」。 — 依据: §2.2A

## Verdicts
- §1 OK — outline-ch12:§本质 / 大纲原则, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — outline-ch12:§1.0, outline-ch12:§1.1
- §1.1 OK — outline-ch12:§1.1, outline-ch12:§1.2
- §1.2 OK — outline-ch12:§1.0, §1.1
- §1.3 OK — outline-ch12:§1.0, outline-ch12:§Ch1 大纲（理论）
- §1.4 OK — §1.1, §1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — outline-ch12:§2.1, outline-ch12:§2.4
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.2
- §2.3 OK — outline-ch12:§2.4, outline-ch12:§2.7, fact:fact#F2
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F1
- §2.6 OK — outline-ch12:§2.8

## Probes
- 缺数字: §2.3 `call kmain` 的精确位移（正文只给 0xF0000000 量级与 nm 复核法，没有具体值）。
- 缺速查: §2.6 只有 J1–J4 → 小节索引，没有符号 → 小节（如 `_kern_offset`、`k_initial_stktop`、`pagedir`）。
- 回读: §1.2 的 J1 分组要到 §2.1；§2.5 的 `__k_unpaged_` 前缀判据要到 §2.2A。
- 锚点核验: anchor-resolve 报 1 ZERO-DEF（loadfile_elf32，宏展开名）与 2 MULTI-DEF（internalize_phdr、LOADADDR），需限定或豁免登记。
- 结构判定: 15 个位置均有对应标题；大纲的 §2.7/§2.8 在本章没有独立节，内容散在 §2.2A/§2.3/§2.5/§2.6，按合并后的清单判定。

SUBAGENT WORK END
