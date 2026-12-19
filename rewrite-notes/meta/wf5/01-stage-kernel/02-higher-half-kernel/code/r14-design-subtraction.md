<!-- wf5 {"body_sha": "d02365abb05af78c0aa32be2ea86dcdcd1ca9c485b1b0c51708f3fa98a60f535", "commit": "6b8bf9b4ce08b7c9507e685b18d0a458616147e2", "dispatch": "ses_wf502highecode14design5c8119fff462", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r14-4cbdad99/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r14-4cbdad99/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r14", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch4. 衔接声明 — L9 的链接期 ASSERT 在三份 `.ld` 里都有（`aarch64.ld`/`riscv64.ld` 减去 `KERNEL_VIRT_BASE`，`x86_64.ld` 减去 `KERNEL_HIGH_BASE + KERNEL_PHYS_BASE`），Ch4 只写「`x86_64.ld` 的 ASSERT 只是链接期上界兜底」，与 §Ch2 的「三份 `.ld` 的 ASSERT」口径不一致，读者会以为另外两份没有上界兜底 — 把该括注改成「三份 `.ld` 的 ASSERT 只是链接期上界兜底」 — 依据: §Ch2. 四条不变量

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单、§Ch4. 衔接声明、fact:fact#F1、body-ch12:§1.1
- §Ch1. 核心抽象 OK — 对照 §02-design.v4、§Ch2. 四条不变量、body-ch12:§1.1
- §Ch2. 四条不变量 OK — 对照 §02-design.v4、§Ch3. 决策清单、fact:fact#F1、fact:fact#F3、body-ch12:§1.2、body-ch12:§2.4
- §Ch3. 决策清单 OK — 对照 §Ch2. 四条不变量、fact:fact#F1、fact:fact#F2、fact:fact#F4、body-ch12:§2.8
- §Ch4. 衔接声明 OK — 对照 §Ch2. 四条不变量、§Ch3. 决策清单、body-ch12:§1.3、body-ch12:§2.8

## Probes
- CE-01: PASS — evidence: 表：failures=[]，freeze_failures=[]（代码集 13 个 os/**/*.rs；warnings 为 CE-02/CE-05/CE-06/CE-08，非 FAIL 行）
- 删法: §Ch2/§Ch3 声明的 `HugePages` 与 `HigherHalf` 两个 trait 都不能整块删：`HugePages` 有 x86_64/arm64/riscv64/mock/SimPaging 五个实现，`HigherHalf` 有三架构 + mock；`BootWindows` 三个调用点各构造一次，删掉它只会把同一算术抄回调用点。
- 减法棘轮: 设计没有 `## SUBTRACTION-TABLE`；本轮设计不新增 trait/newtype/间接层（M-1..M-11 都是既有结构的决策），数据行为 0，0 = 0，无占位行。
- 族级终态: 已核代码集——`HugePages` 5 个实现，`HigherHalf` 4 个（三架构 + mock）；`PageSize::try_as_usize` 在三份 arch paging 有生产读者，`PageSupport::supported()` 在 boot_dm/boot_policy 有生产读者；本篇代码集里没有 TODO/FIXME/unimplemented 命中。
- ARCH 三处: 设计 §Ch2 本段 + 代码 `os/arch/src/lib.rs:BOOT_IDENTITY_MAP_END`、`os/kernel/src/lib.rs` Step 1–3 的口径一致（minimal windows / supervisor-only / DEVICE）；body-ch12 当前没有 [ARCH] 标记，设计已写明随 Ch4 落。
- 回读: §Ch2 J2 的「栈在末段」由 L7（boot stack 在末段内、64 KiB 向下）与 `kern_stack_top = kern_virt_base + kern_size`（M-4）分别覆盖，两者是不同栈，无冲突。

SUBAGENT WORK END
