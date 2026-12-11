<!-- wf5 {"body_sha": "426ed8529d3e3267d6b7aaf3bfd0996e943d4cfc2ec76f2c6a62acb3a6d95b44", "commit": "2ecc38f904cd2869469c1ce0789b8b3a9a6eae45", "dispatch": "ses_wf501bootcode81testa52d2080103dc", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r81-1d80cdd6/inputs/body-ch12-0839851b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r81-1d80cdd6/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r81", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — 依据: §01-design.v4, §Ch2. 四条不变量
- §Ch2. 四条不变量 OK — 依据: §01-design.v4, §Ch1. 核心抽象
- §Ch3. 决策清单 RESOLVED — F-79bdce6914c6 — "越界与低于 `buf_base` 的段各有夹具"
- §Ch3. 决策清单 RESOLVED — F-93a938510c90 — "Rust 统一分词、拒绝与整条丢弃规则"
- §Ch3. 决策清单 RESOLVED — F-f41edaba471c — "「借用期背衬不得覆盖」与「UEFI 必读进堆」两条合同只在构造点可见"
- §Ch4. 衔接声明 OK — 依据: §Ch3. 决策清单, §Ch2. 四条不变量

## Probes
CE-01: PASS — evidence: 表：failures=[]；warnings=CE-02,CE-05,CE-06,CE-08（CE-01 不在 failures/warnings，无 FATAL）
CE-08: REPORT — evidence: 表：{"CE-08": "REPORT"}；failures=[]、freeze_failures=[]，按表原样记录，不另报 finding
变异: os/boot-shim/src/loader.rs:first_overlapping_pair 的反向相邻区间已入 test_first_overlapping_pair_abutting（[phdr(0x2000,0x1000), phdr(0x1000,0x1000)] 期望 None）；把判据改成 `a.paddr <= b_end` 该断言即红
执行说明: 本轮实际跑 6 条 A 行变异（R-001/R-002/R-003/R-005/R-015/R-024），均在 audit 副本上改 production 行后 cargo test 定向运行，六条全部 exit 101（目标测试红），随后恢复原文并核对 sha256 与仓库一致；其余行只做静态裁定。
环境说明: minix-types 的 test_c_bridge_fs_stat_offsets_match_rust_layout 在只含 os/ 的 audit 副本里因读不到 tools/atf-c-compat/posix-stubs.c 而红（测试注释自己写明这是挂载配方问题，不是布局漂移），与本篇代码集无关；真仓库路径存在。
覆盖表: 条目=R-001；后果=A；可达=host；现有测试=test_read_required_panics_on_missing_kernel（catch_unwind 断言 is_err）；变红改动=read_required 的 None 臂改返回空 FileBytes::Owned；已执行=exit 101；verdict=OK
覆盖表: 条目=R-002；后果=A；可达=host；现有测试=test_load_segments_into_phys_memory_rejects_overlapping_elf（matches Err(InvalidSegment)）；变红改动=first_overlapping_pair 判据 is_some 改 is_none；已执行=exit 101；verdict=OK
覆盖表: 条目=R-003；后果=A；可达=host；现有测试=source_destination_overlap_stops_before_any_segment_write（catch_unwind 断言 is_err）；变红改动=validate 里的重叠检查换成 None；已执行=exit 101；verdict=OK
覆盖表: 条目=R-004；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_image_without_load_segments（matches Err(NoLoadSegments)）；变红改动=`if !found_load` 改 `if false`（随后 checked_sub 报 InvalidSegment，断言红）；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-005；后果=A；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing（assert_eq 精确错误 + 缓冲区未写）；变红改动=TargetBufferTooSmall 换成 InvalidSegment；已执行=exit 101；verdict=OK
覆盖表: 条目=R-006；后果=A；可达=host；现有测试=test_buffer_and_phys_loaders_share_segment_spans（真实分配上执行该 unsafe 复制；前提本身归 code-correctness 轴）；变红改动=无（Safety 文档行；对应块见 R-007/R-008）；已执行=未执行（文档锚点）；verdict=OK
覆盖表: 条目=R-007；后果=A；可达=host；现有测试=test_buffer_and_phys_loaders_share_segment_spans（phys 加载器一次真实调用）；变红改动=删掉 bss_len>0 的零填；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-008；后果=A；可达=host；现有测试=test_buffer_and_phys_loaders_share_segment_spans（BSS 尾部逐字节断言）；变红改动=copy 长度 file_len 改 0（文件字节断言红）；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-009；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（gate 内读到未写哨兵 0xA5）；变红改动=无（Safety 文档行；对应块见 R-012）；已执行=未执行（文档锚点）；verdict=OK
覆盖表: 条目=R-010；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write / gated_loader_rejects_entry_not_equal_to_first_load_vma；变红改动=gate 调用移到复制之后（哨兵断言红）；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-011；后果=A；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma（断言 panic 消息含 "ELF entry does not equal the first PT_LOAD VMA" 且 gate 未跑）；变红改动=断言比较对象换成 kern_phys_base（消息不匹配即红；直接删断言则进程崩溃，测试注释已记录该极限）；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-012；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（backing[0] 由 0xA5 变 0x00 证明复制发生）；变红改动=该 unsafe 调用改 no-op；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-013；后果=A；可达=host；现有测试=test_load_boot_modules_loads_all_in_contract_order（契约顺序 + 字节落点 + 页尾清零）；变红改动=无（Safety 文档行；对应块见 R-018）；已执行=未执行（文档锚点）；verdict=OK
覆盖表: 条目=R-014；后果=A；可达=host；现有测试=test_load_boot_modules_loads_all_in_contract_order / test_load_boot_modules_into_trims_elf_to_file_end；变红改动=MODULE_NAMES 迭代改 take(1)（n 断言红）；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-015；后果=A；可达=host；现有测试=load_boot_modules_rejects_a_short_slot_array（should_panic "module slot array"）；变红改动=断言阈值 MODULE_NAMES.len() 改 1；已执行=exit 101；verdict=OK
覆盖表: 条目=R-016；后果=A；可达=host；现有测试=test_load_boot_modules_panics_on_missing（catch_unwind 断言 is_err）；变红改动=缺失模块改 unwrap_or 空 FileBytes；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-017；后果=A；可达=host；现有测试=load_boot_modules_panics_when_allocation_fails（should_panic "out of memory loading boot module"）；变红改动=分配失败改 unwrap_or(0)（测试以进程崩溃失败，注释已记录该极限）；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-018；后果=A；可达=host；现有测试=test_load_boot_modules_loads_all_in_contract_order（每模块字节 == 0x10+i、页尾全零）；变红改动=copy 长度改 0（字节断言红）；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-019；后果=A；可达=host；现有测试=segment_spans_rejects_a_wrapping_span（matches Err(InvalidSegment)）；变红改动=checked_add 改 wrapping_add；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-020；后果=A；可达=host；现有测试=segment_spans_rejects_a_wrapping_span；变红改动=错误变体改 NoLoadSegments（matches 断言红）；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-021；后果=A；可达=host；现有测试=load_segments_reject_both_wrapping_arms（filesz=0x20 与 filesz=0 两臂都 matches Err(InvalidSegment)）；变红改动=文档描述的 checked_add 改 wrapping_add（两臂红）；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-022；后果=A；可达=host；现有测试=load_segments_reject_both_wrapping_arms；变红改动=同上；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-023；后果=A；可达=host；现有测试=load_segments_reject_both_wrapping_arms；变红改动=错误变体改 SegmentOutOfBounds（matches 断言红）；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-024；后果=A；可达=host；现有测试=test_build_module_path_joins_with_slash（assert_eq "/EFI/minix/modules/vm"）；变红改动=path.push('/') 改 '-'；已执行=exit 101；verdict=OK
覆盖表: 条目=R-025；后果=A；可达=host；现有测试=test_build_module_path_joins_with_slash（assert_eq ".../memory"）；变红改动=同上；已执行=未执行（与 R-024 同一变异，已执行）；verdict=OK
覆盖表: 条目=R-026；后果=A；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf（不触碰不安全的物理复制，直接走 compute）；变红改动=无（注释行；其描述的代码路径由本测试四个布局断言钉住）；已执行=未执行（注释锚点）；verdict=OK
覆盖表: 条目=R-027；后果=A；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf（unwrap 后布局四断言）；变红改动=paddr+memsz 计算改 paddr+filesz（kern_size 断言红）；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-028；后果=A；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf（kern_phys_base == 0x200000）；变红改动=min 改 max；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-029；后果=A；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf（kern_virt_base == 0xFFFFFFFF80000000）；变红改动=vaddr 改 paddr；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-030；后果=A；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf（kern_size == 0x800）；变红改动=取 filesz 作段末端；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-031；后果=A；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf（entry_point == 0xFFFFFFFF80001000）；变红改动=e_entry 改常量 0；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-032；后果=A；可达=host；现有测试=build_elf_at_phys 夹具（gated_loader_runs_gate_before_any_segment_write 与 kern_size 测试经 AlignedPage 使用）；变红改动=去掉 AlignedPage 的 repr(align(4096))；已执行=未执行（夹具断言）；verdict=OK
覆盖表: 条目=R-033；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（gate 先于写的哨兵）；变红改动=gate 移到 load 之后；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-034；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（gate 内 backing[0] == 0xA5）；变红改动=先复制后调 gate；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-035；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（result.is_ok + err 打印）；变红改动=validate 的 overlap 判据取反（result 变 Err）；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-036；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（gate_ran）；变红改动=删掉 layout_gate 调用；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-037；后果=A；现有测试=gated_loader_runs_gate_before_any_segment_write（backing[0] == 0x00 段字节来自 ELF 0x1000）；变红改动=段复制改从 ELF 头偏移 0 取；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-038；后果=A；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma（断言消息 + gate 未跑）；变红改动=无（注释行；所述极限由该测试的 catch_unwind 断言钉住）；已执行=未执行（注释锚点）；verdict=OK
覆盖表: 条目=R-039；后果=A；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma（catch_unwind 捕获断言 panic）；变红改动=删掉 entry/VMA 断言（进程转入物理复制而崩溃，测试注释已记录）；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-040；后果=A；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma（msg.contains 指定断言文本）；变红改动=断言消息改写成别的文本；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-041；后果=A；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma（!gate_ran）；变红改动=把 gate 调用移到 entry 断言之前；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-042；后果=A；可达=host；现有测试=test_read_required_panics_on_missing_kernel（result.is_err）；变红改动=read_required 的 None 臂不 panic；已执行=未执行（与 R-001 同一变异，已执行 exit 101）；verdict=OK
覆盖表: 条目=R-043；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_image_without_load_segments（matches 断言）；变红改动=PT_LOAD 迭代保留 PT_NULL（found_load 恒真）；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-044；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_image_without_load_segments；变红改动=错误变体改 InvalidSegment；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-045；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_filesz_greater_than_memsz（matches FileszExceedsMemsz）；变红改动=迭代器里 filesz>memsz 守卫改 >=（相等夹具仍红）；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-046；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_filesz_greater_than_memsz；变红改动=错误变体改 InvalidSegment；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-047；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_paddr_memsz_overflow（matches InvalidSegment）；变红改动=checked_add 改 wrapping_add；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-048；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_paddr_memsz_overflow；变红改动=错误变体改 NoLoadSegments；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-049；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_truncated_mid_segment（matches SegmentOutOfBounds）；变红改动=段错误 `?` 改 continue（静默缩小布局）；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-050；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_truncated_mid_segment；变红改动=错误变体改 InvalidSegment；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-051；后果=A；可达=host；现有测试=test_validate_rejects_truncated_mid_segment_before_load（matches SegmentOutOfBounds）；变红改动=validate 前吞掉错误；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-052；后果=A；可达=host；现有测试=test_validate_rejects_truncated_mid_segment_before_load；变红改动=错误变体改 InvalidSegment；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-053；后果=A；可达=host；现有测试=test_load_segments_into_buffer_propagates_truncated_mid_segment（matches SegmentOutOfBounds）；变红改动=错误折叠成 Ok(0)；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-054；后果=A；可达=host；现有测试=test_load_segments_into_buffer_propagates_truncated_mid_segment；变红改动=错误变体改 InvalidSegment；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-055；后果=A；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing（assert_eq 精确 TargetBufferTooSmall{needed_end:0x2000,buf_len:0x1000}）；变红改动=错误变体改 InvalidSegment；已执行=未执行（与 R-005 同一变异，已执行 exit 101）；verdict=OK
覆盖表: 条目=R-056；后果=A；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing；变红改动=needed_end 改 mem_end+1；已执行=未执行（与 R-005 同一变异，已执行 exit 101）；verdict=OK
覆盖表: 条目=R-057；后果=A；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing（buf == before，sanity 循环零写入）；变红改动=先写第一段再检查第二段；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-058；后果=A；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base（expect 成功）；变红改动=checked_sub 失败改 relocate 到 0；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-059；后果=A；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base（count == 1）；变红改动=count 不递增；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-060；后果=A；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base（buf[0] == 0xAB 且 != 0xEE）；变红改动=源偏移取错段；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-061；后果=A；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base（buf[0x7FF] == 0xAB）；变红改动=copy 长度减 1；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-062；后果=A；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base（buf[0x800] 哨兵 0xC3）；变红改动=零填越过 memsz；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-063；后果=A；可达=host；现有测试=borrowed_file_bytes_reach_both_load_paths（BorrowedLoader 走 gated 内核路径，kern_size 0x800）；变红改动=FileBytes::Borrowed(_) => &[]；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-064；后果=A；可达=host；现有测试=borrowed_file_bytes_reach_both_load_paths（expect 解析成功）；变红改动=同上；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-065；后果=A；可达=host；现有测试=borrowed_file_bytes_reach_both_load_paths（kern_size == 0x800）；变红改动=布局按 filesz 取末端；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-066；后果=A；可达=host；现有测试=borrowed_file_bytes_reach_both_load_paths（BorrowedLoader 走 load_boot_modules_into）；变红改动=as_slice 的 Borrowed 臂返回空；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-067；后果=A；可达=host；现有测试=borrowed_file_bytes_reach_both_load_paths（n == MODULE_NAMES.len()）；变红改动=循环 take(1)；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-068；后果=A；可达=host；现有测试=borrowed_file_bytes_reach_both_load_paths（每个 m.len == payload.len()）；变红改动=as_slice 的 Borrowed 臂返回空（len 变 0）；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-069；后果=A；可达=host；现有测试=test_load_kernel_with_loader_gated_kern_size_includes_bss（expect filesz<memsz 合法）；变红改动=segment_spans 里 memsz 改 filesz；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-070；后果=A；可达=host；现有测试=test_load_kernel_with_loader_gated_kern_size_includes_bss（expect）；变红改动=validate 对 filesz<memsz 误报错；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-071；后果=A；可达=host；现有测试=test_load_kernel_with_loader_gated_kern_size_includes_bss（kern_size == 0x800）；变红改动=kern_size 取 filesz 末端（0x400）；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-072；后果=A；可达=host；现有测试=test_load_segments_into_buffer_fitting_load_counts_all（expect 覆盖 file+BSS）；变红改动=mem_end 检查改 file_end；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-073；后果=A；可达=host；现有测试=test_load_segments_into_buffer_fitting_load_counts_all（count == 1）；变红改动=count 不递增；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-074；后果=A；可达=host；现有测试=test_load_segments_into_buffer_fitting_load_counts_all（buf[0] == 0xAB）；变红改动=文件区不复制；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-075；后果=A；可达=host；现有测试=test_load_segments_into_buffer_fitting_load_counts_all（buf[0x7ff] == 0xAB）；变红改动=copy 长度减 1；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-076；后果=A；可达=host；现有测试=test_load_segments_into_buffer_fitting_load_counts_all（buf[0x800] == 0 BSS 起始）；变红改动=不零填 BSS；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-077；后果=A；可达=host；现有测试=test_load_segments_into_buffer_fitting_load_counts_all（buf[0xBFF] == 0 BSS 末字节）；变红改动=零填长度减 1；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-078；后果=A；可达=host；现有测试=test_load_segments_into_buffer_fitting_load_counts_all（buf[0xC00] 哨兵 0xC3）；变红改动=零填越过 memsz；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-079；后果=A；可达=host；现有测试=test_buffer_and_phys_loaders_share_segment_spans（expect 缓冲覆盖整段）；变红改动=mem_end 检查改 file_end；已执行=未执行（本轮执行清单见上）；verdict=OK
覆盖表: 条目=R-080；后果=A；可达=host；现有测试=test_buffer_and_phys_loaders_share_segment_spans（count == 1）；变红改动=count 不递增；已执行=未执行（本轮执行清单见上）；verdict=OK

SUBAGENT WORK END
