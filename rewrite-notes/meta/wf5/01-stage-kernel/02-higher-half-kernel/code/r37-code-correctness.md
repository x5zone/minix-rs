<!-- wf5 {"body_sha": "aceae095592e443a37794e3c67100ea7d2568628e0c5303b3ec7932e289af312", "commit": "321d0d67e5808a51d50f5a9c5c66a8e5e30107e8", "dispatch": "ses_wf502highecode37codeccecf37663e80", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r37-42f3c837/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r37-42f3c837/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r37", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P3] §Ch2. 四条不变量 — os/kernel-image/src/gates.rs:dtb_bounded 的内核区间末端用未检查加法（kern_phys_base + kern_size）：物理基址贴近 u64::MAX 的输入在 debug 构建会溢出 panic、release 回绕后判断失去意义（生产调用点全是固定常量，当前不可达，属硬化项） — 最小修法：kern_phys_base.checked_add(kern_size).is_some_and(|kend| end <= kern_phys_base || dtb_pa >= kend)

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照 §Ch2. 四条不变量、fact:fact#F1、body-ch12:§2.1
- §Ch1. 核心抽象 OK — 对照 §02-design.v4、body-ch12:§1.2
- §Ch2. 四条不变量 OK — 对照 fact:fact#F1、fact:fact#F3、body-ch12:§2.4
- §Ch3. 决策清单 OK — 对照 fact:fact#F1、fact:fact#F4、body-ch12:§2.2A
- §Ch4. 衔接声明 OK — 对照 §Ch2. 四条不变量、body-ch12:§2.2、body-ch12:§2.5

## Probes

- 反例: os/kernel/src/boot_alloc.rs:BootAlloc::alloc — 构造 next(0xA000_3000) > end(0xA000_2000) 的损坏游标：is_consistent 先拒绝，返回 AllocationFailed 且不推进游标；未找到能交付越界页的输入。
- CE-01: PASS — evidence: 表：failures 为空、freeze_failures 为空；warnings 只有 CE-02/CE-05/CE-06/CE-08，无 CE-01 FAIL 项。
- 范围疑问: os/kernel-image/riscv64.ld 头注把 VMA convention 列为与 aarch64.ld 的差异，但两份脚本的 VMA 约定相同（首段都从 KERNEL_VIRT_BASE 起、AT 式相同）；若该清单意在对照 x86_64 则无误。

SUBAGENT WORK END
