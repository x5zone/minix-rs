<!-- wf5 {"body_sha": "ebf976b91b42bab40bb71dc1c8be79f1327ae2a3cc0fa3cadef487abf08a66a5", "commit": "44e3ebf470c4c12c463755f99dd788fb873cac5c", "dispatch": "ses_wf502highecode18designa0a8af32102c", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r18-374d529c/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r18-374d529c/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r18", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §Ch2. 四条不变量 — J2 把「栈落 .bss 中间」列为失败落点，但 L7 只验 64 KiB 跨距与栈区间落在末段内，栈上方若仍有其他 .bss 数据仍判 PASS，而 kmain 的 SP 取自镜像尾 kern_stack_top（即 __image_end），会向下覆盖这些数据。 — 在 check-layout.sh 的 L7 增加断言 kernel_boot_stack_top == __bss_end（三架构同判，两个符号都已由 nm 取出），并把 J2 判据列改写为「栈在 .bss 尾部、其上是 2 MiB 对齐填充」。 — 依据: §Ch2. 四条不变量, body-ch12:§2.5

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — §02-design.v4, §Ch1. 核心抽象, body-ch12:§1
- §Ch2. 四条不变量 OPEN — 依据: §Ch2. 四条不变量
- §Ch3. 决策清单 OK — §02-design.v4, §Ch3. 决策清单, fact:fact#F1
- §Ch4. 衔接声明 OK — §02-design.v4, §Ch4. 衔接声明, body-ch12:§2.3

## Probes
- 删法: 逐层核对 §02-design.v4 的 M-1..M-11 与全部代码集：HugePages 有 5 个实现（x86_64/arm64/riscv64/SimPaging/MockPaging）、HigherHalf 有 3 个生产实现加 1 个 mock，均非单实现单导入者；BootAlloc::init 是 resume 的唯一别名且 M-10 已记录；无对称 newtype、无提前扩展点、无过渡实现；未发现可整块删除且语义覆盖不减的层。
- 减法棘轮: 02-design.v4 没有 ## SUBTRACTION-TABLE 段；本篇新增抽象（PageSize、BootPageSupport、BootWindows、HigherHalf、BootAlloc）在 M-5/M-6/M-8/M-10 各有落点与理由，文档内没有可对账的棘轮表。
- ARCH 三处: Step 1 的偏离已在设计（Ch2 段）与两处代码（os/arch/src/lib.rs、os/kernel/src/lib.rs）标注；正文侧按设计声明待 Ch4，不在本轮输入内。
- CE 机械层: 引擎表 failures 为空；warning 为 CE-02/CE-05/CE-06/CE-08，属 design-review 的语义判定，本角色未重跑 code-excellence 工具。

SUBAGENT WORK END
