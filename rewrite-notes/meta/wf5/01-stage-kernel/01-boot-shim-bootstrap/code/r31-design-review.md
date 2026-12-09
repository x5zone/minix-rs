<!-- wf5 {"body_sha": "f744fea66cdf5440b65e48d719a1e82ddccdb608de68c98b6250032a6a78d1fe", "commit": "5260a2faa4e8430bb9a90ecb05415d27aa8de308", "dispatch": "ses_wf501bootcode31design0d4bdca8dd5b", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r31-d8380755/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r31-d8380755/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r31", "rules": "f96673e6b57d2938", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — D-I4 已改成现行的两级校验 API，但 kernel_info.rs 的 source_records 字段注释与 check_boot_postconditions 文档仍各引用一次不存在的 Self::validate，intra-doc 链接会落空 — 把两处指路改成现行入口 validate_requiring_sources / validate_before_tables，或删掉该句 — 依据: §Ch2. 四条不变量

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §01-design.v4, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — §01-design.v4, §Ch1. 核心抽象
- §Ch2. 四条不变量 RESOLVED — F-6be86aee7871 — "宿主测试经 `BootReport::validate_before_tables` 校验手工构造的布局"
- §Ch3. 决策清单 OK — §01-design.v4, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — §01-design.v4, §Ch1. 核心抽象

## Probes
- CE-01: PASS — evidence: 表：failures 空、warnings 不含 CE-01；非 test 区无 std::；[FileLoader](os/boot-shim/src/loader.rs)
- CE-02: PASS — evidence: 表：EINVAL=22、EFAULT=14、E2BIG=7、EBUSY=16、ENOSYS=78、ENOMEM=12、EPERM=1、ENOENT=2 均在 minix3/include/errno.h；[dispatch_getinfo](os/kernel/src/misc.rs)
- CE-03: PASS — evidence: 表：failures 空；9 文件仅 kinfo.rs 注释出现 C 兼容字段名 freepde_start（PDE），无 CR3/PTE/MSR/GIC/CSR/EFER/IDT/IOAPIC；[SourceRecord](os/libs/minix-boot/src/memmap_source.rs)
- CE-04: PASS — evidence: 表：failures 空；[dispatch_getinfo](os/kernel/src/misc.rs) 无 Rc/RefCell；BKL 区间无 sleep/schedule/IPC；跨空间拷贝只返回 VmSuspend
- CE-05: PASS — evidence: 表：P-1..P-8 各有理由与落点；[ARCH] 标于 P-5/P-6/P-7/P-8 与 Ch1 memmap；C anchor 见 P-5 的 pre_init.c/main.c、P-8 的 mb_set_param；delta：D-I4 由不存在的 Standard 级改为现行两级 API（F-6be86aee7871），无其它设计改动
- CE-06: PASS — evidence: 表：FileLoader | UEFI/U-Boot/Mock 三实现 + 两处生产调用 | 封住取件来源泄漏 | 无；ValidationLevel | 两臂均被调用 | 收掉无消费者的第三级 | 无；RamAuthority | 两变体 + 单向 input_object() | 封住 tag 冒充权威 | 作者已豁免 F-cbb008bef456
- CE-07: PASS — evidence: 五标签齐于 [FileLoader](os/boot-shim/src/loader.rs)、[BootStorage](os/libs/minix-boot/src/boot_storage.rs)、[KernelInfo](os/libs/minix-boot/src/kernel_info.rs)
- CE-08: PASS — evidence: 表：segment_spans_rejects_a_wrapping_span | paddr+memsz 溢出→InvalidSegment | 去掉 checked_add 即红；wire_source_decode_rejects_noncanonical_images | 非规范 wire 拒绝 | 去掉 end_hi/canonical 检查即红；dtb_source_capacity_is_reachable_at_exactly_forty | 40 容量边界 | 改小 DTB_SOURCE_MAX 即红；test_validate_requiring_sources_rejects_records_from_the_other_input | 权威过滤 | 传 None 即接受

SUBAGENT WORK END
