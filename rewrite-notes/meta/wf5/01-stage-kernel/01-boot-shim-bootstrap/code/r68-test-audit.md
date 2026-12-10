<!-- wf5 {"body_sha": "c61ac9ee18795fbb3cee69e1171d5df459d3f8d75243c13655012bb9e7dac065", "commit": "9cc5e616548c39c6fdd77ce87af036d0cc913024", "dispatch": "ses_wf501bootcode68testafd5f5f1fe3bc", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r68-5d68b8c2/inputs/body-ch12-0839851b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r68-5d68b8c2/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r68", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch2. 四条不变量 — 失败路径：交叉表归并臂的两条溢出 panic 没有测试抵达；把 [validate_view](os/libs/minix-boot/src/kernel_info.rs) 归并循环里 memmap/reserved 的 checked_add 换成 saturating_add 后，cargo test -p minix-boot 的 256 项宿主测试仍全绿，且 test_validate_rejects_overflowing_memmap_span 的期望串 span overflows u64 由后面的每表 4a 臂兜底，无法区分是哪条臂 panic — 最小修法：新增一条 memmap 与 reserved 均非空、首条 reserved 的 base+len 溢出的夹具并断言 reserved span overflows u64（memmap 同形再一条），或把两处 expect 的 panic 文本改成可区分臂名后分别断言 — 依据: §Ch2. 四条不变量
- 变异: §Ch2 / [validate_view](os/libs/minix-boot/src/kernel_info.rs): 归并臂的溢出检查是 4a 每表检查的冗余兜底，删掉后全套宿主测试存活，故记为覆盖缺口。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch2. 四条不变量 RESOLVED — F-1d5d434c98ef — "`BootStorage` 是 memmap/reserved/modules/platform/param 五类表与 U-Boot shim、直核通路 source records 的单所有者"
- §Ch2. 四条不变量 RESOLVED — F-3ff96894869d — "宿主测试经 `BootReport::validate_before_tables` 校验手工构造的布局"
- §Ch2. 四条不变量 OPEN — 依据: §Ch2. 四条不变量
- §Ch3. 决策清单 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch3. 决策清单
- §Ch4. 衔接声明 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch4. 衔接声明

## Probes
- CE-01: PASS — evidence: 表：failures=[]；warnings CE-02/CE-05/CE-06/CE-08 归 design-review 的语义判定，不是机械 FAIL
- 变异演练: [DTB_SOURCE_CAP](os/libs/minix-boot/src/memmap_source.rs) 改坏 DTB_MEMMAP_MAX 8→7 → cargo test -p minix-boot → 红（test result: FAILED；255 passed; 1 failed；boot_storage::tests::fill_at_exact_capacity_is_accepted 37≠40）
- 变异演练: [validate_view](os/libs/minix-boot/src/kernel_info.rs) 从每表 4a 循环删掉 reserved_regions → cargo test -p minix-boot → 红（4 failed；test_validate_rejects_reserved_span_overflow 未按预期 panic）
- 变异演练: [validate_view](os/libs/minix-boot/src/kernel_info.rs) 把归并臂 memmap/reserved 的 checked_add 换成 saturating_add → cargo test -p minix-boot → 存活（256 passed）→ 见 Findings 的 [P2]
- 覆盖表: 条目=[DTB_SOURCE_CAP](os/libs/minix-boot/src/memmap_source.rs)；后果=B；可达=host；现有测试=boot_storage::tests::fill_at_exact_capacity_is_accepted；变红改动=DTB_MEMMAP_MAX 8→7（实跑红）；verdict=OK
- 覆盖表: 条目=[WIRE_MEMMAP_CAP](os/libs/minix-boot/src/handoff_v1.rs) 与 [WIRE_RESERVED_CAP](os/libs/minix-boot/src/handoff_v1.rs)；后果=B；可达=host；现有测试=handoff_v1::tests::arena_partition_arithmetic_matches_the_design；变红改动=两常量互换；verdict=OK
- 覆盖表: 条目=[BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs)；后果=B；可达=host；现有测试=handoff_v1 布局门与 di1_full_handoff_frame_round_trip；变红改动=字段重排（offset_of 断言红）；verdict=OK
- 覆盖表: 条目=[WireSourceRecord](os/libs/minix-boot/src/handoff_v1.rs) 的 72 B 与字段偏移；后果=B；可达=host；现有测试=布局门与 di1_wire_plain_fixed_width_round_trip_guard；变红改动=raw_type 前移 4 B；verdict=OK
- 覆盖表: 条目=[WireSourceRecord::decode](os/libs/minix-boot/src/handoff_v1.rs) 的 end_hi 与 tag 拒绝；后果=C；可达=host；现有测试=wire_source_decode_rejects_noncanonical_images；变红改动=删 end_hi>1 检查；verdict=OK
- 覆盖表: 条目=[WireSourceRecord::decode](os/libs/minix-boot/src/handoff_v1.rs) 的非物理域只许 UefiExcluded；后果=A；可达=host；现有测试=handoff_v1_read::tests::non_physical_domain_is_only_legal_on_excluded_records；变红改动=Physical 改 Virtual（实跑红）；verdict=OK
- 覆盖表: 条目=[normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) 的容量门与整条丢弃；后果=B；可达=host；现有测试=drops_tail_records_whole_at_capacity、caps_the_output_at_the_smaller_of_out_len_and_param_cap；变红改动=容量门关闭后仍继续追加；verdict=OK
- 覆盖表: 条目=[normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) 的重复键判定；后果=C；可达=host；现有测试=first_duplicate_key_wins、splits_nul_and_whitespace_records；变红改动=整键比较改前缀比较（实跑红）；verdict=OK
- 覆盖表: 条目=[BootStorage](os/libs/minix-boot/src/boot_storage.rs) 的每族二次 fill；后果=A；可达=host；现有测试=fill_*_twice_is_refused 五条；变红改动=删掉任一 is_none 断言；verdict=OK
- 覆盖表: 条目=[BootStorage](os/libs/minix-boot/src/boot_storage.rs) 的每族容量上界；后果=B；可达=host；现有测试=fill_*_past_capacity_panics 六条；变红改动=容量断言 <= 改 <；verdict=OK
- 覆盖表: 条目=[BootReport](os/libs/minix-boot/src/boot_storage.rs) 只暴露已提交前缀；后果=A；可达=host；现有测试=empty_storage_exposes_no_tables、report_exposes_only_the_committed_prefixes；变红改动=unwrap_or(0) 改容量常量；verdict=OK
- 覆盖表: 条目=[validate_view](os/libs/minix-boot/src/kernel_info.rs) 的每表溢出臂（memmap/reserved）；后果=A；可达=host；现有测试=test_validate_rejects_memmap_span_overflow、test_validate_rejects_reserved_span_overflow；变红改动=4a 去掉 reserved（实跑红）；verdict=OK
- 覆盖表: 条目=[validate_view](os/libs/minix-boot/src/kernel_info.rs) 的交叉归并溢出臂；后果=C；可达=host；现有测试=（无，期望串由 4a 兜底）；变红改动=checked_add 改 saturating_add（实跑绿）；verdict=缺
- 覆盖表: 条目=[validate_requiring_sources](os/libs/minix-boot/src/kernel_info.rs) 的权威过滤；后果=A；可达=host；现有测试=test_validate_requiring_sources_rejects_records_from_the_other_input、does_not_borrow_another_inputs_coverage；变红改动=authority 过滤传 None；verdict=OK
- 覆盖表: 条目=[check_boot_postconditions](os/libs/minix-boot/src/kernel_info.rs) 的 4 GiB 下界；后果=B；可达=host；现有测试=test_boot_postconditions_reject_low_virtual_base、reject_virtual_base_exactly_u32_max、accept_virtual_base_just_above_u32_max；变红改动=> 改 >=；verdict=OK
- 覆盖表: 条目=[KinfoStruct](os/libs/minix-types/src/types/kinfo.rs) 的 32 B 布局；后果=B；可达=host；现有测试=test_kinfo_layout_frozen；变红改动=_padding 改 [u8; 8]；verdict=OK
- 覆盖表: 条目=[kinfo_payload](os/kernel/src/misc.rs) 的字段映射；后果=B；可达=host；现有测试=test_kinfo_payload_field_mapping、test_dispatch_getinfo_kinfo_wired_to_data_copy_vmcheck；变红改动=user_sp 与 nr_procs 互换；verdict=OK
- 覆盖表: 条目=[load_kernel_with_loader_gated](os/boot-shim/src/loader.rs) 的 gate-before-write 与 entry=VMA；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write、gated_loader_rejects_entry_not_equal_to_first_load_vma；变红改动=layout_gate 移到 copy 之后；verdict=OK
- 覆盖表: 条目=[load_segments_into_buffer](os/boot-shim/src/loader.rs) 的 sanity-check 先于写；后果=A；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing；变红改动=边校验边拷贝；verdict=OK
- 覆盖表: 条目=[load_boot_modules_into](os/boot-shim/src/loader.rs) 的槽位宽度与缺模块 fail-fast；后果=A；可达=host；现有测试=load_boot_modules_rejects_a_short_slot_array、test_load_boot_modules_panics_on_missing；变红改动=assert 改 if 跳过；verdict=OK
- 覆盖表: 条目=[run_self_boot](os/kernel-image/src/bootface_common.rs) 的 DTB 边界/container/bump/无 /memory halt 臂；后果=A；可达=qemu；现有测试=设计 Ch4 记录 QEMU 无法稳定合成，qemu 脚本只覆盖 magic bad、no BootFileTable、module placement failed 三例；变红改动=删 dtb_bounded 第二次检查；verdict=OK（按设计 Ch4 的兜底）
- 覆盖表: 条目=[run_self_boot](os/kernel-image/src/bootface_common.rs) 的串口字面量与 qemu 脚本契约；后果=C；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh grep 的 module placement failed 与 no BootFileTable (chosen) 均在源码中；变红改动=改 halt 文案不改脚本；verdict=OK

SUBAGENT WORK END
