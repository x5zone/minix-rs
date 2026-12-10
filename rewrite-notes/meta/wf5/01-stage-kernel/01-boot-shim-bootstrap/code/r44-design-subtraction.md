<!-- wf5 {"body_sha": "76d9e0552e32395a5e5c849387e6d9270f3afce2f0b5e14672c5e79b5d5b275e", "commit": "1788f206baf4beb0f150254a2ca773db8948143c", "dispatch": "ses_wf501bootcode44design0b0395ab0b27", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r44-98dac7a9/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r44-98dac7a9/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r44", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch1. 核心抽象 — `KernelInfo` 的 `report` 字段上叠着 memmap/reserved_regions/kern_virt_base/kern_phys_base/kern_size/boot_modules/platform_sources/param_buf 多组字段说明（`os/libs/minix-boot/src/kernel_info.rs`），而这些字段只定义在 `BootReport`（`os/libs/minix-boot/src/boot_storage.rs`），同一份说明存在两处可漂移的副本 → 把这些说明移到 `BootReport` 的对应字段，`KernelInfo` 只留一句指向；文档信息不丢，只归位到唯一定义处。 — 最小修法：移动注释块（`[ARCH]`/`@c-anchor` 随字段走），不删内容。 — 依据: §Ch1. 核心抽象
- [P3] §Ch2. 四条不变量 — `validate_view` 的严格分支手写 `view.source_records.iter().any(|r| r.input_object == authority.input_object())`，与同文件 `authority_has_source_record` 是同一谓词的第二份实现 → 改调 `authority_has_source_record(view.source_records, authority)`；比较对象、panic 条件与覆盖范围完全相同，该 helper 已有自己的单测与生产调用点（`os/kernel/src/lib.rs`）。 — 最小修法：替换为 helper 调用，保留原断言消息。 — 依据: §Ch2. 四条不变量

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch3. 决策清单
- §Ch1. 核心抽象 RESOLVED — F-23dd77ebe625 — "`KernelInfo` 通过 `Deref<Target = BootReport<'static>>` 直接充当借用视图"
- §Ch2. 四条不变量 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch3. 决策清单 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象

## Probes
- 删法: §Ch1–§Ch4 / os/libs/minix-boot/src/{kernel_info,boot_storage,handoff_v1,memmap_source}.rs + os/boot-shim/src/loader.rs + os/kernel-image/src/bootface_common.rs + os/kernel/src/misc.rs + os/libs/minix-types/src/types/kinfo.rs — 逐块问过整块删除：FileLoader 有 UEFI 与 U-Boot 两个生产实现且真实取件，不能内联；ValidatedKernelImage 是物理装载的唯一入口票据，删掉就失去「校验先于写内存」的类型证据；BootReport 与 KernelInfo 合并会引入第二份权威（Ch1 已论证）；BootStorage 的六个 fill_* 各自封住「写了未提交」半态，没有可删的族。可删的只有两处：KernelInfo 上挂错位置的字段说明、validate_view 里手写的权威谓词，已各记一条 P3。
- 减法棘轮: 按当前状态对账：代码集 9 个文件里没有单实现+单导入者的 pub trait（FileLoader 有两个生产实现加测试替身）；FileBytes（F-a7e8dcc1f1a1）、RamAuthority（F-cbb008bef456）、AddressDomain::Virtual（F-c94f91ec00f1）三项已由作者豁免，不重报；其余新类型均有真实调用点或封住可命名非法态，未发现漏记账。
- CE-01: PASS — evidence: 表：failures 为空，freeze_failures 为空；warnings 仅 CE-02/CE-05/CE-06/CE-08（CE-01 不在其中）。
- 范围判定: 范围裁决文件对 kernel_info.rs 的 ValidationLevel/as_report 与 misc.rs 的 getinfo_kinfo_payload 查无此符号，按提示对相应文件全量审；本轮 finding 仍只落在五个设计位置上，未越界。

SUBAGENT WORK END
