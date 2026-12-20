<!-- wf5 {"body_sha": "2d04ce80992410030bf075796fd97dc5d91074d9fa0306f317d811c4e7a14e42", "commit": "bb2a1d9eb673f940a5b5d8b9d32deda59146356f", "dispatch": "ses_wf502highecode49testad107b6c62b1c", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r49-eaf80b74/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r49-eaf80b74/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r49", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P2] §Ch2. 四条不变量 — 完备性：J3 列出的 Step2c（把内核设备窗口装进 bootstrap root）在宿主上没有断言，把 [build_bootstrap_root_and_enable](os/kernel/src/lib.rs) 的 Step 2c 循环改成零次迭代后 cargo test -p minix-kernel --lib --features mock 仍 880 passed（exit 0） — 在 mock 下查询 [build_bootstrap_root_mock](os/kernel/src/lib.rs) 返回的 MockPaging，断言 [slot_va_base](os/arch/src/arch/device_window.rs) 对应的每个 bootstrap 区域已映射且带 PageFlags::DEVICE，或把该缺口登记进 Ch2 的已知限制 — 依据: §02-design.v4, §Ch1. 核心抽象
- [P3] §Ch2. 四条不变量 — 测试自身正确性：[BootPageSupport](os/arch/src/arch/paging_ext.rs) 的 validate 对 HUGE_PAGE_SIZES 的两条 contains 合取没有反例，删掉它们后 cargo test -p minix-arch --lib --features runtime-window page_size_tests 仍 8 passed（exit 0） — 加一个 HUGE_PAGE_SIZE 不在 HUGE_PAGE_SIZES 里的测试 BootArch 并断言 InvalidPreferred（fallback 同理断言 InvalidFallback），或删掉这两条防御性合取 — 依据: §02-design.v4
- 变异: os/kernel/src/lib.rs:harden_kernel_text — 把文本拆分循环的步进从 MIB_2 改成 PAGE 后，mock 与 qemu_test 两种 cfg 都不编译该函数，宿主套件无法变红；全系统 QEMU 自举是唯一运行期证据，故只作探针不立 finding

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — §02-design.v4, §Ch1. 核心抽象
- §Ch2. 四条不变量 OPEN — 依据: §02-design.v4, §Ch1. 核心抽象
- §Ch3. 决策清单 OK — §02-design.v4, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — §02-design.v4, §Ch1. 核心抽象
- §Ch2. 四条不变量 RESOLVED — F-06da8568a87c — "`check_boot_postconditions` 现在拒绝 `kern_virt_base <= kern_phys_base`，宿主负例已钉住。"
- §Ch2. 四条不变量 RESOLVED — F-9e61cef99921 — "2 MiB 粒度以 `DEV_PIECE = PageSize::MIB_2.bytes()` 为唯一来源"

## Probes

- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred/fallback 的 size 与 supported 断言）、validate_rejects_overlapping_ordering_conjuncts（OverlapPaging 实现该常量并被 contains 读取）；变红改动=MockPaging 的 HUGE_PAGE_SIZES 删掉 PageSize::MIB_2 → detect_reports_the_mock_platform_facts 的 fallback 断言变红；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred().size()==GIB_1）；变红改动=MockPaging 的 HUGE_PAGE_SIZE 改成 MIB_2；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback().size()==MIB_2）；变红改动=FALLBACK_HUGE_PAGE_SIZE 改成 GIB_1；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported（默认 split_huge 返回 Err(NotSupported)，与注释一致）；变红改动=默认实现改成 Ok(false)；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported（err()==Some(NotSupported)）；变红改动=改成 Err(PermissionDenied)；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（wrong_base→InvalidBasePageSize）；变红改动=该 return 改 InvalidPhysAddrLimit；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（zero_limit→InvalidPhysAddrLimit）、detect_rejects_untrusted_phys_addr_limit；变红改动=该 return 改 InvalidBasePageSize；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（bad_fallback→InvalidFallback）、validate_rejects_overlapping_ordering_conjuncts；变红改动=该 return 改 InvalidPreferred；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（bad_preferred→InvalidPreferred）、validate_rejects_overlapping_ordering_conjuncts；变红改动=该 return 改 InvalidFallback；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（KIB_4.bytes()==4096）；变红改动=KIB_4 改为 Self(8192)；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（MIB_2.bytes()==1<<21）；变红改动=MIB_2 改为 Self(1<<20)；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（GIB_1.bytes()==1<<30）；变红改动=GIB_1 改为 Self(1<<31)；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(0)==None）；变红改动=下界 4096 改为 0；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（2048→None）；变红改动=下界改为 2048；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（3000→None，非 2 的幂）；变红改动=去掉 is_power_of_two；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（4095→None）；变红改动=下界改为 4095；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（6144→None）；变红改动=去掉 is_power_of_two；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（4096→Some(KIB_4)）；变红改动=返回 Some(Self(4097))；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（8192→Some(PageSize(8192))）；变红改动=构造函数拒绝 8192；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（detect 返回 Ok 并逐字段断言）；变红改动=Mock 的 PAGE_SIZE 改为非法值使 unwrap panic；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（base_page_size()==KIB_4）；变红改动=Mock PAGE_SIZE 改 8192；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（phys_addr_limit()==1<<52）；变红改动=Mock limit 改 1<<48；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred().size()==GIB_1）；变红改动=Mock HUGE_PAGE_SIZE 改 MIB_2；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred().supported()）；变红改动=Mock supports_huge_page(GIB_1) 改 false；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback().size()==MIB_2）；变红改动=Mock FALLBACK 改 KIB_4；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback().supported()）；变红改动=Mock supports_huge_page(MIB_2) 改 false；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（validate()==Ok(())）；变红改动=Mock HUGE_PAGE_SIZE 移出列表；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=detect_rejects_untrusted_phys_addr_limit（phys_addr_limit Err→InvalidPhysAddrLimit）；变红改动=map_err 改 InvalidBasePageSize；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（zero_limit 断言 InvalidPhysAddrLimit）；变红改动=from_parts 的 limit 改非 0；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（Err(InvalidPhysAddrLimit)）；变红改动=return 改 InvalidFallback；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（wrong_base 断言 InvalidBasePageSize）；变红改动=from_parts base 改 KIB_4；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（Err(InvalidBasePageSize)）；变红改动=return 改 InvalidPhysAddrLimit；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（bad_fallback 断言 InvalidFallback）；变红改动=from_parts fallback 改 MIB_2；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（Err(InvalidFallback)）；变红改动=return 改 InvalidPreferred（该用例两常量重叠，此断言是唯一区分）；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（bad_preferred 断言 InvalidPreferred）；变红改动=from_parts preferred 改 GIB_1；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（Err(InvalidPreferred)）；变红改动=return 改 InvalidFallback；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-037；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_from_usize(bytes)==Some(size)）；变红改动=try_from_usize 恒 None；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-038；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_as_usize()==Some(bytes)）；变红改动=try_as_usize 恒 None；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-039；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_from_usize(0)==None）；变红改动=下界改 0；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-040；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported（split_huge().err()==Some(NotSupported)）；变红改动=默认实现返回 Ok(false)；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-041；后果=B；可达=host；现有测试=validate_rejects_overlapping_ordering_conjuncts（测试 BootArch 的基页参与 validate）；变红改动=OverlapPaging::PAGE_SIZE 4096 改 8192；已执行=101（cargo test -p minix-arch --lib --features runtime-window validate_rejects_overlapping_ordering_conjuncts）；verdict=OK
- 覆盖表: 条目=R-042；后果=A；可达=host；现有测试=无调用点（overlapping_constants 只调用 validate）；变红改动=enable 委托改成伪造返回值；已执行=未跑；verdict=不适用(测试替身的委托方法，无调用点；enable 的真实契约由 MockPaging 自身测试覆盖)
- 覆盖表: 条目=R-043；后果=A；可达=host；现有测试=无调用点；变红改动=destroy 委托改成空实现；已执行=未跑；verdict=不适用(测试替身的委托方法，无调用点；destroy 的真实契约由 MockPaging 自身测试覆盖)
- 覆盖表: 条目=R-044；后果=A；可达=host；现有测试=无调用点；变红改动=flush_tlb 委托改成空实现；已执行=未跑；verdict=不适用(测试替身的委托方法，无调用点；flush_tlb 的真实契约由 MockPaging 自身测试覆盖)
- 覆盖表: 条目=R-045；后果=A；可达=host；现有测试=无调用点；变红改动=flush_tlb_addr 委托改成空实现；已执行=未跑；verdict=不适用(测试替身的委托方法，无调用点；flush_tlb_addr 的真实契约由 MockPaging 自身测试覆盖)
- 覆盖表: 条目=R-046；后果=B；可达=host；现有测试=validate_rejects_overlapping_ordering_conjuncts（HUGE_PAGE_SIZES 被 contains 读取）；变红改动=HUGE_PAGE_SIZES 删 PageSize::GIB_1；已执行=101（同一测试）；verdict=OK
- 覆盖表: 条目=R-047；后果=B；可达=host；现有测试=validate_rejects_overlapping_ordering_conjuncts 只经 validate 间接读它；变红改动=PageSize(P) 改 PageSize(F) 后该测试仍绿；已执行=未跑；verdict=不适用(测试替身的构造常量，非生产 wire 常量；其值不改变被测的次序合取)
- 覆盖表: 条目=R-048；后果=B；可达=host；现有测试=validate_rejects_overlapping_ordering_conjuncts（PreferredOverlapArch 分支会区分）；变红改动=FALLBACK_HUGE_PAGE_SIZE 改 PageSize(MIB_2)；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-049；后果=A；可达=host；现有测试=validate_rejects_overlapping_ordering_conjuncts（fallback.validate()==Err(InvalidFallback)）；变红改动=from_parts base 改 MIB_2；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=host；现有测试=validate_rejects_overlapping_ordering_conjuncts（Err(InvalidFallback)）；变红改动=return 改 InvalidPreferred；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=host；现有测试=validate_rejects_overlapping_ordering_conjuncts（preferred.validate()==Err(InvalidPreferred)）；变红改动=from_parts fallback 改 KIB_4；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=host；现有测试=validate_rejects_overlapping_ordering_conjuncts（Err(InvalidPreferred)）；变红改动=return 改 InvalidFallback；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-053；后果=A；可达=编译期；现有测试=minix-boot 的 [BootModule; NR_BOOT_MODULES] 初始化与 BOOT_MODULE_IDENTITIES 长度在 12 时编译（kernel_info tests 大量建表）；变红改动=NR_BOOT_MODULES 改 13；已执行=未跑（编译期）；verdict=OK
- 覆盖表: 条目=R-054；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned（BUMP_SIZE==0x0200_0000 且 bump_base+bump_size<=dram+0x2000_0000）；变红改动=改 0x0100_0000；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=编译期；现有测试=const 断言本身、bootface_layout_constants_are_pinned（BUMP_BASE 表达式字面量）；变红改动=BUMP_BASE 改 DRAM_BASE+0x0400_0001；已执行=未跑（编译期）；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=编译期；现有测试=const 断言本身、bootface_layout_constants_are_pinned（BUMP_SIZE 值）；变红改动=BUMP_SIZE 改 0x0200_0001；已执行=未跑（编译期）；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=编译期；现有测试=const 断言本身、bootface_layout_constants_are_pinned（BUMP_BASE 与 KERN_PHYS_BASE）；变红改动=BUMP_BASE 改 DRAM_BASE+0x0020_0000；已执行=未跑（编译期）；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=编译期；现有测试=const 断言本身（目标构建时执行）；变红改动=上界 16*1024 改 8*1024；已执行=未跑（编译期）；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=编译期；现有测试=const 断言本身、minix-boot handoff 容量测试；变红改动=WIRE_MODULE_CAP 改 11；已执行=未跑（编译期）；verdict=OK
- 覆盖表: 条目=R-060；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned（KERN_SIZE==0x40_0000）、check-layout.sh L9、三份 .ld ASSERT；变红改动=改 0x20_0000；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=编译期；现有测试=无（const fn 在 test=false 的 bin 内构建固定名单）；变红改动=< 改 <= 后无宿主测试可区分（名单内名字均短于 16）；已执行=未跑；verdict=不适用(编译期断言；16 字节名恰好填满槽位不越界，更长由数组边界编译错误兜底，运行期无分歧路径)
- 覆盖表: 条目=R-062；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh 的 bad_sig_case（坏 magic 走 halt 臂）与 B1（合法表被消费）；变红改动=magic 比较改恒真；已执行=未跑（qemu）；verdict=OK
- 覆盖表: 条目=R-063；后果=A；可达=qemu；现有测试=无（module_table 恒为 12 槽，断言是防御性的）；变红改动=断言条件改 > NR_BOOT_MODULES；已执行=未跑；verdict=不适用(防御性断言，module_table 由固定 12 槽数组传入，条件恒真)
- 覆盖表: 条目=R-064；后果=A；可达=host+qemu；现有测试=module_dest_gate_rejects_kernel_overlap_and_overflow（判据）、test-kernel-image-riscv64-bootface.sh 正路径（接线）；变红改动=module_dest_ok 的 kern 区间对调；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh B1/B2 正路径、module_gate 源区间判据的宿主测试；变红改动=copy 长度改 len+1；已执行=未跑（qemu）；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh B1（名称落地后被内核 strict gate 对账）；变红改动=NAME_SLOT 拷贝改 8；已执行=未跑（qemu）；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh B1；变红改动=n 改 NAME_SLOT（尾部含 NUL）；已执行=未跑（qemu）；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=host+qemu；现有测试=dtb_bounded_* 六条宿主测试、test-kernel-image-riscv64-bootface.sh B1/B5/B7；变红改动=头部长度 40 改 8；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh B1/B5/B7（整块读取）；变红改动=fdt_total 改 40；已执行=未跑（qemu）；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=qemu（不可构造）；现有测试=无；Ch4 已登记已知限制（QEMU 递入前拒绝坏 FDT 容器）；变红改动=Err 臂改为继续 → 无路径可达；已执行=未跑；verdict=不适用(已知限制：坏 FDT 容器到不了该臂)
- 覆盖表: 条目=R-071；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh B5（坏 status → DTB memmap rejected）；变红改动=Err 臂改成继续；已执行=未跑（qemu）；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh B1（合法表）、B6（表落 bump 池）；变红改动=表指针改 table_pa+8；已执行=未跑（qemu）；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=qemu；现有测试=代码检查：run_self_boot 复用 fdt_total_u32，无第二次 header 读；变红改动=重新引入第二次 from_raw_parts 读；已执行=未跑；verdict=OK（注释与实现一致，无第二处读）
- 覆盖表: 条目=R-074；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（0x1000+0x1000 接受）；变红改动=end<=r_end 改 end<r_end；已执行=101（cargo test -p kernel-image --lib tests::in_memmap_range_accepts_contained_span）；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（0x1800+0x800 接受）；变红改动=区间端点改 r.base.0+r.len-1（把半开区间当闭区间）；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（0x1800+0x801 拒绝）；变红改动=end<=r_end 改 end<=r_end+1；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（0x1f00+0x101 拒绝）；变红改动=end<=r_end 改 end<=r_end+1；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end（0x1f00+0x200 拒绝）；变红改动=end<=r_end 改 end<=r_end+0x100；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end（0x0f00+0x200 拒绝）；变红改动=pa>=r.base.0 改 pa.saturating_add(len)>=r.base.0；已执行=101（同一测试）；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=in_memmap_range_rejects_overflowing_span（u64::MAX-3+8 拒绝）；变红改动=checked_add 改 saturating_add；已执行=101（同一测试）；verdict=OK
- 自评: 宿主套件本轮实测全绿：kernel-image 25、minix-boot 274、minix-elf 28、minix-arch 298（runtime-window）、minix-kernel 880（mock，8 ignored 均有具体忽略理由）；5 条 A/B 变异全部变红（exit 101）。

SUBAGENT WORK END
