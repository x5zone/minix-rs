<!-- wf5 {"body_sha": "78115623c42d179d90eed4cc77629f278eef5cb8ce5540cbbaa0c409e0e75a3c", "commit": "787074a4be11a6d1571baebf8b5e769e84829490", "dispatch": "ses_wf501bootcode110design84147967eef9", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r110-ac01ab15/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r110-ac01ab15/inputs/body-ch12-7e755af2.md": 1.0}, "role": "design-review", "round": "r110", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "7e755af20201ea88a5a4767162d4cd684c2d0cb767dc2847815022d63854e154", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- CE-01: PASS — evidence: 表：机械层 failures 为空（CE-01 不在 failures/warnings）；[KinfoStruct](os/libs/minix-types/src/types/kinfo.rs) 只用 core，[BootStorage](os/libs/minix-boot/src/boot_storage.rs) 只用 core 与 minix_types，无 std/println。
- CE-02: PASS — evidence: 表：GET_KINFO 的用户态可见错误只走 crate::errno 的 E2BIG/EFAULT/EINVAL（[getinfo_kinfo](os/kernel/src/misc.rs)）；引导内部错误 ElfError/DtbMemMapError 只用于 halt/panic，不返回用户态，无自造 errno。
- CE-03: PASS — evidence: 表：通用层未出现 CR3/PTE/MSR 等硬件机制；[KinfoStruct](os/libs/minix-types/src/types/kinfo.rs) 是纯标量 C ABI 字段；启动面 [run_self_boot](os/kernel-image/src/bootface_common.rs) 属启动契约豁免。
- CE-04: PASS — evidence: 表：rg 'Rc<|RefCell<' 只在 misc.rs 的 #[cfg(test)] test_hooks 命中；[BootStorage](os/libs/minix-boot/src/boot_storage.rs) 是栈上固定数组的单所有者，无跨 CPU 共享。
- CE-05: PASS — evidence: 表：[BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs) P-1 [ARCH]（C 无跨镜像 wire）、[RamAuthority](os/libs/minix-boot/src/memmap_source.rs) P-2 重设计（权威域窄于输入对象域）、[FileBytes](os/boot-shim/src/loader.rs) P-6-A 保留并写明否决 Cow 的理由、[KinfoStruct](os/libs/minix-types/src/types/kinfo.rs) P-7 [ARCH]（GET_KINFO 收窄）；每条带 C 锚点与理由，delta：复审轮无新决策。
- CE-06: PASS — evidence: 表：[FileLoader](os/boot-shim/src/loader.rs) 有 UEFI/U-Boot 两实现加 Mock/Borrowed 测试替身与两处真实调用点；[FileBytes](os/boot-shim/src/loader.rs) 两变体封住借用/拥有；[BootStorage](os/libs/minix-boot/src/boot_storage.rs) 用 Option 前缀封住「写而未提交」；判定范围内未见无主 TODO 或注释掉的代码，复审轮不新增抽象。
- CE-07: PASS — evidence: 表：[FileLoader](os/boot-shim/src/loader.rs)、[BootStorage](os/libs/minix-boot/src/boot_storage.rs)、[BootReport](os/libs/minix-boot/src/boot_storage.rs)、[KernelInfo](os/libs/minix-boot/src/kernel_info.rs)、[run_self_boot](os/kernel-image/src/bootface_common.rs) 均带 @semantic/@c-anchor/@owner/@failure/@test；[load_segments_into_phys_memory](os/boot-shim/src/loader.rs) 的 SAFETY 写明不变量由 ValidatedKernelImage 类型证据与调用者的物理前提建立。
- CE-08: PASS — evidence: 表：test_kinfo_layout_frozen（[KinfoStruct](os/libs/minix-types/src/types/kinfo.rs)）断言 32 B 与逐字段 offset；[di1_full_handoff_frame_round_trip](os/libs/minix-boot/src/handoff_v1.rs) 以字节往返钉住 envelope；[gated_loader_runs_gate_before_any_segment_write](os/boot-shim/src/loader.rs) 在 gate 内观察目标页尚未被写；[test_validate_requiring_sources_does_not_borrow_another_inputs_coverage](os/libs/minix-boot/src/kernel_info.rs) 钉住 authority 过滤（去掉过滤该例即变绿）。
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: fact:fact#F1, body-ch12:§1
- §Ch1. 核心抽象 OK — 依据: fact:fact#F5, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OK — 依据: fact:fact#F3, body-ch12:§2.2
- §Ch4. 衔接声明 OK — 依据: fact:fact#F3, body-ch12:§1.3

## Probes
- 未读懂处: 无；20 份必读文件已全部读完，C 侧 add_memmap 的 4 GiB 截断与 roundup/rounddown 已按源码核对。
- 可删句: FileBytes::into_owned 目前只有自身测试调用点，若本轮无新增读者可删（仅建议，不作 finding）。
- 回读: §Ch2 D-I2 的取整方向与 memmap_source 的 push_span / records_cover_mixed 一致。
- 结构判定: 设计 Ch1–Ch4 与代码落点一一对应，无缺节、无越界符号。

SUBAGENT WORK END
