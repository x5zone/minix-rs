<!-- wf5 {"body_sha": "de24887360efcac06816dd63ff6cfb0da86a44cda022eb73dd6e9543cb3b8229", "commit": "207b9f8ace32ad7b9e8ce8702786c58a72d21c1d", "dispatch": "ses_wf502highecode64testaa4ce6573f0fa", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r64-1632bfe3/inputs/body-ch12-6b123ce0.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r64-1632bfe3/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r64", "rules": "bd09d2a4b7ff84ca", "unit": "code", "upstream": {"body-ch12": "6b123ce08d0fdcdd5e581d07551e318c6b40f058a0bc995a1758b8a055275225", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）
变异: os/arch/src/arch/paging_ext.rs:22（PageSize::KIB_4）把 4096 改成 2048 后 named_sizes_have_their_byte_values、construction_rejects_non_powers_of_two_and_sub_page_sizes、detect_reports_the_mock_platform_facts 三个宿主测试变红（cargo test exit 101），证明常量与构造断言是真断言而非空转。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象, fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§2.2
- §Ch1. 核心抽象 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象, fact:fact#F3, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.3, body-ch12:§2.5
- §Ch3. 决策清单 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch3. 决策清单, fact:fact#F1, fact:fact#F4, body-ch12:§2.2A, body-ch12:§2.5
- §Ch4. 衔接声明 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch4. 衔接声明, §Ch1. 核心抽象, body-ch12:§1.3, body-ch12:§2.8

## Probes
- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs 文件；failures=[]；warnings=[CE-02,CE-05,CE-06,CE-08]；freeze_failures=[]
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=test_mock_huge_pages_capability（assert_eq!(MockPaging::HUGE_PAGE_SIZES, [GIB_1, MIB_2]) 且 supports_huge_page(KIB_4)=false）+ huge_page_layout_checks_all_four_static_conditions + 各 arch const 断言；变红改动=MockPaging::HUGE_PAGE_SIZES 删 MIB_2 令 const 断言 huge_page_layout_is_static 求值失败；已执行=101（M32，cargo test --no-run）；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred().size()==GIB_1 且 supported()=true）+ 各 arch const 断言；变红改动=MockPaging::HUGE_PAGE_SIZE GIB_1→MIB_2 令 const 断言失败；已执行=101（M33，cargo test --no-run）；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback().size()==MIB_2 且 supported()=true）+ 各 arch const 断言；变红改动=MockPaging::FALLBACK_HUGE_PAGE_SIZE MIB_2→KIB_4 令 const 断言失败；已执行=101（M34，cargo test --no-run）；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported（assert_eq!(p.split_huge(...).err(), Some(PageTableError::NotSupported))）；变红改动=默认 split_huge 返回 Ok(false) 使文档与断言同时变假；已执行=101（M2）；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported（同上，断言 Err(NotSupported)）；变红改动=Err(PageTableError::NotSupported)→Ok(false)；已执行=101（M2）；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=validate_rejects_zero_phys_addr_limit（from_parts 上界 0→assert_eq Err(InvalidPhysAddrLimit)）+ detect_rejects_untrusted_phys_addr_limit（map_err→Err）；变红改动=validate 的 ==0 改成 ==1 不再返回该 Err；已执行=101（M3）；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（assert_eq!(KIB_4.bytes(), 4096)）；变红改动=KIB_4 4096→2048；已执行=101（M1）；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（assert_eq!(MIB_2.bytes(), 1<<21)）；变红改动=MIB_2 1<<21→1<<22；已执行=101（M15）；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（assert_eq!(GIB_1.bytes(), 1<<30)）；变红改动=GIB_1 1<<30→1<<31；已执行=101（M16）；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（assert_eq!(try_from_bytes(0), None)）；变红改动=构造守卫改成恒真接受 0；已执行=101（M17）；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（assert_eq!(try_from_bytes(2048), None)）；变红改动=去掉 bytes>=4096 下界使 2048 被接受；已执行=未（本轮抽样 34 条 A/B 变红改动，均 exit 101）；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（assert_eq!(try_from_bytes(3000), None)）；变红改动=幂次守卫改为 bytes%2==0 使 3000 被接受；已执行=101（M18）；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（assert_eq!(try_from_bytes(4095), None)）；变红改动=去掉幂次守卫使 4095 被接受；已执行=未（本轮抽样）；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（assert_eq!(try_from_bytes(6144), None)）；变红改动=幂次守卫改为 bytes%2==0 使 6144 被接受；已执行=未（同型变异先停在 3000 断言）；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（assert_eq!(try_from_bytes(4096), Some(PageSize::KIB_4))）；变红改动=KIB_4 4096→2048 令结果不等；已执行=101（M1）；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（assert_eq!(try_from_bytes(8192), Some(PageSize(8192)))）；变红改动=构造对 8192 返回 None；已执行=未（本轮抽样）；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（detect_boot_page_support::<MockBootArch>().unwrap()）；变红改动=KIB_4 4096→2048 使 detect 返回 Err 并在 unwrap panic；已执行=101（M1）；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（assert_eq!(base_page_size(), PageSize::KIB_4)）；变红改动=KIB_4 4096→2048 使断言不等；已执行=101（M1）；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（assert_eq!(phys_addr_limit(), 1u64<<52)）；变红改动=MockPaging 物理上界改 1<<48；已执行=未（本轮抽样）；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（assert_eq!(preferred().size(), GIB_1)）；变红改动=detect 的 preferred 改取 FALLBACK_HUGE_PAGE_SIZE；已执行=未（本轮抽样）；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（assert!(preferred().supported())）；变红改动=MockPaging::supports_huge_page 恒 false；已执行=未（本轮抽样）；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（assert_eq!(fallback().size(), MIB_2)）；变红改动=fallback 常量改 KIB_4；已执行=未（本轮抽样）；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（assert!(fallback().supported())）；变红改动=supports_huge_page 对 MIB_2 返回 false；已执行=未（本轮抽样）；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（assert_eq!(support.validate(), Ok(()))）；变红改动=validate 对合法上界返回 Err；已执行=未（本轮抽样）；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=detect_rejects_untrusted_phys_addr_limit（assert_eq!(result.err(), Some(InvalidPhysAddrLimit))）；变红改动=map_err 改返回 InvalidBasePageSize；已执行=未（本轮抽样）；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（assert_eq!(try_from_usize(size.bytes() as usize), Some(size))）；变红改动=KIB_4 4096→2048 使 try_from_usize(2048) 得 None；已执行=101（M1）；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（assert_eq!(size.try_as_usize(), Some(size.bytes() as usize))）；变红改动=try_as_usize 恒返回 None；已执行=未（本轮抽样）；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（assert_eq!(try_from_usize(0), None)）；变红改动=try_from_usize 绕过下界接受 0；已执行=未（本轮抽样）；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=validate_rejects_zero_phys_addr_limit（assert_eq!(support.validate(), Err(InvalidPhysAddrLimit))）；变红改动=validate 的 ==0 改成 ==1；已执行=101（M3）；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=validate_rejects_zero_phys_addr_limit（期望 Err(PageSupportError::InvalidPhysAddrLimit)）；变红改动=validate 的 ==0 改成 ==1；已执行=101（M3）；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions（fallback 缺项→assert!(!...)）；变红改动=谓词 fallback_listed 恒 true；已执行=未（本轮抽样）；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions（正例 assert!(...)）；变红改动=谓词 preferred_listed 恒 false；已执行=未（本轮抽样）；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions（preferred 缺项→assert!(!...)）；变红改动=谓词 preferred_listed 恒 true；已执行=未（本轮抽样）；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions（fallback==KIB_4→assert!(!...)）；变红改动=谓词 fallback>KIB_4 改为 >=；已执行=101（M10）；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions（preferred==fallback→assert!(!...)）；变红改动=谓词 preferred>fallback 改为 >=；已执行=未（本轮抽样）；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions（顺序反转→assert!(!...)）；变红改动=删去 preferred>fallback 条件；已执行=未（本轮抽样）；verdict=OK
- 覆盖表: 条目=R-037；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported（assert_eq!(p.split_huge(VirBytes(0x2000)).err(), Some(NotSupported))）；变红改动=默认 split_huge 返回 Ok(false)；已执行=101（M2）；verdict=OK
- 覆盖表: 条目=R-038；后果=B；可达=host；现有测试=detect_rejects_non_page_size_base（BadBasePaging::PAGE_SIZE=3000 触发 InvalidBasePageSize）；变红改动=PAGE_SIZE 3000→4096；已执行=101（M5）；verdict=OK
- 覆盖表: 条目=R-039；后果=D；可达=host；现有测试=无独立断言（BadBasePaging 仅作 BootArch 夹具，detect_rejects_non_page_size_base 不调用该转发）；变红改动=不适用（测试替身转发，非被测逻辑；MockPaging 自身测试覆盖真实 Paging）；已执行=不适用（测试替身转发）；verdict=OK
- 覆盖表: 条目=R-040；后果=D；可达=host；现有测试=无独立断言（BadBasePaging::destroy 未被测试调用）；变红改动=不适用（测试替身转发）；已执行=不适用（测试替身转发）；verdict=OK
- 覆盖表: 条目=R-041；后果=D；可达=host；现有测试=无独立断言（BadBasePaging::flush_tlb 未被测试调用）；变红改动=不适用（测试替身转发）；已执行=不适用（测试替身转发）；verdict=OK
- 覆盖表: 条目=R-042；后果=D；可达=host；现有测试=无独立断言（BadBasePaging::flush_tlb_addr 未被测试调用）；变红改动=不适用（测试替身转发）；已执行=不适用（测试替身转发）；verdict=OK
- 覆盖表: 条目=R-043；后果=D；可达=host；现有测试=无直接断言（BadBasePaging 仅作无效基页夹具，不读取 HugePages 常量）；真实常量由 test_mock_huge_pages_capability 与各 arch const 断言钉住；变红改动=不适用（夹具常量不进入被测路径）；已执行=不适用（夹具常量）；verdict=OK
- 覆盖表: 条目=R-044；后果=D；可达=host；现有测试=无直接断言（BadBasePaging::HUGE_PAGE_SIZE 夹具不被读取）；真实常量由 detect_reports_the_mock_platform_facts 与 const 断言钉住；变红改动=不适用（夹具常量）；已执行=不适用（夹具常量）；verdict=OK
- 覆盖表: 条目=R-045；后果=D；可达=host；现有测试=无直接断言（BadBasePaging::FALLBACK_HUGE_PAGE_SIZE 夹具不被读取）；真实常量由 detect_reports_the_mock_platform_facts 与 const 断言钉住；变红改动=不适用（夹具常量）；已执行=不适用（夹具常量）；verdict=OK
- 覆盖表: 条目=R-046；后果=A；可达=host；现有测试=detect_rejects_non_page_size_base（assert_eq!(detect_boot_page_support::<BadBaseArch>().err(), Some(InvalidBasePageSize))）；变红改动=BadBasePaging::PAGE_SIZE 3000→4096；已执行=101（M5）；verdict=OK
- 覆盖表: 条目=R-047；后果=A；可达=qemu；现有测试=无宿主运行时测试（bin test=false）；同值 12 由 kernel_info 的 NR_BOOT_MODULES/BOOT_MODULE_IDENTITIES 与 QEMU 自举正常启动钉住；变红改动=const 断言 NR_BOOT_MODULES==12 改为 ==13；已执行=101（M19，riscv64 cargo check const 求值失败）；verdict=OK
- 覆盖表: 条目=R-048；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned（numeric(a64,"const BUMP_SIZE")==0x0200_0000 且 bump_base+bump_size<=dram+0x2000_0000）；变红改动=BUMP_SIZE 0x0200_0000→0x0100_0000；已执行=101（M7）；verdict=OK
- 覆盖表: 条目=R-049；后果=A；可达=qemu；现有测试=无宿主运行时测试（aarch64 const 断言）；BUMP_BASE/BUMP_SIZE 数值由 bootface_layout_constants_are_pinned 逐值钉住；变红改动=BUMP_BASE 加 1 令 % BUMP_PAGE_SIZE 断言失败；已执行=101（M20，aarch64 cargo check const 求值失败）；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=qemu；现有测试=无宿主运行时测试（aarch64 const 断言）；变红改动=BUMP_SIZE 0x0200_0001 令 % BUMP_PAGE_SIZE 断言失败；已执行=101（M21，aarch64 cargo check const 求值失败）；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=qemu；现有测试=无宿主运行时测试（aarch64 const 断言）；数值关系由 bootface_layout_constants_are_pinned（bump_base+bump_size<=dram+0x2000_0000）与 KERN_SIZE pin 覆盖；变红改动=BUMP_BASE 缩到 DRAM+0x0010_0000 令 KERN_PHYS_BASE+KERN_SIZE<=BUMP_BASE 失败；已执行=101（M22，aarch64 cargo check const 求值失败）；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=qemu；现有测试=无宿主运行时测试（riscv64/aarch64 镜像 const 断言）；BootStorage 容量行为由 minix-boot fill_modules 系列测试覆盖；变红改动=断言上界 16*1024 收紧为 1；已执行=101（M23，riscv64 cargo check const 求值失败）；verdict=OK
- 覆盖表: 条目=R-053；后果=A；可达=qemu；现有测试=无宿主运行时测试（riscv64 镜像 const 断言）；12 模块表由 kernel_info strict gate 测试与 QEMU 自举覆盖；变红改动=断言 >= 改为 > 令 WIRE_MODULE_CAP=12 不满足；已执行=101（M24b，riscv64 cargo check const 求值失败）；verdict=OK
- 覆盖表: 条目=R-054；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned（numeric(common,"const KERN_SIZE")==0x40_0000 且三份 .ld ASSERT 上界==KERN_SIZE）+ check-layout.sh L9 跨距相等；变红改动=KERN_SIZE 0x40_0000→0x80_0000；已执行=101（M6）；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=qemu；现有测试=无宿主运行时测试（NAME_POOL const 求值）；QEMU test-cmd-smoke-riscv64.sh 正常装载 12 模块覆盖；变红改动=NAME_SLOT 16→4 令 name_slot 长度断言在 const 求值失败；已执行=101（M25，riscv64 cargo check const 求值失败）；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=qemu；现有测试=boot_table_addr_requires_alignment_and_containment（对齐+包含闸）+ dtb_magic_is_pinned（魔数闸）+ QEMU test-kernel-image-riscv64-bootface.sh B4（坏表址/坏魔数）；变红改动=select_boot_table 去掉 pa.is_multiple_of(8) 检查；已执行=101（M13）；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=qemu；现有测试=QEMU test-kernel-image-riscv64-bootface.sh B2（entry_count=0→module_table_ok 拒绝）；调用方 BootStorage.fill_modules 固定传 WIRE_MODULE_CAP=12 切片且与 NR_BOOT_MODULES 由编译期断言锁定；变红改动=切片缩到 11（先被 WIRE_MODULE_CAP 类型/const 断言拦截，不可单独触达）；已执行=不适用（类型与 const 保证）；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=host；现有测试=module_dest_gate_rejects_kernel_overlap_and_overflow（边界/重叠/溢出断言）+ QEMU 正常模块装载；变红改动=module_dest_ok 恒返回 true；已执行=101（M14）；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=qemu；现有测试=QEMU test-kernel-image-riscv64-bootface.sh B2/B6 失败臂与 test-cmd-smoke-riscv64.sh 正常 12 模块装载；宿主 module_gate/in_memmap_range/span_overlaps/module_dest_ok 谓词测试；变红改动=copy len 或 dest 错算→宿主谓词红/QEMU fail；已执行=未（QEMU 非本轮；宿主谓词由 M14 等覆盖）；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=qemu；现有测试=QEMU test-cmd-smoke-riscv64.sh 正常自举 + kernel_info strict gate 逐位比对 12 模块名（strict_gate_checks_every_module_position_and_platform_source）；变红改动=NAME_POOL 槽位错位→kernel strict gate panic；已执行=未（QEMU 非本轮）；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=qemu；现有测试=NAME_POOL 由 ASCII MODULE_NAMES const 生成（name_slot 编译期长度断言）+ QEMU 正常自举；变红改动=NAME_POOL 引入非 ASCII/超长名→name_slot 编译失败或 strict gate 失败；已执行=未（QEMU/编译期非本轮）；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=qemu；现有测试=dtb_blob_aligned/dtb_len_ok 宿主断言（minix-boot lib tests）+ gates 的 dtb_bounded 宿主负例群（M4/M30/M31）+ QEMU B5/B7；变红改动=去掉 dtb_bounded 的 DRAM/身份窗口校验；已执行=101（M4/M30/M31 覆盖 dtb_bounded 谓词）；verdict=OK
- 覆盖表: 条目=R-063；后果=A；可达=qemu；现有测试=dtb_len_ok 与 dtb_bounded(total) 宿主测试 + QEMU B5/B7 自举负例；变红改动=去掉 total 上界校验；已执行=101（M4/M30/M31 同谓词）；verdict=OK
- 覆盖表: 条目=R-064；后果=A；可达=qemu；现有测试=fdt_layout::validate 宿主负例群覆盖坏容器；QEMU 在递入前拒坏 DTB（test-kernel-image-riscv64-bootface.sh 注与 Ch4 已登记已知限制）；该 Err 臂为防御 halt；变红改动=不适用（QEMU 不可达，前置 validate 已拦）；已执行=不适用（已知限制）；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=qemu；现有测试=QEMU test-kernel-image-riscv64-bootface.sh B5（坏 /memory status→"DTB memmap rejected"）+ 宿主 memmap_source 负例群（dtb_disabled_memory_node_is_rejected 等）；变红改动=接受 disabled status；已执行=未（QEMU 脚本存在，本轮未跑）；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=qemu；现有测试=select_boot_table 宿主测试（M13）+ dtb_magic_is_pinned + QEMU B4 坏表址/坏魔数与正常自举；变红改动=去掉对齐/包含检查；已执行=101（M13）；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=qemu；现有测试=无宿主 bin 测试；BUMP 区间由 bootface_layout_constants_are_pinned 与 BUMP_SIZE/BUMP_BASE 编译期断言钉住；QEMU 正常自举执行该构造；变红改动=BUMP_SIZE 设为 0（宿主常量 pin 红/QEMU panic）；已执行=未（常量由 M7 同源验证）；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=qemu；现有测试=bootface_layout_constants_are_pinned 与三份 .ld ASSERT 钉住 kern_phys_base+KERN_SIZE；QEMU 正常自举执行该构造；变红改动=KERN_SIZE 设为 0（宿主测试红）；已执行=未（KERN_SIZE 由 M6 证明断言有效）；verdict=OK
- 覆盖表: 条目=R-069；后果=D；可达=qemu；现有测试=注释记录行为（复用 head 读出的 fdt_total_u32，不做第二次头读）由 QEMU B5/B7 与宿主 dtb_len_ok/dtb_bounded 测试覆盖；变红改动=不适用（注释行）；已执行=不适用（注释）；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（assert!(in_memmap_range(&map,0x1000,0x1000))）；变红改动=end<=r_end 改为 end<r_end；已执行=101（M8）；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（assert!(in_memmap_range(&map,0x1800,0x800))）；变红改动=end<=r_end 改为 end<r_end；已执行=101（M8）；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（assert!(!in_memmap_range(&map,0x1800,0x801))）；变红改动=end<=r_end 改为 end<=r_end+1；已执行=101（M26）；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（assert!(!in_memmap_range(&map,0x1f00,0x101))）；变红改动=end<=r_end 改为 end<=r_end+1；已执行=101（M26）；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end（assert!(!in_memmap_range(&map,0x1f00,0x200))）；变红改动=end<=r_end 改为 end<=r_end+0x100；已执行=101（M27）；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end（assert!(!in_memmap_range(&map,0x0f00,0x200))）；变红改动=去掉 pa>=r.base.0 下界检查；已执行=101（M28）；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=in_memmap_range_rejects_overflowing_span（assert!(!in_memmap_range(&map,u64::MAX-3,8))）；变红改动=pa.checked_add(len) 改为 saturating_add；已执行=101（M9）；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=host；现有测试=in_memmap_range_rejects_overflowing_span（assert!(!in_memmap_range(&wrap,u64::MAX-1,1))）；变红改动=r.base.0.checked_add(r.len) 改为 saturating_add；已执行=101（M29）；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_below_the_kernel（assert!(dtb_bounded(0x4000_0000,0x1000,...))）；变红改动=dtb_pa>=dram_base 改为 >；已执行=101（M30）；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_above_the_kernel（assert!(dtb_bounded(0x6000_0000,0x1000,...))）；变红改动=kernel 重叠判据 dtb_pa>=kend 改为 >=kend+0x2000_0000；已执行=101（M31）；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=dtb_bounded_rejects_a_span_past_dram_end（assert!(!dtb_bounded(0x5fff_f000,0x2000,...))）；变红改动=end<=dram_end 改为 end<=dram_end+0x2000；已执行=101（M4）；verdict=OK
- 变异: os/kernel-image/src/gates.rs:55（dtb_bounded）与 os/arch/src/arch/paging_ext.rs:131（split_huge 默认 Err）等 34 条变红改动全部以 exit 101 证实宿主/交叉编译门对 R 清单行有判别力；QEMU 负例脚本 test-kernel-image-riscv64-bootface.sh 的 B2/B4/B5/B6/B7 覆盖 bin 侧 halt 臂。
- 回读: 逐条复核设计 Ch1–Ch4 的测试主张与 12 个代码集文件，未发现不存在的测试名或虚构测试；M-8 的 Mock 仅做签名编译检查，入口 SP/PC/FP 契约由 QEMU test-higher-half/test-higher-half-aarch64/test-higher-half-riscv64 的 kmain_verify 承担。
- 结构判定: 五位置均 OK；零 P0/P1/P2/P3；覆盖表 80 行齐全，CE-01 机械层 failures 为空。

SUBAGENT WORK END
