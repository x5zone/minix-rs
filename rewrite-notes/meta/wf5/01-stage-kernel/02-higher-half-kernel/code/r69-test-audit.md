<!-- wf5 {"body_sha": "12aa231cf8e2abe00fad0ebe4aa1150e2a7fec3235aeeb1ba4e30d20542a0c0c", "commit": "441eca93e8d7086e7f9f05ac0f04516eef7e8654", "dispatch": "ses_wf502highecode69testa66489e49073f", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r69-fc5aecab/inputs/body-ch12-6b123ce0.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r69-fc5aecab/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r69", "rules": "bd09d2a4b7ff84ca", "unit": "code", "upstream": {"body-ch12": "6b123ce08d0fdcdd5e581d07551e318c6b40f058a0bc995a1758b8a055275225", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）
变异: audit/os/arch/src/arch/paging_ext.rs:split_huge 默认实现 Err(PageTableError::NotSupported)→Ok(false) 后 default_split_huge_reports_not_supported 红（exit 101）；本轮共实测 9 条变异（另含 validate 零上界、HugePages 静态布局、bootface_a64 BUMP_SIZE/KERN_PHYS_BASE、bootface_common KERN_SIZE、lib.rs VA ceiling 断言与 store_kernel_info 别名守卫），全部 exit 101，副本已还原。

## Verdicts
- §Ch1. 核心抽象 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象；对照: fact:fact#F1, fact:fact#F3, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量；对照: fact:fact#F1, fact:fact#F4, body-ch12:§2.2, body-ch12:§2.5（J1–J4 与代码/宿主负例逐条对账；窗口越界负例与 store_kernel_info 别名负例已在代码中存在且实测可变红）
- §Ch3. 决策清单 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch3. 决策清单；对照: fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.3, body-ch12:§2.4, body-ch12:§2.5（M-1..M-11 的档位、C 锚点、当前落点与宿主/QEMU 测试声明均有源码与测试对应）
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） RESOLVED — F-4b3704f328b1 — "宿主测试不覆盖的臂在 Ch2 显式登记"
- §Ch4. 衔接声明 RESOLVED — F-63d001e34233 — "v1 resume 腿把解码结果直接落在 `.bss` 落地存储；`store_kernel_info` 的落地路径在创建任何 `&mut` 之前用原始指针比较源与各存储的地址，同址时整段跳过，只通过原始指针写入不相交的目标，避免与已发布 `KernelInfo` 切片别名。"

## Probes
CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs 文件；failures: []；warnings: CE-02/CE-05/CE-06/CE-08（CE-08=REPORT）
回归门基线: audit/os 下 TMPDIR/--target-dir 均在 tmp/.../r69-fc5aecab/audit 内；minix-kernel --features mock exit 0（890 passed，8 ignored）；minix-arch --features runtime-window exit 0；minix-boot exit 0（274 passed）；minix-vm exit 0（549 passed）；minix-elf exit 0（23 passed）；kernel-image --lib exit 0（25 passed）；minix-types 341 passed/1 failed（本单元 test-scope 只涉 VirBytes/PhysBytes；失败项 test_c_bridge_fs_stat_offsets_match_rust_layout 因 audit 副本未含 minix3/posix-stubs.c 而找不到文件，非本单元回归）
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions + 四份 HugePages 实现的 const assert；变红改动=MockPaging::HUGE_PAGE_SIZE 由 GIB_1 改 MIB_2 触发 const 断言；已执行=exit 101（本轮实测，编译期 E0080）；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred().size()==GIB_1）+ const assert；变红改动=同 R-001 改 MockPaging::HUGE_PAGE_SIZE；已执行=exit 101（本轮实测）；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback().size()==MIB_2）+ const assert；变红改动=MockPaging::FALLBACK_HUGE_PAGE_SIZE 改 GIB_1 触发等值/次序 const 断言；已执行=exit 101（同 R-001 变异）；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported（err==Some(NotSupported)）；变红改动=默认 split_huge 改 Ok(false)；已执行=exit 101（本轮实测，同 R-005 变异）；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported；变红改动=默认实现 Err(NotSupported)→Ok(false)；已执行=exit 101（本轮实测）；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=validate_rejects_zero_phys_addr_limit + detect_rejects_untrusted_phys_addr_limit；变红改动=validate 的 phys_addr_limit==0 判据改 if false；已执行=exit 101（本轮实测）；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（KIB_4.bytes()==4096）；变红改动=KIB_4 改 4098；已执行=未本轮单跑（既有宿主断言）；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（MIB_2.bytes()==1<<21）；变红改动=MIB_2 字面量改错；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（GIB_1.bytes()==1<<30）；变红改动=GIB_1 字面量改错；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(0)==None）；变红改动=去掉 bytes>=4096 下界判据；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（2048→None）；变红改动=下界降到 2048；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（3000→None）；变红改动=去掉 is_power_of_two 判据；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（4095→None）；变红改动=去掉 is_power_of_two 判据；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（6144→None）；变红改动=去掉 is_power_of_two 判据；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（4096→Some(KIB_4)）；变红改动=条件 >=4096 改 >4096；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（8192→Some(PageSize(8192))）；变红改动=try_from_bytes 命中后缀值写错；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（detect_boot_page_support::<MockBootArch>().unwrap()）；变红改动=detect 在合法 Mock 上返回 Err（如 validate 误拒非零上限）；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（base_page_size()==KIB_4）；变红改动=detect 错填基页大小；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（phys_addr_limit()==1<<52）；变红改动=MockPaging::phys_addr_limit 返回错值；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred().size()==GIB_1）；变红改动=MockPaging::HUGE_PAGE_SIZE 改 MIB_2；已执行=exit 101（同 R-001 变异）；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred().supported()）；变红改动=supports_huge_page 恒 false；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback().size()==MIB_2）；变红改动=FALLBACK_HUGE_PAGE_SIZE 改 GIB_1；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback().supported()）；变红改动=supports_huge_page 去掉 MIB_2 支持判据；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（validate()==Ok(())）；变红改动=validate 对非零上限误拒；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=detect_rejects_untrusted_phys_addr_limit（result.err()==Some(InvalidPhysAddrLimit)）；变红改动=map_err 改 InvalidBasePageSize；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_from_usize 往返 Some(size)）；变红改动=try_from_usize 恒 None；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_as_usize Some）；变红改动=try_as_usize 恒 None；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_from_usize(0)==None）；变红改动=去掉 0 下界/改恒 Some；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=validate_rejects_zero_phys_addr_limit（assert_eq!(validate(),Err(InvalidPhysAddrLimit))）；变红改动=validate 零判据改 if false；已执行=exit 101（本轮实测）；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=validate_rejects_zero_phys_addr_limit（Err(InvalidPhysAddrLimit)）；变红改动=同上；已执行=exit 101（本轮实测，同 R-029 变异）；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions（fallback 未列出→false）；变红改动=去掉 fallback_listed 判据；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions（合法对→true）；变红改动=合法序列判据写反/恒 false；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions（preferred 未列出→false）；变红改动=去掉 preferred_listed 判据；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions（fallback==基页→false）；变红改动=去掉 fallback>KIB_4 判据；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions（preferred==fallback→false）；变红改动=去掉 preferred>fallback 判据；已执行=exit 101（本轮实测）；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions（preferred<fallback 反序→false）；变红改动=同 R-035 去掉 preferred>fallback 判据；已执行=exit 101（同 R-035 变异，前一条断言先短路）；verdict=OK
- 覆盖表: 条目=R-037；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported（p.split_huge(..).err()==Some(NotSupported)）；变红改动=默认实现改 Ok(false)；已执行=exit 101（本轮实测，同 R-005 变异）；verdict=OK
- 覆盖表: 条目=R-038；后果=B；可达=host；现有测试=detect_rejects_non_page_size_base（BadBasePaging::PAGE_SIZE=3000 → InvalidBasePageSize）；变红改动=detect 对非法基页回退 KIB_4 而非 Err；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-039；后果=A；可达=host；现有测试=无（BadBasePaging 为测试替身，detect_rejects_non_page_size_base 在基页校验处提前返回）；变红改动=无生产对应（转发方法仅满足 Paging trait 形状）；已执行=不适用（测试替身转发方法，不被测路径调用）；verdict=不适用（测试替身转发方法，不进入被测路径）
- 覆盖表: 条目=R-040；后果=A；可达=host；现有测试=无（同上）；变红改动=无生产对应；已执行=不适用；verdict=不适用（测试替身转发方法，不进入被测路径）
- 覆盖表: 条目=R-041；后果=A；可达=host；现有测试=无（同上）；变红改动=无生产对应；已执行=不适用；verdict=不适用（测试替身转发方法，不进入被测路径）
- 覆盖表: 条目=R-042；后果=A；可达=host；现有测试=无（同上）；变红改动=无生产对应；已执行=不适用；verdict=不适用（测试替身转发方法，不进入被测路径）
- 覆盖表: 条目=R-043；后果=B；可达=host；现有测试=无（BadBaseArch 测试在 PAGE_SIZE 校验即返回，不读取 HugePages 常量）；变红改动=无（仅 trait 形状常量）；已执行=不适用；verdict=不适用（测试替身常量，被测分支在构造 preferred/fallback 前返回）
- 覆盖表: 条目=R-044；后果=B；可达=host；现有测试=无（同上）；变红改动=无（仅 trait 形状常量）；已执行=不适用；verdict=不适用（测试替身常量，被测分支在构造 preferred/fallback 前返回）
- 覆盖表: 条目=R-045；后果=B；可达=host；现有测试=无（同上）；变红改动=无（仅 trait 形状常量）；已执行=不适用；verdict=不适用（测试替身常量，被测分支在构造 preferred/fallback 前返回）
- 覆盖表: 条目=R-046；后果=A；可达=host；现有测试=detect_rejects_non_page_size_base（assert_eq! err == Some(InvalidBasePageSize)）；变红改动=detect 忽略 try_from_usize 的 None；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-047；后果=B；可达=host；现有测试=detect_reports_unsupported_preferred_with_supported_fallback（NoGibPaging::PAGE_SIZE=合法基页，使流程抵达偏好/回落判定）；变红改动=PAGE_SIZE 改 3000 → unwrap panic；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=host；现有测试=无（NoGibPaging 测试替身，转发方法不被调用）；变红改动=无生产对应；已执行=不适用；verdict=不适用（测试替身转发方法，不进入被测路径）
- 覆盖表: 条目=R-049；后果=A；可达=host；现有测试=无（同上）；变红改动=无生产对应；已执行=不适用；verdict=不适用（测试替身转发方法，不进入被测路径）
- 覆盖表: 条目=R-050；后果=A；可达=host；现有测试=无（同上）；变红改动=无生产对应；已执行=不适用；verdict=不适用（测试替身转发方法，不进入被测路径）
- 覆盖表: 条目=R-051；后果=A；可达=host；现有测试=无（同上）；变红改动=无生产对应；已执行=不适用；verdict=不适用（测试替身转发方法，不进入被测路径）
- 覆盖表: 条目=R-052；后果=B；可达=host；现有测试=detect_reports_unsupported_preferred_with_supported_fallback（NoGibPaging::HUGE_PAGE_SIZES 含 GIB_1/MIB_2）；变红改动=列表去掉 MIB_2 令 fallback 判定失效；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-053；后果=B；可达=host；现有测试=detect_reports_unsupported_preferred_with_supported_fallback（HUGE_PAGE_SIZE=GIB_1，preferred 不被 supports_huge_page 接受）；变红改动=HUGE_PAGE_SIZE 改 MIB_2 → preferred().supported() 变 true，断言红；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-054；后果=B；可达=host；现有测试=detect_reports_unsupported_preferred_with_supported_fallback（FALLBACK_HUGE_PAGE_SIZE=MIB_2，fallback().supported() 为 true）；变红改动=FALLBACK 改 GIB_1 → 断言红；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=host；现有测试=detect_reports_unsupported_preferred_with_supported_fallback（detect_boot_page_support().unwrap()）；变红改动=detect 对 unsupported preferred 返回 Err → unwrap panic；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=host；现有测试=detect_reports_unsupported_preferred_with_supported_fallback（assert!(!support.preferred().supported())）；变红改动=supports_huge_page 恒 true；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=host；现有测试=detect_reports_unsupported_preferred_with_supported_fallback（assert!(support.fallback().supported())）；变红改动=supports_huge_page 恒 false；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=host；现有测试=proc.rs test_boot_module_proc_nrs_match_c_comh（12 项 expected.len()==NR_BOOT_MODULES）+ kernel globals.rs const assert NR_BOOT_MODULES==WIRE_MODULE_CAP；变红改动=NR_BOOT_MODULES 改 13 → 宿主断言/const 红；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-059；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned（numeric(a64,const BUMP_SIZE)==0x0200_0000）；变红改动=BUMP_SIZE 改 0x0200_1000 → 断言红；已执行=exit 101（本轮实测）；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=host；现有测试=bootface_layout_constants_are_pinned（钉 DRAM_BASE==0x4000_0000 与 BUMP_BASE 字符串 DRAM_BASE+0x0400_0000）+ 跨目标 const 求值；变红改动=BUMP_BASE 偏移改 0x0400_0001 → gates 断言红且 const 断言红；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=host；现有测试=bootface_layout_constants_are_pinned（numeric BUMP_SIZE 钉 0x0200_0000）+ 跨目标 const 求值 BUMP_SIZE%BUMP_PAGE_SIZE==0；变红改动=BUMP_SIZE 改 0x0200_1000 → 断言红；已执行=exit 101（本轮实测，同 R-059 变异）；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=host；现有测试=bootface_bases_match_linker_scripts（KERN_PHYS_BASE==aarch64.ld 0x40200000）+ bootface_layout_constants_are_pinned（KERN_PHYS_BASE/KERN_SIZE/BUMP_BASE 字面量）；变红改动=KERN_PHYS_BASE 改 0x4400_0000 → 链接脚本对账红；已执行=exit 101（本轮实测）；verdict=OK
- 覆盖表: 条目=R-063；后果=A；可达=host；现有测试=minix-boot handoff_v1 布局 const pin（WIRE_PARAM_OFFSET==6848、WIRE_END==7872、WIRE_SOURCES_END==29184）+ boot_storage.rs fill_at_exact_capacity_is_accepted（assert_eq!(DTB_SOURCE_CAP,40)）；变红改动=DTB_SOURCE_CAP 40→200 → 宿主断言红且 BootStorage 超 16KiB 触发 bin const 断言；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-064；后果=A；可达=host；现有测试=kernel globals.rs const assert NR_BOOT_MODULES==WIRE_MODULE_CAP（mock 宿主编译）+ handoff_v1 WIRE_PARAM_OFFSET==6848 钉 WIRE_MODULE_CAP=12 + proc.rs 12 项名单测试；变红改动=WIRE_MODULE_CAP 改 13 → 宿主 const 编译失败；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-065；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned（kern_size==0x40_0000 且三份 .ld ASSERT 上界==kern_size）+ kernel linker_scripts_satisfy_boot_alignment_constraints；变红改动=KERN_SIZE 改 0x80_0000 → 断言红；已执行=exit 101（本轮实测）；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=qemu；现有测试=跨目标构建期 const 求值 build_name_pool/name_slot（test-kernel-image-riscv64.sh、test-kernel-image-riscv64-bootface.sh 等构建 kernel-image 时执行）；变红改动=MODULE_NAMES 任一项改 16 字节 → kernel-image 跨目标编译 const 断言失败；已执行=未本轮单跑（编译期）；verdict=OK（编译期常量断言，当前 12 个名字均 <16 字节，跨目标构建期拒绝）
- 覆盖表: 条目=R-067；后果=A；可达=host；现有测试=gates boot_table_addr_requires_alignment_and_containment（对齐+memmap 包含的门，table_magic_ok 的 SAFETY 前提）+ qemu bootface 正例读取表 magic；变红改动=select_boot_table 去掉 8 字节对齐判据 → gates 断言红；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=host；现有测试=无独立负例（唯一调用点 storage.fill_modules 传入 [BootModule; WIRE_MODULE_CAP]，WIRE_MODULE_CAP==NR_BOOT_MODULES==12 由宿主 const/测试钉住，断言恒真）；变红改动=无（调用路径上槽长恒为 12）；已执行=不适用；verdict=不适用（内部防御断言，调用方由类型/const 断言保证恒真）
- 覆盖表: 条目=R-069；后果=A；可达=host；现有测试=module_dest_gate_rejects_kernel_overlap_and_overflow（重叠边界与溢出）+ bootface_a64 const assert KERN_PHYS_BASE+KERN_SIZE<=BUMP_BASE + qemu bootface 12 模块正例；变红改动=module_dest_ok 恒 return true → gates 断言红；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=host；现有测试=module_gate 七项宿主测试（四拒收+干净候选+边界）+ module_dest_gate_rejects_kernel_overlap_and_overflow；变红改动=module_gate 去掉 ZeroLength/SourceOutsideMemmap 检查 → 宿主断言红；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=qemu；现有测试=name_slot/build_name_pool 跨目标 const 断言（NAME_POOL 定长纯字节）+ qemu 自举正例（12 模块名位置校验）；变红改动=NAME_SLOT 16→8 或名单项 ≥16 字节 → 跨目标 const 求值红；已执行=未本轮单跑；verdict=OK（编译期常量+自举正例）
- 覆盖表: 条目=R-072；后果=A；可达=qemu；现有测试=qemu test-kernel-image-riscv64-bootface/test-d01-boot-matrix 走完 12 模块名严格位置校验（arch_boot strict gate）；变红改动=n 取名长度错/名字池写错 → qemu 名字位置校验失败；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=host；现有测试=dtb_bounded 全组宿主测试（dram/kernel 边界、4GiB 窗口、溢出）+ minix-boot dtb_blob_aligned 宿主测试；变红改动=dtb_bounded 去掉 dram_end 或 4GiB 上界判据 → 命中测试红；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=host；现有测试=dtb_bounded_rejects_out_of_window_and_overflow 等（失败即 halt）+ minix-boot dtb_len_ok 宿主测试（length_bound_covers_header_and_caps_the_blob）；变红改动=dtb_len_ok 去掉下限/上限 → 宿主断言红；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=host；现有测试=minix-boot fdt_layout::tests（rejects_* 11 项坏容器/越界/错位）+ dtb_bounded/dtb_magic_ok；§Ch4 登记坏 FDT 容器由 QEMU 在递入前拒绝（已知限制）；变红改动=fdt_layout::validate 去掉 token/边界检查 → 宿主测试红；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=minix-boot dtb_no_memory_node_yields_empty、dtb_disabled_memory_node_is_rejected、dtb_unknown_memory_node_status_is_rejected（自举负例的判定源）；变红改动=DtbMemoryMap 接受非 okay status → 宿主断言红；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=host；现有测试=gates boot_table_addr_requires_alignment_and_containment（对齐/包含）+ dtb_magic_is_pinned + qemu bootface 正例；变红改动=select_boot_table 去掉包含判据 → 宿主断言红；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=bootface_layout_constants_are_pinned（BUMP_SIZE 钉 0x0200_0000）+ boot-shim opensbi_helpers const assert BUMP_END 对齐/上限 + qemu 自举正例；变红改动=BUMP_SIZE 改 0 → gates 断言红；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=bootface_layout_constants_are_pinned（KERN_SIZE 钉 0x40_0000）+ bootface_bases_match_linker_scripts/bootface_bases 对账；变红改动=KERN_SIZE 改 0 → gates 断言红；已执行=未本轮单跑；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=无（注释行，无运行期行为）；变红改动=无（改注释不影响任何测试）；已执行=不适用；verdict=不适用（注释行无行为，不构成测试风险）

SUBAGENT WORK END
