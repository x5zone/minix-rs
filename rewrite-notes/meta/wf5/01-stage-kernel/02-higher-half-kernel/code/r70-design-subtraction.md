<!-- wf5 {"body_sha": "6715a3bc1b1228a2baf6fc45307a873b44329a6a68bf22b4d2be972934d3b5df", "commit": "47631b6ebc52d27e8075d641005f3688da72f3fe", "dispatch": "ses_wf502highecode70design687698f05c3d", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r70-75cf94dd/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r70-75cf94dd/inputs/body-ch12-6b123ce0.md": 1.0}, "role": "design-subtraction", "round": "r70", "rules": "bd09d2a4b7ff84ca", "unit": "code", "upstream": {"body-ch12": "6b123ce08d0fdcdd5e581d07551e318c6b40f058a0bc995a1758b8a055275225", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）
删法: os/kernel/src/boot_alloc.rs:init_boot_pt_alloc — 核对 12 个代码集文件的 trait/newtype/间接层（PageSize、PageSupport、BootPageSupport、HugePages、HigherHalf、BootAlloc、BootWindows、PlacementPool、SelfBootParams、ModuleReject、BootModuleIdentity）；唯一薄转发候选可删后改调 resume_boot_pt_alloc(base, base, end)，但全仓 30+ 调用点与 fresh/resume 语义边界使其删除后总复杂度不降，且 Ch4 明确保留，故不列 finding。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1
- §Ch1. 核心抽象 OK — §Ch2. 四条不变量, §Ch3. 决策清单, body-ch12:§1.1
- §Ch2. 四条不变量 OK — fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.3, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F1, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.4, body-ch12:§2.5
- §Ch4. 衔接声明 OK — §Ch2. 四条不变量, §Ch3. 决策清单, fact:fact#F3, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs 文件；failures=[]，freeze_failures=[]，warnings=CE-02/CE-05/CE-06/CE-08
- 删法: 核对范围=12 个代码集文件的 trait/newtype/间接层；唯一薄转发候选 os/kernel/src/boot_alloc.rs:init_boot_pt_alloc 删后改调 resume_boot_pt_alloc(base, base, end)，语义覆盖不减但总复杂度不降且 Ch4 明确保留，无 finding
- 教学概念账: 四时刻、J1–J4、VMA/LMA、Step 1–4、BootWindows、PageSize、BootPageSupport、HigherHalf、BootAlloc 均有决策表或锚点承接，未发现可用既有概念替代的多余新词
- 回读: 逐条复核 code set 锚点：Step 1/2b/2c 顺序、三份 .ld 的 AT/ASSERT、store_kernel_info 原始指针落地、check-layout L0–L10、kmain_verify 精确 SP 判据均与设计一致
- 结构判定: 设计-代码一致，未发现应删项；五个位置均可判 OK
SUBAGENT WORK END
