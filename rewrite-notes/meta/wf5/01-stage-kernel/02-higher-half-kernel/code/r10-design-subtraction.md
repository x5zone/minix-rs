<!-- wf5 {"body_sha": "26d7a86e6d1da4c0a9ced314f91483a06a23c1e96c83f80e91d24b38a13de3f8", "commit": "b7bdfdc903f791344b9f95530aa394cd4c616137", "dispatch": "ses_wf502highecode10designaba2528511ac", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r10-732e24e3/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r10-732e24e3/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r10", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

（无）

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1
- §Ch1. 核心抽象 OK — §02-design.v4, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §Ch3. 决策清单, body-ch12:§1.2, body-ch12:§2.4, body-ch12:§2.5, fact:fact#F1, fact:fact#F3
- §Ch3. 决策清单 OK — §Ch2. 四条不变量, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.5, fact:fact#F2, fact:fact#F4
- §Ch4. 衔接声明 OK — §02-design.v4, §Ch2. 四条不变量, body-ch12:§1.3

## Probes

- 删法: §Ch1–§Ch4 对应代码集（os/arch/src/arch/paging_ext.rs、os/kernel/src/boot/higher_half.rs、os/kernel/src/lib.rs、os/kernel-image/src/*、os/libs/minix-elf/src/lib.rs）——按族扫过 Deref/AsRef/Borrow/单行转发与 pub trait 实现数：HugePages 5 个实现、HigherHalf 4 个实现，均非单实现单导入；BootWindows 的 CheckedWindows token 已删除，BootPageSupport/PageSupport 的 supported 布尔在 boot_dm.rs 与 boot_policy.rs 有真实读者，删掉会丢能力事实；未找到可整块删除且语义覆盖不减的间接层。
- CE-01: PASS — evidence: 表：failures 为空（[]），CE-01 不在 warnings（CE-02、CE-05、CE-06、CE-08）中。
- 回读: .github/workflows/kernel-tests.yml 的 kernel-layout-assertions 腿（:107）执行 `bash os/kernel-image/check-layout.sh all`（:119），os/qemu-tests/run_all.sh 未调用它，与 §Ch2/§Ch4 的 CI 证据口径一致。
- 减法棘轮: 本轮派发未附 SUBTRACTION-TABLE，行数对账无法执行；按 CE-06 判据独立核过代码集：HugePages 5 个实现（x86_64/arm64/riscv64/mock/sim）、HigherHalf 4 个实现，PageSize 封住非法尺寸、PlacementPool/PreparedJump 封住参数互换，无 Deref/AsRef 转发家族，未发现占位或漏记证据。

SUBAGENT WORK END
