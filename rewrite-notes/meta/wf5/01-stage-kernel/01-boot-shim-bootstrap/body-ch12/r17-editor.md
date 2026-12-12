<!-- wf5 {"body_sha": "86ddd024964347e6edeaf0400b71f2d7ea456df0393c736f497efe93b49b1430", "commit": "ea85850b333b18acf1a4902f72f2a223c04fec6b", "dispatch": "ses_wf501bootbodych117editorf5a582571ee6", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r17-61d62735/artifact/body-ch12-45c1a05e.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r17-61d62735/editor.prompt.md": 1.0}, "role": "editor", "round": "r17", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §1.1 — 「为什么暂存 `kmessages` 不能当最终全局」的回答只是「因为它也要先复制进 `.usermapped` 全局 `kmessages`」，复述了“要复制”，没有给出原因，读者读到此处仍得不到“为什么”（完整判据在 §1.2）。 — 补一句：后续诊断输出只认 `.usermapped` 全局 `kmessages`，暂存缓冲里是 `pre_init` 阶段已写下的消息，不复制就会丢失。 — 依据: outline-ch12:§本质 / 大纲原则, outline-ch12:§1.1, fact:fact#F1
- [P2] §2.2 — 字段表与结论覆盖了「构造侧记账写入暂存 `kinfo` 后由 I1 整体复制」，但没有点明大纲要求的失败形态：`memmap`/记账字段写错时，错误值也会随 I1 原样复制，接收侧拿到结构完整但语义错误的内存视图。 — 在 §2.2 结论后补一句：反过来，构造侧把 `memmap`/记账字段写错，错误值也会随 I1 原样复制，接收侧据此得到结构完整但语义错误的内存视图。 — 依据: outline-ch12:§本质 / 大纲原则, outline-ch12:§2.2, fact:fact#F5
- [P3] §1.3 — 末句「本节只对照 C 侧两条真实路径，riscv64 行仅作契约示意；这三条只作对照」前半说只对照两条，后半说三条只作对照，读者需要回读才能确定范围。 — 改为「本节只把 x86-32、earm 两条真实路径当作对照；riscv64 行仅作契约示意；三条都不代表构造侧路径的全集（完整身份与数量见 Ch3 §3.6）」。 — 依据: outline-ch12:§1.3
- [P3] §2.1 — 「这条调用链由两段关键代码和上面那行调用组成」是在描述排版/取材，不是机制，读者要先略过它才进入 NULL 穿透。 — 改为「这条调用链的关键是键缺失时的 NULL 穿透，逐段看：」。 — 依据: outline-ch12:§2.1, fact:fact#F2
- [P3] §2.2 — 字段表前再次交代「构造侧/发送侧」的所指，与 §1.2 的定义重复，打断从「接收侧形状」到字段表的过渡。 — 删去这两句，或压成「术语沿用 §1.2」。 — 依据: outline-ch12:§1.2, outline-ch12:§2.2

## Verdicts
- §1 OK — 依据: outline-ch12:§本质 / 大纲原则, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — 依据: outline-ch12:§1.0
- §1.1 OPEN — 依据: outline-ch12:§本质 / 大纲原则, outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — 依据: outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — 依据: outline-ch12:§1.3
- §1.4 OK — 依据: outline-ch12:§1.4
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 实现）
- §2.0 OK — 依据: outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — 依据: outline-ch12:§2.1, fact:fact#F2
- §2.2 OPEN — 依据: outline-ch12:§本质 / 大纲原则, outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — 依据: outline-ch12:§2.3

## Probes
- 可删句: §1.4「如果某一行答不出来，回到对应小节。」— 表前的自检指令已说明如何核对，这一句功能重叠，可删。
- 未读懂处: §1.1 的 `kmessages`「为什么暂存不能当最终全局」答案只重复“要复制”，没有给出原因（已记为 P2 finding）。
- 回读: §1.3 末句「只对照两条真实路径……这三条只作对照」需要回读才能确定范围（已记为 P3 finding）。
- 结构判定: Ch1 三对象/四不变量/多路径建模完整；Ch2 复制、板号、形状、顺序、字段映射齐全；两处小结均在。
- 超载段落: §1.0 第 2 段名词密集，但作为全章路线图可接受。
- 读者操作指令: §1.4 的自检指令符合章末掌握物，不构成问题。

SUBAGENT WORK END
