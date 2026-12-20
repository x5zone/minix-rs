<!-- wf5 {"body_sha": "d91bea1737c912f522651db99a0af02860ac859379c00e17f2a4df8c2d6d12a5", "commit": "45b854f51bdc3c8a3f2028131317a7a925b1e8af", "dispatch": "ses_wf502highecode35design7b8f09f236a6", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r35-be1f5aac/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r35-be1f5aac/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r35", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

（无）

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量
- §Ch2. 四条不变量 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch3. 决策清单, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量, body-ch12:§2.2, body-ch12:§2.3
- §Ch4. 衔接声明 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量, body-ch12:§2.5

## Probes

- CE-01: PASS — evidence: 表：failures 为空（无 CE-01 失败项；warnings 为 CE-02/CE-05/CE-06/CE-08，CE-08 为 REPORT）
- 删法: os/kernel/src/boot_alloc.rs:BootAlloc::init → 调用点直接写 resume(base, base, end)；语义覆盖不减（同一条 is_consistent 断言与同一个游标），但「首次初始化」与「跨镜像续游标」两个入口的语义区分会消失，故保留。
- 核对范围: HugePages 有 4 个实现、HigherHalf 有 3 个生产实现加 1 个测试替身，都不满足「单实现 + 单导入者」的内联判据；PageSupport 由 boot_policy.rs 与 boot_dm.rs 两处具名消费，删成 (PageSize, bool) 元组只会丢字段语义；对本单元代码集跑 rg 'impl.*Deref|fn [a-z_]+\(&self\)'，代码集内没有 Deref/DerefMut 转发层。
- 哨兵核对: BootWindows 的 EMPTY_PHYS_RANGE 与 CURRENT_ROOT_PHYS 的 ROOT_PHYS_UNSET 都是私有填充/哨兵值，分别被 as_slice() 的长度切片和 current_root_phys() 的 Option 返回挡在接口内；换成 Option 需要 MaybeUninit 或额外分支，语义覆盖不减但复杂度上升，故保留。
- 减法棘轮: 代码集里的抽象（PageSize、PageSupport、BootPageSupport、PreparedJump、PlacementPool、BootWindows）逐项都有真实消费者或明确的可读性收益，无占位行、无 TODO/FIXME、无注释掉的实现。

SUBAGENT WORK END
