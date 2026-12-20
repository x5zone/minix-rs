<!-- wf5 {"body_sha": "66762d4690d51e75a520db1db75ffa198e3de50286a04c8e30ab73467a9ca087", "commit": "704fc84d3e7bb7637b3a74bf679576c36f90d828", "dispatch": "ses_wf502highecode28testacde6832b8a17", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r28-b99be165/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r28-b99be165/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r28", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）
变异: os/arch/src/arch/paging_ext.rs:split_huge（113 行 Err(NotSupported)→Ok(false)）——M1 exit=101，default_split_huge_reports_not_supported 变红（R-005）；同一轮复跑 F-a83644e7040f 的变异（os/kernel/src/lib.rs:account_process_stop 4856 行 bumped=true→false）为 exit=101，新测试 account_process_stop_advances_cpuavg_when_tick_crossed 变红。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） RESOLVED — F-a83644e7040f — "代码注释为英文自解释结论（不含台账编号）"
- §Ch1. 核心抽象 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch2. 四条不变量 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch3. 决策清单 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象

## Probes
CE-01: PASS — evidence: 表：failures=[]；warnings=CE-02、CE-05、CE-06、CE-08（代码集 12 个 os/**/*.rs 文件，冻结失败为空）
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=arch::paging::tests::test_mock_huge_pages_capability（assert_eq!(HUGE_PAGE_SIZES, [GIB_1, MIB_2])）与 page_size_tests::detect_reports_the_mock_platform_facts 经 validate() 的 contains 检查间接覆盖；变红改动=从 MockPaging::HUGE_PAGE_SIZES 删去 GIB_1 → 两处断言红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts（assert_eq!(preferred().size(), GIB_1)）；变红改动=MockPaging::HUGE_PAGE_SIZE 改 MIB_2；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts（assert_eq!(fallback().size(), MIB_2)）；变红改动=FALLBACK_HUGE_PAGE_SIZE 改 GIB_1；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=无（文档行，行为由 default_split_huge_reports_not_supported 覆盖）；变红改动=改注释不影响行为；已执行=未执行；verdict=不适用（纯注释行）
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=page_size_tests::default_split_huge_reports_not_supported（p.split_huge(0x2000).err() == Some(NotSupported)）；变红改动=113 行改 Ok(false)；已执行=M1 exit=101；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_impossible_static_configurations（wrong_base → InvalidBasePageSize）；变红改动=219 行改 InvalidPreferred；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_impossible_static_configurations（zero_limit → InvalidPhysAddrLimit）；变红改动=222 行改 InvalidPreferred；已执行=M2 exit=101；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_impossible_static_configurations（tiny_fallback → InvalidFallback）；变红改动=228 行改 InvalidPreferred；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_impossible_static_configurations（swapped → InvalidPreferred）；变红改动=234 行改 InvalidFallback；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=page_size_tests::named_sizes_have_their_byte_values（KIB_4.bytes() == 4096）；变红改动=KIB_4 改 Self(4097)；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=page_size_tests::named_sizes_have_their_byte_values（MIB_2.bytes() == 1 << 21）；变红改动=1 << 21 改 1 << 22；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=page_size_tests::named_sizes_have_their_byte_values（GIB_1.bytes() == 1 << 30）；变红改动=1 << 30 改 1 << 29；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=page_size_tests::construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(0) == None）；变红改动=44 行下界 4096 改 0；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=page_size_tests::construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(2048) == None）；变红改动=44 行下界 4096 改 1024；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=page_size_tests::construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(3000) == None）；变红改动=删 is_power_of_two()；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=page_size_tests::construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(4095) == None）；变红改动=44 行下界 4096 改 2048；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=page_size_tests::construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(6144) == None）；变红改动=删 is_power_of_two()；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=page_size_tests::construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(4096) == Some(KIB_4)）；变红改动=44 行下界 4096 改 8192；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=page_size_tests::construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(8192) == Some(PageSize(8192))）；变红改动=44 行幂判断改 bytes % 4096 == 0；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts（detect_boot_page_support::<MockBootArch>().unwrap()）；变红改动=MockBootArch 的 phys_addr_limit() 返回 Err → unwrap panic；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts（base_page_size() == KIB_4）；变红改动=MockPaging::PAGE_SIZE 改 0x200000；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts（phys_addr_limit() == 1 << 52）；变红改动=mock 的 phys_addr_limit 改 1 << 51；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts（preferred().size() == GIB_1）；变红改动=HUGE_PAGE_SIZE 改 MIB_2；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts（assert!(preferred().supported())）；变红改动=supports_huge_page 对 GIB_1 返回 false；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts（fallback().size() == MIB_2）；变红改动=FALLBACK_HUGE_PAGE_SIZE 改 GIB_1；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts（assert!(fallback().supported())）；变红改动=supports_huge_page 对 MIB_2 返回 false；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts（validate() == Ok(())）；变红改动=上述任一常量改错；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=page_size_tests::detect_rejects_untrusted_phys_addr_limit（result.err() == Some(InvalidPhysAddrLimit)）；变红改动=278 行 map_err 改 InvalidBasePageSize；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_impossible_static_configurations（zero_limit 的 assert_eq!）；变红改动=360 行 from_parts 第二参 0 改 1；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_impossible_static_configurations（Err(InvalidPhysAddrLimit)）；变红改动=222 行改 InvalidPreferred（同 R-007）；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_impossible_static_configurations（wrong_base 的 assert_eq!）；变红改动=366-371 行 base 改 KIB_4；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_impossible_static_configurations（Err(InvalidBasePageSize)）；变红改动=219 行改 InvalidFallback；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_impossible_static_configurations（swapped.validate() == Err(InvalidPreferred)）；变红改动=386-391 行 preferred 改 GIB_1；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_impossible_static_configurations（tiny_fallback 的 assert_eq!）；变红改动=394-399 行 fallback 改 MIB_2；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_impossible_static_configurations（Err(InvalidFallback)）；变红改动=228 行改 InvalidPreferred；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=page_size_tests::usize_round_trip_is_checked_not_truncating（try_from_usize(bytes as usize) == Some(size)）；变红改动=try_from_usize 恒返回 None；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-037；后果=A；可达=host；现有测试=page_size_tests::usize_round_trip_is_checked_not_truncating（try_as_usize() == Some(bytes as usize)）；变红改动=try_as_usize 上界判断 <= 改 <；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-038；后果=A；可达=host；现有测试=page_size_tests::usize_round_trip_is_checked_not_truncating（try_from_usize(0) == None）；变红改动=44 行下界 4096 改 0；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-039；后果=A；可达=host；现有测试=page_size_tests::default_split_huge_reports_not_supported（assert_eq!(...err(), Some(NotSupported))）；变红改动=113 行改 Ok(false)；已执行=未执行（同一测试的变异记录见 R-005）；verdict=OK
- 覆盖表: 条目=R-040；后果=A；可达=qemu（riscv64 bin 交叉构建期）；现有测试=编译期 const 断言 NR_BOOT_MODULES == 12（bin 无运行时测试）；变红改动=NR_BOOT_MODULES 改 13 → 编译失败；已执行=未执行；verdict=OK（编译期钉住）
- 覆盖表: 条目=R-041；后果=B；可达=host；现有测试=kernel_image_gates::tests::bootface_layout_constants_are_pinned（numeric(BUMP_SIZE) == 0x0200_0000）与 bootface_span_literals_are_pinned（contains 字面量）；变红改动=86 行改 0x0100_0000；已执行=M5 exit=101；verdict=OK
- 覆盖表: 条目=R-042；后果=A；可达=qemu（交叉构建期）；现有测试=编译期 const 断言 BUMP_BASE % BUMP_PAGE_SIZE == 0 与 bootface_layout_constants_are_pinned（bump_base 落在 DRAM 内）；变红改动=BUMP_BASE 改 DRAM_BASE + 0x0400_0001 → 编译失败；已执行=未执行；verdict=OK（编译期）
- 覆盖表: 条目=R-043；后果=A；可达=qemu（交叉构建期）；现有测试=编译期 const 断言 BUMP_SIZE % BUMP_PAGE_SIZE == 0；变红改动=BUMP_SIZE 改 0x0200_0001 → 编译失败；已执行=未执行；verdict=OK（编译期）
- 覆盖表: 条目=R-044；后果=A；可达=qemu（交叉构建期）；现有测试=编译期 const 断言 KERN_PHYS_BASE + KERN_SIZE <= BUMP_BASE；变红改动=BUMP_BASE 改 0x4000_0000 → 编译失败；已执行=未执行；verdict=OK（编译期）
- 覆盖表: 条目=R-045；后果=A；可达=qemu（交叉构建期）；现有测试=编译期 const 断言 size_of::<BootStorage>() <= 16 KiB；变红改动=WIRE_* 容量翻倍 → 编译失败；已执行=未执行；verdict=OK（编译期）
- 覆盖表: 条目=R-046；后果=A；可达=qemu（交叉构建期）；现有测试=编译期 const 断言 WIRE_MODULE_CAP >= NR_BOOT_MODULES；变红改动=NR_BOOT_MODULES 改 17 → 编译失败；已执行=未执行；verdict=OK（编译期）
- 覆盖表: 条目=R-047；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned（KERN_SIZE == 0x40_0000）、bootface_span_literals_are_pinned 与 check-layout.sh L9（qemu/CI）；变红改动=43 行改 0x80_0000；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=qemu（交叉构建期）；现有测试=编译期 const 断言 name_slot 名长不超 NAME_SLOT；变红改动=NAME_SLOT 改 8 → 编译失败；已执行=未执行；verdict=OK（编译期）
- 覆盖表: 条目=R-049；后果=A；可达=qemu（交叉构建期）；现有测试=编译期 const 断言 NAME_POOL 顺序等于 MODULE_NAMES；变红改动=MODULE_NAMES 交换两项 → 编译失败；已执行=未执行；verdict=OK（编译期）
- 覆盖表: 条目=R-050；后果=A；可达=qemu（交叉构建期）；现有测试=编译期 const 断言槽位 NUL 结尾；变红改动=name_slot 不写 NUL → 编译失败；已执行=未执行；verdict=OK（编译期）
- 覆盖表: 条目=R-051；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh 的 bad_sig_case（坏魔数表 → 解引用前 halt 于 no BootFileTable (chosen)）；变红改动=table_magic_ok 恒 true；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=host+qemu；现有测试=kernel_image_gates::tests::module_table_gate_rejects_short_tables（谓词）与 bootface 正例的 12 模块；变红改动=>= 改 >；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-053；后果=A；可达=host+qemu；现有测试=kernel_image_gates::tests::module_dest_gate_rejects_kernel_overlap_and_overflow（谓词）；变红改动=删 assert → 目标地址由常量保证不重叠，无测试可察觉；已执行=未执行；verdict=OK（谓词已测，运行期条件不可达）
- 覆盖表: 条目=R-054；后果=A；可达=qemu；现有测试=test-riscv64-boot-full.sh（12 模块装载后到达 kmain marker）；变红改动=copy_nonoverlapping 长度改 0 → 模块内容缺失，启动失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=qemu；现有测试=test-riscv64-boot-full.sh（模块页使用正常）；变红改动=删尾部 write_bytes 清零；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=qemu；现有测试=test-riscv64-boot-full.sh（模块名参与启动）；变红改动=from_utf8_unchecked 长度改 NAME_SLOT；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh 正例与 B5 坏 memory 负例，另有 gates::dtb_bounded 的宿主测试；变红改动=dtb_bounded 的 dram 上界判断删掉；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh B5（坏 memory → DTB memmap rejected）；变红改动=fdt_total 固定为 40；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=不可达；现有测试=无（QEMU 在交给内核前校验 DTB，脚本 255-257 行注释已记录）；变红改动=Fdt::new 的 Err 臂改 panic 文案；已执行=未执行；verdict=不适用（受支持链路上固件先校验 DTB，该 halt 臂不可达）
- 覆盖表: 条目=R-060；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh B5 bad_memory_case（DTB memmap rejected）；变红改动=Err 臂改 Ok 继续；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh B1/B2 正例与 bad_sig、table-bump 负例；变红改动=table 指针加 8 错位；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=host；现有测试=无（注释行）；变红改动=改注释不影响行为；已执行=未执行；verdict=不适用（注释行，第二次头读已由复用的 fdt_total_u32 消除）
- 覆盖表: 条目=R-063；后果=A；可达=host；现有测试=kernel_image_gates::tests::in_memmap_range_accepts_contained_span（0x1000 + 0x1000）；变红改动=23 行 end <= r_end 改 end < r_end；已执行=M3 exit=101；verdict=OK
- 覆盖表: 条目=R-064；后果=A；可达=host；现有测试=kernel_image_gates::tests::in_memmap_range_accepts_contained_span（0x1800 + 0x800）；变红改动=23 行 end <= r_end 改 end < r_end；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=host；现有测试=kernel_image_gates::tests::in_memmap_range_rejects_past_the_end（0x1f00 + 0x200）；变红改动=23 行 end <= r_end 改 end <= r_end + 0x1000；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=host；现有测试=kernel_image_gates::tests::in_memmap_range_rejects_past_the_end（0x0f00 + 0x200）；变红改动=19-24 行删 pa >= r.base.0；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=host；现有测试=kernel_image_gates::tests::in_memmap_range_rejects_overflowing_span（u64::MAX - 3 + 8）；变红改动=checked_add 改 wrapping_add；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=host；现有测试=kernel_image_gates::tests::dtb_bounded_accepts_a_span_below_the_kernel；变红改动=66 行 end <= kern_phys_base 改 end < kern_phys_base；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=host；现有测试=kernel_image_gates::tests::dtb_bounded_accepts_a_span_above_the_kernel；变红改动=66 行 dtb_pa >= ... 改 >；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=host；现有测试=kernel_image_gates::tests::dtb_bounded_rejects_a_span_past_dram_end；变红改动=64 行 end <= dram_end 删掉；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=host；现有测试=kernel_image_gates::tests::dtb_bounded_rejects_an_overlap_at_the_kernel_boundary（首断言 0x4fff_f000 + 0x1000 合法）；变红改动=66 行 end <= kern_phys_base 改 end < kern_phys_base；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=host；现有测试=kernel_image_gates::tests::dtb_bounded_rejects_an_overlap_at_the_kernel_boundary（次断言 0x4fff_f800 重叠必须拒）；变红改动=66 行内核相交子句改 true；已执行=M4 exit=101；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=host；现有测试=kernel_image_gates::tests::dtb_bounded_accepts_a_span_starting_at_the_kernel_end；变红改动=66 行 >= 改 >；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=host；现有测试=kernel_image_gates::tests::module_table_gate_rejects_short_tables（module_table_ok(12, 12) == true）；变红改动=>= 改 >；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=host；现有测试=kernel_image_gates::tests::module_table_gate_rejects_short_tables（module_table_ok(11, 12) == false）；变红改动=entries >= required 改 entries >= required.saturating_sub(1)；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=kernel_image_gates::tests::module_gate_rejects_basename_mismatch（ds 对 kernel.elf → BasenameMismatch）；变红改动=120 行名字比较恒 false；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=host；现有测试=kernel_image_gates::tests::module_gate_rejects_zero_length；变红改动=123 行 len == 0 改 len == 1；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=kernel_image_gates::tests::module_gate_rejects_source_outside_memmap；变红改动=126 行 !in_memmap_range 改 false；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=kernel_image_gates::tests::module_gate_rejects_source_overlapping_bump；变红改动=130 行重叠条件改 false；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=kernel_image_gates::tests::module_gate_accepts_a_clean_candidate（/a/b/ds → None）；变红改动=113 行 base 计算改 0；已执行=未执行；verdict=OK

SUBAGENT WORK END
