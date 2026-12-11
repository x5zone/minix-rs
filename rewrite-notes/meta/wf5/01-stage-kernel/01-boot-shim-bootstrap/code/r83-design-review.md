<!-- wf5 {"body_sha": "bd0c7b706cf7b189a976b6dac063797836a83aed645f9d4bdd2506e3450716e1", "commit": "43ac20b7bc06f5b80bc58b9a2dfb6aff3ac79173", "dispatch": "ses_wf501bootcode83design69b99869d1f6", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r83-11310dad/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r83-11310dad/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r83", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- CE-01: PASS — evidence: 表：机械层 failures 为空；代码集内非 test 代码只用 core/alloc，`std` 只出现在 `#[cfg(test)]` 模块，如 [BootStorage](os/libs/minix-boot/src/boot_storage.rs) 的生产段与 [normalize_properties_hold_for_random_inputs](os/libs/minix-boot/src/boot_params.rs) 的测试段。
- CE-02: PASS — evidence: 表：对外错误码全部落在 Minix errno 集合（EINVAL/EFAULT/E2BIG/EBUSY/ENOSYS/EPERM/ENOMEM/OK，C 锚点 do_getinfo.c/do_trace.c/do_sprofile.c），见 [dispatch_getinfo](os/kernel/src/misc.rs)；引导收集器自带的错误枚举不跨到用户态，如 [DtbMemMapError](os/libs/minix-boot/src/memmap_source.rs)。
- CE-03: PASS — evidence: 表：通用层接口没有硬件机制名或编码；只出现固件输入来源词汇，如 [AddressDomain](os/libs/minix-boot/src/memmap_source.rs) 的 `UefiMmioPortSpace`（描述固件描述符类别，不是接口机制）与 [SourceRecord](os/libs/minix-boot/src/memmap_source.rs) 的字段说明。
- CE-04: PASS — evidence: 表：内核侧共享状态用 Atomic/Mutex，BKL 区间内不 sleep/schedule/IPC，见 [profile_clock_hook](os/kernel/src/misc.rs) 的 `BklSection::assume_held` 路径；`RefCell` 只出现在测试用的 [test_hooks](os/kernel/src/misc.rs)。
- CE-05: PASS — evidence: 表：§01-design.v4 Ch3 的 P-1..P-8 各有三档、理由与落点；关键一刀 [RamAuthority](os/libs/minix-boot/src/memmap_source.rs)（重设计：权威域窄于输入对象域，无反向转换）；delta：P-2/P-6-A/P-6-B 记录作者裁决，本轮代码无新增 delta。
- CE-06: PASS — evidence: 表 SUBTRACTION-TABLE：FileLoader→2 个生产实现+2 个测试替身+2 个共享调用点 [FileLoader](os/boot-shim/src/loader.rs)；FileBytes→封住借用/自有两态；BootStorage→五类表+来源记录的单所有者 [BootStorage](os/libs/minix-boot/src/boot_storage.rs)；BootReport→只读已提交前缀的借用视图 [BootReport](os/libs/minix-boot/src/boot_storage.rs)；BootHandoffV1→固定宽度 wire [BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs)；RamAuthority→窄权威域；未见过渡实现、注释掉的代码或无主 TODO；verdict PASS。
- CE-07: PASS — evidence: 表：机制条目带五元组标签，如 [FileLoader](os/boot-shim/src/loader.rs)、[BootStorage](os/libs/minix-boot/src/boot_storage.rs)、[KernelInfo](os/libs/minix-boot/src/kernel_info.rs)、[run_self_boot](os/kernel-image/src/bootface_common.rs)；模块注释说清职责与边界（handoff_v1 自称布局权威，boot_params 说一条规约服务所有启动腿）；SAFETY 注释写清不变量由谁建立（如 `table_magic_ok` 之前的 `select_boot_table` 门）。
- CE-08: PASS — evidence: 表 test|mechanism|assertion|mutation： [test_kinfo_layout_frozen](os/libs/minix-types/src/types/kinfo.rs) 钉 32 B 布局与偏移；[normalize_properties_hold_for_random_inputs](os/libs/minix-boot/src/boot_params.rs) 对 300 组随机输入断言唯一键/可打印/覆盖；[wire_source_decode_rejects_noncanonical_images](os/libs/minix-boot/src/handoff_v1.rs) 逐字段拒绝伪造镜像；[test_validate_requiring_sources_does_not_borrow_another_inputs_coverage](os/libs/minix-boot/src/kernel_info.rs) 钉权威过滤；TEST-DELTA: 本轮无代码改动，不新增测试。
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, fact:fact#F1, body-ch12:§1.1
- §Ch1. 核心抽象 OK — 依据: §Ch1. 核心抽象, fact:fact#F1, fact:fact#F5, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §Ch2. 四条不变量, fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OK — 依据: §Ch3. 决策清单, fact:fact#F3, fact:fact#F4, body-ch12:§2
- §Ch4. 衔接声明 OK — 依据: §Ch4. 衔接声明, fact:pre, body-ch12:§2.0

## Probes
- 结构判定: 设计五节与代码集九文件的落点一一对应；全量轮五处均给 OK。
- 未读懂处: 无；P-8 的十条可观察分歧在正文 §3.2.2，不在本轮输入，只按设计摘要核对。
- 可删项: 无必须删除项；FileBytes::into_owned 目前仅自身测试调用，保留可接受。
- 回读: 已全量回读九份代码、两份 C 源与全部必读规则，阅读回执覆盖 100%。
- 变异自查: 关键判据（`.min` 上限、半开区间 `<=`、权威过滤、页取整方向）的测试都写明了会红的变异。

SUBAGENT WORK END
