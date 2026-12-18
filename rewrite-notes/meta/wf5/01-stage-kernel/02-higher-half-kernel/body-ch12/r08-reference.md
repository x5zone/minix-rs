<!-- wf5 {"body_sha": "e0c9cabbe3b1f8baa782d159d3acdcab50f70e36b340aaa91fffc1b0fe59911c", "commit": "5340bb9f1984a10d94be768763955dce8713c727", "dispatch": "ses_wf502highebodych108refere1ad5314c4034", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r08-3d54c0c9/artifact/body-ch12-bd52c5bd.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r08-3d54c0c9/reference.prompt.md": 1.0}, "role": "reference", "round": "r08", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.1 — `p_filesz` 只出现一次且无行内定义。 — 首次出现处补「段在文件中的字节数」括注。 — 依据: §1.1

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, outline-ch12:§本质 / 大纲原则
- §1.0 OK — outline-ch12:§1.0, §1.1
- §1.1 OK — outline-ch12:§1.1, §1.2
- §1.2 OK — outline-ch12:§1.0, outline-ch12:§1.2
- §1.3 OK — outline-ch12:§Ch1 大纲（理论）, §1.3
- §1.4 OK — outline-ch12:§1.2, §1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）, §2.0
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）, §2.1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, fact:fact#F1
- §2.3 OK — outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F3
- §2.6 OK — outline-ch12:§2.8, §1.2

## Probes
- 缺数字: §2.4.1 只速查 VM/CR 位常量；`_kern_offset`（0xF0000000）、`kern_kernlen`、`k_initial_stktop` 等链接符号没有「符号 → 值/来源节」反查表，查值要在 §2.1/§2.2A/§2.4/§2.5 间跳。
- 回读: §2.4 的 `kern_vir_start`/`kern_kernlen` 先出现在 §2.2A 末段，读 §2.4 第 404 行起的解码需回读那里才知它们是链接脚本符号的 C 侧镜像。
- 结构判定: 15 个位置都有可跳转标题；§2.4.1 是唯一独立的位/常量速查表，J1–J4 的 C 落点汇总在 §2.6。

SUBAGENT WORK END
