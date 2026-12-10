<!-- wf5 {"body_sha": "a4e528a2d5bc41cfe3484c421ac7ac428a49f744824ae3d55c62202df8383961", "commit": "ac84b5718d592e59f812ce690293c6483c284b64", "dispatch": "ses_wf501bootcode69testaa4f59e03f87e", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r69-7b7da910/inputs/body-ch12-0839851b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r69-7b7da910/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r69", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §Ch2. 四条不变量 — 失败路径：来源覆盖审计的可链接判定没有钉住「记录起点晚于当前游标」的缺口形态；把 records_cover 的 rs <= cursor 去掉（records_cover_mixed 同形）后，cargo test -p minix-boot 的 258 项仍全绿，且 free=[0x1000,0x3000) 配唯一 Memory 记录 [0x1800,0x3000) 时前 0x800 字节无来源却被接受。 — 最小修法：补两条负例（free 与 reserved 各一，记录起点落在区间起点后一页）断言 FreeSpanWithoutMemorySource / ReservedSpanWithoutSource；我已实际验证这两条分别杀死两处变异。 — 依据: §Ch2. 四条不变量
- [P3] §Ch2. 四条不变量 — 失败路径：validate_view 排序循环里 w[0] 的溢出 expect 无测试抵达；改成 saturating_add 后 258 项全绿（该臂被后面的每表对齐检查兜底，只有 panic 文本改变）。 — 最小修法：加一条两项夹具（首项 base=u64::MAX-1、len=4，次项 base=u64::MAX）断言 memory region span overflows u64，或删掉这条与每表检查重复的 expect。 — 依据: §Ch2. 四条不变量
- [P3] §Ch3. 决策清单 — 完备性：load_boot_modules_into 对模块页尾的 write_bytes 清零没有断言；删掉该行后 cargo test -p boot-shim load_boot_modules 的 5 项全绿，页尾残留旧内容无法被发现。 — 最小修法：在 test_load_boot_modules_loads_all_in_contract_order 里对 modules[i].start 起的整页未用尾部断言全零。 — 依据: §Ch3. 决策清单
- 变异: [validate_view](os/libs/minix-boot/src/kernel_info.rs) 归并臂 reserved 的 checked_add 改为 saturating_add → cargo test -p minix-boot test_validate_rejects_cross_table_reserved_overflow → exit 101（红，panic 文本不符）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch2. 四条不变量 RESOLVED — F-f9d7853acc9e — "宿主测试经 `BootReport::validate_before_tables` 校验手工构造的布局"
- §Ch2. 四条不变量 OPEN — 依据: §Ch2. 四条不变量, body-ch12:§1.2
- §Ch3. 决策清单 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象

## Probes
- CE-01: PASS — evidence: 表：CE 机械层 failures=[]；warnings=[CE-02,CE-05,CE-06,CE-08]，不含 CE-01
- 回归门范围: 同目录 test-scope/qemu-scope 不在本轮运行目录；QEMU 覆盖按设计 Ch4 的声明核对（见 run_self_boot 覆盖表行）
- 覆盖表: 条目=[validate_view](os/libs/minix-boot/src/kernel_info.rs) kern_size>0；后果=A；可达=host；现有测试=test_validate_rejects_zero_kern_size；变红改动=删 assert!(view.kern_size > 0)；verdict=OK
- 覆盖表: 条目=validate_view memmap 非空；后果=A；可达=host；现有测试=test_validate_rejects_empty_memmap；变红改动=条件改恒真；verdict=OK
- 覆盖表: 条目=validate_view platform_sources 空地址/kind 0/span 溢出；后果=A；可达=host；现有测试=platform_source_null_address_rejected、platform_source_zero_kind_rejected、test_validate_rejects_overflowing_platform_source_span；变红改动=删任一 assert；verdict=OK
- 覆盖表: 条目=validate_view 两表升序与不重叠；后果=A；可达=host；现有测试=test_validate_rejects_unordered_memmap、test_validate_rejects_overlapping_memmap、test_validate_rejects_unordered_reserved、test_validate_rejects_overlapping_reserved；变红改动=升序 `<` 改 `<=`；verdict=OK
- 覆盖表: 条目=validate_view 跨表不重叠归并；后果=A；可达=host；现有测试=test_validate_rejects_memmap_reserved_overlap、test_validate_before_tables_accepts_touching_free_and_reserved、test_validate_accepts_reserved_below_memmap；变红改动=归并 `<=` 改 `<`；verdict=OK
- 覆盖表: 条目=validate_view 内核/模块区间；后果=A；可达=host；现有测试=test_validate_rejects_module_overlapping_kernel_image、test_validate_rejects_modules_overlapping_each_other、test_validate_accepts_touching_boot_modules；变红改动=删 me <= kbase 分支；verdict=OK
- 覆盖表: 条目=validate_view 每表零长度与页对齐；后果=A；可达=host；现有测试=test_validate_rejects_zero_length_memmap、test_validate_rejects_zero_length_reserved、test_validate_rejects_unaligned_memmap_base、test_validate_rejects_unaligned_reserved_base、test_validate_rejects_unaligned_memmap_len、test_validate_rejects_unaligned_reserved_length；变红改动=删 len>0 或 %0x1000 断言；verdict=OK
- 覆盖表: 条目=validate_view strict 模块非空与 param_buf 上界；后果=B；可达=host；现有测试=test_validate_rejects_empty_boot_modules、test_validate_rejects_oversized_param_buf、test_validate_accepts_max_param_buf；变红改动=1024 改 2048；verdict=OK
- 覆盖表: 条目=validate_view 模块名按位置；后果=A；可达=host；现有测试=test_validate_requiring_sources_rejects_misnamed_module_position；变红改动=删 name 比较；verdict=OK
- 覆盖表: 条目=validate_view 权威记录存在与覆盖审计；后果=A；可达=host；现有测试=test_validate_requiring_sources_rejects_an_empty_partition、test_validate_requiring_sources_rejects_records_from_the_other_input、test_validate_requiring_sources_rejects_undercovering_authority_records、test_validate_requiring_sources_does_not_borrow_another_inputs_coverage、test_validate_requiring_sources_accepts_covering_records；变红改动=authority 过滤传 None；verdict=OK
- 覆盖表: 条目=validate_view 内核镜像覆盖（memmap 或 reserved 并集）；后果=A；可达=host；现有测试=test_validate_requiring_sources_accepts_reserved_only_coverage、test_validate_requiring_sources_accepts_adjacent_memmap_union、test_validate_rejects_kernel_span_across_a_memmap_hole；变红改动=删 covered(reserved) 或 union 改单条；verdict=OK
- 覆盖表: 条目=validate_view 排序循环 w[0] 溢出 expect；后果=D；可达=host；现有测试=无；变红改动=checked_add 改 saturating_add；verdict=缺
- 覆盖表: 条目=[audit_source_coverage](os/libs/minix-boot/src/memmap_source.rs) 记录起点必须不晚于游标；后果=A；可达=host；现有测试=无；变红改动=删 rs <= cursor（records_cover 与 records_cover_mixed 两处）；verdict=缺
- 覆盖表: 条目=audit_source_coverage 仅物理域记录可解释投影；后果=A；可达=host；现有测试=the_source_audit_ignores_non_physical_records；变红改动=删 address_domain 判断；verdict=OK
- 覆盖表: 条目=audit_source_coverage free 只认 Memory 类；后果=A；可达=host；现有测试=source_audit_rejects_non_memory_kinds_as_free_sources；变红改动=kind 过滤改恒真；verdict=OK
- 覆盖表: 条目=audit_source_coverage reserved 只认 FirmwarePrefix/ReservedOrdinary/ReservedReusable；后果=A；可达=host；现有测试=source_audit_rejects_a_reserved_span_without_a_reservation_record、source_audit_rejects_a_no_map_record_as_reserved_source；变红改动=把 ReservedNoMap 加入；verdict=OK
- 覆盖表: 条目=audit_source_coverage 声明保留向外取整、固件前缀不取整；后果=A；可达=host；现有测试=source_audit_accepts_an_unaligned_declared_reservation、source_audit_does_not_widen_a_firmware_prefix_record；变红改动=统一成同一种取整；verdict=OK
- 覆盖表: 条目=audit_source_coverage_for 权威过滤；后果=A；可达=host；现有测试=uefi_projection_cannot_be_covered_by_a_dtb_memory_record、reserved_projection_is_also_authority_filtered；变红改动=忽略 authority 参数；verdict=OK
- 覆盖表: 条目=audit_source_coverage 相邻记录可链；后果=A；可达=host；现有测试=source_audit_chains_adjacent_memory_records、source_audit_chains_adjacent_reserved_records；变红改动=只认单条记录；verdict=OK
- 覆盖表: 条目=[SourceRange::projectable_end](os/libs/minix-boot/src/memmap_source.rs) 的 2^64 边界；后果=B；可达=host；现有测试=physical_range_expresses_the_top_page；变红改动=`<` 改 `<=`；verdict=OK
- 覆盖表: 条目=[WireSourceRecord::decode](os/libs/minix-boot/src/handoff_v1.rs) 的 end_hi>1 拒绝；后果=A；可达=host；现有测试=wire_source_decode_rejects_noncanonical_images；变红改动=删 end_hi 检查；verdict=OK
- 覆盖表: 条目=decode 的 tag 拒绝（input_object/address_domain/kind/origin_tag）；后果=B；可达=host；现有测试=wire_source_decode_rejects_noncanonical_images；变红改动=删任一 from_tag 的 `?`；verdict=OK
- 覆盖表: 条目=decode 的非规范载荷（b/cut/local/a、DTB 零字）；后果=B；可达=host；现有测试=wire_source_decode_rejects_noncanonical_images；变红改动=删 payload_ok；verdict=OK
- 覆盖表: 条目=[WIRE_MEMMAP_CAP]/[WIRE_RESERVED_CAP](os/libs/minix-boot/src/handoff_v1.rs) 字面量；后果=B；可达=host；现有测试=arena_partition_arithmetic_matches_the_design、wire_tag_constants_are_pinned；变红改动=128 改 256；verdict=OK
- 覆盖表: 条目=[BootStorage](os/libs/minix-boot/src/boot_storage.rs) 每族二次 fill 拒绝；后果=B；可达=host；现有测试=fill_map_tables_twice_is_refused、fill_modules_twice_is_refused、fill_platform_twice_is_refused、fill_param_twice_is_refused、fill_source_records_twice_is_refused；变红改动=删 Option 判断；verdict=OK
- 覆盖表: 条目=fill_* 容量边界（含等号）；后果=B；可达=host；现有测试=fill_at_exact_capacity_is_accepted、fill_modules_past_capacity_panics、fill_platform_past_capacity_panics、fill_param_past_capacity_panics、fill_source_records_past_capacity_panics、fill_map_tables_past_capacity_panics、fill_map_tables_past_reserved_capacity_panics；变红改动=`<=` 改 `<`；verdict=OK
- 覆盖表: 条目=BootStorage::report 只暴露已提交前缀；后果=A；可达=host；现有测试=empty_storage_exposes_no_tables、report_exposes_only_the_committed_prefixes；变红改动=unwrap_or(0) 改容量常量；verdict=OK
- 覆盖表: 条目=fill_map_tables 两表各自计数；后果=A；可达=host；现有测试=fill_map_tables_commits_each_family_with_its_own_count；变红改动=对调 MapCounts 字段；verdict=OK
- 覆盖表: 条目=[normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) 先生成 ARCH；后果=B；可达=host；现有测试=generates_arch_first、empty_input_yields_arch_only、arch_name_is_the_compile_target；变红改动=删 ARCH 生成；verdict=OK
- 覆盖表: 条目=normalize_param_buf 容量按整条记录封闭；后果=A；可达=host；现有测试=drops_tail_records_whole_at_capacity、caps_the_output_at_the_smaller_of_out_len_and_param_cap、a_record_that_exactly_fills_the_buffer_is_kept；变红改动=append_record 写半条；verdict=OK
- 覆盖表: 条目=normalize_param_buf 内部键（大小写不敏感）与重复键；后果=B；可达=host；现有测试=rejects_internal_key_override、space_separated_generated_keys_are_rejected、first_duplicate_key_wins、rejects_internal_keys_before_a_second_equals；变红改动=删 eq_ignore_ascii_case；verdict=OK
- 覆盖表: 条目=[PARAM_BUF_CAP](os/libs/minix-boot/src/boot_params.rs)=1024；后果=B；可达=host；现有测试=boot_storage 的 const assert PARAM_BUF_CAP==WIRE_PARAM_CAP 与 handoff 的 WIRE_END==7872；变红改动=改常量；verdict=OK
- 覆盖表: 条目=[load_segments_into_buffer](os/boot-shim/src/loader.rs) 先全量校验再写；后果=A；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing；变红改动=边写边校验；verdict=OK
- 覆盖表: 条目=segment_spans 的 paddr+memsz checked_add；后果=A；可达=host；现有测试=segment_spans_rejects_a_wrapping_span、load_segments_reject_both_wrapping_arms；变红改动=改 saturating_add；verdict=OK
- 覆盖表: 条目=[load_kernel_with_loader_gated](os/boot-shim/src/loader.rs) 的 entry==VMA 断言与 gate 先于拷贝；后果=A；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma、gated_loader_runs_gate_before_any_segment_write；变红改动=删断言或后移 gate；verdict=OK
- 覆盖表: 条目=[load_boot_modules_into](os/boot-shim/src/loader.rs) 槽位宽度/分配失败/缺模块；后果=A；可达=host；现有测试=load_boot_modules_rejects_a_short_slot_array、load_boot_modules_panics_when_allocation_fails、test_load_boot_modules_panics_on_missing；变红改动=删 assert 或 unwrap_or(0)；verdict=OK
- 覆盖表: 条目=load_boot_modules_into 页尾清零；后果=D；可达=host；现有测试=无；变红改动=删 write_bytes；verdict=缺
- 覆盖表: 条目=load_boot_modules_into ELF 截断与顺序；后果=B；可达=host；现有测试=test_load_boot_modules_loads_all_in_contract_order、test_load_boot_modules_into_trims_elf_to_file_end；变红改动用末尾条目而非最大 end；verdict=OK
- 覆盖表: 条目=[KinfoStruct](os/libs/minix-types/src/types/kinfo.rs) 32B 布局与字段偏移；后果=B；可达=host；现有测试=test_kinfo_layout_frozen；变红改动=交换 release/version；verdict=OK
- 覆盖表: 条目=[kinfo_payload](os/kernel/src/misc.rs) 字段映射；后果=B；可达=host；现有测试=test_kinfo_payload_field_mapping；变红改动=交换 release/version；verdict=OK
- 覆盖表: 条目=[getinfo_kinfo](os/kernel/src/misc.rs) 的 E2BIG 与载荷接线；后果=A；可达=host；现有测试=test_dispatch_getinfo_kinfo_wired_to_data_copy_vmcheck；变红改动=删 val_len 检查；verdict=OK
- 覆盖表: 条目=[run_self_boot](os/kernel-image/src/bootface_common.rs) 的 halt 臂；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh 覆盖表 magic、no BootFileTable、module placement failed；变红改动=删 no BootFileTable halt；verdict=存疑（其余 halt 臂：DTB 对齐/header 越界/blob 越界/container invalid/bump 耗尽/无 /memory，设计 Ch4 已声明 QEMU 不可稳定合成，由 fail-closed 分支与代码审阅兜底）

SUBAGENT WORK END
