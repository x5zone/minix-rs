<!-- wf5 {"body_sha": "0ea728e16635c8868ffebc1f013131a2eb14d758a9c08e904c4ec3c58daaec47", "commit": "355c1b57f4e95322226fb229344b4a432d838015", "dispatch": "ses_wf501bootcode08design75bdfd7ce334", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kerninfo.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r08-735e0f1a/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r08-735e0f1a/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r08", "rules": "0d3c4c20c1e11832", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch3. 决策清单, fact:fact#F5, body-ch12:§1.1
- §Ch1. 核心抽象 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch3. 决策清单, fact:fact#F5, body-ch12:§1.3
- §Ch2. 四条不变量 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, fact:fact#F2, body-ch12:§1.2, body-ch12:§2.0
- §Ch3. 决策清单 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, §Ch2. 四条不变量, body-ch12:§1.3, body-ch12:§2.2
- §Ch4. 接缝声明 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量, fact:pre, fact:fact#F3, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：代码集 10 个 os/**/*.rs 文件；failures: []；warnings: [CE-02, CE-05, CE-06, CE-08]；freeze_failures: []
- CE-02: PASS — evidence: [dispatch_getinfo](os/kernel/src/misc.rs) 经 `use crate::errno::*` 统一映射 EINVAL/EFAULT/E2BIG/EPERM/ENOENT/ENOSYS，码值集中定义、C 锚点为 do_getinfo.c/do_trace.c；本代码集无自造错误码
- CE-03: PASS — evidence: 表：failures: []；[WireMemoryRegion](os/libs/minix-boot/src/handoff_v1.rs) 与 [normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) 为通用层，只用标量与字节分区，无 CR3/PTE/MSR/GIC/CSR/IDT 等硬件名
- CE-04: PASS — evidence: 表：failures: []；[SPROFILING](os/kernel/src/misc.rs) 为 AtomicBool、[profile_clock_hook](os/kernel/src/misc.rs) 显式取 BklSection::assume_held；内核代码集无 Rc/RefCell 跨 CPU，BKL 区无 sleep/schedule/IPC
- CE-05: PASS — evidence: 设计 P-1..P-8 决策表含三档/[ARCH] 与 C 锚点；[BootStorage](os/libs/minix-boot/src/boot_storage.rs) 的 @c-anchor 指向 pre_init.c:get_parameters/main.c:kmain；delta: 本轮无新增设计选择，沿用既有落点
- CE-06: PASS — evidence: SUBTRACTION-TABLE: [FileLoader](os/boot-shim/src/loader.rs)(UEFI×2+U-Boot+Mock 三实现共用加载点) | [KernelInfoView](os/libs/minix-boot/src/kernel_info.rs)(KernelInfo/BootReport 两实现) | [RamAuthority](os/libs/minix-boot/src/memmap_source.rs)(封住权威伪造) | [ValidatedKernelImage](os/boot-shim/src/loader.rs)(封住未校验镜像)；无注释掉的代码或过渡实现
- CE-07: PASS — evidence: [BootReport](os/libs/minix-boot/src/boot_storage.rs) 与 [KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 均带 @semantic/@c-anchor/@owner/@failure/@test 五标签；[load_segments_into_phys_memory](os/boot-shim/src/loader.rs) 的 SAFETY 写明身份映射与链接脚本谁建立前提，非空话式保证
- CE-08: PASS — evidence: [test_load_segments_into_buffer_too_small_writes_nothing](os/boot-shim/src/loader.rs) 逐字节断言 sanity-check 零写入、[di1_full_handoff_frame_round_trip](os/libs/minix-boot/src/handoff_v1.rs) 固定宽度往返、[test_validate_requiring_sources_refuses_missing_authority](os/libs/minix-boot/src/kernel_info.rs) 拒绝无权威；TEST-DELTA: +0（本轮无新增测试）
- 回读: 五节设计逐节对照代码集与 C 源，落点符号全部可解析，未发现设计-代码不一致
- 结构判定: P-1..P-8 的当前落点与 D-I1..D-I4 的守卫测试在代码集中一一对应，无漂移
- 未读懂处: 跨镜像 kmain/arch_boot_finish 不在本单元代码集，未据其下结论

SUBAGENT WORK END
