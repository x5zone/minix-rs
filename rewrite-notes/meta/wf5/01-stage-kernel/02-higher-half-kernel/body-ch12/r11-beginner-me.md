<!-- wf5 {"body_sha": "36c1e17da8a683c90d4d73f87b6033e7cfdc903322b7461d152c2bba1268997c", "commit": "893a9edfe354b6ee8d2d767fe78edbf13aac7b57", "dispatch": "ses_wf502highebodych111beginn77a2236754e2", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r11-e2c8d00b/artifact/body-ch12-c96e249f.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r11-e2c8d00b/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r11", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P0] §2.3 — ARM 对照称 `earm/mpx.S` 在 `.bss` 段定义 `k_initial_stack` 后切回 `.data`，但源码是 `.data`/`.bss`/`.data` 切换之后才定义 `k_initial_stack`（即它在 `.data`），本文 §2.5、§2.6 也写作 `.data`。 — 把「在 `.bss` 段定义 `k_initial_stack` 后切回 `.data`」改为「`k_initial_stack` 定义在 `.data` 段（其前有 `.data`/`.bss`/`.data` 切换）」。 — 依据: outline-ch12:§2.4, outline-ch12:§2.7
- [P3] §2.2A — 改名规则段把「`kmain` 的定义由 `kernel/proto.h` 的宏改名」写了两遍。 — 删掉后一句（保留带 `main.c` 上下文的前一句）。
- [P3] §2.3 — 「直接症状是停机而非页错误」紧接着又写「直接症状是停机，不是页错误」。 — 删掉后一句。

## Verdicts
- §1 OK — outline-ch12:§本质 / 大纲原则, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1
- §1.2 OK — outline-ch12:§1.0, outline-ch12:§1.1
- §1.3 OK — outline-ch12:§Ch1 大纲（理论）
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.2
- §2.3 OPEN — 依据: outline-ch12:§2.4, outline-ch12:§2.7
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F3
- §2.6 OK — outline-ch12:§2.8, fact:fact#F1

## Probes
- 未读懂处: §2.5 第一段括号里 `_kern_unpaged_start..end` 与 `__k_unpaged__kern_unpaged_start/end` 的前缀关系绕，第一次读时分不清哪个是 C 侧名字、哪个是链接脚本名字。
- 可删句: §2.2A 改名规则段末尾重复的「`kmain` 的定义由 `kernel/proto.h` 的宏改名……」。
- 回读: §2.2 的「`p_vaddr − p_paddr = 0xF0000000`」只对高半段成立，低半 unpaged 段是 0（§2.1 已说明），句中未加限定。
- 结构判定: Ch1 先四时刻、再 J1–J4、再范围与小结；Ch2 按链接、装载、入口、运行期映射展开，主线连贯。

SUBAGENT WORK END
