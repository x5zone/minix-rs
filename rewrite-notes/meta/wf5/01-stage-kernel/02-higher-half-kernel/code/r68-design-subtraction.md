<!-- wf5 {"body_sha": "a743c133aa33c2a3981454f35210cd6f2ff941eaae33edbf1fa4cf68d551de98", "commit": "f6570f07538994ee0a25b250815f092f5876f233", "dispatch": "ses_wf502highecode68design80cfd1447bfe", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r68-28c31310/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r68-28c31310/inputs/body-ch12-6b123ce0.md": 1.0}, "role": "design-subtraction", "round": "r68", "rules": "bd09d2a4b7ff84ca", "unit": "code", "upstream": {"body-ch12": "6b123ce08d0fdcdd5e581d07551e318c6b40f058a0bc995a1758b8a055275225", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch4. 衔接声明 — `kernel_image_gates::module_table_ok(entries, required)` 只是 `entries >= required` 的单行转发包装，唯一生产调用点 `place_modules` 恒把 `required` 传为 `NR_BOOT_MODULES`，单测也只重复验证 `>=` 运算符本身；删掉该函数与单测、在 `place_modules` 直接判 `entries.len() < NR_BOOT_MODULES`，语义覆盖不减 — 删除 `os/kernel-image/src/gates.rs` 的 `module_table_ok` 及其单测，`os/kernel-image/src/bootface_common.rs` 改为直接比较，并把 §Ch4「表项数由 `module_table_ok` 单独判」改为「表项数在 `place_modules` 内直接比较」 — 依据: §Ch4. 衔接声明
删法: §Ch4 衔接声明 — 删除 `module_table_ok` 单行比较包装，由 `place_modules` 直接比较 `entries.len()` 与 `NR_BOOT_MODULES`；其余认领抽象（`HugePages`、`HigherHalf`、`PageSize`、`BootPageSupport`、`PlacementPool`、`BootWindows`、`BootAlloc`）逐项核过：前两者有多个架构实现与测试替身，`PageSize` 封住非法页大小，其余各有真实调用点或封住非法态，未发现可整块删除项。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch2. 四条不变量, §Ch3. 决策清单
- §Ch1. 核心抽象 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量
- §Ch2. 四条不变量 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch3. 决策清单
- §Ch3. 决策清单 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch4. 衔接声明
- §Ch4. 衔接声明 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch3. 决策清单

## Probes
- 删法探针: 逐层核对代码集新增/保留抽象：`HugePages` 与 `HigherHalf` 均有 x86_64、aarch64、riscv64 实现与 Mock，删除会迫使三架构各写分支；`PageSize` 封住非 2 的幂与小于 4 KiB 的页大小；`BootWindows`/`BootAlloc`/`PlacementPool`/`BootPageSupport` 均有真实调用点且封装不变量；唯一可整块删的是 `module_table_ok` 单行比较包装。
- 抽象对账: 本单元认领的 trait、newtype 与间接层数量与 decision 表 M-1 至 M-11 逐项吻合；`module_table_ok` 不在 decision 表内，属 gates 库里的单行转发，按 D 类记 P3。
- 三处一致: 两条 [ARCH]（boot 最小恒等窗口、Step 1 supervisor-only 且仅设备窗口 DEVICE）在 design.v4 Ch2、正式文档 §3/§4 与 `os/kernel/src/lib.rs` Step 1 注释中口径一致；M-3 的 `segment_iter` 行为偏离已在 decision 表 M-3 以重设计档说明 C 锚点、理由与否决备选。
- 设计-代码: 逐条核过 BootWindows::check 首句预检与三个构建调用点、三份 .ld 的 AT/ALIGN/ASSERT 与 check-layout L9、span_overlaps 空区间与溢出、land_and_store 同址跳过与原始指针写入、kmain_verify 三架构 SP 判据、HigherHalf Safety 栈顶对齐前置条件，均与冻结代码一致。
- 核对范围: 覆盖 paging_ext.rs、boot_alloc.rs、kernel_info.rs、minix-elf、kernel-image 全部必读源码与三份链接脚本、check-layout.sh，以及 C 侧 kernel.lds、loadfile_elf32.c、pg_utils.c、pre_init.c、head.S、mpx.S 的相应事实。

SUBAGENT WORK END
