<!-- wf5 {"body_sha": "4c37eaa01f1c631a1f556c033d5973b76d914b85787d0b39f242560e6c4fc7d7", "commit": "475b7f49cffcfb0ef97922c520a0b7ca8bd87ba3", "dispatch": "ses_wf502highecode16testabba7e04325aa", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r16-354435eb/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r16-354435eb/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r16", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）
变异: os/arch/src/arch/paging_ext.rs:PageSize::try_from_bytes + 把下界 4096 改成 `> 4096` 后 construction_rejects_non_powers_of_two_and_sub_page_sizes 立即变红（exit 101）。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4, §Ch1. 核心抽象, fact:fact#F1, body-ch12:§2.2A 两段式布局：unpaged 段与高半段
- §Ch1. 核心抽象 OK — §02-design.v4, §Ch1. 核心抽象, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §02-design.v4, §Ch2. 四条不变量, fact:fact#F1, fact:fact#F3, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — §02-design.v4, §Ch3. 决策清单, body-ch12:§2.2A 两段式布局：unpaged 段与高半段, body-ch12:§2.4
- §Ch4. 衔接声明 OK — §02-design.v4, §Ch4. 衔接声明, body-ch12:§2.2A 两段式布局：unpaged 段与高半段

## Probes
- CE-01: PASS — evidence: 表：failures=[]；warnings=CE-02,CE-05,CE-06,CE-08（引擎机械层）
- 基线: cargo test -p minix-arch --lib --features runtime-window arch::paging_ext → exit 0（7 passed）；cargo test -p kernel-image --lib → exit 0（19 passed）；本轮 8 条变异全部 exit 101。
- 回归范围: 同目录 test-scope/qemu-scope 裁决文件缺失，按 os/qemu-tests/run_all.sh 的脚本清单作回归门范围（本环境未跑 qemu）。
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=arch::paging::…::test_mock_huge_pages_capability（断言 MockPaging::HUGE_PAGE_SIZES == [GIB_1, MIB_2]）；变红改动=从 HUGE_PAGE_SIZES 删掉 MIB_2；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=test_mock_huge_pages_capability（supports_huge_page(GIB_1)）＋detect_reports_the_mock_platform_facts（preferred().size()==GIB_1）；变红改动=MockPaging::HUGE_PAGE_SIZE 改成 MIB_2；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback().size()==MIB_2 且 supported）；变红改动=FALLBACK_HUGE_PAGE_SIZE 改成 KIB_4；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported（文档行描述的行为由同一测试钉住）；变红改动=同 R-005；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=arch::paging_ext::page_size_tests::default_split_huge_reports_not_supported（断言 err()==Some(NotSupported)）；变红改动=默认实现由 Err(NotSupported) 改成 Ok(false)；已执行=101；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（wrong_base 断言 InvalidBasePageSize）；变红改动=`self.base_page_size != base` 改成 `==`；已执行=101；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=同测试 zero_limit 断言 InvalidPhysAddrLimit＋detect_rejects_untrusted_phys_addr_limit；变红改动=删除 phys_addr_limit==0 分支；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（tiny_fallback 断言 InvalidFallback）；变红改动=删除 fallback 校验分支；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=同测试（swapped 断言 InvalidPreferred）；变红改动=删除 preferred 校验分支；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（断言 KIB_4.bytes()==4096）；变红改动=KIB_4 由 4096 改 8192；已执行=101（先命中 arch::direct_map 的 const 断言，编译期红）；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（MIB_2==1<<21）；变红改动=MIB_2 改成 4096；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（GIB_1==1<<30）；变红改动=GIB_1 改成 MIB_2；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(0)==None）；变红改动=下界 4096 改 `> 4096`；已执行=101；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=同测试（2048==None）；变红改动=去掉下界；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=同测试（3000==None）；变红改动=去掉 is_power_of_two；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=同测试（4095==None）；变红改动=下界改成 4095；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=同测试（6144==None）；变红改动=去掉 is_power_of_two；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=同测试（4096→Some(KIB_4)）；变红改动=同 R-013；已执行=101（同一变异，正是变红的断言行）；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=同测试（8192→Some(PageSize(8192))）；变红改动=加上界 4096；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（detect unwrap）；变红改动=detect 返回 Err；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（base_page_size()==KIB_4）；变红改动=Mock 的 PAGE_SIZE 改值；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=同测试（phys_addr_limit()==1<<52）；变红改动=Mock 的 phys_addr_limit 改值；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=同测试（preferred().size()==GIB_1）；变红改动=见 R-002；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=同测试（preferred().supported()）；变红改动=supports_huge_page 恒 false；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=同测试（fallback().size()==MIB_2）；变红改动=见 R-003；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=同测试（fallback().supported()）；变红改动=supports_huge_page 恒 false；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=同测试（validate()==Ok(())）；变红改动=validate 恒 Err；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=detect_rejects_untrusted_phys_addr_limit（set_phys_addr_limit_failure(true) → InvalidPhysAddrLimit）；变红改动=detect 忽略 map_err；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（zero_limit 的 assert_eq! 首行）；变红改动=见 R-006；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=同测试（zero_limit → InvalidPhysAddrLimit）；变红改动=删除 zero 分支；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=同测试（wrong_base 的 assert_eq! 首行）；变红改动=见 R-006；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=同测试（wrong_base → InvalidBasePageSize）；变红改动=见 R-006；已执行=101（R-006 变异命中此断言）；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=同测试（swapped.validate()==Err(InvalidPreferred)）；变红改动=删除 preferred 分支；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=同测试（tiny_fallback 的 assert_eq! 首行）；变红改动=见 R-008；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=同测试（tiny_fallback → InvalidFallback）；变红改动=删除 fallback 分支；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating 的 assert_eq! 首行；变红改动=try_from_usize 直接截断；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-037；后果=A；可达=host；现有测试=同测试（try_as_usize()==Some(bytes)）；变红改动=try_as_usize 恒 None；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-038；后果=A；可达=host；现有测试=同测试（try_from_usize(0)==None）；变红改动=去掉下界；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-039；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported 的 assert_eq!；变红改动=见 R-005；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-040；后果=B；可达=host；现有测试=arch::signal_context::tests::{test_sc_magic_value, test_mf_flag_values, test_x86_flags_user_mask}（字面量钉值）＋arch_signal_audit.rs 的源码字面量对账；变红改动=SC_MAGIC 由 0xc0ffee1 改 0xc0ffee2；已执行=101；verdict=OK
- 覆盖表: 条目=R-041；后果=B；可达=qemu；现有测试=riscv64 构建期 const 断言组（check-layout/qemu CI 会构建该 target）；变红改动=PLIC_MAX_HARTS 由 32 改 16；已执行=101（cargo check --target riscv64gc-unknown-none-elf 报 E0080）；verdict=OK
- 覆盖表: 条目=R-042；后果=A；可达=qemu；现有测试=同组 const 断言（"PLIC window must track the kernel's SMP limit"）；变红改动=同 R-041；已执行=101（E0080）；verdict=OK
- 覆盖表: 条目=R-043；后果=B；可达=qemu；现有测试=由 R-044 的 const 断言字面量钉住；变红改动=同 R-041；已执行=101（E0080 PLIC_RESOURCE_LEN==0x24_0000）；verdict=OK
- 覆盖表: 条目=R-044；后果=A；可达=qemu；现有测试=const 断言 PLIC_RESOURCE_LEN==0x24_0000；变红改动=同 R-041；已执行=101（E0080）；verdict=OK
- 覆盖表: 条目=R-045；后果=B；可达=qemu；现有测试=由 R-046–R-048 的 const 断言钉住；变红改动=改 PLIC_RESOURCE_LEN 使窗口不再是 0x40_0000；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-046；后果=A；可达=qemu；现有测试=const 断言 PLIC_WINDOW_LEN.is_multiple_of(0x20_0000)；变红改动=窗口改非 2MiB 倍数；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-047；后果=A；可达=qemu；现有测试=const 断言 PLIC_WINDOW_LEN<=0x60_0000；变红改动=窗口改 0x80_0000；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=qemu；现有测试=const 断言 PLIC_WINDOW_LEN==0x40_0000；变红改动=改 PLIC_MAX_HARTS 使窗口变 0x60_0000；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-049；后果=A；可达=qemu；现有测试=const 断言窗口覆盖最后一个 S 态 context；变红改动=窗口收紧到 0x20_0000；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=host(编译)；现有测试=编译期签名对位（trap_dispatch::register_current_arch 的调用点）；变红改动=改参数类型；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=host(编译)；现有测试=同上（syscall 形参）；变红改动=改参数类型；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=qemu；现有测试=QEMU 测试内核调用（test-proc-init/test-timer-irq 等）；变红改动=见 R-050；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-053；后果=A；可达=qemu；现有测试=同上；变红改动=见 R-051；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-054；后果=A；可达=qemu；现有测试=test-timer-irq-aarch64 等调用；变红改动=改参数类型；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=qemu；现有测试=同上；变红改动=改参数类型；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=host(编译)；现有测试=空实现桩（x86/宿主不调用，无行为可错）；变红改动=不适用（空实现）；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=qemu；现有测试=riscv64/arm64 trap_stub 的 park 路径断言（"park before register_resched_entry"）；变红改动=注册为空；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=qemu；现有测试=test-timer-irq-riscv64 等调用；变红改动=改参数类型；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=qemu；现有测试=同上；变红改动=改返回类型；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=qemu；现有测试=test-smp-aps/test-smp-ipi 的 AP 启动路径；变红改动=去掉 LAPIC enable；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=qemu；现有测试=const 断言 NR_BOOT_MODULES==12（riscv64 镜像构建）＋minix-boot 类型级 [BootModuleIdentity; NR_BOOT_MODULES]；变红改动=改成 11；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-062；后果=B；可达=host；现有测试=kernel_image_gates::tests::bootface_span_literals_are_pinned（include_str 断言 BUMP_SIZE 字面量）；变红改动=BUMP_SIZE 由 0x0200_0000 改 0x0100_0000；已执行=101；verdict=OK
- 覆盖表: 条目=R-063；后果=A；可达=qemu；现有测试=const 断言 BUMP_BASE%4K==0（aarch64 镜像构建）；变红改动=BUMP_BASE 加 1；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-064；后果=A；可达=qemu；现有测试=const 断言 BUMP_SIZE%4K==0；变红改动=BUMP_SIZE 加 1；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=qemu；现有测试=const 断言 KERN_PHYS_BASE+KERN_SIZE<=BUMP_BASE；变红改动=BUMP_BASE 下调到镜像内；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=qemu；现有测试=const 断言 size_of::<BootStorage>()<=16KiB（target 构建）＋minix-boot 的 BootStorage 容量边界测试；变红改动=BootStorage 扩容超界；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=qemu；现有测试=const 断言 WIRE_MODULE_CAP>=NR_BOOT_MODULES＋handoff_v1 容量测试；变红改动=WIRE_MODULE_CAP 调到 11；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-068；后果=B；可达=host；现有测试=bootface_span_literals_are_pinned＋check-layout L9；变红改动=KERN_SIZE 由 0x40_0000 改 0x20_0000；已执行=101（另：已构建 riscv64 镜像 readelf 实测跨度 0x400000、首 VMA/LMA=0xffffffc000000000/0x80200000、四条 PT_LOAD 平移一致）；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=qemu；现有测试=const 断言名长<NAME_SLOT；变红改动=NAME_SLOT 改 4；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=qemu；现有测试=const 断言 NAME_POOL 顺序==MODULE_NAMES；变红改动=name_slot 写错下标；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=qemu；现有测试=const 断言 slot NUL 结尾；变红改动=name_slot 去掉 NUL；已执行=未跑(本轮语料外)；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=qemu；现有测试=QEMU 自举烟测（test-kernel-image-riscv64-bootface.sh 走 run_self_boot/place_modules 成功路径）；变红改动=不适用（unsafe 前提）；已执行=未跑；verdict=不适用(unsafe 前提属 code-correctness 轴，按 brief 不判)
- 覆盖表: 条目=R-073；后果=A；可达=qemu；现有测试=同 R-072；变红改动=不适用（unsafe 前提）；已执行=未跑；verdict=不适用(同上)
- 覆盖表: 条目=R-074；后果=A；可达=qemu；现有测试=同 R-072；变红改动=不适用（unsafe 前提）；已执行=未跑；verdict=不适用(同上)
- 覆盖表: 条目=R-075；后果=A；可达=qemu；现有测试=同 R-072；变红改动=不适用（unsafe 前提）；已执行=未跑；verdict=不适用(同上)
- 覆盖表: 条目=R-076；后果=A；可达=qemu；现有测试=同 R-072；变红改动=不适用（unsafe 前提）；已执行=未跑；verdict=不适用(同上)
- 覆盖表: 条目=R-077；后果=A；可达=qemu；现有测试=同 R-072；变红改动=不适用（unsafe 前提）；已执行=未跑；verdict=不适用(同上)
- 覆盖表: 条目=R-078；后果=A；可达=qemu；现有测试=QEMU 自举烟测（run_self_boot 读取 DTB）；变红改动=不适用（unsafe 前提）；已执行=未跑；verdict=不适用(同上)
- 覆盖表: 条目=R-079；后果=A；可达=qemu；现有测试=同 R-078；变红改动=不适用（unsafe 前提）；已执行=未跑；verdict=不适用(同上)
- 覆盖表: 条目=R-080；后果=A；可达=qemu；现有测试=无（bin test=false；解析前已过 fdt_layout::validate，门逻辑在 gates.rs 已覆盖）；变红改动=把 halt 改成继续使用 fdt；已执行=未跑；verdict=不适用(该臂按构造为防御兜底：容器先经 minix_boot::fdt_layout::validate 校验，即使抵达也只是 halt，无错误状态可观察)

SUBAGENT WORK END
