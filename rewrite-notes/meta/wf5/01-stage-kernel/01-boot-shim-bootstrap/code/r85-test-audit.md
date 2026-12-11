<!-- wf5 {"body_sha": "7495a9fef9dcc203a76b300738c068c647c51e158cf8e18a533c9bf29e191921", "commit": "b4624b94a7bde71755370e17e969a5be4d1a40cd", "dispatch": "ses_wf501bootcode85testa69f00f9427a0", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r85-a96a1860/inputs/body-ch12-0839851b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r85-a96a1860/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r85", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

（无）

## Verdicts

- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, body-ch12:§1, fact:pre
- §Ch1. 核心抽象 OK — 依据: §01-design.v4, body-ch12:§1.1, fact:fact#F1, fact:fact#F2
- §Ch2. 四条不变量 OK — 依据: §01-design.v4, §Ch1. 核心抽象, body-ch12:§1.2, body-ch12:§2, fact:fact#F2
- §Ch3. 决策清单 OK — 依据: §01-design.v4, §Ch1. 核心抽象, body-ch12:§1.3, fact:fact#F3, fact:fact#F5
- §Ch4. 衔接声明 OK — 依据: §01-design.v4, §Ch2. 四条不变量, body-ch12:§2.3, fact:fact#F3

## Probes

CE-01: PASS — evidence: 表：failures=[]，freeze_failures=[]（warnings 仅 CE-02/CE-05/CE-06/CE-08，无 CE-01 失败）
变异: os/boot-shim/src/loader.rs:load_segments_into_phys_memory + 本轮实跑 8 条一行变异（copy 长度减半、BSS 清零禁用、重叠判定恒 None、gate 后移、复制调用删除、模块迭代逆序、槽位断言 >=→>、页尾清零删除），全部被现有测试杀死（exit 101）；恢复后 sha256 与 loader.rs.orig 一致，loader 测试 42 passed。
回归实测: boot-shim（test-all）157 passed + ebs_boundary_audit 6 + install_write_once 2；minix-boot 266 passed；minix-kernel（features=mock）874 passed / 8 ignored；minix-types 341 passed + 1 项（stat 对账）在补回 audit 副本缺的 tools/atf-c-compat/posix-stubs.c 后单独通过，见下。
环境注记: audit 副本不含仓库根的 tools/，minix-types 的 test_c_bridge_fs_stat_offsets_match_rust_layout 因此报 NotFound；把 posix-stubs.c 放回 audit/tools/atf-c-compat 后同一测试通过（exit 0），属副本环境差异，不是代码缺陷。
qemu 脚本契约: test-kernel-image-riscv64-bootface.sh 实际 grep 生产串口字面量 "module placement failed" 与 "no BootFileTable (chosen)"（含 bad-sig 的表 magic 负例），与 §Ch4 的声明一致；这些字面量在 bootface_common.rs 中存在。
宿主不可达说明: run_self_boot 是 test=false 的 bin；其纯 gate 函数（select_boot_table/dtb_magic_ok/dtb_bounded/module_gate/module_dest_ok）由 kernel-image gates.rs 宿主测试覆盖，run_self_boot 自身的 7 个 halt 臂中 qemu 覆盖 3 条，其余按 §Ch4 声明由 fail-closed 分支与代码审阅兜底。
- 覆盖表: 条目=R-001；后果=C；可达=host；现有测试=test_read_required_panics_on_missing_kernel（catch_unwind 断言 Err）；变红改动=None 臂改为 return FileBytes::Owned(Vec::new())；已执行=不适用（C 类不占 A/B 配额）；verdict=OK
- 覆盖表: 条目=R-002；后果=C；可达=host；现有测试=test_load_segments_into_phys_memory_rejects_overlapping_elf（matches! Err(InvalidSegment)）；变红改动=first_overlapping_pair(...) 恒返回 None；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-003；后果=A；可达=host；现有测试=source_destination_overlap_stops_before_any_segment_write（catch_unwind 断言 Err）；变红改动=重叠判定改为 None::<(usize, usize)>；已执行=101（变异后该测试红）；verdict=OK
- 覆盖表: 条目=R-004；后果=C；可达=host；现有测试=test_compute_kernel_layout_rejects_image_without_load_segments；变红改动=if !found_load 改为 if false；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-005；后果=C；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing；变红改动=if mem_end > buf.len() 改为 > buf.len() + 0x1000；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-006；后果=D；可达=host；现有测试=无独立测试（unsafe 前提由 R-007/R-008 的变异验证）；变红改动=无可执行变异（文档行）；已执行=不适用（文档行）；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=test_buffer_and_phys_loaders_share_segment_spans（buffer 与 phys 逐字节相等）；变红改动=copy 长度 file_len 改为 file_len / 2；已执行=101；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=test_buffer_and_phys_loaders_share_segment_spans（BSS 尾部逐字节相等）；变红改动=if bss_len > 0 改为 > usize::MAX；已执行=101；verdict=OK
- 覆盖表: 条目=R-009；后果=D；可达=host；现有测试=无独立测试（契约由 R-010/R-012 的变异验证）；变红改动=无可执行变异（文档行）；已执行=不适用（文档行）；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（gate 内读到 0xA5）；变红改动=layout_gate 移到 load_segments_into_phys_memory 之后；已执行=101；verdict=OK
- 覆盖表: 条目=R-011；后果=C；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma（panic 文案含断言原文）；变红改动=删除 entry==kern_virt_base 的 assert_eq；已执行=不适用（C 类；测试注释已自述删掉后是宿主崩溃而非红断言的上限）；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（复制后 backing[0]==0x00）；变红改动=删去 load_segments_into_phys_memory 调用；已执行=101；verdict=OK
- 覆盖表: 条目=R-013；后果=D；可达=host；现有测试=无独立测试（契约由 R-014/R-018 的变异验证）；变红改动=无可执行变异（文档行）；已执行=不适用（文档行）；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=test_load_boot_modules_loads_all_in_contract_order 与 test_load_boot_modules_into_trims_elf_to_file_end；变红改动=MODULE_NAMES.iter() 改为 .rev()；已执行=101（两个测试红）；verdict=OK
- 覆盖表: 条目=R-015；后果=B（容量边界）；可达=host；现有测试=load_boot_modules_rejects_a_short_slot_array（1<12 panic）与 4 个 12 槽成功用例；变红改动=out.len() >= MODULE_NAMES.len() 改为 >；已执行=101（4 个成功用例红）；verdict=OK
- 覆盖表: 条目=R-016；后果=C；可达=host；现有测试=test_load_boot_modules_panics_on_missing（catch_unwind 断言 Err）；变红改动=panic 改为跳过该模块继续；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-017；后果=C；可达=host；现有测试=load_boot_modules_panics_when_allocation_fails（should_panic 文案）；变红改动=unwrap_or_else(panic) 改为 unwrap_or(0)；已执行=不适用（C 类；测试注释已自述改成 0 后在复制处崩溃的上限）；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=test_load_boot_modules_loads_all_in_contract_order（页尾全零断言）；变红改动=remaining 改为 0；已执行=101；verdict=OK
- 覆盖表: 条目=R-019；后果=C；可达=host；现有测试=segment_spans_rejects_a_wrapping_span（matches! Err(InvalidSegment)）；变红改动=segment_spans 的 checked_add 改为 wrapping_add；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-020；后果=C；可达=host；现有测试=segment_spans_rejects_a_wrapping_span；变红改动=同 R-019；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-021；后果=D；可达=host；现有测试=load_segments_reject_both_wrapping_arms（文档行）；变红改动=无可执行变异（文档行）；已执行=不适用（文档行）；verdict=OK
- 覆盖表: 条目=R-022；后果=C；可达=host；现有测试=load_segments_reject_both_wrapping_arms（两种形状都 Err）；变红改动=checked_add 改为 wrapping_add；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-023；后果=C；可达=host；现有测试=load_segments_reject_both_wrapping_arms；变红改动=同 R-022；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-024；后果=C；可达=host；现有测试=test_build_module_path_joins_with_slash；变红改动=path.push('/') 改为 path.push('\\')；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-025；后果=C；可达=host；现有测试=test_build_module_path_joins_with_slash；变红改动=同 R-024；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-026；后果=D；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf（注释行）；变红改动=无可执行变异（注释行）；已执行=不适用（注释行）；verdict=OK
- 覆盖表: 条目=R-027；后果=C；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf；变红改动=kern_phys_base.min(seg.paddr) 改为 max；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-028；后果=C；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf；变红改动=同 R-027；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-029；后果=C；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf；变红改动=kern_virt_base.min(seg.vaddr) 改为 max；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-030；后果=C；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf；变红改动=kern_end_phys.max(seg_end) 改为 min；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-031；后果=C；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf；变红改动=entry_point: iter.ehdr().e_entry 改为 0；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-032；后果=D；可达=host；现有测试=build_elf_at_phys 的调用者（gated_loader_* 两个测试）；变红改动=删除该 assert（AlignedPage 的 repr(align(4096)) 已保证，属冗余自检）；已执行=不适用（D 类）；verdict=OK
- 覆盖表: 条目=R-033；后果=C；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write；变红改动=layout_gate 移到复制之后（同 R-010）；已执行=不适用（C 类；同 R-010 的已执行变异）；verdict=OK
- 覆盖表: 条目=R-034；后果=C；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write；变红改动=同 R-010；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-035；后果=C；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write；变红改动=复制步骤返回 Err(InvalidSegment)；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-036；后果=C；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write；变红改动=不调用 layout_gate；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-037；后果=C；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write；变红改动=删去复制调用（同 R-012）；已执行=不适用（C 类；同 R-012 的已执行变异）；verdict=OK
- 覆盖表: 条目=R-038；后果=D；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma（注释行）；变红改动=无可执行变异（注释行）；已执行=不适用（注释行）；verdict=OK
- 覆盖表: 条目=R-039；后果=C；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma；变红改动=删除 entry==kern_virt_base 的 assert_eq；已执行=不适用（C 类；上限同 R-011）；verdict=OK
- 覆盖表: 条目=R-040；后果=C；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma；变红改动=断言文案改为不含 "ELF entry does not equal"；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-041；后果=C；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma；变红改动=gate_ran 在断言前被置 true；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-042；后果=C；可达=host；现有测试=test_read_required_panics_on_missing_kernel；变红改动=read_required 缺文件时返回空字节；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-043；后果=C；可达=host；现有测试=test_compute_kernel_layout_rejects_image_without_load_segments；变红改动=if !found_load 改为 if false；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-044；后果=C；可达=host；现有测试=test_compute_kernel_layout_rejects_image_without_load_segments；变红改动=同 R-043；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-045；后果=C；可达=host；现有测试=test_compute_kernel_layout_rejects_filesz_greater_than_memsz；变红改动=ELF 迭代器删去 filesz > memsz 检查；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-046；后果=C；可达=host；现有测试=test_compute_kernel_layout_rejects_filesz_greater_than_memsz；变红改动=同 R-045；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-047；后果=C；可达=host；现有测试=test_compute_kernel_layout_rejects_paddr_memsz_overflow；变红改动=checked_add 改为 wrapping_add；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-048；后果=C；可达=host；现有测试=test_compute_kernel_layout_rejects_paddr_memsz_overflow；变红改动=同 R-047；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-049；后果=C；可达=host；现有测试=test_compute_kernel_layout_rejects_truncated_mid_segment；变红改动=迭代器对 Err 段改为 continue；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-050；后果=C；可达=host；现有测试=test_compute_kernel_layout_rejects_truncated_mid_segment；变红改动=同 R-049；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-051；后果=C；可达=host；现有测试=test_validate_rejects_truncated_mid_segment_before_load；变红改动=同 R-049；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-052；后果=C；可达=host；现有测试=test_validate_rejects_truncated_mid_segment_before_load；变红改动=同 R-049；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-053；后果=C；可达=host；现有测试=test_load_segments_into_buffer_propagates_truncated_mid_segment；变红改动=sanity 循环对 Err 段改为 continue；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-054；后果=C；可达=host；现有测试=test_load_segments_into_buffer_propagates_truncated_mid_segment；变红改动=同 R-053；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-055；后果=C；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing；变红改动=mem_end 上限检查放宽为 buf.len()+0x1000；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-056；后果=C；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing；变红改动=同 R-055；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-057；后果=C；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing（预填缓冲区逐字节比较）；变红改动=边校验边写（校验循环内直接 copy）；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-058；后果=C；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base（expect 成功）；变红改动=低于 buf_base 的段改为返回 Err；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-059；后果=C；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base；变红改动=被跳过的段也 count += 1；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-060；后果=C；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base；变红改动=文件字节不复制；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-061；后果=C；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base；变红改动=copy 长度少 1；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-062；后果=C；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base；变红改动=BSS 清零扩到整页；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-063；后果=C；可达=host；现有测试=borrowed_file_bytes_reach_both_load_paths；变红改动=Borrowed 分支返回空 Owned；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-064；后果=C；可达=host；现有测试=borrowed_file_bytes_reach_both_load_paths；变红改动=同 R-063；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-065；后果=C；可达=host；现有测试=borrowed_file_bytes_reach_both_load_paths；变红改动=compute 的 span 用 filesz 而非 memsz；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-066；后果=C；可达=host；现有测试=borrowed_file_bytes_reach_both_load_paths（模块路径）；变红改动=模块循环只跑一个模块；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-067；后果=C；可达=host；现有测试=borrowed_file_bytes_reach_both_load_paths；变红改动=同 R-066；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-068；后果=C；可达=host；现有测试=borrowed_file_bytes_reach_both_load_paths；变红改动=BootModule.len 改为页大小；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-069；后果=C；可达=host；现有测试=test_load_kernel_with_loader_gated_kern_size_includes_bss；变红改动=kern_end_phys 用 file_end 而非 mem_end；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-070；后果=C；可达=host；现有测试=test_load_kernel_with_loader_gated_kern_size_includes_bss；变红改动=同 R-069；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-071；后果=C；可达=host；现有测试=test_load_kernel_with_loader_gated_kern_size_includes_bss；变红改动=同 R-069；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-072；后果=C；可达=host；现有测试=test_load_segments_into_buffer_fitting_load_counts_all；变红改动=mem_end 上限检查改为 > buf.len()+1；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-073；后果=C；可达=host；现有测试=test_load_segments_into_buffer_fitting_load_counts_all；变红改动=count += 2；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-074；后果=C；可达=host；现有测试=test_load_segments_into_buffer_fitting_load_counts_all；变红改动=copy 源改为文件头；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-075；后果=C；可达=host；现有测试=test_load_segments_into_buffer_fitting_load_counts_all；变红改动=copy 长度少 1；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-076；后果=C；可达=host；现有测试=test_load_segments_into_buffer_fitting_load_counts_all；变红改动=不清 BSS；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-077；后果=C；可达=host；现有测试=test_load_segments_into_buffer_fitting_load_counts_all；变红改动=BSS 少清 1 字节；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-078；后果=C；可达=host；现有测试=test_load_segments_into_buffer_fitting_load_counts_all；变红改动=BSS 多清 1 字节；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-079；后果=C；可达=host；现有测试=test_buffer_and_phys_loaders_share_segment_spans；变红改动=buffer 与 phys 各自重算 spans（不再共用 segment_spans）；已执行=不适用（C 类）；verdict=OK
- 覆盖表: 条目=R-080；后果=C；可达=host；现有测试=test_buffer_and_phys_loaders_share_segment_spans；变红改动=phys 循环 count 不计；已执行=不适用（C 类）；verdict=OK

SUBAGENT WORK END
