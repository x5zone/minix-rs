<!-- wf5 {"body_sha": "3de77112a9e91f5e5457f632080b049b0d766b5a03ff92062ed6a1098559b224", "commit": "b8e58ec410f9141e38de1cadb843edb7e127a34e", "dispatch": "ses_wf502highebodych132naviga8165e95d7f6b", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r32-f7aa6c64/artifact/body-ch12-b44995ae.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r32-f7aa6c64/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r32", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §1.0 — 导读一段到底，前置概念与路线混排，页目录解释有语病（“直接指向一个 4MB 大页的表”、代词“它”指代不明），还引入后文不再使用的缩写 PDE，读者难以从导读建立地图 — 拆成“前置概念”“路线”两段或两条，页目录一句改写为“每一项（PDE）要么指向页表、要么直接指向 4MB 大页”，并删去未再使用的 PDE 命名 — 依据: outline-ch12:§1.0
- [P2] §2.2A 两段式布局：unpaged 段与高半段 — 标题后直接进入 2.2A.1，缺节级首段说明“两段式布局”是什么、三个子节如何分工，读者只能从 Makefile 细节反推 — 在标题后补 2–3 句导语：低半 unpaged 段与高半普通段各是什么、同名对象为何可能有两份、下分 2.2A.1 改名规则/2.2A.2 名单与命名/2.2A.3 ARM32 对照 — 依据: outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§2.1
- [P3] §2.0 — 导读只列 ARM32 说明见 §2.2A.3 与 §2.3，漏了 §2.5 的 `earm/mpx.S` 段归属与 §2.8 的架构差异汇总，按导读跳读会错过 — 补上 §2.5/§2.8，或改写为“§2.7 汇总，另见 §2.2A.3、§2.3、§2.5、§2.8” — 依据: outline-ch12:§2.7

## Verdicts
- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）, outline-ch12:§1.0, outline-ch12:§1.1
- §1.0 OPEN — 依据: outline-ch12:§1.0
- §1.1 OK — 对照 outline-ch12:§1.1, outline-ch12:§1.0
- §1.2 OK — 对照 outline-ch12:§1.0, outline-ch12:§1.1
- §1.3 OK — 对照 outline-ch12:§Ch1 大纲（理论）, outline-ch12:§构件声明
- §1.4 OK — 对照 outline-ch12:§1.2, outline-ch12:§Ch1 大纲（理论）
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§2.8
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§2.7
- §2.1 OK — 对照 outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — 对照 outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OPEN — 依据: outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§2.1
- §2.3 OK — 对照 outline-ch12:§2.4, outline-ch12:§2.7, fact:fact#F2
- §2.4 OK — 对照 outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — 对照 outline-ch12:§2.3, fact:fact#F3
- §2.7 OK — 对照 outline-ch12:§2.7, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.8 OK — 对照 outline-ch12:§2.8, outline-ch12:§Ch2 大纲（C 源码分析）

## Probes
- 跳读点: §2.4.1 建表位与常量——位号与取值表可作查表跳过，主线只需 §2.4 正文对 PRESENT/BIGPAGE/USER/WRITE、PWT/PCD 与 CR0/CR4 先后次序的解读。
- 结构判定: 标题、§1.0/§2.0 导读与 §2.8 小结能建立两章地图；§2.0 已交代 §2.3 先于 §2.4 的顺序理由；唯一缺节级首段的是 §2.2A。
- 回读: 从 §2.3 读到“mov 的立即数落点由 §2.5 判定”时需前翻 §2.2A 确认 mpx.o 不进 unpaged 段，§2.5 已用三行证据表回收。

SUBAGENT WORK END
