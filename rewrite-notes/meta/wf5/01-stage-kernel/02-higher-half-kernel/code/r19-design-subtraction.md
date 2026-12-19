<!-- wf5 {"body_sha": "960eb030eb25383da20aab796c5c58948d3fe88077236ee9b735bdd5602c0730", "commit": "daa68a2712b2a7cf2d6fbed2599dfe703d827376", "dispatch": "ses_wf502highecode19designf6e4e5dd1a27", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r19-cc5bb808/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r19-cc5bb808/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r19", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照 fact:fact#F1、fact:fact#F3、fact:fact#F4、body-ch12:§1.1、body-ch12:§2.8
- §Ch1. 核心抽象 OK — 对照 body-ch12:§1.0、body-ch12:§1.1、fact:fact#F3
- §Ch2. 四条不变量 RESOLVED — F-f301a2562885 — "L7 要求栈在 `.bss` 尾部（`kernel_boot_stack_top == __bss_end`），栈上方是 2 MiB 对齐填充"
- §Ch3. 决策清单 OK — 对照 fact:fact#F1、fact:fact#F2、fact:fact#F4、body-ch12:§2.1、body-ch12:§2.2、body-ch12:§2.4、body-ch12:§2.5
- §Ch4. 衔接声明 OK — 对照 fact:fact#F3、body-ch12:§1.3、body-ch12:§2.2A

## Probes
- 删法: §Ch3 M-10 / os/kernel/src/boot_alloc.rs:BootAlloc::init — init 只是 resume(base, base, end) 的一行转发；但全仓多处调用点（生产与测试）以 init(base,end) 表达「新区域、游标在基准」，删掉后每处都要手写三元组并自行保证 next==base，语义覆盖不减而错误面变大，故判保留。同表其余新增抽象（M-5 HugePages 扩展、M-8 HigherHalf、M-7 landmarks 参数）各有 ≥2 实现或唯一调用方需要，无可整块删除项。
- 减法棘轮: 设计文档无 `## SUBTRACTION-TABLE`；M-1..M-11 的新增抽象逐项有理由与该档备选，无占位行、无漏记。
- ARCH 三处: 本段 [ARCH] 与两处代码标记（`os/arch/src/lib.rs` 的 `BOOT_IDENTITY_MAP_END`、`os/kernel/src/lib.rs` 的 Step 1–3）口径一致：minimal windows / supervisor-only / DEVICE；正文侧标记设计声明随 Ch4 落，本单元（Ch1–Ch2）尚不可判。
- CE-01: PASS — evidence: 表：代码集 13 个 os/**/*.rs 文件；failures: []；warnings: CE-02、CE-05、CE-06、CE-08（CE-01 不在其中）

SUBAGENT WORK END
