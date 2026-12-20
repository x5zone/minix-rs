<!-- wf5 {"body_sha": "775a5b585c5649b40316445f22b320880aff95492867010adadd212a746090ec", "commit": "91af28da65bf05cd08df4eab503036927c6ad70a", "dispatch": "ses_wf502highecode30testa7f1169df12c6", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r30-b1585205/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r30-b1585205/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r30", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P2] §Ch2. 四条不变量 — 测试自身正确性：[build_bootstrap_root_checks_window_limit_before_mapping](os/kernel/src/lib.rs) 只断言 panic 文本，不区分 [BootWindows::check](os/kernel/src/lib.rs) 在 Step 1 映射之前还是之后；把 windows.check(phys_addr_limit) 从 build_bootstrap_root_and_enable 首句移到 Step 1 循环之后，该测试仍通过（实测 exit 0），而窗口越过恒等映射 VA 上限时会先报「exceeds the boot VA ceiling」，掩盖真正的物理上限错误 — 最小修法：让窗口越过恒等映射 VA 上限而物理上限更早失败（如窗口 [0x1_0000_0000,0x1_0000_1000)、phys_addr_limit=0x1_0000_0800），使两种次序的 panic 文本不同；或加 test-only 计数 — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量
- [P2] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — 完备性：[ImageBump](os/kernel-image/src/main.rs) 这个自定义 GlobalAlloc 没有任何测试，对齐、耗尽、溢出、返回指针与游标推进一致四条不变量只靠阅读；把 Ok(prev) 臂的 `let aligned = (prev + layout.align() - 1) & !(layout.align() - 1);` 改成 `let aligned = prev;`，无任何测试变红（grep ImageBump 只命中 main.rs，lib 测试不编译该 bin），带对齐要求的分配会拿到未对齐指针（UB） — 最小修法：把游标算术抽成 kernel_image_gates 的纯函数（返回 `Option<(分配地址, 新游标)>`），补对齐/耗尽/溢出/零长四类测试 — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象
- [P3] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — 冗余：bootface_layout_constants_are_pinned 与 bootface_span_literals_are_pinned 对 KERN_SIZE、BUMP_SIZE 是同一不变量的两次覆盖（数值解析 vs 字符串包含），无各自独有的失败面：KERN_SIZE 改 0x50_0000 或 BUMP_SIZE 改 0x0200_1000 时两个测试同时变红（实测均 exit 101，两个 tests 同时 FAILED） — 最小修法：合并为表驱动的一组断言，或保留字符串版时注明它只覆盖格式约束 — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）
- [P3] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — 完备性：[be_cell](os/kernel-image/src/bootface_common.rs)、[trim_trailing_nuls](os/kernel-image/src/bootface_common.rs)、[write_hex](os/kernel-image/src/bootface_common.rs) 无任何宿主测试，且 be_cell 的 8 字节与非法长度臂在本轮 qemu-scope 不可达（test-kernel-image-riscv64-bootface.sh 用 fdtput -t x 只写 4 字节 cell）；把 `8 => Some(u64::from_be_bytes(bytes.try_into().ok()?))` 改成 `8 => None` 无测试变红，8 字节 DTB cell 被静默丢弃 — 最小修法：把 be_cell（4/8/其他长度）与 trim_trailing_nuls 移到 kernel_image_gates 并做表驱动测试 — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch3. 决策清单
- [P3] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — 测试自身正确性：[test_boot_empty_memmap](os/kernel/src/lib.rs) 没有向被测函数提供任何内存图（build_bootstrap_root_mock 不接收 memmap，恒等窗口来自 BootWindows），它实际断言的是内核窗口已映射、镜像之后无幻影映射；名字里的 empty memmap 不成立 — 最小修法：改名为 test_bootstrap_root_maps_kernel_window_without_phantom_regions，或真正把空 memmap 送入消费它的路径 — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OPEN — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OPEN — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量
- §Ch3. 决策清单 OK — 依据: fact:fact#F1, body-ch12:§2.2A 两段式布局：unpaged 段与高半段
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, body-ch12:§2.8

## Probes

- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs；failures=[]；warnings=[CE-02,CE-05,CE-06,CE-08]；freeze_failures=[]（CE-08 的语义层由本报告五维与覆盖表独立判定）
- 变异: os/arch/src/arch/paging_ext.rs:PageSize::try_from_bytes — 下界 4096 降到 2048 后 construction_rejects_non_powers_of_two_and_sub_page_sizes 在 2048 行变红（exit 101），说明该测试真的钉住“最小页 4 KiB”而不是只跑通。
- qemu-scope: 回归门按 rewrite-notes/meta/design/01-stage-kernel/02-qemu-scope.txt 的六条脚本核对（shim bootmarks ×2、kernel-image riscv64 ×2、uboot shim、d01 boot matrix）；R-054–R-056 引用的 test-riscv64-boot-full.sh 为前沿全系统脚本，不在六条内，已在行内注明。
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=arch::paging::tests::test_mock_huge_pages_capability（断言 HUGE_PAGE_SIZES==[GIB_1,MIB_2] 且 supports 排除 KIB_4），paging_ext page_size_tests::detect_reports_the_mock_platform_facts 经 validate 间接要求 preferred/fallback 属于该集合；变红改动=MockPaging::HUGE_PAGE_SIZES 去掉 GIB_1；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts 断言 preferred().size()==GIB_1；变红改动=MockPaging::HUGE_PAGE_SIZE 改 MIB_2；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts 断言 fallback().size()==MIB_2；变红改动=MockPaging::FALLBACK_HUGE_PAGE_SIZE 改 KIB_4；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=page_size_tests::default_split_huge_reports_not_supported 断言 err()==Some(NotSupported)，与注释的默认行为一致；变红改动=删掉 split_huge 默认实现（MockPaging 无实现则编译红）；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=page_size_tests::default_split_huge_reports_not_supported 断言 Err(NotSupported)；变红改动=默认体 Err(PageTableError::NotSupported)→Ok(false)；已执行=101（与 R-039 同一次变异）；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_impossible_static_configurations 的 wrong_base 分支断言 Err(InvalidBasePageSize)；变红改动=validate 里 `self.base_page_size != base` 改为 `==`；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=同上的 zero_limit 分支断言 Err(InvalidPhysAddrLimit)；变红改动=删掉 `phys_addr_limit == 0` 分支；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=同上的 tiny_fallback 分支断言 Err(InvalidFallback)；变红改动=fallback 分支改为判 preferred；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=同上的 swapped 分支断言 Err(InvalidPreferred)；变红改动=preferred 分支改为判 fallback；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=page_size_tests::named_sizes_have_their_byte_values 断言 KIB_4.bytes()==4096；变红改动=KIB_4=Self(4097)；已执行=101（编译期 const 断言 E0080 先红）；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values 断言 MIB_2.bytes()==1<<21；变红改动=MIB_2=Self(1<<20)；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values 断言 GIB_1.bytes()==1<<30；变红改动=GIB_1=Self(1<<29)；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes 断言 try_from_bytes(0)==None；变红改动=条件追加 bytes == 0 分支；已执行=101（在第 310 行变红）；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=同上断言 try_from_bytes(2048)==None；变红改动=下界 4096→2048；已执行=101（在第 311 行变红）；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=同上断言 try_from_bytes(3000)==None；变红改动=删 is_power_of_two 条件；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=同上断言 try_from_bytes(4095)==None；变红改动=下界 4096→4095；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=同上断言 try_from_bytes(6144)==None（2 的幂以外的倍数）；变红改动=条件改为 bytes>=4096；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=同上断言 try_from_bytes(4096)==Some(KIB_4)；变红改动=下界改 8192；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=同上断言 try_from_bytes(8192)==Some(PageSize(8192))（构造不限于命名大小）；变红改动=只接受命名大小；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts 对 detect_boot_page_support::<MockBootArch>() unwrap；变红改动=MockBootArch 任一常量非法使 detect 返回 Err；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 base_page_size()==KIB_4；变红改动=detect 里 base_page_size 写 MIB_2；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 phys_addr_limit()==1<<52；变红改动=MockPaging::phys_addr_limit 返回值改 0；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 preferred().size()==GIB_1；变红改动=detect 里 preferred 用 FALLBACK；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 preferred().supported()；变红改动=supports_huge_page 恒 false；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 fallback().size()==MIB_2；变红改动=detect 里 fallback 用 HUGE_PAGE_SIZE；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 fallback().supported()；变红改动=supports_huge_page 对 MIB_2 恒 false；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 validate()==Ok(())；变红改动=validate 的任一判据反转；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=page_size_tests::detect_rejects_untrusted_phys_addr_limit 断言 err()==Some(InvalidPhysAddrLimit)；变红改动=phys_addr_limit 的 map_err 改 unwrap_or(1<<52)；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 zero_limit 断言 assert_eq!(validate(), Err(InvalidPhysAddrLimit))；变红改动=期望值改 InvalidBasePageSize；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=同上，错误臂即被断言的值；变红改动=validate 对零上限返回 InvalidBasePageSize；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=同上 wrong_base 的 assert_eq!(validate(), Err(InvalidBasePageSize))；变红改动=期望值改 InvalidPreferred；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=同上；变红改动=validate 对错基页返回 InvalidPreferred；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=同上 swapped 断言 Err(InvalidPreferred)；变红改动=validate 对 swapped 返回 InvalidFallback；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=同上 tiny_fallback 断言 Err(InvalidFallback)；变红改动=期望值改 InvalidPreferred；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=同上；变红改动=validate 对小 fallback 返回 InvalidPreferred；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=page_size_tests::usize_round_trip_is_checked_not_truncating 断言 try_from_usize(size.bytes() as usize)==Some(size)（三个命名大小都 < 4 GiB，截断在 64 位上不可判别）；变红改动=try_from_usize 恒返回 None；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-037；后果=A；可达=host；现有测试=同上断言 try_as_usize()==Some(size.bytes() as usize)（None 臂只在 32 位目标可达，宿主测不到）；变红改动=try_as_usize 恒返回 None；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-038；后果=A；可达=host；现有测试=同上断言 try_from_usize(0)==None；变红改动=try_from_usize 接受 0；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-039；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported 断言 split_huge(0x2000).err()==Some(NotSupported)；变红改动=默认体改 Ok(false)；已执行=101（与 R-005 同一变异）；verdict=OK
- 覆盖表: 条目=R-040；后果=A；可达=qemu(交叉构建)；现有测试=无宿主测试，const 断言在 kernel-image 交叉构建求值（riscv64 基线 exit 0），NR_BOOT_MODULES 另由 minix-boot 的定长数组类型钉住；变红改动=NR_BOOT_MODULES 12→13；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-041；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned 与 bootface_span_literals_are_pinned 断言 BUMP_SIZE==0x0200_0000；变红改动=BUMP_SIZE=0x0200_1000；已执行=101；verdict=OK
- 覆盖表: 条目=R-042；后果=A；可达=qemu(交叉构建)；现有测试=bootface_layout_constants_are_pinned 用 contains 钉 BUMP_BASE 字面量，const 断言由 aarch64 交叉构建求值（riscv64 基线 exit 0）；变红改动=BUMP_BASE=DRAM_BASE+0x0400_0001；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-043；后果=A；可达=qemu(交叉构建)；现有测试=bootface_layout_constants_are_pinned 钉 BUMP_SIZE 字面量，const 断言由交叉构建求值（基线 exit 0）；变红改动=BUMP_SIZE=0x0200_0001；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-044；后果=A；可达=qemu(交叉构建)；现有测试=bootface_layout_constants_are_pinned 分别钉 KERN_PHYS_BASE/KERN_SIZE/BUMP_BASE 三个字面量（关系由此确定），const 断言由交叉构建求值（基线 exit 0）；变红改动=BUMP_BASE=DRAM_BASE；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-045；后果=A；可达=qemu(交叉构建)；现有测试=无宿主入口（bootface_common 只编进裸机构建），const 断言由 riscv64/aarch64 交叉构建求值（riscv64 基线 exit 0）；变红改动=断言上界 16*1024 改 1024；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-046；后果=A；可达=qemu(交叉构建)；现有测试=无宿主入口，const 断言由交叉构建求值（WIRE_MODULE_CAP 与 NR_BOOT_MODULES 同为 12；riscv64 基线 exit 0）；变红改动=WIRE_MODULE_CAP 11；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-047；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned/bootface_span_literals_are_pinned 钉 KERN_SIZE==0x40_0000，另有 check-layout L9 与三份 .ld ASSERT；变红改动=KERN_SIZE=0x50_0000；已执行=101；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=qemu(交叉构建)；现有测试=const 断言 want.len()<NAME_SLOT（最长名 memory=6<16），由交叉构建求值（基线 exit 0）；变红改动=MODULE_NAMES 加一个 16 字节名；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-049；后果=A；可达=qemu(交叉构建)；现有测试=const 断言 NAME_POOL 逐字节等于 MODULE_NAMES，由交叉构建求值；变红改动=build_name_pool 取 MODULE_NAMES[(i+1)%NR_BOOT_MODULES]；已执行=101；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=qemu(交叉构建)；现有测试=const 断言 NAME_POOL 槽在名字后有 NUL，由交叉构建求值（基线 exit 0）；变红改动=name_slot 填满 16 字节非零；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh 的 bad_sig_case（坏 magic 表 → 串口出现 "no BootFileTable (chosen)"，证明 read_volatile 后比较并拒绝）；变红改动=table_magic_ok 恒 true；已执行=未执行；verdict=OK(unsafe 前提归 code-correctness，行为有 qemu 负例)
- 覆盖表: 条目=R-052；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh B2：空表进 place_modules 必须越过 assert(module_table.len()>=NR_BOOT_MODULES) 才打印 table holds 0x... entries 并 halt，WIRE_MODULE_CAP=12 使 len 恰为 12；变红改动=assert 的 >= 改 >；已执行=未执行（按脚本断言核对）；verdict=OK
- 覆盖表: 条目=R-053；后果=A；可达=host+qemu；现有测试=kernel_image_gates::tests::module_dest_gate_rejects_kernel_overlap_and_overflow（谓词），qemu 正向起机覆盖该 assert 的调用；变红改动=module_dest_ok 恒 true；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-054；后果=A；可达=qemu；现有测试=拷贝谓词有宿主测试（module_dest_ok/module_source_overlaps_kernel）；端到端成功拷贝只由 test-riscv64-boot-full.sh（12 模块自引导全系统）覆盖，该脚本不在本轮 qemu-scope 六条内；变红改动=copy 长度改 0；已执行=未执行；verdict=OK(unsafe 前提归 code-correctness，行为有 qemu 全系统脚本覆盖)
- 覆盖表: 条目=R-055；后果=A；可达=qemu；现有测试=同上；模块名落地后 strict gate 才通过，test-riscv64-boot-full.sh 覆盖；变红改动=名字拷贝长度改 NAME_SLOT+1；已执行=未执行；verdict=OK(unsafe 前提归 code-correctness，行为有 qemu 全系统脚本覆盖)
- 覆盖表: 条目=R-056；后果=A；可达=qemu；现有测试=同上；变红改动=from_utf8_unchecked 长度改 NAME_SLOT；已执行=未执行；verdict=OK(unsafe 前提归 code-correctness，行为有 qemu 全系统脚本覆盖)
- 覆盖表: 条目=R-057；后果=A；可达=qemu；现有测试=qemu 正向 + B4/B5 负例（40 字节头在 dtb_bounded 之后才读）；变红改动=固定读 0x100 字节；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=qemu；现有测试=qemu 正向 + B5 坏 /memory 负例；变红改动=fdt_total 截断为 40；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=qemu；现有测试=Fdt::new 只可能因 BufferTooSmall(头<40)/BadMagic/data.len<totalsize 失败，而 fdt_layout::validate 在其之前已检查三者（TooSmall/BadMagic/BadTotalsize，见 os/libs/minix-boot/src/fdt_layout.rs），该臂为防御死臂；变红改动=无可行反例；已执行=无；verdict=不适用(防御臂，前置 validate 已覆盖 Fdt::new 的全部失败条件)
- 覆盖表: 条目=R-060；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh 的 bad_memory_case（/memory status disabled → "DTB memmap rejected"）；变红改动=忽略 collect_owned 的 Err 继续；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=qemu；现有测试=qemu 正向 + bad_sig_case（magic 闸后才解引用）；变红改动=去掉 table_magic_ok 过滤；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=不适用；现有测试=不适用（纯注释）；变红改动=无（注释与代码复用 fdt_total_u32 的事实一致，无运行期分支）；已执行=无；verdict=不适用(纯注释，无行为逻辑，非测试缺口；其复用事实由 R-058 同一变量路径覆盖)
- 覆盖表: 条目=R-063；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span 断言 (0x1000,0x1000) 在 [0x1000,0x2000) 内；变红改动=`end <= r_end`→`end < r_end`；已执行=101（在第 178 行变红）；verdict=OK
- 覆盖表: 条目=R-064；后果=A；可达=host；现有测试=同上断言 (0x1800,0x800)；变红改动=同上；已执行=未执行（同 R-063 变异在 178 行先红，本断言同测试覆盖）；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end 断言 (0x1f00,0x200) 被拒；变红改动=上界放宽 0x1000；已执行=101（在第 185 行变红）；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=host；现有测试=同上断言 (0x0f00,0x200) 被拒（基址在区间前）；变红改动=`pa >= r.base.0`→`pa <= r.base.0`；已执行=未执行（同 R-065 测试覆盖）；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=host；现有测试=in_memmap_range_rejects_overflowing_span 断言 (u64::MAX-3,8) 被拒；变红改动=checked_add→wrapping_add；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_below_the_kernel；变红改动=第三条件改为恒 false；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_above_the_kernel；变红改动=第三条件改为恒 false；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=host；现有测试=dtb_bounded_rejects_a_span_past_dram_end 断言 0x5fff_f000+0x2000 被拒；变红改动=dram_end 上界放宽 0x2000；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=host；现有测试=dtb_bounded_rejects_an_overlap_at_the_kernel_boundary 的首断言（结束恰在 kern_phys_base 可接受）；变红改动=重叠条件改为 `end < kern_phys_base`；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=host；现有测试=同上的次断言（0x4fff_f800+0x1000 越入内核被拒）；变红改动=去掉重叠条件；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_starting_at_the_kernel_end；变红改动=重叠条件改为 `dtb_pa > kern_phys_base + kern_size`；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-074；后果=B；可达=host；现有测试=module_table_gate_rejects_short_tables 断言 module_table_ok(12,12)；变红改动=`>=`→`>`；已执行=101（在第 226 行变红）；verdict=OK
- 覆盖表: 条目=R-075；后果=B；可达=host；现有测试=同上断言 !module_table_ok(11,12)；变红改动=`>=`→恒 true；已执行=未执行（同 R-074 测试覆盖）；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=module_gate_rejects_basename_mismatch 断言 Some(BasenameMismatch)；变红改动=名字比较改为恒 true；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=host；现有测试=module_gate_rejects_zero_length 断言 Some(ZeroLength)；变红改动=删 len==0 分支；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=module_gate_rejects_source_outside_memmap 断言 Some(SourceOutsideMemmap)；变红改动=in_memmap_range 恒 true；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=module_gate_rejects_source_overlapping_bump 断言 Some(SourceOverlapsBump)；变红改动=删 bump 重叠分支；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=module_gate_accepts_a_clean_candidate 断言 None（路径 /a/b/ds 的 basename 提取）；变红改动=basename 用第一个 '/' 而不是最后一个；已执行=未执行；verdict=OK
- 覆盖表汇总: 80 行全部填表；A/B 缺=0；本轮执行 10 条变红变异（R-005/R-039 共一次、R-013、R-014、R-010、R-041、R-047、R-049、R-063、R-065、R-074，全部 exit 101），另执行 1 条顺绿变异用于验证 finding（windows.check 后移后该测试 exit 0）；基线 kernel-image --lib 24 passed、riscv64 交叉构建 exit 0；不适用 2（R-059、R-062，均带理由）；其余为 OK。

SUBAGENT WORK END
