<!-- wf5 {"body_sha": "c5556566cc8d0e68f17240ee8c0cc8975cbe24323ec5aa192813ae460dc8cb57", "commit": "0e6f859445b6146628d854203de3c209509d3604", "dispatch": "ses_wf501bootcode80testa2754de97e929", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r80-2e31fb1b/inputs/body-ch12-0839851b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r80-2e31fb1b/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r80", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §Ch3. 决策清单 — 完备性（变异存活）：[FileBytes::as_slice](os/boot-shim/src/loader.rs) 的 Borrowed 臂没有任何宿主测试经过它；把 `Self::Borrowed(bytes) => bytes` 改成 `Self::Borrowed(_) => &[]` 后 `cargo test -p boot-shim` 145 项全绿。U-Boot shim 腿在生产上返回 Borrowed（[opensbi_helpers](os/boot-shim/src/opensbi_helpers.rs) 的 read 返回 `FileBytes::Borrowed(slice)`），该变异会让内核与模块读到空字节、整条腿启动失败。最小修法：给 MockLoader 加一个返回 `FileBytes::Borrowed` 的用例，让 `load_kernel_with_loader_gated` 与 `load_boot_modules_into` 各走一遍。 — 依据: §01-design.v4, §Ch3. 决策清单
- [P2] §Ch3. 决策清单 — 完备性（变异存活）：[first_overlapping_pair](os/boot-shim/src/loader.rs) 的半开区间判据只在升序相邻段上被钉住；把 `a.paddr < b_end` 改成 `a.paddr <= b_end` 后 `test_first_overlapping_pair_abutting` 仍绿，而反向相邻 `[phdr(0x2000,0x1000), phdr(0x1000,0x1000)]` 被错报 `Some((0,1))`（临时探针实跑证实，期望 `None`）。后果：一份 PT_LOAD 逆序且相邻的合法内核 ELF 在启动时被判 `InvalidSegment`。最小修法：在 `test_first_overlapping_pair_abutting` 补反向顺序的断言。 — 依据: §01-design.v4, §Ch2. 四条不变量
- [P2] §Ch3. 决策清单 — 完备性（变异存活）：[normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) 的重复键规则在「先出现的值里含 `=`」时没有被钉住：`output_has_key` 按第一个 `=` 切键，把它的 `.position` 改成 `.rposition` 后 `cargo test -p minix-boot boot_params` 12 项全绿；输入 `K=a=b\0K=c` 会同时保留两条 `K` 记录，违反 P-8 的 first-wins/后到拒绝契约（`stats.rejected` 也少 1）。最小修法：给 `first_duplicate_key_wins` 补一条首个值含 `=` 的重复键用例。 — 依据: §01-design.v4, §Ch1. 核心抽象

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch4. 衔接声明、fact:fact#F1、fact:fact#F2、body-ch12:§1.2：三件交接载荷的字段、容量与代码落点一致；测试缺口集中在 §Ch3。
- §Ch1. 核心抽象 OK — 对照 §01-design.v4、fact:fact#F1、body-ch12:§1.1：`KernelInfo`/`BootReport`/`BootHandoffV1` 的分工与单份 `report` + `authority` 有单元测试（kernel_info.rs、handoff_v1.rs）。
- §Ch2. 四条不变量 OK — 对照 §01-design.v4、fact:fact#F2、body-ch12:§1.2：D-I1–D-I4 各有宿主测试（布局守卫与 plain round-trip、source audit 双向、fill_* 一次性、validate 宽松/严格两级时序）。
- §Ch3. 决策清单 OPEN — 依据: §01-design.v4, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — 对照 §01-design.v4、fact:fact#F3、fact:fact#F4：七条 halt 臂与三条 qemu 负例在 os/qemu-tests/test-kernel-image-riscv64-bootface.sh 中确有对应（module placement failed、no BootFileTable (chosen)、错误签名的表被 magic 闸滤掉），`dtb_magic_ok` 有宿主测试。

## Probes
- CE-01: PASS — evidence: 表：failures=[]（CE-01 不在 warnings CE-02/05/06/08 中）。
- 变异: [FileBytes::as_slice](os/boot-shim/src/loader.rs) 的 Borrowed 臂改为返回空切片后 boot-shim 145 项全绿（存活，见 P1）。
- 变异演练: [BootStorage::fill_map_tables](os/libs/minix-boot/src/boot_storage.rs) 把提交的 `MapCounts` 两字段交换 → `cargo test -p minix-boot fill_map_tables_commits_each_family_with_its_own_count` → exit 1（红，`assertion left == right` 于 boot_storage.rs:652）→ 还原。
- 变异演练（存活）: [first_overlapping_pair](os/boot-shim/src/loader.rs) 把 `a.paddr < b_end` 改成 `<=` → `cargo test -p boot-shim` → exit 0（绿）；反向相邻夹具临时探针实跑 `Some((0,1))` vs 期望 `None` → 还原。
- 变异演练（存活）: [output_has_key](os/libs/minix-boot/src/boot_params.rs) 把 `record.iter().position(|&b| b == b'=')` 改成 `rposition` → `cargo test -p minix-boot boot_params` → exit 0（绿，12 项）→ 还原。
- 核对: 必读集 20 份文件全部读全；基线 `cargo test -p minix-boot` 263 项、`-p boot-shim` 145 项、`-p kernel-image` 6+17 项、`-p minix-kernel --features mock` 874 项 + 集成测试全绿。
- 环境: audit 副本下 `minix-types` 的 `test_c_bridge_fs_stat_offsets_match_rust_layout` 因 `CARGO_MANIFEST_DIR` 相对路径解析不到 `tools/atf-c-compat/posix-stubs.c` 而失败；是副本搬家所致，不是代码问题，也不在本轮判定范围。
- 覆盖表: 条目=FileBytes::as_slice 的 Borrowed 臂；后果=A；可达=host；现有测试=无（MockLoader 只返回 Owned）；变红改动=`Self::Borrowed(_) => &[]`；verdict=缺
- 覆盖表: 条目=first_overlapping_pair 的半开区间判定；后果=A；可达=host；现有测试=test_first_overlapping_pair_abutting（只覆盖升序）；变红改动=`a.paddr < b_end` → `<=`；verdict=缺
- 覆盖表: 条目=segment_spans 的 memsz checked_add；后果=A；可达=host；现有测试=segment_spans_rejects_a_wrapping_span、load_segments_reject_both_wrapping_arms；变红改动=去掉 checked_add；verdict=OK
- 覆盖表: 条目=load_kernel_with_loader_gated 的 gate 先于写入；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write；变红改动=把 layout_gate 移到 load_segments_into_phys_memory 之后；verdict=OK
- 覆盖表: 条目=load_kernel_with_loader_gated 的 entry==kern_virt_base 断言；后果=A；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma；变红改动=删断言；verdict=OK（测试以 panic 文本区分，删后落物理拷贝会崩进程，见测试自注）
- 覆盖表: 条目=load_boot_modules_into 的短槽数组与分配失败；后果=A；可达=host；现有测试=load_boot_modules_rejects_a_short_slot_array、load_boot_modules_panics_when_allocation_fails；变红改动=去掉 assert 或 `unwrap_or(0)`；verdict=OK
- 覆盖表: 条目=elf_file_end 取最高段尾（非最后一个 phdr）；后果=A；可达=host；现有测试=test_elf_file_end_uses_the_highest_segment_end、test_load_boot_modules_into_trims_elf_to_file_end；变红改动=改用最后一个 phdr；verdict=OK
- 覆盖表: 条目=first_source_destination_overlap 的零长度跳过；后果=A；可达=host；现有测试=test_first_source_destination_overlap_ignores_zero_length；变红改动=删零长度跳过；verdict=OK
- 覆盖表: 条目=normalize_param_buf 的重复键扫描（首个 `=`）；后果=A；可达=host；现有测试=first_duplicate_key_wins（值不含 `=`）；变红改动=`position` → `rposition`；verdict=缺
- 覆盖表: 条目=normalize_param_buf 的容量闸与尾部整条丢弃；后果=A；可达=host；现有测试=drops_tail_records_whole_at_capacity；变红改动=去掉 `if dropped`；verdict=OK
- 覆盖表: 条目=normalize_param_buf 的 `.min(PARAM_BUF_CAP)`；后果=B；可达=host；现有测试=caps_the_output_at_the_smaller_of_out_len_and_param_cap；变红改动=去掉 `.min`；verdict=OK
- 覆盖表: 条目=PARAM_BUF_CAP == WIRE_PARAM_CAP（boot_storage.rs 的 const 断言）；后果=B；可达=compile；现有测试=编译期断言；变红改动=1024→1025；verdict=OK
- 覆盖表: 条目=BootStorage::fill_map_tables 的 MapCounts 字段顺序；后果=A；可达=host；现有测试=fill_map_tables_commits_each_family_with_its_own_count；变红改动=交换两字段；verdict=OK（实跑红）
- 覆盖表: 条目=BootStorage 每族一次性提交（Option 前缀）；后果=A；可达=host；现有测试=fill_map_tables/modules/platform/param/source_records 的 twice_is_refused；变红改动=删 `assert!(...is_none())`；verdict=OK
- 覆盖表: 条目=BootStorage::report 的已提交前缀；后果=A；可达=host；现有测试=empty_storage_exposes_no_tables、report_exposes_only_the_committed_prefixes；变红改动=`unwrap_or(0)` → `unwrap_or(CAP)`；verdict=OK
- 覆盖表: 条目=WIRE_MEMMAP_CAP/WIRE_RESERVED_CAP 字面量（handoff_v1.rs）；后果=B；可达=host+compile；现有测试=arena_partition_arithmetic_matches_the_design；变红改动=128→129；verdict=OK
- 覆盖表: 条目=WireSourceRecord/BootHandoffV1 字段偏移；后果=B；可达=compile；现有测试=模块内 const 断言 + di1_wire_plain_fixed_width_round_trip_guard、di1_full_handoff_frame_round_trip；变红改动=调整字段顺序；verdict=OK
- 覆盖表: 条目=WireSourceRecord::decode 的 end_hi>1 与规范形式拒绝；后果=A；可达=host；现有测试=wire_source_decode_rejects_noncanonical_images；变红改动=`> 1` → `> 2`；verdict=OK
- 覆盖表: 条目=validate_view 的升序/重叠检查（两张表）；后果=A；可达=host；现有测试=test_validate_rejects_unordered_{memmap,reserved}、test_validate_rejects_overlapping_{memmap,reserved}、test_validate_requiring_sources_accepts_adjacent_memmap_union；变红改动=`w_end <= w[1].base` → `<`；verdict=OK
- 覆盖表: 条目=validate_view 的跨表 merge-walk；后果=A；可达=host；现有测试=test_validate_before_tables_accepts_touching_free_and_reserved、test_validate_accepts_reserved_below_memmap、test_validate_rejects_memmap_reserved_overlap；变红改动=`r_end <=` → `<`；verdict=OK
- 覆盖表: 条目=validate_view 的严格权威绑定（authority_has_source_record + audit_for）；后果=A；可达=host；现有测试=test_validate_requiring_sources_refuses_missing_authority、..._does_not_borrow_another_inputs_coverage、authority_binding_requires_a_record_from_the_declared_input；变红改动=去掉 authority 过滤；verdict=OK
- 覆盖表: 条目=union_covers 的贪心并集；后果=A；可达=host；现有测试=test_validate_requiring_sources_accepts_adjacent_memmap_union、..._rejects_kernel_span_across_a_memmap_hole；变红改动=改成只认单段；verdict=OK
- 覆盖表: 条目=check_boot_postconditions 的 u32::MAX 下界；后果=A；可达=host；现有测试=test_boot_postconditions_reject_low_virtual_base、..._reject_virtual_base_exactly_u32_max、..._accept_virtual_base_just_above_u32_max；变红改动=`>` → `>=`；verdict=OK
- 覆盖表: 条目=push_span 的 /memory 内向取整；后果=A；可达=host；现有测试=unaligned_memory_reg_projects_inward、dtb_unaligned_memory_range_without_a_whole_page_projects_to_nothing；变红改动=改回 C 的独立 roundup/rounddown；verdict=OK
- 覆盖表: 条目=declared_page_range 的向外取整与 2^64 拒绝；后果=A；可达=host；现有测试=dtb_unaligned_reserved_range_projects_outward、dtb_top_partial_page_reservation_is_refused_as_unsupported_end；变红改动=去掉向外取整；verdict=OK
- 覆盖表: 条目=reg_value_has_whole_tuples 的截断尾拒绝；后果=A；可达=host；现有测试=dtb_truncated_reg_tail_after_a_complete_tuple_is_rejected、dtb_truncated_reserved_reg_tail_after_a_complete_tuple_is_rejected；变红改动=恒 true；verdict=OK
- 覆盖表: 条目=push_declared 的重复/冲突/重叠三分；后果=A；可达=host；现有测试=dtb_identical_reservations_are_deduplicated_not_rejected、dtb_ordinary_and_reusable_same_range_is_a_conflict、dtb_overlapping_reservations_are_rejected；变红改动=删重叠分支；verdict=OK
- 覆盖表: 条目=carve_free 的容量失败；后果=A；可达=host；现有测试=dtb_carving_that_exceeds_capacity_is_rejected；变红改动=超容量时静默丢弃；verdict=OK
- 覆盖表: 条目=push_source 的 40 槽上限；后果=A；可达=host；现有测试=push_source_refuses_the_record_past_capacity、dtb_source_capacity_is_reachable_at_exactly_forty；变红改动=删上限；verdict=OK
- 覆盖表: 条目=audit_source_coverage_for 的权威过滤；后果=A；可达=host；现有测试=authority_filter_tests::uefi_projection_cannot_be_covered_by_a_dtb_memory_record、reserved_projection_is_also_authority_filtered、kernel_info 的 mixed 测试；变红改动=忽略 authority；verdict=OK
- 覆盖表: 条目=records_cover_mixed 的前缀 raw / 声明 outward；后果=A；可达=host；现有测试=source_audit_does_not_widen_a_firmware_prefix_record、source_audit_accepts_an_unaligned_declared_reservation；变红改动=统一 outward；verdict=OK
- 覆盖表: 条目=physical_end 的 > PHYS_END 判定；后果=A；可达=host；现有测试=dtb_memory_range_ending_at_2_64_is_refused_as_unsupported_end、dtb_memory_range_past_2_64_is_range_overflow；变红改动=`>` → `>=`；verdict=OK
- 覆盖表: 条目=clip_reserved 的三段算术；后果=A；可达=compile；现有测试=模块底部三个 const 断言；变红改动=改 `drop >= len`；verdict=OK
- 覆盖表: 条目=KinfoStruct 的 32 B 布局与字段偏移；后果=B；可达=host；现有测试=test_kinfo_layout_frozen；变红改动=字段换序；verdict=OK
- 覆盖表: 条目=kinfo_payload 的字段映射；后果=A；可达=host；现有测试=test_kinfo_payload_field_mapping、test_dispatch_getinfo_kinfo_wired_to_data_copy_vmcheck；变红改动=交换 nr_procs/nr_tasks；verdict=OK
- 覆盖表: 条目=run_self_boot 的 DTB 界闸/magic/容器/解析/无 memory halt 臂；后果=A；可达=qemu（riscv64 面）+ gates 宿主测试；现有测试=test-kernel-image-riscv64-bootface.sh、gates.rs 的 dtb_* 测试；变红改动=去掉 dtb_bounded 调用；verdict=OK（bin 不可宿主直测，设计 Ch4 已声明）
- 覆盖表: 条目=run_self_boot 的 bump 耗尽 halt 臂；后果=A；可达=qemu 不可合成；现有测试=无；变红改动=耗尽时继续用同一地址；verdict=存疑（设计 Ch4 已记录由 fail-closed 分支与代码审阅兜底，不另报 finding）

SUBAGENT WORK END
