<!-- wf5 {"body_sha": "f6cb98c303e2d5487a7ac8b348f6328afe54968254bf37b393dca103b50d4779", "commit": "db0c6737ae61d46b761f9fb674f6628e6f933d98", "dispatch": "ses_wf502highecode57design8345dd41906b", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r57-68140fa7/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r57-68140fa7/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r57", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, body-ch12:§2.1
- §Ch1. 核心抽象 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F3, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F1, fact:fact#F4, body-ch12:§2.2A 两段式布局：unpaged 段与高半段, body-ch12:§2.7
- §Ch4. 衔接声明 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§1.3, body-ch12:§2.2

## Probes
- CE-01: PASS — evidence: 表：机械层 failures=[]、freeze_failures=[]；warnings 只列 CE-02/05/06/08，CE-01 无 FAIL 行
- 删法: §Ch3 M-8 / os/kernel/src/boot/higher_half.rs:trait HigherHalf。核到族内三层：单方法且无 self 的 trait 声明；三架构 unit-struct impl（x86_64/aarch64/riscv64）加 MockHigherHalf 测试替身；调用点 arch_boot_finish 与 resume_additive 各一次泛型实例化。删除后只能退化为三份 cfg 分派的自由函数，契约一处变三处、语义覆盖减，故无替代、不写 finding。
- 减法棘轮: 本单元未附 SUBTRACTION-TABLE；按代码集手工点数：M-5 HugePages、M-8 HigherHalf、M-10 BootAlloc 三项有决策行且都有多实现或多调用点；BootWindows/SelfBootParams/PlacementPool 是私有参数结构，PageSize/PageSupport/BootPageSupport 有真实读者。未发现可删项或占位行。
- 三处一致: `[ARCH: boot 最小恒等窗口…]` 与 `[ARCH: Step 1 supervisor-only…]` 在 02-design.v4 Ch2 与 os/kernel/src/lib.rs:939-940 同口径；第三处（正文 Ch4）不在本轮输入（只到 Ch2），无法核对。
- 范围疑问: `[ARCH: kernel-text-rx]` 只在 os/kernel/src/lib.rs:1672,1960 的代码注释出现，02-design.v4 正文未点到 harden_kernel_text；按 2 度范围规则只记 note，不写 finding。
- 教学概念账: 设计正文只复用正文已有的四时刻与 J1–J4 词汇，本轮没有新增读者-facing 术语，无替代写法可给。

SUBAGENT WORK END
