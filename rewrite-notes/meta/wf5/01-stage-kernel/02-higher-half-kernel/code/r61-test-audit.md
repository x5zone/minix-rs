<!-- wf5 {"body_sha": "ce3e0a24bb362de92b1429e5d80e4b719c8eee394da074d2c287e9ff98430dea", "commit": "9c748492096a93b2f7e964abc51946bfbeb6e7d8", "dispatch": "ses_wf502highecode61testa6e1ec73193f4", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r61-9ddc806d/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r61-9ddc806d/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r61", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
# r61 test-audit 报告（01-stage-kernel/02-higher-half-kernel · code）

## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照 fact:fact#F1、fact:fact#F3、body-ch12:§2.4、§Ch2
- §Ch1. 核心抽象 OK — 对照 §02-design.v4、body-ch12:§1.1
- §Ch2. 四条不变量 OK — 对照 fact:fact#F1、fact:fact#F3、fact:fact#F4、body-ch12:§2.5
- §Ch3. 决策清单 OK — 对照 §02-design.v4、fact:fact#F2、body-ch12:§2.2A
- §Ch4. 衔接声明 OK — 对照 §02-design.v4、body-ch12:§2.3、body-ch12:§2.8

## Probes
- 变异: R-006/R-008/R-013/R-019/R-028/R-031/R-036/R-069/R-077 九行各做一条生产代码变异（validate 零上界检查短路；MIB_2 值改；try_from_bytes 去掉 is_power_of_two；Mock phys_addr_limit 改 1<<40；try_from_usize 恒 Some；大页布局条件恒真；默认 split_huge 改 Ok(false)；in_memmap_range 下界改 >；dtb_bounded 下界改 >），九条全部被对应宿主测试杀死（exit 101），随后逐一还原并 diff 核对 paging_ext.rs / paging.rs / gates.rs 与仓库逐字一致。
- 基线: kernel-image lib 27 passed；minix-arch 299 passed；minix-boot 274 passed；minix-elf 23 passed；minix-kernel --features mock boot_alloc 16 passed（全部 exit 0）。
- 回归门: 同轮 test-scope 裁决的 6 个 qemu 脚本（test-shim-bootmarks-aarch64/x86、test-kernel-image-riscv64、test-kernel-image-riscv64-bootface、test-riscv64-uboot-shim、test-d01-boot-matrix）本轮未执行（无 qemu 与交叉工具链）；覆盖表里 qemu 可达行只给变红改动，不给已执行结论。
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（`preferred().supported()` 读 `HUGE_PAGE_SIZES.contains`）；变红改动=MockPaging::HUGE_PAGE_SIZES 删去 GIB_1 → preferred 断言红；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=MockPaging::HUGE_PAGE_SIZE 改 MIB_2 → 行 332 红；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=FALLBACK_HUGE_PAGE_SIZE 改 KIB_4 → 行 334 红（Mock 的 const 断言也拦）；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported；变红改动=默认 split_huge 返回 Ok(false)；已执行=101（与 R-036 同一变异）；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported；变红改动=默认 split_huge 返回 Ok(true)；已执行=101（与 R-036 同一变异）；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=validate_rejects_zero_phys_addr_limit；变红改动=validate 的零上界检查短路为 false；已执行=101(mutation killed)；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values；变红改动=KIB_4 改 8192；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values；变红改动=MIB_2 改 1<<20；已执行=101(mutation killed)；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values；变红改动=GIB_1 改 1<<20；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes；变红改动=try_from_bytes 改为无条件 Some(Self(bytes))；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes；变红改动=去掉 bytes>=4096 下界 → 2048 被接受；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes；变红改动=去掉 is_power_of_two → 3000 被接受；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes；变红改动=去掉 is_power_of_two 检查；已执行=101(mutation killed)；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes；变红改动=去掉 is_power_of_two → 6144 被接受；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes；变红改动=KIB_4 的值改掉 → 4096 不再等于 KIB_4；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes；变红改动=try_from_bytes(8192) 返回 Some(KIB_4)（构造取错常量）；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=MockPaging::phys_addr_limit 恒返回 Err；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=MockPaging::PAGE_SIZE 改 8192；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=MockPaging::phys_addr_limit 改 1<<40；已执行=101(mutation killed)；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=MockPaging::HUGE_PAGE_SIZE 改 MIB_2；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=HUGE_PAGE_SIZES 删去 GIB_1；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=FALLBACK_HUGE_PAGE_SIZE 改 KIB_4；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=HUGE_PAGE_SIZES 删去 MIB_2；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts；变红改动=phys_addr_limit 返回 0；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=detect_rejects_untrusted_phys_addr_limit；变红改动=同时删去 detect 的 map_err 与 validate 的零检查（单删一处仍绿：两道守卫回答同一结果）；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating；变红改动=try_from_usize 恒 None；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating；变红改动=try_as_usize 恒 None；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating；变红改动=try_from_usize 恒 Some(Self(bytes))；已执行=101(mutation killed)；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=validate_rejects_zero_phys_addr_limit；变红改动=validate 零检查短路；已执行=101（与 R-006 同一变异）；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=validate_rejects_zero_phys_addr_limit；变红改动=validate 零检查短路后 from_parts(0) 返回 Ok；已执行=101（与 R-006 同一变异）；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions；变红改动=布局表达式前缀恒真；已执行=101(mutation killed)；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions；变红改动=去掉 preferred 必须列出的条件；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions；变红改动=去掉 fallback 必须列出的条件；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions；变红改动=去掉 fallback>KIB_4 的条件；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=huge_page_layout_checks_all_four_static_conditions；变红改动=去掉 preferred>fallback 的条件；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported；变红改动=默认 split_huge 返回 Ok(false)；已执行=101(mutation killed)；verdict=OK
- 覆盖表: 条目=R-037；后果=B；可达=host；现有测试=detect_rejects_non_page_size_base；变红改动=BadBasePaging::PAGE_SIZE 改 4096 → detect 成功、行 535 红；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-038；后果=A；可达=host；现有测试=无（detect 路径不调用）；变红改动=转发体改 panic → 没有任何测试变红（等价变异）；已执行=0(baseline)；verdict=不适用(理由：BadBaseArch 夹具的 trait 转发，只用来满足 trait 约束，被测路径不调用)
- 覆盖表: 条目=R-039；后果=A；可达=host；现有测试=无（同上）；变红改动=转发体改 panic；已执行=0(baseline)；verdict=不适用(理由：同 R-038，夹具转发方法不可达)
- 覆盖表: 条目=R-040；后果=A；可达=host；现有测试=无（同上）；变红改动=转发体改 panic；已执行=0(baseline)；verdict=不适用(理由：同 R-038，夹具转发方法不可达)
- 覆盖表: 条目=R-041；后果=A；可达=host；现有测试=无（同上）；变红改动=转发体改 panic；已执行=0(baseline)；verdict=不适用(理由：同 R-038，夹具转发方法不可达)
- 覆盖表: 条目=R-042；后果=B；可达=host；现有测试=无（detect 在读取前已因基页非法返回）；变红改动=改任意值都无观察面；已执行=0(baseline)；verdict=不适用(理由：夹具常量无消费者，等价变异)
- 覆盖表: 条目=R-043；后果=B；可达=host；现有测试=无（同上）；变红改动=改任意值；已执行=0(baseline)；verdict=不适用(理由：同 R-042)
- 覆盖表: 条目=R-044；后果=B；可达=host；现有测试=无（同上）；变红改动=改任意值；已执行=0(baseline)；verdict=不适用(理由：同 R-042)
- 覆盖表: 条目=R-045；后果=A；可达=host；现有测试=detect_rejects_non_page_size_base；变红改动=BadBasePaging::PAGE_SIZE 改 4096 → 行 535 红；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-046；后果=A；可达=交叉编译(const 求值)；现有测试=断言自身 + minix-boot 的 BOOT_MODULE_IDENTITIES 长度 12；变红改动=NR_BOOT_MODULES 改 11 → 编译失败；已执行=0(未跑交叉构建)；verdict=OK
- 覆盖表: 条目=R-047；后果=B；可达=host；现有测试=bootface_layout_constants_are_pinned（numeric(a64,"const BUMP_SIZE")==0x0200_0000，且 bump 区不越过 DRAM 顶）；变红改动=BUMP_SIZE 改 0x0100_0000；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=交叉编译(const 求值)；现有测试=断言自身；变红改动=BUMP_BASE 改 0x0400_0001 → 编译失败；已执行=0(未跑交叉构建)；verdict=OK
- 覆盖表: 条目=R-049；后果=A；可达=交叉编译(const 求值)；现有测试=断言自身；变红改动=BUMP_SIZE 改 0x0200_1000 → 编译失败；已执行=0(未跑交叉构建)；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=交叉编译(const 求值)；现有测试=断言自身（KERN_SIZE 由 R-053 pin）；变红改动=KERN_SIZE 改 0x50_0000 → 编译失败；已执行=0(未跑交叉构建)；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=交叉编译(const 求值)；现有测试=断言自身；变红改动=BootStorage 容量扩到 >16 KiB → 编译失败；已执行=0(未跑交叉构建)；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=交叉编译(const 求值)；现有测试=断言自身；变红改动=WIRE_MODULE_CAP 改 11 → 编译失败；已执行=0(未跑交叉构建)；verdict=OK
- 覆盖表: 条目=R-053；后果=B；可达=host+链接期；现有测试=bootface_layout_constants_are_pinned（KERN_SIZE==0x40_0000 且三份 .ld 的 ASSERT 上界同值）；变红改动=KERN_SIZE 改 0x80_0000 → 行 517/523 红；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-054；后果=A；可达=交叉编译(const 求值)；现有测试=NAME_POOL 构造时的 const 求值；变红改动=NAME_SLOT 改 8 → 编译期 panic；已执行=0(未跑交叉构建)；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh（有效表启动到 banner）；变红改动=magic 比较反转 → 启动中止、正向测试红；已执行=未跑(qemu)；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=交叉编译；现有测试=WIRE_MODULE_CAP>=NR_BOOT_MODULES 的 const 断言（R-052）+ BootStorage 固定分区；变红改动=WIRE_MODULE_CAP 改 11 → 编译失败；已执行=0(未跑交叉构建)；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=host；现有测试=module_dest_gate_rejects_kernel_overlap_and_overflow；变红改动=module_dest_ok 去掉 `dest_end <= kern_start`；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh（模块被复制并运行）；变红改动=copy 长度改 len-1 → 模块内容缺损、启动链红；已执行=未跑(qemu)；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=qemu；现有测试=同上；变红改动=名字槽偏移改 NAME_SLOT-1 → 模块名错位；已执行=未跑(qemu)；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=qemu；现有测试=同上；变红改动=长度 n 改 NAME_SLOT（越过 NUL）→ 模块名错；已执行=未跑(qemu)；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=qemu；现有测试=同上；变红改动=头部读 39 字节（少一字节）→ magic/长度解析错；已执行=未跑(qemu)；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=qemu；现有测试=同上；变红改动=第二段读仍用 40 而非 fdt_total；已执行=未跑(qemu)；verdict=OK
- 覆盖表: 条目=R-063；后果=A；可达=qemu；现有测试=无（前置 validate 先行拒绝）；变红改动=无（臂不可达）；已执行=未跑(qemu)；verdict=不适用(理由：fdt_layout::validate 先行拒绝坏容器，该 Err 臂为防御；设计已登记此已知限制)
- 覆盖表: 条目=R-064；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh 的 B5（坏 /memory status）与 B7（缺 /memory）负例（grep halt 文案）；变红改动=接受坏 memmap 继续启动 → 负例红；已执行=未跑(qemu)；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh；变红改动=magic 门之后不再校验直接解引用（去掉 select/magic）→ 可能红；已执行=未跑(qemu)；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=编译期常量；现有测试=无（端点由 R-047/R-048 已 pin 的常量给出，start<end 恒成立）；变红改动=交换 bump_start/end → 只能在 qemu 触发；已执行=未跑(qemu)；verdict=不适用(理由：常量 pin 后臂不可达；触发即 panic 的 fail-closed 行为)
- 覆盖表: 条目=R-067；后果=A；可达=编译期常量；现有测试=无（kernel span 端点由 R-053 KERN_SIZE pin）；变红改动=KERN_SIZE 取负/交换 → 只能在 qemu 触发；已执行=未跑(qemu)；verdict=不适用(理由：同 R-066)
- 覆盖表: 条目=R-068；后果=A；可达=无；现有测试=无；变红改动=无（注释行）；已执行=0(baseline)；verdict=不适用(理由：注释行，说明复用 fdt_total 而非二次不安全读取，无行为可变异)
- 覆盖表: 条目=R-069；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span；变红改动=下界 `pa >= r.base.0` 改 `pa > r.base.0`；已执行=101(mutation killed)；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span；变红改动=上界 `end <= r_end` 改 `end < r_end`；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span；变红改动=上界放宽为 `end <= r_end + 1`；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span；变红改动=上界放宽；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end；变红改动=上界放宽；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end；变红改动=下界放宽；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=host；现有测试=in_memmap_range_rejects_overflowing_span；变红改动=checked_add 改 saturating_add；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=in_memmap_range_rejects_overflowing_span；变红改动=区间 end 改 saturating_add；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_below_the_kernel；变红改动=下界 `dtb_pa >= dram_base` 改 `>`；已执行=101(mutation killed)；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_above_the_kernel；变红改动=去掉 `dtb_pa >= kend` 分支；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=dtb_bounded_rejects_a_span_past_dram_end；变红改动=去掉 dram_end 上界；已执行=0(baseline)；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=dtb_bounded_rejects_an_overlap_at_the_kernel_boundary；变红改动=`end <= kern_phys_base` 改 `end < kern_phys_base`；已执行=0(baseline)；verdict=OK

SUBAGENT WORK END
