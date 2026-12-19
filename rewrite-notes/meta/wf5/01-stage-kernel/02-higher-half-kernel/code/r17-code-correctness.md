<!-- wf5 {"body_sha": "6c9582896b174f954f81dd05f67a5db5b4214b91765a11f820c56803a191c66b", "commit": "05fb9a6fc2ca6cebce14c829240a18e8131972ed", "dispatch": "ses_wf502highecode17codec0d9b8e2ef59e", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r17-3a91957b/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r17-3a91957b/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r17", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — os/kernel/src/arch/riscv64/higher_half.rs:jump_to_kmain 的模块头与伪代码注释声称 asm 用 `and sp, sp, -16` 对齐栈（「the asm's `and` keeps it aligned」），实际 asm 只有 `mv sp, {stktop}`，对齐由入参派生并由函数内 assert 保证，注释与代码不符。最小修法：删掉伪代码里的 `and` 行和「the asm's `and` keeps it aligned」，改写为「SP 由 kern_stack_top 派生，本函数断言其 16 字节对齐」。依据: §Ch2. 四条不变量

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单、§Ch4. 衔接声明、fact:fact#F1、fact:fact#F4、body-ch12:§2.2A 两段式布局：unpaged 段与高半段
- §Ch1. 核心抽象 OK — 对照 §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）、§Ch2. 四条不变量、body-ch12:§1.1
- §Ch2. 四条不变量 OK — 对照 fact:fact#F1、fact:fact#F3、body-ch12:§2.4、body-ch12:§2.5、§Ch3. 决策清单
- §Ch3. 决策清单 OK — 对照 fact:fact#F1、fact:fact#F4、body-ch12:§2.1、body-ch12:§2.2、§Ch2. 四条不变量
- §Ch4. 衔接声明 OK — 对照 body-ch12:§1.3、§Ch2. 四条不变量、§Ch3. 决策清单

## Probes
- CE-01: PASS — evidence: 表：failures=[]（13 个 os/**/*.rs 的 CE 机械层无失败项；warnings 仅 CE-02/CE-05/CE-06/CE-08，属 AI/report 轴）
- 反例: os/kernel/src/lib.rs:build_bootstrap_root_and_enable — 试图用越过 4 GiB 的窗口推翻 J3 的恒等映射前提：窗口先过 BootWindows::check(phys_addr_limit)，建根循环里又有 end <= IDENTITY_MAP_END 断言，两者都在首条 map_huge 之前，越界窗口只会 fail-fast，构造不出静默的越界映射。
- 未读懂处:（无）
- 范围疑问: os/kernel/src/clock.rs:decrement_quantum_in_with_delta 用 smp.bsp_cpu_id() 取 TSC 基线，os/kernel/src/lib.rs:account_interrupt_stop_with 注释称与之保持一致；AP 上走中断记账时会读写 BSP 的 tsc_ctr_switch。clock.rs 不在本篇代码集，记录给 clock/SMP 篇，不作为本轮 finding。

SUBAGENT WORK END
