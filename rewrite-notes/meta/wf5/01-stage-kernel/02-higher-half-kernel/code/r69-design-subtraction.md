<!-- wf5 {"body_sha": "19c279c1cfb7e224b73bac737283dcf32ead60d34a229615c0ecb3b54a0c639f", "commit": "441eca93e8d7086e7f9f05ac0f04516eef7e8654", "dispatch": "ses_wf502highecode69design4345a6238d19", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r69-fc5aecab/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r69-fc5aecab/inputs/body-ch12-6b123ce0.md": 1.0}, "role": "design-subtraction", "round": "r69", "rules": "bd09d2a4b7ff84ca", "unit": "code", "upstream": {"body-ch12": "6b123ce08d0fdcdd5e581d07551e318c6b40f058a0bc995a1758b8a055275225", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch1. 核心抽象 OK — §Ch2. 四条不变量, §Ch3. 决策清单
- §Ch2. 四条不变量 OK — fact:fact#F1, fact:fact#F3, body-ch12:§2.3
- §Ch3. 决策清单 OK — fact:fact#F1, fact:fact#F2, fact:fact#F4
- §Ch4. 衔接声明 OK — body-ch12:§2.2, body-ch12:§2.5, §Ch3. 决策清单

## Probes
- CE-01: PASS — evidence: 表：failures=[]，warnings 仅列 CE-02/CE-05/CE-06/CE-08（CE-01 无失败项）
- 删法: os/kernel/src/boot_alloc.rs:init_boot_pt_alloc 是 BOOT_ALLOC.resume(base, base, end) 的单行别名，删去后调用点写 resume_boot_pt_alloc(base, base, end)，fresh 语义（next=base）不变、语义覆盖不减；设计 §Ch4 已明示保留为 fresh 语义别名，故仅记录不升 finding；同族 boot_pt_alloc/boot_alloc_region/boot_alloc_used_bytes/boot_alloc_next/resume_boot_pt_alloc 均有生产调用点
- 可删句: §Ch3. 决策清单 首段「M-8 的栈顶对齐由 boot_validate_and_prepare 预检……」与 M-8 行及 §Ch4 第 88 行三处同义重复，可只留 M-8 行一处
- 减法棘轮: 设计 v4 未设独立表；按 §Ch2/§Ch3/§Ch4 对账新增抽象：HugePages（三架构+mock 多实现）、HigherHalf（三架构+mock）、PageSize（封住非 2 幂/小于 4 KiB 非法态）、PlacementPool 与 SelfBootParams（有类型字段避免裸 u64 互换）、BootWindows（PhysRange 拒倒序、空窗 panic），无单实现单导入者 trait、无占位抽象
- 教学概念账: 新增术语 J1–J4、四个时刻、HugePages、HigherHalf 均有不变量或决策落点；未发现能用既有概念替代的冗余新词
- 核对范围: 已核对 os/arch/src/arch/paging_ext.rs、os/kernel-image/src/bootface.rs、bootface_a64.rs、bootface_common.rs、gates.rs、main.rs、os/kernel/src/lib.rs、boot_alloc.rs、boot/higher_half.rs、arch/riscv64/higher_half.rs、os/libs/minix-elf/src/lib.rs、os/libs/minix-boot/src/kernel_info.rs 与三份 .ld、check-layout.sh、build.rs

SUBAGENT WORK END
