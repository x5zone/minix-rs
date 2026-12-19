<!-- wf5 {"body_sha": "dce1e1eeac914cea85dbf2c7dcbf9b056619603e4bee395125d311aadf5f8f4b", "commit": "475b7f49cffcfb0ef97922c520a0b7ca8bd87ba3", "dispatch": "ses_wf502highecode16designd6b1928200f8", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r16-354435eb/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r16-354435eb/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r16", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P3] §Ch3. 决策清单 — os/kernel/src/arch/riscv64/higher_half.rs:jump_to_kmain 的 16 字节对齐有三层实现：boot_validate_and_prepare 的前置断言、jump_to_kmain 里的 assert_eq!(stack_top.0 & 0xF, 0)（release 也生效），以及 asm 里的 "li t0, -16" + "and sp, sp, t0"；前两层成立后 asm 掩码对同一个值是恒等操作（同族三层残留，终态只留诊断层） — 删掉 asm 的这两条，保留两处 assert；SP 对齐由断言保证，语义覆盖不减 — 依据: §Ch3. 决策清单（M-9）

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — §Ch2. 四条不变量, body-ch12:§1.1
- §Ch2. 四条不变量 OK — fact:fact#F1, fact:fact#F3, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F1, fact:fact#F2, fact:fact#F4, body-ch12:§2.2, body-ch12:§2.3
- §Ch4. 衔接声明 OK — body-ch12:§1.3, body-ch12:§2.2A 两段式布局：unpaged 段与高半段, body-ch12:§2.5

## Probes

- CE-01: PASS — evidence: 表：failures: []（代码集 13 个 os/**/*.rs 文件；warnings 仅 CE-02/CE-05/CE-06/CE-08 的语义复核项，无 FAIL）
- 删法: 对 13 文件代码集逐项问「整块删」：HigherHalf（3 个生产实现 + mock）、HugePages（x86/arm/riscv/mock/vm-sim 多实现）、PageSize/BootPageSupport/BootWindows/BootAlloc/snapshot/derive_kern_stack_top/land_slice 均有 ≥2 调用点或封住可命名非法态，判不可删；无 Deref/as_report/单行转发族（rg -n 'impl.*Deref|fn [a-z_]+\(&self\)' 代码集核对）；唯一可删层是 riscv 对齐掩码（见 Findings）。
- [ARCH] 核对: 设计 M-11 与两处代码标记（os/arch/src/lib.rs:BOOT_IDENTITY_MAP_END、os/kernel/src/lib.rs Step 1–3）口径一致（最小恒等窗口 + supervisor-only/DEVICE）；正文 Ch4 的 02 对照已有 [ARCH] 标记，按设计声明由它落地。
- 减法棘轮: 02-design.v4 的 decision delta 全部为「相对上轮无变化」，本轮没有新增 trait/newtype/间接层；SUBTRACTION-TABLE 为空集（0 行），无占位行、无漏记。
- 未读懂处: 无（28 项必读全部读完，覆盖 100%；os/kernel/src/lib.rs 7444 行分 8 段、kernel_info.rs 1594 行分 2 段、minix-elf 1243 行分 2 段）。

SUBAGENT WORK END
