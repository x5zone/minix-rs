<!-- wf5 {"body_sha": "d57388ea7cedf409090c69440719ec755428671d4e2b67792e47968b1435b288", "commit": "ea05681897273aaaf02945dffcde1f8bd26d1d8e", "dispatch": "ses_wf501bootbodych114refere35bc94b7ff5d", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r14-58cd025c/artifact/body-ch12-8111fe3b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r14-58cd025c/reference.prompt.md": 1.0}, "role": "reference", "round": "r14", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §1.1 — 同一最终全局在相邻句先称 `kmessages`、再称 `kmess`，而暂存缓冲与最终全局同名不同定义未点明，读者容易把暂存、最终全局与别名混成两三个对象；产生/消费链的 `pre_init`、`get_parameters`、`kmain` 在本节也没有锚点，来源只能绕到 §2.0/§2.2 核对 — 补这三处与暂存 `kmessages` 的锚点（i386 `pre_init.c` 与 `main.c:kmain`），末句统一写全局 `kmessages`（`kmess` 别名） — 依据: outline-ch12:§1.1, fact:fact#F1
- [P3] §2.1 — `BKL_LOCK` 锚到 `smp.c` 的使用点而不是 `spinlock.h` 的定义（§2.3 已锚定义处），`cstart()` 在本节也没有锚点，读者核对 I3 顺序时会被带到调用点、再回 §1.2 找 `cstart` — `BKL_LOCK` 改锚 `spinlock.h`（与 §2.3 一致），`cstart()` 补 `[cstart](minix3/minix/kernel/main.c:cstart)` — 依据: outline-ch12:§2.1, fact:fact#F2
- [P3] §2.2 — `bootstrap` 一句把段布局链到 02 篇，却同时断言“引导结束后回收”；读者按该链接查不到回收落点（回收在 08 篇，表内 `bootstrap_start` 行也指 08） — 在“回收”处补 `[08 篇](08-system-init-boot-finish.md)`，或把回收从句移回表内 08 行 — 依据: outline-ch12:§2.2, fact:fact#F5
- [P3] §2.3 — 清单第 5 行的 `cstart()` 没有锚点，同表 `BKL_LOCK`/`proc_init` 都带链接；读者核对 I3 时只能回 §1.2 找 `cstart` 的落点 — 补 `[cstart](minix3/minix/kernel/main.c:cstart)` — 依据: outline-ch12:§2.3, fact:fact#F2

## Verdicts
- §1 OK — 对照 outline-ch12:§本质 / 大纲原则、fact:fact#F1；概述把三对象、四不变量与多路径收在“交接”上，主线可查
- §1.0 OK — 对照 outline-ch12:§1.0、fact:fact#F1；带什么/何时带/带成什么形状三问与 02、03 篇边界齐全
- §1.1 OPEN — 依据: outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — 对照 outline-ch12:§1.2、fact:fact#F2；I1–I4 的名称、判据与破坏形态齐全
- §1.3 OK — 对照 outline-ch12:§1.3、fact:fact#F3；两条真实 C 路径加 riscv64 示意，明确“实现各异、语义同一”
- §1.4 OK — 对照 outline-ch12:§1.4、fact:fact#F2；十一行自检表、三问回收点与逐行回指齐全
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 实现）、fact:fact#F1；章首一句承接与 Ch2 的代码范围清楚
- §2.0 OK — 对照 outline-ch12:§2.0、fact:fact#F1；两次 `memcpy` 的源/目标/长度与复制链失败形态齐全
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F2；I4→I2→I3 顺序、`env_get`/`get_value`/`strncmp` 链与边界齐全
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F5；构造侧记账、先扣减后页对齐时序与字段表齐全
- §2.3 OK — 对照 outline-ch12:§2.3、fact:fact#F2；五步清单与 §1.4 的概念自检表分工清楚

## Probes
- 缺数字: §2.0 的第二次 `memcpy` 只写 `sizeof(kmess)`，没给缓冲区量级；`struct kmessages` 的 `km_buf` 是 `_KMESS_BUF_SIZE`（10000 字节），核对复制规模要另开 `type.h`
- 回读: §1.2 的 I1 判据“入口先复制”要并读 §2.0 的 BSS 自检；单看 §1.2 会把“第一动作”理解成 `memcpy`
- 结构判定: 从 §1.4 自检表的实质行可一跳回 §1.1–§1.3（缺项汇总行除外），从 §2.3 清单可一跳回 §2.0–§2.1，速查路径成立
- 可删句: 无；§2.2 的“本节把 C 参考路径的写入方统一称「构造侧」”对从本节起读的读者有用，不判重复
- 未读懂处: 无；§1.1 末句的 `kmessages`/`kmess` 别名问题已按 P2 finding 收紧

SUBAGENT WORK END
