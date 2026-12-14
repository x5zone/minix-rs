<!-- wf5 {"body_sha": "ac9e609740cc162453184d4447d8500b46e0f91db50873af66f38d344d33a0e8", "commit": "854ccfba34777845f8d99f04308a13e8e82e18c9", "dispatch": "ses_wf501bootcode101design22b7777382a2", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r101-14e57cbc/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r101-14e57cbc/inputs/body-ch12-7e755af2.md": 1.0}, "role": "design-review", "round": "r101", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "7e755af20201ea88a5a4767162d4cd684c2d0cb767dc2847815022d63854e154", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: fact:pre, body-ch12:§1.0, §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch1. 核心抽象 OK — 依据: §01-design.v4, fact:fact#F1, fact:fact#F5, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §01-design.v4, fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OK — 依据: §01-design.v4, fact:fact#F3, fact:fact#F4, body-ch12:§1.3
- §Ch4. 衔接声明 OK — 依据: §01-design.v4, fact:fact#F3, body-ch12:§1.0

## Probes
- CE-01: PASS — evidence: 表：CE-01 机械层 failures 为空；[KinfoStruct](os/libs/minix-types/src/types/kinfo.rs) 所在 crate 为 #![no_std]，boot-shim 为 cfg_attr(not(test), no_std)；代码集无非 alloc 的 String/Vec 生产用法
- CE-02: PASS — evidence: 表：Error | errno | C anchor；[getinfo_kinfo](os/kernel/src/misc.rs) → E2BIG/EFAULT/OK | minix3/include/minix/errno.h | do_getinfo.c 公共尾部；DtbMemMapError 与 ElfError 是启动期拒绝枚举，不跨 syscall 边界
- CE-03: PASS — evidence: 表：CE-03 机械层 failures 为空；[BootReport](os/libs/minix-boot/src/boot_storage.rs) 与 [SourceRecord](os/libs/minix-boot/src/memmap_source.rs) 无 CR3/PTE/MSR 类硬件名；bootface_common 与 loader 属启动契约豁免面
- CE-04: PASS — evidence: 表：CE-04 机械层 failures 为空；[getinfo_kinfo](os/kernel/src/misc.rs) 经 copy_struct_to_caller 在 BKL 下读内核局部并跨空间拷贝（可挂起为 VmSuspend），无 Rc/RefCell、无 sleep/schedule/IPC；[BootStorage](os/libs/minix-boot/src/boot_storage.rs) 是单线程启动期单所有者
- CE-05: PASS — evidence: 表：[BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs) | C 无跨镜像 wire | [ARCH] | 双镜像各有 .bss，固定宽度分区可验 | 备选 KernelInfo 裸内存布局已否决（P-1）；[RamAuthority](os/libs/minix-boot/src/memmap_source.rs) | DTB/UEFI 两输入 | 重设计 | 权威域窄于输入域，tag 不能冒充权威（P-2） | 备选 newtype 已否决；delta：在冻结代码集上复判，三档结论与当前代码一致
- CE-06: PASS — evidence: 表：[FileLoader](os/boot-shim/src/loader.rs) | UefiFileLoader(Owned)+UbootFileLoader(Borrowed)+2 测试替身 | 消除两套取件路径 | 取件抽象 | PASS；[ValidatedKernelImage](os/boot-shim/src/loader.rs) | load_segments_into_phys_memory 唯一入口 | 封住未校验 ELF 加载 | 类型票据 | PASS；[MapCounts](os/libs/minix-boot/src/boot_storage.rs) | fill_map_tables 双表一次提交 | 封住只更新一表的半状态 | 字段命名防交换 | PASS；无占位行
- CE-07: PASS — evidence: 表：五标签覆盖 [BootStorage](os/libs/minix-boot/src/boot_storage.rs)、[BootReport](os/libs/minix-boot/src/boot_storage.rs)、[FileLoader](os/boot-shim/src/loader.rs)、[KernelInfo](os/libs/minix-boot/src/kernel_info.rs)、[run_self_boot](os/kernel-image/src/bootface_common.rs)；unsafe SAFETY 写明不变量由物理启动契约（identity-mapped RAM、linker-script LMAs）建立
- CE-08: PASS — evidence: 表：normalize_param_buf | 容量门 | 精确边界保留、越界整条丢弃 | 去掉 .min 或 dropped 门即红 | PASS；BootStorage::fill_* | 二次提交 | should_panic 命中提交位 | 删 assert 即红 | PASS；[wire_source_decode_rejects_noncanonical_images](os/libs/minix-boot/src/handoff_v1.rs) | 非规范 wire | tag/域/零词逐项拒绝 | 放宽任一检查即红 | PASS；[source_audit_accepts_random_adjacent_partitions_and_rejects_holes](os/libs/minix-boot/src/memmap_source.rs) | 随机相邻分区 | 覆盖通过、挖洞拒绝 | 审计取整改一页即红 | PASS；[test_kinfo_payload_field_mapping](os/kernel/src/misc.rs) | GET_KINFO 字段映射 | 交换字段即红 | 改常量即红 | PASS；[test_load_boot_modules_into_trims_elf_to_file_end](os/boot-shim/src/loader.rs) | ELF 尾部裁剪 | 0x1800 对非 ELF 全长 | 去掉 elf_file_end 即红 | PASS；delta: +0（冻结代码集）
- 回读: 设计 Ch1–Ch4 的每个落点符号都在代码集中逐一定位，未发现契约与实现分叉。
- 结构判定: 五个位置均无 P0/P1/P2；CE-06 的抽象都有生产调用点或测试替身。
- 可删句: 未发现可删的生产代码；load_segments_into_buffer 按设计只在测试编译。

SUBAGENT WORK END
