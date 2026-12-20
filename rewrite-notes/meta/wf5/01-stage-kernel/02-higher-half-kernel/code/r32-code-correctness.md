<!-- wf5 {"body_sha": "224afec5ff6dddc5209f048c9374a42c77bd5f486a828cc9bbd176e1b9a1d5b7", "commit": "a36b8bc5f85e3bbf3a90ac9dd24dcb2ab63edff4", "dispatch": "ses_wf502highecode32codecb51a15b0fcf6", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r32-28e84746/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r32-28e84746/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r32", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

（无）

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, body-ch12:§2.2A 两段式布局：unpaged 段与高半段
- §Ch1. 核心抽象 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§1, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F1, fact:fact#F3, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F2, fact:fact#F4, body-ch12:§2.2A 两段式布局：unpaged 段与高半段
- §Ch4. 衔接声明 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§1.3, body-ch12:§2.8

## Probes

- CE-01: PASS — evidence: 表：failures 为空，warnings 仅 CE-02/CE-05/CE-06/CE-08
- 反例: os/kernel/src/boot_alloc.rs:BootAlloc::alloc — 令 next 未 4 KiB 对齐（base=0x8000_0000、next=0x8000_1001、end=0x8000_3000）：is_consistent 的页对齐谓词为假，alloc 返回 AllocationFailed，unsafe 清零不会收到非对齐地址；对齐前提有真实来源，未找到会错的证据。
- 范围疑问: r32 运行目录没有 code-scope.txt；TSC 基线记账按 smp.bsp_cpu_id() 取 CpuLocal（os/kernel/src/clock.rs:decrement_quantum_in_with_delta、os/kernel/src/lib.rs:account_interrupt_stop_with），AP 上的 context_stop 似乎会记到 BSP 的进程上；若时钟记账归别的篇目，请在那里复核。

SUBAGENT WORK END
