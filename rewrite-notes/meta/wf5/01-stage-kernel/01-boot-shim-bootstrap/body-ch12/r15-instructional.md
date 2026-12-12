<!-- wf5 {"body_sha": "8ece3132122b3d5d13d1d9bc04196b4ced7fd150dc1335c45579a86e43bdeee2", "commit": "66e75620ef4f8f0e556ec7b3a9b7c889e8cf6a60", "dispatch": "ses_wf501bootbodych115instrue3acde4ce002", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r15-a3da35ed/artifact/body-ch12-5f27c055.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r15-a3da35ed/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r15", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.1 — 第三个对象的括注写成两层嵌套（「I1 复制过来的零值（暂存 `kinfo` 未写 `boot_procs`）；唯一来源是内核 `image[]`」），且在 §1.2 定义之前就用 I1 标签，读者需要回读 — 拆成两句：「暂存 `kinfo` 未写 `boot_procs`，复制过来是零值；唯一来源是内核 `image[]`」，I1 编号留到 §1.2；§2.1 的同形括注一并拆开 — 依据: outline-ch12:§1.1, fact:fact#F1
- [P3] §1.2 — 「构造侧（产生者）」括注从本节起在 §1.2/§1.3/§1.4/§2.1 重复 5 次，§2.2 又整句重定义「构造侧/发送侧」，同一术语被反复当作新词介绍 — 首次定义后统一只用「构造侧」，删去各处「（产生者）」括注，§2.2 的定义句改为回指 §1.2（或删去） — 依据: outline-ch12:§1.2, outline-ch12:§2.2

## Verdicts
- §1 OK — outline-ch12:§本质 / 大纲原则, fact:fact#F1
- §1.0 OK — outline-ch12:§1.0, fact:fact#F1
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — outline-ch12:§1.3, fact:fact#F1
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）, fact:fact#F1
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — outline-ch12:§2.3, fact:fact#F2
- §1.4 RESOLVED — F-9852d6c7cb72 — "`pre_init` 暂存产生，与暂存 `kinfo` 同窗口；`kmain` 入口复制到 `.usermapped`"

## Probes
- 未落地前置: §1.1 「再由启动汇编交给 `kmain`」中的「启动汇编」没有符号名或锚点，读者无法核对是哪段汇编把 `pre_init` 的返回值传进来。
- 概念图: 暂存/最终窗口 → 三接收对象 → I1–I4 → 三条构造路径 → 代码落点 → 字段表 → 代码清单；依赖单调。
- 节序: §1.0→§1.1→§1.2→§1.3→§1.4→§2.0→§2.1→§2.2→§2.3 无倒置，建议保持。
- 掌握物: §1.4 十一行自检表与 §2.3 五步清单齐备；I1 行只写 `local_cbi`，`kmess` 复制由上一行覆盖，可接受。
- 构件: 两处小结在；无「失败对照」独立小节或标题，破坏形态列属 §1.2 判据，不构成 Ch3 失败对照。
- 三架构: §1.3 有「实现各异」「语义同一」两段，riscv64 行标示意。
- 章首: 第三句提前点名 `image[]`/`boot_procs`，但有 §1.1 回指，未构成悬空。
- 回读: §1.1 第三对象段括注需回读一次，已记 P3。
- 工作记忆: §1.4 十一行表与 §2.2 九行字段表分组清楚，负荷可接受。

SUBAGENT WORK END
