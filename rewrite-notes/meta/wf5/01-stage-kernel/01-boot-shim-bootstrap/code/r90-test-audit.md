<!-- wf5 {"body_sha": "4f057f307f824973b9933838ccb26859bf50f16612bc13c94a28c6250a481400", "commit": "2af3c21311e04db9acd843d4bc30687926e22c7a", "dispatch": "ses_wf501bootcode90testa87806a264a1b", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r90-8191bc25/inputs/body-ch12-ffb20015.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r90-8191bc25/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r90", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "ffb2001595ae187ca42afe35be4ef8b3af6038989db57bf5134cdb2295a31f3c", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

- [P3] §Ch4. 衔接声明 — 虚构（覆盖声称）：设计写「`run_self_boot` 的 DTB 对齐/header 越界/blob 越界/bump 耗尽四个臂由 QEMU 固定 DTB 放置稳定覆盖」，但 `os/qemu-tests` 全目录 grep 不到 "DTB pointer not 8-byte aligned"、"DTB header escapes DRAM bound"、"DTB blob escapes DRAM bound"、"bump pool exhausted" 任一字面量；固定合法 DTB 只走四个闸的放行侧，halt 侧零测试，r90 新增的 `!dtb_len_ok(fdt_total_u32)`（同属 "DTB blob escapes" halt）也没有负例 — 把该句收窄为「四个几何条件的放行侧由 QEMU 固定 DTB 放置稳定执行；halt 侧与三个内容条件臂一并由 fail-closed 分支与代码审阅兜底」，或补一条伪造 DTB totalsize 的 qemu 负例 — 依据: §Ch4. 衔接声明, §Ch1. 核心抽象
- [P3] §Ch1. 核心抽象 — 测试自身正确性（命名与内容不符）：`source_destination_overlap_stops_before_any_segment_write` 的文档注释称 "The proof is byte-for-byte"，但断言只有 `result.is_err()`，且测试末尾自认 `validate()` 是纯计算、宿主上不会发生写；它证明的是 validate 拒绝重叠布局，不是「写前停止」，后者由 `gated_loader_runs_gate_before_any_segment_write` 的 sentinel 断言承担 — 把该测试改名为 `source_destination_overlap_is_rejected_by_validate` 并删去 "byte-for-byte" 的声称（或在文档里把写序证据指向 gated 测试） — 依据: §Ch1. 核心抽象, §Ch4. 衔接声明

## Verdicts

- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量
- §Ch1. 核心抽象 RESOLVED — F-ea4df037a8df — "发送侧的 `entry_point` 只用于 ELF 校验，不属于交接载荷。"
- §Ch2. 四条不变量 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch3. 决策清单 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量
- §Ch4. 衔接声明 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象

## Probes

- CE-01: PASS — evidence: 表：代码集 9 个 os/**/*.rs 文件，failures 为空、freeze_failures 为空；CE-02/CE-05/CE-06/CE-08 为 REPORT 警告，非 FAIL
- 变异: R-011 loader.rs:548 把 `entry_point` 的比较对象从 `kern_virt_base.0` 换成 `kern_phys_base.0`，只有 `gated_loader_uses_vma_not_phys_base_for_the_entry_check` 变红（exit 101，157 passed），其余 157 条全绿——新增高 VMA 夹具确实是该断言的唯一判别器；本轮共执行 8 条 A/B 变异，全部 exit 101，审计副本已复原并与仓库 `os/boot-shim/src/loader.rs` 逐字节一致
- 回归: boot-shim --features test-all --lib 158 passed（exit 0）；minix-boot 266 passed；minix-kernel --features mock 874 passed / 8 ignored；minix-types 341 passed / 1 failed——失败项 `test_c_bridge_fs_stat_offsets_match_rust_layout` 在审批副本里读不到 `tools/atf-c-compat/posix-stubs.c`，该测试自身的注释说明这是证据配方错误（副本只含 os/），不是布局漂移，故不作 finding
- 回归门: 按 `01-test-scope.txt` 的 6 个包逐一实跑：minix-boot 266 passed、minix-kernel 874 passed / 8 ignored、boot-shim 158 passed、minix-arch + minix-vm + minix-plat 全部 test result ok；minix-types 341 passed / 1 failed（副本缺 `tools/atf-c-compat/posix-stubs.c`，见上一条，非布局漂移）；按 `01-qemu-scope.txt` 的 6 个 D01 脚本核对，`test-kernel-image-riscv64-bootface.sh` 已逐条读到 bad-sig/no BootFileTable/module placement failed 三条负例，其余 5 个脚本需交叉工具链与 QEMU，未在宿主执行
- 设计-测试对账: D-I1 的固定宽度与布局守卫由 `handoff_v1.rs` 的编译期 `size_of`/`offset_of` 断言 + `di1_wire_plain_fixed_width_round_trip_guard` 覆盖；D-I2 的覆盖审计由 `audit_source_coverage`/`_for` 的 20 余条正负例覆盖；D-I3 的 one-shot 提交由 `boot_storage.rs` 的四族 `fill_*` 二次调用 should_panic 与 committed-prefix 测试覆盖；D-I4 的宽松/严格两级由 `kernel_info.rs` 的 `validate_before_tables` / `validate_requiring_sources` 两组正负例覆盖；P-7 由 `test_kinfo_payload_field_mapping` + `test_kinfo_layout_frozen`（32 B，偏移 0/8/12/16/22）钉住；P-8 由 `boot_params.rs` 的生成键/重复键/容量/随机性质测试覆盖
- 结构判定: §Ch1 的「三个标量 + entry_point 仅用于 ELF 校验」与 loader 的 gated 入口检查一致；§Ch2 的 D-I1–D-I4 均有对应的代码落点与正负测试；§Ch3 的 P-1 容量（128/256）由 `arena_partition_arithmetic_matches_the_design` 与编译期 `WIRE_*` 断言钉住，P-6 的三条生产链由 `FileLoader`/`run_self_boot`/`BootReport` 的落点与 qemu 脚本对上；§Ch4 的 qemu 声称只剩上面那条 P3 的措辞范围问题
- 未读懂处: 无；必读集 20 个文件全部读完（prompt、brief、L0、code-review、code-excellence、设计、fact、body-ch12、main.c、pre_init.c、loader.rs、bootface_common.rs、misc.rs、boot_params.rs、boot_storage.rs、handoff_v1.rs、kernel_info.rs、memmap_source.rs、kinfo.rs；code-excellence 按 5/11 两次计入同一文件）
- 可删句: 无；`test_bss_region_is_zeroed_after_load` 与 `test_load_segments_into_buffer_fitting_load_counts_all` 的 BSS 断言尺寸/哨兵不同，属不同夹具而非重复
- 回读: `loader.rs` 的 `load_kernel_with_loader_gated` 在 `validate()` 前做 entry/VMA 交叉检查，`validate()` 在任何段写入前做重叠与源/目的重叠门；`load_boot_modules_into` 在拷贝前做槽位容量、缺失模块、分配失败三处 fail-fast，拷贝后按 ELF 运行期长度裁剪并清零页尾
- 覆盖表: 条目=R-001；后果=A；可达=host；现有测试=test_read_required_panics_on_missing_kernel（catch_unwind 断言 Err）；变红改动=None 臂改返回空 FileBytes；已执行=101（157 passed, 1 failed）；verdict=OK
- 覆盖表: 条目=R-002；后果=A；可达=host；现有测试=test_load_segments_into_phys_memory_rejects_overlapping_elf + first_overlapping_pair 五条子测试（matches! InvalidSegment）；变红改动=重叠门加 false &&；已执行=101（157 passed, 1 failed）；verdict=OK
- 覆盖表: 条目=R-003；后果=A；可达=host；现有测试=source_destination_overlap_stops_before_any_segment_write（catch_unwind 断言 Err）；变红改动=panic 改返回 Ok 会令 is_err 变红（本轮未抽变）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=test_compute_kernel_layout_rejects_image_without_load_segments（matches! NoLoadSegments）；变红改动=!found_load 门加 false &&；已执行=101（157 passed, 1 failed）；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing + test_buffer_and_phys_loaders_share_segment_spans（精确边界）；变红改动=mem_end > buf.len() 改 >=；已执行=101（157 passed, 1 failed）；verdict=OK
- 覆盖表: 条目=R-006；后果=D；可达=n/a；现有测试=无（`/// # Safety` 文档行）；变红改动=—（unsafe 前提归 code-correctness 轴，本行只作记录）；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=test_buffer_and_phys_loaders_share_segment_spans（buffer == phys 逐字节）；变红改动=文件拷贝长度改 0 会红（本轮未抽变）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=test_buffer_and_phys_loaders_share_segment_spans + test_bss_region_is_zeroed_after_load（BSS 清零与尾字节哨兵）；变红改动=去掉 write_bytes 会红（本轮未抽变）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-009；后果=D；可达=n/a；现有测试=无（`/// # Safety` 文档行）；变红改动=—（unsafe 前提归 code-correctness 轴）；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write + gated_loader_uses_vma_not_phys_base_for_the_entry_check；变红改动=门移到拷贝之后会令 sentinel 断言变红（本轮未抽变）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=gated_loader_uses_vma_not_phys_base_for_the_entry_check（高 VMA ≠ 宿主页的 p_paddr）；变红改动=比较对象换 kern_phys_base.0；已执行=101（157 passed, 1 failed）；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（拷贝后 backing[0] == 0）；变红改动=门移到 unsafe 拷贝之后会令 gate 内 sentinel 断言变红（本轮未抽变）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-013；后果=D；可达=n/a；现有测试=无（`/// # Safety` 文档行）；变红改动=—（unsafe 前提归 code-correctness 轴）；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=load_boot_modules_rejects_a_short_slot_array + test_load_boot_modules_panics_on_missing + load_boot_modules_panics_when_allocation_fails + test_load_boot_modules_loads_all_in_contract_order + test_load_boot_modules_into_trims_elf_to_file_end；变红改动=见 R-015/R-016/R-018 三条已执行变异；已执行=101（R-015/R-016/R-018，各 157 passed, 1 failed）；verdict=OK
- 覆盖表: 条目=R-015；后果=B；可达=host；现有测试=load_boot_modules_rejects_a_short_slot_array（should_panic 文本 "module slot array"）；变红改动=out.len() >= MODULE_NAMES.len() 改 out.len() > 0；已执行=101（157 passed, 1 failed）；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=test_load_boot_modules_panics_on_missing（catch_unwind 断言 Err）；变红改动=缺失模块的 panic 改返回空 FileBytes；已执行=101（157 passed, 1 failed）；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=load_boot_modules_panics_when_allocation_fails（should_panic "out of memory loading boot module"）；变红改动=unwrap_or_else(panic) 改 unwrap_or(0)（测试注释已说明会 abort 而非干净断言，本轮未抽变）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=test_load_boot_modules_loads_all_in_contract_order（每模块字节 + 页尾 4096-len 清零）；变红改动=copy 长度改 0；已执行=101（157 passed, 1 failed）；verdict=OK
- 覆盖表: 条目=R-019；后果=C；可达=host；现有测试=segment_spans_rejects_a_wrapping_span（matches! InvalidSegment）；变红改动=—（C 类断言；其生产变异 R-051/R-052 组同源）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-020；后果=C；可达=host；现有测试=同上（Err(InvalidSegment) 变体）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-021；后果=D；可达=n/a；现有测试=无（测试文件里的文档注释，说明两种 file extent 形状）；变红改动=—（注释行）；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-022；后果=C；可达=host；现有测试=load_segments_reject_both_wrapping_arms（非零 file extent 与纯 BSS 两形状）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-023；后果=C；可达=host；现有测试=同上（matches! InvalidSegment）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-024；后果=C；可达=host；现有测试=test_build_module_path_joins_with_slash（"vm" → "/EFI/minix/modules/vm"）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-025；后果=C；可达=host；现有测试=同上（"memory" 第二断言）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-026；后果=D；可达=n/a；现有测试=无（说明宿主无法执行 unsafe phys copy 的注释）；变红改动=—（注释行）；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-027；后果=C；可达=host；现有测试=test_compute_kernel_layout_from_mock_elf（直接走 compute_kernel_layout）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-028；后果=C；可达=host；现有测试=同上（kern_phys_base == 0x200000）；变红改动=—（C 类断言，布局 B 证据）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-029；后果=C；可达=host；现有测试=同上（kern_virt_base == 0xFFFFFFFF80000000）；变红改动=—（C 类断言，布局 B 证据）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-030；后果=C；可达=host；现有测试=同上（kern_size == 0x800）；变红改动=—（C 类断言，布局 B 证据）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-031；后果=C；可达=host；现有测试=同上（entry_point == 0xFFFFFFFF80001000）；变红改动=—（C 类断言，布局 B 证据）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-032；后果=C；可达=host；现有测试=build_elf_at_phys 的夹具前置断言（pa % 4096 == 0）；变红改动=—（C 类夹具断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-033；后果=C；可达=host；现有测试=build_elf_with_high_vma_at_phys 的夹具前置断言；变红改动=—（C 类夹具断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-034；后果=C；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write（gated 入口调用）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-035；后果=C；可达=host；现有测试=同上（gate 内 backing[0] == 0xA5）；变红改动=—（C 类断言，门先于写的关键证据）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-036；后果=C；可达=host；现有测试=同上（result.is_ok）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-037；后果=C；可达=host；现有测试=同上（gate_ran == true）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-038；后果=C；可达=host；现有测试=同上（backing[0] == 0x00 证明段字节已拷贝）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-039；后果=C；可达=host；现有测试=gated_loader_uses_vma_not_phys_base_for_the_entry_check（高 VMA 夹具调用）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-040；后果=C；可达=host；现有测试=同上（expect "high-VMA fixture must load"）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-041；后果=C；可达=host；现有测试=同上（entry_point == kern_virt_base.0 且 assert_ne!(phys, virt)）；变红改动=—（C 类断言；其 A 证据由 R-011 的已执行变异验证）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-042；后果=D；可达=n/a；现有测试=无（说明删除检查会 abort 的文档注释）；变红改动=—（注释行）；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-043；后果=C；可达=host；现有测试=gated_loader_rejects_entry_not_equal_to_first_load_vma（catch_unwind 调 gated 入口）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-044；后果=C；可达=host；现有测试=同上（msg 含 "ELF entry does not equal the first PT_LOAD VMA"）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-045；后果=C；可达=host；现有测试=同上（!gate_ran：入口检查先于 layout gate）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-046；后果=C；可达=host；现有测试=test_read_required_panics_on_missing_kernel（result.is_err）；变红改动=—（C 类断言，R-001 的证据）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-047；后果=C；可达=host；现有测试=test_compute_kernel_layout_rejects_image_without_load_segments（matches! NoLoadSegments）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-048；后果=C；可达=host；现有测试=同上（Err(NoLoadSegments) 变体）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-049；后果=C；可达=host；现有测试=test_compute_kernel_layout_rejects_filesz_greater_than_memsz（matches! FileszExceedsMemsz）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-050；后果=C；可达=host；现有测试=同上（精确变体而非通用 InvalidSegment）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-051；后果=C；可达=host；现有测试=test_compute_kernel_layout_rejects_paddr_memsz_overflow（matches! InvalidSegment）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-052；后果=C；可达=host；现有测试=同上（Err(InvalidSegment) 变体）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-053；后果=C；可达=host；现有测试=test_compute_kernel_layout_rejects_truncated_mid_segment（matches! SegmentOutOfBounds）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-054；后果=C；可达=host；现有测试=同上（精确变体）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-055；后果=C；可达=host；现有测试=test_validate_rejects_truncated_mid_segment_before_load（validate 在任何写前返回 Err）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-056；后果=C；可达=host；现有测试=同上（matches! SegmentOutOfBounds）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-057；后果=C；可达=host；现有测试=test_load_segments_into_buffer_propagates_truncated_mid_segment（matches! SegmentOutOfBounds）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-058；后果=C；可达=host；现有测试=同上（不是折叠为 count 0）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-059；后果=C；可达=host；现有测试=test_load_segments_into_buffer_too_small_writes_nothing（assert_eq 精确 TargetBufferTooSmall{needed_end:0x2000,buf_len:0x1000}）；变红改动=—（C 类断言，容量边界 B 证据）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-060；后果=C；可达=host；现有测试=同上（Err 变体与两字段值）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-061；后果=C；可达=host；现有测试=同上（buf == before，逐字节证明 sanity 检查未写任何字节）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-062；后果=C；可达=host；现有测试=test_load_segments_into_buffer_skips_segments_below_the_base（expect 不报错）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-063；后果=C；可达=host；现有测试=同上（count == 1，低段被跳过）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-064；后果=C；可达=host；现有测试=同上（buf[0] == 0xAB，在域段落在 offset 0）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-065；后果=C；可达=host；现有测试=同上（buf[0x7FF] == 0xAB，filesz 全区）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-066；后果=C；可达=host；现有测试=同上（buf[0x800] == 0xC3，段尾哨兵未动）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-067；后果=C；可达=host；现有测试=borrowed_file_bytes_reach_both_load_paths（BorrowedLoader 调 gated 内核路径）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-068；后果=C；可达=host；现有测试=同上（expect "borrowed kernel bytes must parse"）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-069；后果=C；可达=host；现有测试=同上（kern_size == 0x800）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-070；后果=C；可达=host；现有测试=同上（BorrowedLoader 调 load_boot_modules_into）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-071；后果=C；可达=host；现有测试=同上（n == MODULE_NAMES.len()）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-072；后果=C；可达=host；现有测试=同上（slots[..n] 的 len 均等于 payload.len()）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-073；后果=C；可达=host；现有测试=test_load_kernel_with_loader_gated_kern_size_includes_bss（filesz 0x400 < memsz 0x800 仍可装载）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-074；后果=C；可达=host；现有测试=同上（expect "filesz < memsz is a valid layout"）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-075；后果=C；可达=host；现有测试=同上（kern_size == 0x800，段尾取 memsz 不取 filesz）；变红改动=—（C 类断言，布局 B 证据）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-076；后果=C；可达=host；现有测试=test_load_segments_into_buffer_fitting_load_counts_all（expect "buffer covers file and BSS extent"）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-077；后果=C；可达=host；现有测试=同上（count == 1）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-078；后果=C；可达=host；现有测试=同上（buf[0] == 0xAB 文件字节拷贝）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-079；后果=C；可达=host；现有测试=同上（buf[0x7FF] == 0xAB 文件字节末字节）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK
- 覆盖表: 条目=R-080；后果=C；可达=host；现有测试=同上（buf[0x800] == 0 BSS 首字节清零；buf[0xBFF] 尾字节；buf[0xC00] 哨兵）；变红改动=—（C 类断言）；已执行=0（基线 158 passed）；verdict=OK

SUBAGENT WORK END
