<!-- wf5 {"body_sha": "cba22ccadff1348c8870a063ccf21ba246583df15575e4116c859ad9970b5c50", "commit": "509e3a1add5de98f0a234df01feaa02cf9b78499", "dispatch": "ses_wf502highecode38testa48ff5334c11a", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r38-3e718f23/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r38-3e718f23/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r38", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §Ch2. 四条不变量 — 完备性：[dtb_bounded](os/kernel-image/src/gates.rs) 的注释与设计都写明内核区间加法溢出时必须拒绝，但现有 25 条 kernel_image_gates 测试只覆盖 DTB 侧加法溢出、DRAM 边界与内核交叠，没有抵达 `kern_phys_base.checked_add(kern_size)` 返回 `None` 的路径；在 audit/os 副本把该表达式改为 `.map_or(true, ...)` 后 `cargo test -q -p kernel-image --lib` 仍 25/25 通过（MUT_EXIT=0） — 在 `os/kernel-image/src/gates.rs` 的 `dtb_bounded` 测试中补一条内核跨度溢出负例，例如 `assert!(!dtb_bounded(0x5000_0000, 0x1000, 0x4000_0000, 0x6000_0000, u64::MAX - 0x10, 0x100));`，使 `kern_phys_base.checked_add(kern_size)` 为 `None` 时断言返回 false — 依据: §Ch2. 四条不变量

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照: body-ch12:§2, fact:fact#F1, fact:fact#F3
- §Ch1. 核心抽象 OK — 对照: body-ch12:§1, body-ch12:§1.2, fact:fact#F1
- §Ch2. 四条不变量 OPEN — 依据: §Ch2. 四条不变量
- §Ch3. 决策清单 RESOLVED — F-e762c3ed7719 — "跨镜像续游标，不重发页"
- §Ch4. 衔接声明 OK — 对照: body-ch12:§1.3, fact:fact#F2

## Probes
CE-01: PASS — evidence: 表：入口仓 code-excellence 机械表 failures=[]；代码集 12 个 os/**/*.rs
变异: 核对范围覆盖必读的 paging_ext、kernel-image 布局与自举闸门、boot_alloc、higher_half、KernelInfo 与 minix-elf；实跑 M1–M18 变异语料（M1 boot_alloc 守卫→false=101，M2 InvalidFallback→Ok=101，M3 boot_table_addr 去对齐=101，M4 dtb_bounded 内核边界<=→< =101，M5 try_from_bytes 去2幂=101，M6 module_table_ok >=→> =101，M7 in_memmap_range 去 checked_add=101，M8 BUMP_SIZE 0x0200_0000→0x0100_0000=101，M9 KERN_SIZE 0x40_0000→0x20_0000=101，M11b KIB_4=4095=101，M12b try_as_usize→None=101，M13 base 页分支→false=101，M14 InvalidPreferred→Ok=101，M15 物理上界错误变体=101，M17 in_memmap 端点 <=→< =101，M18 module_gate 名字比较→false=101；M10 dtb_bounded 内核 checked_add 溢出臂→map_or(true)=0）
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=test_mock_huge_pages_capability 断言 MockPaging::HUGE_PAGE_SIZES==[GIB_1,MIB_2]；变红改动=从 MockPaging::HUGE_PAGE_SIZES 去掉 MIB_2；已执行=0；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 preferred().size()==GIB_1 且 supported()；变红改动=HUGE_PAGE_SIZE 改 MIB_2 使 detect validate 失败；已执行=0；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 fallback().size()==MIB_2 且 supported()；变红改动=FALLBACK_HUGE_PAGE_SIZE 改 GIB_1；已执行=0；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported 覆盖默认 Err(NotSupported) 行为；变红改动=默认 split_huge 改返回 Ok(false)；已执行=0；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported 断言 err()==Some(NotSupported)；变红改动=默认 split_huge 改返回 Ok(false)；已执行=0；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 wrong_base 断言 InvalidBasePageSize；变红改动=M13 把 base 页不匹配分支改 false；已执行=101；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 zero_limit 断言 InvalidPhysAddrLimit；变红改动=零上界分支改 false；已执行=0；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 tiny_fallback 断言 InvalidFallback；变红改动=M2 把 InvalidFallback 返回改 Ok(()); 已执行=101；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 swapped 断言 InvalidPreferred；变红改动=M14 把 InvalidPreferred 返回改 Ok(()); 已执行=101；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values 断言 KIB_4.bytes()==4096；变红改动=M11b KIB_4=4095 触发编译期/断言变红；已执行=101；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values 断言 MIB_2.bytes()==1<<21；变红改动=MIB_2 改 1<<20；已执行=0；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values 断言 GIB_1.bytes()==1<<30；变红改动=GIB_1 改 1<<29；已执行=0；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes 断言 try_from_bytes(0)==None；变红改动=M5 去掉 is_power_of_two 与下界组合；已执行=101；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes 断言 2048 为 None；变红改动=M5 去掉下界/2幂检查；已执行=101；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes 断言 3000 为 None；变红改动=M5 去掉 2 幂检查；已执行=101；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes 断言 4095 为 None；变红改动=M5 去掉下界/2幂检查；已执行=101；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes 断言 6144 为 None；变红改动=M5 去掉 2 幂检查；已执行=101；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes 断言 4096 为 KIB_4；变红改动=M5 改坏边界条件；已执行=101；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes 断言 8192 为 PageSize(8192)；变红改动=M5 改坏合法幂分支；已执行=101；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 detect_boot_page_support::<MockBootArch>() 返回 Ok；变红改动=让 MockBootArch 能力探测返回非法值；已执行=0；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 base_page_size()==KIB_4；变红改动=MockPaging::PAGE_SIZE 改 0x2000；已执行=0；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 phys_addr_limit()==1<<52；变红改动=MockPaging::phys_addr_limit 改 1<<48；已执行=0；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 preferred().size()==GIB_1；变红改动=preferred 传 MIB_2；已执行=0；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 preferred().supported() 为真；变红改动=supports_huge_page(GIB_1) 改 false；已执行=0；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 fallback().size()==MIB_2；变红改动=fallback 传 GIB_1；已执行=0；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 fallback().supported() 为真；变红改动=supports_huge_page(MIB_2) 改 false；已执行=0；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 support.validate()==Ok(()); 变红改动=detect 构造非法 preferred/fallback 使 validate 返回 Err；已执行=0；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=detect_rejects_untrusted_phys_addr_limit 断言 err()==Some(InvalidPhysAddrLimit)；变红改动=M15 把错误变体改成 InvalidBasePageSize；已执行=101；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 wrong_base 断言 InvalidBasePageSize；变红改动=M13 base 分支改 false；已执行=101；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 断言 Err(InvalidBasePageSize)；变红改动=M13 base 分支改 false；已执行=101；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 构造 wrong_base；变红改动=M13 忽略 base 不匹配；已执行=101；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 断言 Err(InvalidBasePageSize)；变红改动=M13 base 分支改 false；已执行=101；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 swapped 断言 InvalidPreferred；变红改动=M14 InvalidPreferred 返回改 Ok；已执行=101；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 tiny_fallback 构造；变红改动=M2 InvalidFallback 返回改 Ok；已执行=101；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 断言 Err(InvalidFallback)；变红改动=M2 InvalidFallback 返回改 Ok；已执行=101；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating 断言 try_from_usize(size) 往返；变红改动=M12b try_as_usize 改 None；已执行=101；verdict=OK
- 覆盖表: 条目=R-037；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating 断言 try_as_usize()==Some；变红改动=M12b try_as_usize 改 None；已执行=101；verdict=OK
- 覆盖表: 条目=R-038；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating 断言 try_from_usize(0)==None；变红改动=M12b 同测试变异；已执行=101；verdict=OK
- 覆盖表: 条目=R-039；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating 覆盖三尺寸 Some 臂与 None 臂；变红改动=M12b try_as_usize 改 None；已执行=101；verdict=OK
- 覆盖表: 条目=R-040；后果=A；可达=qemu；现有测试=编译期 assert NR_BOOT_MODULES==12，另有 BOOT_MODULE_IDENTITIES 固定长度数组与 boot-shim 12 模块门校验；变红改动=NR_BOOT_MODULES 改 13 使数组/断言编译失败；已执行=0；verdict=OK
- 覆盖表: 条目=R-041；后果=B；可达=qemu；现有测试=bootface_layout_constants_are_pinned 与 bootface_span_literals_are_pinned 钉 BUMP_SIZE=0x0200_0000；变红改动=M8 BUMP_SIZE 改 0x0100_0000；已执行=101；verdict=OK
- 覆盖表: 条目=R-042；后果=A；可达=qemu；现有测试=bootface_layout_constants_are_pinned 钉 BUMP_BASE 表达式且编译期 assert 对齐；变红改动=BUMP_BASE 加 1 触发编译期断言/常量测试；已执行=0；verdict=OK
- 覆盖表: 条目=R-043；后果=A；可达=qemu；现有测试=bootface_layout_constants_are_pinned 钉 BUMP_SIZE 且编译期 assert 对齐；变红改动=BUMP_SIZE 改非对齐值触发编译期断言；已执行=0；verdict=OK
- 覆盖表: 条目=R-044；后果=A；可达=qemu；现有测试=bootface_layout_constants_are_pinned 钉 KERN_PHYS_BASE/KERN_SIZE/BUMP_BASE 关系；变红改动=M9 KERN_SIZE 改 0x20_0000；已执行=101；verdict=OK
- 覆盖表: 条目=R-045；后果=A；可达=qemu；现有测试=编译期 const assert size_of::<BootStorage>()<=16 KiB；变红改动=向 BootStorage 加字段使其超 16 KiB 触发构建失败；已执行=0；verdict=OK
- 覆盖表: 条目=R-046；后果=A；可达=host；现有测试=编译期 const assert WIRE_MODULE_CAP>=NR_BOOT_MODULES，及 globals.rs 的 NR_BOOT_MODULES==WIRE_MODULE_CAP 断言；变红改动=降低 WIRE_MODULE_CAP 到 11 触发编译失败；已执行=0；verdict=OK
- 覆盖表: 条目=R-047；后果=B；可达=qemu；现有测试=bootface_layout_constants_are_pinned 与 bootface_bases_match_linker_scripts 钉 KERN_SIZE=0x40_0000 并核对 .ld；变红改动=M9 KERN_SIZE 改 0x20_0000；已执行=101；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=qemu；现有测试=编译期 name_slot 的长度断言与 NAME_POOL 由 MODULE_NAMES 构造；变红改动=MODULE_NAMES 放 16 字节名触发 const eval 失败；已执行=0；verdict=OK
- 覆盖表: 条目=R-049；后果=A；可达=host；现有测试=boot_table_addr_requires_alignment_and_containment 断言未对齐/越界表址被拒；变红改动=M3 boot_table_addr_ok 去掉 8 字节对齐检查；已执行=101；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=qemu；现有测试=module_table_gate_rejects_short_tables 覆盖契约计数，且 fill_modules 固定 12 槽由 const assert 保证；变红改动=把调用方槽数改为小于 12 触发编译/断言；已执行=0；verdict=不适用(内部防御断言，生产调用方固定 12 槽不可构造更短切片)
- 覆盖表: 条目=R-051；后果=A；可达=host；现有测试=module_dest_gate_rejects_kernel_overlap_and_overflow 覆盖纯判定，place_modules 的调用为宿主 bin 外路径；变红改动=module_dest_ok 交叠判定恒 true；已执行=0；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=qemu；现有测试=test-riscv64-boot-full.sh 成功路径复制 12 个模块并继续启动；变红改动=跳过 place_modules 的 copy_nonoverlapping；已执行=0；verdict=OK
- 覆盖表: 条目=R-053；后果=A；可达=qemu；现有测试=test-riscv64-boot-full.sh 成功路径把 NAME_POOL 写入落地槽；变红改动=NAME_POOL 拷贝长度改 0；已执行=0；verdict=OK
- 覆盖表: 条目=R-054；后果=A；可达=qemu；现有测试=test-riscv64-boot-full.sh 成功路径模块名落地后通过 KernelInfo 校验；变红改动=落地名长度改错使位置名校验失败；已执行=0；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=host；现有测试=dtb_bounded 边界测试固定 40 字节头部在 DRAM/内核外才可切片；变红改动=M4/M7 放松边界或溢出检查；已执行=101；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=host；现有测试=dtb_bounded 边界测试固定 fdt_total 在 DRAM/内核外才可建整块切片；变红改动=M4/M7 放松整块边界检查；已执行=101；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=qemu；现有测试=fdt_layout 单元测试先拒绝坏 blob，test-kernel-image-riscv64-bootface 的 B5 走 DtbMemoryMap Err 臂；变红改动=放松 fdt_layout::validate 的坏结构检查；已执行=0；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface B5 断言 DTB memmap rejected；变红改动=collect_owned 接受 disabled /memory；已执行=0；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface B4 坏签 halt、B6 表落 bump 池断言；变红改动=table_magic_ok 恒 true 使 bad_sig 失败；已执行=0；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=qemu；现有测试=path 使用 fdt_total_u32 复用首部读取，由 B1/B3/B5 覆盖；变红改动=重新读首部但用错变量使参数长度不匹配；已执行=0；verdict=不适用(注释说明，行为由 R-055/R-056 与 B5 覆盖)
- 覆盖表: 条目=R-061；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span 断言 [0x1000,0x2000) 内 0x1000/0x1000 接受；变红改动=M17 end<= 端点判定改 <；已执行=101；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span 断言 0x1800+0x800 接受；变红改动=M17 end<= 改 <；已执行=101；verdict=OK
- 覆盖表: 条目=R-063；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span 断言 0x1800+0x801 拒绝；变红改动=把 end<=r_end 改 end<=r_end+1；已执行=101；verdict=OK
- 覆盖表: 条目=R-064；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span 断言 0x1f00+0x101 拒绝；变红改动=M17/端点放宽；已执行=101；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end 断言 0x1f00+0x200 拒绝；变红改动=把 r_end 边界放宽 end<=r_end+0x1000；已执行=0；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end 断言 0x0f00+0x200 低于起点拒绝；变红改动=去掉 pa>=r.base 检查；已执行=0；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=host；现有测试=in_memmap_range_rejects_overflowing_span 断言 u64::MAX-3+8 拒绝；变红改动=M7 用 wrapping_add 替代 checked_add；已执行=101；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=host；现有测试=in_memmap_range_rejects_overflowing_span 断言 map 端 base+len 溢出拒绝；变红改动=M7 去掉 checked_add；已执行=101；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_below_the_kernel 断言 DRAM 内且内核下方接受；变红改动=dtb_pa>=dram_base 改 >；已执行=0；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_above_the_kernel 断言 DRAM 内且内核上方接受；变红改动=内核交叠判定改恒 true；已执行=0；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=host；现有测试=dtb_bounded_rejects_a_span_past_dram_end 断言越过 dram_end 拒绝；变红改动=end<=dram_end 改 end<=dram_end+0x1000；已执行=0；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=host；现有测试=dtb_bounded_rejects_an_overlap_at_the_kernel_boundary 断言内核前紧贴边界接受；变红改动=M4 end<=kern_phys_base 改 <；已执行=101；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=host；现有测试=dtb_bounded_rejects_an_overlap_at_the_kernel_boundary 断言重叠 0x4fff_f800+0x1000 拒绝；变红改动=内核交叠判定改恒 true；已执行=0；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_starting_at_the_kernel_end 断言起始恰等于 kernel end 接受；变红改动=dtb_pa>=kend 改 >；已执行=0；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=host；现有测试=module_table_gate_rejects_short_tables 断言 module_table_ok(12,12) 为真；变红改动=M6 entries>=required 改 >；已执行=101；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=module_table_gate_rejects_short_tables 断言 module_table_ok(13,12) 为真；变红改动=M6 改 > 后 12 条仍红；已执行=101；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=host；现有测试=module_table_gate_rejects_short_tables 断言 module_table_ok(11,12) 为假；变红改动=M6 把门限改宽松；已执行=101；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=module_gate_rejects_basename_mismatch 断言名字不符返 BasenameMismatch；变红改动=M18 名称比较改 false；已执行=101；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=module_gate_rejects_zero_length 断言零长返 ZeroLength；变红改动=删除 candidate.len==0 检查；已执行=0；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=module_gate_rejects_source_outside_memmap 断言源越出 memmap 返 SourceOutsideMemmap；变红改动=删除 in_memmap_range 检查；已执行=0；verdict=OK

SUBAGENT WORK END
