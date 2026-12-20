<!-- wf5 {"body_sha": "0354af8befc37c6069e5e4cbf4b5bf3df65f4d6a63762616cd2a477213bc6499", "commit": "47582522dfa613973c92063c0267d0d0c2baebfc", "dispatch": "ses_wf502highecode45testa6b555e6bdf9b", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r45-aa166905/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r45-aa166905/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r45", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P2] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — 完备性/失败路径：`BootPageSupport::validate` 的两条 Err 出口 `InvalidFallback`（os/arch/src/arch/paging_ext.rs:229）与 `InvalidPreferred`（:235）没有任何测试；两者都能在宿主上经测试专用 `from_parts` 构造（fallback 注入 `PageSize::GIB_1`，或 preferred 注入 `PageSize::MIB_2`），而把 :229 的 `InvalidFallback` 改成 `InvalidPreferred` 后 `cargo test -p minix-arch --lib --features runtime-window page_size_tests` 仍是 7/7 绿（exit 0），即这两臂可被静默改错或删掉。 — 最小修法：在 `validate_rejects_impossible_static_configurations` 里补两个 `from_parts` 用例，分别断言 `Err(PageSupportError::InvalidFallback)` 与 `Err(PageSupportError::InvalidPreferred)`。 — 依据: §Ch2. 四条不变量
- [P3] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — 测试自身正确性：`dtb_bounded_rejects_a_span_past_dram_end` 的文档注释写「The DTB ending exactly at `kern_phys_base` is fine; one byte later is an overlap and must be refused」，但函数体断言的是 [0x5fff_f000,+0x2000) 越过 `dram_end=0x6000_0000` 的输入，内核区间 [0x5000_0000,+0x1000) 与该 DTB 根本不相交；注释描述的其实是下一个测试 `dtb_bounded_rejects_an_overlap_at_the_kernel_boundary`。 — 最小修法：把这句注释移给边界测试，本测试改写为 DRAM 上界越界的说明。 — 依据: §Ch2. 四条不变量

变异: os/kernel-image/src/gates.rs:in_memmap_range + 把包含判据 `end <= r_end` 改成 `end < r_end`，`in_memmap_range_accepts_contained_span` 变红（exit 101）；本轮共执行 12 条 A/B 变异，11 条变红、1 条存活（R-008，见 [P2]）。

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OPEN — 依据: §Ch2. 四条不变量
- §Ch1. 核心抽象 OK — 依据: §Ch1. 核心抽象；对照: body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §Ch2. 四条不变量；对照: fact:fact#F1, fact:fact#F3, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 依据: §Ch3. 决策清单；对照: body-ch12:§2.1, body-ch12:§2.2A, fact:fact#F4
- §Ch4. 衔接声明 OK — 依据: §Ch4. 衔接声明；对照: body-ch12:§1.3, fact:fact#F3

## Probes

- CE-01: PASS — evidence: 表：failures=[]、freeze_failures=[]（CE-02/05/06/08 记 warning，非 FAIL）
- 回归范围: 本运行目录无 test-scope/qemu-scope 裁决文件；qemu 可达行按 os/qemu-tests/ 现有脚本取证。
- Err 对账: paging_ext.rs 生产代码 7 处 Err 表达式，已断言 4（split_huge 默认臂、base 不等、零上界、detect 的 map_err），未断言 3（:218 的 ok_or 在真实架构常量下不可达；:229/:235 即 [P2]）。
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred().size()=GIB_1、fallback().size()=MIB_2、两者 supported、validate()=Ok）；变红改动=MockBootArch 的 HUGE_PAGE_SIZES 去掉 GIB_1 → validate 的 contains 臂改判 Err；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred().size()=GIB_1）；变红改动=MockBootArch::HUGE_PAGE_SIZE 改为 MIB_2 → preferred 断言红；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback().size()=MIB_2）；变红改动=FALLBACK_HUGE_PAGE_SIZE 改为 GIB_1 → fallback 断言红；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-004；后果=D；可达=host；现有测试=无（文档句）；变红改动=无（注释不参与断言）；已执行=不适用；verdict=OK（注释与 init_proc_and_boot 的 ELF/heap 卸载路径一致）
- 覆盖表: 条目=R-005；后果=C；可达=host；现有测试=default_split_huge_reports_not_supported（err()=Some(NotSupported)）；变红改动=Err(NotSupported)→Err(AllocationFailed)；已执行=101；verdict=OK
- 覆盖表: 条目=R-006；后果=C；可达=host；现有测试=validate_rejects_impossible_static_configurations（wrong_base→InvalidBasePageSize）；变红改动=删 base 不等臂；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-007；后果=C；可达=host；现有测试=validate_rejects_impossible_static_configurations（zero_limit→InvalidPhysAddrLimit）；变红改动=删零上界臂；已执行=101（删臂实验）；verdict=OK
- 覆盖表: 条目=R-008；后果=C；可达=host；现有测试=无（7 条 page_size_tests 都不含该断言）；变红改动=InvalidFallback→InvalidPreferred；已执行=0（存活：套件 7/7 绿）；verdict=缺
- 覆盖表: 条目=R-009；后果=C；可达=host；现有测试=无；变红改动=同上（两个变体无区分断言）；已执行=0（存活）；verdict=缺
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（KIB_4.bytes()==4096）；变红改动=KIB_4 改为 2048；已执行=101；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（MIB_2.bytes()==1<<21）；变红改动=MIB_2 改值；已执行=未执行（静态；R-010 的变异令该测试先在第一断言变红）；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（GIB_1.bytes()==1<<30）；变红改动=GIB_1 改值；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-013；后果=C；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(0)=None）；变红改动=去掉 bytes>=4096 下界；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-014；后果=C；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（2048→None）；变红改动=去掉下界；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-015；后果=C；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（3000→None）；变红改动=去掉 is_power_of_two；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-016；后果=C；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（4095→None）；变红改动=去掉下界；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-017；后果=C；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（6144→None）；变红改动=去掉 is_power_of_two；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-018；后果=C；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（4096→Some(KIB_4)）；变红改动=KIB_4 改值；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-019；后果=C；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（8192→Some(PageSize(8192))）；变红改动=拒绝非 HUGE_PAGE_SIZES 成员；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（detect 成功）；变红改动=detect 的 phys_addr_limit 改为 1<<40；已执行=101（该测试红在 R-022 的断言）；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（base_page_size()=KIB_4）；变红改动=base 改值；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（phys_addr_limit()=1<<52）；变红改动=phys 改 1<<40；已执行=101；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred().size()=GIB_1）；变红改动=HUGE_PAGE_SIZE 改值；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred().supported()）；变红改动=supports_huge_page 恒假；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback().size()=MIB_2）；变红改动=FALLBACK 改值；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback().supported()）；变红改动=supports_huge_page 恒假；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（validate()=Ok）；变红改动=R-001..R-003 任一；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-028；后果=C；可达=host；现有测试=detect_rejects_untrusted_phys_addr_limit（result.err()=Some(InvalidPhysAddrLimit)）；变红改动=detect 的 map_err 改为 InvalidBasePageSize；已执行=101；verdict=OK
- 覆盖表: 条目=R-029；后果=C；可达=host；现有测试=validate_rejects_impossible_static_configurations（zero_limit 的 assert_eq!）；变红改动=删零上界臂；已执行=101；verdict=OK
- 覆盖表: 条目=R-030；后果=C；可达=host；现有测试=validate_rejects_impossible_static_configurations（期望 Err(InvalidPhysAddrLimit) 行）；变红改动=删零上界臂；已执行=101；verdict=OK
- 覆盖表: 条目=R-031；后果=C；可达=host；现有测试=validate_rejects_impossible_static_configurations（wrong_base 的 assert_eq!）；变红改动=删 base 不等臂；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-032；后果=C；可达=host；现有测试=validate_rejects_impossible_static_configurations（期望 Err(InvalidBasePageSize) 行）；变红改动=删 base 不等臂；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_from_usize(bytes)=Some(size)）；变红改动=try_from_usize 改为截断；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_as_usize()=Some(bytes)）；变红改动=try_as_usize 恒 Some；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-035；后果=C；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_from_usize(0)=None）；变红改动=去掉下界；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host（该行 cfg 为 32 位，64 位宿主不编译）；现有测试=usize_round_trip_is_checked_not_truncating 的 32 位分支；变红改动=删 cfg → 64 位宿主上 PageSize(1<<32).try_as_usize() 为 Some，断言失败；已执行=未执行；verdict=不适用（32 位目标/测试腿不存在，代码注释与设计 §Ch2 已声明为已知限制）
- 覆盖表: 条目=R-037；后果=C；可达=host；现有测试=default_split_huge_reports_not_supported（split_huge(...).err()=Some(NotSupported)）；变红改动=NotSupported→AllocationFailed；已执行=101；verdict=OK
- 覆盖表: 条目=R-038；后果=B；可达=qemu（riscv 交叉构建）；现有测试=编译期断言本身；另有 init_proc_and_boot 的运行期 boot_modules.len()==NR_BOOT_MODULES 断言（qemu）；变红改动=NR_BOOT_MODULES 改 13 → 交叉构建失败；已执行=未执行（需交叉构建）；verdict=OK（编译期门 + qemu 运行期对账）
- 覆盖表: 条目=R-039；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned、bootface_span_literals_are_pinned（BUMP_SIZE=0x0200_0000）；变红改动=BUMP_SIZE 改为 0x0100_0000；已执行=101；verdict=OK
- 覆盖表: 条目=R-040；后果=B；可达=qemu（交叉构建）；现有测试=编译期断言本身；变红改动=BUMP_BASE 改为非页对齐值 → 构建失败；已执行=未执行；verdict=不适用（编译期断言，构建即判）
- 覆盖表: 条目=R-041；后果=B；可达=qemu（交叉构建）；现有测试=编译期断言本身；变红改动=BUMP_SIZE 改为非页对齐值 → 构建失败；已执行=未执行；verdict=不适用（编译期断言，构建即判）
- 覆盖表: 条目=R-042；后果=B；可达=qemu（交叉构建）；现有测试=编译期断言本身（三常量数值另由宿主 bootface_layout_constants_are_pinned 固定）；变红改动=BUMP_BASE 调低到 KERN_PHYS_BASE+KERN_SIZE 之下 → 构建失败；已执行=未执行；verdict=不适用（编译期断言，构建即判）
- 覆盖表: 条目=R-043；后果=B；可达=qemu（交叉构建）；现有测试=编译期断言本身；变红改动=BootStorage 超过 16 KiB → 构建失败；已执行=未执行；verdict=不适用（编译期断言，构建即判）
- 覆盖表: 条目=R-044；后果=B；可达=qemu（交叉构建）；现有测试=编译期断言本身；变红改动=WIRE_MODULE_CAP 降到 NR_BOOT_MODULES 之下 → 构建失败；已执行=未执行；verdict=不适用（编译期断言，构建即判）
- 覆盖表: 条目=R-045；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned、bootface_span_literals_are_pinned（KERN_SIZE=0x40_0000）；变红改动=KERN_SIZE 改为 0x30_0000；已执行=101；verdict=OK
- 覆盖表: 条目=R-046；后果=C；可达=qemu（const 求值）；现有测试=NAME_POOL 的 const 求值（模块名超长即编译失败）；变红改动=某 MODULE_NAMES 条目 ≥16 字节；已执行=未执行；verdict=不适用（编译期 const 求值）
- 覆盖表: 条目=R-047；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh B4 bad-sig（表魔术门 halt）；变红改动=table_magic_ok 恒真 → B4 红；已执行=未执行（需 qemu）；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=qemu；现有测试=无直接负例（fill_modules 传定长表，容量由 R-044 的编译期断言兜底）；变红改动=删断言 → 无测试变化；已执行=未执行；verdict=不适用（内部不变量，无合法构造可触发）
- 覆盖表: 条目=R-049；后果=A；可达=host+qemu；现有测试=module_dest_gate_rejects_kernel_overlap_and_overflow（谓词）+ qemu 正例；变红改动=module_dest_ok 恒真 → 宿主谓词测试红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh 正例（12 模块落地）+ B6/B7 负例；变红改动=copy 长度改 0 → 引导失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=qemu；现有测试=同 R-050 正例（补齐页尾清零）；变红改动=write_bytes 长度改 0 → 未定义尾部，引导失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=qemu；现有测试=同 R-050 正例（落地名参与 basename 比对）；变红改动=from_raw_parts 长度改为 NAME_SLOT → 名字带 NUL，比对失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-053；后果=A；可达=host+qemu；现有测试=dtb_bounded 宿主测试 + B5/B7；变红改动=dtb_bounded 去掉越界判据；已执行=101（R-067 同实验：宿主 dtb 测试红）；verdict=OK
- 覆盖表: 条目=R-054；后果=A；可达=host+qemu；现有测试=dtb_bounded 宿主测试 + B5/B7；变红改动=同 R-053；已执行=未执行（同一谓词已由 R-067 实验覆盖）；verdict=OK
- 覆盖表: 条目=R-055；后果=C；可达=qemu；现有测试=无（QEMU 在递入前拒绝坏 FDT）；变红改动=无；已执行=未执行；verdict=不适用（设计 §Ch4 已声明已知限制）
- 覆盖表: 条目=R-056；后果=C；可达=qemu；现有测试=B5 bad-memory（/memory status disabled → DtbMemoryMap 拒绝并 halt）；变红改动=去掉 Err 臂 → B5 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=qemu；现有测试=B4 bad-sig + 正例；变红改动=去门后直接解引用 → B4 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-058；后果=D；可达=host；现有测试=无（注释）；变红改动=无；已执行=不适用；verdict=OK（注释措辞）
- 覆盖表: 条目=R-059；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（0x1000,0x1000 接受）；变红改动=end <= r_end 改成 end < r_end；已执行=101；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（0x1800,0x800 接受）；变红改动=同 R-059；已执行=101（同实验，该测试红）；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（0x1800,0x801 拒绝）；变红改动=包含判据放宽；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（0x1f00,0x101 拒绝）；变红改动=包含判据放宽；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-063；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end（0x1f00,0x200 拒绝）；变红改动=去掉 end 上界；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-064；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end（0x0f00,0x200 拒绝）；变红改动=去掉 pa 下界；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=host；现有测试=in_memmap_range_rejects_overflowing_span（u64::MAX-3,8 溢出拒绝）；变红改动=去掉 checked_add；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=host；现有测试=in_memmap_range_rejects_overflowing_span（wrap 区间端点溢出拒绝）；变红改动=区域端改用 saturating_add；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=host；现有测试=dtb_bounded_rejects_an_overlap_at_the_kernel_boundary（及 accepts below/above）；变红改动=kernel 相交条件改为恒真；已执行=101；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_above_the_kernel；变红改动=去掉 DTB 与内核区间分离的接受臂；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=host；现有测试=dtb_bounded_rejects_a_span_past_dram_end；变红改动=去掉 end <= dram_end；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=host；现有测试=dtb_bounded_rejects_an_overlap_at_the_kernel_boundary（DTB 结束恰在 kern_phys_base 接受）；变红改动=接受侧判据改错；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=host；现有测试=dtb_bounded_rejects_an_overlap_at_the_kernel_boundary（越一字节拒绝）；变红改动=相交判据放宽；已执行=101（同 R-067 实验，该测试红）；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_starting_at_the_kernel_end；变红改动=分离判据改错；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=host；现有测试=module_table_gate_rejects_short_tables（12,12 接受）；变红改动=entries >= required 改为 entries > required；已执行=101；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=host；现有测试=module_table_gate_rejects_short_tables（13,12 接受）；变红改动=同 R-073；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=host；现有测试=module_table_gate_rejects_short_tables（11,12 拒绝）；变红改动=门槛改为恒接受；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=module_gate_rejects_basename_mismatch；变红改动=BasenameMismatch 改为 ZeroLength；已执行=101；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=host；现有测试=module_gate_rejects_zero_length；变红改动=去掉零长判据；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=module_gate_rejects_source_outside_memmap；变红改动=去掉 memmap 判据；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=module_gate_rejects_source_overlapping_bump；变红改动=去掉 bump 相交判据；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=module_gate_accepts_a_clean_candidate（合法候选返回 None）；变红改动=多加一条拒绝；已执行=未执行（静态）；verdict=OK

SUBAGENT WORK END
