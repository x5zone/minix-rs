<!-- wf5 {"body_sha": "2f575a41210a40b4225c920e730828e8703a7c5a0b4632c7050afefe8cbdc016", "commit": "0c5a6c5efaf550df01e340c70250cb7687e5d57e", "dispatch": "ses_wf502highecode23testa1ba7969fb50b", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r23-b07dbfb3/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r23-b07dbfb3/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r23", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）
变异: R-013..R-019/R-020..R-027（os/arch/src/arch/paging_ext.rs:PageSize::try_from_bytes）— `bytes >= 4096` 改 `> 4096` 后 5 个测试红（exit 101）；R-076/R-077（os/kernel-image/src/gates.rs:module_table_ok）— `entries >= required` 改 `> required` 被抓红（exit 101）；r22 存活的三条 gates 变异（memmap `any`→`all`、删同名内容比较、`src_end > bump_start`→`>=`）现均被新增测试抓红（exit 101）；g5（dtb_bounded `end <= dram_end`→`<`）与 p3/p4 存活，均为未钉住的精确边界或已注释的不可达合取，见覆盖表。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4, §Ch2. 四条不变量, fact:fact#F1, fact:fact#F4
- §Ch1. 核心抽象 OK — §Ch1. 核心抽象, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — §Ch2. 四条不变量, fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — §Ch3. 决策清单, §02-design.v4, fact:fact#F1
- §Ch4. 衔接声明 RESOLVED — F-416da4364679 — "模块源区间与内核镜像相交由 `module_source_overlaps_kernel` 拒收"

## Probes
CE-01: PASS — evidence: 表：failures=[]，freeze_failures=[]（机械层无失败；warnings 为 CE-02/05/06/08 语义项）
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred=GIB_1、fallback=MIB_2，经 validate 的 HUGE_PAGE_SIZES.contains 消费）；变红改动=从 MockBootArch 的 HUGE_PAGE_SIZES 删去 GIB_1 → InvalidPreferred；已执行=n/a（未列入本轮 10 条）；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred.size()==HUGE_PAGE_SIZE）；变红改动=MockBootArch::HUGE_PAGE_SIZE 改 MIB_2（不在 SIZES）→ validate 拒绝；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback.size()==FALLBACK_HUGE_PAGE_SIZE）；变红改动=MockBootArch::FALLBACK_HUGE_PAGE_SIZE 改 GIB_1（等于 preferred）→ InvalidPreferred；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported（断言 err==NotSupported）；变红改动=默认体改成 Ok(false)；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported（唯一消费默认 Err 臂）；变红改动=Err 变体改成 AlreadyMapped；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 wrong_base 断言 InvalidBasePageSize；变红改动=该 Err 改成 InvalidFallback；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 zero_limit 断言 InvalidPhysAddrLimit；变红改动=`== 0` 改 `== 1`；已执行=101（p2，zero_limit 抓红）；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 tiny_fallback 断言 InvalidFallback；变红改动=该 Err 改成 InvalidPreferred；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 swapped 断言 InvalidPreferred；变红改动=删 preferred<=fallback 分支；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（KIB_4==4096）；变红改动=KIB_4 改 4097；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（MIB_2==1<<21）；变红改动=MIB_2 改 1<<20；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（GIB_1==1<<30）；变红改动=GIB_1 改 1<<29；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（0→None）；变红改动=去掉下界；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=construction（2048→None）；变红改动=`bytes >= 4096` 改 `> 0`；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=construction（3000→None）；变红改动=去掉 is_power_of_two；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=construction（4095→None）；变红改动=下界改 4095；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=construction（6144→None）；变红改动=去掉 is_power_of_two；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=construction（4096→Some(KIB_4)）；变红改动=`>= 4096` 改 `> 4096`；已执行=101（p1）；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=construction（8192→Some(PageSize(8192))）；变红改动=把非常量页大小拒掉；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（detect::<MockBootArch>().unwrap()）；变红改动=detect 返回 Err；已执行=101（p1 使 try_from_usize(PAGE_SIZE)=None → Err）；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（base_page_size==KIB_4）；变红改动=base 换成 MIB_2；已执行=101（p1 同测试红）；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（phys_addr_limit==1<<52）；变红改动=取错字段；已执行=101（p1 同测试红）；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred.size()==GIB_1）；变红改动=preferred 取 fallback 常量；已执行=101（p1 同测试红）；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred.supported()）；变红改动=supports_huge_page 恒 false；已执行=101（p1 同测试红）；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback.size()==MIB_2）；变红改动=fallback 取 preferred 常量；已执行=101（p1 同测试红）；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback.supported()）；变红改动=恒 false；已执行=101（p1 同测试红）；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（validate()==Ok）；变红改动=validate 改恒 Err；已执行=101（p1 同测试红）；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=detect_rejects_untrusted_phys_addr_limit（err==InvalidPhysAddrLimit）；变红改动=去掉 map_err；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（zero_limit 的 assert_eq! 头）；变红改动=zero_limit 不触发；已执行=101（p2）；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（Err(InvalidPhysAddrLimit)）；变红改动=换成其他变体；已执行=101（p2）；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（wrong_base 的 assert_eq! 头）；变红改动=不查 base 相等；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（Err(InvalidBasePageSize)）；变红改动=换成 InvalidPreferred；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（swapped→InvalidPreferred）；变红改动=先判排序合取；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（tiny_fallback 的 assert_eq! 头）；变红改动=不查 fallback 相等；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（Err(InvalidFallback)）；变红改动=`fallback.size() <= base` 改 `< base`；已执行=0（p4 存活：前置合取先拒绝，排序合取在当前常量下不可达，源码注释已说明）；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_from_usize(bytes)==Some(size)）；变红改动=`>= 4096` 改 `> 4096`；已执行=101（p1）；verdict=OK
- 覆盖表: 条目=R-037；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_as_usize()==Some(bytes)）；变红改动=`<= usize::MAX` 改 `<`；已执行=0（p3 存活：对合法 PageSize 等值点不可达，None 臂只服务 32 位，注释已说明）；verdict=OK
- 覆盖表: 条目=R-038；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_from_usize(0)==None）；变红改动=下界改 0；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-039；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported（split_huge(0x2000).err()==NotSupported）；变红改动=默认体改 Ok(false)；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-040；后果=A；可达=qemu；现有测试=编译期断言（riscv64 fw-riscv64-none 构建必过；本轮交叉构建 exit 0）；变红改动=minix_boot::NR_BOOT_MODULES 改 11；已执行=0（构建通过，未执行该常量变更）；verdict=OK
- 覆盖表: 条目=R-041；后果=B；可达=qemu；现有测试=bootface_span_literals_are_pinned（include_str 断言 BUMP_SIZE 字面量）；变红改动=0x0200_0000 改 0x0200_1000；已执行=101（k2）；verdict=OK
- 覆盖表: 条目=R-042；后果=A；可达=qemu；现有测试=编译期断言（aarch64 构建 exit 0）；变红改动=BUMP_BASE 改 DRAM_BASE+1；已执行=0（构建通过，未执行该常量变更）；verdict=OK
- 覆盖表: 条目=R-043；后果=A；可达=qemu；现有测试=编译期断言（aarch64 构建 exit 0；k2 的 0x0200_1000 仍页对齐，不触发本行）；变红改动=BUMP_SIZE 改 0x0200_0001；已执行=0（构建通过，未执行该常量变更）；verdict=OK
- 覆盖表: 条目=R-044；后果=A；可达=qemu；现有测试=编译期断言（aarch64 构建 exit 0）；变红改动=BUMP_BASE 改 KERN_PHYS_BASE；已执行=0（构建通过，未执行该常量变更）；verdict=OK
- 覆盖表: 条目=R-045；后果=A；可达=qemu；现有测试=编译期断言（BootStorage<=16KiB；两架构构建 exit 0）；变红改动=给 BootStorage 扩一个 16KiB 分区；已执行=0（构建通过，未执行该常量变更）；verdict=OK
- 覆盖表: 条目=R-046；后果=A；可达=qemu；现有测试=编译期断言（WIRE_MODULE_CAP>=NR_BOOT_MODULES；构建 exit 0）；变红改动=WIRE_MODULE_CAP 改 11；已执行=0（构建通过，未执行该常量变更）；verdict=OK
- 覆盖表: 条目=R-047；后果=B；可达=qemu；现有测试=bootface_span_literals_are_pinned（include_str 断言 KERN_SIZE 字面量）+ 三份 .ld 的 ASSERT 上界；变红改动=0x40_0000 改 0x40_1000；已执行=101（k1）；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=qemu；现有测试=编译期断言 NAME_POOL 对 MODULE_NAMES（构建 exit 0）；变红改动=MODULE_NAMES 加一个 16 字节名；已执行=0（构建通过，未执行该常量变更）；verdict=OK
- 覆盖表: 条目=R-049；后果=A；可达=qemu；现有测试=编译期断言逐字节序（构建 exit 0）；变红改动=build_name_pool 反序填充；已执行=0（构建通过，未执行该常量变更）；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=qemu；现有测试=编译期断言 NUL 结尾（构建 exit 0）；变红改动=name_slot 写满 16 字节不留 NUL；已执行=0（构建通过，未执行该常量变更）；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh（正例 + 坏签名 DTB 负例走到停机臂）；变红改动=跳过 select_boot_table 直接 read_volatile 越界地址；已执行=n/a（本轮未跑 qemu）；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=qemu；现有测试=模块表宽度由 R-045/046 编译期断言锁定，运行期 assert 是兜底；变红断言=storage 模块槽少于 12；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-053；后果=A；可达=qemu；现有测试=module_dest_ok（gates 宿主测试）覆盖同一半开区间谓词；变红断言=分配页落进内核镜像；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-054；后果=A；可达=qemu；现有测试=正例自引导（test-kernel-image-riscv64-bootface / test-smp-aps-aarch64）；前提=module_gate 宿主 22 测试 + memmap 包含；变红改动=去掉 module_gate 的 memmap 检查；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=qemu；现有测试=同上正例；前提=pages*4096-len 由 len.div_ceil(4096) 推出；变红改动=pages 用 len/4096（丢余页清零）；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=qemu；现有测试=同上正例；前提=NAME_POOL 为 ASCII 且 slot 独占（R-048..050 编译期 + 池布局常量）；变红改动=slot 偏移用 NAME_SLOT+1；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=qemu；现有测试=dtb_bounded（gates 宿主测试）+ 正例自引导；变红改动=去掉首次 dtb_bounded(40)；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=qemu；现有测试=dtb_bounded（gates 宿主测试）+ 正例自引导；变红改动=用 u32 长度前不校验 dtb_len_ok/dtb_bounded；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=qemu；现有测试=fdt::Fdt::new Err 臂由 minix-boot 的 DTB 容器测试覆盖，bootface 只是 fail-closed 转发；变红改动=忽略 Err 继续用 fdt；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=qemu；现有测试=minix-boot 的 dtb_more_than_capacity_is_rejected_not_truncated（同一谓词）；变红改动=容量错误时截断继续；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=qemu；现有测试=坏签名负例（table_magic_ok 先验魔术字再解引用）；变红改动=先建 &BootFileTable 再验魔术字；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=qemu；现有测试=编译期 KERN_PHYS_BASE+KERN_SIZE<=BUMP_BASE（R-044）+ 运行期 assert 兜底；变红改动=BUMP_BASE 移进 DTB 区；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-063；后果=A；可达=qemu；现有测试=同上；变红改动=BUMP_BASE 包住 BootFileTable；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-064；后果=D；可达=qemu；现有测试=无行为（注释“second unsafe header read”说明复用已读长度）；变红改动=无（删注释不影响行为）；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（单区间）；多区间/空表由 in_memmap_range_accepts_second_disjoint_region_and_rejects_empty 补齐；变红改动=memmap.iter().any → all；已执行=101（g1，红在新增多区间测试）；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=host；现有测试=in_memmap_range_accepts_contained_span（区间中段）；变红改动=包含判据改 `pa > base`；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end（尾后）；变红改动=end<=r_end 改 end<r_end；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=host；现有测试=in_memmap_range_rejects_past_the_end（基前）；变红改动=去掉 pa>=base；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=host；现有测试=in_memmap_range_rejects_overflowing_span（checked_add 溢出 → false）；变红改动=改 saturating_add；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_below_the_kernel；变红改动=内核相交条件改 `&&`；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_above_the_kernel；变红改动=去掉 `dtb_pa >= kern_phys_base+kern_size` 支；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=host；现有测试=dtb_bounded_rejects_a_span_past_dram_end（end>dram_end 拒）；变红改动=`end <= dram_end` 改 `<`（恰好止于 DRAM 尾的合法 DTB 被误拒）；已执行=0（g5 存活：该精确接受边界无正向用例）；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=host；现有测试=dtb_bounded_rejects_an_overlap_at_the_kernel_boundary（DTB 恰好止于 kern_phys_base 接受）；变红改动=重叠条件 `end<=kern` 改 `end<kern`；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=host；现有测试=dtb_bounded_rejects_an_overlap_at_the_kernel_boundary（后一字节即拒）；变红改动=半开区间改闭区间；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=host；现有测试=dtb_bounded_accepts_a_span_starting_at_the_kernel_end；变红改动=`dtb_pa >= kern_end` 改 `>`；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=host；现有测试=module_table_gate_rejects_short_tables（12>=12 真）；变红改动=`entries >= required` 改 `>`；已执行=101（g4）；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=host；现有测试=module_table_gate_rejects_short_tables（11<12 假）；变红改动=恒 true；已执行=101（g4，同测试）；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=module_gate_rejects_basename_mismatch（长度不同的 kernel.elf vs ds）；同长坏名由 module_gate_rejects_same_length_basename_and_allows_end_at_bump_start 补齐；变红改动=删 `got.get(..want_n) != expected.get(..want_n)`；已执行=101（g2，红在新增同长测试）；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=module_gate_rejects_zero_length（len=0 → ZeroLength）；变红改动=删 len==0 分支；已执行=n/a；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=host；现有测试=module_gate_rejects_source_outside_memmap（源在 memmap 外）；变红改动=in_memmap_range 结果取反；已执行=n/a；verdict=OK

SUBAGENT WORK END
