<!-- wf5 {"body_sha": "2a7b3c95f183b7c0356f7885855b8806b73e0d5c2bbee1d2e8a94bc847f953ba", "commit": "2f70d3743c11c21a53c0e251a484a55f4c06df2f", "dispatch": "ses_wf502highecode24testa2b130985e1e3", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r24-fd0a9d5b/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r24-fd0a9d5b/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r24", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§1.2
- §Ch1. 核心抽象 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F3, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch3. 决策清单, fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§1.2, body-ch12:§2.5
- §Ch3. 决策清单 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量, fact:fact#F1, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.4
- §Ch4. 衔接声明 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F3, body-ch12:§1.3, body-ch12:§2.2A 两段式布局：unpaged 段与高半段, body-ch12:§2.8

## Probes
CE-01: PASS — evidence: 表：failures=[]，warnings=[CE-02, CE-05, CE-06, CE-08]；代码集 12 个 os/**/*.rs 文件
变异: os/arch/src/arch/paging_ext.rs:split_huge — 把默认 Err(NotSupported) 改成 Ok(false)，default_split_huge_reports_not_supported 变红；本轮实跑 11 条 A/B 变异（paging_ext 五条、bootface_common 一条、gates 两条、bootface_a64 三条）全部变红并已还原。
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 preferred/fallback supported；validate_rejects_impossible_static_configurations 经 HUGE_PAGE_SIZES.contains 拒换值；变红改动=MockPaging::HUGE_PAGE_SIZES 改空切片或改声明类型；已执行=0（基线 cargo test -p minix-arch --features runtime-window）；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 preferred().size()==GIB_1；validate 断言 preferred==HUGE_PAGE_SIZE；变红改动=MockPaging::HUGE_PAGE_SIZE 改 MIB_2；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 fallback().size()==MIB_2；validate 断言 fallback==FALLBACK_HUGE_PAGE_SIZE；变红改动=MockPaging::FALLBACK_HUGE_PAGE_SIZE 改 GIB_1 或 KIB_4；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported 断言 MockPaging 默认 split_huge 返回 Err(NotSupported)，MockPaging 未重写该方法；变红改动=默认实现返回值改 Ok(false)；已执行=101（cargo test 变红）；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported 断言 err()==Some(PageTableError::NotSupported)（MockPaging 走 trait 默认体）；变红改动=默认 Err(NotSupported) 改 Ok(false)；已执行=101（cargo test 变红）；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 wrong_base 断言 Err(InvalidBasePageSize)；变红改动=返回变体改 InvalidPreferred；已执行=0（基线；同测试分支变异已跑红）；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 zero_limit 断言 Err(InvalidPhysAddrLimit)；变红改动=条件 ==0 改 ==1；已执行=101（cargo test 变红）；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 tiny_fallback 断言 Err(InvalidFallback)；变红改动=返回变体改 InvalidPreferred；已执行=101（cargo test 变红）；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 swapped 断言 Err(InvalidPreferred)；变红改动=返回变体改 InvalidFallback；已执行=101（cargo test 变红）；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values 断言 KIB_4.bytes()==4096；变红改动=KIB_4 初值改 2048；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values 断言 MIB_2.bytes()==1<<21；变红改动=MIB_2 初值改 1<<20；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values 断言 GIB_1.bytes()==1<<30；变红改动=GIB_1 初值改 1<<29；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes 断言 try_from_bytes(0)==None；变红改动=下界条件 bytes>=4096 改成恒真；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes 断言 try_from_bytes(2048)==None；变红改动=下界 4096 改 1024；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes 断言 try_from_bytes(3000)==None；变红改动=is_power_of_two 条件删除；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes 断言 try_from_bytes(4095)==None；变红改动=下界 4096 改 4095；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes 断言 try_from_bytes(6144)==None；变红改动=去除 is_power_of_two 判定；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes 断言 try_from_bytes(4096)==Some(KIB_4)；变红改动=下界 4096 改 8192；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes 断言 try_from_bytes(8192)==Some(PageSize(8192))；变红改动=附加 bytes<=4096 上界；已执行=101（cargo test 变红）；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 的 detect_boot_page_support::<MockBootArch>().unwrap()；变红改动=detect 改返回 Err；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 base_page_size()==KIB_4；变红改动=detect 的 base 改 MIB_2；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 phys_addr_limit()==1<<52；变红改动=detect 的 limit 改 1<<48；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 preferred().size()==GIB_1；变红改动=MockPaging::HUGE_PAGE_SIZE 改 MIB_2；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 preferred().supported()；变红改动=MockPaging HUGE_PAGE_SIZES 去掉 GIB_1；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 fallback().size()==MIB_2；变红改动=MockPaging::FALLBACK_HUGE_PAGE_SIZE 改 KIB_4；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 fallback().supported()；变红改动=MockPaging HUGE_PAGE_SIZES 去掉 MIB_2；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 support.validate()==Ok(()); 变红改动=validate 首条件改 return Err；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=detect_rejects_untrusted_phys_addr_limit 断言 result.err()==Some(InvalidPhysAddrLimit)；变红改动=detect 的 map_err 改 unwrap_or(1<<52)；已执行=101（cargo test 变红）；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 zero_limit assert_eq 断言 Err(InvalidPhysAddrLimit)；变红改动=phys_addr_limit==0 条件改 ==1；已执行=0（基线；同测试变异已跑红）；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 zero_limit 断言 Err(InvalidPhysAddrLimit) 变体；变红改动=返回变体改 InvalidFallback；已执行=0（基线；同测试变异已跑红）；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 wrong_base assert_eq 断言 Err(InvalidBasePageSize)；变红改动=返回变体改 InvalidPreferred；已执行=0（基线；同测试变异已跑红）；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 wrong_base 断言 Err(InvalidBasePageSize) 变体；变红改动=返回变体改 InvalidFallback；已执行=0（基线；同测试变异已跑红）；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 swapped 断言 Err(InvalidPreferred)；变红改动=preferred 分支返回变体改 InvalidFallback；已执行=101（cargo test 变红）；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 tiny_fallback assert_eq 断言 Err(InvalidFallback)；变红改动=fallback 分支返回变体改 InvalidPreferred；已执行=101（cargo test 变红）；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 tiny_fallback 断言 Err(InvalidFallback) 变体；变红改动=fallback 分支返回变体改 InvalidPreferred；已执行=101（cargo test 变红）；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating 断言 try_from_usize(size.bytes() as usize)==Some(size)；变红改动=try_from_usize 恒返回 None；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-037；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating 断言 size.try_as_usize()==Some(size.bytes() as usize)；变红改动=try_as_usize 恒返回 None；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-038；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating 断言 try_from_usize(0)==None；变红改动=下界判定删除；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-039；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported 断言 p.split_huge(...).err()==Some(NotSupported)；变红改动=默认体改 Ok(false)；已执行=101（cargo test 变红）；verdict=OK
- 覆盖表: 条目=R-040；后果=A；可达=host；现有测试=kernel_info 的 BOOT_MODULE_IDENTITIES 固定长数组与 globals 的 const assert 结构钉住 12，bootface.rs 目标 bin 另有 const assert；变红改动=NR_BOOT_MODULES 改 11（宿主编译期数组长度失败）；已执行=0（基线 host 与 target check）；verdict=OK
- 覆盖表: 条目=R-041；后果=B；可达=host；现有测试=bootface_span_literals_are_pinned 断言 bootface_a64.rs 含字面量 const BUMP_SIZE: u64 = 0x0200_0000;；变红改动=BUMP_SIZE 改 0x0100_0000；已执行=101（cargo test 变红）；verdict=OK
- 覆盖表: 条目=R-042；后果=A；可达=target/qemu；现有测试=bootface_a64 编译期 const assert BUMP_BASE%minix_boot::BUMP_PAGE_SIZE==0（target cargo check 求值）；变红改动=BUMP_BASE 偏移加 4；已执行=0（基线 aarch64-unknown-none cargo check）；verdict=OK
- 覆盖表: 条目=R-043；后果=A；可达=target/qemu；现有测试=bootface_a64 编译期 const assert BUMP_SIZE%minix_boot::BUMP_PAGE_SIZE==0，另有字面量钉测试；变红改动=BUMP_SIZE 改 +1；已执行=0（基线 aarch64-unknown-none cargo check）；verdict=OK
- 覆盖表: 条目=R-044；后果=A；可达=target/qemu；现有测试=bootface_a64 编译期 const assert KERN_PHYS_BASE+KERN_SIZE<=BUMP_BASE；变红改动=BUMP_BASE 改 DRAM_BASE+0x0030_0000；已执行=101（target cargo check E0080）；verdict=OK
- 覆盖表: 条目=R-045；后果=A；可达=target/qemu；现有测试=bootface_common 编译期 const assert size_of::<BootStorage>()<=16*1024（两个自引导 bin 编译时求值）；变红改动=扩 BootStorage 容量越 16 KiB；已执行=0（基线 aarch64-unknown-none cargo check）；verdict=OK
- 覆盖表: 条目=R-046；后果=A；可达=host/target；现有测试=boot_storage fill_at_exact_capacity_is_accepted 与 fill_modules_past_capacity_panics，且 globals 的 const assert 钉住 NR_BOOT_MODULES==WIRE_MODULE_CAP、目标 bin 另有 assert；变红改动=WIRE_MODULE_CAP 改 11；已执行=0（基线 host 与 target check）；verdict=OK
- 覆盖表: 条目=R-047；后果=B；可达=host；现有测试=bootface_span_literals_are_pinned 断言 bootface_common.rs 含字面量 KERN_SIZE: u64 = 0x40_0000;；变红改动=KERN_SIZE 改 0x20_0000；已执行=101（cargo test 变红）；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=target/qemu；现有测试=bootface_common 编译期 const 块断言 MODULE_NAMES[i] 长度 < NAME_SLOT；变红改动=MODULE_NAMES 加长到 16 字节或 NAME_SLOT 改 4；已执行=0（基线 aarch64-unknown-none cargo check）；verdict=OK
- 覆盖表: 条目=R-049；后果=A；可达=target/qemu；现有测试=bootface_common 编译期 const 块逐字节断言 NAME_POOL 与 MODULE_NAMES 同序，并有模块装载 qemu 全链与严格 gate 名字对位测试；变红改动=MODULE_NAMES 调序；已执行=0（基线 target check）；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=target/qemu；现有测试=bootface_common 编译期 const 块断言 NAME_POOL 每槽 NUL 结尾；变红改动=name_slot 填满 16 字节不置零；已执行=0（基线 target check）；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=qemu；现有测试=gates boot_table_addr_requires_alignment_and_containment 护前闸；qemu test-kernel-image-riscv64-bootface 的 bad_sig_case 断言坏 magic 走 no BootFileTable halt；变红改动=magic 比较恒真；已执行=0（基线 host gates 与 target check；qemu 负例为既有脚本）；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=target/qemu；现有测试=构造恒真：storage 槽长 WIRE_MODULE_CAP==NR_BOOT_MODULES 由 host const assert 钉住，qemu 自引导全链走 place_modules；变红改动=把容量常量改成 11 触发 host 编译期断言；已执行=0（基线 host）；verdict=OK（槽长由编译期常量相等保证，无失败输入）
- 覆盖表: 条目=R-053；后果=A；可达=host/qemu；现有测试=module_dest_gate_rejects_kernel_overlap_and_overflow 断言重叠/溢出拒收；qemu 自引导正链走该断言；变红改动=module_dest_ok 的 dest_end<=kern_start 条件反转；已执行=0（基线 host）；verdict=OK
- 覆盖表: 条目=R-054；后果=A；可达=host/qemu；现有测试=module_gate_rejects_source_outside_memmap 与 rejects_source_overlapping_bump 护拷贝源；qemu 自引导 12 模块链走拷贝；变红改动=拷贝长度 len 改 len+1；已执行=0（基线 host 与 target check）；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=host/qemu；现有测试=qemu 自引导装载 12 模块并过严格 gate（ELF 字节与 BSS 尾须完整）；变红改动=清零长度 pages*4096-len 改少 1；已执行=0（基线 host 与 target check）；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=qemu；现有测试=qemu 自引导后 KernelInfo::validate_requiring_sources 逐位核对模块名，host strict_gate_rejects_a_wrong_name_at_module_position_one 负例；变红改动=landed 长度 n 改 NAME_SLOT；已执行=0（基线 target check）；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=host/qemu；现有测试=gates dtb_bounded_accepts_a_span_below_the_kernel 及 rejects_out_of_window_and_overflow 护 40 字节头读；变红改动=dtb_bounded 允许 dram_base 之下；已执行=0（基线 host）；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=host/qemu；现有测试=gates dtb_bounded_rejects_a_span_past_dram_end 与 rejects_out_of_window_and_overflow 护整 blob 切片，minix_boot fdt_layout 29 项坏容器负例；变红改动=第二次 dtb_bounded 调用删除；已执行=0（基线 host）；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=host/qemu；现有测试=minix_boot fdt_layout 的 rejects_totalsize_larger_than_the_buffer 等 29 项坏结构负例在 fdt::Fdt::new 之前先跑 validate，本 Err 臂为防御性停机；变红改动=跳过 fdt_layout::validate 调用致坏容器进解析；已执行=0（基线 host 与 target check）；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=host；现有测试=memmap_source dtb_more_than_capacity_is_rejected_not_truncated 等覆盖 collect_owned 的容量/保留区 Err；变红改动=collect_owned 容量检查删除改为截断；已执行=0（基线 host）；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=qemu；现有测试=qemu test-kernel-image-riscv64-bootface bad-unaligned/outside/bad-sig 三负例在解引用前 halt，host select_boot_table 对齐包含测试护前闸；变红改动=select_boot_table 去掉对齐检查；已执行=0（基线 host）；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=qemu；现有测试=qemu 自引导腿由固定板级常量与固件 DTB 布局运行，两架构当前常量下 DTB 与 bump 池恒不交；变红改动=给 bump_start 改到 DTB 地址内即触发该断言；已执行=0（基线 target check）；verdict=OK（现有 qemu 固件布局不可注入重叠 DTB，防御断言恒不触发）
- 覆盖表: 条目=R-063；后果=A；可达=qemu；现有测试=qemu test-kernel-image-riscv64-bootface 注入的 BootFileTable 落在 0x8c000000、bump 池 0x82000000 起，恒不交；变红改动=把注入表址改入 bump 区间即触发该断言；已执行=0（基线 target check）；verdict=OK（现有 qemu 夹具不产生表与 bump 重叠，防御断言恒不触发）
- 覆盖表: 条目=R-064；后果=A；可达=host；现有测试=代码注释与实现一致：复用上方已读出的 fdt_total_u32 做 PlatformDescSource，不第二次读 DTB 头；变红改动=再解引用一次头部；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span 断言 [0x1000,0x2000) 被包含；变红改动=下界比较 pa>=r.base.0 改 pa>r.base.0；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span 断言 [0x1800,0x2000) 贴右端被包含；变红改动=上界条件 end<=r_end 改 end<r_end；已执行=101（cargo test 变红）；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end 断言 0x1f00+0x200 越界拒；变红改动=上界放宽容差 0x100；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end 断言 0x0f00+0x200 起于区间前拒；变红改动=删 pa>=r.base.0 条件；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=host；现有测试=in_memmap_range_rejects_overflowing_span 断言 u64::MAX-3 加 8 溢出拒；变红改动=checked_add 改 saturating_add；已执行=101（cargo test 变红）；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_below_the_kernel 断言核下 DTB 接受；变红改动=dtb_pa>=dram_base 改 >；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_above_the_kernel 断言核上 DTB 接受；变红改动=避开核条件 dtb_pa>=kern_end 改 >kern_end；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=host；现有测试=dtb_bounded_rejects_a_span_past_dram_end 断言 0x5ffff000+0x2000 越过 dram_end 拒；变红改动=end<=dram_end 改 end<=dram_end+0x2000；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=host；现有测试=dtb_bounded_rejects_an_overlap_at_the_kernel_boundary 断言尾恰好贴 kern_phys_base 接受；变红改动=end<=kern_phys_base 改 end<kern_phys_base；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=host；现有测试=dtb_bounded_rejects_an_overlap_at_the_kernel_boundary 断言 0x4ffff800+0x1000 入核区拒；变红改动=条件放宽容差 0x1000；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_starting_at_the_kernel_end 断言起于 kern_end 接受；变红改动=dtb_pa>=kern_end 改 >kern_end；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=module_table_gate_rejects_short_tables 断言 module_table_ok(12,12)==true；变红改动=entries>=required 改 >；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=host；现有测试=module_table_gate_rejects_short_tables 断言 module_table_ok(11,12)==false；变红改动=entries+1>=required；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=module_gate_rejects_basename_mismatch 断言路径 kernel.elf 对期望 ds 返回 BasenameMismatch；变红改动=basename 比较恒过；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=module_gate_rejects_zero_length 断言 len=0 返回 ZeroLength；变红改动=len==0 分支删除；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=module_gate_rejects_source_outside_memmap 断言源 0x3000 出 map 返回 SourceOutsideMemmap；变红改动=memmap 包含判定删除；已执行=0（基线）；verdict=OK

SUBAGENT WORK END
