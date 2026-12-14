<!-- wf5 {"body_sha": "7fa78d53034395fc5a6bdb284e39dacd2db5c0549ac1567b684e1834fdd8187e", "commit": "f11c46ab9f6f6b2ab73559384b1c5be1f573c57b", "dispatch": "ses_wf501bootbodych126instru94ca4ddd9aaa", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r26-82a6c787/artifact/body-ch12-fb1e2ee6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r26-82a6c787/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r26", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §1.3 — 示意段先说「不表示 riscv64 从 bootargs 启动」，随后又按 earm 的 bootargs 流程给出调用顺序，读者会把借来的步骤当成 riscv64 的真实路径。最小修法：每一步都标明「借 earm 流程」，或改成不依赖 bootargs 的契约层描述。依据: outline-ch12:§1.3
- [P3] §1.0 — 「四条判据」与「四条接收侧不变量」指同一组东西，而 §1.2 每条不变量内部又有「判据」列，同一概念两个名字。最小修法：§1.0 统一写「四条接收侧不变量」，把「判据」只留给不变量的判据列。依据: §1.2
- [P3] §1.1 — 「第二个对象是 kmessages。它在三处出现」把缓冲实体与指向它的 kmess 指针字段算作同一对象的三种出现，读者会分不清第二接收对象是缓冲还是指针。最小修法：写成「两处实体（暂存缓冲、最终全局）加一个指向暂存的指针字段」。依据: fact:fact#F1
- [P3] §1.3 — 「板名是 param_buf 的一个键」把键与值说反：param_buf 的键是 BOARDVARNAME（board），板名是它的值；board_name= 是 earm bootargs 的键。最小修法：改成「板名以 BOARDVARNAME 为键写入 param_buf」。依据: fact:fact#F2

## Verdicts
- §1 OK — §1. 概述, §1.0
- §1.0 OK — outline-ch12:§1.0, §1.2
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OPEN — 依据: outline-ch12:§1.3
- §1.4 OK — outline-ch12:§1.4, §1.2
- §2 OK — §2. C 源码分析, §2.0
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — outline-ch12:§2.3, §2.1

## Probes
- 未落地前置: 无；逐节核对 §1.0–§2.3，新概念（暂存/最终副本、I1–I4、mbi、boot_procs、构造侧/发送侧）都在首次使用处有定义或指路。
- 新概念链: 暂存 kinfo/kmessages → kmain 两次 memcpy → I1；image[] → I2；cstart/BKL_LOCK/proc_init → I3；BOARDVARNAME → env_get → get_board_id_by_name → I4；x86-32/earm/riscv 示意 → 同一 kinfo_t 接收形状。
- 结构判定: 节序与 outline-ch12 一致（§1.0→§1.4、§2.0→§2.3），无换序建议；§1.2 定义序与 §2.1 代码序的差异有显式说明。
- 三架构: §1.3 明写「实现各异」「语义同一」，三条路径都落到同一 kinfo_t 接收形状，不判堆细节。
- 工作记忆: §2.1 的 I4 段连续引入 env_get/get_value/get_board_id_by_name/strncmp/40/BOARD_ID_INTEL/set_machine_id/svc，负荷偏高；建议段首加一句「本节只追一条链」的路标（note，不判级）。
- 回读: §1.2 表 → §1.4 表 → §2.3 表三次回看 I 编号，编号一致、语义未漂移，回读成本可接受。
- 可删句: 未发现纯装饰句；§2.2 末尾 minix_panicing/VERBOSEBOOTVARNAME 两个负例略增负荷，但承担范围边界，保留可接受。

SUBAGENT WORK END
