<!-- wf5 {"body_sha": "b909c665c72415a250ef09389af77c89614fed38cc9fb5051372c2724f97d77e", "commit": "704fc84d3e7bb7637b3a74bf679576c36f90d828", "dispatch": "ses_wf502highecode28design906b984a1f10", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r28-b99be165/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r28-b99be165/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r28", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

删法: os/arch/src/arch/paging_ext.rs:trait HugePages + os/kernel/src/boot/higher_half.rs:trait HigherHalf + os/kernel/src/boot_alloc.rs:BootAlloc 全局门面 + os/kernel/src/lib.rs:fn resume_additive(landmarks) + rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md:§Ch2 两段 [ARCH]（逐族终态：均无可整块删除且语义覆盖不减的一层）— 全仓核对（grep 覆盖 os/，排除 os/target 与 os/tmp）：HugePages 有 x86_64/arm64/riscv64 三个架构实现，另有 MockPaging（arch/paging.rs）与 VM SimPaging 两个测试/仿真实现，导入者十余处；HigherHalf 有三个架构实现加 MockHigherHalf（lib.rs:6178）。两者都不满足「单实现 + 单导入者」，内联判据不成立。BootAlloc 的六个自由函数（boot_pt_alloc / init_boot_pt_alloc / boot_alloc_region / boot_alloc_used_bytes / boot_alloc_next / resume_boot_pt_alloc）是私有静态 BOOT_ALLOC 的唯一门面，其中 boot_pt_alloc 还作为函数指针注册给 pt_alloc（lib.rs:908），删掉只能把静态暴露给全仓，不是减法。resume_additive 的 landmarks 只有 aarch64 一处 Some((stage, done))，改成具名 struct 只防日志串对调，无可观察行为差异，不构成 A/B 风险。§Ch2 两段 [ARCH] 与 Ch3 M-11 的理由同义，但前者是不变量章节里的偏离声明、后者是决策记录，删除会失去 J3 处的上下文；M-11 与代码注释已保存同一口径，故判为有意分层重复，不升 finding。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照: fact:fact#F1, fact:fact#F3, body-ch12:§2.1, body-ch12:§2.4
- §Ch1. 核心抽象 OK — 对照: §02-design.v4, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 对照: fact:fact#F1, fact:fact#F3, body-ch12:§1.2, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 对照: fact:fact#F4, body-ch12:§2.2A, body-ch12:§2.5
- §Ch4. 衔接声明 OK — 对照: body-ch12:§1.3, body-ch12:§2.8

## Probes
- CE-01: PASS — evidence: 表：failures 为空，代码集 12 个 os/**/*.rs 文件
- CE-03: PASS — evidence: 表：failures 为空（未出现在 warnings）
- CE-04: PASS — evidence: 表：failures 为空（未出现在 warnings）
- CE-06: 表 warning（REPORT）；人工核对结论：两个 pub trait 都有 ≥3 个实现，无单实现待内联项，见上「删法」。
- CE-08: 表 REPORT；测试有效性归 test-audit 轴，本报告不判，不产生 finding。
- 减法棘轮: 本轮设计文档没有 `## SUBTRACTION-TABLE` 数据行（S06-11 的表格在 design-review 报告里），无行可对账；代码集仅有 HugePages、HigherHalf 两个 pub trait，均非单实现，也没有占位行或漏记的新增间接层。
- [ARCH] 三处: 设计 Ch2/M-11 与 os/kernel/src/lib.rs:1020-1021 的标记口径一致；正文 Ch1–Ch2 尚未写 Rust 设计章（Ch4），按 code-review 的第 5–6 步规则文档-代码同步门暂不适用，不是缺失。
- 必读覆盖: 27/27 项（去重 26 个文件）全部读完，无截断。
- 未读懂处: 无。

SUBAGENT WORK END
