<!-- wf5 {"body_sha": "8135e0d798209d0af55aa869cb120e8c7f82e80ceaf4d450cd6bd974b24fa058", "commit": "321d0d67e5808a51d50f5a9c5c66a8e5e30107e8", "dispatch": "ses_wf502highecode37testadd390e96b79c", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r37-42f3c837/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r37-42f3c837/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r37", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P2] §Ch3. 决策清单 — 测试自身正确性：`BootAlloc::alloc` 的失败闭合测试钉不住它声称的守卫。把 `os/kernel/src/boot_alloc.rs:BootAlloc::alloc` 里的 `if !region.is_consistent()` 改成 `if false` 后，`cargo test -p minix-kernel --features mock --lib tests::test_alloc_fails_closed_on_corrupted_cursor` 仍然 PASS（MUT_EXIT=0）：该测试只把 `next` 设到 `end` 之外，而 `BumpRegion::alloc_pages` 对 `next > end` 本来就会返回 `None`，所以断言 `is_err()` 与「游标不动」都区分不出两层检查；守卫真正防的「区间内但未对齐的游标进入 unsafe 清零」没有任何测试。 — 最小修法：把损坏游标改成区间内未 4 KiB 对齐的值（如 `0xA000_0800`，`base=0xA000_0000`、`end=0xA000_2000`），只有 `is_consistent` 会拒绝它；仍断言 `alloc()` 为 `Err` 且 `next` 不变。 — 依据: §02-design.v4

- [P3] §02-design.v4 — 冗余：`test_from_active_root_round_trip_root_paddr` 与 `test_from_active_root_preserves_root_paddr` 覆盖同一不变式（`from_active_root` 之后 `root_paddr()` 回读等于入参），断言相同，只有输入值不同，没有新增判别力。 — 合并成一个用例（保留 `0xDEAD_BEEF_0000` 的 unusual-root 输入），或让第二个用例断言另一行为（如不同 `PteChannel` 下的差异）。

- [P3] §Ch2. 四条不变量 — 完备性：`PageSize::try_as_usize` 的 `None` 臂在 64 位宿主上不可达，现有 `usize_round_trip_is_checked_not_truncating` 只覆盖 `Some`；注释说明了它只在 32 位目标出现，但仓库没有 32 位测试腿。 — 在注释处把它登记为已知限制，或加一条 32 位目标的编译检查（若后续有 32 位腿）。

- [P3] §Ch2. 四条不变量 — 失败路径：riscv64 `jump_to_kmain` 的 `checked_sub(...).expect("higher_half: kern_virt_base must be >= kern_phys_base")` panic 臂没有测试（代码注释自认 "not exercised by tests"）；该臂只在链接常量倒置时触发，qemu 正例也无法构造。 — 保留为静态不变量守卫并在注释里写明即可；若代价可接受，可在 qemu 测试里加一条倒置常量的构造性负例。

- [P3] §Ch4. 衔接声明 — 失败路径：`land_and_store` 对非 ASCII 模块名截断的 UTF-8 回退（`Err(e) => from_utf8(&slot[..e.valid_up_to()]).unwrap_or("?")`）没有测试；公开的 `store_kernel_info` 接受任意 `&str`，一个 15 字节截断切开多字节序列的名字就能到达该分支。 — 加一个用多字节名字（如 8 个两字节字符）调用 `store_kernel_info` 的测试，断言落地的 `&str` 是合法 UTF-8 前缀。

- [P3] §02-design.v4 — 测试自身正确性（恒真断言）：`boot_identity_windows_are_2mib_and_mark_device_pieces` 的后半段 `assert_eq!(DEV_PIECE, 0x20_0000)`、`assert_eq!(IDENTITY_MAP_END % DEV_PIECE, 0)` 与对测试内新建 `id_flags` 的位检查都是常量自证，与测试名声称的「生产 builder 的窗口是 2 MiB」无关；builder 行为实际只由前半段 `query(kern_virt_base).is_some()` 覆盖。 — 删掉自证断言，或改为从 builder 产物反推（查询片边界与 `PageFlags::DEVICE`）。

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — 依据: §02-design.v4, §Ch2. 四条不变量
- §Ch2. 四条不变量 OK — 依据: §02-design.v4, §Ch1. 核心抽象
- §Ch3. 决策清单 OPEN — 依据: §02-design.v4
- §Ch4. 衔接声明 OK — 依据: §02-design.v4, §Ch3. 决策清单

## Probes

CE-01: PASS — evidence: 表：CE-01 不在 failures/warnings 中（failures: []；warnings: CE-02, CE-05, CE-06, CE-08）
- 变异: os/kernel/src/boot_alloc.rs:BootAlloc::alloc — 删除 `is_consistent` 守卫后 `tests::test_alloc_fails_closed_on_corrupted_cursor` 仍绿（MUT_EXIT=0），该测试只钉住了 `BumpRegion::alloc_pages` 的越界拒绝，没钉住守卫本身
- 未读懂处: 无（全部必读文件从头到尾读完）
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=arch::paging::tests::test_mock_huge_pages_capability（`HUGE_PAGE_SIZES` 字面量等于 `[GIB_1, MIB_2]`）；变红改动=清空该数组；已执行=未跑（字面量断言直接钉住）；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=test_mock_huge_pages_capability + page_size_tests::detect_reports_the_mock_platform_facts（`preferred().size()==GIB_1`）；变红改动=`HUGE_PAGE_SIZE` GIB_1→MIB_2；已执行=exit 101（R002.log，本轮）；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（`fallback().size()==MIB_2`）+ `validate()`；变红改动=FALLBACK MIB_2→KIB_4；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=page_size_tests::default_split_huge_reports_not_supported（默认实现返回 `Err(NotSupported)`）；变红改动=默认 `Err`→`Ok(false)`；已执行=exit 101（R039.log，本轮）；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported；变红改动=`Err(NotSupported)`→`Ok(false)`；已执行=exit 101（R039.log，本轮）；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（`wrong_base` → `Err(InvalidBasePageSize)`）；变红改动=`if self.base_page_size != base`→`if false`；已执行=exit 101（R006.log，本轮）；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（`zero_limit` → `Err(InvalidPhysAddrLimit)`）；变红改动=`if self.phys_addr_limit == 0`→`if false`；已执行=exit 101（R007.log，本轮）；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（`tiny_fallback` → `Err(InvalidFallback)`）；变红改动=fallback 臂的错误变体改掉；已执行=exit 101（R008.log，本轮）；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（`swapped` → `Err(InvalidPreferred)`）；变红改动=preferred 臂的错误变体改掉；已执行=exit 101（R009.log，本轮）；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（`KIB_4.bytes()==4096`）；变红改动=`KIB_4` 4096→8192；已执行=exit 101（编译期 E0080，R010.log）；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（`MIB_2.bytes()==1<<21`）；变红改动=`MIB_2` 改值；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（`GIB_1.bytes()==1<<30`）；变红改动=`GIB_1` 改值；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（`try_from_bytes(0)==None` 等）；变红改动=下界 `>=`→`>`；已执行=exit 101（R013.log；由 315 行先红）；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（2048→None）；变红改动=去掉 4096 下界；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（3000 非 2 的幂→None）；变红改动=去掉 `is_power_of_two`；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（4095→None）；变红改动=去掉 4096 下界；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（6144 非 2 的幂→None）；变红改动=去掉 `is_power_of_two`；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（4096→`Some(KIB_4)`）；变红改动=下界 `>=`→`>`；已执行=exit 101（R013.log；本行 315 是 panic 点）；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（8192→`Some(PageSize(8192))`，非命名尺寸）；变红改动=只接受命名尺寸；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（`detect_boot_page_support::<MockBootArch>().unwrap()`）；变红改动=detect 返回 Err；已执行=exit 101（R002.log；本行 unwrap 是 panic 点）；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（`base_page_size()==KIB_4`）；变红改动=Mock `PAGE_SIZE` 改值；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（`phys_addr_limit()==1<<52`）；变红改动=Mock 物理上限改值；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（`preferred().size()==GIB_1`）；变红改动=`HUGE_PAGE_SIZE` GIB_1→MIB_2；已执行=未跑（R002 变异在 326 行先红，未到本行）；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（`preferred().supported()`）；变红改动=`supports_huge_page` 恒 false；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（`fallback().size()==MIB_2`）；变红改动=FALLBACK MIB_2→KIB_4；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（`fallback().supported()`）；变红改动=`supports_huge_page` 恒 false；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（`validate()==Ok(())`）；变红改动=validate 拒绝合法 Mock 配置；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=detect_rejects_untrusted_phys_addr_limit（`set_phys_addr_limit_failure(true)` 后 `Err(InvalidPhysAddrLimit)`）；变红改动=`.map_err` 的错误变体改掉；已执行=exit 101（R028.log，本轮）；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（`zero_limit` 的 `assert_eq!`）；变红改动=同 R-007；已执行=exit 101（R007.log，本轮）；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（期望 `Err(InvalidPhysAddrLimit)`）；变红改动=同 R-007；已执行=exit 101（R007.log，本轮）；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（`wrong_base` 的 `assert_eq!`）；变红改动=同 R-006；已执行=exit 101（R006.log，本轮）；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（期望 `Err(InvalidBasePageSize)`）；变红改动=同 R-006；已执行=exit 101（R006.log，本轮）；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（`swapped` → `Err(InvalidPreferred)`）；变红改动=preferred 臂错误变体改掉；已执行=exit 101（R033.log，本轮）；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（`tiny_fallback` 的 `assert_eq!`）；变红改动=同 R-008；已执行=exit 101（R008.log，本轮）；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（期望 `Err(InvalidFallback)`）；变红改动=同 R-008；已执行=exit 101（R008.log，本轮）；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（`try_from_usize(size.bytes())==Some(size)`）；变红改动=usize 转换截断；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-037；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（`try_as_usize()==Some(...)`）；变红改动=返回 `None`；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-038；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（`try_from_usize(0)==None`）；变红改动=去掉下界；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-039；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported（`split_huge(0x2000).err()==Some(NotSupported)`）；变红改动=默认实现 `Ok(false)`；已执行=exit 101（R039.log，本轮）；verdict=OK
- 覆盖表: 条目=R-040；后果=A；可达=host；现有测试=编译期 `const _: () = assert!(NR_BOOT_MODULES == 12)`（12 改 13 时 workspace 编译失败，R040.log 的 E0308）；变红改动=12→13；已执行=构建期（const 求值）；verdict=OK
- 覆盖表: 条目=R-041；后果=B；可达=host；现有测试=tests::bootface_layout_constants_are_pinned（`BUMP_SIZE==0x0200_0000`）+ bootface_span_literals_are_pinned；变红改动=BUMP_SIZE→0x0100_0000；已执行=exit 101（R041.log，本轮）；verdict=OK
- 覆盖表: 条目=R-042；后果=A；可达=host；现有测试=编译期 `assert!(BUMP_BASE % BUMP_PAGE_SIZE == 0)`；变红改动=BUMP_BASE 加 1；已执行=构建期（const 求值）；verdict=OK
- 覆盖表: 条目=R-043；后果=A；可达=host；现有测试=编译期 `assert!(BUMP_SIZE % BUMP_PAGE_SIZE == 0)`；变红改动=BUMP_SIZE 加 1；已执行=构建期（const 求值）；verdict=OK
- 覆盖表: 条目=R-044；后果=A；可达=host；现有测试=编译期 `assert!(KERN_PHYS_BASE + KERN_SIZE <= BUMP_BASE)`；变红改动=KERN_SIZE 抬到越过 BUMP_BASE；已执行=构建期（const 求值）；verdict=OK
- 覆盖表: 条目=R-045；后果=A；可达=host；现有测试=编译期 `assert!(size_of::<BootStorage>() <= 16*1024)`；变红改动=结构体加字段越过 16 KiB；已执行=构建期（const 求值）；verdict=OK
- 覆盖表: 条目=R-046；后果=A；可达=host；现有测试=编译期 `assert!(WIRE_MODULE_CAP >= NR_BOOT_MODULES)`；变红改动=WIRE_MODULE_CAP 降到 11；已执行=构建期（const 求值）；verdict=OK
- 覆盖表: 条目=R-047；后果=B；可达=host；现有测试=tests::bootface_layout_constants_are_pinned（`KERN_SIZE==0x40_0000`）+ bootface_span_literals_are_pinned + check-layout L9；变红改动=KERN_SIZE→0x20_0000；已执行=exit 101（R047.log，本轮）；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=host；现有测试=无运行期测试；`NAME_POOL` 的 const 求值时由 `name_slot` 的长度断言保证（所有 `MODULE_NAMES` 均 < 16 字节，越界即编译失败）；变红改动=给 `MODULE_NAMES` 加 16 字节名字；已执行=构建期（const 求值）；verdict=OK
- 覆盖表: 条目=R-049；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh 的 bad-sig 负例（magic 不符 → `no BootFileTable (chosen)` halt）+ 宿主 `dtb_magic_ok` 谓词测试；变红改动=去掉 magic 比较；已执行=未跑 qemu（负例已存在）；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=qemu；现有测试=`BootStorage::fill_modules` 传出 `[BootModule; WIRE_MODULE_CAP]` 且 `WIRE_MODULE_CAP >= NR_BOOT_MODULES` 有编译期断言（R-046），断言结构上恒真；qemu 正例走同一调用；变红改动=WIRE_MODULE_CAP 降到 11；已执行=构建期（R-046 的 const 断言）；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=qemu；现有测试=gates::module_dest_gate_rejects_kernel_overlap_and_overflow（纯函数）+ test-kernel-image-riscv64.sh 正例（12 模块全部落 bump 页）；变红改动=module_dest_ok 恒 true；已执行=未跑 qemu；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64.sh 正例（模块字节被复制并可启动）；变红改动=复制长度改错；已执行=未跑 qemu；verdict=OK
- 覆盖表: 条目=R-053；后果=A；可达=qemu；现有测试=同上（NAME_POOL 复制后模块名可用）；变红改动=NAME_SLOT 改小；已执行=未跑 qemu；verdict=OK
- 覆盖表: 条目=R-054；后果=A；可达=qemu；现有测试=同上（落地名字是 ASCII 字面量）；变红改动=名字池写非 ASCII；已执行=未跑 qemu；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=qemu；现有测试=bootface 正例（40 字节头读取）+ dtb_bounded 宿主测试保证前置界；变红改动=去掉 40 字节前置界；已执行=未跑 qemu；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=qemu；现有测试=bootface 正例（整块 DTB 读取）；变红改动=用未校验的 fdt_total 直接切片；已执行=未跑 qemu；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=qemu；现有测试=minix_boot::fdt_layout 的 29 条宿主测试（容器校验）；该臂本身无测试，但前一行 `fdt_layout::validate` 已对同一 blob 做比 `fdt::Fdt::new`（只查 magic 与 totalsize）更强的校验，`-dtb` 通道构造不出「过 validate 而 Fdt::new 失败」的输入，属防御性重复解析；变红改动=把 Fdt::new 换成直接信任字节；已执行=未跑 qemu（不可构造负例）；verdict=OK（由 validate 的测试与严格更强的契约覆盖）
- 覆盖表: 条目=R-058；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh 的 bad-memory 负例（`/memory status=disabled` → `DTB memmap rejected` halt）；变红改动=吞掉 collect_owned 的 Err；已执行=未跑 qemu（负例已存在）；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=qemu；现有测试=bootface 正例 + B4/B6 负例（坏表址/表落 bump 池在解引用前 halt）；变红改动=去掉 select_boot_table 闸；已执行=未跑 qemu；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=qemu；现有测试=注释行；对应行为是复用上方已校验的 `fdt_total_u32` 第二次读头，bootface 正例覆盖；变红改动=重新读头并信任新长度；已执行=未跑 qemu；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=host；现有测试=tests::in_memmap_range_accepts_contained_span（`in_memmap_range(&map,0x1000,0x1000)`）；变红改动=`end <= r_end`→`end < r_end`；已执行=exit 101（R061.log，本轮）；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=host；现有测试=同测试（`0x1800,0x800` 恰好到段尾）；变红改动=同 R-061；已执行=exit 101（R061.log，本轮）；verdict=OK
- 覆盖表: 条目=R-063；后果=A；可达=host；现有测试=同测试（`0x1800,0x801` 越界 1 字节 → false）；变红改动=上界放宽 1 字节（`end <= r_end`→`end <= r_end + 1`）；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-064；后果=A；可达=host；现有测试=同测试（`0x1f00,0x101` 越界）；变红改动=同 R-063；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=host；现有测试=tests::in_memmap_range_rejects_past_the_end（`0x1f00,0x200` 越过段尾）；变红改动=`end <= r_end` 放宽；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=host；现有测试=同测试（`0x0f00,0x200` 在段前）；变红改动=`pa >= r.base` 去掉；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=host；现有测试=tests::in_memmap_range_rejects_overflowing_span（`u64::MAX-3,8` 的 `checked_add` 溢出 → false）；变红改动=`checked_add` 换成 wrapping；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=host；现有测试=同测试（区间自身 end 溢出：`wrap` 区域 `u64::MAX-1,+4`）；变红改动=区域端 `checked_add` 换成 saturating；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=host；现有测试=tests::dtb_bounded_accepts_a_span_below_the_kernel（DTB 在 kernel 之下）；变红改动=`end <= dram_end`→`end < dram_end`；已执行=exit 101（R069.log；由 360 行另一断言先红，非本行）；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=host；现有测试=tests::dtb_bounded_accepts_a_span_above_the_kernel（DTB 在 kernel 之上）；变红改动=同 R-069；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=host；现有测试=tests::dtb_bounded_rejects_a_span_past_dram_end（越过 DRAM 顶 → false）；变红改动=去掉 `end <= dram_end`；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=host；现有测试=tests::dtb_bounded_rejects_an_overlap_at_the_kernel_boundary（DTB 正好止于 kern_phys_base → true）；变红改动=`end <= kern_phys_base`→`end < kern_phys_base`；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=host；现有测试=同测试（晚 1 字节 → false）；变红改动=去掉内核区间重叠判断（`(end <= kern_phys_base || …)`→`true`）；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=host；现有测试=tests::dtb_bounded_accepts_a_span_starting_at_the_kernel_end（`dtb_pa >= kern_phys_base + kern_size` → true）；变红改动=内核上界 `>=`→`>`；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=host；现有测试=tests::module_table_gate_rejects_short_tables（`module_table_ok(12,12)`）；变红改动=`entries >= required`→`entries > required`；已执行=exit 101（R075.log，本轮）；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=同测试（`module_table_ok(13,12)` 允许富余）；变红改动=`>=`→`==`；已执行=未跑（R075 的变异只命中 251 行）；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=host；现有测试=同测试（`!(module_table_ok(11,12))`）；变红改动=`>=`→`>`；已执行=未跑（R075 的变异只命中 251 行）；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=tests::module_gate_rejects_basename_mismatch（`kernel.elf` vs `ds` → BasenameMismatch）；变红改动=去掉 basename 内容比较；已执行=exit 101（R078.log；由 314 行同长 basename 用例先红，非本行）；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=tests::module_gate_rejects_zero_length（len=0 → ZeroLength）；变红改动=去掉 len==0 臂；已执行=未跑（本轮未做该行变异）；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=tests::module_gate_rejects_source_outside_memmap（0x3000 不在 [0x1000,+0x1000) → SourceOutsideMemmap）；变红改动=去掉 in_memmap_range 臂；已执行=未跑（本轮未做该行变异）；verdict=OK

SUBAGENT WORK END
