<!-- wf5 {"body_sha": "8376b3e9831231a37aa201e11dc02c786debe5167276c477790aa3f676bc9f02", "commit": "594ef1813f35317a2f69044ad1946a679b820c91", "dispatch": "ses_wf502highecode36design4b3cf42c12c5", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r36-bba43b66/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r36-bba43b66/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r36", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — 现有括注「唯一平台物理地址上界校验」→「窗口的唯一上界校验」：`plan_kernel_mapping`（os/kernel/src/boot_policy.rs）也对内核镜像跨度做同一 `phys_addr_limit()` 检查，两处范围不同、都不能删，限定到窗口后语义覆盖不减。 — 最小修法：把该括注改为「窗口的唯一平台物理地址上界校验」，只改设计文本、不改代码。 — 依据: §Ch2. 四条不变量
- [P3] §Ch3. 决策清单 — M-11 的「上界以上置 PWT/PCD」→「上界（向下取整到 4MB）及以上置 PWT/PCD」：`pg_identity` 的比较是 `(mem_high_phys & 0xFFC00000) <= (phys & 0xFFC00000)`，上界未 4MB 对齐时紧邻上界的那一项也会被标，原文漏了这个边界项。 — 最小修法：在 M-11 的理由里补「向下取整到 4MB」。 — 依据: §Ch3. 决策清单

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — §Ch2. 四条不变量, body-ch12:§1.1
- §Ch2. 四条不变量 OK — fact:fact#F1, fact:fact#F3, body-ch12:§2.1, body-ch12:§2.4
- §Ch3. 决策清单 OK — §02-design.v4, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.4
- §Ch4. 衔接声明 OK — §Ch3. 决策清单, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：failures 空、freeze_failures 空（代码集 12 个 os/**/*.rs）
- 删法: 已核范围 = 02-design.v4 全文 + 27 个必读文件；最接近「整块可删」的是 os/kernel/src/boot_alloc.rs 的 BootAlloc 三原子拆态（base/next/end + snapshot 重组）→ 可并为 SyncUnsafeCell<BumpRegion>，但替代把误并发从「重复发页」降成「数据竞争 UB」，语义覆盖有减，不采纳；HugePages、HigherHalf、PageSize、BootPageSupport、BootWindows、PreparedJump、PlacementPool、SelfBootParams 逐一核过实现数与调用点，均不满足「单实现 + 单导入者」或「纯转发」，无整块可删项。
- 减法棘轮: 本轮材料不含 SUBTRACTION-TABLE（S06-11 属 design-review 报告，不在我的输入里）；按 decision 表逐行对账 M-1..M-11 均有落点、无占位行，代码集新增抽象均有真实调用点，未发现单实现 + 单导入者的 trait，无可判 FAIL 的漏记。
- 结构判定: 设计四章各司其职（Ch1 索引、Ch2 不变量、Ch3 决策、Ch4 衔接），未发现按时刻切分的第二张重复表；J1–J4 与 check-layout L0–L10 的对应可从设计文本直接指认。

SUBAGENT WORK END
