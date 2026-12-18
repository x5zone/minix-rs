<!-- wf5 {"body_sha": "7f2b0d6e1af8355324c224bf656ddf15dbb27b79fbecbc26b294ea476b2d0646", "commit": "78e462fd6121c1c8c78c7639bde6645338479e4e", "dispatch": "ses_wf502highebodych102naviga5cc7f88b1ce9", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r02-0f7bfef9/artifact/body-ch12-8b13cf57.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r02-0f7bfef9/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r02", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.3 — 「逐行解码」把两条旁注编成第 3、4 条，四行汇编成了 1、2、5、6，后文「第 4 条」实际指 `call`，按编号读会落到「回溯边界」上。 — 把两条旁注移到列表之后（或作为第 2 条的缩进子注），列表只保留四行汇编 1–4。 — 依据: outline-ch12:§2.4、fact:fact#F2
- [P2] §2.0 — 导读写「按链接、装载、运行期映射、入口」的顺序，实际小节是链接 §2.1 → 装载 §2.2/§2.2A → 入口 §2.3 → 运行期映射 §2.4/§2.5，§2.6 的表也按「映射、进入」排，按导读跳读会先跳到错的小节。 — 把导读改成实际节序，或在 §2.0 明说「概念按四时刻、小节按 §2.1→§2.3→§2.4 展开」。 — 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- [P3] §1.1 — 判据列声称引用 §1.2 的 J1–J4 却不带编号，`PT_LOAD` 也首次出现而未定义，读者无法把表行与不变量对上。 — 在判据单元格补 J 编号，并把 `PT_LOAD` 写成「可加载段（`PT_LOAD`）」。 — 依据: outline-ch12:§1.1、outline-ch12:§1.0
- [P3] §1.0 — 导读只有一句、与 §1 概述几乎同义，没有给出 §1.1–§1.4 的路线或前置概念，名为「本章导读」却不导航。 — 把它写成 §1.1–§1.4 的节序地图（四时刻 → J1–J4 → 范围 → 小结），不要重复 §1 概述。 — 依据: outline-ch12:§1.0
- [P3] §2.1 — 末尾的 `pg_mapkernel` 节选与 961 的除法/复算在 §2.4 完整重讲一遍，同一结论出现两次。 — 删掉 §2.1 末尾的节选与复算，把复算命令并到 §2.4 一处。 — 依据: outline-ch12:§2.1、outline-ch12:§2.3

## Verdicts
- §1 OK — 对照 §1、outline-ch12:§本质 / 大纲原则
- §1.0 OK — 对照 outline-ch12:§1.0
- §1.1 OK — 对照 outline-ch12:§1.1
- §1.2 OK — 对照 outline-ch12:§1.0、§1.2
- §1.4 OK — 对照 outline-ch12:§1.2
- §2.0 OPEN — 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F1
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 outline-ch12:§2.1、outline-ch12:§2.3
- §2.3 OPEN — 依据: outline-ch12:§2.4、fact:fact#F2
- §2.4 OK — 对照 outline-ch12:§2.3、fact:fact#F3
- §2.5 OK — 对照 outline-ch12:§2.3、fact:fact#F1
- §2.6 OK — 对照 outline-ch12:§2.8
- §2.7 OK — 对照 outline-ch12:§2.8
- §1.3 RESOLVED — F-b34782ddfc58 — "区分方法已经在上文给出：符号值在分页开启前就确定，可访问性在分页开启后才成立。"
- §2 RESOLVED — F-f84398cbae26 — "装载器按程序头摆放段体"

## Probes
- 跳读点: §2.4.1 的位表——只抓控制流的读者可跳过，常量在 §2.4 解码处已就地解释。
- 回读点: §2.5 的三行证据表与「假设栈定义落在 .unpaged_bss」推演——先读 §2.3 对 `k_initial_stktop` 的引用再回读更顺。

SUBAGENT WORK END
