<!-- wf5 {"body_sha": "c7924059762e4b4ebedd2d02b98c7818c368bb5a566c0ea315c6cd99c2feaa09", "commit": "5aefb51be5b56f1603e8ee9a8a9530152d6f7894", "dispatch": "ses_wf502highecode01testa58a3f604fb05", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r01-bc51ffaf/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r01-bc51ffaf/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r01", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- 变异: R-010 GIB_1 1<<30→1<<20 → named_sizes_have_their_byte_values 红（exit 101）；R-006 删 `return Err(InvalidFallback)` 臂 → validate 测试红（exit 101）；R-078 `end <= r_end`→`end < r_end` → contained-span 测试红（exit 101）；R-008 KIB_4 4096→8192 → 编译期 E0080（exit 101）；R-040 PLIC_MAX_HARTS 32→513 → riscv64 编译期 E0080（exit 101）。
- [P2] §Ch3. 决策清单 — 测试自身正确性：M-5 所指的 paging_ext 能力快照测试（detect_reports_the_mock_platform_facts、validate_rejects_impossible_static_configurations）整组挂在 `#[cfg(feature = "runtime-window")]` 下，而 CI 唯一的 arch 测试腿是 `cargo test -p minix-arch --lib`（默认特性，.github/workflows/kernel-tests.yml 不传该特性）；minix-kernel 的 mock 只在依赖侧打开它，不会运行 arch 的测试体。因此 R-002/R-003/R-017–R-031 的断言在任何门里都不执行，宿主上没有任何一次执行能发现这些判据被改坏。 — 在 arch 测试腿加 `--features runtime-window`，或把这些测试移出特性门（测试模块内按需引入 MockBootArch）。 — 依据: §Ch3. 决策清单
- [P2] §Ch2. 四条不变量 — 完备性（B 类常量）：J3 的 Step-1 设备窗口来自 `PLIC_MAX_HARTS`/`PLIC_RESOURCE_LEN`/`PLIC_WINDOW_LEN`，但三者没有字面量钉，也没有与内核 SMP 上限（minix_types::MAX_CPUS = 32）的交叉检查；把 PLIC_MAX_HARTS 改成 8，`is_multiple_of` 与 `<= 0x60_0000` 两条编译期断言仍全绿（窗口仍是 0x4000_00），而 8 hart 以上的 S-mode context（0x20_0000+(2N+1)*0x1000）落在窗口外，hart 4 之后的 claim/complete 会变成 load fault。kernel MAX_CPUS 若上调，arch 窗口同样不会红。 — 加 `const _: () = assert!(PLIC_MAX_HARTS >= <SMP 上限常量>);`，并把窗口长度按字面量断言（或让 arch 窗口从共享的 SMP 上限常量派生）。 — 依据: §Ch2. 四条不变量
- [P3] §Ch2. 四条不变量 — 测试完备性：设计 Ch1/Ch2 把 L3c/L4/L5/L9 当作 J1/J2 的证据，但这些检查只存在于 os/kernel-image/check-layout.sh，脚本没有被 os/qemu-tests/run_all.sh 或任何 .github workflow 调用；除手动执行外没有任何门会产出这些证据。 — 把 check-layout.sh 接进回归门，或在设计里注明它是手动检查。 — 依据: §Ch2. 四条不变量
- [P3] §Ch1. 核心抽象 — 失败路径：`ModuleReject::TooFewEntries` 在 os/kernel-image/src/gates.rs 声明、并在 bootface_common.rs:241 的 match 里被消费，但 `module_gate` 从不构造它（表项数由 `module_table_ok` 单独判），该臂不可达，读者会误以为门会报告这一原因。 — 删掉该变体与 match 臂，或让 module_gate 负责表项数判断。 — 依据: §Ch1. 核心抽象

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §02-design.v4
- §Ch1. 核心抽象 OK — 依据: §Ch1. 核心抽象
- §Ch2. 四条不变量 OPEN — 依据: §Ch2. 四条不变量
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单
- §Ch4. 衔接声明 OK — 依据: §Ch4. 衔接声明

## Probes

- CE-01: PASS — evidence: 表：{"failures": [], "warnings": ["CE-02", "CE-05", "CE-06", "CE-08"], "freeze_failures": []}
- 回读: 设计 49 行的 [symbol](path) 锚点逐条在代码里确认存在（BOOT_IDENTITY_MAP_END、kern_stack_top、HugePages、init/resume_boot_pt_alloc、resume_additive、boot/higher_half.rs 的 `jump_to_kmain -> !`、riscv64/higher_half.rs 的 delta、minix-elf/src/lib.rs、三份 .ld 的 AT()/ALIGN(0x200000)/ASSERT、check-layout L0–L10）；三份 asm 入口与 test-higher-half 测试内核均存在；未发现虚构测试名。
- 未读懂处: 无（25 个必读项全部读完）。
- 可删句: paging_ext.rs:208 的 `fallback.size() <= base` 子句在 base=4KiB 且 fallback∈HUGE_PAGE_SIZES 的现有配置下不可达；变异 `<=`→`<` 存活（exit 0），可删或补一个 base≥fallback 的夹具。
- 结构判定: 设计 Ch1–Ch4 的抽象（四时刻/J1–J4/M-1–M-10/衔接）与代码结构一一对应，没有把机制写进通用接口；未发现设计-代码偏离。
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=arch::paging::tests::test_mock_huge_pages_capability（断言 MockPaging::HUGE_PAGE_SIZES == [GIB_1, MIB_2]）；变红改动=从 MockPaging::HUGE_PAGE_SIZES 删掉 MIB_2；已执行=未执行（本轮配额已满）；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host（仅 runtime-window 特性下）；现有测试=page_size_tests::detect_reports_the_mock_platform_facts（preferred().size()==GIB_1）；变红改动=HUGE_PAGE_SIZE 改 MIB_2（detect 的 validate 报 InvalidPreferred）；已执行=未执行（CI 的 arch 测试腿不开启 runtime-window）；verdict=缺
- 覆盖表: 条目=R-003；后果=B；可达=host（仅 runtime-window 特性下）；现有测试=同上（fallback().size()==MIB_2）；变红改动=FALLBACK_HUGE_PAGE_SIZE 改 GIB_1；已执行=未执行（同上）；verdict=缺
- 覆盖表: 条目=R-004；后果=A；可达=host（仅 runtime-window 特性下）；现有测试=validate_rejects_impossible_static_configurations 的 wrong_base → Err(InvalidBasePageSize)；变红改动=删该 return；已执行=未执行；verdict=OK（断言有判别力，执行门问题见 R-002）
- 覆盖表: 条目=R-005；后果=A；可达=host（仅 runtime-window 特性下）；现有测试=同测试的 zero_limit → Err(InvalidPhysAddrLimit)；变红改动=删该 return；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host（仅 runtime-window 特性下）；现有测试=同测试的 tiny_fallback → Err(InvalidFallback)；变红改动=删 `return Err(InvalidFallback)` 臂（`<= base`→`< base` 实测存活）；已执行=101（--features runtime-window，测试 FAILED）；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host（仅 runtime-window 特性下）；现有测试=同测试的 swapped → Err(InvalidPreferred)；变红改动=删该 return；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=page_size_tests::named_sizes_have_their_byte_values（KIB_4.bytes()==4096）；变红改动=KIB_4 4096→8192；已执行=101（编译期 E0080，先于测试）；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（MIB_2.bytes()==1<<21）；变红改动=MIB_2 1<<21→1<<20；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（GIB_1.bytes()==1<<30）；变红改动=GIB_1 1<<30→1<<20；已执行=101（named_sizes FAILED）；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(0)==None）；变红改动=接受零值；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=同测试（try_from_bytes(3000)==None）；变红改动=去掉 is_power_of_two 判据；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=同测试（try_from_bytes(4095)==None）；变红改动=下界 4096→4095；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=同测试（try_from_bytes(6144)==None）；变红改动=去掉 is_power_of_two 判据；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=同测试（try_from_bytes(4096)==Some(KIB_4)）；变红改动=`>=`→`>`；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=同测试（try_from_bytes(8192)==Some(PageSize(8192))）；变红改动=加上限 `<= 4096`；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host（仅 runtime-window 特性下）；现有测试=detect_reports_the_mock_platform_facts 的 unwrap（detect 必须 Ok）；变红改动=让 detect 返回 Err（phys limit 置 0）；已执行=未执行（CI 不跑该特性）；verdict=缺
- 覆盖表: 条目=R-018；后果=A；可达=host（仅 runtime-window 特性下）；现有测试=同测试（base_page_size()==KIB_4）；变红改动=PAGE_SIZE 改 8192；已执行=未执行；verdict=缺
- 覆盖表: 条目=R-019；后果=A；可达=host（仅 runtime-window 特性下）；现有测试=同测试（phys_addr_limit()==1<<52）；变红改动=MockPaging::phys_addr_limit 改值；已执行=未执行；verdict=缺
- 覆盖表: 条目=R-020；后果=A；可达=host（仅 runtime-window 特性下）；现有测试=同测试（preferred().size()==GIB_1）；变红改动=HUGE_PAGE_SIZE 改 MIB_2；已执行=未执行；verdict=缺
- 覆盖表: 条目=R-021；后果=A；可达=host（仅 runtime-window 特性下）；现有测试=同测试（preferred().supported()）；变红改动=supports_huge_page 恒 false；已执行=未执行；verdict=缺
- 覆盖表: 条目=R-022；后果=A；可达=host（仅 runtime-window 特性下）；现有测试=同测试（fallback().size()==MIB_2）；变红改动=FALLBACK 改 GIB_1；已执行=未执行；verdict=缺
- 覆盖表: 条目=R-023；后果=A；可达=host（仅 runtime-window 特性下）；现有测试=同测试（fallback().supported()）；变红改动=supports_huge_page 恒 false；已执行=未执行；verdict=缺
- 覆盖表: 条目=R-024；后果=A；可达=host（仅 runtime-window 特性下）；现有测试=同测试（validate()==Ok(()))；变红改动=让 validate 接受非法组合；已执行=未执行；verdict=缺
- 覆盖表: 条目=R-025；后果=A；可达=host（仅 runtime-window 特性下）；现有测试=validate_rejects_impossible_static_configurations 的 zero_limit assert_eq!(..Err(InvalidPhysAddrLimit))；变红改动=zero_limit 改合法值；已执行=未执行；verdict=缺
- 覆盖表: 条目=R-026；后果=A；可达=host（仅 runtime-window 特性下）；现有测试=同测试 zero_limit 的 Err 期望；变红改动=删 phys_addr_limit 判据；已执行=未执行；verdict=缺
- 覆盖表: 条目=R-027；后果=A；可达=host（仅 runtime-window 特性下）；现有测试=同测试 wrong_base 的 assert_eq!；变红改动=wrong_base 改回 KIB_4；已执行=未执行；verdict=缺
- 覆盖表: 条目=R-028；后果=A；可达=host（仅 runtime-window 特性下）；现有测试=同测试（Err(InvalidBasePageSize)）；变红改动=删 base 一致性判据；已执行=未执行；verdict=缺
- 覆盖表: 条目=R-029；后果=A；可达=host（仅 runtime-window 特性下）；现有测试=同测试（swapped → Err(InvalidPreferred)）；变红改动=swapped 的 preferred 改成合法值；已执行=未执行；verdict=缺
- 覆盖表: 条目=R-030；后果=A；可达=host（仅 runtime-window 特性下）；现有测试=同测试 tiny_fallback 的 assert_eq!；变红改动=tiny_fallback 改 MIB_2；已执行=未执行；verdict=缺
- 覆盖表: 条目=R-031；后果=A；可达=host（仅 runtime-window 特性下）；现有测试=同测试（Err(InvalidFallback)）；变红改动=删 fallback 判据；已执行=未执行；verdict=缺
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_from_usize(bytes)==Some(size)）；变红改动=try_from_usize 恒返回 KIB_4；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=同测试（try_as_usize()==Some(bytes)）；变红改动=上界 `<=`→`<`；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=同测试（try_from_usize(0)==None）；变红改动=try_from_usize 恒返回 Some；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-035；后果=B；可达=host；现有测试=arch::signal_context::tests::test_sc_magic_value / test_mf_flag_values / test_x86_flags_user_mask 与 tests/arch_signal_audit.rs 的源文本字面量对账；变红改动=SC_MAGIC 改 0xc0ffee2；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-036；后果=B；可达=host/qemu；现有测试=vm_handoff::tests::test_arch_mmio_identity_regions_are_page_aligned_and_sorted（只查对齐/有序，宿主上该表为空）；变红改动=PLIC_MAX_HARTS 32→8（两条编译期断言仍绿，8 hart 以上 context 出窗）；已执行=未执行；verdict=缺
- 覆盖表: 条目=R-037；后果=B；可达=host/qemu；现有测试=同上（无语义断言）；变红改动=步距 0x1000→0x2000（窗口仍 0x600000，断言绿）；已执行=未执行；verdict=缺
- 覆盖表: 条目=R-038；后果=B；可达=host（编译期 riscv64）；现有测试=`const _: () = assert!(PLIC_WINDOW_LEN <= 0x60_0000)` 与 is_multiple_of 断言；变红改动=PLIC_MAX_HARTS→513；已执行=101（riscv64 cargo check，E0080）；verdict=OK
- 覆盖表: 条目=R-039；后果=D；可达=host（编译期）；现有测试=同文件 const assert；说明=表达式已按 `!0x1F_FFFF` 掩码，恒为 2MiB 的倍数；已执行=不适用；verdict=不适用(恒真断言，只记录形状)
- 覆盖表: 条目=R-040；后果=A；可达=host（编译期 riscv64）；现有测试=const assert 上界；变红改动=PLIC_MAX_HARTS→513；已执行=101（E0080）；verdict=OK
- 覆盖表: 条目=R-041；后果=A；可达=host（runtime-window 编译）/qemu；现有测试=无直接测试（no-op 体，由 kernel 调用点编译保证）；变红改动=签名改坏→kernel 编译失败；已执行=未执行；verdict=OK（API 契约由调用点钉住）
- 覆盖表: 条目=R-042；后果=A；可达=host（runtime-window 编译）/qemu；现有测试=无直接测试（同 R-041）；变红改动=签名改坏→kernel 编译失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-043；后果=A；可达=qemu（x86_64）；现有测试=test-shim-bootmarks-x86.sh 等真机启动经 register_trap_dispatchers 注册；变红改动=签名/调用改错；已执行=未执行；verdict=OK（qemu 腿覆盖）
- 覆盖表: 条目=R-044；后果=A；可达=qemu（x86_64）；现有测试=同 R-043（syscall 槽）；变红改动=同上；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-045；后果=A；可达=qemu（aarch64）；现有测试=test-shim-bootmarks-aarch64.sh 等启动；变红改动=签名改错；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-046；后果=A；可达=qemu（aarch64）；现有测试=同 R-045；变红改动=同上；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-047；后果=A；可达=host/qemu；现有测试=无（no-op 分支宿主编译；真分支在 aarch64/riscv64 启动时注册 resched thunk）；变红改动=cfg 取反→对应目标编译失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=qemu（aarch64/riscv64）；现有测试=启动路径注册 resched thunk；变红改动=删注册调用；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-049；后果=A；可达=qemu（riscv64）；现有测试=test-kernel-image-riscv64.sh 等启动；变红改动=签名改错；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=qemu（riscv64）；现有测试=同 R-049；变红改动=同上；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=qemu（x86_64 SMP）；现有测试=test-smp-aps / test-smp-ipi 等 AP bring-up；变红改动=删 enable_current_cpu_lapic；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=host（编译期）；现有测试=`const _: () = assert!(NR_BOOT_MODULES == 12)`（CI 的 riscv64 kernel-image 构建腿执行）；变红改动=NR_BOOT_MODULES 改 13；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-053；后果=B；可达=qemu/host；现有测试=check-layout.sh L9 对账 KERN_SIZE 与 ELF 跨距（未接门），riscv64.ld ASSERT 只查上界；变红改动=KERN_SIZE→0x200000（链接仍过，L9 红）；已执行=未执行；verdict=OK（L9 存在；门接线见 P3）
- 覆盖表: 条目=R-054；后果=B；可达=qemu（test-smp-aps-aarch64）；现有测试=check-layout.sh L9 aarch64（未接门）；变红改动=KERN_SIZE→0x200000；已执行=未执行；verdict=OK（同上）
- 覆盖表: 条目=R-055；后果=B；可达=qemu；现有测试=const assert BUMP_SIZE % BUMP_PAGE_SIZE、KERN_PHYS+KERN_SIZE<=BUMP_BASE（编译期）；变红改动=BUMP_SIZE 改 0x1000；已执行=未执行；verdict=OK（关系钉住）
- 覆盖表: 条目=R-056；后果=A；可达=host（编译期 aarch64）；现有测试=`const _: () = assert!(BUMP_BASE % BUMP_PAGE_SIZE == 0)`；变红改动=BUMP_BASE+1；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=host（编译期 aarch64）；现有测试=const assert BUMP_SIZE 对齐；变红改动=BUMP_SIZE+1；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=host（编译期 aarch64）；现有测试=const assert KERN_PHYS_BASE+KERN_SIZE<=BUMP_BASE；变红改动=KERN_SIZE 撑到 BUMP_BASE；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=host（编译期）；现有测试=const assert size_of::<BootStorage>()<=16KiB；变红改动=BootStorage 超 16KiB；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=host（编译期）；现有测试=const assert WIRE_MODULE_CAP>=NR_BOOT_MODULES；变红改动=WIRE_MODULE_CAP 降到 11；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=host（编译期）；现有测试=const assert name_slot 名长<NAME_SLOT；变红改动=NAME_SLOT 改 5；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=host（编译期）；现有测试=const assert NAME_POOL 序与 MODULE_NAMES 对账；变红改动=调换 MODULE_NAMES 顺序；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-063；后果=A；可达=host（编译期）；现有测试=const assert 槽 NUL 终止；变红改动=name_slot 不写终止符；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-064；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh 的 magic 正例与 bad-sig 停机负例；变红改动=magic 比较取反；已执行=未执行；verdict=OK（qemu 正负例均有）
- 覆盖表: 条目=R-065；后果=A；可达=qemu；现有测试=test-riscv64-boot-full.sh / test-smp-aps-aarch64.sh 的 12 模块整启动；变红改动=调用点传 11 槽表；已执行=未执行；verdict=OK（qemu 正例）
- 覆盖表: 条目=R-066；后果=A；可达=qemu；现有测试=同上（模块落地页不压内核）；变红改动=模块池挪进内核区间；已执行=未执行；verdict=OK（qemu 正例；断言本身无负例）
- 覆盖表: 条目=R-067；后果=A；可达=qemu；现有测试=同上整启动（模块体拷贝）；变红改动=拷贝长度用错；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=qemu；现有测试=同上（页尾清零）；变红改动=去掉 write_bytes；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=qemu；现有测试=同上（名字落地可读）；变红改动=名字长度取错；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh（DTB 头读取）；变红改动=头长 40→48；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=qemu；现有测试=同上（整 DTB 切片）；变红改动=用错长度；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-072；后果=C；可达=无（DTB 容器已由 fdt_layout::validate 先验，测试里没有走到该 Err 的夹具）；现有测试=无；变红改动=删该 halt 臂；已执行=未执行；verdict=不适用(无夹具可达；按 C 类记录) 
- 覆盖表: 条目=R-073；后果=C；可达=无（memmap 容量/保留形状错误无夹具）；现有测试=无；变红改动=expect 改 unwrap_or；已执行=未执行；verdict=不适用(无夹具可达；按 C 类记录)
- 覆盖表: 条目=R-074；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh（表解引用经 magic 闸）；变红改动=去掉 magic 闸；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=qemu；现有测试=整启动（常量不相交时断言只作正例）；变红改动=把 bump 池挪进 DTB 区；已执行=未执行；verdict=OK（qemu 正例；断言无负例）
- 覆盖表: 条目=R-076；后果=A；可达=qemu；现有测试=同上；变红改动=把表放进 bump 池；已执行=未执行；verdict=OK（同上）
- 覆盖表: 条目=R-077；后果=D；可达=n/a；现有测试=n/a；变红改动=n/a；已执行=n/a；verdict=不适用(纯注释行，无可测行为)
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=gates::tests::in_memmap_range_accepts_contained_span（首条 assert）；变红改动=`end <= r_end`→`end < r_end`；已执行=101（该测试 FAILED）；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=同测试第二条 assert；变红改动=同上；已执行=101（同一测试 FAILED）；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=gates::tests::in_memmap_range_rejects_past_the_end；变红改动=删 `end <= r_end` 判据；已执行=未执行（由 R-078 同一函数已证判别力）；verdict=OK

SUBAGENT WORK END
