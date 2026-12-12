<!-- wf5 {"body_sha": "aad4c35981c29d1a6654266200257e865cb0803ef563a140f106431574c180ff", "commit": "9538dc61a0db0a3232c1b6e0951fc4d166b94597", "dispatch": "ses_wf501bootbodych108beginnd1218f2a94e9", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r08-4211d44f/artifact/body-ch12-d88558eb.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r08-4211d44f/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r08", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §2.2 — 正文“未列字段按 scope 分派”把流程工具词“scope”写进了正式文档，读者不知道它指哪份中间产物，属于 meta 术语泄漏。 — 改为“未列字段按范围归属分派”。 — 依据: outline-ch12:§2.2
- [P3] §1.1 — 段首“内核在交接时要分别对待的不只是一个地址”预设了前文未出现的“一个地址”，且“分别对待地址”搭配不顺，读者会停顿回读。 — 改为“内核在交接时要分别对待的是三个接收对象，不是一个地址”。 — 依据: outline-ch12:§1.1
- [P3] §2.1 — “ARM 的监管调用指令”是 supervisor call 的直译，中文惯用“超级用户调用（supervisor call）”；“监管”容易被读成监控，干扰对失败通知的理解。 — 改为“ARM 的超级用户调用（supervisor call）指令”。 — 依据: outline-ch12:§2.1

## Verdicts
- §1 OK — 依据: outline-ch12:§1.0, outline-ch12:§1.1, outline-ch12:§1.2, outline-ch12:§1.3, outline-ch12:§1.4, fact:fact#F1, fact:fact#F2, fact:fact#F3
- §1.1 OK — 依据: outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — 依据: outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — 依据: outline-ch12:§1.3, fact:fact#F2, fact:fact#F5
- §2 OK — 依据: outline-ch12:§2.0, outline-ch12:§2.1, outline-ch12:§2.2, outline-ch12:§2.3, fact:fact#F1, fact:fact#F2, fact:fact#F5
- §2.0 OK — 依据: outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — 依据: outline-ch12:§2.1, fact:fact#F2
- §2.2 OPEN — 依据: outline-ch12:§2.2
- §2.3 OK — 依据: outline-ch12:§2.3, fact:fact#F2
- §1.0 RESOLVED — F-1818b3a012f4 — "boot 进程镜像表字段 `kinfo.boot_procs` 则由内核自带的 `image[]` 覆盖"
- §1.4 RESOLVED — F-e31481edbb4c — "缺项：无（本表所列对象、不变量与路径均齐）"

## Probes
- 未读懂处: §1.1 首句“不只是一个地址”——前文没有交代“地址”这个前提，需要回读 §1.0 才能接上。
- 回读: §1.3 表读完后回看 §1.2 的 I1–I4，才能把三条路径与四条判据逐条对上。
- 结构判定: Ch1 概念到 Ch2 代码的推进清楚；§2.2 字段表信息密度最高，但表前有驱动问题，能读下去。

SUBAGENT WORK END
