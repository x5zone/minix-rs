<!-- wf5 {"body_sha": "4ac7e6ff8083bd2e550ff230563c72e8a85521f6f6e4c8936c458e68143b0cb1", "commit": "03d057e38648d8af5be5dbb416a0780ec4408ab1", "dispatch": "ses_wf502highecode50testa6d1aa55bd656", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r50-de6628b1/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r50-de6628b1/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r50", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

变异: os/kernel/src/lib.rs:build_bootstrap_root_and_enable Step2c 循环清零后 `bootstrap_root_installs_step2c_device_windows_as_device` 变红（exit 101，报 "step2c: bootstrap device VA must be mapped"），确认上一轮 F-ce297d3aedb4 的修复有咬合；本轮 M1–M15b 共 15 条变异全部变红（M15 在 MockBootArch 测试下为绿，其覆盖测试是嵌套的 M15b，见 R-041 行）。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照 §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — 对照 body-ch12:§1.1, body-ch12:§1.2, fact:fact#F3
- §Ch2. 四条不变量 RESOLVED — F-ce297d3aedb4 — "Step2c/Step3 enable"
- §Ch3. 决策清单 OK — 对照 body-ch12:§2, fact:fact#F1, fact:fact#F2, fact:fact#F4
- §Ch4. 衔接声明 OK — 对照 body-ch12:§2.8, fact:fact#F3

## Probes
- 基线: minix-arch（--features runtime-window）299 passed；kernel-image --lib 25 passed；minix-kernel --lib --features mock 881 passed / 8 ignored；均 exit 0。
- 完备性: J1–J4 各有宿主或 QEMU 证据；Step2c 由专项变异钉住；未发现无测试的 A/B 生产行。
- 测试自身正确性: 断言多用独立字面量（gates 的 numeric/bootface_layout、kernel_info 的手搭 fixture），未见镜像断言；OverlapPaging 常量只用于构造反例。
- 冗余: 未发现同一不变量被多个测试重复覆盖而无差异；paging_ext 的 validate 变体各钉不同错误码。
- 无效空转: 被审测试均含断言；mock-only 的 test_mock_paging_query_after_map 明示只测 mock。
- 虚构: 设计点名的 bootface_bases_match_linker_scripts、linker_scripts_satisfy_boot_alignment_constraints 均存在；声明已删除的 bootface_span_literals_are_pinned 确实不在代码里。
- 失败路径: paging_ext 四个 PageSupportError 变体、minix-elf 解析侧错误变体、gates 的 reject 路径均有负例；bin-only 的 Fdt::new 臂登记为已知限制，DtbMemoryMap 臂由 QEMU bad-memory 负例覆盖。
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts + validate_rejects_sizes_outside_the_huge_page_list（实现侧常量经 contains 判据）；变红改动=MockPaging::HUGE_PAGE_SIZES 去掉 MIB_2；已执行=未执行（trait 声明行无函数体；实现侧常量由现有测试消费）；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred().size()==GIB_1）；变红改动=MockPaging::HUGE_PAGE_SIZE 改 MIB_2；已执行=未执行（同测试）；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback().size()==MIB_2）；变红改动=MockPaging::FALLBACK_HUGE_PAGE_SIZE 改 KIB_4；已执行=未执行（同测试）；verdict=OK
- 覆盖表: 条目=R-004；后果=D；可达=host；现有测试=不适用（doc 注释）；变红改动=不适用（注释不参与测试）；已执行=不适用；verdict=OK
- 覆盖表: 条目=R-005；后果=C；可达=host；现有测试=default_split_huge_reports_not_supported；变红改动=Err(NotSupported)→Ok(false)；已执行=exit 101（M3）；verdict=OK
- 覆盖表: 条目=R-006；后果=C；可达=host；现有测试=validate_rejects_impossible_static_configurations（wrong_base）；变红改动=if self.base_page_size != base → if false；已执行=exit 101（M4）；verdict=OK
- 覆盖表: 条目=R-007；后果=C；可达=host；现有测试=validate_rejects_impossible_static_configurations（zero_limit）；变红改动=if self.phys_addr_limit == 0 → if false；已执行=exit 101（M14）；verdict=OK
- 覆盖表: 条目=R-008；后果=C；可达=host；现有测试=validate_rejects_impossible_static_configurations（bad_fallback）+ validate_rejects_sizes_outside_the_huge_page_list；变红改动=return Err(InvalidFallback)→Ok(())；已执行=exit 101（M6）；verdict=OK
- 覆盖表: 条目=R-009；后果=C；可达=host；现有测试=validate_rejects_impossible_static_configurations（bad_preferred）；变红改动=return Err(InvalidPreferred)→Ok(())；已执行=exit 101（M7）；verdict=OK
- 覆盖表: 条目=R-010；后果=B；可达=host；现有测试=named_sizes_have_their_byte_values；变红改动=KIB_4 4096→4095；已执行=exit 101（M2，编译期 const 断言先红）；verdict=OK
- 覆盖表: 条目=R-011；后果=B；可达=host；现有测试=named_sizes_have_their_byte_values；变红改动=MIB_2 1<<21→1<<20；已执行=未执行（同测试；M2 已证该测试路径有咬合）；verdict=OK
- 覆盖表: 条目=R-012；后果=B；可达=host；现有测试=named_sizes_have_their_byte_values；变红改动=GIB_1 1<<30→1<<29；已执行=未执行（同测试）；verdict=OK
- 覆盖表: 条目=R-013；后果=B；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes；变红改动=M1：try_from_bytes 判别式改为 bytes>0；已执行=exit 101（M1）；verdict=OK
- 覆盖表: 条目=R-014；后果=B；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes；变红改动=M1 同一条；已执行=exit 101（M1）；verdict=OK
- 覆盖表: 条目=R-015；后果=B；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes；变红改动=M1 同一条；已执行=exit 101（M1）；verdict=OK
- 覆盖表: 条目=R-016；后果=B；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes；变红改动=M1 同一条；已执行=exit 101（M1）；verdict=OK
- 覆盖表: 条目=R-017；后果=B；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes；变红改动=M1 同一条；已执行=exit 101（M1）；verdict=OK
- 覆盖表: 条目=R-018；后果=B；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes；变红改动=Some(Self(bytes))→Some(Self(bytes/2))；已执行=未执行（同一测试）；verdict=OK
- 覆盖表: 条目=R-019；后果=B；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes；变红改动=同上；已执行=未执行（同一测试）；verdict=OK
- 覆盖表: 条目=R-020；后果=C；可达=host；现有测试=detect_reports_the_mock_platform_facts（detect(...).unwrap）；变红改动=detect 的 preferred 换成 fallback（validate 报 InvalidPreferred）；已执行=exit 101（M12，unwrap 红）；verdict=OK
- 覆盖表: 条目=R-021；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=MockBootArch::PAGE_SIZE 改 8 KiB；已执行=未执行（同测试）；verdict=OK
- 覆盖表: 条目=R-022；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=mock phys_addr_limit 改 1<<48；已执行=未执行（同测试）；verdict=OK
- 覆盖表: 条目=R-023；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=preferred 换成 MIB_2；已执行=未执行（M12 在 unwrap 处先红）；verdict=OK
- 覆盖表: 条目=R-024；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=supports_huge_page 返回 false；已执行=未执行（同测试）；verdict=OK
- 覆盖表: 条目=R-025；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=fallback 换成 KIB_4；已执行=未执行（同测试）；verdict=OK
- 覆盖表: 条目=R-026；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=supports_huge_page 返回 false；已执行=未执行（同测试）；verdict=OK
- 覆盖表: 条目=R-027；后果=C；可达=host；现有测试=detect_reports_the_mock_platform_facts（validate()==Ok）；变红改动=validate 任一判据改坏；已执行=未执行（M12 已证 validate 在 detect 内生效）；verdict=OK
- 覆盖表: 条目=R-028；后果=C；可达=host；现有测试=detect_rejects_untrusted_phys_addr_limit；变红改动=map_err 改 InvalidBasePageSize；已执行=exit 101（M13）；verdict=OK
- 覆盖表: 条目=R-029；后果=C；可达=host；现有测试=validate_rejects_impossible_static_configurations（zero_limit）；变红改动=零上界检查删除；已执行=exit 101（M14）；verdict=OK
- 覆盖表: 条目=R-030；后果=C；可达=host；现有测试=同 R-029；变红改动=同 R-029；已执行=exit 101（M14）；verdict=OK
- 覆盖表: 条目=R-031；后果=C；可达=host；现有测试=validate_rejects_impossible_static_configurations（wrong_base）；变红改动=base 比较删除；已执行=exit 101（M4）；verdict=OK
- 覆盖表: 条目=R-032；后果=C；可达=host；现有测试=同 R-031；变红改动=同 R-031；已执行=exit 101（M4）；verdict=OK
- 覆盖表: 条目=R-033；后果=C；可达=host；现有测试=validate_rejects_impossible_static_configurations（bad_fallback）；变红改动=InvalidFallback 返回点改为 Ok；已执行=exit 101（M6）；verdict=OK
- 覆盖表: 条目=R-034；后果=C；可达=host；现有测试=同 R-033；变红改动=同 R-033；已执行=exit 101（M6）；verdict=OK
- 覆盖表: 条目=R-035；后果=C；可达=host；现有测试=validate_rejects_impossible_static_configurations（bad_preferred）；变红改动=InvalidPreferred 返回点改为 Ok；已执行=exit 101（M7）；verdict=OK
- 覆盖表: 条目=R-036；后果=C；可达=host；现有测试=同 R-035；变红改动=同 R-035；已执行=exit 101（M7）；verdict=OK
- 覆盖表: 条目=R-037；后果=B；可达=host；现有测试=usize_round_trip_is_checked_not_truncating；变红改动=try_from_usize 恒 None；已执行=未执行（同测试）；verdict=OK
- 覆盖表: 条目=R-038；后果=B；可达=host；现有测试=usize_round_trip_is_checked_not_truncating；变红改动=try_as_usize 恒 None；已执行=未执行（None 臂仅 32 位可达，已登记为 Ch2 已知限制）；verdict=OK
- 覆盖表: 条目=R-039；后果=B；可达=host；现有测试=usize_round_trip_is_checked_not_truncating；变红改动=try_from_bytes 接受 0；已执行=未执行（同测试）；verdict=OK
- 覆盖表: 条目=R-040；后果=C；可达=host；现有测试=default_split_huge_reports_not_supported；变红改动=默认实现返回 Ok(false)；已执行=exit 101（M3）；verdict=OK
- 覆盖表: 条目=R-041；后果=B；可达=host；现有测试=validate_rejects_overlapping_ordering_conjuncts（嵌套 arch 的 PAGE_SIZE 参与 base 比较）；变红改动=OverlapPaging::PAGE_SIZE 4096→8192；已执行=exit 101（M15b；M15 在主 validate 测试下 exit 0，说明该常量只被嵌套测试消费）；verdict=OK
- 覆盖表: 条目=R-042；后果=D；可达=不适用；现有测试=无（OverlapPaging 只用于 validate 测试，转发方法从不被调用）；变红改动=无调用者，无可观察红；已执行=不适用；verdict=不适用(test-only 转发实现，无独立行为；被转发的 MockPaging::enable 另有测试)
- 覆盖表: 条目=R-043；后果=D；可达=不适用；现有测试=无；变红改动=无调用者；已执行=不适用；verdict=不适用(test-only 转发实现，无独立行为)
- 覆盖表: 条目=R-044；后果=D；可达=不适用；现有测试=无；变红改动=无调用者；已执行=不适用；verdict=不适用(test-only 转发实现，无独立行为)
- 覆盖表: 条目=R-045；后果=D；可达=不适用；现有测试=无；变红改动=无调用者；已执行=不适用；verdict=不适用(test-only 转发实现，无独立行为)
- 覆盖表: 条目=R-046；后果=B；可达=host；现有测试=validate_rejects_sizes_outside_the_huge_page_list；变红改动=LIST=1 的列表加入 MIB_2；已执行=exit 101（M5）；verdict=OK
- 覆盖表: 条目=R-047；后果=B；可达=host；现有测试=validate_rejects_sizes_outside_the_huge_page_list + validate_rejects_overlapping_ordering_conjuncts；变红改动=P 改成 P/2；已执行=未执行（同测试）；verdict=OK
- 覆盖表: 条目=R-048；后果=B；可达=host；现有测试=同上；变红改动=F 改成 F/2；已执行=未执行（同测试）；verdict=OK
- 覆盖表: 条目=R-049；后果=C；可达=host；现有测试=validate_rejects_sizes_outside_the_huge_page_list；变红改动=M5 同一条；已执行=exit 101（M5）；verdict=OK
- 覆盖表: 条目=R-050；后果=C；可达=host；现有测试=同 R-049；变红改动=M5 同一条；已执行=exit 101（M5）；verdict=OK
- 覆盖表: 条目=R-051；后果=C；可达=host；现有测试=validate_rejects_sizes_outside_the_huge_page_list；变红改动=LIST=2 的列表加入 GIB_1；已执行=未执行（同测试）；verdict=OK
- 覆盖表: 条目=R-052；后果=C；可达=host；现有测试=同 R-051；变红改动=同 R-051；已执行=未执行（同测试）；verdict=OK
- 覆盖表: 条目=R-053；后果=C；可达=host；现有测试=validate_rejects_overlapping_ordering_conjuncts；变红改动=OverlapPaging::PAGE_SIZE 4096→8192；已执行=exit 101（M15b）；verdict=OK
- 覆盖表: 条目=R-054；后果=C；可达=host；现有测试=同 R-053；变红改动=同 R-053；已执行=exit 101（M15b）；verdict=OK
- 覆盖表: 条目=R-055；后果=C；可达=host；现有测试=validate_rejects_overlapping_ordering_conjuncts；变红改动=PreferredOverlapArch 的 P 改成 1<<20；已执行=未执行（同测试）；verdict=OK
- 覆盖表: 条目=R-056；后果=C；可达=host；现有测试=同 R-055；变红改动=同 R-055；已执行=未执行（同测试）；verdict=OK
- 覆盖表: 条目=R-057；后果=B；可达=qemu（编译期）；现有测试=编译期断言自身 + kernel_info::NR_BOOT_MODULES；变红改动=NR_BOOT_MODULES 12→13（编译失败）；已执行=不适用（编译期；宿主 bin 不构建）；verdict=OK
- 覆盖表: 条目=R-058；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned；变红改动=BUMP_SIZE 0x0200_0000→0x0100_0000；已执行=exit 101（M10）；verdict=OK
- 覆盖表: 条目=R-059；后果=B；可达=qemu（编译期）；现有测试=编译期断言自身；变红改动=BUMP_BASE 改成非页对齐；已执行=不适用（编译期）；verdict=OK
- 覆盖表: 条目=R-060；后果=B；可达=qemu（编译期）；现有测试=编译期断言自身；变红改动=BUMP_SIZE 改成非页对齐；已执行=不适用（编译期）；verdict=OK
- 覆盖表: 条目=R-061；后果=B；可达=qemu（编译期）；现有测试=编译期断言自身 + module_dest_gate_rejects_kernel_overlap_and_overflow（运行期第二道门）；变红改动=KERN_PHYS_BASE+KERN_SIZE 移进 BUMP_BASE；已执行=不适用（编译期）；verdict=OK
- 覆盖表: 条目=R-062；后果=B；可达=qemu（编译期）；现有测试=编译期断言自身；变红改动=BootStorage 扩到 16 KiB 以上；已执行=不适用（编译期）；verdict=OK
- 覆盖表: 条目=R-063；后果=B；可达=qemu（编译期）；现有测试=编译期断言自身；变红改动=WIRE_MODULE_CAP 降到 12 以下；已执行=不适用（编译期）；verdict=OK
- 覆盖表: 条目=R-064；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned + check-layout.sh L9；变红改动=KERN_SIZE 0x40_0000→0x20_0000；已执行=exit 101（M11）；verdict=OK
- 覆盖表: 条目=R-065；后果=B；可达=qemu（编译期）；现有测试=不适用（NAME_POOL 常量求值）；变红改动=NAME_SLOT 16→4；已执行=不适用（编译期）；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=qemu；现有测试=无宿主测试（bin test=false）；QEMU test-kernel-image-riscv64-bootface.sh 的 bad-sig 负例；变红改动=magic 比较恒真；已执行=未执行（qemu 负例脚本承担）；verdict=OK
- 覆盖表: 条目=R-067；后果=C；可达=qemu；现有测试=无（唯一调用者 fill_modules 传满长表）；变红改动=删除断言；已执行=不适用（当前无可构造短表路径）；verdict=不适用(防御性断言，无当前触发路径)
- 覆盖表: 条目=R-068；后果=B；可达=qemu；现有测试=module_dest_gate_rejects_kernel_overlap_and_overflow（纯函数）+ qemu bad-table-bump 负例；变红改动=module_dest_ok 恒真；已执行=未执行（调用点仅 qemu；纯函数已宿主覆盖）；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=qemu；现有测试=无宿主（bin）；QEMU 自举模块装载；变红改动=复制长度改错；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=qemu；现有测试=无宿主；QEMU 自举；变红改动=清零长度改错；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=qemu；现有测试=无宿主；QEMU 自举；变红改动=slice 长度改成 NAME_SLOT；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=qemu；现有测试=dtb_bounded_*（宿主钉住读取前提）；变红改动=头部长度 40→39；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=qemu；现有测试=dtb_bounded_rejects_out_of_window_and_overflow（宿主）；变红改动=fdt_total 用未校验值；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-074；后果=C；可达=qemu；现有测试=无（坏 FDT 容器由 QEMU 递入前拒绝，Ch4 已知限制）；变红改动=Err 臂改成继续；已执行=不适用（已知限制）；verdict=OK
- 覆盖表: 条目=R-075；后果=C；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh 的 bad-memory 负例（B5）；变红改动=Err 臂改成继续；已执行=未执行（qemu 负例脚本承担）；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=qemu；现有测试=select_boot_table/magic 门的宿主测试 + qemu bad-table 负例；变红改动=表指针偏移改 8；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-077；后果=D；可达=host；现有测试=不适用（注释）；变红改动=不适用；已执行=不适用；verdict=OK
- 覆盖表: 条目=R-078；后果=B；可达=host；现有测试=in_memmap_range_accepts_contained_span；变红改动=pa >= r.base.0 → pa > r.base.0；已执行=exit 101（M8）；verdict=OK
- 覆盖表: 条目=R-079；后果=B；可达=host；现有测试=in_memmap_range_accepts_contained_span；变红改动=end <= r_end → end < r_end；已执行=未执行（同测试；M8/M9 已证该测试对此函数有咬合）；verdict=OK
- 覆盖表: 条目=R-080；后果=B；可达=host；现有测试=in_memmap_range_accepts_contained_span；变红改动=end <= r_end → end <= r_end.saturating_add(1)；已执行=exit 101（M9）；verdict=OK

SUBAGENT WORK END
