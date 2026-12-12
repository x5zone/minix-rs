<!-- wf5 {"body_sha": "29460a4b0a235d3d2e75dfe84b8c5fe4d2ef49256bdec19f3b01f6036131351f", "commit": "4e5608b8807fb8e387274206fd77ed98d2e46cd3", "dispatch": "ses_wf501bootbodych120navigaacd6fc50130e", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r20-e81abc55/artifact/body-ch12-6014654b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r20-e81abc55/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r20", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
（无）

## Verdicts
- §1 OK — §1, outline-ch12:§Ch1 大纲（理论）, outline-ch12:§1.0, outline-ch12:§1.1, outline-ch12:§1.2, outline-ch12:§1.3, outline-ch12:§1.4
- §1.0 OK — §1.0, outline-ch12:§1.0
- §1.1 OK — §1.1, outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — §1.2, outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — §1.3, outline-ch12:§1.3, fact:fact#F1
- §1.4 OK — §1.4, outline-ch12:§1.4
- §2 OK — §2, outline-ch12:§Ch2 大纲（C 实现）, outline-ch12:§2.0, outline-ch12:§2.1, outline-ch12:§2.2, outline-ch12:§2.3
- §2.0 OK — §2.0, outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — §2.1, outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — §2.2, outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — §2.3, outline-ch12:§2.3

## Probes
- 跳读点: §2.2 — 逐字段映射表可跳过；主线只需 §2.0–§2.1 的两次复制与 I4/I2/I3，以及 §2.3 的五步清单。
- 跳读点: §1.3 — 可先读表末「语义同一」一句，再回看两条真实路径的取件差异；riscv64 行只是契约示意。
- 结构判定: Ch1 三问→三件套→四条不变量→三架构→自检表，Ch2 接收点→缺省/形状/顺序→共同字段→代码清单；两章末均有小结，节序可跳读。
- 回读: I1–I4 在 §1.2 定义，§1.4、§2.1、§2.3 均按同号回指，未换名，读者可沿编号回查。

SUBAGENT WORK END
