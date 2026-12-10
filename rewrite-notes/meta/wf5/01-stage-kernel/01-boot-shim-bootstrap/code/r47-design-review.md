<!-- wf5 {"body_sha": "0fc97dc2caa44b0e4d009b605a27ac739e6517eda23c0ca23093df688aea4cb7", "commit": "aa1bea8f830035f7c680e1cf4a37279c4836d28c", "dispatch": "ses_wf501bootcode47designbfc21c41ac6c", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r47-5bac7fbd/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r47-5bac7fbd/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r47", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch3. 决策清单 — P-3 的当前落点写成 `KernelInfo` 的 `memmap`/`reserved_regions` 两字段，但代码里这两字段在 `KernelInfo.report`（`BootReport`）下，`KernelInfo` 本身没有这两个直接字段 — 把落点改为 `KernelInfo.report` 的 `memmap`/`reserved_regions` 两字段 — 依据: §Ch3. 决策清单, §Ch1. 核心抽象

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:pre, body-ch12:§1.0
- §Ch1. 核心抽象 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, body-ch12:§1.1, fact:fact#F1
- §Ch2. 四条不变量 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量, body-ch12:§1.2, fact:fact#F2
- §Ch3. 决策清单 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch3. 决策清单, fact:fact#F3, body-ch12:§1.3
- §Ch4. 衔接声明 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch4. 衔接声明, fact:fact#F2, body-ch12:§1.4

## Probes
- CE-01: PASS — evidence: 表：failures 为空；9 个 os/**/*.rs 的 no_std 边界由 code-excellence-check --only CE-01 机械核过（#![no_std] / #![cfg_attr(not(test), no_std)]）
- CE-02: PASS — evidence: 表：dispatch_getinfo/dispatch_trace/dispatch_update/dispatch_profile 返回 EINVAL/EFAULT/E2BIG/EBUSY/EPERM/ENOMEM/ENOENT/ENOSYS，均取自 crate::errno（C anchor: minix3/include/errno.h）；boot 层 ElfError/DtbMemMapError/HandoffV1ReadError 是启动期 fail-closed，不进 errno 域
- CE-03: PASS — evidence: 表：failures 为空；loader/bootface_common/minix-boot 的接口只出现语义类型，misc 的 CPU 记录经 CpuIdentity 抽象；arch 与启动契约按规则豁免
- CE-04: PASS — evidence: 表：failures 为空；os/kernel/src/misc.rs 无 Rc/RefCell，SPROFILING/SPROF_* 用 Atomic，BKL 临界区无 sleep/schedule/IPC
- CE-05: PASS — evidence: 表：P-1..P-8 的 C anchor、三档标记、理由齐全；P-2/P-6-A/P-6-B 是本轮 delta（作者裁决 F-cbb008bef456/F-a7e8dcc1f1a1/F-c94f91ec00f1），RamAuthority/FileBytes/AddressDomain::Virtual 的落点与理由逐条对应
- CE-06: PASS — evidence: 表：FileLoader 有 UefiFileLoader/UbootFileLoader 两实现加 MockLoader 测试替身；ValidatedKernelImage 封住未验证即加载；MapCounts 防双表错配；SUBTRACTION-TABLE 5 行（FileLoader/FileBytes/BootHandoffV1+Wire*/BootStorage+MapCounts/RamAuthority），无占位行
- CE-07: PASS — evidence: 表：CE-07 机械层 PASS（各文件有模块级 //! 与 pub ///）；FileLoader/BootStorage/BootReport/run_self_boot/KernelInfo 均带 @semantic/@c-anchor/@owner/@failure/@test
- CE-08: PASS — evidence: 表：wire_tag_constants_are_pinned、di1_full_handoff_frame_round_trip、fill_modules_twice_is_refused、fill_at_exact_capacity_is_accepted、test_validate_requiring_sources_rejects_undercovering_authority_records、gated_loader_runs_gate_before_any_segment_write、test_load_segments_into_buffer_too_small_writes_nothing、drops_tail_records_whole_at_capacity；断言由被测代码外的推导得出，变异注释成对出现
- SUBTRACTION-TABLE: 5 行 — FileLoader（2 实现+1 测试替身）/ FileBytes（去掉 Cow 的变异 API）/ BootHandoffV1+Wire*（固定宽度 wire）/ BootStorage+MapCounts（单所有者+双表一次提交）/ RamAuthority（窄权威域，作者豁免）；无占位行
- 未读懂处: 无
- 可删句: 无
- 回读: P-2/P-6-A/P-6-B 的作者豁免与代码落点已复核；D-I1..D-I4 的校验入口逐条对照
- 结构判定: 五节与代码落点一致；fact#F1/F2/F5 的 C 事实与 Rust 发送/接收形状可对上

SUBAGENT WORK END
