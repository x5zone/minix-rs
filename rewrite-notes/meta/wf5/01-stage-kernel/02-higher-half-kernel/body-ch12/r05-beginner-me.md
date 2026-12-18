<!-- wf5 {"body_sha": "0ddae577ecf0f7cede49e6636909ddc8a3147ed419a47d0fbd1d7a2584202941", "commit": "a60fd4796a6c1789a7b19dfa9fc6c19e5c57805d", "dispatch": "ses_wf502highebodych105beginnceac791b243b", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r05-02c2e272/artifact/body-ch12-250c946c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r05-02c2e272/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r05", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §1.1 — 四时刻表「摆放」行的「末段内存大小（memsz）收口」含义不明，读者说不出「收口」指什么。 — 改为「末段的内存大小（memsz）决定镜像末端」。 — 依据: §1.1、fact:fact#F1
- [P3] §2.1 — 「孤儿段」是链接器术语，首次出现未解释。 — 补括注：「孤儿段（脚本未显式安排、由链接器自动生成的输出段）」。 — 依据: §2.1、fact:fact#F1
- [P3] §2.2A 两段式布局：unpaged 段与高半段 — 「清单之后紧跟同名目标规则行」与 Makefile 实际次序不符：udivdi3.o 的规则在清单后十余行。 — 改为「清单行本身已含 udivdi3.o，awk 在那里退出，不会读到后面的同名规则」。 — 依据: §2.2、fact:fact#F1
- [P3] §2.4 — 括号里的 SMEP/SMAP 首次出现未展开，初学者不知道「这两位」是什么。 — 改为「前提是 CPU 的 SMEP/SMAP 未开启（SMEP 禁止内核执行用户页，SMAP 禁止内核访问用户页）」。 — 依据: §2.4、fact:fact#F3
- [P3] §2.6 — 小结表「把 enable 提前」里的 enable 不是符号，读者要猜它指开分页。 — 改为「把 vm_enable_paging 提前」。 — 依据: §2.6、fact:fact#F3

## Verdicts
- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）、fact:pre
- §1.0 OK — 对照 outline-ch12:§1.0、fact:pre
- §1.1 OK — 对照 outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — 对照 outline-ch12:§1.2、fact:fact#F1
- §1.3 OK — 对照 outline-ch12:§Ch1 大纲（理论）、fact:pre
- §1.4 OK — 对照 outline-ch12:§1.2、fact:pre
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、fact:pre
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、fact:pre
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F1
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 §2.2、fact:fact#F1
- §2.3 OK — 对照 outline-ch12:§2.4、fact:fact#F2
- §2.4 OK — 对照 outline-ch12:§2.3、fact:fact#F3
- §2.5 OK — 对照 outline-ch12:§2.3、fact:fact#F3
- §2.6 OK — 对照 outline-ch12:§2.8、fact:fact#F1

## Probes
- 未读懂处: §2.5 第 522 行「两处说的不是同一个位置」没有给出文件头注释原文，读者无法自行核对两处差在哪。
- 未读懂处: §2.3 第 246–248 行的位移推导需要回读两遍；可记住的结论只有位移在 0xF0000000 附近、32 位回绕后仍落在高半。
- 回读: §2.4 第 374 行的掩码取整推演（0x2001000 抹到 0x2000000）回读一次后成立。
- 结构判定: §1.1 先给四时刻模型、§1.2 再给 J1–J4，顺序合理，没有理解路径断裂。

SUBAGENT WORK END
