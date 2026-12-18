<!-- wf5 {"body_sha": "7f429a46be103b045859a9aaa8d92e7b36f710ccd8cce1517ce6235cd7883c5d", "commit": "34b7620530a637d57a808faa07773dbb2d41b70a", "dispatch": "ses_wf502highecode02designfb5cdd6ff609", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/qemu-tests/run_all.sh": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r02-8826f1cf/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r02-8826f1cf/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r02", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — §02-design.v4, §Ch1. 核心抽象
- §Ch2. 四条不变量 RESOLVED — F-8b98faf8fc4e — "L5/L7/L9/L10；`*_stack_*` 符号（L10 对应正文 §2.5 的 C 段归属）"
- §Ch3. 决策清单 RESOLVED — F-b3b1f89d69f6 — "`fn kern_stack_top` 与 `boot_validate_and_prepare` 都调用它"
- §Ch4. 衔接声明 OK — §02-design.v4, §Ch1. 核心抽象

## Probes
- CE-01: PASS — evidence: 表：failures: []（代码集 10 个 os/**/*.rs 文件；no_std 边界另自读确认：#![no_std] 在 os/kernel-image/src/{main,gates}.rs，os/arch/src/lib.rs 用 cfg_attr(not(runtime-window), no_std)）
- 删法: 核对 os/arch/src/arch/paging_ext.rs:trait HugePages 与 os/kernel/src/boot/higher_half.rs:trait HigherHalf 的全仓实现点（HugePages：x86_64/arm64/riscv64/mock/SimPaging 五处；HigherHalf：三架构 + mock），都不是单实现+单导入者；os/kernel/src/boot_alloc.rs:init/resume 两入口各有独立调用方（bootface_common::run_self_boot 与 arch_boot_resume_v1），删一条会让另一条路径重发页或跳过已用游标；os/libs/minix-boot/src/kernel_info.rs:derive_kern_stack_top 有 kern_stack_top 与 boot_validate_and_prepare 两个调用点。核对范围：paging_ext.rs、bootface{,_a64,_common}.rs、main.rs、gates.rs、boot_alloc.rs、kernel_info.rs、kernel/src/lib.rs；没有找到可整块删除且语义覆盖不减的间接层。
- 减法棘轮: 设计文档没有 SUBTRACTION-TABLE；以 decision 表 M-1..M-10 作清单逐项对账代码集新增抽象（HugePages、PageSize、BootPageSupport、BootAlloc、CheckedWindows、PlacementPool、SelfBootParams、ModuleReject、PreparedJump），没有发现占位行或「为将来预留」的代码扩展点。
- CE 告警: CE-02/CE-05/CE-06/CE-08 为 REPORT 级（failures 为空），不升级为 finding。

SUBAGENT WORK END
