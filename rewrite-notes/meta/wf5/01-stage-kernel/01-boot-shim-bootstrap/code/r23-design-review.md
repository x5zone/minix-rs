<!-- wf5 {"body_sha": "6b4e03d9a37f65eb1abafadf8b4c32d1531b3a5a3cdeca101a0b73829040fb5f", "commit": "16aaa1bc8d08326bc661b4cb1c5de771ad8006ac", "dispatch": "ses_wf501bootcode23design1bf945675934", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r23-b5cd3700/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r23-b5cd3700/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r23", "rules": "f96673e6b57d2938", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch3. 决策清单 — `a_board_record_that_does_not_fit_keeps_the_arch_prefix` 里 `assert_eq!(stats.bytes, out.len().min(stats.bytes))` 恒真，不能证明 ARCH 前缀被保留 — 改为 `assert_eq!(stats.bytes, b"ARCH=".len() + arch_name().len() + 1)` 或等价的按目标平台推导的期望值 — 依据: §Ch3. 决策清单, §Ch1. 核心抽象
- [P3] §Ch2. 四条不变量 — `WireSourceRecord::decode` 的 DTB canonical 分支只拒绝 snapshot/attribute/virtual_start，未拒绝 `raw_type != 0`，与 `SourceRecord` 对非 UEFI 输入 raw_type 为 0 的约定不一致 — 在 DtbBootInput 分支加 `self.raw_type == 0` 检查，并在 `wire_source_decode_rejects_noncanonical_images` 补 `raw_type = 1` 负控 — 依据: §Ch2. 四条不变量
- [P3] §Ch2. 四条不变量 — D-I2 说 `push_span` 的取整与 C 的 `add_memmap` 的 roundup/rounddown 一致，但 C 对非页对齐 start 独立 rounddown(len)，与 Rust 的 rounddown(start+len) 在边界上不等价 — 将措辞收窄为「取整方向一致；输入页对齐时结果相同」 — 依据: §Ch2. 四条不变量, fact:fact#F5

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照: fact:fact#F1, fact:fact#F3, fact:fact#F4, fact:fact#F5, body-ch12:§1, body-ch12:§2
- §Ch1. 核心抽象 OK — 对照: fact:fact#F1, fact:fact#F5, body-ch12:§1.1, body-ch12:§1.3
- §Ch2. 四条不变量 OK — 对照: fact:fact#F2, fact:fact#F5, body-ch12:§1.2, body-ch12:§2.0, body-ch12:§2.1, body-ch12:§2.2
- §Ch3. 决策清单 OK — 对照: fact:fact#F2, fact:fact#F4, fact:fact#非主线, body-ch12:§1.3, body-ch12:§1.4
- §Ch4. 衔接声明 OK — 对照: fact:pre, fact:fact#F3, fact:fact#F4

## Probes
- CE-01: PASS — evidence: 表：引擎机械层 failures=[]，freeze_failures=[]；CE-01/03/04 全 PASS；非 test 代码 no_std，alloc 例外在 crate 根声明
- CE-02: PASS — evidence: 表：EINVAL/EPERM/EBUSY/ENOMEM/ENOENT/EFAULT/E2BIG/ENOSYS 均取自 crate::errno::*（minix3/include/errno.h 集合）；无自造 errno
- CE-03: PASS — evidence: 表：机械层 failures=[]；通用层无 CR3/PTE/MSR 等硬件名；DTB/UEFI 描述符与 PHYS_END 属启动契约
- CE-04: PASS — evidence: 表：机械层 Rc/RefCell 命中 0；misc.rs 用 Atomic*/SyncUnsafeCell；BKL 临界区无 sleep/schedule/IPC
- CE-05: PASS — evidence: 表：P-1 BootHandoffV1 | pre_init.c get_parameters/kmain | 重设计 | 固定宽度 wire + 容量 fail-closed | 复用 KernelInfo 布局（两镜像 .bss/指针不可跨） | PASS | delta=0; P-2 RamAuthority | C 无来源记录（param.h） | 重设计 | 权威域窄、无 From/from_tag | 合并进 InputObjectId（域过宽） | PASS; P-3 MemoryRegion 双表 | add_memmap/cut_memmap | 重设计 | free 与 reserved 消费语义不同 | 单表（无法表达永不分配） | PASS; P-4 SourceRecord | get_parameters 记账 | 重设计 | 投影可解释 | 无来源记录（不可审计） | PASS; P-5 BootStorage | pre_init 分散全局/kinfo_t | ARCH 改进 | 单所有者 + 提交位 | 保留分散全局（二次 fill 不可见） | PASS; P-6 FileLoader/run_self_boot/BootReport | C 接收形状 | ARCH 改进 | 取件分叉、载荷同形 | 每路径一套加载器（漂移） | PASS; P-7 KinfoStruct | do_getinfo.c GET_KINFO/param.h | ARCH 收窄 | 五读者字段 + 布局位 + padding | 整结构拷贝（进程内布局外泄） | PASS; P-8 normalize_param_buf | pre_init.c mb_set_param | ARCH 规约化 | 统一分词/拒绝/整条丢弃 | 保留 C 的边写边删（重复键分裂） | PASS
- CE-06: PASS — evidence: 表：BootStorage（6 族 fill_* + report，三发送面）封二次 fill/未提交前缀；BootReport（report/as_report + 共用 validate）封暂存生命周期；BootHandoffV1（信封 + 固定偏移 + 布局守卫）封指针/分区漂移；RamAuthority（闭合两变体 + input_object）封 provenance 冒充权威；ValidationLevel（三态）封两 bool 第四态；MapCounts（fill_map_tables 一次提交）封两表错配；KinfoStruct（48 B 布局）封整结构外泄；BOOT_MODULE_IDENTITIES（12 项 + 两派生视图）封计数/顺序漂移；SUBTRACTION-TABLE 数据行 8 = 新增抽象 8，占位 0
- CE-07: PASS — evidence: 表：BootStorage/BootReport/KernelInfo/FileLoader/run_self_boot 五标签齐全；三处可核对 [BootStorage](os/libs/minix-boot/src/boot_storage.rs)、[KernelInfo](os/libs/minix-boot/src/kernel_info.rs)、[run_self_boot](os/kernel-image/src/bootface_common.rs)；注释英文、无台账编号/修复史
- CE-08: PASS — evidence: 表：test_kinfo_layout_frozen | 48 B 偏移 | size/offset 断言 | 改字段序/加字段 | PASS; test_validate_requiring_sources_* | strict 门 | panic 断言 | 删 authority/覆盖检查 | PASS; source_audit_* | 覆盖审计 | Err/Ok 断言 | 删 push_source/改取整 | PASS; fill_*_twice_is_refused | 单次提交 | should_panic | 去掉提交位断言 | PASS; di1_* | wire 固定宽度 | 布局/round-trip | 加指针字段 | PASS; gated_loader_runs_gate_before_any_segment_write | 装载顺序 | 哨兵字节 | 移动 gate | PASS; direct_core_dtb_fixture_projects_nonempty_sources_for_both_fw_end_forms | 直核来源 | non-empty/coverage | 删 record | PASS; 测试范围按 test-scope：minix-boot 203、minix-types 342、minix-kernel mock 879 已跑
- 未读懂处: 无；D-I1..D-I4 与 P-1..P-8 的落点逐条对上
- 可删句: 设计 Ch1/Ch2/Ch3 未发现重复段；代码集内无 TODO、注释掉的实现或过程叙事
- 回读: P-2 的发送侧 Serializer::new 收 InputObjectId 并写 ram_authority；当前两变体一一对应、接收侧拒绝未知值，故只记录不判 finding
- 结构判定: 设计五节与代码集 9 文件一一有落点；CE 机械层 warnings 的 CE-02/05/06/08 已逐条给证据
- 自评: 本轮是全量复审；P3 三处已单列 finding，均不改变事实正确性

SUBAGENT WORK END
