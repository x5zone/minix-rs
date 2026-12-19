<!-- wf5 {"body_sha": "64ed66c558a4c9ba1132ce2e2f8a014a2a56087c5686f487c811fb4c586e54b3", "commit": "9d0127740548c73f20eaaeb07649e8cd63dbc1a9", "dispatch": "ses_wf502highecode25designda6bb638f105", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r25-3dfdd325/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r25-3dfdd325/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r25", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — os/kernel/src/lib.rs 的 boot_validate_and_prepare 注释仍说窗口上界由已不存在的 assert_boot_windows_addressable 逐窗检查（全仓仅此一处引用旧名，现行唯一校验是 BootWindows::check）— 最小修法：该注释改为引用 BootWindows::check(phys_addr_limit) — 依据: §Ch2. 四条不变量, body-ch12:§2.4
- [P3] §Ch3. 决策清单 — os/kernel/src/lib.rs 的 set_current_root_phys 文档只写「Called once from arch_boot_impl」，但 resume_additive 也是生产调用者（跨镜像恢复腿），读者会漏掉恢复腿的根记录 — 最小修法：文档列出 arch_boot_impl 与 resume_additive 两个调用点 — 依据: §Ch3. 决策清单, fact:fact#F3

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明；另对照 fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§2.4, body-ch12:§2.5，J1–J4 与 M-1..M-11 的每条落点都在代码集里核到，无整块可删的位置
- §Ch1. 核心抽象 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§1.1（四时刻只作索引、不重复 J 表，是本章最小组织轴）
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, fact:fact#F3, body-ch12:§2.4, body-ch12:§2.5（J1–J4 与 L0–L10 的对应逐条核到；两处 P3 见 Findings）
- §Ch3. 决策清单 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F4, body-ch12:§2.2, body-ch12:§2.2A（M-1..M-11 每行有档位、C 锚点、否决理由与 delta）
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, body-ch12:§2.5, fact:fact#F3（pre_init/head.S 归属、L0–L10 权威清单、module_gate 事实逐条核到）

## Probes
- CE-01: PASS — evidence: 表：failures 为空、CE-01 不在 warnings（代码集 12 个 os/**/*.rs）
- 删法: os/kernel/src/boot/higher_half.rs:HigherHalf（§Ch3 M-8）— 全族已核：trait 自身 + x86_64/aarch64/riscv64 三份实现 + 测试 MockHigherHalf + arch_boot_finish/resume_additive 两个真实调用点；三份实现是不同 asm，删 trait 换成调用点 cfg 分派只会把差异搬回调用点并破掉「无 cfg 行为选择」的规矩，语义覆盖不减的唯一替代是保留，终态保留。
- 减法棘轮: 设计正文没有 ## SUBTRACTION-TABLE（该表属 design-review 报告产物）；本角色按代码集逐项核了 PageSize、PageSupport、BootPageSupport、BootAlloc、BootWindows、PlacementPool、SelfBootParams、PreparedJump、ModuleCandidate、ModuleReject、HigherHalf、HugePages 十二项，每项都有真实实现/调用点或封住的不变量，无占位项。
- ARCH 对账: 两条偏离（最小恒等窗口、Step 1 supervisor-only/仅设备窗口 DEVICE）在设计（§Ch2 两行 + M-11）与代码（os/kernel/src/lib.rs:1020-1021）口径一致；正文 §2.4 只作指针、统一见 §4.3，Ch4 尚未撰写，按 code-review 的文档同步门不在本轮判。
- 可删句: §Ch2 第 19、21 行的两条 [ARCH] 与 §Ch3 M-11 说同一偏离；可只留 M-11 并在 Ch2 互引（不强制，三处口径目前一致）。
- 回读: J2 对照三份 .ld：kernel_boot_stack_top 之后紧跟 __bss_end，再 ALIGN(0x200000) 到 __image_end，L7 的 kernel_boot_stack_top == __bss_end 成立。
- 结构判定: J1–J4 与 L0–L10 不合并：L0、L1、L2、L6、L8 没有出现在任何 J 的判据列，其余 L 的映射已在 §Ch2 给出；合并会把「不变量」与「机械门」混成一个清单。

SUBAGENT WORK END
