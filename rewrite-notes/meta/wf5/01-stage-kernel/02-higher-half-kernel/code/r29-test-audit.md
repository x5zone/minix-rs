<!-- wf5 {"body_sha": "e6e53902410d8bc3c1159715cb2dcb081d434d356637a197b9f259af07e3fcbb", "commit": "c6804b29b149c6f10422eeb545736e99b8e8eb9c", "dispatch": "ses_wf502highecode29testaa1d2f390f43a", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r29-95158d91/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r29-95158d91/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r29", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- 变异: os/arch/src/arch/paging_ext.rs:PageSize::KIB_4 + 把 `Self(4096)` 改成 `Self(2048)`，page_size_tests::named_sizes_have_their_byte_values 立刻红（exit 101），改回后 297 项全绿。
- [P3] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — 测试自身正确性：[test_bsp_finish_booting_step_5_7_side_effects](os/kernel/src/lib.rs) 名指 bsp_finish_booting，实际只调用 SmpState::note_context_switch 并手写 fpu_presence 后断言这两个字段，删掉 bsp_finish_booting 的 Step 5/7 它仍绿；[test_from_active_root_does_not_allocate_via_new_mock_path](os/kernel/src/lib.rs) 声称证明 from_active_root 不清根，但 mock 上两种构造的 mappings 都为空，只有 root_paddr 保真被断言 — 前者改名（或把 Step 5/7 抽成可测 helper 后调用），后者改名并补可观测断言（root 页内容哨兵）或删掉过度声称的注释 — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§1.2, body-ch12:§2.4
- §Ch1. 核心抽象 OK — 对照: body-ch12:§1.1, body-ch12:§1.2, §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）
- §Ch2. 四条不变量 OK — 对照: body-ch12:§1.2, body-ch12:§2.4, body-ch12:§2.5, fact:fact#F1, fact:fact#F3
- §Ch3. 决策清单 OK — 对照: body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.2A 两段式布局：unpaged 段与高半段, body-ch12:§2.3, body-ch12:§2.5, fact:fact#F4
- §Ch4. 衔接声明 OK — 对照: body-ch12:§1.3, body-ch12:§2.2, §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）

## Probes

- CE-01: PASS — evidence: 表：failures=[]，CE-01 不在 warnings（code-excellence 机械层由引擎预跑，本角色不重跑）
- CE-08: PASS — evidence: 表："CE-08": "REPORT"、warnings 含 CE-08、failures=[]；测试面复核见下覆盖表与 Findings 的变异行（13 条 A/B 变异全部 exit 101）
- CE 分工: CE-02/CE-05/CE-06 的语义判断归 design-review；本角色只核 CE-01 边界与 CE-08 测试面（表：它们列于 warnings、failures=[]，无 FAIL 需报 FATAL）
- 基线: 宿主全套绿：minix-kernel --features mock 880 单测 + 10 集成（全绿，8+3 ignored）；minix-arch --features runtime-window 297；minix-boot 272；minix-elf 29；kernel-image --lib 24
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts（preferred().size()=GIB_1、fallback().size()=MIB_2、validate()=Ok，两值都必须 ∈ HUGE_PAGE_SIZES）+ validate_rejects_impossible_static_configurations；变红改动=MockBootArch::HUGE_PAGE_SIZES 删去 MIB_2 → validate 返回 InvalidFallback、detect unwrap 红；已执行=未执行（本轮 13 条 A/B：R-006/010/011/018/028/033/038/047/064/067/074/079/080）；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts（preferred().size()==GIB_1）；变红改动=MockBootArch::HUGE_PAGE_SIZE 改 MIB_2 → validate 返回 InvalidPreferred、unwrap 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts（fallback().size()==MIB_2）；变红改动=MockBootArch::FALLBACK_HUGE_PAGE_SIZE 改 KIB_4 → validate 返回 InvalidFallback、unwrap 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=page_size_tests::default_split_huge_reports_not_supported（MockPaging 未覆写 split_huge，命中的就是默认实现）；变红改动=默认体由 Err(NotSupported) 改 Ok(false) → 该测试红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=page_size_tests::default_split_huge_reports_not_supported（断言 err()==Some(PageTableError::NotSupported)）；变红改动=默认体改 Ok(false) → 该测试红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_impossible_static_configurations（wrong_base → Err(InvalidBasePageSize)，断言在 R-031/R-032 行）；变红改动=`if self.base_page_size != base` 改 `if false && …` → wrong_base 得 Ok、断言红；已执行=EXIT=101；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_impossible_static_configurations（zero_limit → Err(InvalidPhysAddrLimit)）；变红改动=`if self.phys_addr_limit == 0` 改 `if false` → zero_limit 得 Ok、断言红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_impossible_static_configurations（tiny_fallback → Err(InvalidFallback)）；变红改动=fallback 三分支整块短路 → tiny_fallback 得 Ok（只删首合取项不红：contains 兜住 KIB_4）；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_impossible_static_configurations（swapped → Err(InvalidPreferred)）；变红改动=preferred 三分支整块短路 → swapped 得 Ok、断言红；已执行=EXIT=101（与 R-033 同一次运行）；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=page_size_tests::named_sizes_have_their_byte_values（KIB_4.bytes()==4096）；变红改动=KIB_4 改 Self(2048)；已执行=EXIT=101；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=page_size_tests::named_sizes_have_their_byte_values（MIB_2.bytes()==1<<21）；变红改动=MIB_2 改 Self(1<<20)；已执行=EXIT=101；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=page_size_tests::named_sizes_have_their_byte_values（GIB_1.bytes()==1<<30）；变红改动=GIB_1 改 Self(1<<29)；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=page_size_tests::construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(0)==None）；变红改动=判据并入 `bytes == 0 ||` → 0 被接受；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=同测试（try_from_bytes(2048)==None）；变红改动=删下界 `bytes >= 4096` → 2048 被接受；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=同测试（try_from_bytes(3000)==None）；变红改动=is_power_of_two() 换 `bytes % 1000 == 0` → 3000 被接受；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=同测试（try_from_bytes(4095)==None）；变红改动=is_power_of_two() 换 `bytes % 5 == 0` → 4095 被接受；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=同测试（try_from_bytes(6144)==None）；变红改动=is_power_of_two() 换 `bytes % 3 == 0` → 6144 被接受；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=同测试（try_from_bytes(4096)==Some(KIB_4)）；变红改动=下界改 `> 4096`；已执行=EXIT=101；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=同测试（try_from_bytes(8192)==Some(PageSize(8192))）；变红改动=加上界 `bytes <= 4096` → 8192 被拒；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts（detect::<MockBootArch>().unwrap() 成功）；变红改动=validate 的 preferred 块短路（同 R-033 变异）→ detect 返回 Err、unwrap 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=同测试（base_page_size()==KIB_4）；变红改动=detect 里 base 改取 FALLBACK_HUGE_PAGE_SIZE → validate 报 InvalidBasePageSize、unwrap 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=同测试（phys_addr_limit()==1<<52）；变红改动=改返回 1<<40 → 断言红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=同测试（preferred().size()==GIB_1）；变红改动=HUGE_PAGE_SIZE 改 MIB_2 → validate 报 InvalidPreferred、unwrap 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=同测试（preferred().supported()）；变红改动=supports_huge_page(GIB_1) 恒 false → 断言红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=同测试（fallback().size()==MIB_2）；变红改动=FALLBACK 改 GIB_1 → validate 报 InvalidFallback、unwrap 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=同测试（fallback().supported()）；变红改动=supports_huge_page(MIB_2) 恒 false → 断言红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=同测试（validate()==Ok(())）；变红改动=validate 恒 Err → 断言红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=page_size_tests::detect_rejects_untrusted_phys_addr_limit（注入 phys_addr_limit Err → result.err()==Some(InvalidPhysAddrLimit)）；变红改动=`.map_err(...)?` 改 `.unwrap_or(1)` → detect 返回 Ok；已执行=EXIT=101；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_impossible_static_configurations（zero_limit 断言，R-029/R-030 同一 assert_eq）；变红改动=`if self.phys_addr_limit == 0` 改 `if false` → 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=同测试（期望 Err(InvalidPhysAddrLimit)）；变红改动=同上；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=同测试（wrong_base 的 assert_eq 头）；变红改动=`if false && base 校验` → 红；已执行=EXIT=101（同 R-006）；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=同测试（期望 Err(InvalidBasePageSize)）；变红改动=同上；已执行=EXIT=101（同 R-006）；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=同测试（swapped → Err(InvalidPreferred)）；变红改动=preferred 三分支整块 `if false` → 红（仅首合取项短路则 exit 0：ordering 合取项兜住同一输入，测试注释已自认）；已执行=EXIT=101；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=同测试（tiny_fallback 的 assert_eq 头）；变红改动=fallback 三分支整块短路 → 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=同测试（期望 Err(InvalidFallback)）；变红改动=同上；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=page_size_tests::usize_round_trip_is_checked_not_truncating（try_from_usize(size.bytes() as usize)==Some(size)）；变红改动=try_from_usize 恒 None → 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-037；后果=A；可达=host；现有测试=同测试（try_as_usize()==Some(size.bytes() as usize)）；变红改动=try_as_usize 恒 None → 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-038；后果=A；可达=host；现有测试=同测试（try_from_usize(0)==None）；变红改动=try_from_usize 改 `Some(Self(bytes))` → 0 被接受；已执行=EXIT=101；verdict=OK
- 覆盖表: 条目=R-039；后果=A；可达=host；现有测试=page_size_tests::default_split_huge_reports_not_supported（MockPaging 未覆写 → 默认实现 err==NotSupported）；变红改动=默认体改 Ok(false)；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-040；后果=A；可达=qemu；现有测试=编译期 `const _: () = assert!(NR_BOOT_MODULES == 12)`（bootface.rs，仅交叉目标编译；minix-boot 的 12 项数组另有一重） ；变红改动=NR_BOOT_MODULES 改 11 → const 断言编译失败；已执行=未执行（需交叉构建）；verdict=OK
- 覆盖表: 条目=R-041；后果=B；可达=host；现有测试=gates::bootface_layout_constants_are_pinned（numeric(a64,"const BUMP_SIZE")==0x0200_0000）+ gates::bootface_span_literals_are_pinned（字面量串）；变红改动=BUMP_SIZE 改 0x0100_0000 → 两测试红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-042；后果=A；可达=host；现有测试=编译期 `assert!(BUMP_BASE % BUMP_PAGE_SIZE == 0)` + gates::bootface_layout_constants_are_pinned（BUMP_BASE 字面量串与 bump 区间在 DRAM 内的推导）；变红改动=BUMP_BASE 改 DRAM_BASE+0x0400_0001 → const 断言编译失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-043；后果=A；可达=host；现有测试=编译期 `assert!(BUMP_SIZE % BUMP_PAGE_SIZE == 0)` + gates::bootface_layout_constants_are_pinned（BUMP_SIZE==0x0200_0000）；变红改动=BUMP_SIZE 改 0x0200_0001 → const 断言编译失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-044；后果=A；可达=host；现有测试=编译期 `assert!(KERN_PHYS_BASE + KERN_SIZE <= BUMP_BASE)` + gates::bootface_bases_match_linker_scripts（KERN_PHYS_BASE 对 aarch64.ld 逐值对账）；变红改动=BUMP_BASE 降到 0x405F_0000（< 0x4060_0000）→ const 断言编译失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-045；后果=A；可达=qemu；现有测试=编译期 `assert!(size_of::<BootStorage>() <= 16*1024)`（bootface_common.rs，仅交叉目标编译；全仓无宿主等价断言）；变红改动=BootStorage 模块数组扩容过 16 KiB → 编译失败；已执行=未执行（需交叉构建）；verdict=OK
- 覆盖表: 条目=R-046；后果=A；可达=qemu；现有测试=编译期 `assert!(WIRE_MODULE_CAP >= NR_BOOT_MODULES)`（同上仅交叉目标）；变红改动=WIRE_MODULE_CAP 降为 8 → 编译失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-047；后果=B；可达=host；现有测试=gates::bootface_layout_constants_are_pinned（KERN_SIZE==0x40_0000）+ bootface_span_literals_are_pinned（字面量串）+ check-layout L9（CI，实测 ELF 跨度==KERN_SIZE）；变红改动=KERN_SIZE 改 0x60_0000 → 字面量测试红；已执行=EXIT=101；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=qemu；现有测试=编译期块 `assert!(want.len() < NAME_SLOT)`（仅交叉目标）；变红改动=NAME_SLOT 改 4 → 最长名 "memory" 触发断言、编译失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-049；后果=A；可达=qemu；现有测试=编译期块 `assert!(got[j] == want[j])`（NAME_POOL 与 MODULE_NAMES 对位）；变红改动=build_name_pool 取下标 i+1 → 编译失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=qemu；现有测试=编译期块 `assert!(got[want.len()] == 0)`；变红改动=name_slot 不再留 NUL 终止 → 编译失败；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=qemu；现有测试=qemu os/qemu-tests/test-kernel-image-riscv64-bootface.sh 的 bad_sig_case（坏 magic 表 → 必须出现 "no BootFileTable (chosen)" 停机）；变红改动=table_magic_ok 恒 true → bad-sig 不再停机、脚本 fail；已执行=未执行（qemu 腿本轮未跑）；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=qemu；现有测试=无可达输入：WIRE_MODULE_CAP >= NR_BOOT_MODULES 由 R-046 编译期钉住，唯一调用点传 BootStorage 的模块分区；变红改动=WIRE_MODULE_CAP 降到 12 以下 → R-046 先编译失败（断言本身不可达）；已执行=n/a；verdict=不适用(断言由编译期容量关系保证不可达)
- 覆盖表: 条目=R-053；后果=A；可达=host；现有测试=gates::module_dest_gate_rejects_kernel_overlap_and_overflow（谓词级：重叠/两向溢出均拒）+ qemu 正跑（dest 出自 bump，R-044 保证在镜像之上）；变红改动=module_dest_ok 恒 true → 谓词测试红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-054；后果=A；可达=qemu；现有测试=qemu os/qemu-tests/test-riscv64-boot-full.sh（12 模块完整自举拷入）与 test-smp-aps-aarch64.sh 同类正跑；变红改动=copy 长度改 len+1 → 只有真机副作用，无宿主断言可红（unsafe 前提不属本角色）；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=qemu；现有测试=qemu 正跑（严格门 KernelInfo::validate_view 逐位比对模块名，名字错位会在 kmain 前 panic）；变红改动=slot 偏移用 (i+1)*NAME_SLOT；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=qemu；现有测试=qemu 正跑（landed &str 交给严格门）；变红改动=from_utf8_unchecked 的 n 用 NAME_SLOT（尾部 NUL 进 str）→ 严格门名字比较失败；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=host；现有测试=gates::dtb_bounded_accepts_a_span_below_the_kernel 等 6 项（边界/越界/溢出/窗口）+ qemu 坏 DTB 负例；变红改动=dtb_bounded 恒 true → 宿主测试红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=host；现有测试=同 R-057 的 gates::dtb_bounded_* 组；变红改动=dtb_bounded 恒 true → 宿主测试红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=qemu；现有测试=无（防御臂）；变红改动=n/a；已执行=n/a；verdict=不适用(QEMU 在交付前拒绝畸形 DTB，且 fdt_layout::validate 先行，无构造输入)
- 覆盖表: 条目=R-060；后果=A；可达=qemu；现有测试=qemu bad_memory_case（/memory status disabled → 断言 "DTB memmap rejected" 停机）；变红改动=collect_owned 的 Err 臂改为忽略 → 脚本红；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=qemu；现有测试=qemu bootface B1/B2/B3 正跑 + bad-sig + overlap_table_case（表落 bump 池 → 断言停机）；变红改动=去掉 select_boot_table/magic/overlap 校验 → 对应负例红；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=qemu；现有测试=n/a（注释行：说明复用已读 total、不再做第二次 unsafe 头读）；变红改动=n/a；已执行=n/a；verdict=不适用(注释行，无行为可测)
- 覆盖表: 条目=R-063；后果=A；可达=host；现有测试=gates::in_memmap_range_accepts_contained_span（0x1000+0x1000 含于 [0x1000,0x2000)）；变红改动=pa>=base 改 pa>base → 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-064；后果=A；可达=host；现有测试=同测试（0x1800+0x800 恰触上界）；变红改动=end<=r_end 改 end<r_end → 红（同一测试先红在 R-063 行）；已执行=EXIT=101；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=host；现有测试=gates::in_memmap_range_rejects_past_the_end（0x1f00+0x200 越上界）；变红改动=end<=r_end 改 pa<r_end → 被接受 → 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=host；现有测试=同测试（0x0f00+0x200 在下界外）；变红改动=pa>=base 改 end>=base → 被接受 → 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=host；现有测试=gates::in_memmap_range_rejects_overflowing_span（pa+len 回绕必须拒）；变红改动=checked_add 改 wrapping_add → 红；已执行=EXIT=101；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=host；现有测试=gates::dtb_bounded_accepts_a_span_below_the_kernel（恰从 dram_base 起仍接受）；变红改动=dtb_pa>=dram_base 改 > → 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=host；现有测试=gates::dtb_bounded_accepts_a_span_above_the_kernel（内核尾之后接受）；变红改动=内核不重叠析取 `||` 改 `&&` → 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=host；现有测试=gates::dtb_bounded_rejects_a_span_past_dram_end（越过 dram_end 必须拒）；变红改动=end<=dram_end 改 end<=dram_end+0x1000 → 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=host；现有测试=gates::dtb_bounded_rejects_an_overlap_at_the_kernel_boundary 前半（0x4fff_f000+0x1000 恰触内核下界仍接受）；变红改动=end<=kern_phys_base 改 end<kern_phys_base → 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=host；现有测试=同测试后半（0x4fff_f800+0x1000 越界必须拒）；变红改动=内核重叠判据整段改 true → 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=host；现有测试=gates::dtb_bounded_accepts_a_span_starting_at_the_kernel_end（恰从内核尾起接受）；变红改动=dtb_pa >= kern_end 改 > → 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=host；现有测试=gates::module_table_gate_rejects_short_tables（12>=12 必须真）；变红改动=entries>=required 改 > → 红；已执行=EXIT=101；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=host；现有测试=同测试（11 必须拒）；变红改动=entries>=required-1 → 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=gates::module_gate_rejects_basename_mismatch（"kernel.elf" vs "ds" → BasenameMismatch）；变红改动=basename 块整段 `if false` → 接受 → 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=host；现有测试=gates::module_gate_rejects_zero_length；变红改动=删 len==0 判据 → 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=gates::module_gate_rejects_source_outside_memmap；变红改动=删 memmap 判据 → 红；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=gates::module_gate_rejects_source_overlapping_bump；变红改动=bump 判据改 false → 红；已执行=EXIT=101；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=gates::module_gate_accepts_a_clean_candidate（/a/b/ds 归一为 ds → None）；变红改动=got_n!=want_n 改 got_n<=want_n → 干净候选被拒；已执行=EXIT=101；verdict=OK
- 变异存活: R-033 的单合取项变异（preferred 首项短路）exit 0，由 ordering 合取项兜住同一输入；测试注释已自认该合取项对此架构不可独立观测，不记 finding
- 回读: test_from_active_root_does_not_allocate_via_new_mock_path 的“不清根”在 mock 上不可观测（两种构造 mappings 均为空），见 Findings 的 P3

SUBAGENT WORK END
