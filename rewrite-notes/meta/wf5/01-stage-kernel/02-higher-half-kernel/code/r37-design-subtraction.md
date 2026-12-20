<!-- wf5 {"body_sha": "0c1d659733de06e8cda1315ed0025112766a03b4ee7b4c94d40c50db2400540f", "commit": "321d0d67e5808a51d50f5a9c5c66a8e5e30107e8", "dispatch": "ses_wf502highecode37design0d0698109de6", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r37-42f3c837/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r37-42f3c837/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r37", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — fact:fact#F1, fact:fact#F3, body-ch12:§1.1, body-ch12:§2.4, §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch1. 核心抽象 OK — §Ch2. 四条不变量, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F1, fact:fact#F4, body-ch12:§2.2, body-ch12:§2.3, body-ch12:§2.4
- §Ch4. 衔接声明 OK — body-ch12:§1.3, body-ch12:§2.2A, body-ch12:§2.8, §Ch2. 四条不变量

## Probes
- CE-01: PASS — evidence: 表：failures=[]（warnings 只列 CE-02/CE-05/CE-06/CE-08，不含 CE-01）
- 删法: §Ch3 决策清单 / os/arch/src/arch/paging_ext.rs:trait HugePages / os/kernel/src/boot/higher_half.rs:trait HigherHalf / os/kernel/src/boot_alloc.rs:BootAlloc — 核到 HugePages 有 5 个实现、HigherHalf 有 4 个实现，均非「单实现+单导入者」；无 Deref/DerefMut/as_report 残留；BootAlloc 的 6 个单行转发是全局单例与 pt_alloc 函数指针注册的必要封装，删掉只会逼调用方直接碰静态；PreparedJump/PlacementPool/SelfBootParams 封住同型 u64 换位，删掉退回裸参数；未找到「整块删掉后语义覆盖不减」的抽象。
- 结构判定: Ch3 的 11 条决策逐条对上代码落点（M-4 → derive_kern_stack_top 的两个调用方；M-5 → HugePages 含 split_huge；M-7 → resume_additive 单个 landmarks 参数；M-10 → init 委托 resume 且 region/used_bytes/alloc 共用 snapshot）。
- 教学概念账: J1–J4 与 M-1..M-11 都是可交叉引用的判据名；PageSize/PageSupport/BootPageSupport 各封住一类可命名的错配（字节 vs 页数、尺寸与能力、快照与架构常量），未发现能用既有概念替换的多余名。

SUBAGENT WORK END
