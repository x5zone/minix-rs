<!-- wf5 {"body_sha": "cc0e59b4e96f02d1ecbc084ad09bfe4339ecb4513a7ef8f56dc97e88d0346c0c", "commit": "863d675309f6ac903c4bdd462f5ba2cc94a40d00", "dispatch": "ses_wf501bootbodych112beginn6244941a54f9", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r12-8946a14c/artifact/body-ch12-db703bfd.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r12-8946a14c/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r12", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.2 — 「暂存副本只在复制那一小段里出现」把“复制后不再作为依据”写成“只在复制段出现”，初学者会误以为暂存内存在复制后失效 — 改为「复制之后内核只使用全局 `kinfo`/`kmess`，不再引用暂存副本」 — 依据: outline-ch12:§1.2

## Verdicts
- §1 RESOLVED — F-f4e948ee396a — "内核自带的进程镜像表 `image[]` 在 `kmain` 中覆盖 `kinfo.boot_procs`"
- §1.0 OK — 对照 outline-ch12:§1.0、fact:pre
- §1.1 OK — 对照 outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — 对照 outline-ch12:§1.2、fact:fact#F2
- §1.3 OK — 对照 outline-ch12:§1.3、fact:fact#F1、fact:fact#F2
- §1.4 OK — 对照 outline-ch12:§1.4、fact:fact#F1、fact:fact#F2
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 实现）、fact:fact#F1
- §2.0 OK — 对照 outline-ch12:§2.0、fact:fact#F1
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F2
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F1、fact:fact#F5
- §2.3 OK — 对照 outline-ch12:§2.3、fact:fact#F2

## Probes
- 未读懂处: 全章第一次读完没有需要停下查外部资料的断点；§2.2 字段表信息密度最高，回看一次上面的节选即可。
- 回读: §1.3 第一段一句话里叠了 riscv64、Rust 发送侧、Ch3 §3.6 与 §3.5 四个指路，需要回读一次；回读后能分清两条真实路径与一条示意路径。
- 结构判定: Ch1 由三问展开到三对象、四不变量、三条路径，再用 §1.4 自检表收束；Ch2 从两次 memcpy 到 I4/I2/I3、字段表、五步清单，作为初学者路线完整可走。
- 术语: 「构造侧（产生者）」的括注在 §1.2/§1.3/§1.4/§2.1/§2.2 重复出现，首次定义后读者已能记住；不影响理解，未按 finding 计。

SUBAGENT WORK END
