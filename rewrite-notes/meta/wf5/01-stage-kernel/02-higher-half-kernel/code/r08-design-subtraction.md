<!-- wf5 {"body_sha": "ad3b1dea5bf6e05614fd1d29b5c0875135e5a5fb2b82771592045c4f8af550f1", "commit": "7491e632e91a30bd5759b8bac3fd2037beec5eb9", "dispatch": "ses_wf502highecode08design461f97ece373", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r08-6aee911c/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r08-6aee911c/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r08", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch3. 决策清单 — M-11 行的 delta 写「新增，回应 F-82e25ab2255e」，与本章开头「本轮是决策表第二轮评审……M-11 扩写……回应 F-66dfbb80510e」矛盾：同一决策同时被说成「新增」与「扩写」，并挂着两个不同的 finding 号。 — 把 M-11 行的 delta 改成「扩写（并入 Step 1 的 PDE 标志偏离），回应 F-66dfbb80510e」；若上一轮的 F-82e25ab2255e 值得留痕，写成历史括注。
- [P3] §Ch2. 四条不变量 — `boot_validate_and_prepare` 里的 `vmark!` 与同文件 `boot_stage!` 的宏体逐字相同（都是 `cfg(not(feature = "mock"))` 下的 `Console::write_str`），是同一机制的两个名字。 — 删掉 `vmark!`，五处调用改用 `boot_stage!`；`boot_stage!` 在文件更前处定义，展开路径与输出完全相同。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: fact:pre, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§1.1, body-ch12:§1.2
- §Ch1. 核心抽象 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, fact:fact#F3, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.3, body-ch12:§2.4, body-ch12:§2.5
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, body-ch12:§2.5, body-ch12:§2.2A 两段式布局：unpaged 段与高半段

## Probes
- CE-01: PASS — evidence: 表：failures=[]；warnings 只列 CE-02/CE-05/CE-06/CE-08，CE-01 不在其中。
- CE-06: PASS（本角色独立判） — evidence: HugePages 有 x86_64/arm64/riscv64/mock/sim 五个实现，HigherHalf 有三架构实现加 mock，不存在单实现单导入者的 trait；新增类型中 PageSize 封住「非 2 的幂或小于 4KiB」，PreparedJump 封住 entry/arena 两个同型参数的位置互换，都不是对称性装饰。
- ARCH对账: 代码集里的 [ARCH] 标记逐条归类：Step 1 窗口与标志（本设计 Ch2 覆盖，两处代码标记口径一致）、FW_PAYLOAD 自引导（01 发送侧）、kernel-text-rx（kmain 之后，归后续篇目）、BKL 释放点与时钟门（调度/时钟篇目）；本篇范围内没有「只在代码里标」的偏离。
- 删法: §Ch2 / os/kernel/src/lib.rs:vmark — 全文件只有 boot_stage! 与 vmark! 两个宏且宏体相同，删 vmark 是零语义损失的整块删除；boot_alloc 的六个转发函数与 kernel_info 的 validate 入口属于「全局实例 + 具名入口」，删掉只会把裸 static 暴露给调用者，不减复杂度。

SUBAGENT WORK END
