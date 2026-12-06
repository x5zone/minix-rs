<!-- wf5 {"body_sha": "3c13d2f03d718bd1ddfabd55bda82f9bc336e8016dbc868221706c0b8d795e54", "commit": "b74bd41e5fc5bc91bcc75bdcdc92cb642fad028f", "dispatch": "ses_wf501bootbodych101instru082329ee3bcc", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r01-b95289aa/artifact/body-ch12-dd4298ff.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r01-b95289aa/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r01", "rules": "5c1fcd6749d0d48e", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §1.3 — Ch1 理论章在尚未进入 Ch2 接收代码前插入 15 行 riscv64 C 示意函数体，抬高了工作记忆负荷并打断“先建模后看代码”的节奏。 — 最小修法：将示意代码降为 2-3 行形状说明或移到 §2.2 作旁注，正文只保留“按同一契约填同一 `kinfo_t` 形状后返回”的结论。 — 依据: outline-ch12:§1.3, §1.3
- [P3] §2.2 — `kernel_allocated_bytes` 行后果写作“VM 的内存记账少一项输入”，“VM”在本章未建立读者可直接复用的概念名。 — 最小修法：改为“后续内存管理的占用记账少一项输入”。 — 依据: outline-ch12:§2.2, §2.2

## Verdicts
- §1 OK — 对照 outline-ch12:§本质 / 大纲原则, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — 对照 outline-ch12:§1.0, fact:pre
- §1.1 OK — 对照 outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — 对照 outline-ch12:§1.2, fact:fact#F2
- §1.3 OPEN — 依据: outline-ch12:§1.3, §1.3
- §1.4 OK — 对照 outline-ch12:§1.4, outline-ch12:§Ch1 大纲（理论）
- §2 OK — 对照 outline-ch12:§本质 / 大纲原则, outline-ch12:§Ch2 大纲（C 实现）
- §2.0 OK — 对照 outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — 对照 outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — 对照 outline-ch12:§2.2, fact:fact#F5, fact:fact#F1
- §2.3 OK — 对照 outline-ch12:§2.3, outline-ch12:§2.1

## Probes
- 未落地前置: §2.2:kernel_allocated_bytes — “VM 的内存记账少一项输入”中的 VM 未在本章建立含义，读者只能按名字猜测。
- 章序建议: 维持现状（问题→对象→不变量→对照→掌握物→代码接收→字段映射→检查清单），依赖顺序成立。
- 概念依赖: 交接/暂存-最终副本→三对象→I1-I4→三路径对照→代码落点→字段投影；无环。

SUBAGENT WORK END
