<!-- wf5 {"body_sha": "3501004f11f149c23433ef7fee02eec7787a79175963fafb74fd24d362866f2a", "commit": "3fecf6bdf99b28a053cd0af9aaa239d957239b7d", "dispatch": "ses_wf501bootcode45designa488ee65d935", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r45-29365d34/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r45-29365d34/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r45", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- CE-01: PASS — evidence: 表：机械层 CE-01 通过（9 文件代码集）；[FileLoader](os/boot-shim/src/loader.rs) 生产侧只用 alloc 的 String/Vec，无 std:: 与 println!，std 用法均在 #[cfg(test)] 内。
- CE-02: PASS — evidence: 表：Error | errno | C anchor：内核侧 EINVAL/EFAULT/E2BIG/ENOSYS/EBUSY/ENOENT/EPERM/ENOMEM 取自 crate::errno（[GetInfoRequest](os/kernel/src/misc.rs) 头注释对 com.h 与 do_getinfo.c）；boot 侧是 DtbMemMapError/ElfError 的 fail-closed 拒绝，不是对外 errno，无自造错误码。
- CE-03: PASS — evidence: 表：机械层 CE-03 通过；[BootReport](os/libs/minix-boot/src/boot_storage.rs) 等通用接口只谈物理区间、页对齐与来源，不出现 CR3/PTE/MSR 等硬件名；arch trait 自身与启动契约豁免。
- CE-04: PASS — evidence: 表：BKL 区间 | 约束 | 实际：kernel 侧 [BootStorage](os/libs/minix-boot/src/boot_storage.rs) 用 &mut 单所有者，kernel_info 与 misc 侧用 Arc/Mutex/Atomic，无 Rc/RefCell 跨 CPU；BKL 临界区只做拷贝与查表，无 sleep/schedule/IPC。
- CE-05: PASS — evidence: 表：三档 | C anchor | reason | alternative：P-1..P-8 每行带理由与当前落点（P-5/P-6/P-7/P-8 标 [ARCH]，P-6-A/P-6-B 标保留，P-1..P-4 为进程内重设计）；[RamAuthority](os/libs/minix-boot/src/memmap_source.rs) 的 P-2 行写明单向映射与否决理由。
- CE-06: PASS — evidence: 表：新增项 | 实现/调用点 | 封住的非法态/消除的重复 | 教学概念账 | verdict：BootStorage | boot_storage.rs 五族 fill_* | 半提交态与二次 fill | 前缀提交位 | PASS；BootReport | boot_storage.rs | 九字段单一视图 | 借用视图与所有权 | PASS；FileLoader | loader.rs 两固件实现加测试替身 | 固件差异收敛 | 取件抽象 | PASS；ValidatedKernelImage | loader.rs validate 唯一构造 | 未校验即加载 | 类型态 | PASS；MapCounts | boot_storage.rs | 两计数换位 | 字段名结构体 | PASS；SUBTRACTION-TABLE 无占位行。
- CE-07: PASS — evidence: 表：五标签覆盖 [BootStorage](os/libs/minix-boot/src/boot_storage.rs)/[BootReport](os/libs/minix-boot/src/boot_storage.rs)/[FileLoader](os/boot-shim/src/loader.rs)/[run_self_boot](os/kernel-image/src/bootface_common.rs)/[KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 的 @semantic/@c-anchor/@owner/@failure/@test；SAFETY 写不变量由布局门或代码集建立，无「caller ensures」空话。
- CE-08: PASS — evidence: 表：test | mechanism | assertion | mutation：[di1_wire_plain_fixed_width_round_trip_guard](os/libs/minix-boot/src/handoff_v1.rs)、[test_kinfo_layout_frozen](os/libs/minix-types/src/types/kinfo.rs)、[test_validate_requiring_sources_does_not_borrow_another_inputs_coverage](os/libs/minix-boot/src/kernel_info.rs)、[test_load_segments_into_buffer_too_small_writes_nothing](os/boot-shim/src/loader.rs)、[drops_tail_records_whole_at_capacity](os/libs/minix-boot/src/boot_params.rs)。
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — 对照 fact:fact#F1, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 对照 fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OK — 对照 fact:fact#F3, body-ch12:§1.3
- §Ch4. 衔接声明 OK — 对照 fact:pre, body-ch12:§2.0

## Probes
- 未读懂处: 无（必读集二十项全部读完，设计断言与代码落点逐条对上）
- 可删句: 无（各句都承担一条契约或理由；P-2 与 P-6-A/P-6-B 的备选说明偏长但对应当前作者裁决）
- 回读: D-I4 与 arch_boot_finish、arch_boot_resume_v1、kmain 的校验顺序一致（先校验后建表或消费）
- 结构判定: 五位置覆盖总轴与 Ch1–Ch4，无缺位；设计-代码一致性未见偏离

SUBAGENT WORK END
