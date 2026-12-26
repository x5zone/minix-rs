<!-- wf5 {"body_sha": "79a92aa93c6094686fff0f2901c586e0aed79c4272d62cb7af2db277b935643d", "commit": "d81168c473ee2889cca77ced91240a4c3355e54a", "dispatch": "ses_wf502highecode75designeca97a6ff6a8", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r75-3692044b/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r75-3692044b/inputs/body-ch12-077d9adc.md": 1.0}, "role": "design-subtraction", "round": "r75", "rules": "bd09d2a4b7ff84ca", "unit": "code", "upstream": {"body-ch12": "077d9adce7c1aba6efb168d022d9a9c9fc51005a1c43b6c22dffb94e59a5eefb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, fact:fact#F4
- §Ch1. 核心抽象 OK — 依据: §Ch2. 四条不变量, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §Ch3. 决策清单, fact:fact#F1, fact:fact#F3, body-ch12:§1.2, body-ch12:§2.3, body-ch12:§2.5
- §Ch3. 决策清单 OK — 依据: body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.4, body-ch12:§2.5, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §Ch4. 衔接声明 OK — 依据: §Ch3. 决策清单, body-ch12:§1.3, body-ch12:§2.7, fact:fact#F3

## Probes
- 删法: §Ch3 决策清单 / §Ch4 衔接声明（核对范围：12 个 os/**/*.rs + 三份 .ld + build.rs + check-layout.sh + Cargo.toml，全仓 grep 调用点）：逐项核对 M-1..M-11 与跨模块可见面后，未发现可整块删除而不减语义覆盖的生产抽象——`PageSupport`/`BootPageSupport` 有 boot_policy 与 boot_dm 两处读者，`BootAlloc`/`BootWindows`/`PlacementPool`/`SelfBootParams` 封住外部输入非法态或跨腿共享，`HigherHalf` 与 `HugePages` 各有三个真实架构实现，`gates.rs` 纯谓词均有宿主测试读者，`minix-elf` 的 `Elf64Ehdr`/`Elf64Phdr`/`SegmentIter` 均为解析必需，`bootface.rs`/`bootface_a64.rs` 两个薄壳各自持有平台常量与 console 回调，均保留。
- 回读: 设计契约 M-1..M-11、J1–J4 与 Ch4 每条落地声明逐条对照当前源码（含 `build_bootstrap_root_and_enable` 首句 `windows.check`、`BootWindows::push` 单次 `PhysRange` 构造、`store_kernel_info` 同址跳过与原始指针搬运、`derive_kern_stack_top` 双调用、`span_overlaps` 空区间/溢出、`module_gate` 四变体、`chosen_property` 单入口、`fw_end: Option<NonZeroU64>`、`init_boot_pt_alloc`/`resume_boot_pt_alloc`），未发现设计-代码偏离或未标 `[ARCH]` 的可观察行为变化。
- 范围疑问: 无（设计正文点到的跨模块符号均在 12 个代码集文件与三份 .ld 内；`HigherHalf` 三架构 impl 中 x86/aarch64 两份不在必读代码集列表，未对其独立开 finding）。
- CE-01: PASS — evidence: 表：failures=[]（代码集 12 个 os/**/*.rs；CE-01 未列入 warnings/failures）

SUBAGENT WORK END
