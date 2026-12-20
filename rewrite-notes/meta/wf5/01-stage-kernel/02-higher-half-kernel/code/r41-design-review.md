<!-- wf5 {"body_sha": "1a7c3c084321e79f9c0d4b5e9957aeca572ce1300655a451cf522481dbb9ee3f", "commit": "18e8cf6950befc931004f18f92f9cc13c038d849", "dispatch": "ses_wf502highecode41designca68b8d18d1e", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r41-4b39d40b/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r41-4b39d40b/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r41", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
DISPATCH-ID: ses_wf502highecode41designca68b8d18d1e
- [P3] §Ch2. 四条不变量 — 自举面留有删除或搬移后的注释残迹：SelfBootParams::bump_start 的首行文档仍写「Kernel image span (the constant reconciled by check-layout L9).」（这是已删除的 kern_size 字段的说明），bootface_a64.rs 的「boot-time static slots」小节头下也已没有任何内容。 — 删掉这两处残迹行，bump_start 只保留「First byte of the caller's bump pool.」。 — 依据: §Ch2. 四条不变量

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照: §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单、§Ch4. 衔接声明、fact:fact#F1、body-ch12:§1.2
- §Ch1. 核心抽象 OK — 对照: §02-design.v4、body-ch12:§1.1
- §Ch2. 四条不变量 OK — 对照: §02-design.v4、fact:fact#F1、fact:fact#F3、body-ch12:§2.4、body-ch12:§2.5
- §Ch3. 决策清单 OK — 对照: §02-design.v4、fact:fact#F1、fact:fact#F4、body-ch12:§2.2
- §Ch4. 衔接声明 OK — 对照: §02-design.v4、fact:fact#F3、body-ch12:§1.3

## Probes
- 回读: 必读 27 项全部读完；os/kernel/src/lib.rs 7522 行分 9 段读完，kernel_info.rs 1594 行分 2 段读完。
- CE-01: PASS — evidence: 表：机械层 failures=[]、warnings 无 CE-01；#![no_std] 在 [module_gate](os/kernel-image/src/gates.rs) 的 crate 根与 [segment_iter](os/libs/minix-elf/src/lib.rs) 的 crate 根；std:: 仅在 cfg(test)（[BootAlloc](os/kernel/src/boot_alloc.rs) 的测试）；build.rs 是宿主构建脚本（豁免）
- CE-02: PASS — evidence: 表：ElfError | 无 errno 出口（内部解析错误，调用方处置） | C anchor 无；PageTableError::AllocationFailed | 引导期失败即 halt/panic 诊断，无 errno 出口 | C anchor 无；PageSupportError | 引导期 panic 诊断 | C anchor 无；ModuleReject | 引导期 halt 诊断 | C anchor 无；rg 代码集无自造 errno 常量
- CE-03: PASS — evidence: 表：机械层 failures=[]、warnings 无 CE-03；通用层只经 arch trait：[jump_to_kmain](os/kernel/src/boot/higher_half.rs) 与 [HugePages](os/arch/src/arch/paging_ext.rs)（arch trait 自身与启动契约豁免）；硬件名只出现在 os/arch 与启动契约的注释/实现
- CE-04: PASS — evidence: 表：机械层 failures=[]、warnings 无 CE-04；内核共享态用 [BootAlloc](os/kernel/src/boot_alloc.rs)（AtomicU64）与 [ImageBump](os/kernel-image/src/main.rs)（AtomicUsize CAS）；BKL：[scheduler_loop](os/kernel/src/lib.rs) 在 idle halt 与 restore_to_user 之前 bkl_unlock，临界区内无 sleep/schedule/IPC
- CE-05: PASS — evidence: 表：M-1..M-11 每行含档位/C 锚点/理由/备选与否决/落点/delta（02-design.v4 Ch3）；例：M-1 保留 | _kern_offset | 多段 LMA 重叠否决；M-3 重设计 | loadfile | 复用 C 无对齐保证否决；M-5 重设计 | pg_identity/pg_mapkernel | 各架构直写大页否决；M-11 [ARCH] | pg_identity | 继承全铺+USER+PWT/PCD 否决；delta：M-11 扩写，其余相对上轮无变化
- CE-06: PASS — evidence: 表：SUBTRACTION-TABLE 8 行见下（8 = 02-design.v4 的决策直接引入的抽象数）；代码集 grep TODO|FIXME|unimplemented 0 命中，无注释掉的实现
- CE-07: PASS — evidence: 表：五标签覆盖 [KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 与 [run_self_boot](os/kernel-image/src/bootface_common.rs)；SAFETY 写明不变量来源 [table_magic_ok](os/kernel-image/src/bootface_common.rs)、[alloc](os/kernel/src/boot_alloc.rs)；金样本 [kern_stack_top](os/libs/minix-boot/src/kernel_info.rs)「Neither the wire nor this struct carries kern_stack_top…」
- CE-08: PASS — evidence: 表：test | mechanism | assertion | mutation | verdict 8 行见下；TEST-DELTA: +0（审查轮未新增测试）

SUBTRACTION-TABLE（8 行：设计决策直接引入的抽象）:
- PageSize | [PageSize](os/arch/src/arch/paging_ext.rs) 被三架构 HugePages 常量与 MockPaging 使用 | 封住非 2 的幂/小于一页的大小 | 教学账：大页能力查询的单位 | PASS
- HugePages | 三架构实现 + MockPaging | 策略（plan_boot_pages）与机制（map_huge/split_huge）分离 | 教学账：大页是 MMU 能力 | PASS
- BootPageSupport | detect_boot_page_support + from_parts 注入 | 封住不可能的页大小组合（validate 复核） | 教学账：一次启动的能力快照 | PASS
- HigherHalf | 三架构实现 + 测试 mock | 封住换栈与跳转不成对 | 教学账：进入高半的单一契约 | PASS
- BootAlloc | [boot_pt_alloc](os/kernel/src/boot_alloc.rs) 生产全局 + 测试实例 | 封住跨镜像游标不连续与区间倒置 | 教学账：引导期 bump | PASS
- BootWindows | arch_boot_impl / prepare_kernel_image_v1 / mock builder 三调用点 | 封住空区间与反序 | 教学账：最小恒等窗口 | PASS
- ImageBump | [IMAGE_ALLOCATOR](os/kernel-image/src/main.rs) 单一 GlobalAlloc（链接面要求） | 封住堆外分配（image_bump_alloc 统一算术） | 教学账：一次性 bump | PASS
- SegmentIter | boot-shim 与 kernel 两处消费 | 封住损坏镜像看起来像段更少 | 教学账：零分配 ELF 遍历 | PASS

test 表（CE-08，8 行）:
- in_memmap_range_rejects_overflowing_span | 区间端点溢出 | u64::MAX 附近与回绕区间都拒绝 | checked_add 改 wrapping_add 则红 | PASS
- dtb_bounded_rejects_out_of_window_and_overflow | DTB 边界 | 跨 4 GiB、越 DRAM、内核区间溢出都拒绝 | 删 end <= BOOT_IDENTITY_MAP_END 或 checked_add 改 + 则红 | PASS
- module_gate_rejects_basename_mismatch | 模块基名 | 同长不同名与短名都拒 | 只比长度不比内容则红 | PASS
- test_resume_rejects_inverted_range 等三个 should_panic | 跨镜像游标 | base<end、base<=next<=end | 删 resume 的 is_consistent 断言则三测都不再 panic | PASS
- test_validate_accepts_reserved_below_memmap | 跨表 merge-walk | 合法布局不 panic | 把 r_end <= memmap base 臂改成恒假则红 | PASS
- test_store_kernel_info_truncates_non_ascii_module_name_to_valid_utf8 | 名字落盘 | 截断后仍是合法 UTF-8 前缀 | 去掉 valid_up_to 回退则红 | PASS
- linker_scripts_satisfy_boot_alignment_constraints | 三份 .ld 基址 | 与架构常数、DRAM 范围逐值对账 | 改任一基址字面量则红 | PASS
- bootface_bases_match_linker_scripts | 自举面常量 | 与 .ld 逐值相等 | 改 bootface 基址则红 | PASS

SUBAGENT WORK END
