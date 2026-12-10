<!-- wf5 {"body_sha": "479a34b3b657e7bf717e7ad4a8b9a75ea210c58c49a76a3607345544c680eb69", "commit": "688b9a3d23655dffbb110d200294f700b5e3cd70", "dispatch": "ses_wf501bootcode64testaf765c59ab95e", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r64-f1d7a45f/inputs/body-ch12-0839851b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r64-f1d7a45f/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r64", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

- [P3] §Ch4. 衔接声明 — 失败路径覆盖：[run_self_boot](os/kernel-image/src/bootface_common.rs) 的 DTB 对齐/DTB header 越界/DTB blob 越界/DTB container invalid/bump pool exhausted/no usable /memory reg 六个 halt 臂宿主不可达（该 bin `test = false`），qemu 脚本仅覆盖 DTB magic bad、no BootFileTable (chosen)、module placement failed 三条负例 — 补对应 qemu 负例，或按纯硬件 fail-closed 路径登记豁免并记录原因（不改位置判定）。

## Verdicts

- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: fact:fact#F1, body-ch12:§1, body-ch12:§1.1, body-ch12:§2
- §Ch1. 核心抽象 OK — 依据: fact:fact#F1, fact:fact#F3, body-ch12:§1.1, body-ch12:§1.3
- §Ch2. 四条不变量 OK — 依据: fact:fact#F2, body-ch12:§1.2, body-ch12:§2, body-ch12:§2.1
- §Ch3. 决策清单 OK — 依据: fact:fact#F5, fact:fact#F4, body-ch12:§2.2, body-ch12:§2.3
- §Ch4. 衔接声明 OK — 依据: fact:fact#F3, fact:fact#非主线, body-ch12:§2.3, body-ch12:§2.0

## Probes

- CE-01: PASS — evidence: 表：failures=[]、warnings=[CE-02, CE-05, CE-06, CE-08]（CE-01 不在 warnings）、freeze_failures=[]；scope crate 根 #![no_std]（minix-boot/minix-types/kernel 直写，boot-shim 为 cfg_attr(not(test), no_std)）。
- 变异: [normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) 把 `let cap = out.len().min(PARAM_BUF_CAP)` 改坏为 `let cap = out.len()` → TMPDIR=$PWD/../tmp cargo test -j 1 -p minix-boot caps_the_output_at_the_smaller_of_out_len_and_param_cap --target-dir ../target → exit 101（红，命中 "writes must stop at PARAM_BUF_CAP, not at the caller's length"）→ 还原后 exit 0（绿）。
- 双向对账: 设计 §Ch2 D-I1 的「布局守卫 + fixed-width plain round-trip」↔ di1_wire_plain_fixed_width_round_trip_guard / di1_full_handoff_frame_round_trip；§Ch3 P-6 的「越界与低于 buf_base 各一夹具」↔ test_load_segments_into_buffer_too_small_writes_nothing / test_load_segments_into_buffer_skips_segments_below_the_base；§Ch3 P-7 的「32B+4B padding」↔ test_kinfo_layout_frozen / test_kinfo_payload_field_mapping；§Ch3 P-6-B 的 from_tag(1) 拒绝 ↔ wire_source_decode_rejects_noncanonical_images；无声称而缺失的测试名。
- 真机脚本契约: qemu-tests/test-kernel-image-riscv64-bootface.sh grep 的生产串口字面量 boot file table pa / DTB magic bad / no BootFileTable (chosen) / module placement failed / DTB parse failed 均在 [bootface_common](os/kernel-image/src/bootface_common.rs) 中以字符串字面量存在，无失效期望。
- 未复报: F-cbb008bef456 / F-a7e8dcc1f1a1 / F-c94f91ec00f1（作者已豁免，按派发提示不再重报）；本轮仅一条 P3 记录级。
- 覆盖表: 条目=BOOT_HANDOFF_V1_MAGIC/VERSION@[handoff_v1.rs](os/libs/minix-boot/src/handoff_v1.rs)；后果=B；可达=host；现有测试=wire_tag_constants_are_pinned；变红改动=改 magic/version 常量值；verdict=OK
- 覆盖表: 条目=WIRE_MEMMAP_CAP=128/WIRE_RESERVED_CAP=256@[handoff_v1.rs](os/libs/minix-boot/src/handoff_v1.rs)；后果=B；可达=host；现有测试=arena_partition_arithmetic_matches_the_design + const 断言；变红改动=128→127；verdict=OK
- 覆盖表: 条目=WIRE_MODULE_CAP/WIRE_PLATFORM_CAP/WIRE_PARAM_CAP/WIRE_SOURCES_CAP/WIRE_SOURCE_RECORD_SIZE@[handoff_v1.rs](os/libs/minix-boot/src/handoff_v1.rs)；后果=B；可达=host；现有测试=arena_partition_arithmetic_matches_the_design；变红改动=任一 CAP 字面量；verdict=OK
- 覆盖表: 条目=WIRE_PARAM_OFFSET=6848/WIRE_END=7872/WIRE_SOURCES_END=29184/envelope_offsets@[handoff_v1.rs](os/libs/minix-boot/src/handoff_v1.rs)；后果=B；可达=host；现有测试=di1_full_handoff_frame_round_trip + const 断言；变红改动=改分区偏移常量；verdict=OK
- 覆盖表: 条目=WireSourceRecord 72B 与字段偏移@[handoff_v1.rs](os/libs/minix-boot/src/handoff_v1.rs)；后果=B；可达=host；现有测试=di1_wire_plain_fixed_width_round_trip_guard + const 断言；变红改动=换字段宽度/偏移；verdict=OK
- 覆盖表: 条目=WireSourceRecord::decode 非规范/非物理失败臂@[handoff_v1.rs](os/libs/minix-boot/src/handoff_v1.rs)；后果=A/C；可达=host；现有测试=wire_source_decode_rejects_noncanonical_images；变红改动=删 end_hi>1 或 tag/域拒绝；verdict=OK
- 覆盖表: 条目=SourceRange 128 位末端@[handoff_v1.rs](os/libs/minix-boot/src/handoff_v1.rs)；后果=A；可达=host；现有测试=wire_source_record_round_trips_a_128_bit_end；变红改动=丢 end_hi 半字；verdict=OK
- 覆盖表: 条目=PARAM_BUF_CAP=1024@[boot_params.rs](os/libs/minix-boot/src/boot_params.rs)；后果=B/A；可达=host；现有测试=caps_the_output_at_the_smaller_of_out_len_and_param_cap；变红改动=删 .min(PARAM_BUF_CAP)（本轮已变异验证红）；verdict=OK
- 覆盖表: 条目=ARCH 生成/内部键拒绝@[boot_params.rs](os/libs/minix-boot/src/boot_params.rs)；后果=A；可达=host；现有测试=generates_arch_first / arch_name_is_the_compile_target / rejects_internal_key_override；变红改动=删内部键拒绝分支；verdict=OK
- 覆盖表: 条目=首重键优先/整条丢弃@[boot_params.rs](os/libs/minix-boot/src/boot_params.rs)；后果=A；可达=host；现有测试=first_duplicate_key_wins / drops_tail_records_whole_at_capacity；变红改动=改去重或丢弃策略；verdict=OK
- 覆盖表: 条目=fill_* 二次提交 panic 族@[boot_storage.rs](os/libs/minix-boot/src/boot_storage.rs)；后果=C；可达=host；现有测试=fill_{modules,platform,param,source_records,map_tables}_twice_is_refused；变红改动=删 assert!(is_none)；verdict=OK
- 覆盖表: 条目=fill_* 超容量 panic 族（含 reserved）@[boot_storage.rs](os/libs/minix-boot/src/boot_storage.rs)；后果=A/C；可达=host；现有测试=fill_*_past_capacity_panics / fill_map_tables_past_reserved_capacity_panics；变红改动=改 <= 为无界；verdict=OK
- 覆盖表: 条目=report() 只暴露已提交前缀@[boot_storage.rs](os/libs/minix-boot/src/boot_storage.rs)；后果=A；可达=host；现有测试=report_exposes_only_the_committed_prefixes / empty_storage_exposes_no_tables；变红改动=unwrap_or(0)→容量常量；verdict=OK
- 覆盖表: 条目=MapCounts 双表分计@[boot_storage.rs](os/libs/minix-boot/src/boot_storage.rs)；后果=A；可达=host；现有测试=fill_map_tables_commits_each_family_with_its_own_count；变红改动=两表共用同一计数；verdict=OK
- 覆盖表: 条目=validate_view 布局守卫族@kernel_info.rs；后果=A/C；可达=host；现有测试=test_validate_rejects_{zero_kern_size,empty_memmap,unaligned_*,overlapping_*,span_overflow,zero_length_*} / test_validate_accepts_touching_*；变红改动=删任一 assert；verdict=OK
- 覆盖表: 条目=check_boot_postconditions 4GiB 下界@kernel_info.rs；后果=A；可达=host；现有测试=test_boot_postconditions_reject_low_virtual_base / exactly_u32_max / accept_just_above；变红改动=>→>=；verdict=OK
- 覆盖表: 条目=validate_requiring_sources 权威过滤@kernel_info.rs；后果=A；可达=host；现有测试=test_validate_requiring_sources_rejects_records_from_the_other_input / refuses_missing_authority / does_not_borrow_another_inputs_coverage；变红改动=删 authority 过滤；verdict=OK
- 覆盖表: 条目=authority_has_source_record@kernel_info.rs；后果=A；可达=host；现有测试=authority_binding_requires_a_record_from_the_declared_input；变红改动=input_object 比对改为任意记录；verdict=OK
- 覆盖表: 条目=kern_stack_top 溢出@kernel_info.rs；后果=A；可达=host；现有测试=kernel_stack_top_rejects_overflow；变红改动=checked_add→+；verdict=OK
- 覆盖表: 条目=DTB_MEMMAP_MAX=8/DTB_MRB_MAX=16/DTB_SOURCE_CAP=40@[memmap_source.rs](os/libs/minix-boot/src/memmap_source.rs)；后果=B/A；可达=host；现有测试=dtb_more_than_capacity_is_rejected / dtb_source_capacity_is_reachable_at_exactly_forty / push_source_refuses_the_record_past_capacity；变红改动=改容量常量；verdict=OK
- 覆盖表: 条目=InputObjectId/AddressDomain tag@[memmap_source.rs](os/libs/minix-boot/src/memmap_source.rs)；后果=B；可达=host；现有测试=wire_tag_constants_are_pinned / ram_authority_has_no_arbitrary_constructor；变红改动=改 tag 值；verdict=OK
- 覆盖表: 条目=audit_source_coverage_for 权威过滤@[memmap_source.rs](os/libs/minix-boot/src/memmap_source.rs)；后果=A；可达=host；现有测试=uefi_projection_cannot_be_covered_by_a_dtb_memory_record / reserved_projection_is_also_authority_filtered；变红改动=去 authority 参数；verdict=OK
- 覆盖表: 条目=push_span 向内取整/无整页丢弃@[memmap_source.rs](os/libs/minix-boot/src/memmap_source.rs)；后果=A；可达=host；现有测试=unaligned_memory_reg_projects_inward / dtb_unaligned_memory_range_without_a_whole_page_projects_to_nothing；变红改动=rounddown→roundup；verdict=OK
- 覆盖表: 条目=声明保留向外取整@[memmap_source.rs](os/libs/minix-boot/src/memmap_source.rs)；后果=A；可达=host；现有测试=source_audit_accepts_an_unaligned_declared_reservation / dtb_unaligned_reserved_range_projects_outward；变红改动=审计 outward→raw；verdict=OK
- 覆盖表: 条目=截断 reg 拒绝族@[memmap_source.rs](os/libs/minix-boot/src/memmap_source.rs)；后果=A/C；可达=host；现有测试=dtb_truncated_{memory_reg,reg_tail_after_a_complete_tuple,reserved_reg_tail_after_a_complete_tuple,reserved_reg}_is_rejected；变红改动=删 reg_value_has_whole_tuples 检查；verdict=OK
- 覆盖表: 条目=冲突/重叠/状态拒绝族@[memmap_source.rs](os/libs/minix-boot/src/memmap_source.rs)；后果=A/C；可达=host；现有测试=dtb_{ordinary_and_reusable_same_range_is_a_conflict,partial_overlap_of_memory_ranges_is_rejected,disabled_memory_node_is_rejected,hotpluggable_memory_is_rejected}；变红改动=删对应 Err 臂；verdict=OK
- 覆盖表: 条目=compute_kernel_layout 错误臂族@[loader.rs](os/boot-shim/src/loader.rs)；后果=A/C；可达=host；现有测试=test_compute_kernel_layout_rejects_{without_load_segments,filesz_greater_than_memsz,paddr_memsz_overflow,truncated_mid_segment}；变红改动=吞掉 Err；verdict=OK
- 覆盖表: 条目=segment_spans 回绕守卫@[loader.rs](os/boot-shim/src/loader.rs)；后果=A；可达=host；现有测试=segment_spans_rejects_a_wrapping_span / load_segments_reject_both_wrapping_arms；变红改动=checked_add→wrapping_add；verdict=OK
- 覆盖表: 条目=源/目的重叠门@[loader.rs](os/boot-shim/src/loader.rs)；后果=A；可达=host；现有测试=source_destination_overlap_stops_before_any_segment_write / test_first_source_destination_overlap_detects_cross_segment；变红改动=跳过 first_source_destination_overlap；verdict=OK
- 覆盖表: 条目=layout_gate 先于写入 + entry==VMA@[loader.rs](os/boot-shim/src/loader.rs)；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write / gated_loader_rejects_entry_not_equal_to_first_load_vma；变红改动=gate 移到 copy 后 / 删 assert_eq；verdict=OK
- 覆盖表: 条目=sanity-check 零写入@[loader.rs](os/boot-shim/src/loader.rs)；后果=A；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing；变红改动=改边校验边写；verdict=OK
- 覆盖表: 条目=低于 buf_base 跳过/BSS 清零@[loader.rs](os/boot-shim/src/loader.rs)；后果=A；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base / test_bss_region_is_zeroed_after_load；变红改动=重定位到 offset 0 / 不清零；verdict=OK
- 覆盖表: 条目=模块槽/分配失败/缺模块 panic@[loader.rs](os/boot-shim/src/loader.rs)；后果=C；可达=host；现有测试=load_boot_modules_rejects_a_short_slot_array / panics_when_allocation_fails / panics_on_missing；变红改动=删 panic；verdict=OK
- 覆盖表: 条目=elf_file_end 取最高末端@[loader.rs](os/boot-shim/src/loader.rs)；后果=A；可达=host；现有测试=test_elf_file_end_uses_the_highest_segment_end / non_elf_is_none / malformed_segment_is_none；变红改动=取最后条目而非 max；verdict=OK
- 覆盖表: 条目=KinfoStruct 32B 字段布局@[kinfo.rs](os/libs/minix-types/src/types/kinfo.rs)；后果=B；可达=host；现有测试=test_kinfo_layout_frozen；变红改动=改字段宽度/顺序；verdict=OK
- 覆盖表: 条目=kinfo_payload 字段映射与 GET_KINFO copy@[misc.rs](os/kernel/src/misc.rs)；后果=A；可达=host；现有测试=test_kinfo_payload_field_mapping / test_dispatch_getinfo_kinfo_wired_to_data_copy_vmcheck；变红改动=换字段或常量；verdict=OK
- 覆盖表: 条目=run_self_boot DTB magic/BootFileTable/module placement halt 臂@[bootface_common.rs](os/kernel-image/src/bootface_common.rs)；后果=A；可达=qemu；现有测试=DTB magic bad / no BootFileTable (chosen) / module placement failed 负例（test-kernel-image-riscv64-bootface.sh）；变红改动=删对应 magic/门检查；verdict=OK
- 覆盖表: 条目=run_self_boot DTB 对齐/边界/容器/bump 耗尽/no usable memory halt 臂@[bootface_common.rs](os/kernel-image/src/bootface_common.rs)；后果=A；可达=qemu（需伪造固件夹具）；现有测试=无负例（见 P3）；变红改动=删对应 halt 门；verdict=存疑

SUBAGENT WORK END
