<!-- wf5 {"body_sha": "c48e5fb4445bd772a7eebeaa00ee74082a2680fac025c1a98baa14a004875a76", "commit": "4e5608b8807fb8e387274206fd77ed98d2e46cd3", "dispatch": "ses_wf501bootbodych120instru4b9829605dd9", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r20-e81abc55/artifact/body-ch12-6014654b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r20-e81abc55/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r20", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.3 — 「用来说明契约如何适用到第三个目标」现在接在「落地实现见 Ch4」之后，指代落到 Ch3/Ch4 的引用上，读者会误以为解释示意图的是 Ch4。 — 把该从句移回「给一条**示意**路径」之后，改为「……给一条**示意**路径，用来说明契约如何适用到第三个目标。」 — 依据: outline-ch12:§1.3
- [P3] §1.4 — 小结把「全书的构造路径全集（含 Rust 发送侧/辅助面）的完整身份与数量归 Ch3」嵌进「实现各异（…）、语义同一」的括注，两层括注夹住主句，读起来断裂。 — 把该括注拆成独立分句：「构造路径实现各异（x86-32 与 earm 两条真实，riscv64 示意）、语义同一；全书的构造路径全集（含 Rust 发送侧与辅助面）的完整身份与数量归 Ch3。」 — 依据: outline-ch12:§1.4

## Verdicts
- §1 OK — outline-ch12:§本质 / 大纲原则, outline-ch12:§构件声明
- §1.0 OK — outline-ch12:§1.0, fact:pre
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 RESOLVED — F-1f80c8af72fc — "全书的构造路径全集（含 Rust 发送侧与辅助面）见 Ch3 §3.6"
- §1.4 RESOLVED — F-386942bff141 — "因此 I1–I4 对每条路径同一适用；全书的构造路径全集（含 Rust 发送侧/辅助面）的完整身份与数量归 Ch3。"
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）, fact:fact#F3
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — outline-ch12:§2.3, fact:fact#F3

## Probes
- 未落地前置: §2.1 的 `BKL_LOCK`/`proc_init` 只作下游边界标记，`proc_init` 归 06 篇；读者需先知道「大内核锁」「进程表初始化」，§2.1 只给一句解释。
- 概念依赖: §1.1 三对象 → §1.2 四不变量 → §1.3 三路径 → §1.4 自检表；§2.0 两次复制 → §2.1 I4/I2/I3 → §2.2 字段投影 → §2.3 代码清单，依赖链闭合。
- 工作记忆负荷: Ch1 同时承载三对象、四不变量、三路径与 11 行自检表；§1.2 表后段落是紧凑复述，负荷偏高但仍可读。
- 悬空概念: 「辅助面」在本篇只作为 Ch3 §3.6 的指路出现，未定义；不影响本节两条真实路径的对照。
- 节序建议: 维持现序；§2.1 按 I4→I2→I3 与 `kmain` 代码顺序一致，§2.2/§2.3 承接自然。
- 三架构判定: §1.3 有「实现各异」「语义同一」两段显式点明，符合 L0 与 brief 要求。
- 构件声明: 大纲声明 Ch1/Ch2 小结需要、失败对照不需要；正文无「失败对照」标题，§1.2 的破坏形态列属教学要点要求的概念反例，不算该构件。
- 术语一致性: 「构造侧」按 §1.2 限 C 路径，「发送侧」归 Ch3；§1.3/§1.4 的「全书构造路径全集（含 Rust 发送侧/辅助面）」指路可辨。
- 自检表观察: §1.4 的 I1 行答案以 `local_cbi` 为主干，`kmessages` 第二次复制由同表对象行与 §1.2 补齐，未另开 finding。
- 可删句: 未发现必须删除的句子。

SUBAGENT WORK END
