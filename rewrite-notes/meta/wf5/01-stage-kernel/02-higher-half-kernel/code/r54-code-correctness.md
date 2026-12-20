<!-- wf5 {"body_sha": "b54b8f1d7e28f54d14a3b9f13b6c89c71678045bd246810b8ad398ce55cca750", "commit": "3a9c9307f90be5f63afdb2a6cbcaa17f09c63645", "dispatch": "ses_wf502highecode54codec69e3e9e3e316", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r54-1223ca71/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r54-1223ca71/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r54", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

反例: §Ch2 J2 — 试把 `kern_stack_top()`（`kern_virt_base + kern_size`，即 2 MiB 收口后的 `__image_end`）与 L7 的 `kernel_boot_stack_top`（`__bss_end`）当同一个符号：两者相差收口填充，混用会让「栈在末段」与「栈上方是填充」互相矛盾；设计把二者分开陈述，三份 `.ld` 的 `ALIGN(0x200000)` 与 `ASSERT` 也支持这一读法，未构成反例。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§1.2, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5, §Ch2. 四条不变量
- §Ch1. 核心抽象 OK — 依据: §Ch2. 四条不变量, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §02-design.v4, body-ch12:§1.2, body-ch12:§2.2A 两段式布局：unpaged 段与高半段, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 依据: fact:fact#F1, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.5, §Ch2. 四条不变量
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, body-ch12:§2.5, §Ch3. 决策清单

## Probes
- CE-01: PASS — evidence: 表：failures=[]，warnings=[CE-02, CE-05, CE-06, CE-08]（CE-01 未列于失败或警告）
- 回读: 必读 27 项全部读完；12 个 os/**/*.rs 与三份 .ld、check-layout.sh 的数值/次序主张逐条对照，未发现设计-代码冲突。
- 结构判定: Ch1 只作索引、Ch2 按 J1–J4 列判据与失败落点，与代码集一致；Ch4 的 L0–L10、CI 腿与模块门陈述均可在仓库中复核。

SUBAGENT WORK END
