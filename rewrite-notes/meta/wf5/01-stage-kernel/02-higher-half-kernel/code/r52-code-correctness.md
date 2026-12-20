<!-- wf5 {"body_sha": "e4445f2e8ff22ac0fa8947a4876d2ff38e1d71f73df7137b814db208cdb5e62a", "commit": "4f846ad0edc255b7f125e3bdf7e4bca022b190ae", "dispatch": "ses_wf502highecode52codec49866a71a1ac", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r52-e5566463/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r52-e5566463/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r52", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）
反例: os/kernel/src/arch/riscv64/higher_half.rs:jump_to_kmain — 若执行仍在 identity 窗口而 `auipc t3` 的值已不小于 `kern_virt_base`，`bltu` 不成立，delta 不会加到 `la` 解析出的低半 `kmain` 上，`jalr` 会跳进未映射的低半入口；现有 `check_boot_postconditions`（要求 `kern_virt_base > kern_phys_base`）与 identity 窗口上界共同排除了该输入，未能构造。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: fact:pre, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §Ch1. 核心抽象 OK — 依据: body-ch12:§1.1, body-ch12:§1.2, §02-design.v4
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, fact:fact#F3, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F4, body-ch12:§2.3
- §Ch4. 衔接声明 RESOLVED — F-03505d64b0d1 — "`/chosen` 查找收敛到单一 `chosen_property`"

## Probes
- CE-01: PASS — evidence: 表：failures 为空，freeze_failures 为空（代码集 12 个 os/**/*.rs 文件）
- 未读懂处: 无；必读清单 27 项已全部读完，设计各句均能落到代码、脚本或 .ld 锚点。
- 可删句: 未发现；Ch2 对 `try_as_usize` 的 32 位已知限制登记是有意保留。
- 回读: §Ch2 的 J1–J4 与 check-layout.sh 的 L3c/L4/L5/L7/L9/L10 逐项对上。

SUBAGENT WORK END
