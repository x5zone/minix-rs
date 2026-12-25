<!-- wf5 {"body_sha": "6c753de55cc48fcdd110d23dc668bb84daf539a9ff3ea39a0e9d56c1346d1aba", "commit": "10a1b87ece9f68b15d254913345f4307122505ba", "dispatch": "ses_wf502highecode65designb9968319bef5", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r65-03bfc8b0/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r65-03bfc8b0/inputs/body-ch12-6b123ce0.md": 1.0}, "role": "design-subtraction", "round": "r65", "rules": "bd09d2a4b7ff84ca", "unit": "code", "upstream": {"body-ch12": "6b123ce08d0fdcdd5e581d07551e318c6b40f058a0bc995a1758b8a055275225", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch4. 衔接声明 — 自举薄壳残留单行转发族：os/kernel-image/src/bootface.rs:fn say 与 os/kernel-image/src/bootface_a64.rs:fn say 都只转调各自导入的 early_console::write_str，os/kernel-image/src/bootface_common.rs 的 pub(crate) use write_hex 是唯一剩余再导出（全仓调用点已核对：say 仅两文件内使用，再导出的 write_hex 仅 bootface.rs 使用） — 最小修法：删两处 fn say，调用点与 run_self_boot 第三参直接传 early_console::write_str；bootface_common 的 write_hex 改为私有导入、bootface.rs 直接导入 kernel_image_gates::write_hex，同步把 Ch4 可见面清单中的 write_hex 去掉 — 依据: §Ch4. 衔接声明

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§1.1, body-ch12:§1.2, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.2A 两段式布局：unpaged 段与高半段, body-ch12:§2.3, body-ch12:§2.4, body-ch12:§2.5, body-ch12:§2.7
- §Ch1. 核心抽象 OK — 依据: §Ch2. 四条不变量, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§1.2, body-ch12:§2.1, body-ch12:§2.3, body-ch12:§2.5, body-ch12:§2.7
- §Ch3. 决策清单 OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.2A 两段式布局：unpaged 段与高半段, body-ch12:§2.4, body-ch12:§2.5, body-ch12:§2.7
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, body-ch12:§2.2, body-ch12:§2.2A 两段式布局：unpaged 段与高半段, body-ch12:§2.5, body-ch12:§2.7, §Ch2. 四条不变量

## Probes
- CE-01: PASS — evidence: 表：failures=[]，freeze_failures=[]（代码集 12 个 os/**/*.rs，CE-01 未列入 failures 或 warnings）
- CE-机械层: warnings 为 CE-02/CE-05/CE-06/CE-08 的报告层候选，failures 与 freeze_failures 均为空。
- 删法: 核对范围为 os/kernel-image/src/{bootface,bootface_a64,bootface_common}.rs 与 gates.rs 的全仓调用点：say 两处单行转发可直接改为 early_console::write_str，write_hex 再导出可直接由 bootface.rs 从 kernel_image_gates 导入，语义覆盖不减（见 Findings 的 P3）；gates 的 module_source_overlaps_kernel 等具名谓词因 host 测试钉契约而保留。
- 结构判定: 设计 v4 的 J1–J4、M-1..M-11 与 [ARCH] 两条均能在代码与上游 fact/body-ch12 中对上，无 P0/P1/P2；仅 §Ch4 一处 P3 记录级转发层。
- 回读: 五处位置逐条对过 Ch1–Ch4 原文、代码锚点（check-layout.sh L0–L10、lib.rs Step1–3、higher_half 三架构、boot_alloc、kernel_info、minix-elf、gates）。

SUBAGENT WORK END
