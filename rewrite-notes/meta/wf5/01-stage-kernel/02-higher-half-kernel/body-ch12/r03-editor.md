<!-- wf5 {"body_sha": "563a5c0ddf3a4b07947621213d0e2964498435d0ace9947512b5996755e9ba1e", "commit": "bebf4849fdd63993d3aefca2394429a0442c7ae0", "dispatch": "ses_wf502highebodych103editor5e9aa23a572f", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r03-c55163c7/artifact/body-ch12-9e67c743.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r03-c55163c7/editor.prompt.md": 1.0}, "role": "editor", "round": "r03", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.2A 两段式布局：unpaged 段与高半段 — `pg_utils.o` 反事实整段约七百字，主线未完就插入 `pre_init.o` 括注反例，须回读。最小修法：括注拆成段末独立一句，主段收在「所以本节只保留…」。依据: outline-ch12:§Ch2 大纲（C 源码分析）
- [P2] §2.5 — 假设段约八百字，把页错误/静默损坏、`add_memmap` 回收与「两重后果」压在一起，还自述「两种后果不要合并成一种」。最小修法：拆成假设、第一重后果、第二重后果与合并结论三段。依据: outline-ch12:§2.3
- [P3] §2.3 — `call` 位移一条解码里完成公式、代入、补码范围与回绕四步，近一屏。最小修法：在「这里只需要量级」后分段。依据: outline-ch12:§2.4
- [P3] §1.2 — 「J3 与 J4 是运行期性质，只能在真机链上观测」与后文从源码静态读出 J3 次序、J4 成对相矛盾。最小修法：改成「其失败只在真机上显形」。依据: outline-ch12:§1.0
- [P3] §2.0 — 说「按 … 的 C 源顺序读源码」，实际入口（§2.3）在运行期建表（§2.4）之前、§2.5 又是数据定义。最小修法：改为「按链接、装载、入口、运行期映射四个时刻」。依据: outline-ch12:§Ch2 大纲（C 源码分析）
- [P3] §2.2A 两段式布局：unpaged 段与高半段 — 「只取 `=` 那一行」与实际不符：后两条 grep 只取 `=` 行，awk 那条从 `=` 行读到清单末尾（首个 `udivdi3.o` 处停）。最小修法：按此改写说明。依据: outline-ch12:§2.2
- [P3] §2.4 — 「第三个函数（本篇逐个解码的三个函数里）…装根（`CR3`）」叠加自我限定与未定义的「装根」，指代要先回头数。最小修法：直接写「三个被解码的函数里，`vm_enable_paging` 是唯一改 `CR0`/`CR4` 的；`CR3` 已由 `pg_load` 装好」。依据: outline-ch12:§2.3
- [P3] §2.4 — `pg_identity` 同一段解码里连续四次把细节指向 §4.3（窗口来源、窗口外未映射、USER 细节、可缓存前提）。最小修法：合并成段末一句「本节不展开的 Rust 侧差异统一见 §4.3」。依据: outline-ch12:§2.3

## Verdicts
- §1 OK — outline-ch12:§1.0, fact:pre
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1, fact:fact#F3
- §1.2 OK — outline-ch12:§1.0, fact:fact#F1
- §1.3 OK — outline-ch12:§1.0, fact:pre
- §1.4 OK — outline-ch12:§1.2, fact:fact#F3
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）, fact:fact#F1
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OPEN — 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- §2.3 OK — outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OPEN — 依据: outline-ch12:§2.3
- §2.6 OK — outline-ch12:§2.7, fact:fact#F3
- §2.7 OK — outline-ch12:§2.8

## Probes
- 可删句: §1.1「判据列引用 §1.2 的 J1–J4（定义见 §1.2）」的括注——表头已写「（定义见 §1.2）」，同句信息重复。
- 结构判定: Ch1 完成四时刻与 J1–J4 的本质建模，Ch2 以必要 C 代码给出链接、装载、入口、映射的落点，章型与该章角色相符。

SUBAGENT WORK END
