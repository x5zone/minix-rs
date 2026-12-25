<!-- wf5 {"body_sha": "2e8f70b0b9dbb24ec66bc66737b1076cb20446ebe11bc8595e710b20fdefca6b", "commit": "4baec1d012f8cf8e4029dde9939f13e8fef8f9df", "dispatch": "ses_wf502highecode73codec9895b9ec1fd7", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r73-bcc86acc/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r73-bcc86acc/inputs/body-ch12-077d9adc.md": 1.0}, "role": "code-correctness", "round": "r73", "rules": "bd09d2a4b7ff84ca", "unit": "code", "upstream": {"body-ch12": "077d9adce7c1aba6efb168d022d9a9c9fc51005a1c43b6c22dffb94e59a5eefb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §Ch4. 衔接声明 — store_kernel_info 的模块名池重叠检查只覆盖前 min(len,15) 字节，首 15 字节落在 BOOT_MODULE_NAME_STORE 之外而尾部越入池内的 &'static str 会通过检查，随后写池与仍在借用的 &str 尾部别名（UB），与“只通过原始指针写入不相交的目标”不符 — 在 os/kernel/src/lib.rs:land_and_store 把名字重叠断言从 bytes_overlap(bytes.as_ptr(), n, ...) 改为按 bytes.len() 全长检查 — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch4. 衔接声明

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, fact:fact#F3, fact:fact#F4
- §Ch1. 核心抽象 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象, body-ch12:§1.2
- §Ch2. 四条不变量 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量, fact:fact#F1, fact:fact#F3, body-ch12:§2.3, body-ch12:§2.5
- §Ch3. 决策清单 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch3. 决策清单, fact:fact#F1, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2
- §Ch4. 衔接声明 OPEN — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch4. 衔接声明

## Probes
- CE-01: PASS — evidence: 表：failures=[]，代码集：12 个 os/**/*.rs 文件；warnings: CE-02/CE-05/CE-06/CE-08；freeze_failures=[]
- 反例: §Ch2 / os/kernel-image/check-layout.sh:L9 — 尝试以“跨距缩到 2 MiB 仍满足 L5 对齐”反证 L9，核对 L9 要求实测跨距恰等于 bootface_common::KERN_SIZE、三份 .ld 的 ASSERT 仅作上界兜底后反例不成立。
- 范围: 12 个 os/**/*.rs、三份 .ld、build.rs、check-layout.sh、Cargo.toml 全文已读，并对照 fact:fact#F1–F4 与 body-ch12 §1–§2.8；唯一发现为 §Ch4 的 P2。

SUBAGENT WORK END
