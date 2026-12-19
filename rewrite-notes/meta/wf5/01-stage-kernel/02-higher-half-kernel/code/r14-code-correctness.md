<!-- wf5 {"body_sha": "d040742afd7b36aa4feeb3ae7882ff88616a2c7c32ca7bf1319318b81f3b5419", "commit": "6b8bf9b4ce08b7c9507e685b18d0a458616147e2", "dispatch": "ses_wf502highecode14codec7a733603e9f0", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r14-4cbdad99/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r14-4cbdad99/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r14", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — 代码集注释仍含读者无法解析的台账式里程碑标签与修复史过程痕迹（os/arch/src/lib.rs:276「A2 classification」、418「E1 trap bridge」、421「E1 arm」、484「E1 slice 2 test seam」、488「the old x86-only `offset 80` reader」；os/kernel/src/lib.rs:3493「Correction: the original implementation used」、4417「this was restored」、4926「the earlier code here missed」），与本文档头「代码注释为英文自解释结论（无台账编号）」不符。 — 最小修法：删除编号与历史叙述，各改写为一句自解释的当前结论（现在为什么是对的），需要引用时用 [symbol](path)。 — 依据: §02-design.v4

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OPEN — F-9c202f70d3d4
- §Ch1. 核心抽象 OK — body-ch12:§1.1, fact:fact#F1
- §Ch2. 四条不变量 OK — body-ch12:§1.2, body-ch12:§2.4, body-ch12:§2.5, fact:fact#F1, fact:fact#F3
- §Ch3. 决策清单 OK — body-ch12:§2.2, body-ch12:§2.3, body-ch12:§2.5, fact:fact#F4
- §Ch4. 衔接声明 OK — body-ch12:§1.3, fact:fact#F2

## Probes
- CE-01: PASS — evidence: 表：failures=[]，warnings=[CE-02,CE-05,CE-06,CE-08]
- 反例: os/arch/src/lib.rs:484「E1 slice 2 test seam」——台账式里程碑编号仍在生产代码注释里，「无台账编号」不成立
- 未读懂处: 无；J3 的 Step2c 在 aarch64 上为空表跳过，设计只列步骤名，代码处有注释说明，可接受
- 可删句: 无；本设计 49 行均为不变量、决策或边界，无重复叙述
- 回读: J1–J4 与 body-ch12 §1.2 逐条对照（J1 两组/一组、J2 4MB 与 2MiB、J3 五步次序、J4 成对不返回），无矛盾
- 结构判定: 02 轴（内核镜像）只留 Ch1 索引、Ch2 不变量、Ch3 决策、Ch4 边界，未越界到 01 载荷
- 范围疑问: os/kernel/src/lib.rs:4941 的 bkl_unlock 之后，4999 的 restart_local_timer 仍以 BklSection::assume_held 取 smp_state_with；生产 debug 构建会断言失败，release 下是无锁读共享状态。调度器 BKL 释放点不属本篇镜像/映射/进入高半范围，只记 note

SUBAGENT WORK END
