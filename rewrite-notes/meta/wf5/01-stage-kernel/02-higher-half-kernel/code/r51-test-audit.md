<!-- wf5 {"body_sha": "df30b4bf978de57b2b6dd53d9bbb681623c717cef42aedcad1b4dd1793db116f", "commit": "6fcef1b02393054d0a425f615245e78242cf683f", "dispatch": "ses_wf502highecode51testa816dc904e58b", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r51-909c6624/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r51-909c6624/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r51", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P0] §Ch4. 衔接声明 — 设计称「`/chosen` 查找收敛到单一 `chosen_property`」，但 os/ 全树不存在 `chosen_property`；[fdt_table_pa](os/kernel-image/src/bootface_common.rs) 与 [fdt_bootargs](os/kernel-image/src/bootface_common.rs) 各自重复同一段在 `all_nodes()` 上按节点名前缀查找 `chosen` 的代码，设计与源码锚点矛盾 — 抽出单一 `chosen_property`（或 `chosen_node`）供两处共用；若已决定不合并，就改设计文字，不能声称不存在的收敛 — 依据: §Ch4. 衔接声明
- [P2] §Ch2. 四条不变量 — [BootPageSupport::validate](os/arch/src/arch/paging_ext.rs) 的零上界 `Err` 臂没有任何测试抵达：`detect_rejects_untrusted_phys_addr_limit` 只走 `A::Paging::phys_addr_limit()` 的 `map_err` 臂；把 `if self.phys_addr_limit == 0` 改成 `== u64::MAX` 后 6 条 page_size_tests 仍全绿（实测 exit 0） — 用 `BootPageSupport::<MockBootArch>::from_parts(PageSize::KIB_4, 0, …)` 加一条 `validate() == Err(PageSupportError::InvalidPhysAddrLimit)` 的宿主测试 — 依据: §Ch2. 四条不变量
- [P2] §Ch4. 衔接声明 — [module_gate](os/kernel-image/src/gates.rs) 的 basename 长度比较无测试：删掉长度不等判断后 6 条 module_gate 测试仍全绿（实测 exit 0），而候选 `path = b"dsx\0"` 在期望 `b"ds\0"` 的槽位会被当作合法名接受（原实现拒绝） — 补一条 path 比期望名更长且共享前缀的拒绝测试，或把比较改成 NUL 截断后的完整切片相等 — 依据: §Ch4. 衔接声明
- [P3] §Ch2. 四条不变量 — [huge_page_layout_is_static](os/arch/src/arch/paging_ext.rs) 只有四份 impl 的 const 正例，没有反例测试；把其中任一 `&&` 条件弱化成恒真后 const 断言仍然通过（正例无法区分谓词的强弱） — 加一组负例断言（首选未列出 / 次序颠倒 / fallback 恰为 4 KiB）
- [P3] §Ch2. 四条不变量 — `PageSupportError::InvalidBasePageSize` 的产生点（[detect_boot_page_support](os/arch/src/arch/paging_ext.rs) 的 `ok_or`）无测试；现有 BootArch 的 `PAGE_SIZE` 都是合法页大小，需要自定义 BootArch 才能抵达该臂 — 用 `PAGE_SIZE = 3000` 的 BootArch 替身断言该错误
- [P3] §Ch3. 决策清单 — [checked_kern_stack_top](os/kernel/src/boot/higher_half.rs) 的 16 字节对齐断言无直接测试；`boot_validate_and_prepare` 里的同条件断言有测试，但把 jump 点这一条删掉不会让任何测试变红 — 补一条不对齐输入应 panic 的测试，或让现有 boot 测试覆盖跳转点
- [P3] §02-design.v4 — minix-elf 的 [test_segment_copy_and_bss_fill](os/libs/minix-elf/src/lib.rs) 与 `test_kernel_load_simulation_*` 在测试里重写了一遍消费者的拷贝/BSS 逻辑并只比较自己的副本（镜像断言），生产侧没有对应函数可测 — 删除镜像模拟，或把拷贝/BSS 逻辑提成生产函数后再测

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照 §02-design.v4、§Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单、§Ch4. 衔接声明：J1 有 check-layout L3c/L4，J2 有 L5/L7/L9/L10 与三份 .ld ASSERT，J3 有 Step1/2/2b/2c/enable 的宿主测试，J4 有 QEMU kmain_verify；仅余一条 P3 记录
- §Ch1. 核心抽象 OK — 对照 §02-design.v4、§Ch2. 四条不变量：四时刻只是索引，时刻列与 J1–J4 判据在 §Ch2 表和代码 boot 路径一一对应，无独立缺陷
- §Ch2. 四条不变量 OPEN — 依据: §Ch2. 四条不变量（BootPageSupport::validate 的零上界 Err 臂无测试抵达）
- §Ch3. 决策清单 OK — 对照 §02-design.v4、§Ch4. 衔接声明：M-1..M-11 的「当前落点」逐项在代码中存在（M-4 的 derive_kern_stack_top 双调用、M-7 的 resume_additive、M-10 的 resume/snapshot、M-11 的 Step 1 窗口），仅余一条 P3
- §Ch4. 衔接声明 OPEN — 依据: §Ch4. 衔接声明（chosen_property 不存在于源码；basename 长度比较无测试）

## Probes

- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs 文件；failures=[]；warnings=[CE-02,CE-05,CE-06,CE-08]
- 变异: os/arch/src/arch/paging_ext.rs:BootPageSupport::validate 的零上界守卫改永假后 page_size_tests 仍全绿（exit 0）；同文件 split_huge 默认臂改 Ok(false) 则 default_split_huge_reports_not_supported 变红（exit 101）；os/kernel-image/src/gates.rs:module_gate 删去 got_n != want_n 后 module_gate 六条测试仍全绿（exit 0）
- 回读: 每次变异后用 diff 核对 paging_ext.rs/gates.rs/bootface_common.rs/bootface_a64.rs 与仓库原文一致，再交报告
- 未读懂处: 无（派发提到的 test-scope/qemu-scope 裁决文件在运行目录里不存在，QEMU 可达性按 os/qemu-tests 脚本判定）
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=四份 HugePages impl 旁的 huge_page_layout_is_static const 断言 + page_size_tests::detect_reports_the_mock_platform_facts；变红改动=从任一 impl 的 HUGE_PAGE_SIZES 删掉首选尺寸（const 断言编译期失败）；已执行=未执行（声明行无值，值在 impl 处）；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=const 断言（preferred 必须列出且 > fallback）+ page_size_tests::detect_reports_the_mock_platform_facts（断言 GIB_1）；变红改动=x86_64 impl 的 HUGE_PAGE_SIZE 改成 MIB_2（与 fallback 相等，const 断言失败）；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=const 断言 + page_size_tests::detect_reports_the_mock_platform_facts（断言 MIB_2）；变红改动=arm64 impl 的 FALLBACK_HUGE_PAGE_SIZE 改成 GIB_1（preferred > fallback 失败）；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=page_size_tests::default_split_huge_reports_not_supported（断言 Err(NotSupported)）；变红改动=注释行无行为，对应行为变异见 R-005；已执行=n/a（注释行）；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=page_size_tests::default_split_huge_reports_not_supported；变红改动=默认体 Err(NotSupported) 改 Ok(false)；已执行=exit 101（变红）；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=page_size_tests::detect_rejects_untrusted_phys_addr_limit（只达 map_err 臂，未达 validate 零上界臂）；变红改动=validate 的 phys_addr_limit == 0 改成 == u64::MAX；已执行=exit 0（存活）；verdict=缺（无测试抵达该臂，见 Findings）
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=page_size_tests::named_sizes_have_their_byte_values（断言 KIB_4.bytes()==4096）；变红改动=KIB_4 改 2048；已执行=exit 101（变红）；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=page_size_tests::named_sizes_have_their_byte_values（断言 MIB_2.bytes()==1<<21）；变红改动=MIB_2 改 1<<20；已执行=exit 101（变异杀死所在测试）；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=page_size_tests::named_sizes_have_their_byte_values（断言 GIB_1.bytes()==1<<30）；变红改动=GIB_1 改 1<<29；已执行=exit 101（变异杀死所在测试）；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=page_size_tests::construction_rejects_non_powers_of_two_and_sub_page_sizes（断言 try_from_bytes(0)==None）；变红改动=bytes >= 4096 改 > 4096；已执行=exit 101（变异杀死所在测试）；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=同一测试（断言 try_from_bytes(2048)==None）；变红改动=同上；已执行=exit 101（变异杀死所在测试）；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=同一测试（断言 try_from_bytes(3000)==None）；变红改动=同上；已执行=exit 101（变异杀死所在测试）；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=同一测试（断言 try_from_bytes(4095)==None）；变红改动=同上；已执行=exit 101（变异杀死所在测试）；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=同一测试（断言 try_from_bytes(6144)==None）；变红改动=同上；已执行=exit 101（变异杀死所在测试）；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=同一测试（断言 try_from_bytes(4096)==Some(KIB_4)）；变红改动=bytes >= 4096 改 > 4096；已执行=exit 101（变红）；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=同一测试（断言 try_from_bytes(8192)==Some(PageSize(8192))）；变红改动=同上；已执行=exit 101（变异杀死所在测试）；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host（--features runtime-window）；现有测试=page_size_tests::detect_reports_the_mock_platform_facts；变红改动=detect 里 preferred/fallback 常量互换；已执行=exit 101（变红）；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host（--features runtime-window）；现有测试=同一测试（断言 base_page_size()==KIB_4）；变红改动=同上；已执行=exit 101（变异杀死所在测试）；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host（--features runtime-window）；现有测试=同一测试（断言 phys_addr_limit()==1<<52）；变红改动=同上；已执行=exit 101（变异杀死所在测试）；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host（--features runtime-window）；现有测试=同一测试（断言 preferred().size()==GIB_1）；变红改动=preferred/fallback 互换；已执行=exit 101（变红）；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host（--features runtime-window）；现有测试=同一测试（断言 preferred().supported()）；变红改动=preferred 的 supported 写死 false；已执行=exit 101（变异杀死所在测试）；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host（--features runtime-window）；现有测试=同一测试（断言 fallback().size()==MIB_2）；变红改动=preferred/fallback 互换；已执行=exit 101（变红）；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host（--features runtime-window）；现有测试=同一测试（断言 fallback().supported()）；变红改动=fallback 的 supported 写死 false；已执行=exit 101（变异杀死所在测试）；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host（--features runtime-window）；现有测试=同一测试（断言 validate()==Ok(())）；变红改动=validate 恒返回 Err；已执行=exit 101（变异杀死所在测试）；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host（--features runtime-window）；现有测试=page_size_tests::detect_rejects_untrusted_phys_addr_limit（断言 err()==Some(InvalidPhysAddrLimit)）；变红改动=map_err 改 unwrap_or(u64::MAX)；已执行=exit 101（变红）；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=page_size_tests::usize_round_trip_is_checked_not_truncating（断言 try_from_usize(size.bytes())==Some(size)）；变红改动=try_from_usize 恒返回 None；已执行=exit 101（变红）；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=同一测试（断言 try_as_usize()==Some(size.bytes())）；变红改动=删掉 try_as_usize 的上界判断；已执行=exit 0（存活：64 位宿主上两版等价）；verdict=不适用（32 位目标不在支持范围，设计 Ch2 已登记为已知限制）
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=同一测试（断言 try_from_usize(0)==None）；变红改动=try_from_usize 恒返回 None；已执行=exit 101（变异杀死所在测试）；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host（--features runtime-window）；现有测试=page_size_tests::default_split_huge_reports_not_supported（断言 err()==Some(NotSupported)）；变红改动=默认体改 Ok(false)；已执行=exit 101（变红）；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=qemu（交叉构建阶段）；现有测试=编译期 const 断言本身；变红改动=12 改 11（fw-riscv64-none 构建失败，QEMU 腿 test-kernel-image-riscv64-bootface.sh 的构建阶段即负例）；已执行=未执行（本机未跑 riscv 交叉构建）；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=qemu；现有测试=无（NonZeroU64::new(KERN_PHYS_BASE) 的 expect）；变红改动=构造不出 None（KERN_PHYS_BASE=0x8020_0000 是非零常量）；已执行=n/a（静态守卫）；verdict=不适用（只防御常量被改成 0，链接脚本与宿主 pin 测试同时守住该值）
- 覆盖表: 条目=R-032；后果=B；可达=host；现有测试=tests::bootface_layout_constants_are_pinned（断言 BUMP_SIZE==0x0200_0000）；变红改动=BUMP_SIZE 改 0x0100_0000；已执行=exit 101（变红）；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host（值 pin）+ qemu（编译期断言）；现有测试=tests::bootface_layout_constants_are_pinned 间接钉住 BUMP_BASE/BUMP_SIZE 均为 BUMP_PAGE_SIZE 倍数；变红改动=BUMP_BASE 改非对齐值（宿主 pin 与编译期断言同时变红）；已执行=未执行（本轮只跑了 R-032 的值变异）；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host（值 pin）+ qemu（编译期断言）；现有测试=同上；变红改动=BUMP_SIZE 改非对齐值；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host（值 pin）+ qemu（编译期断言）；现有测试=同上（KERN_PHYS_BASE+KERN_SIZE=0x4060_0000 <= BUMP_BASE=0x4400_0000 由 pin 值决定）；变红改动=KERN_SIZE 或 BUMP_BASE 越界；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=qemu（交叉构建阶段）；现有测试=编译期 const 断言本身 + minix-boot 的 BootStorage 容量测试；变红改动=BootStorage 加大到超过 16 KiB（编译期失败）；已执行=未执行（宿主不编译该 bin）；verdict=OK
- 覆盖表: 条目=R-037；后果=A；可达=qemu（交叉构建阶段）；现有测试=编译期 const 断言本身 + minix-boot handoff_v1 的 WIRE_MODULE_CAP 测试；变红改动=WIRE_MODULE_CAP 降到 12 以下（编译期失败）；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-038；后果=B；可达=host；现有测试=tests::bootface_layout_constants_are_pinned（断言 KERN_SIZE==0x40_0000）；变红改动=KERN_SIZE 改 0x20_0000；已执行=exit 101（变红）；verdict=OK
- 覆盖表: 条目=R-039；后果=A；可达=qemu（交叉构建阶段）；现有测试=NAME_POOL 的 const 求值本身（name_slot 断言）；变红改动=MODULE_NAMES 加一个 >=16 字节的名字（编译期失败）；已执行=未执行（宿主不编译该 bin）；verdict=OK
- 覆盖表: 条目=R-040；后果=A；可达=qemu；现有测试=宿主 gates 测试（module_gate、dtb_bounded）+ QEMU 启动冒烟；变红改动=去掉 memmap 闸后复制；已执行=未执行（本轮未跑 QEMU 腿）；verdict=OK
- 覆盖表: 条目=R-041；后果=A；可达=qemu；现有测试=无（防御断言）；变红改动=调用方给小于 12 的 module_table（storage 容量由 R-037 的 const 关系保证，当前不可构造）；已执行=n/a（构造不出）；verdict=不适用（容量不变量在类型/常量层成立）
- 覆盖表: 条目=R-042；后果=A；可达=qemu；现有测试=宿主 tests::module_dest_gate_rejects_kernel_overlap_and_overflow + QEMU 冒烟；变红改动=module_dest_ok 去掉 kernel 重叠判断；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-043；后果=A；可达=qemu；现有测试=QEMU 启动冒烟（槽位边界由 i<12 与 NAME_SLOT 常量保证）；变红改动=槽位偏移去掉 i 因子；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-044；后果=A；可达=qemu；现有测试=同上；变红改动=NAME_POOL[i] 改 NAME_POOL[0]；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-045；后果=A；可达=qemu；现有测试=同上（n 由 NUL 位置派生，落在 NAME_SLOT 内）；变红改动=n 改 NAME_SLOT（越过 NUL）；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-046；后果=A；可达=qemu；现有测试=宿主 dtb_bounded 测试（R-062..067 同一函数）+ QEMU 冒烟；变红改动=去掉 40 字节头部的 dtb_bounded 预检；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-047；后果=A；可达=qemu；现有测试=同上；变红改动=整块读取前不做 dtb_bounded；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=qemu；现有测试=无负例（fdt_layout::validate 先跑）；变红改动=Fdt::new 失败后继续用默认值；已执行=未执行；verdict=不适用（halting 纵深臂：前置容器校验已覆盖同类坏输入，无独立可观测后果）
- 覆盖表: 条目=R-049；后果=A；可达=qemu；现有测试=minix-boot 收集器的坏 /memory 与坏 status 宿主测试；变红改动=collect_owned 的 Err 改成 unwrap_or_default；已执行=未执行；verdict=不适用（halting 臂：空表随后被 memmap.is_empty 再拦，错误分类已在收集器层测过）
- 覆盖表: 条目=R-050；后果=A；可达=qemu；现有测试=宿主 select_boot_table 与 magic 闸测试 + QEMU 冒烟；变红改动=去掉 magic 检查直接解引用；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=qemu；现有测试=无（PhysRange::new 的 expect）；变红改动=构造不出反序（bump_start < bump_end 由各面常量与 bump_alloc_pages 保证）；已执行=n/a（静态守卫）；verdict=不适用
- 覆盖表: 条目=R-052；后果=A；可达=qemu；现有测试=无（PhysRange::new 的 expect）；变红改动=构造不出反序（end=start+KERN_SIZE）；已执行=n/a（静态守卫）；verdict=不适用
- 覆盖表: 条目=R-053；后果=A；可达=qemu；现有测试=n/a；变红改动=注释行无行为；已执行=n/a（注释行）；verdict=OK
- 覆盖表: 条目=R-054；后果=A；可达=host；现有测试=tests::in_memmap_range_accepts_contained_span；变红改动=end <= r_end 改 end < r_end；已执行=exit 101（变红）；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=host；现有测试=同一测试（0x1800+0x800 恰好到区间尾）；变红改动=同上；已执行=exit 101（变异杀死所在测试）；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=host；现有测试=同一测试（0x1800+0x801 越界）；变红改动=同上；已执行=exit 101（变异杀死所在测试）；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=host；现有测试=同一测试（0x1f00+0x101 越界）；变红改动=同上；已执行=exit 101（变异杀死所在测试）；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=host；现有测试=tests::in_memmap_range_rejects_past_the_end；变红改动=end <= r_end 改 end < r_end；已执行=未执行（同函数已由 R-054 变异证明敏感）；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=host；现有测试=同一测试（0x0f00 起点在区间前）；变红改动=同上；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=host；现有测试=tests::in_memmap_range_rejects_overflowing_span（u64::MAX-3 + 8 溢出）；变红改动=checked_add 改 saturating_add；已执行=未执行（同函数已敏感）；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=host；现有测试=同一测试（区间 base 的加法溢出）；变红改动=r.base.0.checked_add(r.len) 改 saturating_add；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=host；现有测试=tests::dtb_bounded_accepts_a_span_below_the_kernel；变红改动=去掉 BOOT_IDENTITY_MAP_END 判断；已执行=未执行（该断言不触发此变异）；verdict=OK
- 覆盖表: 条目=R-063；后果=A；可达=host；现有测试=tests::dtb_bounded_accepts_a_span_above_the_kernel；变红改动=去掉 kernel 相交判断；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-064；后果=A；可达=host；现有测试=tests::dtb_bounded_rejects_a_span_past_dram_end；变红改动=end <= dram_end 改 <；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=host；现有测试=tests::dtb_bounded_rejects_an_overlap_at_the_kernel_boundary（恰好贴 kern_phys_base 允许）；变红改动=kernel 相交判断去掉 touch 语义；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=host；现有测试=同一测试（越过一字节拒绝）；变红改动=同上；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=host；现有测试=tests::dtb_bounded_accepts_a_span_starting_at_the_kernel_end；变红改动=kernel 相交判断把 >= 改 >；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=host；现有测试=tests::module_table_gate_rejects_short_tables；变红改动=entries >= required 改 >；已执行=exit 101（变红）；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=host；现有测试=同一测试（13 >= 12 接受）；变红改动=同上；已执行=exit 101（变异杀死所在测试）；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=host；现有测试=同一测试（11 拒绝）；变红改动=同上；已执行=exit 101（变异杀死所在测试）；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=host；现有测试=tests::module_gate_rejects_basename_mismatch；变红改动=删掉 got_n != want_n（六条测试仍绿，见 Findings）；已执行=exit 0（存活）；verdict=OK（长度子情形缺测试，已另记 P2）
- 覆盖表: 条目=R-072；后果=A；可达=host；现有测试=tests::module_gate_rejects_zero_length；变红改动=le 0 判空改 < 1 之外的条件；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=host；现有测试=tests::module_gate_rejects_source_outside_memmap；变红改动=去掉 in_memmap_range 调用；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=host；现有测试=tests::module_gate_rejects_source_overlapping_bump；变红改动=重叠判断去掉 bump_start 边界；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=host；现有测试=tests::module_gate_accepts_a_clean_candidate；变红改动=basename 比较加上 / 前缀；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=tests::in_memmap_range_accepts_second_disjoint_region_and_rejects_empty；变红改动=any 只看第一段；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=host；现有测试=同一测试（空表拒绝）；变红改动=空表返回 true；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=tests::module_gate_rejects_same_length_basename_and_allows_end_at_bump_start（pm vs ds 拒绝）；变红改动=比较改成只看长度；已执行=未执行；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=同一测试（源区间终点恰在 bump_start 允许）；变红改动=src_end > bump_start 改 >=；已执行=exit 101（变红）；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=同一测试（源区间起点恰在 bump_end 允许）；变红改动=phys_addr < bump_end 改 < 之外的条件；已执行=未执行；verdict=OK

SUBAGENT WORK END
