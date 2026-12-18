<!-- wf5 {"body_sha": "f4be798202e80c19dcfd56b2cea1a3290d6cf7d5c0be495eda1208fda4c5e8c7", "commit": "6088141713ea5cb1bfe4418ff7311d54ae1b611c", "dispatch": "ses_wf502highecode04testaf56e657908c6", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "os/qemu-tests/run_all.sh": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r04-da04ad4f/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r04-da04ad4f/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r04", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

（无）

变异: os/arch/src/arch/paging_ext.rs:detect_boot_page_support 的 phys_addr_limit 错误臂由 InvalidPhysAddrLimit 换成 InvalidBasePageSize → detect_rejects_untrusted_phys_addr_limit 红（exit 101）；同一测试面另跑 0 上界守卫删除、fallback/preferred 错误臂互换、preferred 比较反向、try_from_bytes 下界收紧，四次均红（exit 101）。

回读: 必读清单 27 项全部读完（paging_ext.rs、os/arch/src/lib.rs、kernel-image 全套、boot_alloc.rs、os/kernel/src/lib.rs 分段全读、kernel_info.rs、minix-elf、run_all.sh、设计/fact/正文与三份判据原文）；基线 `cargo test -p minix-arch --features runtime-window --lib` = 296 passed，exit 0。

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch1. 核心抽象 OK — 依据: §02-design.v4, §Ch2. 四条不变量
- §Ch3. 决策清单 OK — 依据: §02-design.v4, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — 依据: §02-design.v4, §Ch2. 四条不变量
- §Ch2. 四条不变量 RESOLVED — F-182eaecaccd4 — "正文侧的 `[ARCH]` 标记随 Ch4 的 02 对照落"
- §Ch2. 四条不变量 RESOLVED — F-5ceb57c5027c — "`NoKernelPageSize`；栈落 `.bss` 中间"
- §Ch2. 四条不变量 RESOLVED — F-b149628a2afd — "J1/J2 表中引用这些断言时按手动证据口径记"

## Probes

- CE-01: PASS — evidence: 表：{"failures": [], "freeze_failures": []}（引擎预跑，本角色不复跑 code-excellence 工具）
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=test_mock_huge_pages_capability（paging.rs:1468-1477 断言 MockPaging 的 HUGE_PAGE_SIZES==[GIB_1,MIB_2] 且 supports_huge_page 三值）；变红改动=Mock 列表删掉 MIB_2；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=同上 + detect_reports_the_mock_platform_facts 断言 preferred().size()==GIB_1；变红改动=Mock 的 HUGE_PAGE_SIZE 改 MIB_2（与 fallback 相等，validate 拒）；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=detect 测试断言 fallback().size()==MIB_2 + boot_policy falls_back_when_the_preferred_size_is_unsupported 断言选 MIB_2；变红改动=Mock fallback 改 KIB_4；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 wrong_base 断言 Err(InvalidBasePageSize)；变红改动=该臂改返回 InvalidPreferred；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=detect_rejects_untrusted_phys_addr_limit（注入物理上界失败→Err(InvalidPhysAddrLimit)）+ 同验证测试的 zero_limit；变红改动=删掉 0 上界守卫；已执行=101（M2）；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 tiny_fallback 断言 Err(InvalidFallback)；变红改动=该臂改返回 InvalidPreferred；已执行=101（M3）；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=同测试的 swapped 断言 Err(InvalidPreferred)；变红改动=preferred<=fallback 改为 >=；已执行=101（M4）；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values 断言 KIB_4.bytes()==4096；变红改动=KIB_4 改 8192；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=同测试断言 MIB_2.bytes()==1<<21；变红改动=MIB_2 改 1<<20；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=同测试断言 GIB_1.bytes()==1<<30；变红改动=GIB_1 改 1<<31；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes 断言 try_from_bytes(0)==None；变红改动=下界检查改 bytes>=0；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=同测试断言 try_from_bytes(3000)==None；变红改动=删 is_power_of_two；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=同测试断言 try_from_bytes(4095)==None；变红改动=下界改 4095；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=同测试断言 try_from_bytes(6144)==None；变红改动=删 is_power_of_two；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=同测试断言 try_from_bytes(4096)==Some(KIB_4)；变红改动=bytes>=4096 改 bytes>4096；已执行=101（M5）；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=同测试断言 try_from_bytes(8192)==Some(PageSize(8192))；变红改动=删 is_power_of_two；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 的 unwrap（M4 在此 panic: InvalidPreferred）；变红改动=preferred 比较反向；已执行=101（M4）；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=detect 测试断言 base_page_size()==KIB_4；变红改动=Mock PAGE_SIZE 改 8192；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=detect 测试断言 phys_addr_limit()==1<<52；变红改动=Mock 上界改 0；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=detect 测试断言 preferred().size()==GIB_1；变红改动=Mock preferred 改 MIB_2；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=detect 测试断言 preferred().supported()；变红改动=supports_huge_page 恒 false；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=detect 测试断言 fallback().size()==MIB_2；变红改动=Mock fallback 改 GIB_1；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=detect 测试断言 fallback().supported()；变红改动=supports_huge_page 恒 false；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=detect 测试断言 validate()==Ok(())；变红改动=preferred 比较反向（M4 时该测试先于本行 panic）；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=detect_rejects_untrusted_phys_addr_limit 断言 result.err()==Some(InvalidPhysAddrLimit)；变红改动=detect 的 map_err 换 InvalidBasePageSize；已执行=101（M1）；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 zero_limit assert_eq!；变红改动=删 0 上界守卫；已执行=101（M2）；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=同上期望值 Err(InvalidPhysAddrLimit)；变红改动=该臂换错误变体；已执行=101（M2）；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=同测试 wrong_base 的 assert_eq!；变红=该臂换错误变体；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=同上期望值 Err(InvalidBasePageSize)；变红=该臂换错误变体；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=同测试 swapped.validate()==Err(InvalidPreferred)；变红=preferred 臂换错误变体；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=同测试 tiny_fallback 的 assert_eq!；变红=fallback 臂换错误变体；已执行=101（M3）；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=同上期望值 Err(InvalidFallback)；变红=该臂换错误变体；已执行=101（M3）；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating 的 try_from_usize 断言；变红=try_from_usize 恒 None；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=同测试断言 try_as_usize()==Some(bytes)；变红=try_as_usize 恒 None；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=同测试断言 try_from_usize(0)==None；变红=下界检查放行 0；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-036；后果=B；可达=host；现有测试=signal_context.rs 常量断言（SC_MAGIC=0xc0ffee1、MF_FPU_INITIALIZED=0x1000、MF_CONTEXT_SET=0x4000、X86_FLAGS_USER=0x0CD7）；变红改动=任一常量改值；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-037；后果=B；可达=qemu（riscv 构建期）；现有测试=const assert PLIC_MAX_HARTS>=MAX_CPUS（R-038）+ PLIC_WINDOW_LEN<=0x60_0000（R-042）；变红改动=32 改 8（R-038 编译失败）；已执行=不适用（riscv 目标编译期）；verdict=OK
- 覆盖表: 条目=R-038；后果=A；可达=qemu（riscv 构建期）；现有测试=编译期断言本身（PLIC_MAX_HARTS>=MAX_CPUS）；变红改动=把 MAX_CPUS 提到 33；已执行=不适用（编译期）；verdict=OK
- 覆盖表: 条目=R-039；后果=B；可达=qemu；现有测试=device_window plic_window_covers_all_context_registers（运行时 6MiB 窗口覆盖 0x201004 等全部上下文偏移）+ R-041/R-042 的窗口包络断言；变红改动=公式去掉 hart 项（窗口缩到 2MiB）；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-040；后果=B；可达=qemu；现有测试=同 R-039 的上下文覆盖测试 + R-041/R-042；变红改动=包络改向下取整；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-041；后果=A；可达=qemu（riscv 构建期）；现有测试=编译期断言 PLIC_WINDOW_LEN 是 2MiB 倍数；变红改动=包络改成 +0xFFFFF；已执行=不适用（编译期）；verdict=OK
- 覆盖表: 条目=R-042；后果=A；可达=qemu（riscv 构建期）；现有测试=编译期断言 PLIC_WINDOW_LEN<=0x60_0000；变红改动=MAX_HARTS 提到 2048；已执行=不适用（编译期）；verdict=OK
- 覆盖表: 条目=R-043；后果=A；可达=qemu；现有测试=类型契约（注册处以具体 fn 项传参，签名不符即编译失败）+ run_all.sh 的 test-user-trap/test-paging-faultloop；变红改动=参数类型改错；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-044；后果=A；可达=qemu；现有测试=同 R-043；变红改动=参数类型改错；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-045；后果=A；可达=qemu；现有测试=同 R-043（x86 生产腿）；变红改动=参数类型改错；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-046；后果=A；可达=qemu；现有测试=同 R-043；变红改动=参数类型改错；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-047；后果=A；可达=qemu；现有测试=类型契约 + test-higher-half-aarch64/test-protection-aarch64；变红改动=u64 返回值改 (); 已执行=未执行；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=qemu；现有测试=同 R-047；变红改动=签名改错；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-049；后果=A；可达=host；现有测试=类型契约（非 a64/riscv 分支的 no-op 必须匹配调用方签名，cfg 组合在宿主上编译）；变红改动=删 no-op 分支；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=qemu；现有测试=类型契约 + aarch64/riscv 自举与调度脚本；变红改动=去掉转发；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=qemu；现有测试=类型契约 + test-higher-half-riscv64/test-timer-irq-riscv64；变红改动=签名改错；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=qemu；现有测试=同 R-051；变红改动=返回类型改 (); 已执行=未执行；verdict=OK
- 覆盖表: 条目=R-053；后果=A；可达=qemu；现有测试=test-smp-aps（x86 AP 各自 enable LAPIC 后收 IPI）；变红改动=删掉 enable 调用；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-054；后果=A；可达=qemu（riscv64 镜像构建）；现有测试=编译期 assert NR_BOOT_MODULES==12 + test-kernel-image-riscv64.sh 构建该镜像；变红改动=NR_BOOT_MODULES 改 13；已执行=不适用（需 riscv 目标全量构建）；verdict=OK
- 覆盖表: 条目=R-055；后果=B；可达=手动/qemu；现有测试=riscv64.ld ASSERT（跨度<=0x400000 且 2MiB 对齐）+ check-layout.sh L9（ELF 实测跨度=KERN_SIZE；手动，设计 §Ch2 已记口径）；变红改动=KERN_SIZE 改 0x30_0000（ASSERT 只钉上界，L9 红）；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-056；后果=B；可达=手动/qemu；现有测试=aarch64.ld ASSERT + check-layout.sh L9（aarch64 读 bootface_a64.rs）；变红改动=KERN_SIZE 改 0x30_0000；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-057；后果=B；可达=qemu（aarch64 构建）；现有测试=const assert BUMP_SIZE==0x0200_0000（R-060）+ 4KiB 整除；变红改动=改 0x0100_0000；已执行=不适用（需 aarch64 目标构建）；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=qemu（aarch64 构建）；现有测试=编译期 assert BUMP_BASE%4KiB==0；变红改动=BUMP_BASE 加 1；已执行=不适用（编译期）；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=qemu；现有测试=编译期 assert BUMP_SIZE%4KiB==0；变红改动=BUMP_SIZE 加 1；已执行=不适用（编译期）；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=qemu；现有测试=编译期 assert BUMP_SIZE==0x0200_0000；变红改动=改 0x0100_0000；已执行=不适用（编译期）；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=qemu；现有测试=编译期 assert KERN_PHYS_BASE+KERN_SIZE<=BUMP_BASE；变红改动=BUMP_BASE 下移；已执行=不适用（编译期）；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=qemu；现有测试=编译期 assert size_of::<BootStorage>()<=16KiB；变红改动=WIRE_MODULE_CAP 翻倍；已执行=不适用（编译期）；verdict=OK
- 覆盖表: 条目=R-063；后果=A；可达=qemu；现有测试=编译期 assert WIRE_MODULE_CAP>=NR_BOOT_MODULES；变红改动=NR_BOOT_MODULES 改 13；已执行=不适用（编译期）；verdict=OK
- 覆盖表: 条目=R-064；后果=A；可达=qemu；现有测试=编译期 const 块（对 12 个名字断言 want.len()<NAME_SLOT）；变红改动=MODULE_NAMES 加长名；已执行=不适用（编译期）；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=qemu；现有测试=同一 const 块断言 NAME_POOL 顺序=MODULE_NAMES；变红改动=build_name_pool 下标错位；已执行=不适用（编译期）；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=qemu；现有测试=同一 const 块断言每个槽 NUL 结尾；变红改动=name_slot 去掉 NUL；已执行=不适用（编译期）；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh 的 bad-sig 负例（错 magic→"no BootFileTable (chosen)" halt）与 bad-unaligned/bad-outside；变红改动=table_magic_ok 恒 true；已执行=未执行（qemu 脚本）；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=qemu；现有测试=不适用（防御断言：module_table 长度由 fill_modules 的固定数组类型保证，容量由 R-063 编译期断言 ≥12，无输入可构造）；变红改动=无（需先破坏类型契约，编译期先失败）；已执行=不适用；verdict=不适用（结构上不可达的防御断言）
- 覆盖表: 条目=R-069；后果=A；可达=host/qemu；现有测试=module_dest_gate_rejects_kernel_overlap_and_overflow（gates.rs 对谓词四断言：低侧/重叠/贴边/溢出）；变红改动=删 checked_add 溢出分支；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64.sh / test-kernel-image-riscv64-bootface.sh（12 模块装载与坏表负例）；变红改动=copy 长度改错；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=qemu；现有测试=同上（名字池拷贝后失败行打印模块名）；变红改动=槽偏移改错；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=qemu；现有测试=同上；变红改动=长度 n 改 NAME_SLOT；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=qemu；现有测试=dtb_bounded 宿主测试（gates.rs 六个正负例含溢出与窗口上界）+ bootface bad 地址 qemu 用例；变红改动=删 4GiB 上界；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=qemu；现有测试=同上（整块 totalsize 再验一次）+ fdt_layout 的 30+ 宿主测试；变红改动=第二次 dtb_bounded 删掉；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=qemu；现有测试=fdt_layout::validate 的宿主测试覆盖同一输入域（坏 token/越界/名字/版本等），Fdt::new 的 Err 是其后备防御臂；变红改动=删 halt 继续用坏 fdt；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=qemu；现有测试=minix-boot memmap_source.rs 的 collect_owned 宿主测试（容量、保留区形状、重复调用等大量 Err 正负例）；bin 的 expect 只是包装；变红改动=Err 时继续用半成品；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=qemu；现有测试=同 R-067（表址/魔数闸通过后才解引用）；变红改动=去掉 select_boot_table；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64.sh/test-smp-aps-aarch64.sh 自举穿过（板常量关系成立）；变红改动=BUMP_BASE 移进 DTB 区间；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=qemu；现有测试=同 R-078；变红改动=表址移进 bump 池；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=不适用；现有测试=不适用（纯注释行，无行为）；变红改动=无；已执行=不适用；verdict=不适用（注释行，不产生可执行风险）

SUBAGENT WORK END
