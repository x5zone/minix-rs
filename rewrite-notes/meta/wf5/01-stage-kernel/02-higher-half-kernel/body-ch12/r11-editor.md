<!-- wf5 {"body_sha": "23d05ff52abcc9a0dc89d98b2d9cf671e8110fefb6554cfb8ea357c0745aa788", "commit": "893a9edfe354b6ee8d2d767fe78edbf13aac7b57", "dispatch": "ses_wf502highebodych111editor68ebd3cadac6", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r11-e2c8d00b/artifact/body-ch12-c96e249f.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r11-e2c8d00b/editor.prompt.md": 1.0}, "role": "editor", "round": "r11", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings

- [P3] §1 — 引号混用：同一篇交替出现 “…” 与 ASCII "…"（如 §1 的 “它们靠什么保持一致” 与 §2.1 的 "分页开启前必须能执行"）。最小修法：统一为中文引号。依据: outline-ch12:§Ch1 大纲（理论）
- [P2] §2.2A — 同一 bullet 里「`kmain` 的定义由 `kernel/proto.h` 的宏改名」写了两遍，第二遍与第一遍的括注几乎逐字重复。最小修法：删去第二句并把该 bullet 拆成两句。依据: outline-ch12:§2.1, fact:fact#F1
- [P0] §2.3 — `earm/mpx.S` 的 `k_initial_stack` 实际定义在 `.data`（之前有 `.data`→`.bss`→`.data` 的切换），原文写成「在 `.bss` 段定义 `k_initial_stack` 后切回 `.data`」，与源码及 §2.5、§2.6 的「earm 在 `.data`」矛盾。最小修法：改为「在 `.data` 段定义」。依据: outline-ch12:§2.7, fact:fact#F3
- [P2] §2.3 — `call` 位移公式把 `kmain` 的 VMA 写成 `0xF0400000 + 低半总长 + 高半段内偏移`，漏了 `.usermapped_glo`/`.usermapped` 两段的跨度（§2.1 自己说它们是两个非空段）。最小修法：补上 usermapped 跨度，或把中间项改称「从 `_kern_vir_base` 到 `kmain` 的高半偏移」。依据: outline-ch12:§2.4, fact:fact#F2
- [P3] §2.3 — 「直接症状是停机而非页错误」紧接着又写「直接症状是停机，不是页错误」，同义重复。最小修法：删去后一句。依据: outline-ch12:§2.4, fact:fact#F3
- [P2] §2.5 — 前缀方向写反：C 源写的是 `_kern_unpaged_start/end`，`objcopy` 加前缀后才是 `__k_unpaged__kern_unpaged_start/end`；原文说「C 侧名字为 `__k_unpaged__…`，经 objcopy 加前缀后即前者」。最小修法：把两侧名字对调。依据: outline-ch12:§2.3, fact:fact#F3

可删句: §2.4 第 3 条 bullet 末句「`vm_enable_paging` 清 `CR0.PG` 与 `CR4.PGE|CR4.PSE`，随后重设…」——它与后文对 `vm_enable_paging` 的逐条解码重复，可删。

## Verdicts

- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）, outline-ch12:§本质 / 大纲原则
- §1.0 OK — 对照 outline-ch12:§1.0
- §1.1 OK — 对照 outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — 对照 outline-ch12:§1.1, outline-ch12:§1.2
- §1.3 OK — 对照 outline-ch12:§1.0, fact:pre
- §1.4 OK — 对照 outline-ch12:§1.2
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照 outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — 对照 outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OPEN — 依据: outline-ch12:§2.1, fact:fact#F1
- §2.3 OPEN — 依据: outline-ch12:§2.4, outline-ch12:§2.7, fact:fact#F2
- §2.4 OK — 对照 outline-ch12:§2.3, fact:fact#F3
- §2.5 OPEN — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.6 OK — 对照 outline-ch12:§2.8

## Probes

- 结构判定: 按 Ch1 理论章与 Ch2 C 源分析章的角色判，两章都讲透了主线（四时刻→J1–J4→C 落点），未命中参考手册化的三条判据。
- 构件核对: 大纲「构件声明」表里 Ch1/Ch2 的小结需要且已落地（§1.4、§2.6），失败对照声明为无且正文没有独立失败对照节。
- 回读: §2.2A 的改名机制与 §2.5 的栈归属各回读一次，才把「输出文件名前缀」与「符号前缀」两套机制分开。
- 超载段落: §2.4 的 `pg_identity` 重排推演一段最长，但结论先写在段首，可以读完。

SUBAGENT WORK END
