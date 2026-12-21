<!-- wf5 {"body_sha": "77efb61cd7e588d76e4952c9fdd3ed5c29fd9da3ed0657c895f4453a3b8e653a", "commit": "9c748492096a93b2f7e964abc51946bfbeb6e7d8", "dispatch": "ses_wf502highecode61codec152492417995", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r61-9ddc806d/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r61-9ddc806d/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r61", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §Ch3. 决策清单 — os/kernel/src/arch/riscv64/higher_half.rs 的模块文档仍写「Assert the stack top is 16-byte aligned」，而 jump_to_kmain 只是从 kinfo 取栈顶后直接 `mv sp`，没有任何断言（函数内注释也承认对齐由 boot validation 保证）；这与 M-8 行「16 字节对齐只在 boot_validate_and_prepare 预检」矛盾，绕过预检直接调用的代码会在 kmain 入口拿到未对齐 SP，违反 RISC-V ABI 并可能让后续向量指令 fault — 删除该条或改为「栈顶已由 boot_validate_and_prepare 预检为 16 字节对齐」，并在 `HigherHalf::jump_to_kmain` 的 Safety 段补上这条前置条件 — 依据: §Ch3. 决策清单
- [P3] §Ch4. 衔接声明 — span_overlaps 把空区间判为相交：span_overlaps(0x1500, 0, 0x1000, 0x2000) 返回 true，而空区间不含任何地址（当前调用方要么先拒零长、要么后果同为拒收，所以只是语义边角） — 在函数入口加 `len > 0`，或把「空区间按保守相交处理」写进文档注释并补一条边界测试 — 依据: §Ch4. 衔接声明
- [P3] §Ch4. 衔接声明 — 「模块源/落点与两个自举保留区共用 span_overlaps」与代码不符：module_dest_ok 用自己的 checked_mul/checked_add 算术，并未调用 span_overlaps（模块源与 DTB/BootFileTable 两处确实共用） — 把句子改成「模块源与两个自举保留区共用 span_overlaps；落点用等价的 checked 算术」，或让 module_dest_ok 在算出长度后转调 span_overlaps — 依据: §Ch4. 衔接声明

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, fact:fact#F4, body-ch12:§1.2, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch1. 核心抽象 OK — 对照: §Ch2. 四条不变量, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 对照: fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.3, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单, body-ch12:§2.3
- §Ch4. 衔接声明 OK — 对照: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§1.3, body-ch12:§2.2A, body-ch12:§2.5, fact:fact#F1

## Probes
- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs 文件，failures 为空（CE-01 不在 warnings: CE-02/CE-05/CE-06/CE-08 中）
- 反例: §Ch3/M-8 栈顶对齐 — os/kernel/src/arch/riscv64/higher_half.rs:jump_to_kmain 未断言 stack_top % 16 == 0，模块文档却声称 asm 会断言；绕过 boot_validate_and_prepare 的调用者在 kmain 入口拿到未对齐 SP。
- 未读懂处: 无；27 个必读文件全部读全，CE 表只引用引擎结果、未自行运行 code-excellence 工具。
- 回读: J1–J4 与三份 .ld、kmain_verify、build_bootstrap_root_and_enable 的次序逐条核对，除上述 finding 外无第二处不符。
- 结构判定: 设计五章与代码集一一对应；唯一阻断来自 riscv64 模块文档与 M-8 的冲突。

SUBAGENT WORK END
