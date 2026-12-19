<!-- wf5 {"body_sha": "189c093ec0158bdacb97cebfaf4061a1f2008d52face6734fa986bfee658f278", "commit": "dfc947a1fcc95125055b85599febe24e17d7dbe3", "dispatch": "ses_wf502highecode21codec7fe498030446", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r21-8d42376c/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r21-8d42376c/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r21", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch3. 决策清单 — M-9 的实现注释 os/kernel/src/arch/riscv64/higher_half.rs:jump_to_kmain 把 `t0`、`t2` 列为 asm 写出的寄存器，实际 asm 只写 `sp`/`s0`/`t1`/`t3`（`t2`/`t4` 是输入操作数）→ 维护者按注释推断 clobber 面会误判寄存器冲突；把清单改为实际写出的寄存器。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单、§Ch4. 衔接声明、fact:fact#F1、fact:fact#F2、fact:fact#F3、fact:fact#F4、body-ch12:§1.1、body-ch12:§2.1、body-ch12:§2.4、body-ch12:§2.5；J1–J4 与三份 .ld、check-layout.sh 及实际镜像一致
- §Ch1. 核心抽象 OK — 对照 §02-design.v4、body-ch12:§1.1、body-ch12:§1.2（四时刻与 J1–J4 一一对应）
- §Ch2. 四条不变量 OK — 对照 fact:fact#F1、body-ch12:§2.1、body-ch12:§2.4、body-ch12:§2.5；三架构实测 PT_LOAD 平移统一、span 0x400000、kernel_boot_stack_top == __bss_end
- §Ch3. 决策清单 OK — 对照 fact:fact#F1、fact:fact#F2、fact:fact#F3、fact:fact#F4、body-ch12:§2.1、body-ch12:§2.2、body-ch12:§2.3、body-ch12:§2.4、body-ch12:§2.5、body-ch12:§2.7；M-1–M-11 的 C 锚点与代码落点均存在（唯一 P3 见 Findings）
- §Ch4. 衔接声明 OK — 对照 §02-design.v4、body-ch12:§1.3；check-layout.sh L0–L10 由 kernel-layout-assertions 腿执行，module_gate 无 slot 参数、ModuleReject 恰四个变体

## Probes
- 反例: Ch2.J2 — 撤掉三份 .ld 的 .bss ALIGN(0x200000) 收口后，x86_64 实测跨距会从 0x400000 退回 __bss_end−first VMA = 0x352020，plan_boot_pages 以 NoKernelPageSize 拒绝，J2 的失败落点成立。
- CE-01: PASS — evidence: 表：代码集 13 个 os/**/*.rs；failures=[]；freeze_failures=[]（引擎已跑，本角色不重跑）。
- 回读: 必读清单 28 项全部从头读到尾（body 605 行、kernel/src/lib.rs 7463 行、kernel_info.rs 1594 行、minix-elf 1228 行）。

SUBAGENT WORK END
