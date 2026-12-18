<!-- wf5 {"body_sha": "43b6354f41d46987ebaa7fd571b497efbfc02499754e8e4ea2b5144c8aba4c18", "commit": "94a25d642477a560f5cb351490d9ac46e5d3da47", "dispatch": "ses_wf502highebodych110beginnd706c5552fe0", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r10-94c6c984/artifact/body-ch12-37bf0eb3.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r10-94c6c984/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r10", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §1.2 — J3 首次出现「装根」，读者还不知道「根」指页目录基址；首次出现处补「装根（把页目录基址写进 CR3）」，与 §2.5 的「切根/页根」用法衔接。
- [P3] §2.2 — 第 3 步只说掩码后的值等于 `p_paddr`，没说为什么；补一句「`p_vaddr − p_paddr = 0xF0000000`，其低 27 位全为 0」。
- [P3] §2.3 — 「其一」段末「延迟页错误的后果不可达」费解；改成「内核停在兜底循环，连页错误都不会发生」这类直说后果的句子。
- [P3] §2.5 — 这里写 `_kern_unpaged_start..end`，§2.1 节选里却是 `__k_unpaged__kern_unpaged_start/end`；补一句「前者是 C 侧名字，经 objcopy 加前缀后即后者」。

## Verdicts
- §1 OK — 依据: outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — 依据: outline-ch12:§1.0
- §1.1 OK — 依据: outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — 依据: outline-ch12:§1.0、outline-ch12:§1.1
- §1.3 OK — 依据: outline-ch12:§1.0
- §1.4 OK — 依据: outline-ch12:§1.2
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 依据: outline-ch12:§2.1、fact:fact#F1
- §2.2 OK — 依据: outline-ch12:§2.2、fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 依据: outline-ch12:§2.1、fact:fact#F1
- §2.3 OK — 依据: outline-ch12:§2.4、fact:fact#F2、fact:fact#F3
- §2.4 OK — 依据: outline-ch12:§2.3、fact:fact#F3
- §2.5 OK — 依据: outline-ch12:§2.3、fact:fact#F3
- §2.6 OK — 依据: outline-ch12:§2.7、outline-ch12:§2.8

## Probes
- 未读懂处: §2.3「其一」段末「延迟页错误的后果不可达」一语含义不明（已另记 P3）。
- 外部知识缺口: §2.6 三架构对照只出现 x86-32 与 ARM32；riscv64 在正文缺席，读者不知道它在四时刻里的示意位置。
- 可删句: §2.1 讲 LMA 重叠的末段里，NOBITS 与「独立成段」括注对初学读者负担偏重，可移入脚注。
- 回读: §2.5 的 mpx.S 落点表要对照 §2.2A 的改名规则回读一次，才能把两套名字对上。
- 结构判定: 章首段与小结齐备；Ch1 无代码块、Ch2 的 C 节选都带来源注释，符合按章结构判据。

SUBAGENT WORK END
