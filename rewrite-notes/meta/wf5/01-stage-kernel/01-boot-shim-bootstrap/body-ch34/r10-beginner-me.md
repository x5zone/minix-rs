<!-- wf5 {"body_sha": "eb03f6db0a5cd76473f212c2fe173e1dec83096d311c957c607162a7bd94f6d7", "commit": "86d670fa57fee81774e3cf79b60b8a6b70ef4f20", "dispatch": "ses_wf501bootbodych310beginn04af7addacc6", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r10-4e9b2afa/artifact/body-ch34-f92a44eb.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r10-4e9b2afa/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r10", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P2] §3.2 — §3.2.1 的字段台账把被删字段写成「22 个字段（19 行）」，但表实际有 20 行、合并行按字段计为 23 个（`kinfo_t` 共 26 字段，除现役 `module_list`/`memmap`/`param_buf` 外正好 23 个），且没有说明哪一行不计（同节三处重复此数）。 — 拆成表注并二选一：写明被排除的那一行（若是仍在 `KinfoStruct` 的 `user_sp`），或统一改成 20 行/23 个字段，三处引用同步。 — 依据: fact:fact#F1, outline-ch34:§3.2
- [P2] §3.4 — §3.4.2 末句「Rust 的注册槽同时服务内核自举页表（`boot_pt_alloc`）与 VM 页表（`vm_pt_alloc`）」与本段「每个二进制各有一份 `PT_ALLOC` 静态」「槽写一次、重写是 bug」冲突，读者会理解成一个实例先后注册两套分配器。 — 改成「同一形态的槽在两个二进制里各注册各的：内核镜像注册 `boot_pt_alloc`，VM 注册 `vm_pt_alloc`；`register_free` 只在 VM 侧」。 — 依据: outline-ch34:§3.4, code:§Ch3. 决策清单
- [P3] §4.1 — 「建根的五步（Step 0–4）在本章只用一次」容易读成五步只执行一次，但后文多处回指 Step 0（§3.4.2、§4.4、§4.6），且各启动路径都跑这套步骤。 — 改成「Step 0–4 这套编号在本章只在这里总列一次，后文只按编号回指」。
- [P3] §4.4 — 「同签名的 `a0` 是 boot hart id」中的「同签名」不直观：`a0`/`a1` 是同一入口约定的两个寄存器参数，不是签名相同。 — 改成「同一入口约定的 `a0` 是 boot hart id」。

## Verdicts
- §3 OK — 对照 §3、outline-ch34:§Ch3 大纲（设计决策）、code:§Ch1. 核心抽象
- §3.1 OK — 对照 §3.1、outline-ch34:§3.1、fact:fact#F4
- §3.2 OPEN — 依据: fact:fact#F1, outline-ch34:§3.2
- §3.3 OK — 对照 §3.3、outline-ch34:§3.3、fact:fact#F5
- §3.4 OPEN — 依据: outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — 对照 §3.5、outline-ch34:§3.5、code:§Ch3. 决策清单
- §3.6 OK — 对照 §3.6、outline-ch34:§3.6、code:§Ch3. 决策清单
- §3.7 OK — 对照 §3.7、outline-ch34:§3.7、code:§Ch2. 四条不变量
- §3.8 OK — 对照 §3.8、outline-ch34:§3.8、code:§Ch2. 四条不变量
- §4 OK — 对照 §4、outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OK — 对照 §4.1、outline-ch34:§4.1、code:§Ch4. 衔接声明
- §4.2 OK — 对照 §4.2、outline-ch34:§4.2、fact:fact#F5
- §4.3 OK — 对照 §4.3、outline-ch34:§4.3、code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖、outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖、code:§Ch4. 衔接声明
- §4.4 OK — 对照 §4.4、outline-ch34:§4.4、code:§Ch1. 核心抽象
- §4.5 OK — 对照 §4.5、outline-ch34:§4.5、code:§Ch4. 衔接声明
- §4.6 OK — 对照 §4.6、outline-ch34:§4.6、code:§Ch4. 衔接声明
- §4.7 OK — 对照 §4.7、outline-ch34:§4.7、fact:fact#F1
- §4.8 OK — 对照 §4.8、outline-ch34:§4.8、code:§Ch4. 衔接声明
- §4.9 OK — 对照 §4.9、outline-ch34:§4.9、code:§Ch4. 衔接声明

## Probes
- 未读懂处: §3.2.3.1 的 `bump_base`/`bump_next`/`bump_end` 首次出现时没有释义，到 §3.5.1 才说「bump 是只前进不回收的线性分配器」。
- 未读懂处: §4.5 「依赖启动路径在 BKL/SMP 之前的单线程前提」里的 BKL 在本章没有展开，非内核读者接不住。
- 未读懂处: §3.5.1 「`place_modules` 检查条目数 ≥ 12」指目标模块表槽数还是 `BootFileTable` 条目数，读者分不清。
- 可删句: §3.2.1 被删字段括注里的计数口径说明可移到表注，正文留一句「见下表」即可。
- 回读: §3.4.1 判据结论的主语把「链接布局」与「QEMU 测试内核」并列，读了两遍才断句。
- 结构判定: Ch3 有失败对照与小结、Ch4 有章首阅读顺序与小结，教学结构成立。

SUBAGENT WORK END
