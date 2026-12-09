<!-- wf5 {"body_sha": "b688c18977c61949d0c409e0f033a1923536143baf8d66e44799958de4a1308a", "commit": "6ce4e7a5cccb5d45b4fc301204a00b2449cf6bbd", "dispatch": "ses_wf501bootcode40design76ecfb11ae12", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r40-d297d333/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r40-d297d333/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r40", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — §Ch1. 核心抽象, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §Ch2. 四条不变量, §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）
- §Ch3. 决策清单 OK — §Ch3. 决策清单, fact#F5
- §Ch4. 衔接声明 OK — §Ch4. 衔接声明, body-ch12:§1.0

## Probes
- CE-01: PASS — evidence: 表：机械层 failures=[]；五个 crate 根均为 no_std（boot-shim `#![cfg_attr(not(test), no_std)]`、kernel-image/main、minix-kernel/lib、minix-boot/lib、minix-types/lib），非 test 代码无 std::/println!。
- CE-02: PASS — evidence: 表：EPERM=1、ENOENT=2、E2BIG=7、ENOMEM=12、EFAULT=14、EBUSY=16、EINVAL=22、ENOSYS=78（minix3/sys/sys/errno.h）与 misc.rs 使用的值逐一相等；DtbMemMapError 是启动输入拒绝域，不跨 OS ABI，C 侧对应 pre_init.c 的 assert/panic。
- CE-03: PASS — evidence: 表：机械层 failures=[]；对九个代码文件 grep CR3|CR4|TSS|PTE|MSR|GIC|CSR|EFER|IDT|IOAPIC 零命中；freepde_start 只是 C 布局字段名，不是通用层接口。
- CE-04: PASS — evidence: 表：机械层 Rc/RefCell failures=[]；BKL 区间：dispatch_getinfo/dispatch_trace/dispatch_update/dispatch_profile 由 kernel_call_dispatch 持锁进入，区间内无 sleep/schedule/IPC；profile_clock_hook 用 BklSection::assume_held 延续中断上下文的 BKL；boot-shim/kernel-image 是单 hart 启动路径。
- CE-05: PASS — evidence: 表：CE-05 三档表（9 行）见下。
- CE-06: PASS — evidence: 表：SUBTRACTION-TABLE（8 项抽象）见下；本轮新增 0。
- CE-07: PASS — evidence: 表：五标签覆盖 BootStorage/BootReport/KernelInfo/FileLoader/run_self_boot；无新增 pub 项；SAFETY 均写明不变量由谁建立（如 load_segments_into_phys_memory 的段形状由 ValidatedKernelImage 类型保证，调用者只担物理映射义务）。
- CE-08: PASS — evidence: 表：CE-08 test 表（10 条）见下；TEST-DELTA: +0。
- TEST-DELTA: +0（本轮无代码/测试改动，代码集与上游指纹一致）
- 回读: 设计五个位置逐条对照落点：KernelInfo/BootReport/BootHandoffV1、D-I1..D-I4、P-1..P-8、Ch4 的 01/02 边界，均能在 os/ 内找到对应符号，未发现与实现不符的断言。
- 结构判定: 三节齐全（Findings/Verdicts/Probes）；全量轮五个位置逐行给判，全部 OK；无 P0-P3。

CE-05 三档表（`[symbol](path) | C anchor | 三档 | reason | alternative | verdict | delta`）:

| symbol | C anchor | 三档 | reason | alternative | verdict | delta |
|---|---|---|---|---|---|---|
| [KernelInfo](os/libs/minix-boot/src/kernel_info.rs) | minix3/minix/include/minix/param.h:kinfo_t | 重设计 | 进程内按值交接，接收侧在自己的 .bss 重建切片 | 复用 C 内存布局（两镜像各有 .bss，否决） | PASS | 无 |
| [BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs) | minix3/minix/kernel/main.c:kmain（kinfo_t *local_cbi） | 重设计 | 固定宽度 wire、分区容量显式、未知 tag fail-closed | 直接传 KernelInfo 指针（跨镜像不可行，否决） | PASS | 无 |
| [RamAuthority](os/libs/minix-boot/src/memmap_source.rs) | 无 C 对应（C 无权威域） | 重设计 | 权威域窄于输入对象域，InputObjectId 不能冒充权威 | newtype over InputObjectId（作者已裁决保留枚举，F-cbb008bef456） | PASS | 无 |
| [SourceRecord](os/libs/minix-boot/src/memmap_source.rs) | minix3/minix/kernel/arch/i386/pre_init.c:get_parameters（内存记账，无记录类型） | 重设计 | 每个投影字节可解释，审计可拒绝 | 不记 provenance（审计不可能，否决） | PASS | 无 |
| [BootStorage](os/libs/minix-boot/src/boot_storage.rs) | minix3/minix/kernel/arch/i386/pre_init.c（分散全局）+ kinfo_t | [ARCH] 改进 | 单所有者、提交前缀、二次 fill 运行期拒绝 | 沿用散装全局与 kinfo_t（否决） | PASS | 无 |
| [FileLoader](os/boot-shim/src/loader.rs) | 无 C 对应（UEFI/U-Boot 属项目启动链） | [ARCH] 改进 | 取件来源差异抽象，加载逻辑单源 | 每条腿各写一份加载逻辑（否决） | PASS | 无 |
| [FileBytes](os/boot-shim/src/loader.rs) | 无 C 对应 | 重设计 | 显式所有权，无变异 API，借用期合同在构造点可见 | Cow（作者已裁决保留，F-a7e8dcc1f1a1） | PASS | 无 |
| [KinfoStruct](os/libs/minix-types/src/types/kinfo.rs) | minix3/minix/include/minix/param.h:kinfo_t；do_getinfo.c GET_KINFO | [ARCH] 改进 | 只保留有读者字段 + 一个 C 布局位 + 对齐填充 | 整结构拷贝（把进程内布局暴露给用户态，否决） | PASS | 无 |
| [AddressDomain](os/libs/minix-boot/src/memmap_source.rs) | 无 C 对应 | 重设计 | 非物理域记录只能作 provenance，不能进物理投影 | 去掉 Virtual tag（会复用 tag，作者已裁决保留，F-c94f91ec00f1） | PASS | 无 |

SUBTRACTION-TABLE（`新增项 | 实现/调用点 | 封住的非法态/消除的重复 | 教学概念账 | verdict`；本轮无新增行）:

| 新增项 | 实现/调用点 | 封住的非法态/消除的重复 | 教学概念账 | verdict |
|---|---|---|---|---|
| RamAuthority | input_object() + authority_has_source_record + 五条腿 | InputObjectId 不能冒充权威；无反向构造 | 1 | PASS（F-cbb008bef456 已裁决） |
| BootStorage | fill_map_tables/fill_modules/fill_platform/fill_param/fill_source_records + report() | 二次 fill；半提交（Option 计数） | 1 | PASS |
| BootReport | report() + validate_before_tables/validate_requiring_sources | 无所有者借用；未提交视图 | 1 | PASS |
| FileBytes | FileLoader 返回；UEFI Owned / U-Boot Borrowed | 借用期背衬被覆盖；无变异 API | 1 | PASS（F-a7e8dcc1f1a1 已裁决） |
| SourceRecord | push_source 三处写点 + audit_source_coverage + wire encode/decode | 无来源的投影字节 | 1 | PASS |
| AddressDomain | tag/from_tag + decode 来源门 | 非物理域记录进入物理投影 | 1 | PASS（F-c94f91ec00f1 已裁决） |
| KinfoStruct | getinfo_kinfo + IS/RS 读者 | C 全结构布局暴露给用户态 | 1 | PASS |
| ValidatedKernelImage | KernelImage::validate → load_segments_into_phys_memory | 未过重叠门就做物理拷贝 | 1 | PASS |

CE-08 test 表（`test | mechanism | assertion | mutation | verdict`）:

| test | mechanism | assertion | mutation | verdict |
|---|---|---|---|---|
| test_load_segments_into_buffer_too_small_writes_nothing | 先全查后写 | Err(TargetBufferTooSmall) 且缓冲区逐字节不变 | 把 copy 提前进检查循环 → 缓冲区被改 | PASS |
| gated_loader_runs_gate_before_any_segment_write | layout gate 时序 | gate 内看到 0xA5，加载后变 0x00 | gate 移到 copy 之后 → sentinel 断言红 | PASS |
| source_destination_overlap_stops_before_any_segment_write | 源/目标重叠门 | validate() panic | 删 first_source_destination_overlap → 不 panic | PASS |
| di1_wire_plain_fixed_width_round_trip_guard | wire 固定宽度 | size 断言 + 字节 round-trip | 加指针字段或改偏移 → size 断言红 | PASS |
| wire_tag_constants_are_pinned | 协议 tag 常量 | 双向精确值 | 重编号 AddressDomain::Virtual 或 InputObjectId → 红 | PASS |
| fill_map_tables_commits_each_family_with_its_own_count | 两族独立提交 | memmap=2、reserved=1，其余族空 | 交换 MapCounts 两字段 → 红 | PASS |
| source_audit_does_not_widen_a_firmware_prefix_record | 审计按类取整 | 半页前缀 → ReservedSpanWithoutSource | 所有记录统一向外取整 → Ok，红 | PASS |
| test_validate_requiring_sources_does_not_borrow_another_inputs_coverage | 权威过滤 | panic "does not cover the projected map" | 审计传 None → 不 panic | PASS |
| test_kinfo_layout_frozen | GET_KINFO 布局 | size=48 与逐字段 offset | 字段重排或新增 → 红 | PASS |
| dtb_source_capacity_is_reachable_at_exactly_forty | source 容量恰好 40 | 40 条记录与分类计数 | 改 DTB_SOURCE_CAP 公式 → 红 | PASS |

SUBAGENT WORK END
