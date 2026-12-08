<!-- wf5 {"body_sha": "b6733e4a82ab1be04f702b6107c6550d4c50f9e9c4c5acc3e39f4b900caddcf9", "commit": "ce63ddf7b86aae3ecc7788095f4806caee160f2d", "dispatch": "ses_wf501bootcode20design8a1eeb4058ef", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r20-eb64b4ba/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r20-eb64b4ba/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r20", "rules": "923163dadd81fa89", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch1. 核心抽象 — 权威的交叉绑定点写成 `arch_boot_finish`，但该函数只是直核 `arch_boot` 的公共尾声；跨镜像面的 `ram_authority` 在 `arch_boot_resume_v1` 解码进 `KernelInfo.authority` 后由 `validate_requiring_sources` 绑定，那条路径不经过 `arch_boot_finish` — 改为“直核面在 `arch_boot_finish` 用 `authority_has_source_record` 交叉绑定，跨镜像面由解码出的 `KernelInfo.authority` 在 `validate_requiring_sources` 里绑定” — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- [P3] §Ch3. 决策清单 — P-7 的五个读者字段清单出现两次（“（user_sp、nr_procs、nr_tasks、release、version）（user_sp/nr_procs/nr_tasks/release/version）”）；P-1 的“跨镜像不走 ABI”与“由 BootHandoffV1 wire 承载、接收侧在 .bss 重建”相抵（固定宽度 wire 本身就是跨镜像 ABI），句尾“不做跨镜像 ABI”又重复一次 — P-7 删掉后一个括注；P-1 改为“不走进程内结构体 ABI，由 BootHandoffV1 wire 承载”，并删去句尾重复的“不做跨镜像 ABI” — 依据: §Ch3. 决策清单, §Ch1. 核心抽象

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch1. 核心抽象 OPEN — 依据: §Ch1. 核心抽象
- §Ch1. 核心抽象 RESOLVED — F-e47816130cff — "conventional（可用 RAM）的投影，未按消费者预裁剪"
- §Ch2. 四条不变量 RESOLVED — F-b846733d23f1 — "两条直核面按构造直接传 `RamAuthority`"
- §Ch3. 决策清单 OK — 依据: §Ch1. 核心抽象, §Ch3. 决策清单
- §Ch4. 衔接声明 OK — 依据: §Ch1. 核心抽象, §Ch4. 衔接声明

## Probes
- CE-01: PASS — evidence: 表：机械层 failures=[]（9 个 os/**/*.rs 文件）；crate 根 `#![no_std]`，os/boot-shim 用 `#![cfg_attr(not(test), no_std)]`，`#[cfg(test)]` 例外显式。
- CE-02: PASS — evidence: 表：EINVAL/EPERM/EBUSY/ENOSYS/ENOMEM/E2BIG/ENOENT/EFAULT 均取自 `crate::errno`（minix3 errno.h 值）；[dispatch_getinfo](os/kernel/src/misc.rs) 与 [dispatch_trace](os/kernel/src/misc.rs) 无自造错误码。
- CE-03: PASS — evidence: 表：机械层 CE-03 无 FAIL；通用视图 [KernelInfoView](os/libs/minix-boot/src/kernel_info.rs) 只暴露 memmap/reserved/modules/platform/param/kern_* 的 OS 语义字段，硬件名留在 arch 层与启动契约。
- CE-04: PASS — evidence: 表：[dispatch_profile](os/kernel/src/misc.rs) 用 AtomicBool 的 compare_exchange 管理 SPROFILING；内核 `Rc`/`RefCell` 机械扫描无命中；BKL 临界区无 sleep/schedule/IPC。
- CE-05: PASS — evidence: 表：P-1…P-8 决策行给出理由与落点（P-5/P-6/P-7/P-8 标 [ARCH]，P-1/P-3/P-4 为载荷内部结构选择），C 锚点见 pre_init.c/main.c/table.c；delta：D-I2 改为按面写权威来源与三类取整（直核直传、信封 0/1、声明外扩/前缀内收/审计统一），比上轮更可核。
- CE-06: PASS — evidence: 表：新增抽象 [KernelInfoView](os/libs/minix-boot/src/kernel_info.rs) 有 KernelInfo/BootReport 两个实现、[FileLoader](os/boot-shim/src/loader.rs) 有 UEFI/U-Boot 两个生产实现加 Mock、[ValidatedKernelImage](os/boot-shim/src/loader.rs) 封住未校验镜像、[MapCounts](os/libs/minix-boot/src/boot_storage.rs) 防双表串位；无无主 TODO 与过渡实现。
- CE-07: PASS — evidence: 表：五标签覆盖 [BootStorage](os/libs/minix-boot/src/boot_storage.rs)、[run_self_boot](os/kernel-image/src/bootface_common.rs)、[FileLoader](os/boot-shim/src/loader.rs)；unsafe 的 SAFETY 写出不变量由谁建立（boot 单 hart、DTB 边界、独占 name pool）。
- CE-08: PASS — evidence: 表：布局与 round-trip 测试见 [BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs) 的 di1_* 用例；source 审计负例见 [audit_source_coverage](os/libs/minix-boot/src/memmap_source.rs) 的非对齐/部分覆盖用例；二次 fill panic 与严格门负例见 [BootStorage](os/libs/minix-boot/src/boot_storage.rs)、[validate_requiring_sources](os/libs/minix-boot/src/kernel_info.rs)；删 authority 过滤或取整分支即变红。
- 回读: Ch1 的 `arch_boot_finish` 绑定句与 Ch3 的 P-1/P-7 重复表述需要回改；其余段落与代码锚点一致。
- 未读懂处: 无（D-I2 按面改写后的取整规则与 memmap_source 的 mixed 审计逐条对得上）。
- 结构判定: 设计轴仍是“引导交接载荷”，三分数据加一条衔接的结构未被代码改动破坏，本轮只有绑定句与两处措辞需要收敛。
SUBAGENT WORK END
