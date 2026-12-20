<!-- wf5 {"body_sha": "3070943e7c85959192c40327034d91737e46cc8bf43764896152c631fd14b704", "commit": "4f846ad0edc255b7f125e3bdf7e4bca022b190ae", "dispatch": "ses_wf502highecode52testa7d95e92362c0", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r52-e5566463/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r52-e5566463/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r52", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P2] §Ch2. 四条不变量 — 测试完备性：[huge_page_layout_is_static](os/arch/src/arch/paging_ext.rs) 的 `fallback_listed` 条件没有负例，`huge_page_layout_checks_all_three_static_conditions` 只覆盖 preferred 不在列表、fallback 等于基页、preferred < fallback 三种；删掉返回表达式里的 `fallback_listed &&` 后整个 minix-arch lib 套件仍绿（299 passed，exit 0），于是 `sizes=[GIB_1]`、`preferred=GIB_1`、`fallback=MIB_2` 这种「fallback 未声明」的布局会被误判为静态合法，各架构 const 断言也拦不住（positive 断言对更宽松的实现恒真）。 — 补一条 `assert!(!huge_page_layout_is_static(&[PageSize::GIB_1], PageSize::GIB_1, PageSize::MIB_2));`（或把它并进现有用例），并视需要把设计句改成「四条件」。 — 依据: §Ch2. 四条不变量

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch2. 四条不变量 RESOLVED — F-8a2dfe7ba35b — "`BootPageSupport::validate` 只保留运行期物理地址上界检查"
- §Ch2. 四条不变量 OPEN — 依据: §Ch2. 四条不变量（本轮新 [P2]：huge_page_layout_is_static 的 fallback 成员条件无负例）
- §Ch3. 决策清单 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch4. 衔接声明 RESOLVED — F-74cdc720bec7 — "`module_gate` 不收 `slot`"
- §Ch4. 衔接声明 RESOLVED — F-f21d971c4a26 — "`/chosen` 查找收敛到单一 `chosen_property`"

## Probes

- CE-01: PASS — evidence: 表：failures=[]，CE-01 不在 warnings
- CE-02: REPORT — evidence: 表：warnings 含 CE-02（非 FAIL，不报 FATAL finding）
- CE-03: PASS — evidence: 表：failures=[]，CE-03 不在 warnings
- CE-04: PASS — evidence: 表：failures=[]，CE-04 不在 warnings
- CE-05: REPORT — evidence: 表：warnings 含 CE-05（非 FAIL，不报 FATAL finding）
- CE-06: REPORT — evidence: 表：warnings 含 CE-06（非 FAIL，不报 FATAL finding）
- CE-07: PASS — evidence: 表：failures=[]，CE-07 不在 warnings
- CE-08: REPORT — evidence: 表：{"CE-08": "REPORT"}；warnings=[CE-02,CE-05,CE-06,CE-08]；failures=[]；freeze_failures=[]
- 变异: os/arch/src/arch/paging_ext.rs:huge_page_layout_is_static + 9 组变异：8 组被现有测试杀死（exit 101，落点见 R-005/R-006/R-045/R-073/R-074/R-077 行），删掉 `fallback_listed` 后整套 minix-arch lib 仍绿（299 passed，exit 0）→ 已写成 [P2]
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=各架构 HugePages 实现旁的 const 断言 huge_page_layout_is_static（os/arch/src/arch/paging.rs:1089、x86_64/paging.rs:1352、arm64/paging.rs:1267、riscv64/paging.rs:1276）+ MockPaging::HUGE_PAGE_SIZES；变红改动=从 MockPaging::HUGE_PAGE_SIZES 删掉 HUGE_PAGE_SIZE → const 断言编译失败；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=同上 const 断言要求 preferred 在列表内且大于 fallback，boot_policy 测试消费 preferred.size()；变红改动=MockPaging::HUGE_PAGE_SIZE 改为 KIB_4 → const 断言失败；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=同上 const 断言要求 fallback 在列表内且大于 4KiB；变红改动=MockPaging::FALLBACK_HUGE_PAGE_SIZE 改为 KIB_4 → const 断言失败；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported；变红改动=默认实现改 Ok(false)；已执行=exit 101（同 R-005 变异）；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported（assert_eq!(…err(), Some(NotSupported))）；变红改动=`Err(PageTableError::NotSupported)` → `Ok(false)`；已执行=exit 101（cargo test -p minix-arch --features runtime-window --lib default_split_huge_reports_not_supported）；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=validate_rejects_zero_phys_addr_limit；变红改动=`== 0` → `== u64::MAX`；已执行=exit 101（cargo test -p minix-arch --features runtime-window --lib validate_rejects_zero_phys_addr_limit）；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values；变红改动=PageSize::KIB_4 改为 Self(2048)；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values；变红改动=PageSize::MIB_2 改为 1 << 20；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values；变红改动=PageSize::GIB_1 改为 1 << 29；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes；变红改动=try_from_bytes 首行加 `if bytes == 0 { return Some(Self(0)); }`；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes；变红改动=下界 4096 → 2048；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes；变红改动=删去 is_power_of_two 条件；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes；变红改动=下界 4096 → 4095；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes；变红改动=删去 is_power_of_two 条件；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes；变红改动=下界 4096 → 4097；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes；变红改动=返回 Some(Self(bytes)) 改为 Some(Self(4096))；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（runtime-window）；变红改动=让 MockBootArch::Paging 的 detect 失败；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=MockPaging::PAGE_SIZE 改 8192；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=MockPaging::phys_addr_limit 返回 1 << 48；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=MockPaging::HUGE_PAGE_SIZE 改 MIB_2；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=supports_huge_page 对 preferred 恒 false；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=MockPaging::FALLBACK_HUGE_PAGE_SIZE 改 GIB_1；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=supports_huge_page 对 fallback 恒 false；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=validate 恒 Err；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=detect_rejects_untrusted_phys_addr_limit；变红改动=map_err 改为 InvalidBasePageSize；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating；变红改动=try_from_usize 恒 None；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating；变红改动=try_as_usize 恒 None；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating；变红改动=try_from_bytes(0) 返回 Some；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=validate_rejects_zero_phys_addr_limit；变红改动=validate 恒 Ok；已执行=exit 101（R-006 的镜像变异）；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=validate_rejects_zero_phys_addr_limit；变红改动=同 R-029；已执行=exit 101（R-006 的镜像变异）；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=huge_page_layout_checks_all_three_static_conditions；变红改动=删去 preferred_listed；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=huge_page_layout_checks_all_three_static_conditions；变红改动=删去 `fallback.bytes() > PageSize::KIB_4.bytes()`；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=huge_page_layout_checks_all_three_static_conditions；变红改动=删去 `preferred.bytes() > fallback.bytes()`；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported；变红改动=默认实现改 Ok(false)；已执行=exit 101（同 R-005 变异）；verdict=OK
- 覆盖表: 条目=R-035；后果=B；可达=host；现有测试=bad_base_arch::detect_rejects_non_page_size_base；变红改动=BadBasePaging::PAGE_SIZE 改 4096 → detect 成功、期望 Err 失败；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=无（BadBasePaging 的 trait 转发，detect 测试只实例化不调用）；变红改动=无从 detect 测试变红；已执行=未执行；verdict=不适用(理由: 测试夹具按 Paging trait 转发的 unsafe 方法，被审路径不调用，无独立逻辑)
- 覆盖表: 条目=R-037；后果=A；可达=host；现有测试=无（同 R-036）；变红改动=无从 detect 测试变红；已执行=未执行；verdict=不适用(理由: 同 R-036，夹具转发)
- 覆盖表: 条目=R-038；后果=A；可达=host；现有测试=无（同 R-036）；变红改动=无从 detect 测试变红；已执行=未执行；verdict=不适用(理由: 同 R-036，夹具转发)
- 覆盖表: 条目=R-039；后果=A；可达=host；现有测试=无（同 R-036）；变红改动=无从 detect 测试变红；已执行=未执行；verdict=不适用(理由: 同 R-036，夹具转发)
- 覆盖表: 条目=R-040；后果=B；可达=host；现有测试=无（detect 在基页大小处提前返回，不读该常量）；变红改动=无从该测试变红；已执行=未执行；verdict=不适用(理由: 夹具常量只为满足 HugePages 约束，被审路径不消费)
- 覆盖表: 条目=R-041；后果=B；可达=host；现有测试=无（同 R-040）；变红改动=无从该测试变红；已执行=未执行；verdict=不适用(理由: 同 R-040，夹具常量)
- 覆盖表: 条目=R-042；后果=B；可达=host；现有测试=无（同 R-040）；变红改动=无从该测试变红；已执行=未执行；verdict=不适用(理由: 同 R-040，夹具常量)
- 覆盖表: 条目=R-043；后果=A；可达=host；现有测试=detect_rejects_non_page_size_base 的 assert_eq(err, InvalidBasePageSize)；变红改动=detect 忽略基页错误返回 Ok；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-044；后果=A；可达=qemu（bin 只在交叉目标编译）；现有测试=编译期 const 断言（每次交叉构建执行）；变红改动=NR_BOOT_MODULES 改 13 → 编译失败；已执行=未执行（本轮无交叉构建）；verdict=OK
- 覆盖表: 条目=R-045；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned；变红改动=BUMP_SIZE 0x0200_0000 → 0x0100_0000；已执行=exit 101（cargo test -p kernel-image --lib bootface_layout_constants_are_pinned）；verdict=OK
- 覆盖表: 条目=R-046；后果=A；可达=qemu（交叉编译期）；现有测试=const 断言；变红改动=BUMP_BASE 加 1 → 编译失败；已执行=未执行（本轮无交叉构建）；verdict=OK
- 覆盖表: 条目=R-047；后果=A；可达=qemu（交叉编译期）；现有测试=const 断言；变红改动=BUMP_SIZE 改 0x0200_0001 → 编译失败（R-045 的宿主 pin 同时红）；已执行=未执行（本轮无交叉构建）；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=qemu（交叉编译期）；现有测试=const 断言；变红改动=BUMP_BASE 改 DRAM_BASE（小于镜像尾）→ 编译失败；已执行=未执行（本轮无交叉构建）；verdict=OK
- 覆盖表: 条目=R-049；后果=A；可达=qemu（交叉编译期）；现有测试=const 断言；变红改动=BootStorage 增加超过 16KiB 的字段 → 编译失败；已执行=未执行（本轮无交叉构建）；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=qemu（交叉编译期）；现有测试=const 断言；变红改动=WIRE_MODULE_CAP 降到 11 → 编译失败；已执行=未执行（本轮无交叉构建）；verdict=OK
- 覆盖表: 条目=R-051；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned（KERN_SIZE == 0x40_0000）+ check-layout L9；变红改动=KERN_SIZE 改 0x80_0000 → 宿主 pin 红；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=qemu（编译期 const 求值）；现有测试=build_name_pool 在编译期对 12 个名字逐一执行该断言；变红改动=任一 MODULE_NAMES 达到 16 字节 → 编译失败；已执行=未执行（本轮无交叉构建）；verdict=OK
- 覆盖表: 条目=R-053；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh B2（表被消费）+ bad-sig 负例（magic 不符即 halt）；变红改动=magic 比较恒真 → bad-sig 负例失败；已执行=未执行（QEMU 不在本轮）；verdict=OK
- 覆盖表: 条目=R-054；后果=A；可达=qemu；现有测试=const 断言 R-050 保证 WIRE_MODULE_CAP ≥ 12 + fill_modules 传入 wire 模块表；变红改动=WIRE_MODULE_CAP 降到 11 → 编译期 const 断言先失败；已执行=未执行（本轮无交叉构建）；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=qemu；现有测试=module_dest_gate_rejects_kernel_overlap_and_overflow（纯函数）+ QEMU 自举；变红改动=module_dest_ok 恒 true → 宿主测试红；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=qemu；现有测试=QEMU 自举正常路径（模块体复制后由内核装载）；变红改动=copy 长度改 len - 1 → 模块被截断，完整自举链间接失败；已执行=未执行（QEMU 不在本轮）；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=qemu；现有测试=QEMU 自举正常路径（页尾清零后才交给内核）；变红改动=删去 write_bytes → 页尾残留旧内存；已执行=未执行（QEMU 不在本轮）；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=qemu；现有测试=QEMU 自举 + KernelInfo 严格门的模块名对账；变红改动=n 改为 NAME_SLOT（带尾部 NUL）→ 严格门名字不等，启动失败；已执行=未执行（QEMU 不在本轮）；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=qemu；现有测试=QEMU B4/B5/B7 + 宿主 dtb_bounded 上界判据；变红改动=跳过首个 dtb_bounded → 越界读；已执行=未执行（QEMU 不在本轮）；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=qemu；现有测试=QEMU B5/B7 + 宿主 dtb_bounded（fdt_total 二次上界）；变红改动=用 40 代替 fdt_total → 只读头部；已执行=未执行（QEMU 不在本轮）；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=qemu；现有测试=无（坏 FDT 容器在 QEMU 递入前被拒，设计已登记已知限制）；变红改动=无从合法输入抵达；已执行=未执行；verdict=不适用(理由: fdt_layout::validate 已先行校验容器，Fdt::new 失败臂是防御；坏容器由 QEMU 在递入前拒绝，已登记已知限制)
- 覆盖表: 条目=R-062；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh B5（坏 /memory status）+ B7（缺 /memory）；变红改动=忽略 DtbMemoryMap 错误 → B5/B7 失败；已执行=未执行（QEMU 不在本轮）；verdict=OK
- 覆盖表: 条目=R-063；后果=A；可达=qemu；现有测试=QEMU B2/B6 + magic gate（bad-sig 负例）；变红改动=从 filter 链删去 table_magic_ok → bad-sig 负例走不到预期 halt；已执行=未执行（QEMU 不在本轮）；verdict=OK
- 覆盖表: 条目=R-064；后果=A；可达=qemu；现有测试=const 断言（BUMP_BASE 2MiB 对齐、BUMP_SIZE > 0）+ QEMU 自举正常路径；变红改动=BUMP_SIZE 改 0 → R-047 的 const 断言先失败；已执行=未执行（本轮无交叉构建）；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=qemu；现有测试=三份 .ld 的 ASSERT + 宿主 pin + QEMU 自举；变红改动=KERN_SIZE 改 0 → .ld ASSERT/宿主 pin 先失败；已执行=未执行（本轮无交叉构建）；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=qemu；现有测试=无（注释行）；变红改动=无；已执行=未执行；verdict=不适用(理由: 注释行，无可执行行为)
- 覆盖表: 条目=R-067；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span；变红改动=`end <= r_end` → `end < r_end`；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span；变红改动=`end <= r_end` → `end < r_end`（0x1800+0x800 恰好等于区域尾）；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span；变红改动=`end <= r_end` → `end <= r_end + 1`；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span；变红改动=`end <= r_end` → `end <= r_end + 0x100`；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end；变红改动=`end <= r_end` → `end <= r_end + 0x100`；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end；变红改动=删去 `pa >= r.base.0`；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=host；现有测试=in_memmap_range_rejects_overflowing_span；变红改动=checked_add → wrapping_add；已执行=exit 101（cargo test -p kernel-image --lib in_memmap_range_rejects_overflowing_span）；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=host；现有测试=in_memmap_range_rejects_overflowing_span；变红改动=checked_add → wrapping_add；已执行=exit 101（同上）；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_below_the_kernel；变红改动=`dtb_pa >= dram_base` → `dtb_pa > dram_base`；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_above_the_kernel；变红改动=删去 `dtb_pa >= kend` 分支；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=host；现有测试=dtb_bounded_rejects_a_span_past_dram_end；变红改动=删去 `end <= dram_end`；已执行=exit 101（cargo test -p kernel-image --lib dtb_bounded_rejects_a_span_past_dram_end）；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=dtb_bounded_rejects_an_overlap_at_the_kernel_boundary（首断言）；变红改动=`end <= kern_phys_base` → `end < kern_phys_base`；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=dtb_bounded_rejects_an_overlap_at_the_kernel_boundary（次断言）；变红改动=删去 `end <= kern_phys_base`；已执行=未执行（静态核对）；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_starting_at_the_kernel_end；变红改动=`dtb_pa >= kend` → `dtb_pa > kend`；已执行=未执行（静态核对）；verdict=OK

SUBAGENT WORK END
