<!-- wf5 {"body_sha": "ea290598431a7d1f2319e7a80ce44f1a704e3b4c3f37507b15594f469a559b1a", "commit": "4f0b7b95486fbd0d8fe57dc868d9b5963af99035", "dispatch": "ses_wf501bootcode63testaebb17d44a9af", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r63-71a88e68/inputs/body-ch12-0839851b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r63-71a88e68/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r63", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）
变异: [WireSourceRecord](os/libs/minix-boot/src/handoff_v1.rs) 对调 virtual_start 与 snapshot 两个 u64 声明后 cargo test -p minix-boot 触发 E0080 偏移断言红，确认 F-ff3bd4a77d36 的布局守卫修复有效

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch3. 决策清单 OK — §Ch3. 决策清单, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — §Ch4. 衔接声明, §Ch2. 四条不变量
- §Ch2. 四条不变量 RESOLVED — F-ff3bd4a77d36 — "布局守卫 + 固定宽度 plain round-trip 守卫测试"

## Probes
- CE-01: PASS — evidence: 表：代码集 9 个 os/**/*.rs 文件；failures=[]；CE-01 不在 warnings=[CE-02,CE-05,CE-06,CE-08]，freeze_failures=[]
- 变异演练: [WireSourceRecord](os/libs/minix-boot/src/handoff_v1.rs) 改坏 把 virtual_start 与 snapshot 两个 u64 的声明顺序对调（复现 F-ff3bd4a77d36 的变异） → TMPDIR=$PWD/../tmp cargo test -j 1 -p minix-boot --target-dir ../target → exit 101（E0080：offset_of!(WireSourceRecord, virtual_start) == 32 断言失败，编译期红）；还原后 256 passed/0 failed（exit 0）
- 变异演练: [WireMemoryRegion](os/libs/minix-boot/src/handoff_v1.rs) 改坏 把 base 与 len 两个 u64 的声明顺序对调 → 同一 cargo test → exit 0（256 passed，变异存活）；该符号不在本篇 code-scope（scope 仅列 BootHandoffV1/WireSourceRecord/WIRE_MEMMAP_CAP/WIRE_RESERVED_CAP/encode/decode），故仅记录、不写 finding
- 串口路标: 五个 qemu 脚本的 MARK 字面量均在 os/ 以字符串字面量存在（kernel loaded / 12 boot modules loaded / entering kernel image v1 → uefi_helpers.rs、uboot_main.rs；resuming high-half boot → kernel-image/main.rs；entering scheduler → kernel/src/lib.rs；uboot leg enter / table built (MNXBOOT1 / kernel + 12 modules loaded → uboot_main.rs；module placement failed / no BootFileTable (chosen) → bootface_common.rs）；verdict=OK
- 覆盖表: 条目=PT_LOAD 区间重叠门 [first_overlapping_pair](os/boot-shim/src/loader.rs)；后果=A；可达=host；现有测试=test_first_overlapping_pair_overlap；变红改动=删 `a.paddr < b_end && b.paddr < a_end`；verdict=OK
- 覆盖表: 条目=源/目的跨段重叠门 [first_source_destination_overlap](os/boot-shim/src/loader.rs)；后果=A；可达=host；现有测试=test_first_source_destination_overlap_detects_cross_segment；变红改动=内层只比同段索引；verdict=OK
- 覆盖表: 条目=paddr+memsz 溢出 [segment_spans](os/boot-shim/src/loader.rs)；后果=A；可达=host；现有测试=segment_spans_rejects_a_wrapping_span / test_compute_kernel_layout_rejects_paddr_memsz_overflow；变红改动=checked_add 改 wrapping_add；verdict=OK
- 覆盖表: 条目=entry==first PT_LOAD VMA [load_kernel_with_loader_gated](os/boot-shim/src/loader.rs)；后果=A；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma（变异为 crash 而非常规红，测试自述此限）；变红改动=删 assert_eq!(entry, kern_virt_base)；verdict=OK
- 覆盖表: 条目=布局门先于任何段写 [load_kernel_with_loader_gated](os/boot-shim/src/loader.rs)；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write；变红改动=layout_gate 移到物理装载之后；verdict=OK
- 覆盖表: 条目=BSS 零填 [load_segments_into_phys_memory](os/boot-shim/src/loader.rs)；后果=A；可达=host；现有测试=test_bss_region_is_zeroed_after_load / test_buffer_and_phys_loaders_share_segment_spans；变红改动=删 write_bytes(bss_start,0,bss_len)；verdict=OK
- 覆盖表: 条目=两遍 sanity 先检全写 [load_segments_into_buffer](os/boot-shim/src/loader.rs)；后果=A；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing；变红改动=改成边校验边写；verdict=OK
- 覆盖表: 条目=模块取件失败 panic [load_boot_modules_into](os/boot-shim/src/loader.rs)；后果=A；可达=host；现有测试=load_boot_modules_panics_when_allocation_fails；变红改动=unwrap_or(0)；verdict=OK
- 覆盖表: 条目=模块缺失 fail-fast [load_boot_modules_into](os/boot-shim/src/loader.rs)；后果=A；可达=host；现有测试=test_load_boot_modules_panics_on_missing / load_boot_modules_rejects_a_short_slot_array；变红改动=跳过缺失模块；verdict=OK
- 覆盖表: 条目=内核/模块与模块间重叠 [validate_view](os/libs/minix-boot/src/kernel_info.rs)；后果=A；可达=host；现有测试=test_validate_rejects_module_overlapping_kernel_image / test_validate_rejects_modules_overlapping_each_other；变红改动=删 `me <= kbase || mb >= kend`；verdict=OK
- 覆盖表: 条目=memmap 与 reserved 交叉重叠 [validate_view](os/libs/minix-boot/src/kernel_info.rs)；后果=A；可达=host；现有测试=test_validate_rejects_memmap_reserved_overlap / test_validate_before_tables_accepts_touching_free_and_reserved；变红改动=merge-walk 的 else 臂不 panic；verdict=OK
- 覆盖表: 条目=内核跨 memmap 洞/仅 reserved 覆盖 [validate_view](os/libs/minix-boot/src/kernel_info.rs)；后果=A；可达=host；现有测试=test_validate_rejects_kernel_span_across_a_memmap_hole / test_validate_requiring_sources_accepts_reserved_only_coverage；变红改动=删 covered(reserved) 臂；verdict=OK
- 覆盖表: 条目=权威来源过滤 [audit_source_coverage_for](os/libs/minix-boot/src/memmap_source.rs)；后果=A；可达=host；现有测试=uefi_projection_cannot_be_covered_by_a_dtb_memory_record / reserved_projection_is_also_authority_filtered；变红改动=删 `authority.is_none_or(|a| r.input_object == a)`；verdict=OK
- 覆盖表: 条目=来源覆盖审计 [audit_source_coverage](os/libs/minix-boot/src/memmap_source.rs)；后果=A；可达=host；现有测试=source_audit_rejects_a_free_span_without_a_memory_record / source_audit_rejects_a_partially_covered_free_span；变红改动=records_cover 恒 true；verdict=OK
- 覆盖表: 条目=DTB 边界/魔数/表门 [run_self_boot](os/kernel-image/src/bootface_common.rs)；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh（DTB magic bad / no BootFileTable (chosen) / module placement failed 三负例）；变红改动=删 dtb_bounded 检查；verdict=OK
- 覆盖表: 条目=bump 池耗尽 halt [run_self_boot](os/kernel-image/src/bootface_common.rs)；后果=A；可达=qemu 不可达；现有测试=无（纯引导期硬件路径，fail-closed halt，无用户可见数据错误）；变红改动=不可造夹具；verdict=存疑（按 brief A 类纯硬件路径记，不强行造夹具）
- 覆盖表: 条目=WireSourceRecord 全 17 字段偏移 [WireSourceRecord](os/libs/minix-boot/src/handoff_v1.rs)；后果=B；可达=host；现有测试=编译期 offset_of! 守卫 + di1_wire_plain_fixed_width_round_trip_guard（变异已实测红）；变红改动=virtual_start/snapshot 声明对调；verdict=OK
- 覆盖表: 条目=wire 协议 tag 常量 [WireSourceRecord](os/libs/minix-boot/src/handoff_v1.rs)；后果=B；可达=host；现有测试=wire_tag_constants_are_pinned；变红改动=KIND_MEMORY 改 1；verdict=OK
- 覆盖表: 条目=WIRE_MEMMAP_CAP=128 / WIRE_RESERVED_CAP=256 [WIRE_MEMMAP_CAP](os/libs/minix-boot/src/handoff_v1.rs)；后果=B；可达=host；现有测试=arena_partition_arithmetic_matches_the_design；变红改动=WIRE_MEMMAP_CAP 改 127；verdict=OK
- 覆盖表: 条目=KinfoStruct 32B 与字段偏移 [KinfoStruct](os/libs/minix-types/src/types/kinfo.rs)；后果=B；可达=host；现有测试=test_kinfo_layout_frozen；变红改动=version 偏移改 21；verdict=OK
- 覆盖表: 条目=fill_* 二次提交 panic [fill_map_tables](os/libs/minix-boot/src/boot_storage.rs)；后果=C；可达=host；现有测试=fill_map_tables_twice_is_refused（五族各有同名负例）；变红改动=删 assert is_none；verdict=OK
- 覆盖表: 条目=fill_* 容量边界 fail-closed [fill_modules](os/libs/minix-boot/src/boot_storage.rs)；后果=B；可达=host；现有测试=fill_modules_past_capacity_panics / fill_at_exact_capacity_is_accepted；变红改动=`<=` 改 `<`；verdict=OK
- 覆盖表: 条目=param_buf 容量与整条丢弃 [normalize_param_buf](os/libs/minix-boot/src/boot_params.rs)；后果=B；可达=host；现有测试=caps_the_output_at_the_smaller_of_out_len_and_param_cap / drops_tail_records_whole_at_capacity；变红改动=删 `.min(PARAM_BUF_CAP)`；verdict=OK
- 覆盖表: 条目=GET_KINFO 载荷字段 [kinfo_payload](os/kernel/src/misc.rs)；后果=C；可达=host；现有测试=test_kinfo_payload_field_mapping / test_dispatch_getinfo_kinfo_wired_to_data_copy_vmcheck；变红改动=nr_procs 与 nr_tasks 对调；verdict=OK
- 覆盖表: 条目=4 GiB 下限 postcondition [check_boot_postconditions](os/libs/minix-boot/src/kernel_info.rs)；后果=C；可达=host；现有测试=test_boot_postconditions_reject_virtual_base_exactly_u32_max；变红改动=`>` 改 `>=`；verdict=OK

SUBAGENT WORK END
