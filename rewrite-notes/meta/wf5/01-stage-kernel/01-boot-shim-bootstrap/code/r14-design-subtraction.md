<!-- wf5 {"body_sha": "e895c8854b5bdff95a6d36aa43a71891d06675bce05399b2dc0b0d1977af527e", "commit": "1986ea0552119cdd186025b1a21fe31cf933dcca", "dispatch": "ses_wf501bootcode14designdb2ceaf38ca7", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r14-d46e69f5/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r14-d46e69f5/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r14", "rules": "e290b256b35f9b3c", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch3. 决策清单 — P-5 没有 `[ARCH]` 标注、P-6 的 `[ARCH]` 只覆盖直核形态，而代码里 `BootStorage`、`BootReport`、`FileLoader` 的 `@c-anchor` 都标了 `[ARCH: ...]`，三处一致的分类在设计侧缺位 → 在 P-5 与 P-6 各补一行与代码同口径的 `[ARCH: ...]`，不改变任何语义，只补分类记录 — 依据: §Ch3. 决策清单, §Ch2. 四条不变量
- 删法: §Ch3. 决策清单 P-2 — 删 `RamAuthority`，`authority` 字段与 `validate_requiring_sources` 参数直接用 `InputObjectId`，权威语义留在字段名与 `audit_source_coverage_for` 的过滤里，覆盖审计结果与 C 行为不变

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §01-design.v4, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — 依据: §01-design.v4, §Ch1. 核心抽象
- §Ch2. 四条不变量 OK — 依据: §01-design.v4, §Ch1. 核心抽象
- §Ch3. 决策清单 OPEN — F-cbb008bef456 — P-2 仍写 RamAuthority 并以其为权威类型
- §Ch3. 决策清单 OPEN — F-db8ac91a65e2 — D-I2 仍写「受 RamAuthority 约束」
- §Ch4. 衔接声明 OK — 依据: §01-design.v4, §Ch1. 核心抽象
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS，按 U-Boot 交接序列交付"

## Probes
- CE-01: PASS — evidence: 表：代码集 9 个 os/**/*.rs 文件，failures 为空、warnings 不含 CE-01
- 未读懂处: 无；必读集 20 个文件全部读完（misc.rs 5003 行、memmap_source.rs 3579 行、kernel_info.rs 1354 行、loader.rs 1405 行均分段读全）
- 结构判定: 设计仅五节 49 行，P-2/RamAuthority 仍是唯一成块的减法目标；KernelInfoView 有两个真实实现，MapCounts 用字段名防换位，ValidatedKernelImage 只由 validate 构造，三者均有实质理由
- 回读: D-I4 的三个校验调用点在 os/kernel/src/lib.rs:228、756、1876 对上；Ch4 的 prepare_and_enter_kernel_image、ebs_pair::pair_and_classify、cross_validate_config_dtb、assert_bootstrap_outside_memmap、enter_kernel_image_v1 都在代码里存在

SUBAGENT WORK END
