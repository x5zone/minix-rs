<!-- wf5 {"body_sha": "7787884d58edf558897d2eb711e8f8fcf782fb95e15879d1f4494b32bb16fe66", "commit": "05903c3e1e41bdda17ff188e7c9586d55e7157e3", "dispatch": "ses_wf502highecode12codecee9dd82a59be", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r12-1fab3f49/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r12-1fab3f49/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r12", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P1] §Ch4. 衔接声明 — 「L9 跨距对 `KERN_SIZE`，x86_64 不判该行、由 `x86_64.ld` 的 ASSERT 上界覆盖」与现状不符：`check_arch` 对三个架构（含 x86_64）无条件执行 L9（末段 VMA+memsz 减首段 VMA，与 `bootface_common::KERN_SIZE` 字面量比较），CI 的 kernel-layout-assertions 腿注释也写明 L9 在每次 kernel-image 变更时跑；`x86_64.ld` 的 ASSERT 只是上界兜底，不能替代该判据 — 最小修法：改为「L9 三架构同判，x86_64 另有 `x86_64.ld` 的 ASSERT 上界兜底」，或删掉「x86_64 不判该行」半句 — 依据: §Ch4. 衔接声明
反例: os/kernel-image/check-layout.sh:check_arch（L9 段）— 三架构同判 L9，x86_64 没有豁免分支；核对范围覆盖 J1–J4、Ch3 M-1..M-11 与 Ch4 全部断言的代码落点（三份 .ld、check-layout.sh、boot_alloc、higher_half、kernel_info、minix-elf）。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OPEN — F-411d49a0baff
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OPEN — F-bd8404c798cc
- §Ch1. 核心抽象 OK — 对照 §02-design.v4、§Ch1. 核心抽象、body-ch12:§1.1、body-ch12:§1.2
- §Ch2. 四条不变量 OK — 对照 §02-design.v4、§Ch2. 四条不变量、body-ch12:§2.4、body-ch12:§2.5、fact:fact#F1
- §Ch3. 决策清单 OK — 对照 §02-design.v4、§Ch3. 决策清单、fact:fact#F1、fact:fact#F4
- §Ch4. 衔接声明 OPEN — 依据: §Ch4. 衔接声明

## Probes
- CE-01: PASS — evidence: 表：failures 为空、freeze_failures 为空；代码集 13 个 os/**/*.rs 文件
- CE 警告: CE-02、CE-05、CE-06、CE-08 是表内 warnings（非 FAIL），其语义判定归 design-review
- 回读: os/kernel/src/lib.rs 7504 行分七段读全；kernel_info.rs 1593 行、minix-elf/src/lib.rs 1243 行分段读全；其余必读文件整份读全
- 未结说明: F-bd8404c798cc 列举的五处与中文注释已清；残留的台账编号/修复史类问题与 F-411d49a0baff 同源（例：os/kernel/src/lib.rs:5088 的 `S-8`、:2976 的 `gh53/58`、:3548 的「Correction: the original implementation …」）

SUBAGENT WORK END
