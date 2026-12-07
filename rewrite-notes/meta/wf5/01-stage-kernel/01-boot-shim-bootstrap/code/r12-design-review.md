<!-- wf5 {"body_sha": "1a273f13cdc643cc474bd4fdd652222afc0fec4f7cb4661455cb97c299dc9bbe", "commit": "a6fc19a0317a5d82f1e4b733a400771e252574d3", "dispatch": "ses_wf501bootcode12design564e7cc046d1", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r12-854039fa/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r12-854039fa/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r12", "rules": "e290b256b35f9b3c", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch3. 决策清单 — P-7 把 `vir_kern_start` 记为「有生产者、仓内无读者」，但落点 `os/libs/minix-types/src/types/kinfo.rs` 的模块注释写成「six reader fields」，把该字段计作读者字段；仓内读者实为 RS 的 `user_sp` 与 IS 的 `nr_procs`/`nr_tasks`/`release`/`version` 五个，设计契约与落点注释对同一字段的读者身份给出相反结论 — 把该模块注释改为「five reader fields plus the produced-but-unread `vir_kern_start`」，与 P-7 的字段分类一致 — 依据: §Ch3. 决策清单, §Ch1. 核心抽象

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:pre
- §Ch1. 核心抽象 OK — fact:fact#F1, fact:fact#F5, body-ch12:§1.1, body-ch12:§1.3
- §Ch2. 四条不变量 OK — fact:fact#F2, fact:fact#F5, body-ch12:§1.2
- §Ch3. 决策清单 OK — §Ch3. 决策清单, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — fact:fact#F3, fact:fact#F5, fact:pre

## Probes
- CE-01: PASS — evidence: 表：机械层 failures 为空、warnings 未列 CE-01；本代码集非 test 代码无 std:: 调用。
- CE-02: PASS — evidence: 表：[dispatch_getinfo](os/kernel/src/misc.rs) 的各返回码全部取自 crate::errno（EINVAL/E2BIG/EFAULT/EPERM/EBUSY/ENOMEM/ENOSYS/ENOENT/OK），未自造错误码，C anchor 在注释里。
- CE-03: PASS — evidence: 表：机械层 failures 为空、warnings 未列 CE-03；通用层接口无 CR3/PTE/TSS/MSR 等硬件名，硬件名只在 arch trait 与启动契约内。
- CE-04: PASS — evidence: 表：机械层 failures 为空；[SPROFILING](os/kernel/src/misc.rs) 用 AtomicBool，代码集无 Rc/RefCell，BKL 临界区无 sleep/schedule/IPC。
- CE-05: PASS — evidence: 表：Ch3 P-1..P-8 均带理由、C anchor 与当前落点；偏离项 P-6/P-7/P-8 标 [ARCH]；delta=0，设计轴 2026-11-21 未变，本轮无新增偏离。
- CE-06: PASS — evidence: 表：[FileLoader](os/boot-shim/src/loader.rs) 有 UEFI、U-Boot、Mock 三个实现，[KernelInfoView](os/libs/minix-boot/src/kernel_info.rs) 有 KernelInfo 与 BootReport 两个实现；无过渡实现、注释代码或无主 TODO，新增抽象数与数据行一致。
- CE-07: PASS — evidence: 表：[FileLoader](os/boot-shim/src/loader.rs)、[BootStorage](os/libs/minix-boot/src/boot_storage.rs)、[KernelInfo](os/libs/minix-boot/src/kernel_info.rs)、[run_self_boot](os/kernel-image/src/bootface_common.rs) 均带五标签；SAFETY 写明不变量由谁建立。
- CE-08: PASS — evidence: 表：[report_exposes_only_the_committed_prefixes](os/libs/minix-boot/src/boot_storage.rs) 删掉 unwrap_or(0) 即红、[wire_source_decode_rejects_noncanonical_images](os/libs/minix-boot/src/handoff_v1.rs) 删掉 end_hi 守卫即红、[test_kinfo_layout_frozen](os/libs/minix-types/src/types/kinfo.rs) 改字段顺序即红。
- 对照: 设计五节逐条对到 9 个代码文件；D-I1..D-I4 的校验点分别在 handoff_v1.rs 的布局守卫、memmap_source.rs 的覆盖审计、boot_storage.rs 的已提交前缀，以及 os/kernel/src/lib.rs 的 arch_boot_finish、enter_kernel_image_v1、kmain 与 bootface_common.rs 的 run_self_boot 中找到。
- 未读懂处: 无结构性问题；唯一不一致是 P-7 的 reader 计数，已写成 finding。
- 可删句: 无；Ch1 的 [ARCH] 注记与 Ch3 P-6/P-7/P-8 都有代码落点，删任一条会失去偏离理由。
- 回读: Ch1 的「三份数据 + 一条衔接」与 KernelInfo、BootReport、BootHandoffV1 三类型一一对应；Ch2 的 D-I1..D-I4 各有对应 gate。
- 结构判定: 设计五节与代码集一一对应，本轮无需新增、合并或改节。
- delta: 第 12 轮全量重判；设计轴未变，代码集仍为同一 9 文件，无新增公开接口。

SUBAGENT WORK END
