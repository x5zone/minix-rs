<!-- wf5 {"body_sha": "984404dc0ba7a9e03db80ed8acc2c71d7ad957096919437538dd20c1151be751", "commit": "038f28427896e207a40c45b02db2edbea7cbc15e", "dispatch": "ses_wf501bootcode75testae91140e93de0", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r75-e0010230/inputs/body-ch12-0839851b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r75-e0010230/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r75", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
DISPATCH-ID: r75-e0010230

## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch2. 四条不变量 OK — 依据: §Ch2. 四条不变量, §Ch1. 核心抽象
- §Ch3. 决策清单 OK — 依据: §Ch3. 决策清单, §Ch2. 四条不变量
- §Ch4. 衔接声明 OK — 依据: §Ch4. 衔接声明, §Ch3. 决策清单

## Probes
- CE-01: PASS — evidence: 表：failures=[]，warnings 为 CE-02/CE-05/CE-06/CE-08(REPORT)
- 变异演练: [validate_view](os/libs/minix-boot/src/kernel_info.rs) 把 `assert!(r.len > 0, "KernelInfo: {list_name}[{i}] has zero length");` 改坏为 `assert!(r.len >= 0, ...)` → `TMPDIR=$PWD/../tmp cargo test --target-dir ../target -p minix-boot test_validate_rejects_zero_length_memmap` → exit 101（红；`test did not panic as expected`）；还原同一行后同命令 1 passed（绿）
- 变异: §Ch2/`validate_view` 的零长内存区间守卫是本轮实测对象：具名用例真的抵达该 panic 臂，改坏必红，不是空转断言。
- 覆盖表: 条目=FileLoader::read_required 缺文件 panic；后果=A；可达=host；现有测试=test_read_required_panics_on_missing_kernel；变红改动=`None => panic!` 改为返回空借用；verdict=OK
- 覆盖表: 条目=load_boot_modules_into 槽位数组宽度 assert；后果=A；可达=host；现有测试=load_boot_modules_rejects_a_short_slot_array；变红改动=`assert!(out.len() >= MODULE_NAMES.len())` 改为恒真；verdict=OK
- 覆盖表: 条目=load_boot_modules_into 缺模块 fail-fast；后果=A；可达=host；现有测试=test_load_boot_modules_panics_on_missing；变红改动=`unwrap_or_else(panic)` 改为跳过该槽；verdict=OK
- 覆盖表: 条目=load_boot_modules_into 分配失败 fail-fast；后果=A；可达=host；现有测试=load_boot_modules_panics_when_allocation_fails；变红改动=`unwrap_or_else(panic)` 改为 `unwrap_or(0)`（宿主以崩溃观测）；verdict=OK
- 覆盖表: 条目=load_segments_into_buffer 先验后写（sanity-check loop）；后果=A；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing；变红改动=把 `mem_end > buf.len()` 的检查移到 load loop 内；verdict=OK
- 覆盖表: 条目=load_segments_into_phys_memory 只接受 ValidatedKernelImage（段间物理重叠门）；后果=A；可达=host；现有测试=test_load_segments_into_phys_memory_rejects_overlapping_elf + test_first_overlapping_pair_overlap/abutting/disjoint；变红改动=`first_overlapping_pair` 恒返回 None；verdict=OK
- 覆盖表: 条目=load_kernel_with_loader_gated 的 e_entry==kern_virt_base assert；后果=A；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma；变红改动=删 `assert_eq!(entry_point, kern_virt_base)`（变异表现为宿主 abort，用例注释已写明）；verdict=OK
- 覆盖表: 条目=load_kernel_with_loader_gated 的 layout_gate 先于段体写入；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（gate 内读 0xA5 哨兵）；变红改动=把 `layout_gate(&image.layout())` 移到 `load_segments_into_phys_memory` 之后；verdict=OK
- 覆盖表: 条目=segment_spans 的 paddr+memsz checked_add；后果=A；可达=host；现有测试=segment_spans_rejects_a_wrapping_span + load_segments_reject_both_wrapping_arms；变红改动=`checked_add` 改 `wrapping_add`；verdict=OK
- 覆盖表: 条目=load_boot_modules_into 的 ELF 截尾与页尾清零；后果=A；可达=host；现有测试=test_load_boot_modules_into_trims_elf_to_file_end + test_load_boot_modules_loads_all_in_contract_order + test_elf_file_end_*；变红改动=`elf_file_end(data).unwrap_or(data.len())` 改为恒取全长；verdict=OK
- 覆盖表: 条目=run_self_boot 的 BootFileTable magic / no BootFileTable / module placement failed 三臂；后果=A；可达=qemu；现有测试=os/qemu-tests/test-kernel-image-riscv64-bootface.sh 的 B1/B2/B3 与 bad-table 负例；变红改动=删 `table_magic_ok` filter 或让 `module_table_ok` 拒绝分支继续；verdict=OK
- 覆盖表: 条目=run_self_boot 的 DTB 对齐/header 越界/blob 越界/container/parse/bump/无 /memory 七臂；后果=A；可达=host 不可达，qemu 按 §Ch4 明文的「固定放置 DTB、无法稳定合成」兜底；现有测试=（无具名负例；§Ch4 声明由 bin fail-closed 与代码审阅兜底）；变红改动=把 `dtb_bounded` 移到 slice 建立之后；verdict=OK
- 覆盖表: 条目=kinfo_payload 五字段 + 4 B `_padding` 零值；后果=B；可达=host；现有测试=test_kinfo_payload_field_mapping + test_dispatch_getinfo_kinfo_wired_to_data_copy_vmcheck；变红改动=`user_sp` 改 `USER_STACK_TOP - 1` 或 `_padding` 改 `[1; 4]`；verdict=OK
- 覆盖表: 条目=getinfo_kinfo 的 E2BIG 与 wired copy；后果=C；可达=host；现有测试=test_dispatch_getinfo_kinfo_wired_to_data_copy_vmcheck（短 val_len → E2BIG，全长 → 记录源字节并 VmSuspend）；变红改动=把 `val_len > 0 && length > val_len` 改恒假；verdict=OK
- 覆盖表: 条目=KinfoStruct 32 B 与偏移 0/8/12/16/22；后果=B；可达=host；现有测试=test_kinfo_layout_frozen；变红改动=把 `_padding` 移到 `version` 前（`version` 偏移断言红）；verdict=OK
- 覆盖表: 条目=normalize_param_buf 的 PARAM_BUF_CAP 上限与整条丢弃；后果=B；可达=host；现有测试=caps_the_output_at_the_smaller_of_out_len_and_param_cap + drops_tail_records_whole_at_capacity + a_record_that_exactly_fills_the_buffer_is_kept；变红改动=删 `out.len().min(PARAM_BUF_CAP)` 的 `.min`；verdict=OK
- 覆盖表: 条目=normalize_param_buf 的 ARCH/BOARD 内部键拒绝；后果=C；可达=host；现有测试=rejects_internal_key_override + space_separated_generated_keys_are_rejected + rejects_internal_keys_before_a_second_equals；变红改动=删 ARCH 与 BOARD 的内部键拒绝分支；verdict=OK
- 覆盖表: 条目=BootStorage::fill_* 五族二次提交 panic；后果=C；可达=host；现有测试=fill_map_tables_twice_is_refused + fill_modules_twice_is_refused + fill_platform_twice_is_refused + fill_param_twice_is_refused + fill_source_records_twice_is_refused；变红改动=任删一族 `assert!(self.*.is_none())`；verdict=OK
- 覆盖表: 条目=BootStorage 容量边界（等号接受、越界 panic，memmap/reserved 分族）；后果=B；可达=host；现有测试=fill_at_exact_capacity_is_accepted + fill_modules_past_capacity_panics + fill_platform_past_capacity_panics + fill_param_past_capacity_panics + fill_source_records_past_capacity_panics + fill_map_tables_past_capacity_panics + fill_map_tables_past_reserved_capacity_panics；变红改动=`<=` 改 `<`；verdict=OK
- 覆盖表: 条目=BootReport::report 只暴露已提交前缀（含两表各自计数）；后果=C；可达=host；现有测试=empty_storage_exposes_no_tables + report_exposes_only_the_committed_prefixes + fill_map_tables_commits_each_family_with_its_own_count + fill_source_records_exposes_the_committed_prefix；变红改动=`unwrap_or(0)` 改为对应 `WIRE_*_CAP`；verdict=OK
- 覆盖表: 条目=WireSourceRecord 72 B/字段偏移/kind/origin/input/domain 标签常量；后果=B；可达=host；现有测试=wire_tag_constants_are_pinned + source_kind_and_origin_tags_are_pinned_to_wire_values + di1_wire_plain_fixed_width_round_trip_guard + 模块底部 const 布局门；变红改动=`KIND_UEFI_EXCLUDED` 7 改 6 或把 `raw_type` 偏移改 64；verdict=OK
- 覆盖表: 条目=BootHandoffV1 128 B/版本 10/18 个字段偏移与 arena_len；后果=B；可达=host；现有测试=wire_tag_constants_are_pinned + di1_full_handoff_frame_round_trip + 模块底部 const `assert!`（size 128、version/size/ram_authority/… 偏移）；变红改动=把 `BOOT_HANDOFF_V1_VERSION` 10 改 11 或把 `root_page` 移到 `kern_size` 前；verdict=OK
- 覆盖表: 条目=WireSourceRecord::decode 的非规范映像拒绝（end_hi/origin 零字/DTB 与 UEFI 规范零字/非物理域）；后果=C；可达=host；现有测试=wire_source_decode_rejects_noncanonical_images + every_source_kind_and_origin_round_trips + wire_source_record_round_trips_a_128_bit_end；变红改动=删 `if self.end_hi > 1` 或删 `payload_ok`；verdict=OK
- 覆盖表: 条目=WIRE_MEMMAP_CAP=128 / WIRE_RESERVED_CAP=256 / arena 偏移与 29184 端点；后果=B；可达=host；现有测试=arena_partition_arithmetic_matches_the_design + 模块底部 const `assert!`（含 WIRE_SOURCES_END==29184）；变红改动=把 WIRE_RESERVED_CAP 改 128 或 WIRE_MEMMAP_OFFSET 改 512；verdict=OK
- 覆盖表: 条目=KernelInfo::validate_view 的全部守卫（kern_size>0、memmap 非空、平台源 null/kind/溢出、两表升序与重叠、跨表重叠、内核与模块及模块间重叠、零长/页对齐/溢出、param 上限、strict 名/记录/权威/覆盖、内核跨度覆盖）；后果=A；可达=host；现有测试=test_validate_rejects_zero_length_memmap（本轮变异靶）+ 同文件 40 余个 should_panic/正例（zero_kern_size/empty_memmap/unaligned_*/unordered_*/overlapping_*/overflow_*/strict_* 等）；变红改动=任删一条 assert 均有对应用例红；verdict=OK
- 覆盖表: 条目=authority_has_source_record 只按 input_object 绑定；后果=A；可达=host；现有测试=authority_binding_requires_a_record_from_the_declared_input + test_validate_requiring_sources_refuses_missing_authority + test_validate_requiring_sources_does_not_borrow_another_inputs_coverage；变红改动=`input_object()` 改恒返回 UefiMemoryMap；verdict=OK
- 覆盖表: 条目=audit_source_coverage_for 的权威过滤与逐类取整（声明向外、固件前缀不扩）；后果=A；可达=host；现有测试=uefi_projection_cannot_be_covered_by_a_dtb_memory_record + reserved_projection_is_also_authority_filtered + source_audit_does_not_widen_a_firmware_prefix_record + source_audit_accepts_an_unaligned_declared_reservation + source_audit_chains_adjacent_memory/reserved_records；变红改动=把 `authority.is_none_or(...)` 改恒真，或把 FirmwarePrefix 也按 outward 取整；verdict=OK
- 覆盖表: 条目=SourceRange::projectable_end 与 declared_page_range 的 2^64 边界；后果=B；可达=host；现有测试=physical_range_expresses_the_top_page + dtb_memory_range_ending_at_2_64_is_refused_as_unsupported_end + dtb_reservation_ending_at_2_64_is_refused_as_unsupported_end + dtb_top_partial_page_reservation_is_refused_as_unsupported_end；变红改动=`< PHYS_END` 改 `<= PHYS_END`；verdict=OK
- 覆盖表: 条目=reg 非整元组长度的两臂拒绝（/memory 与 /reserved-memory）；后果=C；可达=host；现有测试=dtb_truncated_reg_tail_after_a_complete_tuple_is_rejected + dtb_truncated_reserved_reg_tail_after_a_complete_tuple_is_rejected + dtb_truncated_memory_reg_is_rejected + dtb_truncated_reserved_reg_is_rejected；变红改动=删 `reg_value_has_whole_tuples` 调用；verdict=OK
- 覆盖表: 条目=KernelInfo::kern_stack_top 的 checked_add；后果=A；可达=host；现有测试=kernel_stack_top_rejects_overflow；变红改动=`checked_add` 改 `wrapping_add` 或改 `kern_phys_base` 作被加数；verdict=OK
- 未读懂处: 无（必读集九份 Rust/C 文件全读；C 侧只作行为对照，不参与测试判据）
- 可删句: 无
- 回读: 设计 §Ch2 D-I1 的「布局守卫 + 固定宽度 plain round-trip」对应 handoff_v1 的 const 布局门与 di1 两用例；D-I2 的「两臂 truncation 拒绝」对应 memmap_source 的四个截尾用例；D-I3 的「一次提交」对应 boot_storage 的五个二次提交 panic 用例；D-I4 的严/宽两级对应 kernel_info 的 validate_before_tables 与 validate_requiring_sources 用例组
- 结构判定: 本单元无「声称的测试名在代码里不存在」的虚构项；loader 41/41、minix-boot 264/264 在审计副本上绿（命令见变异演练）；三架构的测试替身没有越过 mock 独自成证（loader 用例走共享取件逻辑，boot 面差异由 qemu 与设计兜底承担）
- 自评: 未发现 P0/P1/P2；P3 亦无（测试注释与覆盖面已逐条对上，未把「覆盖还可以更全」升级成 finding）

SUBAGENT WORK END
