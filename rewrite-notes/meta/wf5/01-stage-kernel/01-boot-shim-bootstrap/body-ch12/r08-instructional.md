<!-- wf5 {"body_sha": "3b9486df624074523c3d2b4609df88b25bd8eb02d3b49c4bac1352e7474b7da0", "commit": "9538dc61a0db0a3232c1b6e0951fc4d166b94597", "dispatch": "ses_wf501bootbodych108instru10a7268326e0", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r08-4211d44f/artifact/body-ch12-d88558eb.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r08-4211d44f/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r08", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §1.4 — 自检表 `image[]` 行问“谁产生、谁消费、在哪个窗口内可用”，答案只有“kernel 自带、`kmain` 覆盖、不是 loader 载荷”，没有回答“窗口”一问，读者按三问自检时会缺一项 — 在该行答案补“`image[]` 随内核镜像常驻，不存在暂存/最终窗口” — 依据: outline-ch12:§1.1, §1.1
- [P2] §2.2 — “未列字段按 scope 分派”把工作流的 scope 中间产物名写进正文，读者不知道 scope 指什么，也不符合“正式文档不出现流程工具术语/meta 引用” — 改为“未列字段按本篇范围分派”（或“按范围分派”），分派表不动 — 依据: outline-ch12:§2.2, §2.1
- [P3] §1.1 — `kernel` 与“内核”混用（本节“kernel 的 `image[]`”“kernel `image[]`”，§1.4/§2.1 也有“kernel 自带”），同一概念两个名字 — 统一写“内核”（代码与路径中的 `kernel` 除外） — 依据: outline-ch12:§1.1, §1.1

## Verdicts
- §1 OK — 依据: outline-ch12:§Ch1 大纲（理论）, §1.0
- §1.0 OK — 依据: outline-ch12:§1.0, §1
- §1.1 RESOLVED — F-ecc09d1b1c64 — "内核在交接时要分别对待的不只是一个地址，而是三个接收对象。"
- §1.2 OK — 依据: outline-ch12:§1.2, §1.1
- §1.3 OK — 依据: outline-ch12:§1.3, §1.2
- §1.4 OPEN — 依据: outline-ch12:§1.1, §1.1
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 实现）, §1.4
- §2.0 OK — 依据: outline-ch12:§2.0, §1.2
- §2.1 OK — 依据: outline-ch12:§2.1, §1.2
- §2.2 OPEN — 依据: outline-ch12:§2.2, §2.1
- §2.3 OK — 依据: outline-ch12:§2.3, §2.1

## Probes
- 未落地前置: §1.3 — Multiboot 协议本身（`ebx` 指向的 `multiboot_info_t`、magic 的作用）没有在本章交代；前置概念只写到“固件/引导器把机器交给 OS”，读者在 x86-32 行与 `mbi` 字段处需要外部知识。
- 回读: §1.1 第 22 行 `get_parameters` 的 `cbi`（`pre_init` 以 `&kinfo` 传入）的 `cbi->kmess` 字段 — 三重括注，第一遍读不顺；拆成两句会更顺。
- 可删句: §1.2 表后四段与表中“判据”列重复较多（I4 尤甚），且“构造侧（产生者）”在全章反复括注；判据可留在表里，首处定义后只写“构造侧”。
- 结构判定: §1.0→§1.4 与 §2.0→§2.3 的顺序成立；三问在 §1.4 回收；Ch1/Ch2 各有一个小结和章末掌握物；`发送侧`/`.usermapped`/`mbi` 都有定义或明确外派，无悬空概念。

SUBAGENT WORK END
