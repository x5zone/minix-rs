<!-- wf5 {"body_sha": "04f6420961a9726b1a0b9b23c81854551b2f43deb53750dd9a61a3c2fd59f393", "commit": "bf73c29eced7cce66ffb9b6924aea82aa35438de", "dispatch": "ses_wf502highecode26designa5857ad1a6e9", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r26-d6f18702/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r26-d6f18702/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r26", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch3. 决策清单 — M-2 的三份明文链接脚本之外，镜像基址还有一份无对账的副本：`KERN_PHYS_BASE`/`KERN_VIRT_BASE` 同时写在 `riscv64.ld`/`aarch64.ld`、`bootface.rs`/`bootface_a64.rs` 与 `check-layout.sh` 的 `arch_expect` 表里，而 L0 只核对 .ld 与表，`bootface_span_literals_are_pinned` 只钉 `KERN_SIZE`/`BUMP_SIZE`，bootface 的副本无任何校验，基址写低时 `module_dest_ok` 会按错误的内核跨度放行模块页并静默覆盖运行中的镜像 — 把两个 bootface 文件的 `KERN_PHYS_BASE`/`KERN_VIRT_BASE` 并入 L0 对账，或扩展现有宿主测试逐值与 .ld 的解析结果比对 — 依据: §Ch3. 决策清单

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch1. 核心抽象 OK — 依据: §02-design.v4, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 依据: fact:fact#F1, fact:fact#F4, body-ch12:§2.2A, body-ch12:§2.5
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, body-ch12:§2.3

## Probes
- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs 文件，`failures` 为空（`warnings` 仅 CE-02/CE-05/CE-06/CE-08，无 FAIL 行）
- 删法: §Ch3 M-2 的第三份基址副本可删：把 `bootface.rs`/`bootface_a64.rs` 的 `KERN_PHYS_BASE`/`KERN_VIRT_BASE` 并入 check-layout L0 的对账（或宿主 pin 测试）后，裸字面量不再是无对账副本，语义覆盖不减。
- 结构判定: 核对 12 个代码文件的 trait/newtype/间接层：`HigherHalf` 有 3 个生产实现、`HugePages` 有 4 个实现（SimPaging/Riscv64/X86_64/AArch64），无单实现加单导入者的 trait；可整块删的候选只有上面 P3 的基址副本。
- 族级终态: 代码集没有 Deref/DerefMut/AsRef/From 转发族；`PageSupport`/`BootPageSupport` 的访问器都是普通字段读取，没有多层包装链。

SUBAGENT WORK END
