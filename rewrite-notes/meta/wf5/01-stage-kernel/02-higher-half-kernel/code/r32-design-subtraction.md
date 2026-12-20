<!-- wf5 {"body_sha": "2a8ecea7cbe0ff572e972227223ee8145534ccbe82dfbf031036ef0ec6799fea", "commit": "a36b8bc5f85e3bbf3a90ac9dd24dcb2ab63edff4", "dispatch": "ses_wf502highecode32design513f8562a17c", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r32-28e84746/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r32-28e84746/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r32", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1
- §Ch1. 核心抽象 OK — 依据: body-ch12:§1, body-ch12:§1.1, §Ch2. 四条不变量
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F3, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 依据: fact:fact#F1, fact:fact#F4, body-ch12:§2.2, body-ch12:§2.4, body-ch12:§2.5
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, body-ch12:§2.2, body-ch12:§2.5

## Probes
- CE-01: PASS — evidence: 表：failures []（代码集 12 个 os/**/*.rs；CE-01/CE-03/CE-04 机械层无失败，warnings 只有 CE-02/CE-05/CE-06/CE-08）
- 删法: 全量核对本单元代码集（paging_ext.rs、kernel-image 的源与三份 .ld、boot_alloc.rs、boot/higher_half.rs、riscv64/higher_half.rs、kernel_info.rs、minix-elf/lib.rs、kernel/lib.rs）：未发现可以整块删除而语义覆盖不减的层；CheckedWindows token 已删除（os/ 无残留引用），HugePages 有 4 个实现、HigherHalf 有 3 个架构实现加 mock，BootWindows 只有一份固定容量表；对 Deref/单行转发家族做了扫描，没有需要合并的成族残留。
- 结构判定: J1–J4 的时刻/判据/失败落点与 body-ch12 §1.2、§2.1、§2.3–§2.5 一一对应；[ARCH] 两处在正文 §4.3（第 1406 行）、设计 Ch2 与 M-11、代码 lib.rs:1020-1021 与 arch/src/lib.rs:221-222 三处口径一致。

SUBAGENT WORK END
