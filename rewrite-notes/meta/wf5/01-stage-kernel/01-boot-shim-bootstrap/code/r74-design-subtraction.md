<!-- wf5 {"body_sha": "d010fd0e9237dccabba672d0f63449fcaa0aad3f1c6d96059e99386b7bf666a3", "commit": "d602f5cb5c10f1fe90c02f256accba9855f47262", "dispatch": "ses_wf501bootcode74designa0596a0a3a8a", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r74-71d9ced6/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r74-71d9ced6/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r74", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch3. 决策清单 — [BootStorage](os/libs/minix-boot/src/boot_storage.rs) 的 `impl Default` 在全仓没有调用点（`rg 'BootStorage::default'` 零命中），它与 `const fn new` 并列只为对称而存在 — 删除 `impl Default for BootStorage { fn default() -> Self { Self::new() } }`，保留 `BootStorage::new`；没有调用点或 trait bound 需要这个 impl — 依据: §Ch3. 决策清单, §Ch1. 核心抽象
- [P2] §Ch3. 决策清单 — [run_self_boot](os/kernel-image/src/bootface_common.rs) 的 `fill_platform` 用 `unsafe { minix_boot::dtb_total_size(...) }` 重读同一 DTB 头，而 `fdt_total` 已经由 `dtb_bounded` 与 `fdt_layout::validate` 证明为同一长度 — 读取头时保留 `fdt_total_u32: u32`，`fill_platform` 直接传 `Some(fdt_total_u32)`（切片处用 `usize::try_from`），删掉这次重复读与对应 `unsafe` 块；长度值与合法性都不变 — 依据: §Ch3. 决策清单, §Ch1. 核心抽象

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — fact:fact#F1, body-ch12:§1.1, §Ch3. 决策清单
- §Ch2. 四条不变量 OK — fact:fact#F2, body-ch12:§2.0, §Ch1. 核心抽象
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — fact:fact#F3, body-ch12:§1.3, §Ch4. 衔接声明

## Probes
- CE-01: PASS — evidence: 表：failures 为空，CE-01 未列入 warnings
- 删法: os/libs/minix-boot/src/boot_storage.rs:BootStorage::default 与 os/kernel-image/src/bootface_common.rs:run_self_boot 的 dtb_total_size 重读可删（见 Findings）；FileBytes::into_owned 仍被 os/boot-shim/src/uefi_helpers.rs 使用，保留；black_box(KERNEL_ENTRY_ANCHOR) 是链接保留哨兵，不判删。
- 减法表: 新增抽象 9 类（FileLoader 1 个 trait，3 实现；FileBytes 2 变体；BootStorage/BootReport 所有者与视图；ParamStats；BootHandoffV1/WireSourceRecord wire；KernelInfo/MemoryRegion 接收快照；SourceRecord/SourceRange/SourceKind/SourceOrigin/AddressDomain/InputObjectId/RamAuthority 来源层；KinfoStruct GET_KINFO 载荷；run_self_boot 共享直核面）；全部有设计 P-1/P-2/P-4/P-5/P-6/P-7/P-8 或 Ch1 记账，无占位行。
- 减法表: 删除后的直接写法共 2 项：BootStorage::default → BootStorage::new；fill_platform 的 dtb_total_size → 已验证的 fdt_total；语义覆盖为何不减见 Findings。
- 教学概念账: 面向读者的新概念仍是设计 Ch1 的三件交接结构与 Ch3 的发送/接收形状；FileLoader、FileBytes、SourceRecord 等都有设计记账，未发现可用既有概念表达而多引入的新词。
- ARCH 三处: 设计的 9 处 [ARCH] 在代码均有对应英文标签（Ch1 item1 的 memmap 与 4 GiB 在代码拆成两个标签，其余一对一：BootReport、BootHandoffV1、BootStorage、FileLoader、run_self_boot、KinfoStruct、normalize_param_buf、D-I2 页对齐）；正文 Ch1–Ch2 是 C 侧，不涉及 Rust 偏离。
- 可删句: run_self_boot 的早期 audit_source_coverage 与末尾 validate_requiring_sources 覆盖同一 DTB 投影；保留早期调用只换来更早的 halt 文案，删掉不改变最终拒绝，故本轮不判删。
- 范围核对: 只判 01-code-scope.txt 列出的 9 个文件与符号；misc.rs 的 trace/update/sprof 各族及 kernel_image_gates 的后续符号未判。

SUBAGENT WORK END
