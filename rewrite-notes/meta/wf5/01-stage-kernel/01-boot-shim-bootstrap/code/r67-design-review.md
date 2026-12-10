<!-- wf5 {"body_sha": "9f0a16b6f8448d9515e366ad88e3ba899f1592ca33d20ca8c2af98aebcf32925", "commit": "65ef75f294a96030c55d62723c003ff292ea2855", "dispatch": "ses_wf501bootcode67design6d909a9e82af", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r67-3d349e91/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r67-3d349e91/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r67", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — `BootReport.source_records` 的文档把「三文件腿+两直核腿都携带」与「UEFI 腿该切片为空、wire 才是唯一权威」并排，读者会以为 UEFI 发送视图也能直接走 `validate_requiring_sources`（空分区会被拒） — 删去重复段，只保留「DTB/U-Boot/直核填充该切片；UEFI 走 wire，切片为空」的表述 — 依据: §Ch2. 四条不变量, §Ch1. 核心抽象

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单
- §Ch1. 核心抽象 OK — 依据: §Ch1. 核心抽象, fact:fact#F1, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §Ch2. 四条不变量, fact:fact#F5, body-ch12:§1.2
- §Ch3. 决策清单 OK — 依据: §Ch3. 决策清单, fact:fact#F3, body-ch12:§1.3
- §Ch4. 衔接声明 OK — 依据: §Ch4. 衔接声明, fact:fact#F4, body-ch12:§1.3

## Probes
- 未读懂处: 无；五个设计位置都能落到代码锚点与 C 基线
- 可删句: BootReport.source_records 的第一段与第二段重复，保留一段即可
- 回读: 重读 §Ch2 D-I3/D-I4 与 boot_storage/kernel_info 的严格门，语义一致
- 结构判定: 五个位置均可判；P3 只作记录，不给位置 OPEN
- delta: 本轮无未结 finding；作者豁免 F-cbb008bef456 / F-a7e8dcc1f1a1 / F-c94f91ec00f1 不重报
- CE-01: PASS — evidence: 表：代码集 9 个 os/**/*.rs，failures []，freeze_failures []
- CE-02: PASS — evidence: [copy_struct_to_caller](os/kernel/src/misc.rs) 只用 crate::errno 的 E2BIG/EFAULT；boot 侧 DtbMemMapError/HandoffV1ReadError 是内部拒绝枚举，不是 syscall errno
- CE-03: PASS — evidence: 表：failures []；[KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 与 [BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs) 属启动契约，通用层接口无 CR3/PTE 等硬件名
- CE-04: PASS — evidence: [getinfo_kinfo](os/kernel/src/misc.rs) 生产路径无 Rc/RefCell；内核共享状态走 Atomic/Mutex，test_hooks 的 RefCell 仅在 cfg(test)
- CE-05: PASS — evidence: [BootStorage](os/libs/minix-boot/src/boot_storage.rs) / [BootReport](os/libs/minix-boot/src/boot_storage.rs) 有 @semantic/@c-anchor/@owner/@failure/@test；Ch3 P-1..P-8 有理由与落点，P-1/5/6/7/8 带 [ARCH] 标签；delta 见上
- CE-06: PASS — evidence: [FileLoader](os/boot-shim/src/loader.rs) 有 UEFI/Uboot 两实现与 load_kernel_with_loader_gated 调用点；无单实现空 trait；RamAuthority/Virtual/FileBytes 三处作者已豁免
- CE-07: PASS — evidence: [run_self_boot](os/kernel-image/src/bootface_common.rs) 与 [BootReport](os/libs/minix-boot/src/boot_storage.rs) 五标签齐全；[load_segments_into_phys_memory](os/boot-shim/src/loader.rs) 的 SAFETY 写明不变量由固件 identity map 与链接布局建立
- CE-08: PASS — evidence: 表：di1_full_handoff_frame_round_trip / fill_map_tables_commits_each_family_with_its_own_count / test_validate_requiring_sources_rejects_records_from_the_other_input / test_dispatch_getinfo_kinfo_wired_to_data_copy_vmcheck / dtb_source_capacity_is_reachable_at_exactly_forty / gated_loader_runs_gate_before_any_segment_write；各测试带变异说明并真断言

SUBAGENT WORK END
