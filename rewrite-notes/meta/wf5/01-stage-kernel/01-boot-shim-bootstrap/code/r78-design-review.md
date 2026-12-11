<!-- wf5 {"body_sha": "64e74588a0b99d366793fe9bc42b1a9714790ef4836361fd1b7ef5b9d76096ca", "commit": "763c1cdc265c174f70bf4541e688e2f3f21d9f55", "dispatch": "ses_wf501bootcode78designa951a20b9be5", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r78-899b4648/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r78-899b4648/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r78", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch1. 核心抽象 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, §Ch3. 决策清单
- §Ch2. 四条不变量 OK — 依据: §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch3. 决策清单 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch3. 决策清单, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — 依据: §Ch4. 衔接声明, §Ch1. 核心抽象, §Ch2. 四条不变量

## Probes
- CE-01: PASS — evidence: 表：机械层 CE-01 行 failures 空、freeze_failures 空；9 个 os 代码文件都在各自 crate 根声明 no_std，[FileLoader](os/boot-shim/src/loader.rs) 只用 alloc 与 core，无 std/println。
- CE-02: PASS — evidence: 表：getinfo_kinfo 的 E2BIG/EFAULT/EINVAL 与 C do_getinfo.c 公共尾一致；[getinfo_kinfo](os/kernel/src/misc.rs) 没有自造错误码；引导侧的 DtbMemMapError/ElfError/HandoffV1ReadError 是内部拒绝值，不映射为用户错误。
- CE-03: PASS — evidence: 表：机械层 CE-03 行 failures 空；通用层 [SourceRecord](os/libs/minix-boot/src/memmap_source.rs) 只保存固件原始类型与地址域标签，不做 CR3/PTE/MSR 一类硬件编码；loader、bootface 属启动契约豁免范围。
- CE-04: PASS — evidence: 表：机械层 CE-04 行 failures 空；内核侧 [getinfo_kinfo](os/kernel/src/misc.rs) 只读 ProcessTable 并返回 KcallResult，无 Rc/RefCell；启动面是单线程，无跨 CPU 共享假设。
- CE-05: PASS — evidence: 表：P-1 至 P-8 的三档、理由、备选与否决、落点见 design Ch3；[BootStorage](os/libs/minix-boot/src/boot_storage.rs) 的单所有者、[BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs) 的固定宽度 wire、[KinfoStruct](os/libs/minix-types/src/types/kinfo.rs) 的收窄、[normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) 的规约化均有落点；delta：本轮按冻结集复核，FileBytes、RamAuthority、AddressDomain::Virtual 三项仍按作者裁决与 P-6-A/P-2/P-6-B 保留，未见新的偏离。
- CE-06: PASS — evidence: 表：SUBTRACTION-TABLE 5 行 — [FileLoader](os/boot-shim/src/loader.rs) 有 UEFI 与 U-Boot 两实现加 MockLoader 与生产调用点；[ValidatedKernelImage](os/boot-shim/src/loader.rs) 封住未验证即拷贝；[BootStorage](os/libs/minix-boot/src/boot_storage.rs) 与 BootReport 封住半提交视图；[RamAuthority](os/libs/minix-boot/src/memmap_source.rs) 封住任意 InputObjectId 充当权威；[KinfoStruct](os/libs/minix-types/src/types/kinfo.rs) 收窄 C 全结构。无过渡实现、注释掉代码或无主 TODO。
- CE-07: PASS — evidence: 表：五标签覆盖 [FileLoader](os/boot-shim/src/loader.rs)、[BootStorage](os/libs/minix-boot/src/boot_storage.rs)、[BootReport](os/libs/minix-boot/src/boot_storage.rs)、[KernelInfo](os/libs/minix-boot/src/kernel_info.rs)、[run_self_boot](os/kernel-image/src/bootface_common.rs)；unsafe 的 SAFETY 都写明不变量由谁建立（loader 的 identity map、place_modules 的 exclusive bump、DTB 的 dtb_bounded）。
- CE-08: PASS — evidence: 表：test 表 — [gated_loader_runs_gate_before_any_segment_write](os/boot-shim/src/loader.rs) 把 gate 移到拷贝后会红；[wire_source_decode_rejects_noncanonical_images](os/libs/minix-boot/src/handoff_v1.rs) 删 canonical 检查会红；[source_audit_rejects_a_free_span_without_a_memory_record](os/libs/minix-boot/src/memmap_source.rs) 让审计恒过会红；[test_validate_requiring_sources_refuses_missing_authority](os/libs/minix-boot/src/kernel_info.rs) 回退到另一输入会红；[fill_modules_twice_is_refused](os/libs/minix-boot/src/boot_storage.rs) 去掉 one-shot assert 会红；TEST-DELTA: +0（本轮冻结集无新增测试，测试名留待 §5 对账）。
- SUBTRACTION-TABLE: FileLoader（两实现加 MockLoader，封住取件差异）/ ValidatedKernelImage（封住未验证拷贝）/ BootStorage 与 BootReport（封住半提交视图）/ RamAuthority（封住权威与来源身份混同）/ KinfoStruct（封住 C 全布局外泄），共 5 行。
- 未读懂处: 无；设计节与代码落点逐条对上。
- 结构判定: Ch2 的 D-I1 至 D-I4 与代码的 wire、BootStorage、审计和校验时序一致；Ch3 的落点全部能在代码集内定位。
- 回读: 设计契约整篇与 9 个代码文件复核完毕，未发现新的 P0/P1/P2。

SUBAGENT WORK END
