<!-- wf5 {"body_sha": "125d3217ecc14f03199cc24ffbf69eb8b4dcfa6d7b4bdaf977241c21e4e99e79", "commit": "6ed95ca9679f639347f018d4be66e534d911fe34", "dispatch": "ses_wf501bootcode21design62ccca63c775", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r21-06860436/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r21-06860436/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r21", "rules": "4f6cd7c5ec0595d9", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch3. 决策清单 — P-7 的字段清单在 `version` 后缺右括号与分隔，`version+ vir_kern_start` 读起来像第六个读者字段，与紧随其后的「有生产者，Rust 侧无读者」自相矛盾 — 改为 `五个有 Rust 读者字段（user_sp/nr_procs/nr_tasks/release/version）+ vir_kern_start` — 依据: body-ch12:§2.2

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — fact:fact#F1, fact:fact#F5, body-ch12:§1.2
- §Ch1. 核心抽象 RESOLVED — F-2a47ece8a087 — "跨镜像面在 `resume_boot_pt_alloc` 前由 `validate_requiring_sources` 绑定，不经过 `arch_boot_finish`"
- §Ch2. 四条不变量 OK — fact:fact#F2, fact:fact#F5, body-ch12:§1.2
- §Ch3. 决策清单 OK — fact:fact#F1, body-ch12:§2.2, body-ch12:§2.0
- §Ch4. 衔接声明 OK — fact:pre, body-ch12:§1.3, body-ch12:§2.0

## Probes
- CE-01: PASS — evidence: 表：代码集 9 文件只有 os/boot-shim/src/loader.rs 的 #[cfg(test)] 模块有 6 处 std::；crate 根 os/kernel/src/lib.rs、os/kernel-image/src/main.rs、os/libs/minix-boot/src/lib.rs、os/libs/minix-types/src/lib.rs 为 #![no_std]，os/boot-shim/src/lib.rs 为 #![cfg_attr(not(test), no_std)]
- CE-02: PASS — evidence: 表：misc.rs 对外错误值只用 EINVAL=22、EBUSY=16、ENOSYS=78、E2BIG=7、EFAULT=14、ENOMEM=12、ENOENT=2、EPERM=1，与 minix3/sys/sys/errno.h 一致，经 crate::errno::* 单源引用，无自造码
- CE-03: PASS — evidence: 表：对 9 文件 grep CR3/CR4/TSS/PTE/MSR/GIC/CSR/EFER/IDT/IOAPIC 只命中 MAGIC 的字母串；bootface_common 的页表内容在启动契约面，misc.rs 的 apic_enabled/acpi_rsdp 是 C struct machine 的线上字段
- CE-04: PASS — evidence: 表：os/kernel 内 Rc</RefCell< 只出现在 syscall_device.rs:1460 的 #[cfg(test)] MockPortIo（模块起点 1358 行即 #[cfg(test)]）；dispatch_getinfo/dispatch_trace/dispatch_update/dispatch_profile 在 BKL 下不 sleep/schedule/IPC，共享状态用 AtomicBool/AtomicU64
- CE-05: PASS — evidence: 表：P-1..P-8 逐行给出决策/理由/落点；P-5..P-8 的 [ARCH] 带 C 锚点（pre_init.c、table.c、param.h、mb_set_param），P-2 给出并否决了 newtype 方案；本轮 delta：F-2 修复后跨镜像面在 arch_boot_resume_v1 内先 validate_requiring_sources 再 resume_boot_pt_alloc
- CE-06: PASS — evidence: 表：KernelInfoView（KernelInfo/BootReport 两实现 + validate_view 四个调用点）、ValidatedKernelImage（私有构造封住未验布局）、FileLoader（UEFI/U-Boot 两实现 + MockLoader）、RamAuthority（闭合枚举）；无注释掉的代码、无无主 TODO
- CE-07: PASS — evidence: 表：FileLoader/BootStorage/BootReport/run_self_boot/KernelInfo 带 @semantic/@c-anchor/@owner/@failure/@test；unsafe 的 SAFETY 写明不变量由谁建立（loader.rs 的 identity map 与链接器 LMA 保证、place_modules 的 memmap gate）；各文件 //! 首句说明职责
- CE-08: PASS — evidence: 表：gated_loader_runs_gate_before_any_segment_write（gate 内 0xA5 哨兵）、source_destination_overlap_stops_before_any_segment_write（字节不变）、boot_params 的 first_duplicate_key_wins 与 drops_tail_records_whole_at_capacity、kernel_info 的 36 条 should_panic 负例；测试均断言行为而非镜像
- 未读懂处: 无；五个位置的落点与 9 个代码集文件逐条对照，D-I1..D-I4 引用的符号均能解析。
- 可删句: 无；P-1..P-8 每行都带落点或 [ARCH] 理由，删任一行的锚点都会丢失。
- 回读: 本轮回读 §Ch1 第 12 行、§Ch2 D-I4 与 §Ch4 的校验时序三处一致；Ch4 的 prepare_and_enter_kernel_image、ebs_pair::pair_and_classify、cross_validate_config_dtb、assert_bootstrap_outside_memmap 均能在代码中定位。
- 结构判定: 五个位置分节清楚、无重复；Ch3 的八条决策与代码集落点一一对应。

SUBAGENT WORK END
