<!-- wf5 {"body_sha": "b109d118384655956b23ac85f98d24baae82a36f6eb2e32313590501b8395337", "commit": "6088141713ea5cb1bfe4418ff7311d54ae1b611c", "dispatch": "ses_wf502highecode04designdb4cefcf7fd0", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "os/qemu-tests/run_all.sh": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r04-da04ad4f/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r04-da04ad4f/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r04", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照 fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§1.1, body-ch12:§2.4
- §Ch1. 核心抽象 OK — 对照 fact:fact#F1, fact:fact#F3, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 对照 fact:fact#F1, fact:fact#F3, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 对照 fact:fact#F1, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.3, body-ch12:§2.4, body-ch12:§2.5
- §Ch4. 衔接声明 OK — 对照 body-ch12:§1.3, body-ch12:§2.5

## Probes
- 删法: §Ch3 M-5/M-7/M-8/M-10 对 os/arch/src/arch/paging_ext.rs:HugePages、os/kernel/src/lib.rs:resume_additive、os/kernel/src/boot/higher_half.rs:HigherHalf、os/kernel/src/boot_alloc.rs:BootAlloc 逐项问过「能不能整块删」，均未找到语义覆盖不减的替代：HugePages 有 5 个实现者（x86_64/arm64/riscv64/Mock/SimPaging）、HigherHalf 有 4 个（三架构 + Mock）、resume_additive 是 3 条启动腿共用的同一序列、BootAlloc 的实例化是测试隔离所需；CheckedWindows 与 PreparedJump 各封住一个可命名非法态（未校验窗口、entry/arena 位置互换）。
- CE-01: PASS — evidence: 表：failures 为空、freeze_failures 为空，warnings 只列 CE-02/CE-05/CE-06/CE-08，CE-01 未被列入
- 三处标注: 设计与两处代码（os/arch/src/lib.rs:BOOT_IDENTITY_MAP_END、os/kernel/src/lib.rs 的 Step 1–3 注释）的 [ARCH: 最小恒等窗口] 口径一致；正文侧标记尚未落，与设计 §Ch2 明写「随 Ch4 的 02 对照落」一致，不构成本轮不一致。
- 减法棘轮: 派发材料中的设计契约未附 `## SUBTRACTION-TABLE`，无法按行数对账；自核代码集新增抽象 7 项（HugePages、PageSize、BootPageSupport、PageSupport、PageSupportError、CheckedWindows、PreparedJump），每项都有实现与真实调用点，无占位行可判。

SUBAGENT WORK END
