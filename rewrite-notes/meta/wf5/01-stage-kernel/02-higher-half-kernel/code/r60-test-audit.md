<!-- wf5 {"body_sha": "fb2c3683e33fc9345a0dc4793c2956d9000cac0cd9d6eb69cfa9cbab188b5db8", "commit": "415fb4cfb7ba8d70612778524e1a0622540a8117", "dispatch": "ses_wf502highecode60testab707eeb1c5f3", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r60-d50df63d/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r60-d50df63d/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r60", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.4, body-ch12:§2.5
- §Ch1. 核心抽象 OK — §02-design.v4, §Ch1. 核心抽象, body-ch12:§1.2
- §Ch2. 四条不变量 OK — §02-design.v4, §Ch2. 四条不变量, fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — §02-design.v4, §Ch3. 决策清单, fact:fact#F1, fact:fact#F2, fact:fact#F4, body-ch12:§2.2, body-ch12:§2.3
- §Ch4. 衔接声明 OK — §02-design.v4, §Ch4. 衔接声明, body-ch12:§1.3, body-ch12:§2.2

## Probes
CE-01: PASS — evidence: 表：failures=[]（未列 CE-01 失败）
CE-02: PASS — evidence: 表：warnings 含 CE-02、failures=[]（报告级，非本角色轴）
CE-03: PASS — evidence: 表：failures=[]（未列 CE-03 失败）
CE-04: PASS — evidence: 表：failures=[]（未列 CE-04 失败）
CE-05: PASS — evidence: 表：warnings 含 CE-05、failures=[]（报告级）
CE-06: PASS — evidence: 表：warnings 含 CE-06、failures=[]（报告级）
CE-07: PASS — evidence: 表：failures=[]（未列 CE-07 失败）
CE-08: PASS — evidence: 表："CE-08": "REPORT"、failures=[]；本报告以覆盖表与 8 条已执行变异判它
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=四处 HugePages 实现旁 const 断言 huge_page_layout_is_static（arch/src/arch/paging.rs、x86_64/arm64/riscv64 paging.rs）+ page_size_tests::detect_reports_the_mock_platform_facts；变红改动=MockPaging::HUGE_PAGE_SIZES 删去 MIB_2 → const 断言编译失败；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=同 R-001 的 const 断言 + detect_reports_the_mock_platform_facts 的 preferred().size()==GIB_1；变红改动=MockPaging::HUGE_PAGE_SIZE 改 KIB_4 → const 断言与 detect 测试红；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=同 R-001 的 const 断言 + detect_reports_the_mock_platform_facts 的 fallback().size()==MIB_2；变红改动=MockPaging::FALLBACK_HUGE_PAGE_SIZE 改 GIB_1 → 红；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=无（文档注释行）；变红改动=不适用（注释无可执行行为）；已执行=不适用；verdict=不适用（注释；其描述的 split_huge 默认契约由 R-005 的测试钉住）
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=page_size_tests::default_split_huge_reports_not_supported（assert err()==Some(NotSupported)）；变红改动=默认 split_huge 改 Ok(false) → 红；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=validate_rejects_zero_phys_addr_limit、detect_rejects_untrusted_phys_addr_limit；变红改动=validate 删零上界检查 → 两测试红；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=page_size_tests::named_sizes_have_their_byte_values（KIB_4.bytes()==4096）；变红改动=KIB_4 改 Self(2048)；已执行=exit 101（7 个测试红，含该测；定向复跑 1 failed）；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=page_size_tests::named_sizes_have_their_byte_values（MIB_2==1<<21）；变红改动=MIB_2 改 1<<20；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=page_size_tests::named_sizes_have_their_byte_values（GIB_1==1<<30）；变红改动=GIB_1 改 1<<20；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(0)==None）；变红改动=下界改 bytes>=0 且幂次判据改 count_ones()<=1；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（2048→None）；变红改动=下界 4096→1024；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（3000→None）；变红改动=幂次判据改 bytes%2==0；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（4095→None）；变红改动=下界 4096→4095 且去幂次判据；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（6144→None）；变红改动=去幂次判据；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（4096→Some(KIB_4)）；变红改动=下界改 bytes>4096；已执行=exit 101（17 个测试红，含该测）；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（8192→Some(PageSize(8192))）；变红改动=try_from_bytes 对 8192 返回 KIB_4；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（detect::<MockBootArch>().unwrap()）；变红改动=detect 对坏事实改 panic/返回 Err；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（base_page_size()==KIB_4）；变红改动=MockPaging::PAGE_SIZE 改 8192；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（phys_addr_limit()==1<<52）；变红改动=MockPaging::phys_addr_limit 改 1<<48；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred().size()==GIB_1）；变红改动=HUGE_PAGE_SIZE 改 MIB_2；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred().supported()）；变红改动=supports_huge_page 恒 false；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback().size()==MIB_2）；变红改动=FALLBACK_HUGE_PAGE_SIZE 改 GIB_1；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback().supported()）；变红改动=supports_huge_page 恒 false；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（validate()==Ok(())）；变红改动=validate 对合法上界返回 Err；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=detect_rejects_untrusted_phys_addr_limit（err()==Some(InvalidPhysAddrLimit)）；变红改动=detect 忽略 phys_addr_limit 错误（unwrap_or(0x1000)）；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_from_usize(size.bytes())==Some(size)）；变红改动=try_from_usize 恒返回 None；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_as_usize()==Some(bytes)）；变红改动=try_as_usize 恒返回 None；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_from_usize(0)==None）；变红改动=接受 0；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=validate_rejects_zero_phys_addr_limit（validate()==Err(InvalidPhysAddrLimit)）；变红改动=validate 恒 Ok；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=validate_rejects_zero_phys_addr_limit（Err(InvalidPhysAddrLimit)）；变红改动=validate 返回别的错误/Ok；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions（fallback 不在声明表 → false）；变红改动=结果式去掉 fallback_listed；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions（preferred 不在声明表 → false）；变红改动=结果式去掉 preferred_listed；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions（fallback==基页 → false）；变红改动=fallback>KIB_4 改 >=；已执行=exit 101（该测红）；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions（preferred==fallback → false）；变红改动=preferred>fallback 改 >=；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions（preferred<fallback → false）；变红改动=preferred>fallback 改 !=；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=page_size_tests::default_split_huge_reports_not_supported；变红改动=默认 split_huge 改 Ok(false)；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-037；后果=B；可达=host；现有测试=bad_base_arch::detect_rejects_non_page_size_base（PAGE_SIZE=3000 使 detect 返回 InvalidBasePageSize）；变红改动=PAGE_SIZE 改 4096；已执行=exit 101（该测红）；verdict=OK
- 覆盖表: 条目=R-038；后果=A；可达=host；现有测试=无（BadBaseArch 夹具方法，唯一消费测试在读取 PAGE_SIZE 后即返回）；变红改动=不适用（夹具转发）；已执行=不适用；verdict=不适用（测试脚手架，无独立行为）
- 覆盖表: 条目=R-039；后果=A；可达=host；现有测试=无（同上）；变红改动=不适用；已执行=不适用；verdict=不适用（测试脚手架）
- 覆盖表: 条目=R-040；后果=A；可达=host；现有测试=无（同上）；变红改动=不适用；已执行=不适用；verdict=不适用（测试脚手架）
- 覆盖表: 条目=R-041；后果=A；可达=host；现有测试=无（同上）；变红改动=不适用；已执行=不适用；verdict=不适用（测试脚手架）
- 覆盖表: 条目=R-042；后果=B；可达=host；现有测试=无（夹具常量，唯一消费测试在读取前已返回 InvalidBasePageSize）；变红改动=不适用（夹具）；已执行=不适用；verdict=不适用（测试脚手架常量）
- 覆盖表: 条目=R-043；后果=B；可达=host；现有测试=无（同上）；变红改动=不适用；已执行=不适用；verdict=不适用（测试脚手架常量）
- 覆盖表: 条目=R-044；后果=B；可达=host；现有测试=无（同上）；变红改动=不适用；已执行=不适用；verdict=不适用（测试脚手架常量）
- 覆盖表: 条目=R-045；后果=A；可达=host；现有测试=bad_base_arch::detect_rejects_non_page_size_base（err()==Some(InvalidBasePageSize)）；变红改动=见 R-037；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-046；后果=A；可达=qemu（交叉构建）；现有测试=编译期 const 断言 NR_BOOT_MODULES==12（bootface.rs）+ minix-boot 274 passed 的 MODULE_NAMES 类型长度；变红改动=NR_BOOT_MODULES 改 13 → 镜像构建编译失败；已执行=未跑（交叉构建）；verdict=OK
- 覆盖表: 条目=R-047；后果=B；可达=host；现有测试=kernel_image_gates::tests::bootface_layout_constants_are_pinned（include_str! 对 bootface_a64.rs 的 BUMP_SIZE 断言 ==0x0200_0000）；变红改动=BUMP_SIZE 改 0x0100_0000；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=qemu（交叉构建）；现有测试=编译期 const 断言（且 BUMP_BASE 被 bootface_layout_constants_are_pinned 钉住）；变红改动=BUMP_BASE 改非页对齐值；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-049；后果=A；可达=qemu（交叉构建）；现有测试=编译期 const 断言；变红改动=BUMP_SIZE 改非页对齐值；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=qemu（交叉构建）；现有测试=编译期 const 断言（三个字面量由宿主 bootface_layout_constants_are_pinned 钉住）；变红改动=BUMP_BASE 改 0x4040_0000 → 编译失败；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=qemu（交叉构建）；现有测试=编译期 const 断言（BootStorage<=16 KiB）；变红改动=BootStorage 扩到 >16 KiB；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=qemu（交叉构建）；现有测试=编译期 const 断言（WIRE_MODULE_CAP>=NR_BOOT_MODULES）；变红改动=WIRE_MODULE_CAP 改 8；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-053；后果=B；可达=host；现有测试=kernel_image_gates::tests::bootface_layout_constants_are_pinned（KERN_SIZE==0x40_0000）与 check-layout.sh L9（CI kernel-layout-assertions 跑）；变红改动=KERN_SIZE 改 0x20_0000；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-054；后果=A；可达=qemu（交叉构建）；现有测试=const 求值 name_slot 的 assert（NAME_POOL 在编译期建立）；变红改动=MODULE_NAMES 某名 ≥16 字节；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=qemu；现有测试=qemu-tests/test-kernel-image-riscv64-bootface.sh（chosen 注入表 magic 闸）+ gates::boot_table_addr_requires_alignment_and_containment（地址先验）；变红改动=table_magic_ok 恒 true；已执行=未跑（qemu）；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=qemu；现有测试=QEMU 自举启动（fill_modules 固定 NR_BOOT_MODULES 槽）；变红改动=断言上界改 > NR_BOOT_MODULES；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=qemu；现有测试=gates::module_dest_gate_rejects_kernel_overlap_and_overflow（谓词本身，host）+ QEMU 自举；变红改动=module_dest_ok 去页跨度乘 BUMP_PAGE_SIZE；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=qemu；现有测试=QEMU 自举启动的 12 模块拷贝（test-kernel-image-riscv64-bootface.sh / test-smp-aps-aarch64.sh）；变红改动=拷贝长度改 len+1；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=qemu；现有测试=同 R-058 的自举启动；变红改动=名字拷贝长度改 NAME_SLOT+1；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=qemu；现有测试=同 R-058（NAME_POOL 全 ASCII 字面量）；变红改动=name_slot 允许非 UTF-8 字节；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=qemu；现有测试=gates::dtb_bounded 系列（host）+ QEMU 自举 DTB 读取；变红改动=去掉 dtb_bounded 前置；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=qemu；现有测试=同 R-061（整块长度已由 dtb_bounded 与 fdt_layout::validate 验）；变红改动=fdt_total 用 u32 截断值无关（已同源）；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-063；后果=A；可达=qemu；现有测试=无失败路径测试；前置 fdt_layout::validate 拒绝坏容器，坏 FDT 由 QEMU 递入前拒绝（Ch4 已登记已知限制）；变红改动=fdt_layout::validate 结果被忽略；已执行=未跑；verdict=OK（失败臂不可由合法固件输入构造；限制已登记）
- 覆盖表: 条目=R-064；后果=A；可达=qemu；现有测试=minix-boot 的 DtbMemoryMap 负例（缺 /memory、坏 status、reserved 缺字段等，274 passed）；变红改动=collect_owned 的错误吞成空表；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=qemu；现有测试=同 R-055（select_boot_table + magic 闸）；变红改动=去 magic 闸直接解引用；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=qemu；现有测试=BUMP_BASE/BUMP_SIZE 的宿主 pin（bootface_layout_constants_are_pinned）+ const 断言；变红改动=bump_start 改 > bump_end；已执行=未跑；verdict=OK（构造常量保证不可达）
- 覆盖表: 条目=R-067；后果=A；可达=qemu；现有测试=KERN_SIZE>0 的 const 断言与宿主 pin；变红改动=kern span 端点对调；已执行=未跑；verdict=OK（构造常量保证不可达）
- 覆盖表: 条目=R-068；后果=A；可达=qemu；现有测试=无（注释行）；变红改动=不适用（注释）；已执行=不适用；verdict=不适用（注释；描述的“复用已读长度”由 R-062 的整块读取体现）
- 覆盖表: 条目=R-069；后果=A；可达=host；现有测试=gates::tests::in_memmap_range_accepts_contained_span（0x1000+0x1000 在 [0x1000,0x2000)）；变红改动=end<=r_end 改 end<r_end；已执行=exit 101（该测红）；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=host；现有测试=同 R-069（0x1800+0x800）；变红改动=同 R-069；已执行=exit 101（与 R-069 同测）；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（!0x1800+0x801）；变红改动=去掉 end<=r_end 检查；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=host；现有测试=同 R-071（!0x1f00+0x101）；变红改动=同 R-071；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end（!0x1f00+0x200）；变红改动=去掉 end<=r_end；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end（!0x0f00+0x200）；变红改动=去掉 pa>=r.base 检查；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=host；现有测试=in_memmap_range_rejects_overflowing_span（map [0,u64::MAX]、pa=u64::MAX-3、len=8）；变红改动=pa.checked_add 改 saturating_add；已执行=exit 101（该测红）；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=in_memmap_range_rejects_overflowing_span（wrap 表 [u64::MAX-1,+4]、pa=u64::MAX-1、len=1）；变红改动=区间端 checked_add 改 saturating_add；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_below_the_kernel（dtb_pa==dram_base 恰相等）；变红改动=dtb_pa>=dram_base 改 >；已执行=exit 101（该测红）；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_above_the_kernel（与内核不相交的上方区间）；变红改动=内核相交判据只留 end<=kern_phys_base；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=dtb_bounded_rejects_a_span_past_dram_end（end 越 dram_end 一页）；变红改动=去掉 end<=dram_end；已执行=未跑；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=dtb_bounded_rejects_an_overlap_at_the_kernel_boundary（end 恰达 kern_phys_base 接受、再多一字节拒绝）；变红改动=end<=kern_phys_base 改 <；已执行=exit 101（该测红）；verdict=OK
- 变异: kernel-image/src/gates.rs（R-069/R-075/R-077/R-080）与 arch/src/arch/paging_ext.rs（R-007/R-015/R-033/R-037）共八条人工变异，每条都让对应宿主测试变红（exit 101）；基线 kernel-image 26 passed、minix-arch 299 passed（--features runtime-window）、minix-elf 23 passed、minix-boot 274 passed；变异副本已全部还原（diff 与仓库原文一致）。

SUBAGENT WORK END
