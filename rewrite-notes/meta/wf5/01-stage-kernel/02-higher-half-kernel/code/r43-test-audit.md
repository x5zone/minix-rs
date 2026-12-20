<!-- wf5 {"body_sha": "ba70b4f02117a39921a9ac0259739cec5308886b26274cfb5b04e9237b63014e", "commit": "0b5ce85470c22e00f543f1c390f43608fdefe75c", "dispatch": "ses_wf502highecode43testae9a48d50a281", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r43-872a9e3b/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r43-872a9e3b/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r43", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P3] §Ch2. 四条不变量 — os/kernel/src/boot_alloc.rs 的 `test_zero_size_region` 带两个连续的 `#[test]` 属性，测试被注册两次（`cargo test … boot_alloc -- --list` 输出两行同名用例），且文档注释称「allocation fails immediately」而函数体用 `#[should_panic(expected = "BootAlloc::resume")]` 断言的是 `resume` 对零长区间 panic。 — 删去重复的 `#[test]`，并把注释改为「resume rejects a zero-size region」。 — 依据: §Ch2. 四条不变量
- [P3] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — `os/kernel-image/src/bootface_common.rs` 的纯解析辅助 `be_cell`（4/8 字节 DTB 地址格）、`write_hex`、`trim_trailing_nuls` 位于 `test = false` 的 bin 中，没有任何宿主测试；`be_cell` 的字节宽度分支是 `/chosen` 表址解析的歧义点，写错只会表现为自举停机的远端症状。 — 把这些纯函数移入 `kernel_image_gates` 库并补 4/8 字节与尾部 NUL 的用例。 — 依据: body-ch12:§2.2

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.4
- §Ch1. 核心抽象 OK — 依据: body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, fact:fact#F4, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 依据: body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.2A 两段式布局：unpaged 段与高半段, body-ch12:§2.5
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, body-ch12:§2.3, body-ch12:§2.5

## Probes

- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs；failures=[]，warnings 不含 CE-01（CE-02/CE-05/CE-06/CE-08 为 REPORT）；另核 `#![no_std]` 见于 os/kernel/src/lib.rs、os/kernel-image/src/main.rs、os/kernel-image/src/gates.rs、os/libs/minix-elf/src/lib.rs
- 回读: 必读 27 项全部读全；os/kernel/src/lib.rs 7515 行按段读完（含全部测试模块）
- 变异: paging_ext::HugePages::HUGE_PAGE_SIZES 删 GIB_1 → detect_reports_the_mock_platform_facts 红（exit 101）
- 变异: paging_ext::HugePages::split_huge 默认臂 Err(NotSupported)→Ok(false) → default_split_huge_reports_not_supported 红（exit 101）
- 变异: BootPageSupport::validate 的 InvalidBasePageSize→InvalidFallback → validate_rejects_impossible_static_configurations 红（exit 101）
- 变异: PageSize::KIB_4 4096→8192 → 编译期 const 断言红（exit 101）
- 变异: gates::in_memmap_range 的 checked_add→wrapping_add → in_memmap_range_rejects_overflowing_span 红（exit 101）
- 变异: gates::module_table_ok 的 >=→> → module_table_gate_rejects_short_tables 红（exit 101）
- 变异: bootface_a64::BUMP_SIZE 0x0200_0000→0x0100_0000 → bootface_layout_constants_are_pinned 与 bootface_span_literals_are_pinned 红（exit 101）
- 变异: bootface_common::KERN_SIZE 0x40_0000→0x20_0000 → bootface_layout_constants_are_pinned 与 bootface_span_literals_are_pinned 红（exit 101）
- 未覆盖臂: PageSize::try_as_usize 的 None（仅 32 位目标可达，代码已声明已知限制）；riscv64 higher_half 的 kern_virt_base<kern_phys_base panic（静态不变量守卫，代码已声明）；Fdt::new 的 Err 臂（QEMU 在递入前拒绝坏 FDT 容器，已知限制）。
- qemu 负例: os/qemu-tests/test-kernel-image-riscv64-bootface.sh 的 B4（坏表址先于解引用 halt）、B5（坏 /memory status）、B6（表址落 bump 池）、B7（缺 /memory）。
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred().supported()）；变红改动=MockPaging::HUGE_PAGE_SIZES 删去 GIB_1；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred().size()==GIB_1）；变红改动=MockPaging::HUGE_PAGE_SIZE 改 MIB_2；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback().size()==MIB_2）；变红改动=MockPaging::FALLBACK_HUGE_PAGE_SIZE 改 GIB_1；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=无（仅文档注释）；变红改动=无（注释不改行为）；已执行=n/a；verdict=不适用（纯文档注释，行为由 R-005 覆盖）
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported（err()==Some(NotSupported)）；变红改动=默认臂改 Ok(false)；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（wrong_base→InvalidBasePageSize）；变红改动=该臂改 InvalidFallback；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（zero_limit→InvalidPhysAddrLimit）；变红改动=删去 phys_addr_limit==0 检查；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（tiny_fallback→InvalidFallback）；变红改动=该臂改 InvalidPreferred；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（swapped→InvalidPreferred）；变红改动=该臂改 InvalidFallback；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（KIB_4==4096）；变红改动=KIB_4 改 8192；已执行=exit 101（编译期 const 断言先红）；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（MIB_2==1<<21）；变红改动=MIB_2 改 1<<20；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（GIB_1==1<<30）；变红改动=GIB_1 改 1<<29；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(0)==None）；变红改动=下界 4096 改 0；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（2048→None）；变红改动=下界 4096 改 1024；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（3000→None）；变红改动=去掉 is_power_of_two；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（4095→None）；变红改动=下界改 4095；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（6144→None）；变红改动=去掉 is_power_of_two；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（4096→Some(KIB_4)）；变红改动=下界改 8192；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（8192→Some(PageSize(8192))）；变红改动=下界改 16384；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（detect.unwrap()）；变红改动=detect 恒返回 Err；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（base_page_size()==KIB_4）；变红改动=base 取 HUGE_PAGE_SIZE；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（phys_addr_limit()==1<<52）；变红改动=取 1<<32；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred().size()==GIB_1）；变红改动=preferred 取 fallback；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred().supported()）；变红改动=supported 恒 false；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback().size()==MIB_2）；变红改动=fallback 取 preferred；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback().supported()）；变红改动=supported 恒 false；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（validate()==Ok(())）；变红改动=validate 恒 Err；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=detect_rejects_untrusted_phys_addr_limit（err==InvalidPhysAddrLimit）；变红改动=去掉 map_err；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（zero_limit 的 assert_eq!）；变红改动=同 R-007；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（期望 InvalidPhysAddrLimit）；变红改动=期望臂改 InvalidBasePageSize；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（wrong_base 的 assert_eq!）；变红改动=同 R-006；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（期望 InvalidBasePageSize）；变红改动=期望臂改 InvalidFallback；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（swapped→InvalidPreferred）；变红改动=同 R-009；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（tiny_fallback 的 assert_eq!）；变红改动=同 R-008；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（期望 InvalidFallback）；变红改动=期望臂改 InvalidPreferred；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_from_usize 往返）；变红改动=try_from_usize 恒 None；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-037；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_as_usize Some）；变红改动=try_as_usize 恒 None；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-038；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_from_usize(0)==None）；变红改动=0 也接受；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-039；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported（assert_eq!）；变红改动=同 R-005；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-040；后果=A；可达=qemu（交叉编译期）；现有测试=编译期 const 断言（无宿主测试）；变红改动=NR_BOOT_MODULES 改 13 → 编译失败；已执行=未执行；verdict=OK（编译期门）
- 覆盖表: 条目=R-041；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned + bootface_span_literals_are_pinned；变红改动=BUMP_SIZE 改 0x0100_0000；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-042；后果=A；可达=qemu；现有测试=编译期 const 断言；变红改动=BUMP_BASE 改非 4K 对齐；已执行=未执行；verdict=OK（编译期门）
- 覆盖表: 条目=R-043；后果=A；可达=qemu；现有测试=编译期 const 断言；变红改动=BUMP_SIZE 改非 4K 倍数；已执行=未执行；verdict=OK（编译期门）
- 覆盖表: 条目=R-044；后果=A；可达=qemu；现有测试=编译期 const 断言；变红改动=BUMP_BASE 改到内核区间内；已执行=未执行；verdict=OK（编译期门）
- 覆盖表: 条目=R-045；后果=A；可达=qemu；现有测试=编译期 const 断言；变红改动=BootStorage 扩到 >16KiB；已执行=未执行；verdict=OK（编译期门）
- 覆盖表: 条目=R-046；后果=A；可达=qemu；现有测试=编译期 const 断言；变红改动=WIRE_MODULE_CAP 降到 11；已执行=未执行；verdict=OK（编译期门）
- 覆盖表: 条目=R-047；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned + bootface_span_literals_are_pinned（另 check-layout.sh L9）；变红改动=KERN_SIZE 改 0x20_0000；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=qemu；现有测试=name_slot 的 const 断言；变红改动=MODULE_NAMES 某项 ≥16 字节 → 编译失败；已执行=未执行；verdict=OK（编译期门）
- 覆盖表: 条目=R-049；后果=A；可达=qemu；现有测试=无宿主测试；地址前提由 boot_table_addr_requires_alignment_and_containment 与 B4 负例覆盖，成功路径由 QEMU 自举烟测执行；变红改动=magic 比较改 !=；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=qemu；现有测试=无（调用点固定传 WIRE_MODULE_CAP≥12 的数组）；变红改动=断言改成 >12 仍不触发；已执行=未执行；verdict=不适用（构造上不可达：module_table.len() 在调用点固定 ≥NR_BOOT_MODULES）
- 覆盖表: 条目=R-051；后果=A；可达=host；现有测试=module_dest_gate_rejects_kernel_overlap_and_overflow（谓词）；变红改动=谓词去掉 kernel 区间；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=qemu；现有测试=QEMU 自举烟测（模块拷贝成功路径）+ module_gate 系列；变红改动=copy 源地址改 entry.phys_addr+1；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-053；后果=A；可达=qemu；现有测试=QEMU 自举烟测；变红改动=NAME_SLOT 拷贝长度改 15；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-054；后果=A；可达=qemu；现有测试=QEMU 自举烟测；变红改动=n 改 0；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=qemu；现有测试=dtb_bounded 系列（宿主）+ QEMU 自举烟测；变红改动=头读长 40 改 41；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=qemu；现有测试=dtb_bounded 系列（宿主）+ QEMU 自举烟测；变红改动=全长读改 fdt_total+1；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=qemu；现有测试=无；变红改动=无夹具（需坏 FDT 容器）；已执行=未执行；verdict=不适用（已知限制：QEMU 在递入前拒绝坏 FDT 容器）
- 覆盖表: 条目=R-058；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh B5（坏 /memory status）/B7（缺 /memory）；变红改动=Err 臂改成忽略；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=qemu；现有测试=select_boot_table 宿主测试 + B4/B6 负例 + QEMU 烟测；变红改动=去掉 magic gate；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=host；现有测试=无（注释）；变红改动=无；已执行=n/a；verdict=不适用（纯文档注释）
- 覆盖表: 条目=R-061；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（首条）；变红改动=end<=r_end 改 end<r_end；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（第二条）；变红改动=同上；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-063；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（第三条负例）；变红改动=end<=r_end 放宽 1；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-064；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（第四条负例）；变红改动=放宽 1；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end（首条）；变红改动=去掉 end<=r_end；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end（第二条）；变红改动=去掉 pa>=base；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=host；现有测试=in_memmap_range_rejects_overflowing_span（首条）；变红改动=checked_add 改 wrapping_add；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=host；现有测试=in_memmap_range_rejects_overflowing_span（wrap 区）；变红改动=同上；已执行=未执行（同一测试在 R-067 处先失败）；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_below_the_kernel；变红改动=dtb_pa>=dram_base 改 >；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_above_the_kernel；变红改动=kernel 交叠判定恒拒；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=host；现有测试=dtb_bounded_rejects_a_span_past_dram_end；变红改动=去掉 end<=dram_end；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=host；现有测试=dtb_bounded_rejects_an_overlap_at_the_kernel_boundary（首条接受例）；变红改动=end<=kern_phys_base 改 <；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=host；现有测试=dtb_bounded_rejects_an_overlap_at_the_kernel_boundary（第二条拒绝例）；变红改动=end<=kern_phys_base 改 end<=kend；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_starting_at_the_kernel_end；变红改动=dtb_pa>=kend 改 >；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=host；现有测试=module_table_gate_rejects_short_tables（12,12）；变红改动=>= 改 >；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=module_table_gate_rejects_short_tables（13,12）；变红改动=>= 改 ==；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=host；现有测试=module_table_gate_rejects_short_tables（11,12）；变红改动=>= 改 >=-1；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=module_gate_rejects_basename_mismatch；变红改动=basename 检查恒通过；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=module_gate_rejects_zero_length；变红改动=去掉 len==0 检查；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=module_gate_rejects_source_outside_memmap；变红改动=去掉 in_memmap_range；已执行=未执行（静态）；verdict=OK

SUBAGENT WORK END
