<!-- wf5 {"body_sha": "f4d2f7fc9eed65acbf81612398aadba88891df5ee0bebf7972e545616508648f", "commit": "5b64a9f863bca01249a46b107c223a5202aed448", "dispatch": "ses_wf502highecode58testace49376e45df", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r58-72c57143/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r58-72c57143/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r58", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P3] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — 冗余：`os/arch/src/arch/paging_ext.rs:535` 的 `let _: Result<BootPageSupport<BadBaseArch>, _> = detect_boot_page_support();` 丢弃结果、只作类型标注，下一行又用 turbofish 重调一次，与本设计开头「测试模块不保留未使用导入、别名假用」的声明矛盾。 — 最小修法：删掉第 535 行（错误臂已由 536–539 的断言覆盖）。 — 依据: §Ch2. 四条不变量
- [P3] §Ch2. 四条不变量 — 完备性：页大小文字量没有与唯一常量 `minix_boot::BUMP_PAGE_SIZE` 对账——`os/kernel/src/boot_alloc.rs:146` 写死 `write_bytes(pa as *mut u64, 0, 512)`（512×8 是手算的 4 KiB），`os/kernel-image/src/bootface_common.rs:219/234/427` 写死 `4096`；把 512 改成 511 或把 `BUMP_PAGE_SIZE` 改成 8192，宿主测试全绿（bootface_a64 的两个取模 const 断言仍成立），页表页尾不会被清零、模块页与 PT bump 区间会算错一半。 — 最小修法：三处改读 `minix_boot::BUMP_PAGE_SIZE`，或加 `const _: () = assert!(minix_boot::BUMP_PAGE_SIZE == 4096);` 并把这两处 `#[cfg(not(test))]`/常量算术臂写进 Ch2 的已知限制句。 — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§2.2A 两段式布局：unpaged 段与高半段
- [P3] §Ch4. 衔接声明 — 测试自身正确性：`kmain_verify`（os/kernel/src/lib.rs:2207）的 SP 断言只有 `sp >= kern_virt_base` 与 16 字节对齐，注释却声称「Stack pointer is at a high virtual address (kern_stack_top was used)」；x86 入口 SP 是栈顶减 24（`push 0` + `sub rsp,8` + `call`），aarch64/riscv64 是栈顶本身，在 x86 的 `mov rsp, {stktop}` 后加一条 `sub rsp, 0x1000` 仍是高地址且 16 对齐，`test-higher-half` 照样 PASS。 — 最小修法：在 `kmain_verify` 里按架构断言等式（x86_64: `sp + 24 == kernel_info.kern_stack_top().0`；aarch64/riscv64: `sp == kernel_info.kern_stack_top().0`），或把「只验方向与对齐」登记为已知限制。 — 依据: §Ch2. 四条不变量, §Ch4. 衔接声明

变异: os/kernel-image/src/gates.rs:in_memmap_range + 把包含判据 `end <= r_end` 改成 `end < r_end`（M5），`in_memmap_range_accepts_contained_span` 立刻变红（rc=101），证明该测试真的在断言区间闭合性。

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, body-ch12:§2.4
- §Ch1. 核心抽象 OK — 对照 §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F1, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 对照 §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 对照 §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F2, fact:fact#F3, body-ch12:§2.3, body-ch12:§2.7
- §Ch4. 衔接声明 OK — 对照 §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§1.3, body-ch12:§2.2A 两段式布局：unpaged 段与高半段

## Probes

- CE-01: PASS — evidence: 表：CE-08=REPORT, failures=[], warnings=[CE-02, CE-05, CE-06, CE-08], freeze_failures=[]（引擎机械层结果，本轮未重跑 code-excellence 工具）
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=四个 HugePages 实现旁的 const 断言 huge_page_layout_is_static（Riscv64Paging/X86_64Paging/AArch64Paging/MockPaging）加宿主 detect_reports_the_mock_platform_facts 钉 MockPaging::HUGE_PAGE_SIZE=GIB_1；变红改动=MockPaging::HUGE_PAGE_SIZE 改为未列出的尺寸, const 断言编译失败；已执行=未跑（编译期）；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=同一组 const 断言加 detect_reports_the_mock_platform_facts 钉 MockPaging::HUGE_PAGE_SIZE=GIB_1；变红改动=MockPaging::HUGE_PAGE_SIZE 改为 MIB_2 之外的未列出值；已执行=未跑（编译期）；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=同一组 const 断言加 detect_reports_the_mock_platform_facts 钉 MockPaging::FALLBACK_HUGE_PAGE_SIZE=MIB_2；变红改动=MockPaging::FALLBACK_HUGE_PAGE_SIZE 改为 KIB_4, const 断言编译失败；已执行=未跑（编译期）；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported（assert_eq!(p.split_huge(VirBytes(0x2000)).err(), Some(PageTableError::NotSupported))）；变红改动=默认实现改返回 Ok(false)（M1）；已执行=101（M1）；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported 断言错误值恰为 NotSupported；变红改动=默认实现改返回 Ok(false)（M1）；已执行=101（M1）；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=validate_rejects_zero_phys_addr_limit（from_parts 注入 phys_addr_limit=0, assert_eq!(validate(), Err(InvalidPhysAddrLimit))）；变红改动=`if self.phys_addr_limit == 0` 改为 `if false`（M2）；已执行=101（M2）；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（assert_eq!(PageSize::KIB_4.bytes(), 4096)）；变红改动=KIB_4 改为 2048；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（assert_eq!(PageSize::MIB_2.bytes(), 1 << 21)）；变红改动=MIB_2 改为 1 << 20；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（assert_eq!(PageSize::GIB_1.bytes(), 1 << 30)）；变红改动=GIB_1 改为 1 << 29；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(0)==None）；变红改动=`bytes >= 4096` 改为 `bytes > 0`；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(2048)==None）；变红改动=下界改为 `bytes >= 2048`；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(3000)==None）；变红改动=去掉 is_power_of_two；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(4095)==None）；变红改动=下界改为 `bytes >= 4095`；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(6144)==None）；变红改动=去掉 is_power_of_two；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(4096)==Some(KIB_4)）；变红改动=下界改为 `bytes > 4096`；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(8192)==Some(PageSize(8192))）；变红改动=只接受三个具名尺寸；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（detect_boot_page_support::<MockBootArch>().unwrap()）；变红改动=detect 返回 Err；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（assert_eq!(base_page_size(), KIB_4)）；变红改动=base 改读 HUGE_PAGE_SIZE；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（assert_eq!(phys_addr_limit(), 1<<52)）；变红改动=phys 上限改为常量 1<<32；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（assert_eq!(preferred().size(), GIB_1)）；变红改动=preferred 用 FALLBACK_HUGE_PAGE_SIZE 回答（M3）；已执行=101（M3）；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（assert!(preferred().supported())）；变红改动=supported 恒 false；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（assert_eq!(fallback().size(), MIB_2)）；变红改动=fallback 用 HUGE_PAGE_SIZE 回答；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（assert!(fallback().supported())）；变红改动=supported 恒 false；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（assert_eq!(validate(), Ok(()))）；变红改动=validate 对非零上限也返回 Err；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=detect_rejects_untrusted_phys_addr_limit（注入 phys 上限失败, assert_eq!(result.err(), Some(InvalidPhysAddrLimit))）；变红改动=unwrap_or(1<<52) 吞掉失败（M4）；已执行=101（M4）；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_from_usize(bytes as usize)==Some(size)）；变红改动=try_from_usize 去掉下界；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_as_usize()==Some(bytes as usize)）；变红改动=try_as_usize 恒 Some；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_from_usize(0)==None）；变红改动=下界改为 `bytes >= 0`；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=validate_rejects_zero_phys_addr_limit（assert_eq!(support.validate(), Err(InvalidPhysAddrLimit))）；变红改动=`if false`（M2）；已执行=101（M2）；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=validate_rejects_zero_phys_addr_limit 断言错误变体恰为 InvalidPhysAddrLimit；变红改动=返回 InvalidBasePageSize（M2 的另一形态）；已执行=101（M2）；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions（fallback 不在列表 → false）；变红改动=去掉 fallback_listed 条件；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions（preferred 不在列表 → false）；变红改动=去掉 preferred_listed 条件；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions（fallback==KIB_4 → false）；变红改动=去掉 fallback>KIB_4 条件；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions（preferred==fallback → false）；变红改动=把 > 改成 >=；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions（preferred<fallback → false）；变红改动=把 preferred>fallback 改成 preferred!=fallback；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported（assert_eq!(...err(), Some(NotSupported))）；变红改动=默认实现改返回 Ok(false)（M1）；已执行=101（M1）；verdict=OK
- 覆盖表: 条目=R-037；后果=B；可达=host；现有测试=detect_rejects_non_page_size_base（BadBasePaging::PAGE_SIZE=3000, assert_eq!(err, InvalidBasePageSize)）；变红改动=PAGE_SIZE 改为 4096；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-038；后果=A；可达=host；现有测试=无（BadBasePaging 的 Paging 转发样板, 测试路径只读 PAGE_SIZE/phys_addr_limit）；变红改动=无（无调用者）；已执行=未跑；verdict=不适用（测试替身样板, 无独立可测行为）
- 覆盖表: 条目=R-039；后果=A；可达=host；现有测试=无（同上, unsafe fn destroy 转发）；变红改动=无（无调用者）；已执行=未跑；verdict=不适用（测试替身样板, 无独立可测行为）
- 覆盖表: 条目=R-040；后果=A；可达=host；现有测试=无（同上, unsafe fn flush_tlb 转发）；变红改动=无（无调用者）；已执行=未跑；verdict=不适用（测试替身样板, 无独立可测行为）
- 覆盖表: 条目=R-041；后果=A；可达=host；现有测试=无（同上, unsafe fn flush_tlb_addr 转发）；变红改动=无（无调用者）；已执行=未跑；verdict=不适用（测试替身样板, 无独立可测行为）
- 覆盖表: 条目=R-042；后果=B；可达=host；现有测试=无（BadBasePaging 的 HUGE_PAGE_SIZES, detect 在 try_from_usize(3000) 处提前返回）；变红改动=无（常量不被读取）；已执行=未跑；verdict=不适用（测试替身常量, 非 wire 契约）
- 覆盖表: 条目=R-043；后果=B；可达=host；现有测试=无（BadBasePaging 的 HUGE_PAGE_SIZE, 同上不可达）；变红改动=无（常量不被读取）；已执行=未跑；verdict=不适用（测试替身常量, 非 wire 契约）
- 覆盖表: 条目=R-044；后果=B；可达=host；现有测试=无（BadBasePaging 的 FALLBACK_HUGE_PAGE_SIZE, 同上不可达）；变红改动=无（常量不被读取）；已执行=未跑；verdict=不适用（测试替身常量, 非 wire 契约）
- 覆盖表: 条目=R-045；后果=A；可达=host；现有测试=detect_rejects_non_page_size_base（assert_eq!(detect_boot_page_support::<BadBaseArch>().err(), Some(InvalidBasePageSize))）；变红改动=错误映射改为 InvalidPhysAddrLimit；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-046；后果=A；可达=qemu；现有测试=宿主 minix-types 的 assert_eq!(NR_BOOT_MODULES, 12)（os/libs/minix-types/src/types/com.rs:346）加 globals.rs:382 的 const 等式, bootface.rs:79 在 riscv64 构建期再兜底；变红改动=NR_BOOT_MODULES 改为 11；已执行=未跑（编译期）；verdict=OK
- 覆盖表: 条目=R-047；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned（numeric(a64, "const BUMP_SIZE")==0x0200_0000）；变红改动=BUMP_SIZE 改为 0x0100_0000（M9）；已执行=101（M9）；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=qemu；现有测试=编译期 const 断言（aarch64 目标构建求值, 宿主不编译 bootface_a64）：BUMP_BASE % BUMP_PAGE_SIZE == 0；变红改动=BUMP_BASE 改为 DRAM_BASE + 0x0400_0001；已执行=未跑（本轮无交叉构建）；verdict=OK
- 覆盖表: 条目=R-049；后果=A；可达=qemu；现有测试=编译期 const 断言：BUMP_SIZE % BUMP_PAGE_SIZE == 0；变红改动=BUMP_SIZE 改为 0x0200_0001；已执行=未跑（本轮无交叉构建）；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=qemu；现有测试=编译期 const 断言：KERN_PHYS_BASE + KERN_SIZE <= BUMP_BASE；变红改动=BUMP_BASE 改为 DRAM_BASE + 0x0400_0000 以下（如 +0x0200_0000）；已执行=未跑（本轮无交叉构建）；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=qemu；现有测试=编译期 const 断言：size_of::<BootStorage>() <= 16 KiB（aarch64/riscv64 目标构建求值）；变红改动=上限改为 8 KiB；已执行=未跑（本轮无交叉构建）；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=qemu；现有测试=编译期 const 断言：WIRE_MODULE_CAP >= NR_BOOT_MODULES 加 globals.rs:382 的相等断言；变红改动=WIRE_MODULE_CAP 降到 11；已执行=未跑（编译期）；verdict=OK
- 覆盖表: 条目=R-053；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned（KERN_SIZE==0x40_0000 且三份 .ld 的 ASSERT 上界同值）；变红改动=KERN_SIZE 改为 0x60_0000（M8）；已执行=101（M8）；verdict=OK
- 覆盖表: 条目=R-054；后果=A；可达=qemu；现有测试=编译期 name_slot 长度断言（NAME_POOL 由 MODULE_NAMES 派生, 超长即编译失败）；变红改动=NAME_SLOT 改为 8；已执行=未跑（编译期）；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh 的 bad-sig 负例走 table_magic_ok 的 false 臂, 正例走 true 臂, 宿主 dtb_magic_is_pinned 钉 magic 常量；变红改动=比较值改为错误 magic；已执行=未跑（无 QEMU 腿）；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=qemu；现有测试=无（place_modules 的 module_table.len() 断言, 由 fill_modules 契约与 WIRE_MODULE_CAP>=NR_BOOT_MODULES 的 const 断言保证）；变红改动=无（违反输入不可构造）；已执行=未跑；verdict=不适用（防御性断言, 前提由 const 断言与回调契约保证）
- 覆盖表: 条目=R-057；后果=A；可达=host；现有测试=module_dest_gate_rejects_kernel_overlap_and_overflow（纯函数 module_dest_ok 的四个断言）加 qemu 正例执行外层 assert；变红改动=去掉 dest>=kern_end 臂；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh 正例（12 模块拷贝后内核继续启动）；变红改动=拷贝长度改为 len-1；已执行=未跑（无 QEMU 腿）；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=qemu；现有测试=同正例（模块页尾部清零后内核继续启动）；变红改动=清零长度改为 0；已执行=未跑（无 QEMU 腿）；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=qemu；现有测试=同正例加接收侧严格模块名校验（名字错会 panic）；变红改动=名字拷贝长度改为 NAME_SLOT-1 且不改 NUL；已执行=未跑（无 QEMU 腿）；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh 正例（DTB 解析成功）加宿主 dtb_bounded 负例（header 越界/溢出, 见 R-077 至 R-080 的测试）；变红改动=头长度改为 41；已执行=未跑（无 QEMU 腿）；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=qemu；现有测试=同正例加宿主 dtb_bounded 的 blob 越界负例（dtb_bounded_rejects_a_span_past_dram_end）；变红改动=用 dtb_pa 之外的地址构造切片；已执行=未跑（无 QEMU 腿）；verdict=OK
- 覆盖表: 条目=R-063；后果=A；可达=qemu；现有测试=无（fdt::Fdt::new 的 Err 臂, 坏 FDT 容器由 QEMU 在递入前拒绝, 设计 Ch4 末句已登记为已知限制）；变红改动=坏容器递入；已执行=未跑；verdict=不适用（已知限制, 无 QEMU 负例可造）
- 覆盖表: 条目=R-064；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh 的 bad-memory 负例命中该 Err 臂, 另有 minix-boot 宿主负例覆盖 DtbMemoryMap 的 Err 生产；变红改动=Err 臂改为继续；已执行=未跑（无 QEMU 腿）；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh 正例（表指针过了 magic/bound 闸后读取）；变红改动=去掉 magic 闸；已执行=未跑（无 QEMU 腿）；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=qemu；现有测试=正例执行 expect（bump 常量区间非倒序, 不触发 panic）；变红改动=bump_start/bump_end 对调；已执行=未跑（无 QEMU 腿）；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=qemu；现有测试=正例执行 expect（kern 区间 start+KERN_SIZE 非倒序）；变红改动=KERN_SIZE 改为 u64::MAX；已执行=未跑（无 QEMU 腿）；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=qemu；现有测试=无（注释行, 说明复用已读 fdt_total 不再二次读头）；变红改动=无（注释）；已执行=未跑；verdict=不适用（注释, 行为由 R-062 的 qemu 正例覆盖）
- 覆盖表: 条目=R-069；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（0x1000+0x1000 在区间内）；变红改动=改成 pa > r.base；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（0x1800+0x800 恰好到末端）；变红改动=end <= r_end 改为 end < r_end（M5）；已执行=101（M5）；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（0x1800+0x801 越界一字节被拒）；变红改动=end <= r_end 改为 end <= r_end+1；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（0x1f00+0x101 越界被拒）；变红改动=去掉上界比较；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end（0x1f00+0x200 越过区间尾）；变红改动=end <= r_end 改为 end < r_end+0x1000；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end（0x0f00+0x200 起点在区间前）；变红改动=去掉 pa >= r.base 条件；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=host；现有测试=in_memmap_range_rejects_overflowing_span（u64::MAX-3 + 8 溢出被拒）；变红改动=checked_add 改为 wrapping_add；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=in_memmap_range_rejects_overflowing_span（wrap 区间 u64::MAX-1 + 1）；变红改动=checked_add 改为 wrapping_add（M6）；已执行=101（M6）；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_below_the_kernel（DTB 结束恰好等于 kern 基址被接受）；变红改动=去掉 end <= kern_phys_base 臂（M7）；已执行=101（M7）；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_above_the_kernel（DTB 起点在 kern 之后被接受）；变红改动=去掉 dtb_pa >= kend 臂；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=dtb_bounded_rejects_a_span_past_dram_end（0x5fff_f000+0x2000 越过 DRAM 上界）；变红改动=去掉 end <= dram_end；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=dtb_bounded_rejects_an_overlap_at_the_kernel_boundary（0x4fff_f000+0x1000 贴内核基址被接受, 0x4fff_f800+0x1000 重叠被拒）；变红改动=重叠判据改为 `end < kern_phys_base`；已执行=未跑；verdict=OK
- 未读懂处: 无
SUBAGENT WORK END
