<!-- wf5 {"body_sha": "3a3f03f76936aa2d1930a288478a8a0ef7fc98bd39ac93e2cdd30e9e3c1b4fce", "commit": "0079a2fa9fa2a7033482425310fb6807c6f32cf7", "dispatch": "ses_wf502highecode20design50c503a129ee", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r20-a2ae1c8e/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r20-a2ae1c8e/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r20", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, fact:fact#F3, body-ch12:§2.4, body-ch12:§2.5
- §Ch1. 核心抽象 OK — §Ch2. 四条不变量, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F1, fact:fact#F3, body-ch12:§2.1, body-ch12:§2.2A 两段式布局：unpaged 段与高半段, body-ch12:§2.3, body-ch12:§2.4, body-ch12:§2.5
- §Ch4. 衔接声明 OK — body-ch12:§2.5, body-ch12:§2.8, fact:fact#F2

## Probes
- CE-01: PASS — evidence: 表：failures=[]；warnings=CE-02/CE-05/CE-06/CE-08（机械层结果，未重跑）
- 删法: §Ch3 决策表 M-1–M-11 × 本篇 13 个代码文件 — 逐项核对后没有可整块删除且语义覆盖不减的项：HigherHalf 有 3 个行为不同的实现（另加 mock）与两处泛型调用点，HugePages 有 5 个实现，BootWindows 已取代 CheckedWindows token，BootAlloc 的六个模块级入口各有跨 crate 调用者，均不属单实现/单导入者或单行转发残留。
- 未读懂处: 无
- 回读: 设计正文每个可核对断言（三调用点传平台上限、L0–L10 覆盖与 CI 腿、module_gate 不带 slot、kern_stack_top 派生、init 委托 resume 与 snapshot 三读）都在代码或脚本里找到了一手落点。

SUBAGENT WORK END
