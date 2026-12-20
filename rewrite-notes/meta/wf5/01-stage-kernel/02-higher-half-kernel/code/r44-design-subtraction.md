<!-- wf5 {"body_sha": "31f9f581d33b3eb612bbcfc7724e292a3df316466ed22b576482c8b0546609e7", "commit": "d32fef51b239ce462495f45f3e5d0dca46f8bf78", "dispatch": "ses_wf502highecode44design797873931400", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r44-ff71f5f0/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r44-ff71f5f0/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r44", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, body-ch12:§2.1
- §Ch1. 核心抽象 OK — §02-design.v4, §Ch2. 四条不变量, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §02-design.v4, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — §02-design.v4, §Ch2. 四条不变量, body-ch12:§2.2, body-ch12:§2.4, body-ch12:§2.5
- §Ch4. 衔接声明 OK — §02-design.v4, §Ch1. 核心抽象, body-ch12:§1.3, body-ch12:§2.2A

## Probes
- 删法: §Ch3 的 M-1…M-11 与 os/arch/src/arch/paging_ext.rs:trait HugePages、os/kernel/src/boot/higher_half.rs:trait HigherHalf、os/kernel/src/boot_alloc.rs:fn boot_pt_alloc 家族、os/kernel-image/src/bootface_common.rs:struct PlacementPool 逐项问过「能否整块删」——无可删项：HugePages 有 5 个实现（x86_64/arm64/riscv64/MockPaging/SimPaging），HigherHalf 有 3 个生产实现 + mock，均不满足「单实现 + 单导入者」；boot_pt_alloc 是 pt_alloc::register 需要的 fn item；PlacementPool 字段按职责分组、防三地址位置互换。
- 减法棘轮: 本轮报告模板不含 SUBTRACTION-TABLE；设计本轮无新增抽象（M-1…M-11 全部「相对上轮无变化」），新增项按 M-5/M-8 与 PageSize/BootPageSupport 手工清点，均有 ≥2 实现或封住可命名非法态，无占位行。
- [ARCH] 三处: M-11 的设计两行与 os/kernel/src/lib.rs Step 1/2 的两处注释口径一致；FW_PAYLOAD 自举形的 [ARCH] 由 01 篇 §3.7 承接（代码注释指路），Ch3–Ch4 正式文档尚未撰写，按第 5–6 步文档-代码同步门不适用。

SUBAGENT WORK END
