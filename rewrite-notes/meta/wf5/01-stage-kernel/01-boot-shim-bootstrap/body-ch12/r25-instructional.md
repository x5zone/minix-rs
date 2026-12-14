<!-- wf5 {"body_sha": "d2151d916b00113b52c2cb471d481a0394f62f976b33919e7483eeecacfcaad7", "commit": "fad0bbc024d6fd2c1cd930bf2492b21afe5d710d", "dispatch": "ses_wf501bootbodych125instru7ec4ea113a1f", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r25-a4cca106/artifact/body-ch12-b0373cec.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r25-a4cca106/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r25", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.3 — 「示意（非本仓库代码）」与同节「riscv64 是本书 Rust 侧的真实目标之一」相抵，容易被读成本仓库不支持 riscv64。 — 改为「示意（非本仓库 C 实现）」或「示意（Minix3 C 侧无实现）」。 — 依据: outline-ch12:§1.3
- [P3] §2.2 — `_kern_unpaged_start..end` 用范围缩写，两端符号名无法被锚点工具解析。 — 写成 `_kern_unpaged_start`/`_kern_unpaged_end`。 — 依据: fact:fact#F5
- [P3] §2.3 — 「§1.4 问『接收对象/不变量/路径怎么数』」把路径写成可数结论，而路径身份与数量归 Ch3。 — 改为「接收对象/不变量/对照行齐不齐」。 — 依据: outline-ch12:§2.3

## Verdicts
- §1 OK — outline-ch12:§本质 / 大纲原则, fact:fact#F1
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — outline-ch12:§1.3, fact:fact#F3
- §1.4 OK — outline-ch12:§1.4
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）, fact:fact#F1
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — outline-ch12:§2.3, fact:fact#F2

## Probes
- 未落地前置: §1.2 末段把「进入高半」当作交接前的前置，但高半的定义在 02 篇，本切片只给名称，读者无法在 Ch1–Ch2 内核对。
- 结构判定: 依赖单调（对象 → 不变量 → 路径 → 掌握物 → I1 代码 → I4/I2/I3 代码 → 字段 → 代码清单），没有倒置，也没有引入后不再回收的主线概念。
- 未读懂处: §2.1 的 ARM 边界只给「不进入正常交接」结论，NULL 板名到崩溃的链要回 fact#F2 才能补全。
- 回读: §1.1 第 2 段把 kmessages 的两个同名对象、可用窗口与 I1 放在同一段，需要回读一次才能分清。

SUBAGENT WORK END
