<!-- wf5 {"body_sha": "175b93c6726e9434a76f1e62fef0b1420062d1bb767b85c009e27e8e1410e133", "commit": "ea85850b333b18acf1a4902f72f2a223c04fec6b", "dispatch": "ses_wf501bootbodych117referec3a8ca3d38f8", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r17-61d62735/artifact/body-ch12-45c1a05e.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r17-61d62735/reference.prompt.md": 1.0}, "role": "reference", "round": "r17", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §2.2 — 字段表「对应判据」列只有 I1/I2/I4 代号，没有名称图例；跳到本节速查时须回 §1.2 才认得出四条不变量 — 表前补一行图例「I1 复制先于使用、I2 形状一致、I4 缺省有来源」 — 依据: outline-ch12:§2.2, fact:fact#F2
- [P3] §2.0 — 「细节归 03 篇」是纯文本，本章其余跨篇引用都写成链接（如 [03 篇](03-kmain-cstart.md)），速查时少一次跳转 — 把「03 篇」改成同样的链接 — 依据: outline-ch12:§2.0, fact:fact#F3

## Verdicts
- §1 OK — outline-ch12:§1.0, fact:pre
- §1.0 OK — outline-ch12:§1.0, fact:fact#F1
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — outline-ch12:§1.3, fact:fact#F2
- §1.4 OK — outline-ch12:§1.4, fact:fact#F1
- §2 OK — outline-ch12:§2.0, fact:fact#F2
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — outline-ch12:§2.3, fact:fact#F3

## Probes
- 缺数字: §1.2 I2 —— 只给 `sizeof(kinfo.boot_procs) == sizeof(image)` 的判据，未给镜像表条数（`NR_BOOT_PROCS`），速查时估计不了越界/截断的规模。
- 回读: §2.1 的 I4/I2/I3 在本节就地给了名称与判据，不必回 §1.2；§2.2 字段表的代号列要回读 §1.2 才认得出。
- 结构判定: §1.4 概念自检、§2.0 复制对账、§2.1 顺序、§2.2 字段、§2.3 代码清单五张表分工清楚，按问题类型可直达对应表。
- 交叉引用: §1.3/§2.2 的 riscv64 示意与 Ch3 §3.6 路径身份、§2.1 的 ARM 异常边界都能按指路一次跳到，未发现死链。

SUBAGENT WORK END
