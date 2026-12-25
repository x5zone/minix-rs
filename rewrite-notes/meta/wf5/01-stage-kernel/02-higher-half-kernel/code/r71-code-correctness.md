<!-- wf5 {"body_sha": "d3b068d5cf4e5e1f12e666337d4e87e4c86a2592af598f499f733ef06080a82b", "commit": "d70cc87953554b95973742782bdf7bc3f0efa9f9", "dispatch": "ses_wf502highecode71codec0610d454e8e4", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r71-67218ce0/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r71-67218ce0/inputs/body-ch12-077d9adc.md": 1.0}, "role": "code-correctness", "round": "r71", "rules": "bd09d2a4b7ff84ca", "unit": "code", "upstream": {"body-ch12": "077d9adce7c1aba6efb168d022d9a9c9fc51005a1c43b6c22dffb94e59a5eefb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象, fact:fact#F1
- §Ch1. 核心抽象 OK — §Ch1. 核心抽象, body-ch12:§1.1, §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）
- §Ch2. 四条不变量 OK — §Ch2. 四条不变量, fact:fact#F1, fact:fact#F3, body-ch12:§2.3
- §Ch3. 决策清单 OK — §Ch3. 决策清单, fact:fact#F4, body-ch12:§2.1
- §Ch4. 衔接声明 OK — §Ch4. 衔接声明, fact:fact#F2, body-ch12:§2.2

## Probes
- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs 文件，failures=[]，freeze_failures=[]（warnings: CE-02/CE-05/CE-06/CE-08，无 FAIL）
- 反例: §Ch2 — 尝试用 kern_virt_base <= kern_phys_base 让 riscv64 jump 的 checked_sub 绕行，但 check_boot_postconditions 已在各启动腿拒绝该输入（宿主负例已钉住），未发现可构造反例。
- 回读: 逐项对照 design 的 J1–J4、M-1..M-11 与 Ch4 收敛声明和 12 个代码文件及 fact F1–F4；KERN_SIZE=0x40_0000、三份 .ld 的 ASSERT/AT()、L3c/L4/L5/L7/L9/L10、span_overlaps、BootAlloc::resume 与 store_kernel_info 落地路径均一致。

SUBAGENT WORK END
