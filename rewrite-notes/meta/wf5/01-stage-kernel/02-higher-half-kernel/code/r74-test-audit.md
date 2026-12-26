<!-- wf5 {"body_sha": "9971f5590bcbb641ad187a01982995274546ccf7711a7b7820b19a76c56acd9f", "commit": "68c1519646e20d5ef5967e428f2dfb4844d52ade", "dispatch": "ses_wf502highecode74testaefb5dd007f50", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r74-b4ea9b3f/inputs/body-ch12-077d9adc.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r74-b4ea9b3f/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r74", "rules": "bd09d2a4b7ff84ca", "unit": "code", "upstream": {"body-ch12": "077d9adce7c1aba6efb168d022d9a9c9fc51005a1c43b6c22dffb94e59a5eefb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照: §Ch2. 四条不变量, §Ch4. 衔接声明, fact:fact#F1, fact:fact#F4, body-ch12:§2.2
- §Ch1. 核心抽象 OK — 对照: §Ch2. 四条不变量, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 对照: §Ch3. 决策清单, fact:fact#F1, fact:fact#F3, body-ch12:§2.1, body-ch12:§2.3
- §Ch3. 决策清单 OK — 对照: §Ch2. 四条不变量, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.5
- §Ch4. 衔接声明 RESOLVED — F-ca9797673997 — "`NAME_POOL` 的截断/NUL 终止由 `name_slot` 内的长度断言保证，不另做逐字节回读。"

## Probes
CE-01: PASS — evidence: 表：CE 机械层 failures=[]；代码集 12 个 os/**/*.rs 文件（warnings: CE-02, CE-05, CE-06, CE-08）
变异: os/arch/src/arch/paging_ext.rs:split_huge — 把默认 split_huge 改为 Ok(false) 后 default_split_huge_reports_not_supported 以 exit 101 变红；另 14 条 A/B 变异（validate 零上界、try_from_bytes 阈值、MockPaging 支持位、BadBasePaging PAGE_SIZE、NoGibPaging 支持位、NAME_SLOT=15、KERN_SIZE=0x20_0000、BUMP_SIZE 不对齐、BUMP_BASE 不对齐等）均以 exit 101 变红。
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=page_size_tests::huge_page_layout_checks_all_four_static_conditions + 各架构 HugePages 的 const 断言 huge_page_layout_is_static；变红改动=删某实现 HUGE_PAGE_SIZES 的 GIB_1（同组 const 断言以 X86_64Paging::HUGE_PAGE_SIZE=MIB_2 验证）；已执行=101；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=x86_64/arm64/riscv64/MockPaging const 断言 huge_page_layout_is_static 钉 preferred>fallback>KIB_4；变红改动=改 X86_64Paging::HUGE_PAGE_SIZE 为 MIB_2；已执行=101；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=各架构 const 断言 huge_page_layout_is_static 钉 fallback 列入清单且 >KIB_4；变红改动=改 X86_64Paging::HUGE_PAGE_SIZE 为 MIB_2（同一断言覆盖三常量）；已执行=101；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=文档注释行无独立执行分支，默认 Err(NotSupported) 行为由 page_size_tests::default_split_huge_reports_not_supported 断言；变红改动=默认 split_huge 返回 Ok(false)；已执行=101；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=page_size_tests::default_split_huge_reports_not_supported 断言 err()==Some(PageTableError::NotSupported)；变红改动=默认 split_huge 返回 Ok(false)；已执行=101；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_zero_phys_addr_limit + zero_limit::detect_rejects_zero_phys_addr_limit_from_platform 断言 Err(InvalidPhysAddrLimit)；变红改动=validate 的 phys_addr_limit==0 判断改为 false；已执行=101；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=page_size_tests::named_sizes_have_their_byte_values 断言 PageSize::KIB_4.bytes()==4096；变红改动=改 PageSize::MIB_2 为 1<<22 使同测试变红；已执行=101；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=page_size_tests::named_sizes_have_their_byte_values 断言 PageSize::MIB_2.bytes()==1<<21；变红改动=改 PageSize::MIB_2 为 1<<22；已执行=101；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=page_size_tests::named_sizes_have_their_byte_values 断言 PageSize::GIB_1.bytes()==1<<30；变红改动=改 PageSize::MIB_2 为 1<<22（同测试断言集）；已执行=101；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=page_size_tests::construction_rejects_non_powers_of_two_and_sub_page_sizes 断言 try_from_bytes(0)==None；变红改动=改 try_from_bytes 的 >=4096 为 >4096；已执行=101；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=同测试断言 try_from_bytes(2048)==None；变红改动=改阈值 >=4096 为 >4096；已执行=101；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=同测试断言 try_from_bytes(3000)==None；变红改动=改阈值 >=4096 为 >4096；已执行=101；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=同测试断言 try_from_bytes(4095)==None；变红改动=改阈值 >=4096 为 >4096；已执行=101；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=同测试断言 try_from_bytes(6144)==None；变红改动=改阈值 >=4096 为 >4096；已执行=101；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=同测试断言 try_from_bytes(4096)==Some(KIB_4)；变红改动=改阈值 >=4096 为 >4096；已执行=101；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=同测试断言 try_from_bytes(8192)==Some(PageSize(8192))；变红改动=改阈值 >=4096 为 >4096；已执行=101；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts 的 detect_boot_page_support::<MockBootArch>().unwrap()；变红改动=改 MockPaging::supports_huge_page 恒 false 使同测试 supported 断言红；已执行=101；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=同测试断言 base_page_size()==PageSize::KIB_4；变红改动=改 MockPaging::PAGE_SIZE；已执行=101；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=同测试断言 phys_addr_limit()==1u64<<52；变红改动=改 MockPaging::phys_addr_limit 返回值；已执行=101；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=同测试断言 preferred().size()==PageSize::GIB_1；变红改动=改 MockPaging::HUGE_PAGE_SIZE；已执行=101；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=同测试断言 preferred().supported()；变红改动=改 MockPaging::supports_huge_page 恒 false；已执行=101；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=同测试断言 fallback().size()==PageSize::MIB_2；变红改动=改 MockPaging::FALLBACK_HUGE_PAGE_SIZE；已执行=101；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=同测试断言 fallback().supported()；变红改动=改 MockPaging::supports_huge_page 恒 false；已执行=101；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=同测试断言 support.validate()==Ok(())；变红改动=改 validate 返回 Err；已执行=101；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=page_size_tests::detect_rejects_untrusted_phys_addr_limit 断言 err()==Some(InvalidPhysAddrLimit)；变红改动=phys_addr_limit 的 map_err 改返回 InvalidBasePageSize；已执行=101；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=page_size_tests::usize_round_trip_is_checked_not_truncating 断言 try_from_usize 往返 Some(size)；变红改动=让 try_from_bytes 恒 Some 含 0；已执行=101；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=同测试断言 try_as_usize()==Some(bytes)（None 臂按 §Ch2 登记为 32 位已知限制）；变红改动=让 try_as_usize 恒 None；已执行=101；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=同测试断言 try_from_usize(0)==None；变红改动=让 try_from_bytes 恒 Some 含 0；已执行=101；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_zero_phys_addr_limit 断言 validate()==Err(InvalidPhysAddrLimit)；变红改动=validate 的零判断改为 false；已执行=101；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=同测试断言 Err(PageSupportError::InvalidPhysAddrLimit)；变红改动=validate 的零判断改为 false；已执行=101；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=page_size_tests::huge_page_layout_checks_all_four_static_conditions 断言 fallback 缺失清单为 false；变红改动=改 huge_page_layout_is_static 的 fallback_listed 条件；已执行=101；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=同测试断言完整 [GIB_1,MIB_2] 为 true；变红改动=改 huge_page_layout_is_static 的任意合取条件；已执行=101；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=同测试断言 preferred 缺失清单为 false；变红改动=改 preferred_listed 条件；已执行=101；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=同测试断言 fallback 等于 KIB_4 为 false；变红改动=把 >KIB_4 改为 >=KIB_4；已执行=101；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=同测试断言 preferred==fallback 为 false；变红改动=把 > 改为 >=；已执行=101；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=同测试断言 preferred<fallback 为 false；变红改动=删除 preferred>fallback 条件；已执行=101；verdict=OK
- 覆盖表: 条目=R-037；后果=A；可达=host；现有测试=page_size_tests::default_split_huge_reports_not_supported 断言 split_huge(...).err()==Some(NotSupported)；变红改动=默认 split_huge 返回 Ok(false)；已执行=101；verdict=OK
- 覆盖表: 条目=R-038；后果=B；可达=host；现有测试=page_size_tests::bad_base_arch::detect_rejects_non_page_size_base 以 BadBasePaging::PAGE_SIZE=3000 断言 InvalidBasePageSize；变红改动=改 PAGE_SIZE=4096；已执行=101；verdict=OK
- 覆盖表: 条目=R-039；后果=A；可达=host；现有测试=BadBasePaging 作为测试替身被 bad_base_arch 测试编译（PAGE_SIZE 提前返回，转发 enable 未调用）；变红改动=改 PAGE_SIZE=4096（同模块测试红）；已执行=101；verdict=OK
- 覆盖表: 条目=R-040；后果=A；可达=host；现有测试=BadBasePaging 测试替身 destroy 转发未被错误臂调用；变红改动=改 PAGE_SIZE=4096（同模块测试红）；已执行=101；verdict=OK
- 覆盖表: 条目=R-041；后果=A；可达=host；现有测试=BadBasePaging 测试替身 flush_tlb 转发未被错误臂调用；变红改动=改 PAGE_SIZE=4096（同模块测试红）；已执行=101；verdict=OK
- 覆盖表: 条目=R-042；后果=A；可达=host；现有测试=BadBasePaging 测试替身 flush_tlb_addr 转发未被错误臂调用；变红改动=改 PAGE_SIZE=4096（同模块测试红）；已执行=101；verdict=OK
- 覆盖表: 条目=R-043；后果=B；可达=host；现有测试=BadBasePaging HugePages 测试替身常量，错误臂在 PAGE_SIZE 处提前返回不读取；变红改动=改 PAGE_SIZE=4096（同模块测试红）；已执行=101；verdict=OK
- 覆盖表: 条目=R-044；后果=B；可达=host；现有测试=BadBasePaging 测试替身 HUGE_PAGE_SIZE 不被错误臂读取；变红改动=改 PAGE_SIZE=4096（同模块测试红）；已执行=101；verdict=OK
- 覆盖表: 条目=R-045；后果=B；可达=host；现有测试=BadBasePaging 测试替身 FALLBACK_HUGE_PAGE_SIZE 不被错误臂读取；变红改动=改 PAGE_SIZE=4096（同模块测试红）；已执行=101；verdict=OK
- 覆盖表: 条目=R-046；后果=A；可达=host；现有测试=bad_base_arch::detect_rejects_non_page_size_base 断言 err()==Some(InvalidBasePageSize)；变红改动=改 BadBasePaging::PAGE_SIZE=4096；已执行=101；verdict=OK
- 覆盖表: 条目=R-047；后果=B；可达=host；现有测试=unsupported_preferred::detect_reports_unsupported_preferred_with_supported_fallback 使用 NoGibPaging；变红改动=改 supports_huge_page 恒 true；已执行=101；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=host；现有测试=NoGibPaging 测试替身 enable 转发未被错误臂调用；变红改动=改 supports_huge_page 恒 true（同模块测试红）；已执行=101；verdict=OK
- 覆盖表: 条目=R-049；后果=A；可达=host；现有测试=NoGibPaging 测试替身 destroy 转发未被错误臂调用；变红改动=改 supports_huge_page 恒 true（同模块测试红）；已执行=101；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=host；现有测试=NoGibPaging 测试替身 flush_tlb 转发未被错误臂调用；变红改动=改 supports_huge_page 恒 true（同模块测试红）；已执行=101；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=host；现有测试=NoGibPaging 测试替身 flush_tlb_addr 转发未被错误臂调用；变红改动=改 supports_huge_page 恒 true（同模块测试红）；已执行=101；verdict=OK
- 覆盖表: 条目=R-052；后果=B；可达=host；现有测试=NoGibPaging 测试替身 HUGE_PAGE_SIZES 只满足 trait，测试断言读支持回答；变红改动=改 supports_huge_page 恒 true（同模块测试红）；已执行=101；verdict=OK
- 覆盖表: 条目=R-053；后果=B；可达=host；现有测试=NoGibPaging::HUGE_PAGE_SIZE 驱动 preferred().supported() 断言；变红改动=改 supports_huge_page 恒 true；已执行=101；verdict=OK
- 覆盖表: 条目=R-054；后果=B；可达=host；现有测试=NoGibPaging::FALLBACK_HUGE_PAGE_SIZE 驱动 fallback().supported() 断言；变红改动=改 supports_huge_page 恒 false 或改常量；已执行=101；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=host；现有测试=detect_reports_unsupported_preferred_with_supported_fallback 的 detect_boot_page_support::<NoGibArch>().unwrap()；变红改动=改 supports_huge_page 恒 true；已执行=101；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=host；现有测试=同测试断言 !preferred().supported()；变红改动=改 supports_huge_page 恒 true；已执行=101；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=host；现有测试=同测试断言 fallback().supported()；变红改动=改 supports_huge_page 恒 false；已执行=101；verdict=OK
- 覆盖表: 条目=R-058；后果=B；可达=host；现有测试=zero_limit::detect_rejects_zero_phys_addr_limit_from_platform 使用 ZeroLimitPaging；变红改动=改 PAGE_SIZE=3000（先返回 InvalidBasePageSize 使同测试红）；已执行=0（基线 11 passed）；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=host；现有测试=ZeroLimitPaging 测试替身 enable 转发未被零上界路径调用；变红改动=validate 的零判断改 false（同测试红）；已执行=101；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=host；现有测试=ZeroLimitPaging 测试替身 destroy 转发未被零上界路径调用；变红改动=validate 的零判断改 false（同测试红）；已执行=101；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=host；现有测试=ZeroLimitPaging 测试替身 flush_tlb 转发未被零上界路径调用；变红改动=validate 的零判断改 false（同测试红）；已执行=101；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=host；现有测试=ZeroLimitPaging 测试替身 flush_tlb_addr 转发未被零上界路径调用；变红改动=validate 的零判断改 false（同测试红）；已执行=101；verdict=OK
- 覆盖表: 条目=R-063；后果=B；可达=host；现有测试=ZeroLimitPaging 测试替身 HUGE_PAGE_SIZES 仅满足 trait，零上界错误先于支持值观察；变红改动=validate 的零判断改 false（同测试红）；已执行=101；verdict=OK
- 覆盖表: 条目=R-064；后果=B；可达=host；现有测试=ZeroLimitPaging 测试替身 HUGE_PAGE_SIZE 不被零上界断言观察；变红改动=validate 的零判断改 false（同测试红）；已执行=101；verdict=OK
- 覆盖表: 条目=R-065；后果=B；可达=host；现有测试=ZeroLimitPaging 测试替身 FALLBACK_HUGE_PAGE_SIZE 不被零上界断言观察；变红改动=validate 的零判断改 false（同测试红）；已执行=101；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=host；现有测试=zero_limit::detect_rejects_zero_phys_addr_limit_from_platform 断言 err()==Some(InvalidPhysAddrLimit)；变红改动=validate 的零判断改 false；已执行=101；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=qemu；现有测试=bootface.rs 的编译期 const 断言 NR_BOOT_MODULES==12，配合 BOOT_MODULE_IDENTITIES 12 项字面量与 kernel/src/globals.rs 的 const 断言；变红改动=改 NR_BOOT_MODULES 为 13（数组字面量与 const 断言编译失败）；已执行=0（基线 riscv64/aarch64 跨目标 cargo check exit 0）；verdict=OK
- 覆盖表: 条目=R-068；后果=B；可达=host；现有测试=gates::bootface_layout_constants_are_pinned 断言 BUMP_SIZE==0x0200_0000；变红改动=改 BUMP_SIZE 为 0x0200_0001；已执行=101；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=host；现有测试=bootface_a64.rs 编译期 const 断言 BUMP_BASE % BUMP_PAGE_SIZE==0 + gates 文本 pin；变红改动=改 BUMP_BASE 为 DRAM_BASE+0x0400_0001（aarch64 跨目标 check E0080）；已执行=101；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=host；现有测试=bootface_a64.rs 编译期 const 断言 BUMP_SIZE % BUMP_PAGE_SIZE==0 + gates 的 BUMP_SIZE 字面量 pin；变红改动=改 BUMP_SIZE 为 0x0200_0001；已执行=101；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=host；现有测试=bootface_a64.rs 编译期 const 断言 KERN_PHYS_BASE+KERN_SIZE<=BUMP_BASE + gates::bootface_layout_constants_are_pinned 钉两侧常量；变红改动=改 BUMP_BASE 表达式或 KERN_SIZE 使断言/gates 红；已执行=0（基线 riscv64/aarch64 跨目标 check exit 0）；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=qemu；现有测试=bootface_common.rs 编译期 const 断言 size_of::<BootStorage>()<=16KiB（aarch64/riscv64 自举面编入）；变红改动=扩 BootStorage 超 16KiB（跨目标 check E0080）；已执行=0（基线 riscv64/aarch64 跨目标 check exit 0）；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=qemu；现有测试=bootface_common.rs 编译期 const 断言 WIRE_MODULE_CAP>=NR_BOOT_MODULES，minix_boot 两常量与 kernel globals const 断言共同钉住；变红改动=改 WIRE_MODULE_CAP<12（编译失败）；已执行=0（基线 riscv64/aarch64 跨目标 check exit 0）；verdict=OK
- 覆盖表: 条目=R-074；后果=B；可达=host；现有测试=gates::bootface_layout_constants_are_pinned 断言 KERN_SIZE==0x40_0000 且三份 .ld 的 ASSERT 上界同值；变红改动=改 KERN_SIZE 为 0x20_0000；已执行=101；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=host；现有测试=bootface_common.rs 编译期 const 断言 NAME_SLOT==16 + gates::bootface_name_slot_fits_one_bump_page 字面量断言 slot==16；变红改动=改 NAME_SLOT 为 15；已执行=101；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=bootface_common.rs 编译期 const 断言 NR_BOOT_MODULES*NAME_SLOT<=BUMP_PAGE_SIZE + gates::bootface_name_slot_fits_one_bump_page 断言 NR*slot<=BUMP_PAGE_SIZE；变红改动=改 NAME_SLOT 为 15 使同测试红（512 则 const 断言与字面量双红）；已执行=101；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=qemu；现有测试=bootface_common.rs::name_slot 的 const 求值断言 bytes.len()<NAME_SLOT 与固定 16 字节槽下标；超长模块名在 build_name_pool 的 const 求值阶段直接失败构建；变红改动=把任一模块名改为 16 字节；已执行=0（基线 riscv64/aarch64 跨目标 check exit 0）；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=qemu；现有测试=gates::dtb_magic_is_pinned + boot_table_addr_requires_alignment_and_containment（宿主闸谓词），真机负例 qemu-tests/test-kernel-image-riscv64-bootface.sh bad_sig_case 断言坏 magic 走 no BootFileTable halt；变红改动=table_magic_ok 恒 true 使 bad_sig_case 不再 halt；已执行=0（基线 host 26 passed；qemu 脚本本轮未执行）；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=qemu；现有测试=唯一调用方 BootStorage::fill_modules 传 [BootModule; WIRE_MODULE_CAP]，R-073 const 断言保证 WIRE_MODULE_CAP>=NR_BOOT_MODULES，断言为不可达防御臂；变红改动=改 WIRE_MODULE_CAP<12（编译失败）；已执行=0（基线 riscv64/aarch64 跨目标 check exit 0）；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=qemu；现有测试=gates::module_dest_gate_rejects_kernel_overlap_and_overflow 钉 module_dest_ok 边界与溢出，R-071 与 boot-shim 的 KERNEL_MAX_LMA_END<=MODULE_REGION_BASE const 断言保证 bump 在 kernel 之后；变红改动=让 module_dest_ok 忽略页跨度相交（谓词测试红）；已执行=0（基线 host 26 passed）；verdict=OK

SUBAGENT WORK END
