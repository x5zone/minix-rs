<!-- wf5 {"body_sha": "e6cc0eea990c6dcd2af384cba0e55f7c2c2702a7dd670dec452844308a85bbac", "commit": "bebf4849fdd63993d3aefca2394429a0442c7ae0", "dispatch": "ses_wf502highebodych103beginna3bc07dbdf40", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r03-c55163c7/artifact/body-ch12-9e67c743.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r03-c55163c7/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r03", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §1.2 — J1 的「unpaged 组」与 J2 的「页尺寸策略找不到可用档位」在 Ch1 没有建立语境，初学者不知道它们指什么。 — J1 补「（unpaged 指分页开启前必须可执行的段组，分组见 §2.1）」；J2 把「页尺寸策略找不到可用档位」换成可核对的具体后果，并给「大页」注明「4MB，见 §2.4」。 — 依据: outline-ch12:§1.0
- [P2] §2.2A 两段式布局：unpaged 段与高半段 — 「把 `pg_utils.o` 从改名名单里去掉会怎样」整段一写到底、三层括注，正向失败、反向不等价与 `pre_init.o` 特例混在一起，初学者跟不住主线。 — 拆成三段：正向（链接期未定义符号）、反向（引用与定义同时改名时不等价）、`pre_init.o` 为何不能做同型替换。 — 依据: outline-ch12:§2.3
- [P3] §1.1 — 表格用了 `memsz` 与「设备窗口」两个术语，Ch1 读者没有定义可查。 — 首次出现处各补半句：「memsz 是段在内存中的长度（含 .bss）」；「设备窗口是设备寄存器所在的地址区间」。
- [P3] §2.4 — 「它们由 1.2 那两条讲过」指代不明，读者无法确定该回看哪两条不变量。 — 改为点名具体条目（如「§1.2 的 J3」），不要只写「1.2 那两条」。

## Verdicts
- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）、outline-ch12:§构件声明、fact:pre
- §1.1 OK — 对照 outline-ch12:§1.1
- §1.2 OPEN — 依据: outline-ch12:§1.0
- §1.3 OK — 对照 outline-ch12:§1.0
- §1.4 OK — 对照 outline-ch12:§1.2
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、fact:fact#F1
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F1
- §2.2A 两段式布局：unpaged 段与高半段 OPEN — 依据: outline-ch12:§2.3
- §2.4 OK — 对照 outline-ch12:§2.3、fact:fact#F3
- §2.5 OK — 对照 outline-ch12:§2.3、fact:fact#F3
- §2.6 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、outline-ch12:§2.7
- §2.7 OK — 对照 outline-ch12:§2.8
- §1.0 RESOLVED — F-77e4a8d33083 — "阅读前只需两样基础：ELF 程序头给出可加载段清单"
- §2.3 RESOLVED — F-b041ce726323 — "`call kmain` 的相对位移要加上运行时的 PC 才成为目标地址"
- §2.2 RESOLVED — F-c2f201b28ad9 — "`marks` 是装载器记录各区起止地址的数组"

## Probes
- 未读懂处: §2.4「它们由 1.2 那两条讲过」——不确定该回看 J1–J4 里的哪两条。
- 回读: §2.2A 的 pg_utils 段读了三次才分出正向、反向与 pre_init.o 特例三条线。
- 结构判定: Ch1 的四时刻与 J1–J4 骨架清楚；Ch2 各节都有解码清单，只有上述两处段落密度过高。

SUBAGENT WORK END
