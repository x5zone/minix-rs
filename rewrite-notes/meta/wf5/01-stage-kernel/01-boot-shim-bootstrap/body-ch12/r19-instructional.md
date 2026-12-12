<!-- wf5 {"body_sha": "34f4b7dc763ab1e157df2edb4bb9e20da542eb55cfe88adbc1721a09c691a656", "commit": "03fe3d35af6f30d3663f664fa4693e02eb7b66af", "dispatch": "ses_wf501bootbodych119instrub5a11ca17adc", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r19-f34c768a/artifact/body-ch12-20de77e6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r19-f34c768a/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r19", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §1.3 — 正文在 §1.2 把「构造侧」限定为产生引导数据的 C 路径，§1.3 却说「构造侧路径的全集（路径分类、完整身份与数量均见 Ch3 §3.6）」；Ch3 §3.6 是 Rust 发送侧与两条直核辅助面的路径分类，读者会以为 Ch3 在分类 C 路径。 — 把「构造侧路径的全集（路径分类、完整身份与数量均见 Ch3 §3.6）」改成「全书的构造路径全集（含 Rust 发送侧/辅助面），见 Ch3 §3.6」；§1.2 的 C 侧定义可保留。 — 依据: outline-ch12:§1.3, outline-ch12:§1.2
- [P2] §1.4 — 同一术语混用：§1.4 说「构造侧路径的完整身份与数量归 Ch3」，而 §1.2 的「构造侧」是 C 路径；Ch3 §3.6 是 Rust 发送侧/辅助面的路径分类。 — 把「构造侧路径的完整身份与数量归 Ch3」改成「全书的构造路径全集（含 Rust 发送侧/辅助面）的完整身份与数量归 Ch3」。 — 依据: outline-ch12:§1.4, outline-ch12:§1.2
- [P3] §1.2 — I1 的「kmain 入口先把 local_cbi 复制…」与 §2.0 的「入口先完成 BSS 自检，随后直接复制」对不上，读者会问第一步到底是哪一个；§1.4 的 I1 答案同句一并改。 — 改成「BSS 自检之后、使用引导数据之前先复制…」。 — 依据: outline-ch12:§1.2
- [P3] §2.0 — 「不再持有 local_cbi」不准确，local_cbi 仍是 kmain 的形参，只是后续不再使用。 — 改成「不再使用 local_cbi」。 — 依据: fact:fact#F1
- [P3] §1.1 — 「由启动汇编交给 kmain」没有锚点；fact#F1 给出 head.S 的 multiboot_init。 — 在「启动汇编」处补 [multiboot_init](minix3/minix/kernel/arch/i386/head.S:multiboot_init)。 — 依据: fact:fact#F1

未落地前置: §1.1 的 `.usermapped` 节——正文把 `.usermapped` 全局当作最终副本的落点，但节布局与链接归属 02 篇；本章只给「归 02 篇」的边界，读者无法在本章核对它为何能作为最终全局。

## Verdicts
- §1 OK — 依据: outline-ch12:§1.0, outline-ch12:§1.1
- §1.0 OK — 依据: outline-ch12:§1.0, fact:fact#F2
- §1.1 OK — 依据: outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — 依据: outline-ch12:§1.2, fact:fact#F1
- §1.3 OPEN — 依据: outline-ch12:§1.3, outline-ch12:§1.2
- §1.4 OPEN — 依据: outline-ch12:§1.4, outline-ch12:§1.3
- §2 OK — 依据: outline-ch12:§2.0, outline-ch12:§2.1
- §2.0 OK — 依据: outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — 依据: outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — 依据: outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — 依据: outline-ch12:§2.3, fact:fact#F2

## Probes
- 结构判定: 章序 §1.0→§1.4→§2.0→§2.3 合理；Ch2 的 I4→I2→I3 与 kmain 代码顺序一致，无需调整。
- 未读懂处: 无；§1.2 的 I1–I4 定义序与 §2.1 的 I4→I2→I3 代码序已在 §2.1 开头交代。
- 回读: §1.2 I1「入口先」与 §2.0「BSS 自检之后」对读，建议统一措辞（见 [P3] §1.2）。
- 锚点: §1.4 自检表 4 个候选符号 0 锚点，anchor-zero 给 WARN；大纲 §1.4 声明无代码锚点，属预期；其余 12 节 29 候选 19 锚点 0 失败。
- 可删句: 无明显可删句；§2.2 对 kernel_allocated_bytes 的解释与节选互补，不建议删。

SUBAGENT WORK END
