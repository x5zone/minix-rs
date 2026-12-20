<!-- wf5 {"body_sha": "277d497a7065623d96ca930c36c7ff976841503e2ed37993b48c30223400991f", "commit": "fd00a6259a1fa61cc3deaa3cdedf20bfc8f28fc9", "dispatch": "ses_wf502highecode39designf38501f697df", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r39-43522d71/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r39-43522d71/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r39", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

（无）

- 删法: os/kernel/src/lib.rs:MAX_BOOT_WINDOWS → 取 BOOT_WINDOW_FLOOR（x86_64/aarch64 为 171，riscv64 为 27，均按固定生产者推导）；语义覆盖不减：floor 已含 shim 窗口、内核/根/池/arena、12 个模块、平台源与 ACPI 链（144）、设备窗口、直接入口栈窗口与 x86 低 2 MiB 窗口，当前 9 槽余量没有消费者；收窄后新增窗口会先撞编译期断言而不是静默吃余量。

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, body-ch12:§1.1, fact:fact#F1
- §Ch1. 核心抽象 OK — 对照 §02-design.v4, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 对照 §02-design.v4, body-ch12:§1.2, fact:fact#F3, fact:fact#F4
- §Ch3. 决策清单 OK — 对照 §02-design.v4, body-ch12:§2.1, body-ch12:§2.2, fact:fact#F1, fact:fact#F2
- §Ch4. 衔接声明 OK — 对照 §02-design.v4, body-ch12:§1.3

## Probes

- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs，failures 为空；warnings 仅 CE-02/CE-05/CE-06/CE-08（人工判据）
- 抽象必要性: HugePages 有 5 个实现（x86_64/arm64/riscv64/SimPaging/MockPaging）且调用点真实，HigherHalf 有 3 个架构实现 + MockHigherHalf，均不满足「单实现 + 单导入者」的内联判据；PageSize 在构造期封住非 2 的幂与小于 4 KiB 的非法尺寸，try_as_usize 保留可失败的窄化。
- 族级终态: 在 12 个代码集文件上执行 impl.*Deref 与 fn *(&self) 扫描：无 Deref/DerefMut；转发族逐层核到终态（arch_boot_resume_high_half→resume_additive、resume_after_v1_decode→resume_additive、store_kernel_info/store_boot_report→land_and_store、KernelInfo/BootReport 校验→validate_view、PageSize::try_from_usize→try_from_bytes），各层都有独立调用点或测试钉住，未发现只报最外层的情况。
- 教学概念账: 设计引入 J1–J4、Step 1/2/2b/2c/3、L0–L10、M-1..M-11；每个编号都在正文、check-layout.sh 或 decision 表内有定义与消费者，没有孤立新词，也没有能用既有概念替代的命名。
- 减法棘轮: 02-design.v4 没有 ## SUBTRACTION-TABLE 节；以 decision 表 M-1..M-11 代行台账，代码集里的抽象逐项有决策支撑（M-1..M-11 对应 AT、三份链接脚本、ELF 解析、栈顶派生、HugePages、KERN_SIZE 收口、additive resume、HigherHalf、riscv delta、分配器换手、Step 1 窗口），未见占位行或无决策支撑的新 trait/newtype。
- 回读: Ch2 的 J1–J4 与 check-layout.sh 的 L0–L10 逐项对应：J1→L3c/L4，J2→L5/L7/L9/L10，J3→builder_enables_paging_last_and_rejects_later_maps，J4→三份入口 asm 加 qemu_test 的 SP/PC/FP 断言；无断链。
- 结构判定: Ch1 只作索引、Ch2 承载不变量、Ch3 记录决策、Ch4 声明边界；四节没有重复的表，符合设计正文点到为止的最小编排。
- 可删项: os/arch/src/arch/paging_ext.rs 模块头「# Future extensions」段（clear_dirty 等计划）没有 owner；os/kernel/src/lib.rs:arch_boot_resume_high_half 是单调用点 delegate，可并入 resume_after_v1_decode 的 aarch64 分支；两者都不改变语义，仅作记录。

SUBAGENT WORK END
