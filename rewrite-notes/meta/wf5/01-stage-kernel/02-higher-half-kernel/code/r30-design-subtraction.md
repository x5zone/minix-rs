<!-- wf5 {"body_sha": "9c36952f82f361dd7dad9c0d54f14ae7dcdb5890f70c807834fbf8dc4470b52e", "commit": "91af28da65bf05cd08df4eab503036927c6ad70a", "dispatch": "ses_wf502highecode30designbd165c9f541d", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r30-b1585205/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r30-b1585205/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r30", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch3. 决策清单 — M-2 的 .ld 差异清单（基址/VMA 约定、收段与丢弃清单、OUTPUT_ARCH）与代码自述不一致：os/kernel-image/build.rs 头注释写三份脚本「differ only in base constants and the entry instruction sequence」（.ld 并不含入口指令序列），os/kernel-image/riscv64.ld 头注释写相对 aarch64.ld「only the two bases differ」（实际另收 .srodata/.sdata2/.sdata/.sbss，并多丢弃 .riscv.attributes）；aarch64.ld 的「only substantive difference from x86_64」在“实质性”限定下可接受，列为已核层次。 — 最小修法：build.rs 与 riscv64.ld 的自述统一改为指向 M-2 的差异清单或各 .ld 头注释，删去 only 与入口指令序列的说法。 — 依据: §Ch3. 决策清单

## Verdicts
- §02-design.v4 OK — fact:fact#F1, fact:fact#F4, body-ch12:§1.2, body-ch12:§2.4, body-ch12:§2.5
- §Ch1. 核心抽象 OK — body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — fact:fact#F1, body-ch12:§1.2, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.4, body-ch12:§2.5
- §Ch4. 衔接声明 OK — body-ch12:§1.3, body-ch12:§2.2A, body-ch12:§2.3, body-ch12:§2.7

## Probes
- CE-01: PASS — evidence: 表：failures: []（CE-01 不在 warnings；机械层由引擎开轮前执行，本报告未重跑）
- 删法: §Ch3 M-1..M-11 与 os/arch/src/arch/paging_ext.rs:HugePages、os/kernel/src/boot/higher_half.rs:HigherHalf 逐族核过：HugePages 有 5 个实现（三架构 + mock + SimPaging），HigherHalf 有 3 个生产实现 + mock，均不满足「单实现 + 单导入者」，没有可整块删的 trait；可删项只有 [P3] 的注释漂移，无 P0/P1/P2 级减法。
- 回读: J1–J4 与正文 §1.2 已逐条回读；M-4 的 derive_kern_stack_top 双调用点、M-10 的 snapshot 三处共用、[ARCH] 两处在 Ch2/M-11/代码注释的口径均已核对。

SUBAGENT WORK END
