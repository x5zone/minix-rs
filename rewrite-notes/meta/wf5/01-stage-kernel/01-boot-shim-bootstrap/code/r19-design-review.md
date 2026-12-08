<!-- wf5 {"body_sha": "ca60c235c5ae5b98478cbbe7c499aa09ee6f999c3ff8c123e3999d6a7c261302", "commit": "c9ff935daf7be0bca8e3e48758158b359d8b7c1f", "dispatch": "ses_wf501bootcode19designb9cda0e4d78f", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r19-e1703bf9/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r19-e1703bf9/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r19", "rules": "923163dadd81fa89", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch1. 核心抽象 — `memmap` 被写成“仅保留 conventional（可用 RAM）条目”，但同一句又写内核镜像/模块 blob 留在表内；[KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 的字段文档明确说 `memmap` “not pre-filtered”、消费者各自扣除 — 把“可用 RAM”改成“引导器标为可用的 RAM 候选（按通路含内核/模块占用）”，或删去括注只保留“未预裁剪、消费者自行扣除” — 依据: §Ch1. 核心抽象, §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）
- [P2] §Ch2. 四条不变量 — D-I2 对权威来源与 reserved 取整都作了过宽的概括：直核发送面 [run_self_boot](os/kernel-image/src/bootface_common.rs) 直接传入 `RamAuthority::DTB`，并非“只从信封 ram_authority 的 0/1 取”；固件前缀的 reserved 投影走 [push_span](os/libs/minix-boot/src/memmap_source.rs) 的内向页对齐，并非一律向外，只有声明保留走 [declared_page_range](os/libs/minix-boot/src/memmap_source.rs) 的外向取整，而审计 [records_cover_page_rounded](os/libs/minix-boot/src/memmap_source.rs) 对记录统一外扩 — 按面写清权威来源，并改为“声明保留外扩、固件前缀内收、审计统一外扩覆盖” — 依据: §Ch2. 四条不变量, §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）
- [P3] §Ch3. 决策清单 — P-1 写“`KernelInfo` 按值交接”，但跨镜像交接实际由 `BootHandoffV1` wire 承载、接收侧在 `.bss` 重建，`KernelInfo` 只在进程内按值（[KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 文档也说是 in-process value） — 改成“`KernelInfo` 是进程内值类型，不经跨镜像 ABI；跨镜像由 `BootHandoffV1` 承载” — 依据: §Ch3. 决策清单, §Ch1. 核心抽象
- [P3] §Ch3. 决策清单 — P-1/P-3/P-4/P-5/P-6/P-8 的“当前落点”用 basename（如 `kernel_info.rs:struct KernelInfo`），从仓库根不可解析，与 P-7 的全路径写法不一致 — 统一补全 `os/libs/minix-boot/src/` 等仓库相对路径（或改 `[symbol](path)`） — 依据: §Ch3. 决策清单, §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OPEN — 依据: §Ch1. 核心抽象, §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）
- §Ch2. 四条不变量 OPEN — 依据: §Ch2. 四条不变量, §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）
- §Ch3. 决策清单 OK — 对照: §Ch3. 决策清单, §Ch1. 核心抽象（P3 记录：P-1 措辞、落点锚点）
- §Ch4. 衔接声明 OK — 对照: §Ch4. 衔接声明, §Ch2. 四条不变量

## Probes
- CE-01: PASS — evidence: 表：failures=[]（机械层，代码集 9 个 os/**/*.rs）
- CE-02: PASS — evidence: [copy_struct_to_caller](os/kernel/src/misc.rs) 的 E2BIG/EFAULT/EINVAL/EBUSY/ENOSYS/ENOENT/EPERM/ENOMEM 均取自 crate::errno；C 锚 do_getinfo/do_trace/do_update/do_sprofile
- CE-03: PASS — evidence: [KernelInfo](os/libs/minix-boot/src/kernel_info.rs)、[BootReport](os/libs/minix-boot/src/boot_storage.rs) 无 CR3/PTE/MSR 等硬件名；[run_self_boot](os/kernel-image/src/bootface_common.rs) 属启动契约；misc.rs 的 x86 ABI 是 wire 字段
- CE-04: PASS — evidence: [dispatch_trace](os/kernel/src/misc.rs) 用 Atomic/BKL，无 Rc/RefCell；boot-shim 单线程使用 Vec
- CE-05: PASS — evidence: Ch3 P-1..P-8 有理由/落点；[memmap_source](os/libs/minix-boot/src/memmap_source.rs) 顶部记录拒绝 source trait、P-2 明确拒绝 newtype；delta: v4 的 2026-11-21 重写轴把 C 的 cut_memmap 改为按通路保留/标记 + 来源记录（Ch1 [ARCH]），v3 仅作事实来源
- CE-06: PASS — evidence: [FileLoader](os/boot-shim/src/loader.rs) 有 Uefi/Uboot 两实现 + MockLoader；[KernelInfoView](os/libs/minix-boot/src/kernel_info.rs) 有 KernelInfo/BootReport 两实现；[ValidationLevel](os/libs/minix-boot/src/kernel_info.rs) 三态；无 TODO/死代码；SUBTRACTION-TABLE 由 design-subtraction 报告承载
- CE-07: PASS — evidence: 五标签见 [FileLoader](os/boot-shim/src/loader.rs)、[BootStorage](os/libs/minix-boot/src/boot_storage.rs)、[KernelInfo](os/libs/minix-boot/src/kernel_info.rs)、[run_self_boot](os/kernel-image/src/bootface_common.rs)；[load_segments_into_phys_memory](os/boot-shim/src/loader.rs) 的 SAFETY 写明不变量由调用者建立
- CE-08: PASS — evidence: [test_bss_region_is_zeroed_after_load](os/boot-shim/src/loader.rs)、[test_validate_requiring_sources_does_not_borrow_another_inputs_coverage](os/libs/minix-boot/src/kernel_info.rs)、[di1_full_handoff_frame_round_trip](os/libs/minix-boot/src/handoff_v1.rs)、[source_audit_rejects_a_no_map_record_as_reserved_source](os/libs/minix-boot/src/memmap_source.rs)、[first_duplicate_key_wins](os/libs/minix-boot/src/boot_params.rs)、[report_exposes_only_the_committed_prefixes](os/libs/minix-boot/src/boot_storage.rs)、[test_kinfo_payload_field_mapping](os/kernel/src/misc.rs)，测试含变异说明
- 读回: §Ch1 的“可用 RAM”与同句“内核镜像留在表内”对读仍矛盾；§Ch2 的取整句在固件前缀上对不上 push_span
- 结构判定: Ch1 三件套 + 两表 + 一条衔接的分层成立；Ch2 的 D-I1/I3/I4 与代码落点逐项对得上
- 未读懂处: 无；P-8 的“十条可观察分歧”指向正文 §3.2.2，Ch1/Ch2 尚未出现该节，留待 Ch3 对账
- 可删句: P-1 的“按值交接”易与跨镜像 wire 混淆（见 P3 finding）

SUBAGENT WORK END
