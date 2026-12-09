<!-- wf5 {"body_sha": "6c11b33ebc6f8fd90956cc9c6be9fad610a798b6f08f9af498bfa5e6435c8a7e", "commit": "5b93f338be3624f940ab092a17b1cc7a32319ee6", "dispatch": "ses_wf501bootcode28design6d8bc9d8a2c6", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r28-761985cf/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r28-761985cf/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r28", "rules": "f96673e6b57d2938", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F5, body-ch12:§2.2
- §Ch1. 核心抽象 RESOLVED — F-3869c95a13f9 — "`BootReport`（发送侧借用视图）`[ARCH: C 无对应类型，直接传 `kinfo_t*` 与一组全局]`"
- §Ch2. 四条不变量 RESOLVED — F-8259178d9448 — "[ARCH: /memory 的页对齐与 C 的 add_memmap 不同"
- §Ch3. 决策清单 OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, fact:fact#F1, body-ch12:§1.1
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS，按 U-Boot 交接序列交付"

## Probes
- 删法: §Ch1–§Ch4 与 os/libs/minix-boot/src/{boot_storage,kernel_info,memmap_source}.rs、os/boot-shim/src/loader.rs、os/kernel-image/src/bootface_common.rs、os/kernel/src/misc.rs、os/libs/minix-types/src/types/kinfo.rs 逐个核对：trait 只有 FileLoader（UEFI/U-Boot 两个真实实现），类型（MapCounts、FileBytes、RamAuthority、SourceRange、SourceKind、SourceOrigin、AddressDomain、InputObjectId、ValidationLevel）各有真实调用点或封住可命名的非法态；删任一项都要把等价检查搬回调用点，语义覆盖不减的整块删除不存在。本轮 diff 只改术语与 [ARCH] 标注，新增抽象为 0，减法棘轮为空表
- CE-01: PASS — evidence: 表：failures 为空、freeze_failures 为空（warnings 为 CE-02/CE-05/CE-06/CE-08；机械层由引擎执行，本报告未重跑）
- 回读: §Ch4 的 pair_and_classify/EBS、cross_validate_config_dtb、assert_bootstrap_outside_memmap、enter_kernel_image_v1 与 U-Boot shim 的 audit_source_coverage 在 os/boot-shim 均有对应符号；§Ch2 D-I4 的四道校验点在 os/kernel/src/lib.rs 与 bootface_common.rs 均有调用点
- 结构检查: §Ch2 D-I1–D-I4 与 handoff_v1/boot_storage/kernel_info/memmap_source 的实现逐条对应，未发现设计有而代码无、或代码有而设计无的约束

SUBAGENT WORK END
