<!-- wf5 {"body_sha": "393d27c1639b6521fd722c6343880a7122baba3b12d76d0b2cf0bda29e526892", "commit": "207b9f8ace32ad7b9e8ce8702786c58a72d21c1d", "dispatch": "ses_wf502highecode64design2983e540e163", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r64-1632bfe3/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r64-1632bfe3/inputs/body-ch12-6b123ce0.md": 1.0}, "role": "design-subtraction", "round": "r64", "rules": "bd09d2a4b7ff84ca", "unit": "code", "upstream": {"body-ch12": "6b123ce08d0fdcdd5e581d07551e318c6b40f058a0bc995a1758b8a055275225", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch2. 四条不变量 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch3. 决策清单 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象

## Probes
- CE-01: PASS — evidence: 表：failures=[]，warnings=[CE-02,CE-05,CE-06,CE-08]，freeze_failures=[]；代码集 12 个 os/**/*.rs
- 删法: 逐项核对 §Ch3/§Ch4 与代码集：HigherHalf（三架构实现 + Mock）、HugePages（三架构实现 + Mock/BadBase 测试替身）均有多个行为不同实现与真实调用点，不属单实现单导入者；BootAlloc::resume 为唯一游标入口，init_boot_pt_alloc 是 boot-shim、kernel-image 与 QEMU 测试内核共用的 fresh 语义别名（删去需各调用点重复 base 两次），非冗余转发；PageSize/PageSupport/BootPageSupport 封住字节数与页数混用及非法页大小，PlacementPool/SelfBootParams/BootWindows 收拢多参数与无堆容量约束，gates 纯谓词由宿主测试与 bin 共同使用；Elf64Ehdr/SegmentIter 的公开面均有 os/ 读者（boot-shim、VM、RS、arch），未发现可整块删除且语义覆盖不减的抽象。
SUBAGENT WORK END
