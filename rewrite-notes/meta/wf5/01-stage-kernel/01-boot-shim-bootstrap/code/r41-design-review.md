<!-- wf5 {"body_sha": "cdb14e086129fb45db3397d78a833d0a0e9d1f9c682e9356808eecfa08d7a7a0", "commit": "6e3b2c847c09b29eaed736fcdd76e3251b0d5c50", "dispatch": "ses_wf501bootcode41design9cce37e9f809", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r41-1b0452a5/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r41-1b0452a5/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r41", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- CE-01: PASS — evidence: 表：crate 根均为 no_std（boot-shim `#![cfg_attr(not(test), no_std)]`、kernel/minix-boot/minix-types `#![no_std]`、kernel-image bin `#![no_std]`）；[normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) 主代码只用 core，alloc 只在测试。
- CE-02: PASS — evidence: 表：EPERM=1、ENOMEM=12、EBUSY=16、EINVAL=22、ENOSYS=78（minix3/sys/sys/errno.h）；[dispatch_getinfo](os/kernel/src/misc.rs) 与 dispatch_trace/dispatch_update/dispatch_profile 全部经 crate::errno::*，无自造错误码。
- CE-03: PASS — evidence: 表：failures 为空（引擎机械层）；通用接口 [KernelInfo](os/libs/minix-boot/src/kernel_info.rs)、[BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs)、[BootStorage](os/libs/minix-boot/src/boot_storage.rs) 无 CR3/PTE/MSR/IDT 等硬件名或编码；loader/bootface 属启动契约，硬件机制留在启动面与 arch 实现。
- CE-04: PASS — evidence: 表：failures 为空；[dispatch_profile](os/kernel/src/misc.rs) 的剖析状态用 AtomicBool/AtomicU64，misc.rs 无 Rc/RefCell（rg 无命中），BKL 区间注释均声明持有，未见 sleep/schedule/IPC。
- CE-05: PASS — evidence: 表：[FileBytes](os/boot-shim/src/loader.rs) | C 无对应 | 重设计 | 显式借用/拥有 | 否决 Cow（可变 API 会静默堆拷贝） | PASS | delta：全量复审，无新增设计选择；[RamAuthority](os/libs/minix-boot/src/memmap_source.rs) | C 无对应 | [ARCH] | 权威域窄于输入域 | 否决 InputObjectId newtype | PASS；[KinfoStruct](os/libs/minix-types/src/types/kinfo.rs) | param.h kinfo | [ARCH] 收窄 | 48B 有读者子集 | 否决整结构拷贝 | PASS；[normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) | pre_init.c mb_set_param | 重设计 | 统一分词与拒绝规则 | 否决照搬 C 的重复键分裂语义 | PASS。
- CE-06: PASS — evidence: 表：[FileLoader](os/boot-shim/src/loader.rs) | UEFI/UBoot 两实现 + MockLoader，调用点 load_kernel_with_loader_gated / load_boot_modules_into | 封住取件来源差异 | 教学概念：文件来源 | PASS；[ValidatedKernelImage](os/boot-shim/src/loader.rs) | KernelImage::validate 唯一构造 | 封住未校验布局进入物理拷贝 | 校验票据 | PASS；[BootStorage](os/libs/minix-boot/src/boot_storage.rs) | 单所有者、fill_* 一次提交 | 封住写入未提交半态 | 提交前缀 | PASS；[RamAuthority](os/libs/minix-boot/src/memmap_source.rs) | 作者豁免 F-cbb008bef456 | 不重复计 | 不重复计 | PASS（豁免）。代码集中无过渡实现、无注释掉的代码、无 TODO/FIXME。
- CE-07: PASS — evidence: 五标签金样本：[BootStorage](os/libs/minix-boot/src/boot_storage.rs) 的 @semantic「Single-owner staging for handoff tables/params; exposes only committed prefixes.」加 @c-anchor/@owner/@failure/@test；同类覆盖见 [FileLoader](os/boot-shim/src/loader.rs) 与 [run_self_boot](os/kernel-image/src/bootface_common.rs)；第三处 [KernelInfo](os/libs/minix-boot/src/kernel_info.rs)。SAFETY 注释写明不变量来源（m_type 已校验、BKL 持有），无「caller ensures / pointer is valid」空话。
- CE-08: PASS — evidence: 表：[load_segments_into_buffer](os/boot-shim/src/loader.rs) 的 test_load_segments_into_buffer_too_small_writes_nothing | 先校验后拷贝 | buf 逐字节不变且返回 TargetBufferTooSmall | 改成边拷边校验则段 1 的 0xAB 覆盖 0xC3 哨兵，测试红 | PASS；fill_modules_twice_is_refused | 一次提交 | should_panic「module length already committed」 | 去掉 Option 断言则不 panic，测试红 | PASS；test_kinfo_layout_frozen | 48B wire 布局 | size 与 6 个 offset | 字段换序则 offset 断言红 | PASS；dtb_source_capacity_is_reachable_at_exactly_forty | 来源容量 | 每类计数等于上限 | 改小上限则计数断言红 | PASS；test_getinfo_kinfo_reads_the_stored_kernel_image | 全局 KernelInfo 到载荷 | LAST_KINFO_PAYLOAD 等于虚拟基址 | 调用点写 kinfo_payload(None) 则读到 0，测试红 | PASS。
- （无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §01-design.v4, fact:fact#F5, body-ch12:§2.2
- §Ch1. 核心抽象 OK — §Ch1. 核心抽象, fact:fact#F1, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §Ch2. 四条不变量, fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OK — §Ch3. 决策清单, fact:fact#F5, body-ch12:§2.2
- §Ch4. 衔接声明 OK — §Ch4. 衔接声明, fact:fact#F4, body-ch12:§1.3

## Probes
- 未读懂处: 无；必读集 20 份全部读完，无截断。
- 可删句: 未发现应删的句子或段落。
- 回读: §Ch2 注明 D-I1–D-I4 与正文 §1.2 的 I1–I4 是两组独立编号，引用时不混用。
- 结构判定: §Ch1 抽象、§Ch2 不变量、§Ch3 决策清单、§Ch4 01/02 衔接边界清楚，五字段齐。
- 范围裁决: ValidationLevel、as_report、getinfo_kinfo_payload 三个符号在代码中已不存在，按要求按全量审；设计 v4 正文并未引用它们。
- 机械层: CE-01/03/04 由引擎预先执行，本报告只引用其结果，未重跑 code-excellence 工具。

SUBAGENT WORK END
