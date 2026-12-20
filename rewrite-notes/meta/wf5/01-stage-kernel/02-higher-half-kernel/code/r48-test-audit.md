<!-- wf5 {"body_sha": "40f56666d72ca63f004e38e74e295c6e94ddd6effa01f7a2d3e44e165a7a3527", "commit": "177a2a7d3bd8990d83a37a2996a0b790889f2f7c", "dispatch": "ses_wf502highecode48testaf95a8d6ec4a4", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r48-ac96f3ae/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r48-ac96f3ae/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r48", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P1] §Ch2. 四条不变量 — 测试自身正确性：[kernel_maps_device_window_addr_window_as_device](os/arch/tests/arm64_mmio_device_attr_pin.rs) 仍钉旧字面量 `const DEV_PIECE: u64 = 1 << 21;`，而设计 §Ch2 与 [DEV_PIECE](os/kernel/src/lib.rs) 已改为 `PageSize::MIB_2.bytes()`；`cargo test -p minix-arch --test arm64_mmio_device_attr_pin` 因此失败（exit 101）。 — 最小修法：把该断言改成钉 `PageSize::MIB_2.bytes()`（或从共享常量导出值，去掉第二份手写 2 MiB）。 — 依据: §Ch2. 四条不变量, §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）
- [P2] §Ch2. 四条不变量 — 完备性：[check_boot_postconditions](os/libs/minix-boot/src/kernel_info.rs) 的第二条断言只被严格反序负例 [test_boot_postconditions_reject_inverted_base_pair](os/libs/minix-boot/src/kernel_info.rs) 钉住；把 `>` 改成 `>=` 后 `cargo test -p minix-boot --lib` 仍 273 passed（exit 0），等值边界没有反例。 — 最小修法：补一条 `kern_virt_base == kern_phys_base` 的 should_panic 负例。 — 依据: §Ch2. 四条不变量, §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）
- [P3] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — 完备性：[PageSize::try_as_usize](os/arch/src/arch/paging_ext.rs) 的 `None` 臂只在 32 位可达；把条件改恒真后 [usize_round_trip_is_checked_not_truncating](os/arch/src/arch/paging_ext.rs) 仍 ok（exit 0），R-040 的 32 位断言在本仓库永远不会执行。 — 最小修法：加 32 位测试腿，或删掉该断言并保留已知限制说明。 — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量
- [P3] §Ch3. 决策清单 — 冗余：[test_region_rejects_inverted_init](os/kernel/src/boot_alloc.rs) 的 should_panic 期望是 `BootAlloc::resume`，实际在 `resume` 就 panic，与 [test_resume_rejects_inverted_range](os/kernel/src/boot_alloc.rs) 重复；`region()` 自己的倒序守卫没有独立负例。 — 最小修法：删掉或改名该重复用例，或直接构造 `base > end` 的已初始化状态再调用 `region()`。 — 依据: §Ch3. 决策清单, §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量
- §Ch1. 核心抽象 OK — 依据: §Ch1. 核心抽象, §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）
- §Ch2. 四条不变量 OPEN — 依据: §Ch2. 四条不变量, §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）
- §Ch3. 决策清单 OK — 依据: §Ch3. 决策清单, §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）
- §Ch4. 衔接声明 OK — 依据: §Ch4. 衔接声明, §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）

## Probes

- CE-01: PASS — evidence: 表：failures=[]（机械层无失败；warnings=CE-02/CE-05/CE-06/CE-08 已在表外记录）
- 变异: os/arch/src/arch/paging_ext.rs:PageSize::try_as_usize 的 None 臂改恒真后宿主测试仍绿（exit 0）；同文件 validate 的四条 Err 臂与 kernel-image gates 的边界改动被对应测试打红（exit 101）。
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts（preferred=1GiB、fallback=2MiB）；变红改动=MockPaging::HUGE_PAGE_SIZES 去掉 GIB_1 → validate 拒绝 preferred；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts（preferred.size()=GIB_1）；变红改动=HUGE_PAGE_SIZE 改成 MIB_2 → preferred 与 fallback 同值被 validate 拒；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts（fallback.size()=MIB_2）；变红改动=FALLBACK_HUGE_PAGE_SIZE 改成 GIB_1 → preferred<=fallback 被拒；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=无（文档注释）；变红改动=无；已执行=未执行；verdict=不适用（文档注释，无可执行行为）
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=page_size_tests::default_split_huge_reports_not_supported（Err(NotSupported)）；变红改动=默认臂 Ok(false)；已执行=101；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_impossible_static_configurations（wrong_base）；变红改动=InvalidBasePageSize→Ok(())；已执行=101；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_impossible_static_configurations（zero_limit）；变红改动=删掉 phys_addr_limit==0 分支；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_impossible_static_configurations（bad_fallback）；变红改动=InvalidFallback→Ok(())；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_impossible_static_configurations（bad_preferred）；变红改动=InvalidPreferred→InvalidFallback；已执行=101；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=page_size_tests::named_sizes_have_their_byte_values（KIB_4=4096）；变红改动=KIB_4 4096→8192；已执行=101（编译期 const 门先于测试）；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=page_size_tests::named_sizes_have_their_byte_values（MIB_2=1<<21）；变红改动=MIB_2 改成 1<<20；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=page_size_tests::named_sizes_have_their_byte_values（GIB_1=1<<30）；变红改动=GIB_1 改成 1<<29；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=page_size_tests::construction_rejects_non_powers_of_two_and_sub_page_sizes（0→None）；变红改动=try_from_bytes 无条件 Some；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（2048→None）；变红改动=下界 >=4096 改成 >=2048；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（3000→None）；变红改动=删掉 is_power_of_two；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（4095→None）；变红改动=下界 >=4096 改成 >=4095；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（6144→None）；变红改动=删掉 is_power_of_two；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（4096→KIB_4）；变红改动=下界 >=4096 改成 >4096；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（8192→PageSize(8192)）；变红改动=上界只允许 ==4096；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（detect…unwrap）；变红改动=让 detect 返回 Err；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（base=KIB_4）；变红改动=Mock PAGE_SIZE→8192；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（phys=1<<52）；变红改动=Mock phys_addr_limit→0；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred=GIB_1）；变红改动=Mock preferred→MIB_2；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred supported）；变红改动=supports_huge_page 恒 false；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback=MIB_2）；变红改动=Mock fallback→GIB_1；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback supported）；变红改动=supports_huge_page 恒 false；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（validate=Ok）；变红改动=validate 恒 Err；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=detect_rejects_untrusted_phys_addr_limit（Err(InvalidPhysAddrLimit)）；变红改动=map_err 变体改成 InvalidBasePageSize；已执行=101；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（zero_limit 断言头）；变红改动=删掉 phys_addr_limit==0 分支；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（Err(InvalidPhysAddrLimit)）；变红改动=错误变体互换；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（wrong_base 断言头）；变红改动=删掉 base 比较；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（Err(InvalidBasePageSize)）；变红改动=InvalidBasePageSize→Ok(())；已执行=101；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（bad_fallback 断言头）；变红改动=删掉 fallback 比较；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（Err(InvalidFallback)）；变红改动=错误变体互换；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（bad_preferred 断言头）；变红改动=删掉 preferred 比较；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（Err(InvalidPreferred)）；变红改动=InvalidPreferred→InvalidFallback；已执行=101；verdict=OK
- 覆盖表: 条目=R-037；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_from_usize 往返）；变红改动=往返值改成 size.bytes()+1；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-038；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_as_usize 往返）；变红改动=try_as_usize 返回 bytes as usize +1；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-039；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_from_usize(0)=None）；变红改动=try_from_bytes 无条件 Some；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-040；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（32 位 cfg 断言）；变红改动=try_as_usize 条件改恒真；已执行=0（存活）；verdict=不适用（本仓库无 32 位测试腿；设计已列已知限制，另见 P3）
- 覆盖表: 条目=R-041；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported（Err(NotSupported)）；变红改动=默认臂 Ok(false)；已执行=101；verdict=OK
- 覆盖表: 条目=R-042；后果=B；可达=host；现有测试=validate_rejects_impossible_static_configurations（OverlapPaging::PAGE_SIZE）；变红改动=PAGE_SIZE 4096→8192；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-043；后果=A；可达=host；现有测试=无（OverlapPaging 仅透传）；变红改动=无；已执行=未执行；verdict=不适用（test double 的透传方法没有独立语义，底层 MockPaging 由本包测试覆盖）
- 覆盖表: 条目=R-044；后果=A；可达=host；现有测试=无（OverlapPaging 仅透传）；变红改动=无；已执行=未执行；verdict=不适用（同上）
- 覆盖表: 条目=R-045；后果=A；可达=host；现有测试=无（OverlapPaging 仅透传）；变红改动=无；已执行=未执行；verdict=不适用（同上）
- 覆盖表: 条目=R-046；后果=A；可达=host；现有测试=无（OverlapPaging 仅透传）；变红改动=无；已执行=未执行；verdict=不适用（同上）
- 覆盖表: 条目=R-047；后果=B；可达=host；现有测试=overlapping_constants::validate_rejects_overlapping_ordering_conjuncts；变红改动=HUGE_PAGE_SIZES 去掉 GIB_1；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-048；后果=B；可达=host；现有测试=overlapping_constants::validate_rejects_overlapping_ordering_conjuncts；变红改动=HUGE_PAGE_SIZE 改成 MIB_2；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-049；后果=B；可达=host；现有测试=overlapping_constants::validate_rejects_overlapping_ordering_conjuncts；变红改动=FALLBACK_HUGE_PAGE_SIZE 改成 GIB_1；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=host；现有测试=overlapping_constants::validate_rejects_overlapping_ordering_conjuncts（fallback 断言头）；变红改动=删掉 fallback.size()<=base；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=host；现有测试=overlapping_constants::validate_rejects_overlapping_ordering_conjuncts（Err(InvalidFallback)）；变红改动=错误变体互换；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=host；现有测试=overlapping_constants::validate_rejects_overlapping_ordering_conjuncts（preferred 断言头）；变红改动=删掉 preferred.size()<=fallback.size()；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-053；后果=A；可达=host；现有测试=overlapping_constants::validate_rejects_overlapping_ordering_conjuncts（Err(InvalidPreferred)）；变红改动=错误变体互换；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-054；后果=A；可达=qemu；现有测试=minix_boot::BOOT_MODULE_IDENTITIES 的数组长度（编译期 12）；变红改动=NR_BOOT_MODULES 12→13 → 数组长度不匹配；已执行=未执行（未跑目标构建）；verdict=OK
- 覆盖表: 条目=R-055；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned（BUMP_SIZE=0x0200_0000）；变红改动=BUMP_SIZE→0x0100_0000；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=qemu；现有测试=bootface_a64 编译期 assert（BUMP_BASE 页对齐）；变红改动=BUMP_BASE+1 → 目标构建失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=qemu；现有测试=bootface_a64 编译期 assert（BUMP_SIZE 页对齐）；变红改动=BUMP_SIZE+1 → 目标构建失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=qemu；现有测试=bootface_a64 编译期 assert（KERN_PHYS_BASE+KERN_SIZE<=BUMP_BASE）；变红改动=BUMP_BASE 下移 → 目标构建失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=qemu；现有测试=bootface_common 编译期 assert（BootStorage<=16KiB）；变红改动=BootStorage 扩容 → 目标构建失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=qemu；现有测试=bootface_common 编译期 assert（WIRE_MODULE_CAP>=12）；变红改动=WIRE_MODULE_CAP→11 → 目标构建失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-061；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned（KERN_SIZE=0x40_0000）；变红改动=KERN_SIZE→0x20_0000；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=qemu；现有测试=NAME_POOL const 求值（12 个契约名均 <16）；变红改动=加入 16 字节模块名 → const 索引越界；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-063；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh B4 bad-sig（no BootFileTable）；变红改动=table_magic_ok 恒真 → B4 不再 halt；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-064；后果=A；可达=qemu；现有测试=无（BootStorage 固定 12 槽）；变红改动=无（无输入可触发）；已执行=未执行；verdict=不适用（防御断言，调用方恒为 12 槽）
- 覆盖表: 条目=R-065；后果=A；可达=qemu；现有测试=gates::module_dest_gate_rejects_kernel_overlap_and_overflow + 自举成功路径；变红改动=dest 落入 kernel span → 自举失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=qemu；现有测试=自举成功路径（12 模块拷贝）；变红改动=copy 长度少一页 → 模块损坏，自举失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=qemu；现有测试=自举成功路径（尾页清零）；变红改动=write_bytes 长度 0 → 尾页脏，自举失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=qemu；现有测试=自举成功路径（ASCII 名称池）；变红改动=名字池写非 UTF-8 → 后续读取失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=qemu；现有测试=gates::dtb_bounded_*（宿主 7 例）+ QEMU B5/B7；变红改动=去掉 kern overlap 门 → B5/B7 前置失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=qemu；现有测试=gates::dtb_bounded_* + QEMU B5/B7；变红改动=总长不再复检 → 越界读；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=qemu；现有测试=无（坏 FDT 由 QEMU 递入前拒绝）；变红改动=无；已执行=未执行；verdict=不适用（设计已知限制）
- 覆盖表: 条目=R-072；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh B5 坏 status（DTB memmap rejected）；变红改动=Err 臂改成继续；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=qemu；现有测试=B4/B6（表 magic 与 bump 重叠负例）；变红改动=表地址不经 magic 门 → B4 不再 halt；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=qemu；现有测试=无（注释）；变红改动=无；已执行=未执行；verdict=不适用（注释行，无可执行行为）
- 覆盖表: 条目=R-075；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（端点恰在区间尾）；变红改动=end<=r_end 改成 end<r_end；已执行=101；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（0x1800+0x800）；变红改动=end<=r_end 改成 end<r_end；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（0x1800+0x801 越界）；变红改动=end<=r_end 改成 end<=r_end+1；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（0x1f00+0x101 越界）；变红改动=end<=r_end 改成 end<=r_end+0x100；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end（0x1f00+0x200 越界）；变红改动=end<=r_end 改成 end<=r_end+1；已执行=0（基线）；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end（0x0f00 低于区间基址）；变红改动=删掉 pa>=r.base.0；已执行=101；verdict=OK

SUBAGENT WORK END
