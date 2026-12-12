<!-- wf5 {"body_sha": "2c25ef14c84b74b3aea1fe33a35e7680a05866ea54d23d07832c11e4a63f8626", "commit": "863d675309f6ac903c4bdd462f5ba2cc94a40d00", "dispatch": "ses_wf501bootbodych112instru5ea6ec0a7abe", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r12-8946a14c/artifact/body-ch12-db703bfd.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r12-8946a14c/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r12", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §1.1 — 第一个对象写成类型 `kinfo_t`，但 `pre_init` 构建、`kmain` 复制的是对象 `kinfo`，类型不承载窗口 — 首句改为“第一个对象是暂存 `kinfo`（类型 `kinfo_t`）” — 依据: §1.1, outline-ch12:§1.1
- [P2] §1.4 — 自检表对 `kinfo_t` 问“谁产生、谁消费”，类型没有产生者/消费者，答案实际说的是暂存 `kinfo` — 行标签改为“暂存 `kinfo`（`kinfo_t`）” — 依据: §1.4, outline-ch12:§1.4
- [P3] §1.1 — 两个链接的可见文本是“`.usermapped` 全局 `kinfo`”与“`.usermapped` 全局 `kmess`”，带空格和节名，不符合“可见文本只写符号名” — 改为 `[kinfo](…:kinfo)`、`[kmessages](…:kmessages)`，把 `.usermapped` 全局写在链接外 — 依据: §1.1
- [P3] §1.3 — “示意”段直接拿 `set_machine_id`/`setup_mbi` 等 earm 函数描述 riscv64 路径，读者可能以为 riscv64 复用这些函数 — 加一句“以 earm 的调用层次为例”，或把函数名改成层次描述 — 依据: §1.3, outline-ch12:§1.3
- [P3] §2 — 章首“下列各节 C 围栏均标注 `代码引用` 与符号路径，便于逐条对账”是写作策略/工具术语，不是读者要的知识 — 删除该句，或改为“每段代码都标出符号路径，读者可对照源码” — 依据: §2. C 源码分析
- [P3] §2.0 — “而是**层次**”与“复制层次错一步”用“层次”指两次复制的先后，读者难以对上具体是哪一步 — 改为“而是复制链上的哪一步”，后句改“复制链错一步” — 依据: §2.0, outline-ch12:§2.0
- [P3] §2.2 — “「发送侧」只指本篇设计章的 Rust 发送侧”是循环定义，§1.3 的“术语定义见 §2.2”落空 — 改为“发送侧指 Ch3 设计章里 Rust 重写中产生并交出引导数据的一侧” — 依据: §2.2, outline-ch12:§2.2

## Verdicts
- §1 OK — 依据: §1. 概述, outline-ch12:§本质 / 大纲原则
- §1.0 OK — 依据: §1.0, outline-ch12:§1.0
- §1.1 OPEN — 依据: §1.1, outline-ch12:§1.1
- §1.2 OK — 依据: §1.2, outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — 依据: §1.3, outline-ch12:§1.3, fact:fact#F1
- §1.4 OPEN — 依据: §1.4, outline-ch12:§1.4
- §2 OK — 依据: §2. C 源码分析, outline-ch12:§Ch2 大纲（C 实现）
- §2.0 OK — 依据: §2.0, outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — 依据: §2.1, outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — 依据: §2.2, outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — 依据: §2.3, outline-ch12:§2.3, fact:fact#F2

## Probes
- 未落地前置: §1.3 的“发送侧”“取件抽象”只指到 Ch3 §3.6/§3.5，本章没有落地定义，读者只能靠括号里的“产生引导数据的部分”和“取件方式”理解。
- 新概念依赖图: 接收对象（§1.1）→ 四条不变量（§1.2）→ 构造路径（§1.3）→ 自检（§1.4）→ 两次复制（§2.0）→ I4/I2/I3（§2.1）→ 字段映射（§2.2）→ 代码清单（§2.3）；无逆序依赖。
- 工作记忆负荷: §1.2、§1.3、§1.4 连续三张表，§1.4 十一行；负荷偏高但由大纲要求，建议保持现有分层并在全书“第一次读”页导引。
- 节序建议: 保持 §1.0→§1.1→§1.2→§1.3→§1.4→§2.0→§2.1→§2.2→§2.3；§2.1 的 I4→I2→I3 已用代码序解释，不必改回定义序。
- 构件核对: 大纲声明失败对照“无”，正文没有“失败对照”标题；§1.2 的“破坏形态”列是 I1–I4 判据的必需项，不算该构件；两处小结齐全，§1.3 有“实现各异”“语义同一”两句。
- 回读: §1.3 首段一句里套了 riscv64、发送侧、Ch3 §3.6、Ch3/Ch4 四个指路，第一遍读断句困难；不构成读不下去，记录供 editor 参考。

SUBAGENT WORK END
