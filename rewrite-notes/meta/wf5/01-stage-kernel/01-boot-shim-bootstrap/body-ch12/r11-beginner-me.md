<!-- wf5 {"body_sha": "c57794b1b7f9e6fcce52739872183e6622c63f3e616d9416b61f9d1176ea27f0", "commit": "d331fd987e256244e7bfac6cbd95b3537c8473e2", "dispatch": "ses_wf501bootbodych111beginna94159bcfa85", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r11-f0077a49/artifact/body-ch12-3dd9e7cd.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r11-f0077a49/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r11", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §1 — 开篇段把「由 `kmain` 覆盖进 `kinfo` 的 `boot_procs` 字段」原样重复两次，首读会误以为存在两个不同的覆盖动作 — 删去重复的第二个分句，只保留一次 — 依据: §1. 概述, outline-ch12:§Ch1 大纲（理论）
- [P3] §2 — §2.0–§2.2 的六个 C 围栏都没有 `代码引用`/`节选` 标注，D-CITE 实际 checked=0，代码节选未被机械对账 — 给每个围栏首行加 `/* 代码引用，minix3/...:symbol */`（或 `节选`）标注 — 依据: §2. C 源码分析, outline-ch12:§Ch2 大纲（C 实现）

## Verdicts
- §1 OPEN — 依据: §1. 概述, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — 依据: outline-ch12:§1.0
- §1.1 OK — 依据: outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — 依据: outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — 依据: outline-ch12:§1.3, fact:fact#F2
- §1.4 OK — 依据: outline-ch12:§1.4
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 实现）
- §2.0 OK — 依据: outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — 依据: outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — 依据: outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — 依据: outline-ch12:§2.3, fact:fact#F2

## Probes
- 未读懂处: §1 开篇段（坐标 §1）——「由 `kmain` 覆盖进 `kinfo` 的 `boot_procs` 字段」连写两遍，首读时以为存在两个不同的覆盖动作；看过 §1.1 后才判定是重复。
- 可删句: §1 开头重复的第二个「由 `kmain` 覆盖进 `kinfo` 的 `boot_procs` 字段」是纯编辑残留，删去不损语义。
- 回读: §1.3 开头括注把「发送侧」的定义与 Ch3 §3.5/§3.6 的出处压在同一句，读完 §2.2 末段后才能确认构造侧与发送侧的分工。
- 结构判定: 章首段→§1.0 三问→§1.1 三件套→§1.2 四不变量→§1.3 三架构→§1.4 自检；§2 转 C 代码，§2.0 复制→§2.1 I4/I2/I3→§2.2 字段表→§2.3 五步清单，主线顺序清楚。
- 外部知识缺口: Multiboot 与 unpaged 未在本章展开，但前者有表格解释、后者有 02 篇指路，不阻断阅读。
- 引文核对: 手工逐行核对了 §2.0/§2.1/§2.2 的代码，均能在源码中找到；机械检查因围栏缺标注而 skipped，已另记 §2 的 P3。

SUBAGENT WORK END
