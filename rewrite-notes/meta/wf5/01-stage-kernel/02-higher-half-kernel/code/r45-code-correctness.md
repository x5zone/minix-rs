<!-- wf5 {"body_sha": "5b1184021e362d9d6110194f8a86e9be41156a40fa5a0a8f65ef2c5879e650b7", "commit": "47582522dfa613973c92063c0267d0d0c2baebfc", "dispatch": "ses_wf502highecode45codec4ca7e98d1a92", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r45-aa166905/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r45-aa166905/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r45", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

反例: os/kernel/src/arch/riscv64/higher_half.rs:jump_to_kmain — 若 `auipc t3, 0` 的 PC 落在 [kern_virt_base, …) 而实际仍在身份视图，`bltu t3, t4` 会跳过 delta；核对身份窗口上界 BOOT_IDENTITY_MAP_END 远低于 0xFFFFFFC000000000，该反例不可构造，条件分支方向成立。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照 fact:pre, body-ch12:§1.2, body-ch12:§2.2A 两段式布局：unpaged 段与高半段
- §Ch1. 核心抽象 OK — 对照 body-ch12:§1, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 对照 fact:fact#F1, fact:fact#F3, body-ch12:§1.2, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 对照 fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.3, body-ch12:§2.4, body-ch12:§2.5
- §Ch4. 衔接声明 OK — 对照 body-ch12:§1.3, body-ch12:§2.0, body-ch12:§2.2A 两段式布局：unpaged 段与高半段

## Probes
- CE-01: PASS — evidence: 表：failures 为空（代码集 12 个 os/**/*.rs 文件）
- CE-报告项: CE-02/CE-05/CE-06/CE-08 在机械层为 REPORT，不在 code-correctness 判据内。
- 回读: os/kernel-image/riscv64.ld 的 __image_end 在已建镜像上减 KERNEL_VIRT_BASE = 0x400000，与 bootface_common::KERN_SIZE 相等。
- 范围疑问: 无；12 个 rs 文件与必读代码集一一对应。

SUBAGENT WORK END
