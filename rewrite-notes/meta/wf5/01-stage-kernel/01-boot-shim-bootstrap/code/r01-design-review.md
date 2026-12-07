<!-- wf5 {"body_sha": "c74c1d5e4a85d3469f732aeae769457b9483bb981667b4d3c81f976df97a4da9", "commit": "702d82d4ba8a6306f055f493564254e68d8d07c9", "dispatch": "ses_wf501bootcode01design7c6d34c06dc8", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kerninfo.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r01-327df71f/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r01-327df71f/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r01", "rules": "266009b39ee5e73e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch1. 核心抽象 — `getinfo_mon_params` 的注释用手写行号 `minix-boot/src/kernel_info.rs:129` 指路，行号会随文件变动失准，也违反「行号只允许工具派生」的锚点纪律 — 改成符号锚点 `[param_buf](os/libs/minix-boot/src/kernel_info.rs)`，删掉行号 — 依据: §Ch1. 核心抽象, body-ch12:§1.1
- [P3] §Ch3. 决策清单 — P-7 的两个落点里，[str_to_kinfo_field](os/kernel/src/misc.rs) 与 [strlcpy_fixed](os/libs/minix-types/src/types/kerninfo.rs) 是同一段 C `strlcpy` 打包语义的两份实现，重复逻辑会各自演化漂移 — `getinfo_kinfo` 改用 `minix_types::strlcpy_fixed::<6>`，删掉 `str_to_kinfo_field` — 依据: §Ch3. 决策清单, body-ch12:§2.2

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, fact:fact#F1, fact:fact#F5, body-ch12:§2.0
- §Ch1. 核心抽象 OK — 依据: §01-design.v4, fact:fact#F5, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §01-design.v4, fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OK — 依据: §01-design.v4, fact:fact#F1, fact:fact#F5, body-ch12:§2.2
- §Ch4. 接缝声明 OK — 依据: §01-design.v4, fact:pre, body-ch12:§1.0

## Probes
- CE-01: PASS — evidence: 表：failures 为空；代码集非测试代码不出现 `std::`（[FileLoader](os/boot-shim/src/loader.rs) 只用 `alloc::string::String`/`alloc::vec::Vec`），`std::panic::catch_unwind` 只在 `#[cfg(test)]` 的 [test_read_required_panics_on_missing_kernel](os/boot-shim/src/loader.rs) 里。
- CE-02: PASS — evidence: 错误码表：`EINVAL/EFAULT/E2BIG/EBUSY/ENOSYS/ENOENT/EPERM/OK` ← `minix3/include/minix/errno.h` 集合，[dispatch_getinfo](os/kernel/src/misc.rs) 与 [dispatch_trace](os/kernel/src/misc.rs) 只用 `crate::errno`；引导侧 [DtbMemMapError](os/libs/minix-boot/src/memmap_source.rs) 是引导期内部拒绝，不经 errno。
- CE-03: PASS — evidence: 表：failures 为空；通用层 [DtbMemoryMap](os/libs/minix-boot/src/memmap_source.rs)、[BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs) 无 `CR3/PTE/MSR` 等硬件名或编码，[run_self_boot](os/kernel-image/src/bootface_common.rs) 属启动契约面（豁免）。
- CE-04: PASS — evidence: 表：failures 为空（无 `Rc`/`RefCell`）；[profile_clock_hook](os/kernel/src/misc.rs) 在 BKL 下只做采样与 `ack_profile_clock`，不 sleep/schedule/IPC，跨 CPU 状态用 `AtomicBool`/`AtomicU64`。
- CE-05: PASS — evidence: 决策表：[BootStorage](os/libs/minix-boot/src/boot_storage.rs) 的 `@c-anchor` 记「C 无单一结构」+ `[ARCH]` 三档 + 理由与替代（散落全局量 vs 单所有者）；[normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) 标 `[ARCH: parameter-table semantics normalized]`。与上轮 delta：r01 首轮，无上轮基线。
- CE-06: PASS — evidence: [FileLoader](os/boot-shim/src/loader.rs) 有 UEFI/U-Boot 两个真实实现（文档声明）与 `MockLoader` 测试替身、真实调用点 `load_kernel_with_loader`；[KernelInfoView](os/libs/minix-boot/src/kernel_info.rs) 有 `KernelInfo`/`BootReport` 两个实现；SUBTRACTION-TABLE 数据行 = 2（FileLoader、KernelInfoView），无占位行、无注释掉的代码、无无主 TODO。
- CE-07: PASS — evidence: 五标签覆盖：[FileLoader](os/boot-shim/src/loader.rs)、[BootStorage](os/libs/minix-boot/src/boot_storage.rs)、[run_self_boot](os/kernel-image/src/bootface_common.rs) 均带 `@semantic/@c-anchor/@owner/@failure/@test`；金样本：`BootStorage` 的 `@failure` 写「Double fill/commit-order violation panics; over-capacity or bad commit returns `Err`」，与 `fill_*` 的 assert 一致；SAFETY 均写不变量由谁建立。
- CE-08: PASS — evidence: 具名测试覆盖每条不变量：[di1_full_handoff_frame_round_trip](os/libs/minix-boot/src/handoff_v1.rs)、[fill_modules_twice_is_refused](os/libs/minix-boot/src/boot_storage.rs)、[test_buffer_and_phys_loaders_share_segment_spans](os/boot-shim/src/loader.rs)；期望值来自独立推导（硬编码偏移/容量/错误变体），变异对应写明（如第二次 fill 必红）。TEST-DELTA: r01 首轮，无上轮基线。
- 材料边界: UEFI 发送面的 `prepare_and_enter_kernel_image`/`ebs_pair`/`enter_kernel_image_v1` 不在本单元代码集，§Ch4 的对应半句只能按上游声明核对。
- 结构判定: 设计五节各有代码落点，未发现「设计承诺、代码缺失」的条目；两处 P3 是注释指路与重复小助手，不影响事实正确性。

SUBAGENT WORK END
