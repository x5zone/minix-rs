<!-- wf5 {"body_sha": "dd2ca4c2381be98a6299b7df064944f647025930b9ebf5938721d8423e1e9d98", "commit": "4f846ad0edc255b7f125e3bdf7e4bca022b190ae", "dispatch": "ses_wf502highecode52designc88cbffb5338", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r52-e5566463/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r52-e5566463/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r52", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — bootface_common 用 `pub(crate) use` 重导出 be_cell/trim_trailing_nuls/select_boot_table/dtb_bounded 四个 gate，但全仓只有 write_hex 在 bootface.rs 外部被调用，其余四个只在本文件内使用，门面的对外可见面大于实际调用面。 — 把这四个重导出改回私有 `use`，只保留 `pub(crate) use kernel_image_gates::write_hex`；语义覆盖不减（两个 face 的外部调用只有 write_hex）。 — 依据: §Ch4

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch1, §Ch2, §Ch3, §Ch4, fact:fact#F1, body-ch12:§2.1
- §Ch1. 核心抽象 OK — 依据: §Ch2, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, fact:fact#F3, body-ch12:§2.4
- §Ch3. 决策清单 OK — 依据: fact:fact#F1, fact:fact#F4, body-ch12:§2.2
- §Ch4. 衔接声明 RESOLVED — F-74b7d15269b8 — "`/chosen` 查找收敛到单一 `chosen_property`"

## Probes
- CE-01: PASS — evidence: 表：failures=[]；warnings 仅 CE-02/CE-05/CE-06/CE-08（代码集 12 个 os/**/*.rs）
- 删法: os/kernel-image/src/bootface_common.rs:26,76,122 的四个 `pub(crate) use` 改私有 `use`（只留 write_hex 的重导出）；全仓无 `bootface_common::<name>` 外部调用，语义覆盖不减。
- 结构判定: 设计全篇无 `## SUBTRACTION-TABLE` 节，rewrite-notes/meta/design 下的设计文档也都不带此节，故不按漏记判 FAIL。
- 三处一致: M-11 的两条 [ARCH] 在设计 Ch2 与代码注释（os/kernel/src/lib.rs 的 Step 1 两行）口径一致；正文侧 Ch4 不在本单元输入内，未判。
- 族级终态: `/chosen` 查找族已收口（fdt_table_pa、fdt_bootargs 共用 chosen_property，无第三处）；代码集内 `impl.*Deref|fn as_*` 零命中，无单行转发残留族。
- 回读: design 74 行、body-ch12 605 行、代码集 12 个文件全部读完（lib.rs 分五段、kernel_info.rs 分两段）。

SUBAGENT WORK END
