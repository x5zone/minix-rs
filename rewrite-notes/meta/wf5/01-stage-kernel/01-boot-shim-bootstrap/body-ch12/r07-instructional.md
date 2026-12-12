<!-- wf5 {"body_sha": "8b367aedea4c5041a9384d5fa3ea30f9c0e2c67e42288219cc3d30e156f5d7b7", "commit": "c23984941c9bc3790f0a5bc20aa3f94b215258dd", "dispatch": "ses_wf501bootbodych107instruc44a360b1cff", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r07-0b8d829a/artifact/body-ch12-23d41c7a.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r07-0b8d829a/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r07", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §1.1 — 开篇说引导侧交付三对象，但 `kmessages`、`image[]` 均为内核自带，与第三个对象的说明矛盾 — 改为「内核在交接时要分别对待的不只是一个地址，而是三个接收对象」 — 依据: outline-ch12:§1.1, fact:fact#F1
- [P3] §1.1 — §1 概述用了「boot 进程镜像表」，本节未把该名与 `boot_procs` 对应，读者到 I2 才再遇 — 在本节首次提 `boot_procs` 时补「（即 boot 进程镜像表）」 — 依据: outline-ch12:§1.1, fact:fact#F1

## Verdicts
- §1 OK — 依据: outline-ch12:§构件声明, outline-ch12:§本质 / 大纲原则, fact:fact#F1
- §1.0 OK — 依据: outline-ch12:§1.0, fact:fact#F1
- §1.2 OK — 依据: outline-ch12:§1.2, fact:fact#F2
- §2 OK — 依据: outline-ch12:§构件声明, outline-ch12:§Ch2 大纲（C 实现）, fact:fact#F1
- §2.0 OK — 依据: outline-ch12:§2.0, fact:fact#F1
- §2.2 OK — 依据: outline-ch12:§2.2, fact:fact#F5, fact:fact#F1
- §2.3 OK — 依据: outline-ch12:§2.3, fact:fact#F1
- §2.1 RESOLVED — F-033be6d351fc — "按 `kmain` 代码出现顺序（I4→I2→I3）展开，与 §1.2 的定义序不同"
- §1.1 RESOLVED — F-4c6f0c17e5ab — "为什么内核自带表不是 loader 载荷？"
- §1.1 OPEN — 依据: outline-ch12:§1.1, fact:fact#F1
- §1.3 RESOLVED — F-6eaa1ba8f872 — "先由 `set_machine_id` 解析板名，再由 `get_parameters` 经 `mb_set_param` 设 `board` 键"
- §1.4 RESOLVED — F-95149b157cb8 — "缺项：<缺失的接收对象/不变量/路径行名；无则写“无”>"

## Probes
- 结构判定: §1.0→§1.1→§1.2→§1.3→§1.4 按问题→对象→判据→对照→掌握物推进，§2 按接收点→三步→字段→清单推进，未发现依赖倒置。
- 概念负荷: 三个接收对象、四条不变量、两条真实路径加一条示意路径由 §1.4 与 §2.3 两张表回收，读者不必同时记住全部细节。
- 三架构: §1.3 的「实现各异」「语义同一」两句都在，三架构对照段点明了共同语义。
- 构件声明: 大纲声明 Ch1/Ch2 小结需要、失败对照无；正文两处小结小节都在，未出现「失败对照」标题。
- 可删句: §1.2 每条不变量后的散文与表内「判据/破坏形态」有重复，但散文承担解释，不建议删。
- 未落地前置: §1.1 的「文件作用域」按 C 的 file scope 使用，本章未给定义，默认读者已具备 C 作用域知识。

SUBAGENT WORK END
