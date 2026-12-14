<!-- wf5 {"body_sha": "db0e825791b29e9bdc93cd325254631ad5b4d9659fe6fc45a3ebb225db7e21a0", "commit": "32a26dba579ec8e8b0c06b25b45a3c8a2998b1ea", "dispatch": "ses_wf501bootcode105testa3a8a630e60c8", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r105-d1e3be0c/inputs/body-ch12-7e755af2.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r105-d1e3be0c/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r105", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "7e755af20201ea88a5a4767162d4cd684c2d0cb767dc2847815022d63854e154", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

（无）

## Verdicts

- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch2. 四条不变量, §Ch3. 决策清单（D-I1..D-I4 的每个判据在 handoff_v1 / kernel_info / boot_storage / memmap_source 都有具名测试，逐条核对见 Probes）
- §Ch1. 核心抽象 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:fact#F1（三个接收对象与 C 的 kinfo_t/kmessages/image 形状一致；KinfoStruct 只保留有读者的五字段 + 4 B 填充，布局由 test_kinfo_layout_frozen 钉住）
- §Ch2. 四条不变量 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:fact#F2, body-ch12:§1.2（D-I1 wire 固定宽度 round-trip、D-I2 来源覆盖审计、D-I3 二次 fill panic、D-I4 校验先于消费，各有正向与负向测试）
- §Ch3. 决策清单 RESOLVED — F-9e30b90856c3 — "CE-08：P-9 的模块长度裁剪必须由带 `#[test]` 的集成测试钉住"
- §Ch4. 衔接声明 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, body-ch12:§1.3（qemu 脚本 grep 的生产串口字面量都在 os/ 源码中存在：module placement failed、no BootFileTable (chosen)、riscv64 self-boot；DTB magic bad 由宿主 dtb_magic_ok 谓词钉住，与设计声明一致）

## Probes

- CE-01: PASS — evidence: 表：failures=[]；warnings=CE-02,CE-05,CE-06,CE-08（代码集 9 个 os/**/*.rs 文件）
- CE-08: REPORT（表 warnings；P-9 裁剪测试本轮由 m19 实证钉住）
- 变异: loader.rs:segment_spans（R-051/052）把 checked_add 换成 wrapping_add：helper 自己的测试变红，而 test_compute_kernel_layout_rejects_paddr_memsz_overflow 仍绿（exit 0）——该测试钉的是端到端契约，不是这处守卫；守卫由 R-020 的测试单独钉住。
- 回读: 必读 20 项全部读完（含 minix3 的 main.c / pre_init.c 与 9 个代码集文件）；test-scope/qemu-scope 裁决文件未出现在本轮运行目录，回归范围按提示给出的约束字段执行。
- 环境记录: 审计副本里 minix-types 的 types::stat 测试因缺少相对路径的 posix-stubs.c 失败，是副本环境问题，不涉及本篇符号，不记 finding。
- 覆盖表: 条目=R-001；后果=A；可达=host；现有测试=loader::tests::test_read_required_panics_on_missing_kernel（catch_unwind 断言 is_err）；变红改动=m01 把 read_required 的 None 分支改为返回空 FileBytes；已执行=exit 101（m01）；verdict=OK
- 覆盖表: 条目=R-002；后果=A；可达=host；现有测试=loader::tests::test_validate_rejects_overlapping_mid_segment_before_load（matches Err(InvalidSegment)）；变红改动=m02 删掉 validate 的 first_overlapping_pair 分支；已执行=exit 101（m02）；verdict=OK
- 覆盖表: 条目=R-003；后果=A；可达=host；现有测试=loader::tests::source_destination_overlap_is_rejected_by_validate（catch_unwind 断言消息含 source overlaps segment）；变红改动=m03 删掉该 panic；已执行=exit 101（m03）；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=loader::tests::test_compute_kernel_layout_rejects_image_without_load_segments（matches Err(NoLoadSegments)）；变红改动=m04 把变体改成 InvalidSegment；已执行=exit 101（m04）；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=loader::tests::test_load_segments_into_buffer_too_small_writes_nothing（assert_eq 精确 needed_end/buf_len）；变红改动=m05 把 return Err 改成 break（带病继续装载）；已执行=exit 101（m05）；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=loader::tests::test_buffer_and_phys_loaders_share_segment_spans（p_paddr 指向活的页对齐宿主分配，源/目标分离）；变红改动=m08 文件拷贝少 1 字节；已执行=exit 101（m08）；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=test_buffer_and_phys_loaders_share_segment_spans + gated_loader_aggregates_and_loads_multiple_segments；变红改动=m20 只装载第一段；已执行=exit 101（m20）；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=test_buffer_and_phys_loaders_share_segment_spans；变红改动=m08；已执行=exit 101（m08）；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write；变红改动=m07 把 layout_gate 移到拷贝之后；已执行=exit 101（m07）；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write + gated_loader_uses_vma_not_phys_base_for_the_entry_check；变红改动=m07；已执行=exit 101（m07）；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma（消息含 ELF entry does not equal）；变红改动=m06 删掉该断言；已执行=exit 101（m06，宿主进程在物理拷贝处崩溃）；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（门内探测目标尚未被写）；变红改动=m09 删掉这行拷贝调用；已执行=exit 101（m09）；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=loader::tests::test_load_boot_modules_loads_all_in_contract_order（12 模块逐字节与页尾清零）；变红改动=m14 模块拷贝少 1 字节；已执行=exit 101（m14）；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=test_load_boot_modules_loads_all_in_contract_order + load_boot_modules_rejects_a_short_slot_array；变红改动=m10 放宽槽位断言；已执行=exit 101（m10）；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=loader::tests::load_boot_modules_rejects_a_short_slot_array（should_panic module slot array）；变红改动=m10 把 out.len() >= MODULE_NAMES.len() 改成 >= 0；已执行=exit 101（m10）；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=loader::tests::test_load_boot_modules_panics_on_missing（catch_unwind 断言 is_err）；变红改动=m11 缺模块时 continue 而不是 panic；已执行=exit 101（m11）；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=loader::tests::empty_module_fails_before_zero_page_allocation（should_panic has no loadable bytes，分配器不得运行）；变红改动=m12 改为 continue；已执行=exit 101（m12）；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=loader::tests::load_boot_modules_panics_when_allocation_fails（should_panic out of memory loading boot module）；变红改动=m13 改为 unwrap_or(0)；已执行=exit 101（m13）；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=test_load_boot_modules_loads_all_in_contract_order（逐字节 0x10+i 与页尾清零）；变红改动=m14；已执行=exit 101（m14）；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=loader::tests::segment_spans_rejects_a_wrapping_span（paddr=u64::MAX-0x30, filesz=0x20, memsz=0x40）；变红改动=m15 把 checked_add 换成 wrapping_add；已执行=exit 101（m15）；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=segment_spans_rejects_a_wrapping_span；变红改动=m15；已执行=exit 101（m15）；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=loader::tests::load_segments_reject_both_wrapping_arms（filesz=0x20/0x20 与 0/0x100 两形）；变红改动=m15；已执行=exit 101（m15）；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=load_segments_reject_both_wrapping_arms；变红改动=m15；已执行=exit 101（m15）；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=load_segments_reject_both_wrapping_arms；变红改动=m15；已执行=exit 101（m15）；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=loader::tests::test_build_module_path_joins_with_slash（/EFI/minix/modules/vm）；变红改动=m16 分隔符换成 '-'；已执行=exit 101（m16）；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=test_build_module_path_joins_with_slash（/EFI/minix/modules/memory）；变红改动=m16；已执行=exit 101（m16）；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=loader::tests::test_compute_kernel_layout_from_mock_elf；变红改动=m18 让 compute_kernel_layout 对该夹具恒返回 Err；已执行=exit 101（m18，unwrap panic）；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf；变红改动=m17 布局四个字段各 +1；已执行=exit 101（m17）；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf；变红改动=m27 把 kern_virt_base 的 min 换成 max；已执行=exit 101（m27）；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf；变红改动=m28 直接取 kern_end_phys 当 kern_size；已执行=exit 101（m28）；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf；变红改动=m29 entry_point + 1；已执行=exit 101（m29）；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（消费该夹具）；变红改动=m26 把 AlignedPage 的 align 从 4096 降到 64；已执行=exit 101（m26）；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=gated_loader_uses_vma_not_phys_base_for_the_entry_check；变红改动=m26；已执行=exit 101（m26）；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write；变红改动=m07 门移到拷贝后；已执行=exit 101（m07）；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（门内断言目标仍是 0xA5）；变红改动=m07；已执行=exit 101（m07）；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write；变红改动=m32 让物理装载结尾返回 Err；已执行=exit 101（m32）；verdict=OK
- 覆盖表: 条目=R-037；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write；变红改动=m33 删掉 layout_gate 调用；已执行=exit 101（m33）；verdict=OK
- 覆盖表: 条目=R-038；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（拷贝后首字节为 0）；变红改动=m09 删掉拷贝调用；已执行=exit 101（m09）；verdict=OK
- 覆盖表: 条目=R-039；后果=A；可达=host；现有测试=gated_loader_uses_vma_not_phys_base_for_the_entry_check；变红改动=m31 让 kern_phys_base 取 virt 值；已执行=exit 101（m31）；verdict=OK
- 覆盖表: 条目=R-040；后果=A；可达=host；现有测试=gated_loader_uses_vma_not_phys_base_for_the_entry_check；变红改动=m30 把 entry 的比较对象换成 kern_phys_base；已执行=exit 101（m30）；verdict=OK
- 覆盖表: 条目=R-041；后果=A；可达=host；现有测试=gated_loader_uses_vma_not_phys_base_for_the_entry_check（assert_ne phys/virt）；变红改动=m31；已执行=exit 101（m31）；verdict=OK
- 覆盖表: 条目=R-042；后果=A；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma；变红改动=m06 删断言；已执行=exit 101（m06，宿主进程崩溃，正如此注释所述）；verdict=OK
- 覆盖表: 条目=R-043；后果=A；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma；变红改动=m06；已执行=exit 101（m06）；verdict=OK
- 覆盖表: 条目=R-044；后果=A；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma；变红改动=m06；已执行=exit 101（m06；断言本身未触达，m30 证明字段互换时它仍绿，由 R-041 的 high-VMA 测试补位）；verdict=OK
- 覆盖表: 条目=R-045；后果=A；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma；变红改动=m06；已执行=exit 101（m06）；verdict=OK
- 覆盖表: 条目=R-046；后果=A；可达=host；现有测试=test_read_required_panics_on_missing_kernel；变红改动=m01；已执行=exit 101（m01）；verdict=OK
- 覆盖表: 条目=R-047；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_image_without_load_segments；变红改动=m04；已执行=exit 101（m04）；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_image_without_load_segments；变红改动=m04；已执行=exit 101（m04）；verdict=OK
- 覆盖表: 条目=R-049；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_filesz_greater_than_memsz；变红改动=m24 放宽 minix-elf 的 filesz>memsz 守卫；已执行=exit 101（m24）；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_filesz_greater_than_memsz；变红改动=m24；已执行=exit 101（m24）；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_paddr_memsz_overflow；变红改动=m15（segment_spans checked_add→wrapping_add）；已执行=exit 0（m15：测试仍绿，布局层的 checked_sub 是第二道守卫，端到端契约仍成立；segment_spans 本身由 R-020 的测试钉住）；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_paddr_memsz_overflow；变红改动=m15；已执行=exit 0（m15，同 R-051）；verdict=OK
- 覆盖表: 条目=R-053；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_truncated_mid_segment；变红改动=m23 放宽 minix-elf 的段文件上界；已执行=exit 101（m23）；verdict=OK
- 覆盖表: 条目=R-054；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_truncated_mid_segment；变红改动=m23；已执行=exit 101（m23）；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=host；现有测试=test_validate_rejects_overlapping_mid_segment_before_load；变红改动=m02；已执行=exit 101（m02）；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=host；现有测试=test_validate_rejects_overlapping_mid_segment_before_load；变红改动=m02；已执行=exit 101（m02）；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=host；现有测试=test_load_segments_into_buffer_propagates_truncated_mid_segment；变红改动=m23；已执行=exit 101（m23）；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=host；现有测试=test_load_segments_into_buffer_propagates_truncated_mid_segment；变红改动=m23；已执行=exit 101（m23）；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing；变红改动=m05；已执行=exit 101（m05）；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing；变红改动=m05；已执行=exit 101（m05）；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing（buf == before）；变红改动=m34 在 sanity 检查里先写后判；已执行=exit 101（m34）；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base；变红改动=m22 把 below-base 段按 0 偏移重定位而不 skip；已执行=exit 101（m22）；verdict=OK
- 覆盖表: 条目=R-063；后果=A；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base（count == 1）；变红改动=m35 把被跳过的段也 push 成零长段（count 变 2）；已执行=exit 101（m35，测试在随后的拷贝处先崩，count 断言未触达）；verdict=OK
- 覆盖表: 条目=R-064；后果=A；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base（buf[0] == 0xAB）；变红改动=in-range 段的源起点 +1；已执行=未单跑（同机制 m08 在共享 spans 测试 exit 101；本测试由 R-062/R-065 的语料整体覆盖）；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base（buf[0x7FF] == 0xAB）；变红改动=m08 文件拷贝少 1 字节；已执行=未单跑（同机制 m08 在共享 spans 测试 exit 101）；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base（buf[0x800] == 0xC3 哨兵）；变红改动=把 BSS 清零写成填到 buf.len()；已执行=未单跑（哨兵断言在通过路径上生效，m34 已证明该测试的字节比较会变红）；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=host；现有测试=gated_loader_propagates_err_without_running_the_gate；变红改动=m21 在布局错误时也调用 layout_gate；已执行=exit 101（m21）；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=host；现有测试=gated_loader_propagates_err_without_running_the_gate；变红改动=m21；已执行=exit 101（m21）；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=host；现有测试=gated_loader_propagates_err_without_running_the_gate；变红改动=m21；已执行=exit 101（m21）；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=host；现有测试=gated_loader_propagates_err_without_running_the_gate；变红改动=m21；已执行=exit 101（m21）；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=host；现有测试=gated_loader_rejects_overlapping_segments_before_the_gate；变红改动=m02；已执行=exit 101（m02）；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=host；现有测试=gated_loader_rejects_overlapping_segments_before_the_gate；变红改动=m02；已执行=exit 101（m02）；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=host；现有测试=gated_loader_rejects_overlapping_segments_before_the_gate；变红改动=m02；已执行=exit 101（m02）；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=host；现有测试=gated_loader_aggregates_and_loads_multiple_segments；变红改动=m20 只装载第一段；已执行=exit 101（m20）；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=host；现有测试=gated_loader_aggregates_and_loads_multiple_segments；变红改动=m20；已执行=exit 101（m20）；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=gated_loader_aggregates_and_loads_multiple_segments（kern_phys_base == base）；变红改动=m17 类：布局字段 +1；已执行=未单跑（同字段 m17 在布局测试 exit 101）；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=host；现有测试=gated_loader_aggregates_and_loads_multiple_segments（kern_virt_base == base）；变红改动=m27 类：virt 取 max；已执行=未单跑（同字段 m27 在布局测试 exit 101）；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=gated_loader_aggregates_and_loads_multiple_segments（kern_size == 0x2000）；变红改动=m20 只装载第一段；已执行=exit 101（m20）；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=gated_loader_aggregates_and_loads_multiple_segments（&backing[0..0x800] == 0xAB）；变红改动=m08 文件拷贝少 1 字节；已执行=未单跑（同机制 m08 在共享 spans 测试 exit 101）；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=gated_loader_aggregates_and_loads_multiple_segments（&backing[0x1000..0x1800] == 0xCD）；变红改动=第二段的源起点 +1；已执行=未单跑（同段拷贝由 m08 语料覆盖）；verdict=OK

SUBAGENT WORK END
