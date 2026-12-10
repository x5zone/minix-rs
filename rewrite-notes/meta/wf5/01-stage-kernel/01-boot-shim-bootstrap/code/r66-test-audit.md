<!-- wf5 {"body_sha": "f1bec6523a9eea81a2de9321fc0e1f6e3a3177b803593bcc247407176c9c9c62", "commit": "6126ad640af005ca4a5707dbe456cb856fb0677e", "dispatch": "ses_wf501bootcode66testa94159ba01973", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r66-0c779d3f/inputs/body-ch12-0839851b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r66-0c779d3f/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r66", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单
- §Ch1. 核心抽象 OK — 依据: §Ch1. 核心抽象, §Ch3. 决策清单, fact:fact#F5
- §Ch2. 四条不变量 OK — 依据: §Ch2. 四条不变量, body-ch12:§1.2, body-ch12:§2.1
- §Ch3. 决策清单 OK — 依据: §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F5
- §Ch4. 衔接声明 RESOLVED — F-49c53fb8c13a — "qemu 脚本覆盖 magic bad、no BootFileTable、module placement failed 三条可合成负例"

## Probes
- CE-01: PASS — evidence: 表：failures=[]（CE-01 不在失败集），warnings=[CE-02, CE-05, CE-06, CE-08]，freeze_failures=[]
- 变异: [check_boot_postconditions](os/libs/minix-boot/src/kernel_info.rs) 的 `kern_virt_base > u32::MAX` 改成 `>=` → `TMPDIR=$PWD/../tmp cargo test -p minix-boot --target-dir $PWD/../target test_boot_postconditions_reject_virtual_base_exactly_u32_max` → exit 1（红：should_panic 未触发）→ 已还原，minix-boot 全 256 测试复绿
- 回读: 必读 20 份 100% 覆盖；判定只落在 code-scope 的 9 个符号集；作者豁免的 F-cbb008bef456/F-a7e8dcc1f1a1/F-c94f91ec00f1 未重报；本轮无 P0–P2 发现
- 覆盖表: 条目=[FileLoader::read_required](os/boot-shim/src/loader.rs)；后果=A；可达=host；现有测试=test_read_required_panics_on_missing_kernel；变红改动=把 None 分支的 panic! 改成静默返回；verdict=OK
- 覆盖表: 条目=[load_kernel_with_loader_gated](os/boot-shim/src/loader.rs) 的 entry/VMA 断言；后果=A；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma；变红改动=删掉 assert_eq!(entry_point, kern_virt_base)；verdict=OK
- 覆盖表: 条目=[load_kernel_with_loader_gated](os/boot-shim/src/loader.rs) 的 gate 先于拷贝；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write；变红改动=把 layout_gate 移到 load_segments_into_phys_memory 之后；verdict=OK
- 覆盖表: 条目=[compute_kernel_layout](os/boot-shim/src/loader.rs) 的 kern_size 取 memsz；后果=A；可达=host；现有测试=test_load_kernel_with_loader_gated_kern_size_includes_bss；变红改动=端点从 paddr+memsz 改成 paddr+filesz；verdict=OK
- 覆盖表: 条目=[segment_spans](os/boot-shim/src/loader.rs) 的 paddr+memsz checked_add；后果=A；可达=host；现有测试=segment_spans_rejects_a_wrapping_span + load_segments_reject_both_wrapping_arms；变红改动=checked_add 改 wrapping_add；verdict=OK
- 覆盖表: 条目=[load_segments_into_buffer](os/boot-shim/src/loader.rs) 的 sanity 全检后写；后果=A；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing；变红改动=改成边检边拷；verdict=OK
- 覆盖表: 条目=[load_segments_into_buffer](os/boot-shim/src/loader.rs) 的 below-base skip；后果=A；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base；变红改动=把 continue 改成 relocation 到 offset 0；verdict=OK
- 覆盖表: 条目=[load_segments_into_phys_memory](os/boot-shim/src/loader.rs) 的 BSS 写零；后果=A；可达=host；现有测试=test_bss_region_is_zeroed_after_load；变红改动=去掉 write_bytes(bss_start, 0, bss_len)；verdict=OK
- 覆盖表: 条目=[first_overlapping_pair](os/boot-shim/src/loader.rs) 的 PT_LOAD 重叠门；后果=A；可达=host；现有测试=test_load_segments_into_phys_memory_rejects_overlapping_elf + test_first_overlapping_pair_overlap；变红改动=去掉 validate 里的 overlap 检查；verdict=OK
- 覆盖表: 条目=[first_source_destination_overlap](os/boot-shim/src/loader.rs) 的源/目的重叠门；后果=A；可达=host（validate 为纯计算）；现有测试=source_destination_overlap_stops_before_any_segment_write；变红改动=删掉 validate 里的 panic 分支；verdict=OK
- 覆盖表: 条目=[elf_file_end](os/boot-shim/src/loader.rs) 取最高段末；后果=A；可达=host；现有测试=test_elf_file_end_uses_the_highest_segment_end；变红改动=把 max 改成最后一个 phdr 的 end；verdict=OK
- 覆盖表: 条目=[load_boot_modules_into](os/boot-shim/src/loader.rs) 的槽宽/缺件/OOM fail-fast；后果=A；可达=host；现有测试=load_boot_modules_rejects_a_short_slot_array + test_load_boot_modules_panics_on_missing + load_boot_modules_panics_when_allocation_fails；变红改动=去掉任一 assert!/unwrap_or_else 的 panic；verdict=OK
- 覆盖表: 条目=[FileBytes::into_owned](os/boot-shim/src/loader.rs) 的借用拷贝；后果=A；可达=host；现有测试=file_bytes_into_owned_copies_only_borrowed_bytes；变红改动=Borrowed 分支返回空 Vec；verdict=OK
- 覆盖表: 条目=[table_magic_ok](os/kernel-image/src/bootface_common.rs) 的签名失败臂（[run_self_boot] 中的 .filter）；后果=A；可达=qemu（新增 bad_sig_case：$TABLE_PA 保持合法地址、只把签名清零）；现有测试=bad_sig_case 断言 "no BootFileTable (chosen)"；变红改动=删掉 .filter(table_magic_ok)；verdict=OK
- 覆盖表: 条目=[run_self_boot](os/kernel-image/src/bootface_common.rs) 的六 halt 臂（DTB 对齐/header 越界/blob 越界/container invalid/bump 耗尽/无可用 /memory）；后果=A；可达=qemu 无法稳定合成；现有测试=设计 Ch4 明示由 bin 的 fail-closed 分支与代码审阅兜底；变红改动=——；verdict=存疑（纯硬件路径，按 brief 不强造夹具，设计已记录原因）
- 覆盖表: 条目=[KinfoStruct](os/libs/minix-types/src/types/kinfo.rs) 的 32B 布局与字段偏移；后果=B；可达=host；现有测试=test_kinfo_layout_frozen；变红改动=删掉 _padding 或交换 release/version；verdict=OK
- 覆盖表: 条目=[kinfo_payload](os/kernel/src/misc.rs) 的字段映射与 _padding 零值；后果=A；可达=host；现有测试=test_kinfo_payload_field_mapping；变红改动=_padding 改成 [1; 4]；verdict=OK
- 覆盖表: 条目=[getinfo_kinfo](os/kernel/src/misc.rs) 的 E2BIG 与 copy sink 接线；后果=A；可达=host；现有测试=test_dispatch_getinfo_kinfo_wired_to_data_copy_vmcheck；变红改动=去掉 val_len 的 E2BIG 分支；verdict=OK
- 覆盖表: 条目=[PARAM_BUF_CAP](os/libs/minix-boot/src/boot_params.rs) 的 1024 与 min(out.len, cap)；后果=B；可达=host；现有测试=caps_the_output_at_the_smaller_of_out_len_and_param_cap；变红改动=去掉 .min(PARAM_BUF_CAP)；verdict=OK
- 覆盖表: 条目=[normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) 的内部键/重复键/容量整条丢弃；后果=A；可达=host；现有测试=rejects_internal_key_override + first_duplicate_key_wins + drops_tail_records_whole_at_capacity；变红改动=first-wins 改成 last-wins；verdict=OK
- 覆盖表: 条目=[BootStorage](os/libs/minix-boot/src/boot_storage.rs) 的 fill_* 单次提交与超额 panic；后果=A/B；可达=host；现有测试=fill_modules_twice_is_refused 等 fill_*_twice + fill_*_past_capacity_panics；变红改动=删掉 self.*_len.is_none() 断言；verdict=OK
- 覆盖表: 条目=[BootReport::report](os/libs/minix-boot/src/boot_storage.rs) 只暴露已提交前缀；后果=A；可达=host；现有测试=empty_storage_exposes_no_tables + report_exposes_only_the_committed_prefixes + fill_source_records_exposes_the_committed_prefix；变红改动=unwrap_or(0) 改成容量常量；verdict=OK
- 覆盖表: 条目=[BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs) 的 magic/version 与字段偏移；后果=B；可达=host；现有测试=wire_tag_constants_are_pinned + di1_full_handoff_frame_round_trip + 编译期 offset_of 断言；变红改动=version 改 11 或交换字段；verdict=OK
- 覆盖表: 条目=[WIRE_MEMMAP_CAP]/[WIRE_RESERVED_CAP](os/libs/minix-boot/src/handoff_v1.rs)；后果=B；可达=host；现有测试=arena_partition_arithmetic_matches_the_design + fill_map_tables_past_capacity_panics + fill_map_tables_past_reserved_capacity_panics；变红改动=把 128/256 互换；verdict=OK
- 覆盖表: 条目=[WireSourceRecord::encode/decode](os/libs/minix-boot/src/handoff_v1.rs) 各 tag 与 end_hi；后果=B；可达=host；现有测试=every_source_kind_and_origin_round_trips + wire_source_decode_rejects_noncanonical_images + wire_source_record_round_trips_a_128_bit_end；变红改动=删掉 end_hi>1 拒绝；verdict=OK
- 覆盖表: 条目=[check_boot_postconditions](os/libs/minix-boot/src/kernel_info.rs) 的 kern_virt_base > u32::MAX；后果=A；可达=host；现有测试=test_boot_postconditions_reject_virtual_base_exactly_u32_max（本轮变异已红）；变红改动=> 改 >=；verdict=OK
- 覆盖表: 条目=[validate_view](os/libs/minix-boot/src/kernel_info.rs) 的排序/重叠/跨表不相交；后果=A；可达=host；现有测试=test_validate_rejects_unordered_memmap + test_validate_rejects_overlapping_memmap + test_validate_rejects_memmap_reserved_overlap；变红改动=merge-walk 的 <= 改 <；verdict=OK
- 覆盖表: 条目=[validate_view](os/libs/minix-boot/src/kernel_info.rs) 的内核/模块重叠与严格权威绑定；后果=A；可达=host；现有测试=test_validate_rejects_module_overlapping_kernel_image + test_validate_requiring_sources_rejects_records_from_the_other_input；变红改动=去掉 authority 过滤；verdict=OK
- 覆盖表: 条目=[authority_has_source_record](os/libs/minix-boot/src/kernel_info.rs) 的权威-来源绑定；后果=A；可达=host；现有测试=authority_binding_requires_a_record_from_the_declared_input；变红改动=any 改成 is_empty；verdict=OK
- 覆盖表: 条目=[audit_source_coverage_for](os/libs/minix-boot/src/memmap_source.rs) 的权威输入过滤；后果=A；可达=host；现有测试=uefi_projection_cannot_be_covered_by_a_dtb_memory_record + reserved_projection_is_also_authority_filtered；变红改动=去掉 input_object 过滤；verdict=OK
- 覆盖表: 条目=[records_cover_mixed](os/libs/minix-boot/src/memmap_source.rs) 的声明外向取整/前缀内向取整；后果=A；可达=host；现有测试=source_audit_accepts_an_unaligned_declared_reservation + source_audit_does_not_widen_a_firmware_prefix_record；变红改动=两类统一成外向取整；verdict=OK
- 覆盖表: 条目=[DtbMemMapError](os/libs/minix-boot/src/memmap_source.rs) 的 fail-closed 臂；后果=A；可达=host；现有测试=dtb_* 负例族（重叠/溢出/容量/形状）+ push_source_refuses_the_record_past_capacity；变红改动=任一拒绝臂改成 continue；verdict=OK

SUBAGENT WORK END
