<!-- wf5 {"body_sha": "228926daf074b000d2688a12d06aa259ba0eaea9b3c31251d3cb99d247c25206", "commit": "611037f88a40bd8e8dcfa65e0b124cc67154dac6", "dispatch": "ses_wf501bootcode86testa32d26c0d371d", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r86-1656fb13/inputs/body-ch12-0839851b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r86-1656fb13/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r86", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

（无）

## Verdicts

- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单、§Ch4. 衔接声明：P-1…P-8 与 D-I1…D-I4 的每条主张都能在代码集里指到落点，无 P0–P2
- §Ch1. 核心抽象 OK — 对照 §01-design.v4、fact:fact#F1、body-ch12:§1.1：三份数据加一条衔接的形状与 `BootReport`/`KernelInfo`/`BootHandoffV1` 一致，`entry_point` 只在 ELF 校验侧
- §Ch2. 四条不变量 OK — 对照 §01-design.v4、fact:fact#F2、body-ch12:§1.2：D-I1…D-I4 各有对应守卫与具名测试（布局门、覆盖审计、`fill_*` 二次拒绝、校验先于消费）
- §Ch3. 决策清单 OK — 对照 §01-design.v4、body-ch12:§1.3：P-1…P-8 的「当前落点」符号逐一存在，P-6-A/P-6-B 的作者裁决与代码一致
- §Ch4. 衔接声明 OK — 对照 §01-design.v4、fact:fact#F3、body-ch12:§1.0：01/02 分界与 `run_self_boot` 的 halt 臂清单和 bootface_common.rs 对得上，qemu 脚本引用的串口字面量与源码一致

## Probes

- 覆盖表: 条目=R-001；后果=A；可达=host；现有测试=test_read_required_panics_on_missing_kernel（catch_unwind 后断言 is_err）；变红改动=read_required 的 None 臂改为返回空 FileBytes；已执行=M1 exit 101；verdict=OK
- 覆盖表: 条目=R-002；后果=A；可达=host；现有测试=test_load_segments_into_phys_memory_rejects_overlapping_elf（断言 matches Err(InvalidSegment)）；变红改动=重叠检查改为 return Ok(ValidatedKernelImage(self))；已执行=M2 exit 101；verdict=OK
- 覆盖表: 条目=R-003；后果=A；可达=host；现有测试=source_destination_overlap_stops_before_any_segment_write（catch_unwind 后断言 is_err）；变红改动=删掉 overlap 命中时的 panic；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_image_without_load_segments（断言 matches Err(NoLoadSegments)）；变红改动=NoLoadSegments 改为 InvalidSegment；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing（assert_eq 精确 Err{needed_end:0x2000,buf_len:0x1000}）；变红改动=needed_end 改用 file_end；已执行=M5 exit 101；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write、test_buffer_and_phys_loaders_share_segment_spans（gate 先于写；两装载器字节一致）；变红改动=删掉 phys 段拷贝循环（行为变异同 R-007）；已执行=未执行（注释行，行为由 R-007/R-008 组核对）；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=test_buffer_and_phys_loaders_share_segment_spans、gated_loader_runs_gate_before_any_segment_write（host 分配页上执行 phys 拷贝）；变红改动=删掉段拷贝循环；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=test_buffer_and_phys_loaders_share_segment_spans（filesz<memsz 用例覆盖 BSS 分支）；变红改动=删掉 write_bytes 的 BSS 清零；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（gate 在任一写之前被调用）；变红改动=layout_gate 移到 phys 拷贝之后；已执行=M4 exit 101（同函数实验）；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write、gated_loader_rejects_entry_not_equal_to_first_load_vma；变红改动=同 R-009；已执行=M4 exit 101（同函数实验）；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma（panic 文本含 entry/VMA 断言）；变红改动=删除 assert_eq entry==VMA；已执行=未执行（宿主上 mutant 以 abort 显现，见测试注释）；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（哨兵证明 gate 时目的地未写）；变红改动=layout_gate 移到该 unsafe 拷贝之后；已执行=M4 exit 101；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=borrowed_file_bytes_reach_both_load_paths（Borrowed 载体走模块装载）；变红改动=模块循环只处理 Owned、跳过 Borrowed；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=borrowed_file_bytes_reach_both_load_paths、test_load_boot_modules_loads_all_in_contract_order；变红改动=12 槽循环提前 break；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=load_boot_modules_rejects_a_short_slot_array（should_panic "module slot array"）；变红改动=assert 改为 if 跳过；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=test_load_boot_modules_panics_on_missing（catch_unwind 后 is_err）；变红改动=缺失模块时 continue 而非 panic；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=load_boot_modules_panics_when_allocation_fails（should_panic "out of memory loading boot module"）；变红改动=alloc 失败时 unwrap_or(0)；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=test_load_boot_modules_loads_all_in_contract_order（校验 start 处 100 字节内容与页尾清零）；变红改动=去掉页尾 write_bytes；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=segment_spans_rejects_a_wrapping_span（matches Err(InvalidSegment)）；变红改动=checked_add 改 wrapping_add；已执行=M3 exit 101；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=segment_spans_rejects_a_wrapping_span；变红改动=同 R-019；已执行=M3 exit 101；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=load_segments_reject_both_wrapping_arms（两种 filesz 形态都必须 Err）；变红改动=同 R-019；已执行=M3 exit 101；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=load_segments_reject_both_wrapping_arms（assert matches! 两种形态）；变红改动=同 R-019；已执行=M3 exit 101；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=load_segments_reject_both_wrapping_arms；变红改动=同 R-019；已执行=M3 exit 101；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=test_build_module_path_joins_with_slash（"/EFI/minix/modules/vm"）；变红改动=路径分隔符改反斜杠；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=test_build_module_path_joins_with_slash（memory）；变红改动=同 R-024；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf（只走纯计算路径，不写 phys）；变红改动=kern_size 改用 filesz；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf；变红改动=同 R-026；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf（kern_phys_base==0x200000）；变红改动=min 改 max；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf（kern_virt_base==0xFFFFFFFF80000000）；变红改动=min 改 max；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf（kern_size==0x800）；变红改动=kern_size 改用 filesz；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf（entry_point==0xFFFFFFFF80001000）；变红改动=e_entry 改为 kern_virt_base；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=build_elf_at_phys 的 fixture 断言（%4096==0），被 gated/borrowed 测试使用；变红改动=fixture 改到非对齐地址（会被该断言拦下）；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（gate 内断言 backing[0]==0xA5）；变红改动=gate 移到拷贝之后；已执行=M4 exit 101；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（gate 内 assert_eq 哨兵）；变红改动=同 R-033；已执行=M4 exit 101；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（assert result.is_ok）；变红改动=同 R-033；已执行=M4 exit 101；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（assert gate_ran）；变红改动=删掉 layout_gate 调用；已执行=M4 exit 101（同实验组）；verdict=OK
- 覆盖表: 条目=R-037；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（copy 后 backing[0]==0x00）；变红改动=不执行 phys 拷贝；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-038；后果=A；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma（文档：mutant 以宿主 abort 显现）；变红改动=删除 entry==VMA 断言；已执行=未执行（abort 而非断言红，见测试注释）；verdict=OK
- 覆盖表: 条目=R-039；后果=A；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma（catch_unwind 包住 gated 调用）；变红改动=同 R-038；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-040；后果=A；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma（panic 文本含 "ELF entry does not equal the first PT_LOAD VMA"）；变红改动=同 R-038；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-041；后果=A；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma（assert !gate_ran：检查先于 gate）；变红改动=assert 移到 gate 之后；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-042；后果=A；可达=host；现有测试=test_read_required_panics_on_missing_kernel（assert result.is_err）；变红改动=read_required 的 None 臂返回空 FileBytes；已执行=M1 exit 101；verdict=OK
- 覆盖表: 条目=R-043；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_image_without_load_segments（assert matches!）；变红改动=NoLoadSegments 改 InvalidSegment；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-044；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_image_without_load_segments；变红改动=同 R-043；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-045；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_filesz_greater_than_memsz（Err(FileszExceedsMemsz)）；变红改动=迭代器不查 filesz>memsz；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-046；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_filesz_greater_than_memsz；变红改动=同 R-045；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-047；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_paddr_memsz_overflow（Err(InvalidSegment)）；变红改动=checked_add 改 wrapping_add；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_paddr_memsz_overflow；变红改动=同 R-047；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-049；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_truncated_mid_segment（Err(SegmentOutOfBounds)）；变红改动=迭代器静默跳过越界段；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_truncated_mid_segment；变红改动=同 R-049；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=host；现有测试=test_validate_rejects_truncated_mid_segment_before_load（matches Err(SegmentOutOfBounds)）；变红改动=segment_iter 错误折叠成 Ok；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=host；现有测试=test_validate_rejects_truncated_mid_segment_before_load；变红改动=同 R-051；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-053；后果=A；可达=host；现有测试=test_load_segments_into_buffer_propagates_truncated_mid_segment（matches Err）；变红改动=错误折叠成 0 段；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-054；后果=A；可达=host；现有测试=test_load_segments_into_buffer_propagates_truncated_mid_segment；变红改动=同 R-053；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing（assert_eq 整条 Err）；变红改动=needed_end 用 file_end；已执行=M5 exit 101；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing；变红改动=同 R-055；已执行=M5 exit 101；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing（assert_eq buf==before：零字节写入）；变红改动=先写段 1 再校验段 2；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base（expect 成功）；变红改动=低于 base 的段重定位到 offset 0；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base（count==1）；变红改动=同 R-058；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base（buf[0]==0xAB）；变红改动=同 R-058；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base（buf[0x7FF]==0xAB）；变红改动=filesz 少拷；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base（buf[0x800]==0xC3）；变红改动=memsz 多写一页；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-063；后果=A；可达=host；现有测试=borrowed_file_bytes_reach_both_load_paths（expect 解析成功）；变红改动=Borrowed 分支返回空 Owned；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-064；后果=A；可达=host；现有测试=borrowed_file_bytes_reach_both_load_paths；变红改动=同 R-063；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=host；现有测试=borrowed_file_bytes_reach_both_load_paths（kern_size==0x800）；变红改动=kern_size 用 filesz；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=host；现有测试=borrowed_file_bytes_reach_both_load_paths（n==MODULE_NAMES.len）；变红改动=模块循环提前 break；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=host；现有测试=borrowed_file_bytes_reach_both_load_paths；变红改动=同 R-066；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=host；现有测试=borrowed_file_bytes_reach_both_load_paths（每槽 len==payload.len）；变红改动=不设置 slot.len；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=host；现有测试=test_load_kernel_with_loader_gated_kern_size_includes_bss（expect 成功）；变红改动=kern_size 用 filesz；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=host；现有测试=test_load_kernel_with_loader_gated_kern_size_includes_bss；变红改动=同 R-069；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=host；现有测试=test_load_kernel_with_loader_gated_kern_size_includes_bss（kern_size==0x800）；变红改动=同 R-069；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=host；现有测试=test_load_segments_into_buffer_fitting_load_counts_all（expect 覆盖 file+BSS）；变红改动=mem_end 用 file_end；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=host；现有测试=test_load_segments_into_buffer_fitting_load_counts_all（count==1）；变红改动=循环漏计数；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=host；现有测试=test_load_segments_into_buffer_fitting_load_counts_all（buf[0]==0xAB）；变红改动=不拷贝文件字节；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=host；现有测试=test_load_segments_into_buffer_fitting_load_counts_all（buf[0x7ff]==0xAB）；变红改动=filesz 少拷；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=test_load_segments_into_buffer_fitting_load_counts_all（buf[0x800]==0：BSS 清零）；变红改动=删 BSS 清零；已执行=M7 exit 101；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=host；现有测试=test_load_segments_into_buffer_fitting_load_counts_all（buf[0xBFF]==0）；变红改动=同 R-076；已执行=M7 exit 101（同实验组）；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=test_load_segments_into_buffer_fitting_load_counts_all（buf[0xC00]==0xC3 哨兵）；变红改动=memsz 多清零一字节；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=test_buffer_and_phys_loaders_share_segment_spans（expect 覆盖整段）；变红改动=mem_end 用 file_end；已执行=未执行（本轮静态核对）；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=test_buffer_and_phys_loaders_share_segment_spans（count==1）；变红改动=循环漏计数；已执行=未执行（本轮静态核对）；verdict=OK
- CE-01: PASS — evidence: 表：failures: []；warnings: CE-02/CE-05/CE-06/CE-08；freeze_failures: []
- 变异: M1–M7 @ os/boot-shim/src/loader.rs（audit 副本）：M1 read_required 的 None 臂→空 FileBytes（R-001/R-042）；M2 重叠检查→Ok（R-002）；M3 checked_add→wrapping_add（R-019–R-023）；M4 layout gate 移到 phys 拷贝之后（R-009/R-010/R-012/R-033–R-036）；M5 needed_end→file_end（R-005/R-055/R-056）；M6 去掉模块 ELF 修剪（无对应 R 行，额外核对）；M7 去掉 BSS 清零（R-076/R-077）；七条全部 exit 101，恢复后 boot-shim 146 通过
- 回归门: boot-shim 146+6 通过（host，exit 0）；minix-boot 266 通过；minix-kernel --features mock 874 通过/8 ignored；kernel-image 17 通过；minix-types 341 通过、1 条环境性失败（test_c_bridge_fs_stat_offsets_match_rust_layout 读仓库根 tools/atf-c-compat/posix-stubs.c，audit 副本只含 os/，测试注释自述这是证据配方问题、不是代码债）
- 读回执: 必读 20 项全部读完（design 52、fact 93、body-ch12 228、main.c 522、pre_init.c 243、loader 1714、bootface 557、misc 5116、boot_params 407、boot_storage 689、handoff 915、kernel_info 1540、memmap_source 4274、kinfo 63；L0/code-review/code-excellence/brief 全读）

SUBAGENT WORK END
