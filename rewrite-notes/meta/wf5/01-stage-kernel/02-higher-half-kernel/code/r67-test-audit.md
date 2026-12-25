<!-- wf5 {"body_sha": "b61098405b02c8f9764e464ba7ae36d098d486e2468d45461f28c15aaf9e30c2", "commit": "90ea249d058be1e36bc3e430a8fe4cfa22474f43", "dispatch": "ses_wf502highecode67testa68b1032da859", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r67-70048c90/inputs/body-ch12-6b123ce0.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r67-70048c90/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r67", "rules": "bd09d2a4b7ff84ca", "unit": "code", "upstream": {"body-ch12": "6b123ce08d0fdcdd5e581d07551e318c6b40f058a0bc995a1758b8a055275225", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §Ch2. 四条不变量 — 完备性：[detect_boot_page_support](os/arch/src/arch/paging_ext.rs) 的 supported 位传递无负例，R-021/R-023 的断言只钉 true 分支：在 os/arch/src/arch/paging_ext.rs 把两处 A::Paging::supports_huge_page(...) 硬编码为 true 后，cargo test -p minix-arch --features runtime-window、cargo test -p minix-kernel --features mock、cargo test -p kernel-image --lib 三个宿主套件全部 exit 0，而 detect_reports_the_mock_platform_facts 只断言 preferred/fallback 的 supported() 为 true，BadBaseArch 只覆盖 InvalidBasePageSize；触发条件为平台 HugePages::supports_huge_page(GIB_1) 返回 false（如 x86_64 缺 CPUID.80000001H:EDX.GBPAGES），后果为 plan_dm_policy 仍选 1 GiB preferred，map_huge 返回 NotSupported，建立 Direct Map 时 boot panic — 最小修法：在 os/arch/src/arch/paging_ext.rs 的测试中仿 BadBaseArch 增加一个 preferred 大页 supports_huge_page 返回 false 的 BootArch，断言 detect_boot_page_support 的 preferred().supported()==false 且 fallback().supported()==true — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照: §Ch1. 核心抽象, fact:fact#F1, fact:fact#F4, body-ch12:§2.2
- §Ch1. 核心抽象 OK — 对照: §Ch2. 四条不变量, fact:fact#F1, body-ch12:§1.1
- §Ch2. 四条不变量 OPEN — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§1.2
- §Ch3. 决策清单 OK — 对照: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F4, body-ch12:§2.2
- §Ch4. 衔接声明 RESOLVED — F-6333df4b9223 — "v1 resume 腿把解码结果直接落在 `.bss` 落地存储"

## Probes
CE-01: PASS — evidence: 表：failures=[] warnings=[CE-02,CE-05,CE-06,CE-08] freeze_failures=[]（代码集 12 个 os/**/*.rs）
基线: cargo test -p minix-arch --features runtime-window exit 0；cargo test -p minix-kernel --features mock exit 0；cargo test -p kernel-image --lib exit 0（27 passed）；cargo test -p minix-boot exit 0（274 passed）；cargo test -p minix-elf exit 0（23 passed）；跨目标 cargo check riscv64gc/aarch64 exit 0
变异: os/arch/src/arch/paging_ext.rs:detect_boot_page_support 把两处 supports_huge_page 调用替换为 true 后 minix-arch/minix-kernel/kernel-image 三套宿主测试仍全部 exit 0，说明 capability=false 分支未被任何测试钉住
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=MockPaging HugePages const 断言与 huge_page_layout const 检查；变红改动=MockPaging::HUGE_PAGE_SIZE GIB_1→MIB_2（MUT32）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 preferred().size()==GIB_1；变红改动=MockPaging::HUGE_PAGE_SIZE GIB_1→MIB_2（MUT32）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 fallback().size()==MIB_2；变红改动=detect 的 fallback.size 改取 HUGE_PAGE_SIZE（MUT35）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported 断言默认 Err(NotSupported)，loader 驱逐路径见 arch/boot.rs grant_user_walk；变红改动=default split_huge 改为 Ok(false)（MUT7）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported 断言 Err(NotSupported)；变红改动=default split_huge 改为 Ok(false)（MUT7）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=validate_rejects_zero_phys_addr_limit 与 detect_rejects_untrusted_phys_addr_limit；变红改动=validate 的零值判据 ==0 改为 ==1（MUT3）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values 断言 KIB_4.bytes()==4096；变红改动=KIB_4 4096→8192（MUT1）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values 断言 MIB_2.bytes()==1<<21；变红改动=PageSize 常量改值（MUT1 同测）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values 断言 GIB_1.bytes()==1<<30；变红改动=PageSize 常量改值（MUT1 同测）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes 断言 try_from_bytes(0)==None；变红改动=try_from_bytes 阈值 4096→2048（MUT2）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=construction_rejects 断言 try_from_bytes(2048)==None；变红改动=阈值 4096→2048（MUT2）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=construction_rejects 断言 try_from_bytes(3000)==None；变红改动=阈值 4096→2048（MUT2 同测）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=construction_rejects 断言 try_from_bytes(4095)==None；变红改动=阈值 4096→2048（MUT2 同测）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=construction_rejects 断言 try_from_bytes(6144)==None；变红改动=阈值 4096→2048（MUT2 同测）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=construction_rejects 断言 try_from_bytes(4096)==Some(KIB_4)；变红改动=阈值/常量改值（MUT1、MUT2 同测）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=construction_rejects 断言 try_from_bytes(8192)==Some(PageSize(8192))；变红改动=阈值 4096→2048（MUT2 同测）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 对 detect 结果 unwrap 并逐字段断言；变红改动=preferred 尺寸改取 fallback（MUT8）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=detect_reports 断言 base_page_size()==KIB_4；变红改动=MockPaging::PAGE_SIZE 4096→8192（MUT38）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=detect_reports 断言 phys_addr_limit()==1<<52；变红改动=detect 的 phys_addr_limit 加一（MUT33）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=detect_reports 断言 preferred().size()==GIB_1；变红改动=preferred 尺寸改取 FALLBACK_HUGE_PAGE_SIZE（MUT8）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=detect_reports 只断言 preferred().supported()==true（只钉 true 分支）；变红改动=detect 中 supports_huge_page 调用硬编码 true（MUT9）；已执行=exit 0（变异存活）；verdict=缺
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=detect_reports 断言 fallback().size()==MIB_2；变红改动=detect 的 fallback size 改取 HUGE_PAGE_SIZE（MUT35）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=detect_reports 只断言 fallback().supported()==true（只钉 true 分支）；变红改动=detect 中 supports_huge_page 调用硬编码 true（MUT9）；已执行=exit 0（变异存活）；verdict=缺
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=detect_reports 断言 validate()==Ok(()); 变红改动=validate 判据改为恒 Err（MUT36）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=detect_rejects_untrusted_phys_addr_limit 断言 Err(InvalidPhysAddrLimit)；变红改动=map_err 错误变体改为 InvalidBasePageSize（MUT4）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating 断言 try_from_usize(bytes)==Some(size)；变红改动=try_from_usize 返回 None（MUT37）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=usize_round_trip 断言 try_as_usize()==Some(bytes)；变红改动=try_as_usize 返回 None（MUT37）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=usize_round_trip 断言 try_from_usize(0)==None；变红改动=try_from_usize(0) 返回 Some（MUT37 同测）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=validate_rejects_zero_phys_addr_limit 断言 Err(InvalidPhysAddrLimit)；变红改动=validate 零值判据 ==0→==1（MUT3）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=validate_rejects_zero_phys_addr_limit 断言 Err(InvalidPhysAddrLimit)；变红改动=validate 零值判据 ==0→==1（MUT3）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions 断言 fallback 缺失为假；变红改动=huge_page_layout_is_static 的 fallback>KIB_4 判据 >→>=（MUT6）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions 断言合法组合为真；变红改动=huge_page_layout_is_static 判据 >→>=（MUT6 同测）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=huge_page_layout_checks 断言 preferred 缺失为假；变红改动=判据改坏（MUT6 同测）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=huge_page_layout_checks 断言 fallback 等于基页为假；变红改动=fallback>KIB_4 改为 >=（MUT6）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=huge_page_layout_checks 断言 preferred 等于 fallback 为假；变红改动=判据改坏（MUT6 同测）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=huge_page_layout_checks 断言 preferred<fallback 为假；变红改动=判据改坏（MUT6 同测）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-037；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported 断言 Err(NotSupported)；变红改动=默认实现改 Ok(false)（MUT7）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-038；后果=B；可达=host；现有测试=detect_rejects_non_page_size_base 断言 PAGE_SIZE=3000 被拒；变红改动=BadBasePaging::PAGE_SIZE 3000→4096（MUT5）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-039；后果=A；可达=host；现有测试=BadBaseArch 测试替身通过编译期 trait 完整校验（detect 路径不调用）；变红改动=删去该方法使测试 crate 编译失败；已执行=不适用；verdict=不适用(测试替身仅满足 trait，无生产调用路径与独立行为)
- 覆盖表: 条目=R-040；后果=A；可达=host；现有测试=BadBaseArch 测试替身编译期 trait 完整校验；变红改动=删去该方法使测试 crate 编译失败；已执行=不适用；verdict=不适用(测试替身仅满足 trait，无生产调用路径与独立行为)
- 覆盖表: 条目=R-041；后果=A；可达=host；现有测试=BadBaseArch 测试替身编译期 trait 完整校验；变红改动=删去该方法使测试 crate 编译失败；已执行=不适用；verdict=不适用(测试替身仅满足 trait，无生产调用路径与独立行为)
- 覆盖表: 条目=R-042；后果=A；可达=host；现有测试=BadBaseArch 测试替身编译期 trait 完整校验；变红改动=删去该方法使测试 crate 编译失败；已执行=不适用；verdict=不适用(测试替身仅满足 trait，无生产调用路径与独立行为)
- 覆盖表: 条目=R-043；后果=B；可达=host；现有测试=BadBasePaging 测试替身常量（生产实现由各架构 const 断言与 planner 测试钉住）；变红改动=删常量使 trait 编译失败；已执行=不适用；verdict=不适用(测试替身常量，不承载生产契约)
- 覆盖表: 条目=R-044；后果=B；可达=host；现有测试=BadBasePaging 测试替身常量（生产实现由各架构 const 断言与 planner 测试钉住）；变红改动=删常量使 trait 编译失败；已执行=不适用；verdict=不适用(测试替身常量，不承载生产契约)
- 覆盖表: 条目=R-045；后果=B；可达=host；现有测试=BadBasePaging 测试替身常量（生产实现由各架构 const 断言与 planner 测试钉住）；变红改动=删常量使 trait 编译失败；已执行=不适用；verdict=不适用(测试替身常量，不承载生产契约)
- 覆盖表: 条目=R-046；后果=A；可达=host；现有测试=bad_base_arch::detect_rejects_non_page_size_base 断言 Err(InvalidBasePageSize)；变红改动=BadBasePaging::PAGE_SIZE 3000→4096（MUT5）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-047；后果=A；可达=qemu；现有测试=bootface.rs 编译期 const assert NR_BOOT_MODULES==12（跨目标 cargo check）；变红改动===12 改 ==11（MUT17）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-048；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned 断言 BUMP_SIZE==0x0200_0000；变红改动=BUMP_SIZE 0x0200_0000→0x0200_1000（MUT10）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-049；后果=A；可达=qemu；现有测试=bootface_a64.rs 编译期 const assert BUMP_BASE%BUMP_PAGE_SIZE==0 与宿主常量 pin；变红改动=BUMP_BASE 加一（MUT22）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=qemu；现有测试=bootface_a64.rs 编译期 const assert BUMP_SIZE%BUMP_PAGE_SIZE==0 与宿主常量 pin；变红改动=BUMP_SIZE 加一（MUT23）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=qemu；现有测试=bootface_a64.rs 编译期 const assert KERN_PHYS_BASE+KERN_SIZE<=BUMP_BASE；变红改动=<= 改 >=（MUT18）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=qemu；现有测试=bootface_common.rs 编译期 const assert size_of::<BootStorage>()<=16KiB；变红改动=上限 16KiB→1024（MUT21）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-053；后果=A；可达=qemu；现有测试=bootface_common.rs 编译期 const assert WIRE_MODULE_CAP>=NR_BOOT_MODULES；变红改动=>= 改 >（MUT19）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-054；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned 断言 KERN_SIZE==0x40_0000 并与三份 .ld ASSERT 对账；变红改动=KERN_SIZE 0x40_0000→0x20_0000（MUT11）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=qemu；现有测试=name_slot 编译期 assert bytes.len()<NAME_SLOT（随 MODULE_NAMES const 求值）；变红改动=NAME_SLOT 16→5（MUT20）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=qemu；现有测试=boot_table_addr_requires_alignment_and_containment 钉 8 字节对齐与 memmap 包含，QEMU bootface 脚本走有效表 magic；变红改动=select_boot_table 8 字节对齐改 4 字节（MUT28）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=host；现有测试=module_table_gate_rejects_short_tables 钉 module_table_ok；变红改动=entries>=required 改 >（MUT29）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=host；现有测试=module_dest_gate_rejects_kernel_overlap_and_overflow 钉 module_dest_ok；变红改动=!span_overlaps 去掉取反（MUT30）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=qemu；现有测试=module_gate 四拒收变体宿主测试，QEMU bootface 脚本走模块放置；变红改动=module_gate 跳过 SourceOverlapsBump 检查（MUT31）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=qemu；现有测试=name_slot 长度编译期断言（MUT20）与 NAME_POOL 常量构造；变红改动=NAME_SLOT 16→5（MUT20）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=qemu；现有测试=NAME_POOL 由 &str 字面量经 const fn 构造，UTF-8 由类型成立；不安全前提归 code-correctness；变红改动=不适用；已执行=不适用；verdict=不适用(unsafe 前提归 code-correctness，构造上无非法字节注入点)
- 覆盖表: 条目=R-062；后果=A；可达=qemu；现有测试=dtb_bounded_accepts_a_span_below_the_kernel 与边界拒绝（宿主）；变红改动=dtb_pa>=dram_base 改 >（MUT13）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-063；后果=A；可达=qemu；现有测试=dtb_bounded_accepts_a_span_above_the_kernel 等 dtb_bounded 宿主断言；变红改动=dtb_bounded 内核不相交逻辑或改逻辑与（MUT24）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-064；后果=A；可达=qemu；现有测试=坏 FDT 容器由 QEMU 递入前拒绝（设计 Ch4 登记已知限制），Err 臂为防御 halt；变红改动=不适用；已执行=不适用；verdict=不适用(已登记已知限制：宿主与 QEMU 均不可构造该失败臂)
- 覆盖表: 条目=R-065；后果=A；可达=host；现有测试=minix-boot DtbMemoryMap 负例 dtb_no_memory_node_yields_empty、dtb_disabled_memory_node_is_rejected、dtb_unknown_memory_node_status_is_rejected；变红改动=让拒绝逻辑失效则三负例红（未单独执行）；已执行=exit 0（基线 274 passed）；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=qemu；现有测试=select_boot_table 对齐/包含宿主测试（MUT28）与 QEMU bootface 脚本；变红改动=对齐 8→4（MUT28）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=host；现有测试=bootface_layout_constants_are_pinned 钉 BUMP_BASE/BUMP_SIZE 常量，构造恒不反向；变红改动=BUMP_BASE 加一（MUT22）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=host；现有测试=bootface_layout_constants_are_pinned 钉 KERN_PHYS_BASE 与 KERN_SIZE，构造恒不反向；变红改动=KERN_SIZE 改小（MUT11）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=host；现有测试=注释行（复用前已读到的 fdt_total，无独立行为）；变红改动=不适用；已执行=不适用；verdict=不适用(注释，无行为与测试面)
- 覆盖表: 条目=R-070；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span 断言 0x1000+0x1000 区间在界内；变红改动=end<=r_end 改 <（MUT12）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span 断言 0x1800+0x800 边界；变红改动=end<=r_end 改 <（MUT12）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span 断言越界一字节拒绝；变红改动=end<=r_end 改 <（MUT12 同测）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span 断言尾部越界拒绝；变红改动=end<=r_end 改 <（MUT12 同测）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end 断言 0x1f00+0x200 拒绝；变红改动=上界放宽 0x1000（MUT26）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end 断言 0x0f00+0x200 拒绝；变红改动=上界放宽 0x1000（MUT26）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=in_memmap_range_rejects_overflowing_span 断言 u64::MAX-3+8 拒绝；变红改动=checked_add 改 saturating_add（MUT25）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=host；现有测试=in_memmap_range_rejects_overflowing_span 断言 region end 溢出拒绝；变红改动=checked_add 改 saturating_add（MUT25 同测）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_below_the_kernel 断言核下方接受；变红改动=dtb_pa>=dram_base 改 >（MUT13）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_above_the_kernel 断言核上方接受；变红改动=内核不相交逻辑或改逻辑与（MUT24）；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=dtb_bounded_rejects_a_span_past_dram_end 断言越过 dram_end 拒绝；变红改动=end<=dram_end 放宽 0x1000（MUT27）；已执行=exit 101；verdict=OK

SUBAGENT WORK END
