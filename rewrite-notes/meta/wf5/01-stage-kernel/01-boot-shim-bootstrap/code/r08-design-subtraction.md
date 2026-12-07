<!-- wf5 {"body_sha": "8ee3e0e2ec742ce1337543810094ab5cf070399e1cafd7edb8008d9791c5ed2e", "commit": "355c1b57f4e95322226fb229344b4a432d838015", "dispatch": "ses_wf501bootcode08designe374dee3fbcd", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kerninfo.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r08-735e0f1a/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r08-735e0f1a/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r08", "rules": "0d3c4c20c1e11832", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §Ch1. 核心抽象 — 接缝/腿 → 衔接/通路：「一条接缝」「一条接缝的落点注释纪律」「U-Boot shim 腿/UEFI 腿/按腿不同」命中禁用词，改成「一条衔接/分界」「直核自举与 U-Boot 通路、UEFI 通路/按启动路径不同」后，三份数据+来源记录+按腿归属的语义覆盖不减（只换惯用词） — 最小修法：本节四处「接缝」改「衔接」、三处「腿」改「通路/启动路径」 — 依据: §Ch1. 核心抽象
- [P1] §Ch2. 四条不变量 — D-I3 的「UEFI 腿的来源记录」→「UEFI 通路的来源记录」：命中禁用词，替换为通路后「来源记录直写 wire arena 的 source 分区、不经 BootStorage」的语义覆盖不减 — 最小修法：D-I3 行内「UEFI 腿」改「UEFI 通路」 — 依据: §Ch2. 四条不变量
- [P1] §Ch4. 接缝声明 — 标题「接缝声明」与正文「U-Boot shim 腿无 EBS」→「衔接声明」「U-Boot 通路无 EBS」：命中禁用词，替换后 01/02 分界与交付时序的语义覆盖不减 — 最小修法：标题改「衔接声明」，正文「腿」改「通路」 — 依据: §Ch4. 接缝声明

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:fact#F1, fact:fact#F4
- §Ch1. 核心抽象 OPEN — 依据: §Ch1. 核心抽象
- §Ch2. 四条不变量 OPEN — 依据: §Ch2. 四条不变量
- §Ch3. 决策清单 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:fact#F5, fact:fact#F4
- §Ch4. 接缝声明 OPEN — 依据: §Ch4. 接缝声明

## Probes
- CE-01: PASS — evidence: 表：failures=[]、freeze_failures=[]；warnings 仅 CE-02/CE-05/CE-06/CE-08，未含 CE-01
- 删法: §Ch1/§Ch2/§Ch4 禁词「接缝→衔接」「腿→通路/启动路径」整段替换后，三份数据+来源记录+四条不变量+01/02 分界的语义覆盖不减；逐项核对新增抽象：FileLoader 有 Uboot/Uefi 两实现加 MockLoader，KernelInfoView 有 KernelInfo/BootReport 两实现且被 kernel/src/lib.rs:land_and_store 泛型消费，RamAuthority/BootStorage/ValidatedKernelImage/FileBytes/ValidationLevel 各自封住非法态或保证两实现以上，无「单实现+单导入者」trait 可整块内联
- 未读懂处: 设计 Ch1 的「消费者各自扣除」只给结论未给扣除点清单；核对代码落在 kernel_info.rs 的 validate_view 与 vm_handoff::classify，本轴不改语义，记为可删的指路细节（P3 级，未成行）
- 回读: 重读 P-1..P-8 的当前落点，handoff_v1.rs:WIRE_MEMMAP_CAP/WIRE_RESERVED_CAP、boot_storage.rs:fill_map_tables、memmap_source.rs:SourceRecord 与 kernel_info.rs:KinfoStruct 全部对得上，无设计-代码偏离
- 结构判定: §Ch3 决策清单与 §01-design.v4 顶层无需改动；§Ch1/§Ch2/§Ch4 因禁词为 OPEN，词替换到位即可收敛

SUBAGENT WORK END
