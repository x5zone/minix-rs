<!-- wf5 {"body_sha": "1d91f9f2b17255f5fb93ea43945dd037f61435e25a7e3402dd4b03b6794a465a", "commit": "c480dd3aaaf5e0a062b882385f7ce648897305bb", "dispatch": "ses_wf501bootcode87testa0209d022c5e4", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r87-a42a82b6/inputs/body-ch12-0839851b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r87-a42a82b6/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r87", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）
变异: os/boot-shim/src/loader.rs:segment_spans/load_kernel_with_loader_gated/load_boot_modules_into 的 18 条变异（checked_add→wrapping_add、gate 后移到物理拷贝之后、BSS 填充改值、模块长度减一、错误变体/文案替换等）全部转红，exit=101。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、fact:fact#F5、body-ch12:§1.2：D-I1 的固定宽度布局守卫与 plain round-trip、D-I2 的覆盖审计、D-I3 的二次 fill 拒绝、D-I4 的校验时序都有具名测试，P-7 的 32 B 载荷由 [KinfoStruct](os/libs/minix-types/src/types/kinfo.rs) 布局测试与 [kinfo_payload](os/kernel/src/misc.rs) 字段映射测试钉住。
- §Ch1. 核心抽象 OK — 对照 §01-design.v4、fact:pre、body-ch12:§1.1、body-ch12:§1.2：三件接收对象各有证据——[KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 的校验分支覆盖完整、[BootReport](os/libs/minix-boot/src/boot_storage.rs) 只暴露已提交前缀、[BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs) 的 arena 偏移与元素宽度在编译期断言并有字面量测试。
- §Ch2. 四条不变量 OK — 对照 §01-design.v4、fact:fact#F1、body-ch12:§2.0：D-I1–D-I4 每条都有正向与负向测试（布局守卫+round-trip、来源覆盖审计、二次 fill panic、严格/宽松两级校验），本轮 18 条变异全部转红，未发现恒真断言或只测 mock 的断言。
- §Ch3. 决策清单 OK — 对照 §01-design.v4、fact:fact#F5、body-ch12:§2.2：P-1–P-8 的落点符号在代码集中均可解析；P-2 的 [RamAuthority](os/libs/minix-boot/src/memmap_source.rs) 单向映射与 P-6-B 的 [AddressDomain](os/libs/minix-boot/src/memmap_source.rs) tag 保留各有具名测试。
- §Ch4. 衔接声明 OK — 对照 §01-design.v4、body-ch12:§1.3：[run_self_boot](os/kernel-image/src/bootface_common.rs) 的三条可合成负例在 os/qemu-tests/test-kernel-image-riscv64-bootface.sh 有对应 grep 断言（表 magic bad、no BootFileTable、module placement failed），DTB magic 谓词有宿主测试 [dtb_magic_is_pinned](os/kernel-image/src/gates.rs)。

## Probes
- CE-01: PASS — evidence: 表：CE 机械层 failures=[]，代码集 9 个 os/**/*.rs 文件（warnings: CE-02、CE-05、CE-06、CE-08，非 FAIL）。
- 基线: boot-shim --features test-all 157 passed；minix-boot 266 passed；minix-kernel --features mock 874 passed / 8 ignored（忽略项均不在本单元代码集）；minix-types 在 audit 副本里 341 passed / 1 failed（types::stat::tests::test_c_bridge_fs_stat_offsets_match_rust_layout 读不到仓库根 tools/atf-c-compat/posix-stubs.c；该测试自述 NotFound=取证配方错误、不是布局漂移，故此副本缺 tools/ 属环境限制，不记 finding）。
- 范围核对: 9 个代码集文件与 audit 副本逐字节一致；qemu-scope 裁决列出的脚本中，与本单元代码集相关的 test-kernel-image-riscv64-bootface.sh 的三条负例已核对存在。
- 未读懂处: 无。
- 可删句: 无。
- 覆盖表: 条目=R-001；后果=A；可达=host；现有测试=loader::tests::test_read_required_panics_on_missing_kernel（catch_unwind 断言 Err）；变红改动=None 臂改为 FileBytes::Borrowed(&[])；已执行=101；verdict=OK
- 覆盖表: 条目=R-002；后果=A；可达=host；现有测试=loader::tests::test_load_segments_into_phys_memory_rejects_overlapping_elf（matches! Err(InvalidSegment)）；变红改动=validate 的重叠分支删成空 if；已执行=101；verdict=OK
- 覆盖表: 条目=R-003；后果=A；可达=host；现有测试=loader::tests::source_destination_overlap_stops_before_any_segment_write（catch_unwind 断言 panic）；变红改动=重叠 panic 改为 let _=(src_idx,dst_idx)；已执行=101；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=loader::tests::test_compute_kernel_layout_rejects_image_without_load_segments（matches! Err(NoLoadSegments)）；变红改动=NoLoadSegments 改为 InvalidSegment；已执行=101；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=loader::tests::test_load_segments_into_buffer_too_small_writes_nothing（assert_eq 精确 Err）；变红改动=TargetBufferTooSmall 的 needed_end 减 1；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=loader::tests::test_buffer_and_phys_loaders_share_segment_spans（宿主实际执行 unsafe 物理拷贝到缓冲区）；变红改动=dest 指针偏移一页；已执行=未执行（本轮语料外；unsafe 前提正确性归 code-correctness）；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=loader::tests::test_buffer_and_phys_loaders_share_segment_spans（调用 unsafe 物理加载入口）；变红改动=签名改为安全函数并跳过调用者检查；已执行=未执行（本轮语料外；unsafe 前提正确性归 code-correctness）；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=loader::tests::test_buffer_and_phys_loaders_share_segment_spans（拷贝与 BSS 清零都被逐字节比较）；变红改动=copy_from_nonoverlapping 长度减一；已执行=未执行（本轮语料外；unsafe 前提正确性归 code-correctness）；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=loader::tests::gated_loader_runs_gate_before_any_segment_write、gated_loader_rejects_entry_not_equal_to_first_load_vma（两测试都走 gated 入口）；变红改动=gate 参数类型改错并忽略；已执行=未执行（本轮语料外；unsafe 前提正确性归 code-correctness）；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=loader::tests::gated_loader_runs_gate_before_any_segment_write（gate 内读目标字节证明顺序）；变红改动=gate 移到拷贝之后；已执行=未执行（本轮语料外；unsafe 前提正确性归 code-correctness）；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=loader::tests::gated_loader_rejects_entry_not_equal_to_first_load_vma（消息含断言原文）；变红改动=断言消息改为 "boot-shim: bad entry"；已执行=101；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=loader::tests::gated_loader_runs_gate_before_any_segment_write（拷贝结果写进目标页并被断言）；变红改动=跳过 validate 直接 load；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=loader::tests::borrowed_file_bytes_reach_both_load_paths、test_load_boot_modules_loads_all_in_contract_order（槽位与字节逐项核对）；变红改动=out 槽位写错位；已执行=未执行（本轮语料外；unsafe 前提正确性归 code-correctness）；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=loader::tests::test_load_boot_modules_loads_all_in_contract_order（12 个模块按契约序落槽）；变红改动=循环上限减一；已执行=未执行（本轮语料外；unsafe 前提正确性归 code-correctness）；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=loader::tests::load_boot_modules_rejects_a_short_slot_array（should_panic 期望 "module slot array"）；变红改动=out.len() >= MODULE_NAMES.len() 改为 >= 1；已执行=101；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=loader::tests::test_load_boot_modules_panics_on_missing（catch_unwind 断言 Err）；变红改动=缺失模块的 panic 改为 unwrap_or(FileBytes::Borrowed(&[]))；已执行=101；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=loader::tests::load_boot_modules_panics_when_allocation_fails（should_panic 期望 "out of memory loading boot module"）；变红改动=OOM panic 文案替换；已执行=101；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=loader::tests::test_load_boot_modules_loads_all_in_contract_order（start 处逐字节核对且页尾全零）；变红改动=copy 长度减一；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=loader::tests::segment_spans_rejects_a_wrapping_span（matches! Err(InvalidSegment)）；变红改动=断言期望改为 Ok(()）；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=loader::tests::segment_spans_rejects_a_wrapping_span（同一断言）；变红改动=checked_add 改 wrapping_add（本轮在相邻 R-022 测试上执行并转红）；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=loader::tests::segment_spans_rejects_a_wrapping_span、load_segments_reject_both_wrapping_arms（注释声称两臂可观察，测试逐臂循环）；变红改动=同 R-022；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=loader::tests::load_segments_reject_both_wrapping_arms（两个 filesz/memsz 形状都 matches! Err）；变红改动=mem_end 的 checked_add 改为 wrapping_add；已执行=101；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=loader::tests::load_segments_reject_both_wrapping_arms（同两个形状）；变红改动=错误变体改为 NoLoadSegments；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=loader::tests::test_build_module_path_joins_with_slash（两个字面量路径）；变红改动=path.push('/') 改为反斜杠；已执行=101；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=loader::tests::test_build_module_path_joins_with_slash（"memory" 一行）；变红改动=MODULES_DIR 尾部去斜杠；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=loader::tests::test_compute_kernel_layout_from_mock_elf（四个布局字段逐个 assert_eq）；变红改动=kern_size 改为 0；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=loader::tests::test_compute_kernel_layout_from_mock_elf（读 loader 的 ELF 后取 layout）；变红改动=unwrap 改为默认 layout；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=loader::tests::test_compute_kernel_layout_from_mock_elf（kern_phys_base==0x200000）；变红改动=期望常量改为 0x100000；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=loader::tests::test_compute_kernel_layout_from_mock_elf（kern_virt_base==0xFFFFFFFF80000000）；变红改动=期望常量改为 0；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=loader::tests::test_compute_kernel_layout_from_mock_elf（kern_size==0x800）；变红改动=kern_end_phys.max 改为 min；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=loader::tests::test_compute_kernel_layout_from_mock_elf（entry_point==0xFFFFFFFF80001000）；变红改动=e_entry 读成 0；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=build_elf_at_phys 的夹具前置断言（gated 测试使用）；变红改动=去掉对齐断言并给错位目标；已执行=未执行（本轮语料外）；verdict=OK（夹具前置，不是被测行为）
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=loader::tests::gated_loader_runs_gate_before_any_segment_write（gate 闭包被调用）；变红改动=不调用 gate 直接 load；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=loader::tests::gated_loader_runs_gate_before_any_segment_write（gate 内 backing[0]==0xA5）；变红改动=gate 内断言改为恒真；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=loader::tests::gated_loader_runs_gate_before_any_segment_write（result.is_ok 带 err 输出）；变红改动=忽略 result 继续；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=loader::tests::gated_loader_runs_gate_before_any_segment_write（gate_ran 必须为 true）；变红改动=gate 内不置位 gate_ran；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-037；后果=A；可达=host；现有测试=loader::tests::gated_loader_runs_gate_before_any_segment_write（拷贝后 backing[0]==0x00）；变红改动=layout_gate 移到物理拷贝之后；已执行=101；verdict=OK
- 覆盖表: 条目=R-038；后果=A；可达=host；现有测试=loader::tests::gated_loader_rejects_entry_not_equal_to_first_load_vma（注释说明删除检查会崩宿主而非断言红）；变红改动=去掉 entry 断言；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-039；后果=A；可达=host；现有测试=loader::tests::gated_loader_rejects_entry_not_equal_to_first_load_vma（catch_unwind 包住 unsafe 调用）；变红改动=直接调用不捕获；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-040；后果=A；可达=host；现有测试=loader::tests::gated_loader_rejects_entry_not_equal_to_first_load_vma（消息含 "ELF entry does not equal the first PT_LOAD VMA"）；变红改动=接受任意 panic 消息；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-041；后果=A；可达=host；现有测试=loader::tests::gated_loader_rejects_entry_not_equal_to_first_load_vma（!gate_ran）；变红改动=删掉该断言；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-042；后果=A；可达=host；现有测试=loader::tests::test_read_required_panics_on_missing_kernel（result.is_err）；变红改动=先返回 Ok 再 panic；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-043；后果=A；可达=host；现有测试=loader::tests::test_compute_kernel_layout_rejects_image_without_load_segments（matches! Err(NoLoadSegments)）；变红改动=空镜像返回默认 layout；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-044；后果=A；可达=host；现有测试=loader::tests::test_compute_kernel_layout_rejects_image_without_load_segments（同一断言）；变红改动=错误变体改为 InvalidSegment；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-045；后果=A；可达=host；现有测试=loader::tests::test_compute_kernel_layout_rejects_filesz_greater_than_memsz（matches! Err(FileszExceedsMemsz)）；变红改动=期望变体改为 InvalidSegment；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-046；后果=A；可达=host；现有测试=loader::tests::test_compute_kernel_layout_rejects_filesz_greater_than_memsz（同一断言）；变红改动=迭代器跳过该检查；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-047；后果=A；可达=host；现有测试=loader::tests::test_compute_kernel_layout_rejects_paddr_memsz_overflow（matches! Err(InvalidSegment)）；变红改动=checked_add 改 wrapping_add；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=host；现有测试=loader::tests::test_compute_kernel_layout_rejects_paddr_memsz_overflow（同一断言）；变红改动=错误变体改为 NoLoadSegments；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-049；后果=A；可达=host；现有测试=loader::tests::test_compute_kernel_layout_rejects_truncated_mid_segment（matches! Err(SegmentOutOfBounds)）；变红改动=静默跳过坏段；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=host；现有测试=loader::tests::test_compute_kernel_layout_rejects_truncated_mid_segment（同一断言）；变红改动=错误变体改为 InvalidSegment；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=host；现有测试=loader::tests::test_validate_rejects_truncated_mid_segment_before_load（matches! Err(SegmentOutOfBounds)）；变红改动=validate 吞掉错误；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=host；现有测试=loader::tests::test_validate_rejects_truncated_mid_segment_before_load（同一断言）；变红改动=错误变体改为 InvalidSegment；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-053；后果=A；可达=host；现有测试=loader::tests::test_load_segments_into_buffer_propagates_truncated_mid_segment（matches! Err(SegmentOutOfBounds)）；变红改动=错误折算成 0 段；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-054；后果=A；可达=host；现有测试=loader::tests::test_load_segments_into_buffer_propagates_truncated_mid_segment（同一断言）；变红改动=错误变体改为 InvalidSegment；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=host；现有测试=loader::tests::test_load_segments_into_buffer_too_small_writes_nothing（assert_eq 精确 Err 且 whole-buffer 未变）；变红改动=容量检查改为先写后查；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=host；现有测试=loader::tests::test_load_segments_into_buffer_too_small_writes_nothing（needed_end:0x2000/buf_len:0x1000）；变红改动=needed_end 改为 mem_end+0x1000；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=host；现有测试=loader::tests::test_load_segments_into_buffer_too_small_writes_nothing（buf 与 before 全等）；变红改动=needed_end 改为 mem_end+0x1000；已执行=101；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=host；现有测试=loader::tests::test_load_segments_into_buffer_skips_segments_below_the_base（expect 成功而非报错）；变红改动=低于基址的 continue 改为 unwrap_or(0) 重定位；已执行=101；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=host；现有测试=loader::tests::test_load_segments_into_buffer_skips_segments_below_the_base（count==1）；变红改动=count 不递增；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=host；现有测试=loader::tests::test_load_segments_into_buffer_skips_segments_below_the_base（buf[0]==0xAB）；变红改动=拷贝源偏移一字节；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=host；现有测试=loader::tests::test_load_segments_into_buffer_skips_segments_below_the_base（buf[0x7FF]==0xAB）；变红改动=文件长度减一；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=host；现有测试=loader::tests::test_load_segments_into_buffer_skips_segments_below_the_base（buf[0x800]==0xC3）；变红改动=BSS 清零越过 memsz；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-063；后果=A；可达=host；现有测试=loader::tests::borrowed_file_bytes_reach_both_load_paths（Borrowed 臂在 kernel 与 modules 两个入口都走通）；变红改动=FileBytes::as_slice 的 Borrowed 臂返回 &[]；已执行=101；verdict=OK
- 覆盖表: 条目=R-064；后果=A；可达=host；现有测试=loader::tests::borrowed_file_bytes_reach_both_load_paths（expect 解析成功）；变红改动=返回错误 layout；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=host；现有测试=loader::tests::borrowed_file_bytes_reach_both_load_paths（kern_size==0x800）；变红改动=期望常量改为 0；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=host；现有测试=loader::tests::borrowed_file_bytes_reach_both_load_paths（模块入口返回 n）；变红改动=模块循环提前返回 0；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=host；现有测试=loader::tests::borrowed_file_bytes_reach_both_load_paths（n==MODULE_NAMES.len()）；变红改动=返回值改为 n-1；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=host；现有测试=loader::tests::test_load_boot_modules_loads_all_in_contract_order（每个 m.len==payload.len()）；变红改动=BootModule.len 改为 data.len()-1；已执行=101；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=host；现有测试=loader::tests::test_load_kernel_with_loader_gated_kern_size_includes_bss（kern_size==0x800）；变红改动=kern_end_phys 取 paddr+filesz 而非 paddr+memsz；已执行=101；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=host；现有测试=loader::tests::test_load_kernel_with_loader_gated_kern_size_includes_bss（expect 成功）；变红改动=validate 拒绝 filesz<memsz；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=host；现有测试=loader::tests::test_load_kernel_with_loader_gated_kern_size_includes_bss（布局字段断言）；变红改动=期望常量改为 0x400；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=host；现有测试=loader::tests::test_load_segments_into_buffer_fitting_load_counts_all（expect 覆盖 file+BSS）；变红改动=容量检查改严一页；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=host；现有测试=loader::tests::test_load_segments_into_buffer_fitting_load_counts_all（count==1）；变红改动=count 不递增；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=host；现有测试=loader::tests::test_load_segments_into_buffer_fitting_load_counts_all（buf[0]==0xAB）；变红改动=拷贝源偏移一字节；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=host；现有测试=loader::tests::test_load_segments_into_buffer_fitting_load_counts_all（buf[0x7ff]==0xAB）；变红改动=文件长度减一；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=loader::tests::test_load_segments_into_buffer_fitting_load_counts_all（buf[0x800]==0）；变红改动=BSS 填充改为 0xCC；已执行=101；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=host；现有测试=loader::tests::test_load_segments_into_buffer_fitting_load_counts_all（buf[0xBFF]==0）；变红改动=BSS 填充长度减一；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=loader::tests::test_load_segments_into_buffer_fitting_load_counts_all（buf[0xC00]==0xC3）；变红改动=BSS 清零越过 memsz；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=loader::tests::test_buffer_and_phys_loaders_share_segment_spans（expect 整个段范围可容纳）；变红改动=容量检查改严一页；已执行=未执行（本轮语料外）；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=loader::tests::test_buffer_and_phys_loaders_share_segment_spans（count==1 且两条路径逐字节相等）；变红改动=count += 1 改为 += 2；已执行=101；verdict=OK

SUBAGENT WORK END
