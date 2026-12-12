<!-- wf5 {"body_sha": "b9a14d065cb8e6b66f87128f40fa75c7f8f3775d8731ab6e1d7432a27c3c61c0", "commit": "7525e2d7047f4e5f4b9e017fb19b5fafc8a6cf20", "dispatch": "ses_wf501bootcode95testa8576b26d05e8", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r95-ce2cde8d/inputs/body-ch12-ffb20015.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r95-ce2cde8d/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r95", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "ffb2001595ae187ca42afe35be4ef8b3af6038989db57bf5134cdb2295a31f3c", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

变异: loader.rs:537 [load_kernel_with_loader_gated](os/boot-shim/src/loader.rs) — 本轮在 audit 副本执行 11 条变异（validate 失败转 panic、聚合改取最后一段、layout_gate 移到拷贝后、删槽位宽度断言、缺模块回退空 Vec、关掉重叠闸、read_required 的 None 臂返回空借用、NoLoadSegments 改 InvalidSegment、模块循环 take(1)、删物理加载 BSS 清零、逐段循环截成 [..1]），对应测试均判红（exit 101）；恢复副本后基线 46 passed / exit 0。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — fact:fact#F1, fact:fact#F5, body-ch12:§1.1
- §Ch1. 核心抽象 RESOLVED — F-ba85bff3f78c — "`kern_virt_base`/`kern_phys_base`/`kern_size` 三个标量"
- §Ch2. 四条不变量 OK — fact:fact#F2, body-ch12:§2.0, body-ch12:§2.1
- §Ch3. 决策清单 RESOLVED — F-2a60fd3cf1cc — "越界与低于 `buf_base` 的段各有夹具"
- §Ch4. 衔接声明 OK — fact:fact#F3, fact:fact#F4, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：代码集 9 个 os/**/*.rs；failures=[]，freeze_failures=[]
- CE-02: PASS — evidence: 表：warnings=[CE-02]，failures=[]
- CE-03: PASS — evidence: 表：failures=[]，freeze_failures=[]
- CE-04: PASS — evidence: 表：failures=[]，freeze_failures=[]
- CE-05: PASS — evidence: 表：warnings=[CE-05]，failures=[]
- CE-06: PASS — evidence: 表：warnings=[CE-06]，failures=[]
- CE-07: PASS — evidence: 表：failures=[]，freeze_failures=[]
- CE-08: PASS — evidence: 表：CE-08=REPORT；failures=[]；本角色复跑 loader 46 / minix-boot 268 / kernel misc 73 passed，均 exit 0
- 基线: boot-shim loader::tests 46 passed / exit 0；minix-boot 268 passed / exit 0；minix-kernel --features mock misc::tests 73 passed / exit 0；audit 副本最终 diff 为零。
- qemu: 本轮未执行 qemu 真机门；运行目录无 test-scope/qemu-scope 裁决文件；R 清单全部为宿主可达行，真机面（run_self_boot 的 halt/内容条件臂）由设计 §Ch4 的 fail-closed 分支与代码审阅兜底。
- 变异: loader.rs:537 load_kernel_with_loader_gated — 11 条变异均判红（exit 101）；恢复后基线 46 passed / exit 0。
- 回读: 01-design.v4 §Ch1/§Ch3 与 loader.rs 新增的两条 gated 负例及两段聚合夹具逐条对照，未发现新的完备性缺口。
- 覆盖表: 条目=R-001；后果=A；可达=host；现有测试=test_read_required_panics_on_missing_kernel（空 MockLoader，catch_unwind 断言 is_err）；变红改动=read_required 的 None 臂返回空 FileBytes::Borrowed(&[])；已执行=exit 101（mut7）；verdict=OK
- 覆盖表: 条目=R-002；后果=A；可达=host；现有测试=gated_loader_rejects_overlapping_segments_before_the_gate（断言 Err(InvalidSegment) 且 gate 未运行）+ test_load_segments_into_phys_memory_rejects_overlapping_elf；变红改动=validate 的 first_overlapping_pair 闸改为恒 false；已执行=exit 101（mut6）；verdict=OK
- 覆盖表: 条目=R-003；后果=A；可达=host；现有测试=source_destination_overlap_is_rejected_by_validate（catch_unwind 断言 Err）+ test_first_source_destination_overlap_detects_cross_segment / ignores_zero_length；变红改动=删去 validate 内 source/destination overlap 的 panic；已执行=基线 exit 0（本轮未单独变异）；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_image_without_load_segments（断言 Err(NoLoadSegments)）；变红改动=NoLoadSegments 改返回 InvalidSegment；已执行=exit 101（mut8）；verdict=OK
- 覆盖表: 条目=R-005；后果=C；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing（精确断言 Err(TargetBufferTooSmall{needed_end,buf_len}) 且缓冲零写入）；变红改动=把 sanity-check 两段循环并成边写边验；已执行=基线 exit 0；verdict=OK（该 loader 仅 #[cfg(test)] 编译，生产不达此路径）
- 覆盖表: 条目=R-006；后果=不适用；可达=host；现有测试=—；变红改动=—；已执行=—；verdict=不适用(unsafe 前提归 code-correctness 轴，本角色不判)
- 覆盖表: 条目=R-007；后果=A；可达=host+qemu；现有测试=test_buffer_and_phys_loaders_share_segment_spans（两路径逐字节相等 + BSS 末尾为 0）+ gated_loader_aggregates_and_loads_multiple_segments；变红改动=删去物理加载的 BSS 清零；已执行=exit 101（mut10）；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=同 R-007（unsafe 块内的 copy/BSS 由两夹具逐字节断言）；变红改动=unsafe 块内只拷贝不清 BSS；已执行=exit 101（mut10）；verdict=OK
- 覆盖表: 条目=R-009；后果=不适用；可达=host；现有测试=—；变红改动=—；已执行=—；verdict=不适用(Safety 文档，归 code-correctness 轴)
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（gate 内读回 0xA5）+ gated_loader_propagates_err_without_running_the_gate + gated_loader_rejects_overlapping_segments_before_the_gate；变红改动=layout_gate 移到 load_segments_into_phys_memory 之后；已执行=exit 101（mut3）；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma（catch_unwind 断言 panic 文案含 "ELF entry does not equal the first PT_LOAD VMA" 且 gate 未运行）；变红改动=删除该 assert（测试注释已记：mutant 以宿主崩溃而非红断言可观察）；已执行=基线 exit 0（未单独变异）；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=gated_loader_aggregates_and_loads_multiple_segments（两段文件字节 + BSS 断言）+ test_buffer_and_phys_loaders_share_segment_spans；变红改动=逐段循环改 segments[..1] 或聚合改取最后一段；已执行=exit 101（mut2/mut10/mut11）；verdict=OK
- 覆盖表: 条目=R-013；后果=不适用；可达=host；现有测试=—；变红改动=—；已执行=—；verdict=不适用(Safety 文档，归 code-correctness 轴)
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=test_load_boot_modules_loads_all_in_contract_order（12 名/顺序/字节/零尾）+ test_load_boot_modules_into_trims_elf_to_file_end + test_load_boot_modules_panics_on_missing；变红改动=out.iter_mut().zip(MODULE_NAMES.iter()) 后加 take(1)；已执行=exit 101（mut9）；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=load_boot_modules_rejects_a_short_slot_array（#[should_panic(expected="module slot array")]）；变红改动=删除槽位宽度断言；已执行=exit 101（mut4）；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=load_boot_modules_panics_when_allocation_fails（#[should_panic(expected="out of memory loading boot module")]）；变红改动=alloc_pages 失败改 unwrap_or(0)；已执行=基线 exit 0（未单独变异；测试注释已记 mutant 以宿主崩溃可观察）；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=test_load_boot_modules_panics_on_missing（catch_unwind 断言 is_err）；变红改动=缺模块回退 FileBytes::Owned(Vec::new())；已执行=exit 101（mut5）；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=test_load_boot_modules_loads_all_in_contract_order（从 start 读回模块字节，并断言 4096-100 尾部为零）；变红改动=copy_from_nonoverlapping 长度改 0；已执行=基线 exit 0（未单独变异）；verdict=OK
- 覆盖表: 条目=R-019；后果=C；可达=host；现有测试=segment_spans_rejects_a_wrapping_span（断言 Err(InvalidSegment)）；变红改动=删去 mem_end 的 checked_add；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-020；后果=C；可达=host；现有测试=segment_spans_rejects_a_wrapping_span 的 InvalidSegment 臂；变红改动=溢出改返回 InvalidSegment 以外错误；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-021；后果=D；可达=host；现有测试=—（测试文档，说明唯一 overflow 端点）；变红改动=—；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-022；后果=C；可达=host；现有测试=load_segments_reject_both_wrapping_arms（filesz!=0 与纯 BSS 两形态均断言 Err）；变红改动=去掉循环第二个形态；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-023；后果=C；可达=host；现有测试=load_segments_reject_both_wrapping_arms 的 Err(InvalidSegment) 断言；变红改动=错误变体改成 NoLoadSegments；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-024；后果=C；可达=host；现有测试=test_build_module_path_joins_with_slash（/EFI/minix/modules/vm）；变红改动=分隔符改反斜杠；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-025；后果=C；可达=host；现有测试=test_build_module_path_joins_with_slash（memory 字面量）；变红改动=MODULES_DIR 改前缀；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-026；后果=D；可达=host；现有测试=—（说明宿主不能做 phys copy）；变红改动=—；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-027；后果=C；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf（经 MockLoader 读字节再算布局）；变红改动=改为直接读文件头字节；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-028；后果=C；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf（kern_phys_base==0x200000）；变红改动=改为 paddr+memsz；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-029；后果=C；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf（kern_virt_base==0xFFFFFFFF80000000）；变红改动=改为 paddr；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-030；后果=C；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf（kern_size==0x800）；变红改动=改为 filesz；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-031；后果=C；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf（entry_point==0xFFFFFFFF80001000）；变红改动=改为 kern_virt_base；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-032；后果=D；可达=host；现有测试=build_elf_at_phys 的 pa%4096 断言（夹具自检）；变红改动=—；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-033；后果=D；可达=host；现有测试=build_elf_with_high_vma_at_phys 的 pa%4096 断言（夹具自检）；变红改动=—；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-034；后果=C；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（经 gated 入口）；变红改动=gated 入口改直调 compute+copy；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-035；后果=C；可达=host；现有测试=gate 内断言 backing[0]==0xA5；变红改动=gate 移到 copy 后；已执行=exit 101（mut3 覆盖）；verdict=OK
- 覆盖表: 条目=R-036；后果=C；可达=host；现有测试=result.is_ok() 断言；变红改动=让 gate 返回 Err；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-037；后果=C；可达=host；现有测试=gate_ran 断言；变红改动=不调用 gate；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-038；后果=C；可达=host；现有测试=backing[0]==0x00（段文件字节已落地）；变红改动=跳过段拷贝；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-039；后果=C；可达=host；现有测试=gated_loader_uses_vma_not_phys_base_for_the_entry_check（经 gated 入口）；变红改动=—；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-040；后果=C；可达=host；现有测试=high-VMA 夹具 .expect("high-VMA fixture must load") 断言成功；变红改动=入口改用 phys_base 校验；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-041；后果=C；可达=host；现有测试=layout.entry_point==layout.kern_virt_base 且 phys!=virt；变红改动=入口断言改用 kern_phys_base；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-042；后果=D；可达=host；现有测试=—（测试注释说明 mutant 以崩溃可观察）；变红改动=—；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-043；后果=C；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma 的 catch_unwind 调用；变红改动=—；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-044；后果=C；可达=host；现有测试=panic 文案包含 "ELF entry does not equal the first PT_LOAD VMA"；变红改动=删 assert；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-045；后果=C；可达=host；现有测试=!gate_ran（断言在 gate 前停机）；变红改动=gate 提前调用；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-046；后果=C；可达=host；现有测试=test_read_required_panics_on_missing_kernel 的 result.is_err()；变红改动=read_required 不 panic（mut7 覆盖）；已执行=exit 101（mut7 覆盖）；verdict=OK
- 覆盖表: 条目=R-047；后果=C；可达=host；现有测试=test_compute_kernel_layout_rejects_image_without_load_segments；变红改动=PT_NULL 断言改 PT_LOAD；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-048；后果=C；可达=host；现有测试=Err(NoLoadSegments) 匹配；变红改动=错误变体改 InvalidSegment（mut8 覆盖）；已执行=exit 101（mut8 覆盖）；verdict=OK
- 覆盖表: 条目=R-049；后果=C；可达=host；现有测试=test_compute_kernel_layout_rejects_filesz_greater_than_memsz；变红改动=改回合法 filesz/memsz；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-050；后果=C；可达=host；现有测试=Err(FileszExceedsMemsz) 匹配；变红改动=去掉 iterator 的 filesz>memsz 闸；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-051；后果=C；可达=host；现有测试=test_compute_kernel_layout_rejects_paddr_memsz_overflow；变红改动=paddr 改回普通值；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-052；后果=C；可达=host；现有测试=Err(InvalidSegment) 匹配；变红改动=去掉 checked_add；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-053；后果=C；可达=host；现有测试=test_compute_kernel_layout_rejects_truncated_mid_segment；变红改动=第二个 phdr 改回完整；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-054；后果=C；可达=host；现有测试=Err(SegmentOutOfBounds) 匹配；变红改动=iterator 静默跳过截断段；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-055；后果=C；可达=host；现有测试=test_validate_rejects_truncated_mid_segment_before_load；变红改动=让 validate 返回 Ok 后继续拷贝；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-056；后果=C；可达=host；现有测试=matches!(result, Err(SegmentOutOfBounds))；变红改动=validate 吞错；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-057；后果=C；可达=host；现有测试=test_load_segments_into_buffer_propagates_truncated_mid_segment；变红改动=buffer loader 把错折成 0 段；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-058；后果=C；可达=host；现有测试=Err(SegmentOutOfBounds) 匹配；变红改动=返回 Ok(0)；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-059；后果=C；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing（精确 needed_end=0x2000/buf_len=0x1000）；变红改动=needed_end 改 memsz 而非 span 末；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-060；后果=C；可达=host；现有测试=Err(TargetBufferTooSmall{..}) 全字段断言；变红改动=改 needed_end 计算；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-061；后果=C；可达=host；现有测试=buf==before（失败时零写入）；变红改动=改为边写边验；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-062；后果=C；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base 的 expect；变红改动=低于 base 改 relocate 到 0；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-063；后果=C；可达=host；现有测试=count==1；变红改动=仍统计被跳过的段；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-064；后果=C；可达=host；现有测试=buf[0]==0xAB（in-range 段文件字节落在 offset 0）；变红改动=—；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-065；后果=C；可达=host；现有测试=buf[0x7FF]==0xAB（filesz 末尾）；变红改动=只拷首字节；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-066；后果=C；可达=host；现有测试=buf[0x800]==0xC3（段尾未被触碰）；变红改动=BSS 越界清到 0x800；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-067；后果=C；可达=host；现有测试=gated_loader_propagates_err_without_running_the_gate（截断 ELF 经 gated 入口）；变红改动=截断段在 gated 入口被静默跳过；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-068；后果=C；可达=host；现有测试=matches!(result, Err(SegmentOutOfBounds))；变红改动=错误变体改 InvalidSegment；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-069；后果=C；可达=host；现有测试=Err(SegmentOutOfBounds) 臂；变红改动=吞错返回 Ok；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-070；后果=C；可达=host；现有测试=!gate_ran（layout 错误后 gate 不跑）；变红改动=gate 移到 compute 前；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-071；后果=C；可达=host；现有测试=gated_loader_rejects_overlapping_segments_before_the_gate（重叠 ELF 经 gated 入口）；变红改动=关掉重叠闸（mut6 覆盖）；已执行=exit 101（mut6 覆盖）；verdict=OK
- 覆盖表: 条目=R-072；后果=C；可达=host；现有测试=matches!(result, Err(InvalidSegment))；变红改动=重叠改返回 Ok；已执行=exit 101（mut6 覆盖）；verdict=OK
- 覆盖表: 条目=R-073；后果=C；可达=host；现有测试=!gate_ran（重叠错误后 gate 不跑）；变红改动=gate 提前到 validate 前；已执行=exit 101（mut6 覆盖）；verdict=OK
- 覆盖表: 条目=R-074；后果=C；可达=host；现有测试=gated_loader_aggregates_and_loads_multiple_segments（两段经 gated 入口）；变红改动=聚合改取最后一段（mut2 覆盖）或逐段循环截成 [..1]（mut11 覆盖）；已执行=exit 101（mut2/mut11 覆盖）；verdict=OK
- 覆盖表: 条目=R-075；后果=C；可达=host；现有测试=.expect("two discontiguous segments must load")；变红改动=第二段改截断；已执行=基线 exit 0；verdict=OK
- 覆盖表: 条目=R-076；后果=C；可达=host；现有测试=kern_phys_base==base（跨段最小）；变红改动=取最后一段基址（mut2 覆盖）；已执行=exit 101（mut2 覆盖）；verdict=OK
- 覆盖表: 条目=R-077；后果=C；可达=host；现有测试=kern_virt_base==base（跨段最小）；变红改动=取最后一段 VMA（mut2 覆盖）；已执行=exit 101（mut2 覆盖）；verdict=OK
- 覆盖表: 条目=R-078；后果=C；可达=host；现有测试=kern_size==0x2000（跨段 min→max）；变红改动=只取末段 memsz（mut2 覆盖）；已执行=exit 101（mut2 覆盖）；verdict=OK
- 覆盖表: 条目=R-079；后果=C；可达=host；现有测试=backing[0..0x800]==[0xAB;0x800]（第一段文件字节）；变红改动=逐段循环截成 [..1]（mut11 覆盖）；已执行=exit 101（mut11 覆盖）；verdict=OK
- 覆盖表: 条目=R-080；后果=C；可达=host；现有测试=backing[0x1000..0x1800]==[0xCD;0x800]（第二段文件字节）+ BSS 全零；变红改动=逐段循环截成 [..1]（mut11 覆盖）；已执行=exit 101（mut11 覆盖）；verdict=OK

SUBAGENT WORK END
