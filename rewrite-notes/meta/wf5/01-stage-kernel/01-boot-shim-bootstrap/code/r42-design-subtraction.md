<!-- wf5 {"body_sha": "25d8ce3d7df0efae1dafe6674394b18f944e0a0fe3f8a5cdb0f525264c93ad8b", "commit": "6572a9d18e0b8757ed2ba7fbf70d7654300baa23", "dispatch": "ses_wf501bootcode42designbba78c879b3e", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r42-655318d6/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r42-655318d6/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r42", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch3. 决策清单 — os/boot-shim/src/loader.rs:KernelImage 与 ValidatedKernelImage 各有一个 Deref<Target = KernelLoadResult>，而两个类型都已有 layout() 访问器，这两个 impl 只服务 load_kernel_with_loader_gated 里的 image.entry_point/image.kern_virt_base 与 layout_gate(&image) 的强制转换 → 删除后直接写 image.layout().entry_point、image.layout().kern_virt_base.0 与 layout_gate(&image.layout())（测试里的 layout.kern_* 同改），语义覆盖不减：同一布局值、同一门序、无外部可见行为变化。 — 最小修法：删掉两个 Deref impl，调用点改用 layout()。 — 依据: §Ch3. 决策清单
删法: os/libs/minix-boot/src/kernel_info.rs:check_boot_postconditions_view 只剩 BootReport::check_boot_postconditions 一个调用者 → 断言体移进方法、删自由函数，调用点与断言不变；os/libs/minix-boot/src/kernel_info.rs:DerefMut 无生产调用者（只有测试用字段赋值）→ 删掉后测试写 info.report.field；os/libs/minix-boot/src/kernel_info.rs:MODULE_NAMES 与 BOOT_MODULE_PROC_NRS 是 BOOT_MODULE_IDENTITIES 的手抄视图 → 用 const fn 派生，调用点不变；os/kernel/src/misc.rs:MULTIBOOT_PARAM_BUF_SIZE 与 minix_boot::PARAM_BUF_CAP 同值 → 直接引用后者。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 RESOLVED — F-19b00c7653a3 — "`KernelInfo` 通过 `Deref<Target = BootReport<'static>>` 直接充当借用视图，校验体因此只有一份。"
- §Ch2. 四条不变量 OK — §01-design.v4, fact:fact#F2
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单 — KernelImage/ValidatedKernelImage 的 Deref 转发层应删
- §Ch4. 衔接声明 OK — §01-design.v4, fact:pre

## Probes
- CE-01: PASS — evidence: 表：failures 空、freeze_failures 空（warnings: CE-02、CE-05、CE-06、CE-08）
- 减法棘轮: 现行 wf5 报告无 SUBTRACTION-TABLE 节；按代码集逐项核对可见抽象，无占位行或漏记，已豁免项（FileBytes/AddressDomain::Virtual/RamAuthority）不重报。

SUBAGENT WORK END
