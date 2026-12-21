<!-- wf5 {"body_sha": "0b36a91749912961d9e62a9f40bffcc3bcef4acb3d058cb2d19b78896920ff90", "commit": "6e4c985f3170fce64065a20201120b00675f105f", "dispatch": "ses_wf502highecode56designd7520e27a4b5", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r56-285e11c0/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r56-285e11c0/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r56", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — 现有形态：状态行说「bootface 门面只对外暴露 `write_hex`」，而 §Ch4 说跨模块可见面保留 `KERN_SIZE`、`SelfBootParams`、`run_self_boot` 与 `write_hex` 四项；同一门面两处口径不一致 → 替代：状态行改为「`kernel_image_gates` 经 `bootface_common` 只再导出 `write_hex`」，或删掉该半句只留 §Ch4 的四项清单；语义覆盖不减，可见面事实由 §Ch4 清单承担。 — 最小修法：改一处措辞（或删半句）。 — 依据: §Ch4. 衔接声明
- [P3] §Ch3. 决策清单 — 现有形态：`os/kernel/src/boot_alloc.rs` 的 `impl Default for BootAlloc` 只把 `default()` 转发到 `new()`，全仓没有 `BootAlloc::default()` 调用点（`rg 'BootAlloc'` 在 `boot_alloc.rs` 之外只有注释）→ 替代：删掉整个 impl；需要空实例时直接写 `BootAlloc::new()`，语义覆盖不减。 — 最小修法：删除 `impl Default for BootAlloc`（约 5 行）。 — 依据: §Ch3. 决策清单

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照 body-ch12:§1.1、body-ch12:§1.2、body-ch12:§2.1、body-ch12:§2.4、body-ch12:§2.5、fact:fact#F1：J1–J4 与 M-1..M-11 的落点逐项与代码一致（另有 1 条 P3 措辞项）。
- §Ch1. 核心抽象 OK — 对照 §02-design.v4、body-ch12:§1.1、body-ch12:§1.2：四时刻与 J1–J4 一一对应，本章只作索引不重复表。
- §Ch2. 四条不变量 OK — 对照 fact:fact#F1、fact:fact#F3、body-ch12:§2.2A、body-ch12:§2.4：J1 两组平移、J2 的 4MB/1MB 取整与 2 MiB 收口、J3 五步次序、J4 成对不返回均有 C 源与代码落点。
- §Ch3. 决策清单 OK — 对照 fact:fact#F1、fact:fact#F2、fact:fact#F3、fact:fact#F4、body-ch12:§2.3、body-ch12:§2.4：M-1..M-11 的当前落点可在代码集逐项核对（含 1 条 P3 的 Default impl）。
- §Ch4. 衔接声明 OK — 对照 body-ch12:§2.5、fact:fact#F1：跨模块可见面、e_type 局部校验、kern_stack_top 派生与 check-layout L0–L10 口径与代码一致。

## Probes
- CE-01: PASS — evidence: 表：failures 为空；warnings 为 CE-02/CE-05/CE-06/CE-08；freeze_failures 为空。
- CE-06: PASS（独立核对）— evidence: 代码集内无单实现+单导入者的 trait（HugePages 有三个生产架构实现与 Mock 测试替身，HigherHalf 有三架构实现与 Mock）；PageSize 用构造校验封住非法尺寸；未见无主 TODO 或注释掉的代码。
- 删法: os/kernel/src/boot_alloc.rs:impl Default for BootAlloc → 删除该 impl，全仓无调用点，默认值语义没有读者。
- 减法棘轮: 02-design.v4 没有 ## SUBTRACTION-TABLE 节；按代码集逐项核对新增抽象（HugePages、HigherHalf、PageSize、BootPageSupport/PageSupport、PlacementPool、BootWindows），未发现漏记或占位行，唯一可删项是 BootAlloc 的 Default impl（已记 P3）。
- 三处一致核对: M-11 的两条 [ARCH] 在 02-design.v4（Ch2 与 M-11 行）、os/kernel/src/lib.rs（Step 1）与 02-higher-half-kernel.md 正文三处都有且口径一致。
- 范围疑问: os/kernel/src/lib.rs 的 [ARCH: kernel-text-rx]（harden_kernel_text）与 [ARCH: gate-semantics]（boot_init_timer）在 02-design.v4 没有对应 decision，若它们归属本篇需补条目，否则应由后续篇目承接。

SUBAGENT WORK END
