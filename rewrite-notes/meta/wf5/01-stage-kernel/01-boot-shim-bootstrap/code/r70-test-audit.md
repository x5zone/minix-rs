<!-- wf5 {"body_sha": "b922cfb8d2877fa78248b3e8ff9d66982ecddc7ce42d767a90aa83731a997e16", "commit": "f5dc367a3d1fd96228c26d533d1398226f8d7221", "dispatch": "ses_wf501bootcode70testada07453451f1", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r70-02d44674/inputs/body-ch12-0839851b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r70-02d44674/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r70", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照: §Ch1. 核心抽象, §Ch3. 决策清单
- §Ch1. 核心抽象 OK — 对照: §Ch2. 四条不变量, fact:fact#F1
- §Ch2. 四条不变量 RESOLVED — F-a1974b06322a — "覆盖审计报 `FreeSpanWithoutMemorySource` 或 `ReservedSpanWithoutSource`"
- §Ch3. 决策清单 OK — 对照: §Ch1. 核心抽象, §Ch4. 衔接声明
- §Ch4. 衔接声明 OK — 对照: §Ch2. 四条不变量, §Ch3. 决策清单, body-ch12:§2.2

## Probes
- 变异: [audit_source_coverage_for](os/libs/minix-boot/src/memmap_source.rs) 把 records_cover/records_cover_mixed 的 `rs <= cursor` 去掉 → `cargo test -p minix-boot memmap_source::tests` → 2 条晚起点负例红（free 报 FreeSpanWithoutMemorySource、reserved 报 ReservedSpanWithoutSource），恢复后 15 条 source_audit 全绿
- CE-01: PASS — evidence: 表：机械层 failures=[]; warnings=CE-02/CE-05/CE-06/CE-08; freeze_failures=[]
- 覆盖表: 条目=[audit_source_coverage_for](os/libs/minix-boot/src/memmap_source.rs) 自由区间起点晚于首条记录；后果=A；可达=host；现有测试=source_audit_rejects_a_free_span_whose_first_record_starts_late；变红改动=records_cover 去掉 `rs <= cursor`；verdict=OK
- 覆盖表: 条目=[audit_source_coverage_for](os/libs/minix-boot/src/memmap_source.rs) 保留区间起点晚于首条记录；后果=A；可达=host；现有测试=source_audit_rejects_a_reserved_span_whose_first_record_starts_late；变红改动=records_cover_mixed 去掉 `rs <= cursor`；verdict=OK
- 覆盖表: 条目=[audit_source_coverage_for](os/libs/minix-boot/src/memmap_source.rs) 权威过滤（另一输入不得代偿）；后果=A/B；可达=host；现有测试=uefi_projection_cannot_be_covered_by_a_dtb_memory_record / reserved_projection_is_also_authority_filtered；变红改动=admitted 去掉 input_object 比较；verdict=OK
- 覆盖表: 条目=[audit_source_coverage_for](os/libs/minix-boot/src/memmap_source.rs) 非物理域记录不得解释物理投影；后果=A；可达=host；现有测试=the_source_audit_ignores_non_physical_records；变红改动=admitted 去掉 address_domain 判定；verdict=OK
- 覆盖表: 条目=[audit_source_coverage_for](os/libs/minix-boot/src/memmap_source.rs) 声明保留向外取整 vs 固件前缀原样；后果=B；可达=host；现有测试=source_audit_accepts_an_unaligned_declared_reservation / source_audit_does_not_widen_a_firmware_prefix_record；变红改动=把 FirmwarePrefix 也按 outward 取整；verdict=OK
- 覆盖表: 条目=[WIRE_MEMMAP_CAP](os/libs/minix-boot/src/handoff_v1.rs)/[WIRE_RESERVED_CAP](os/libs/minix-boot/src/handoff_v1.rs) 字面量；后果=B；可达=host；现有测试=wire_tag_constants_are_pinned / arena_partition_arithmetic_matches_the_design；变红改动=把 128 与 256 两个常量互换；verdict=OK
- 覆盖表: 条目=[WireSourceRecord](os/libs/minix-boot/src/handoff_v1.rs) 字段偏移/72 B；后果=B；可达=host；现有测试=handoff_v1 编译期 layout gate + di1_wire_plain_fixed_width_round_trip_guard；变红改动=把 raw_type 偏移断言由 68 改 69；verdict=OK
- 覆盖表: 条目=[BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs) 信封 128 B 与偏移；后果=B；可达=host；现有测试=编译期 layout gate + di1_full_handoff_frame_round_trip；变红改动=把 size 字段偏移断言由 8 改 12；verdict=OK
- 覆盖表: 条目=[KinfoStruct](os/libs/minix-types/src/types/kinfo.rs) 五字段偏移与 32 B；后果=B；可达=host；现有测试=test_kinfo_layout_frozen / test_kinfo_payload_field_mapping；变红改动=交换 release 与 version 字段；verdict=OK
- 覆盖表: 条目=[PARAM_BUF_CAP](os/libs/minix-boot/src/boot_params.rs) 容量边界与整条记录丢弃；后果=B；可达=host；现有测试=a_record_that_exactly_fills_the_buffer_is_kept / drops_tail_records_whole_at_capacity / caps_the_output_at_the_smaller_of_out_len_and_param_cap；变红改动=把 capacity 比较的 `<=` 改 `<`；verdict=OK
- 覆盖表: 条目=[BootStorage](os/libs/minix-boot/src/boot_storage.rs) 每族二次 fill panic；后果=A；可达=host；现有测试=fill_map_tables_twice_is_refused / fill_modules_twice_is_refused / fill_platform_twice_is_refused / fill_param_twice_is_refused / fill_source_records_twice_is_refused；变红改动=删掉 `Option::is_none` 断言；verdict=OK
- 覆盖表: 条目=[BootStorage](os/libs/minix-boot/src/boot_storage.rs) fill 超容量 panic；后果=A；可达=host；现有测试=fill_modules_past_capacity_panics / fill_platform_past_capacity_panics / fill_param_past_capacity_panics / fill_source_records_past_capacity_panics / fill_map_tables_past_capacity_panics / fill_map_tables_past_reserved_capacity_panics；变红改动=删掉 counts 容量断言；verdict=OK
- 覆盖表: 条目=[load_boot_modules_into](os/boot-shim/src/loader.rs) 缺模块/分配失败/槽位数不足；后果=A；可达=host；现有测试=test_load_boot_modules_panics_on_missing / load_boot_modules_panics_when_allocation_fails / load_boot_modules_rejects_a_short_slot_array；变红改动=把缺模块 panic 改为 skip；verdict=OK
- 覆盖表: 条目=[load_kernel_with_loader_gated](os/boot-shim/src/loader.rs) 入口≠首个 PT_LOAD VMA；后果=A；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma / gated_loader_runs_gate_before_any_segment_write；变红改动=删掉 entry/VMA assert_eq；verdict=OK
- 覆盖表: 条目=[load_segments_into_phys_memory](os/boot-shim/src/loader.rs) 源/目标重叠在首字节写入前拒绝；后果=A；可达=host；现有测试=source_destination_overlap_stops_before_any_segment_write / test_load_segments_into_phys_memory_rejects_overlapping_elf；变红改动=删掉 first_source_destination_overlap 调用；verdict=OK
- 覆盖表: 条目=[run_self_boot](os/kernel-image/src/bootface_common.rs) 六个 halt 臂；后果=A；可达=qemu/审阅；现有测试=test-kernel-image-riscv64-bootface.sh（magic bad、no BootFileTable、module placement failed）+ 设计 §Ch4 记录其余臂无法稳定合成；变红改动=删掉 table_magic_ok 过滤；verdict=OK（qemu-scope 未列其余 halt 臂；§Ch4 已记录由 fail-closed 分支与代码审阅兜底，不强行造夹具）
- 覆盖表: 条目=[getinfo_kinfo](os/kernel/src/misc.rs)/[kinfo_payload](os/kernel/src/misc.rs) E2BIG 与拷贝源接线；后果=A；可达=host；现有测试=test_dispatch_getinfo_kinfo_wired_to_data_copy_vmcheck / test_kinfo_payload_field_mapping；变红改动=把拷贝源改成另一个结构或去掉 val_len 检查；verdict=OK

SUBAGENT WORK END
