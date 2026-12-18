<!-- wf5 {"body_sha": "fad9d40c484f7103c63a4d45ce33b2f2ad9f93cb0e123e7e8efa230886c59dbe", "commit": "5aefb51be5b56f1603e8ee9a8a9530152d6f7894", "dispatch": "ses_wf502highecode01design502f99043f05", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r01-bc51ffaf/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r01-bc51ffaf/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r01", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §Ch3. 决策清单 — M-4 的单一来源在代码里没有兑现：kernel_info.rs 的 kern_stack_top 注释声称 bootface 的 .ld 把 KERN_STACK_TOP 钉成同一表达式，但该符号全仓只出现在这句注释里；三份 .ld 定义的是 .bss 尾的 kernel_boot_stack_top，2 MiB 收口（__image_end）在其后才发生，两者不是同一来源；boot_validate_and_prepare 又本地重算了一遍 kern_virt_base + kern_size（其余消费者，三份 HigherHalf 实现，都走 accessor）。 — 最小修法：注释删掉 .ld 声明句并改指 kernel_boot_stack_top 与 L7/L5，同时让 boot_validate_and_prepare 复用同一派生（把表达式收进 minix-boot 的单个函数，accessor 与预检都调它）。 — 依据: §Ch3. 决策清单, body-ch12:§1.2
- [P2] §Ch2. 四条不变量 — J2 的判据列只写了 L5/L7/L9，漏掉 L10；L10 正是 C 侧「初始栈顶落在高半」的机械对账（mpx.o 不在改名名单、k_initial_stktop 落高半 .bss），正文 §2.5 也是用这组事实得出 J2 第二半成立。 — 最小修法：在 J2 的判据里补上 L10，并可注明对应正文 §2.5。 — 依据: §Ch2. 四条不变量, body-ch12:§2.5
- [P3] §Ch4. 衔接声明 — check-layout.sh 头部的「断言清单」只列到 L8，且把 L3 写成一条，而脚本实际还有 L3a/b/c、L9、L10。 — 最小修法：清单补 L9（跨距对 KERN_SIZE 对账）与 L10（C 段归属），L3 改写为 L3a/b/c。 — 依据: §Ch4. 衔接声明, body-ch12:§1.3

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照: fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§1.1, body-ch12:§2.8
- §Ch1. 核心抽象 OK — 对照: body-ch12:§1.1, fact:fact#F3
- §Ch2. 四条不变量 OPEN — 依据: §Ch2. 四条不变量, body-ch12:§2.5
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单, body-ch12:§1.2
- §Ch4. 衔接声明 OK — 对照: body-ch12:§1.3, fact:fact#F2

## Probes
- CE-01: PASS — evidence: 表：failures 为空，warnings 只有 CE-02/CE-05/CE-06/CE-08（报告类），无冻结失败
- 删法: §Ch3 M-4 的 kern_stack_top 族：删掉 boot_validate_and_prepare 的本地 checked_add 与 kernel_info.rs 注释里的 KERN_STACK_TOP 声明句，改由 minix-boot 的一个自由函数统一派生；语义覆盖不减（同一表达式与同一溢出 panic，两处消费者改调同一来源）。
- 减法棘轮: 本单元新增抽象中 HugePages 有 4 个实现（x86_64/arm64/riscv64/SimPaging），HigherHalf 有 3 个实现，均有真实调用点；未发现单实现+单导入者的 trait，也无占位行。
- 范围: bootface/FW_PAYLOAD 归 01 设计，设备窗口属性按 02-design.v3 的 Ch5 归 07，本轮不判。

SUBAGENT WORK END
