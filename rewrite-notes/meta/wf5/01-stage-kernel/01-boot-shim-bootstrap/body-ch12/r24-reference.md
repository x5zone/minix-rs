<!-- wf5 {"body_sha": "2c78a08cb2dfbc985e940986b61de73180adb5882e053acd4439d7162e29672f", "commit": "b6fd4ba945c4df9ba8ba824e2d26068bb9648151", "dispatch": "ses_wf501bootbodych124refere5ce5bd966f12", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r24-7c673982/artifact/body-ch12-9785b150.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r24-7c673982/reference.prompt.md": 1.0}, "role": "reference", "round": "r24", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.0 — 篇章号引用不统一：本段“节名布局归 02 篇”是纯文本，下一段却写成 [02 篇](02-higher-half-kernel.md)；§1.1、§1.2、§2.1 也有同类纯文本章号（03 篇、11/12 篇） — 统一篇章引用写法，纯文本处补成同样的链接

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1；fact:fact#F1
- §1.2 OK — outline-ch12:§1.2；fact:fact#F2
- §1.3 OK — outline-ch12:§1.3；fact:fact#F3
- §1.4 OK — outline-ch12:§1.4
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）
- §2.0 OK — outline-ch12:§2.0；fact:fact#F1
- §2.1 OK — outline-ch12:§2.1；fact:fact#F2
- §2.2 OK — outline-ch12:§2.2；fact:fact#F5
- §2.3 OK — outline-ch12:§2.3

## Probes
- 缺数字: §1.2 的 I2 只给 sizeof 相等的判据，未给 NR_BOOT_PROCS 的条数；查实际规模仍要回 minix3/minix/kernel/table.c:image
- 回读: §2.3 的不变量列只写 I1–I4，读表前需回 §1.2 一次；表头已写“判据回看 §1.2”，属一跳可达
- 结构判定: §1.2/§1.3/§1.4/§2.2/§2.3 五张表分别承担判据、路径、自检、字段、步骤，跳查时不必通读全文

SUBAGENT WORK END
