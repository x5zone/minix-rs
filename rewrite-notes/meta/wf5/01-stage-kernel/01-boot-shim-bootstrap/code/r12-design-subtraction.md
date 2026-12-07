<!-- wf5 {"body_sha": "4abce1155e3c5a35d25ce1d9e3a3a1ba8bffcbd94144150eeabaf83a490eaa4a", "commit": "a6fc19a0317a5d82f1e4b733a400771e252574d3", "dispatch": "ses_wf501bootcode12designfab537b996a4", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r12-854039fa/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r12-854039fa/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r12", "rules": "e290b256b35f9b3c", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch3. 决策清单 — P-2 仍以 [RamAuthority](os/libs/minix-boot/src/memmap_source.rs) 作为 RAM 权威类型；`InputObjectId` 的两个变体（DTB、UEFI）都是合法权威，薄 newtype 没有封住任何可命名的非法态，只防止把 record 的 provenance 当 authority 传，而两者的值域相同，且 D-I2 仍写「受 `RamAuthority` 约束」 — 最小修法：P-2 改为「权威即声明的输入对象，直接使用 `InputObjectId`」，删 `RamAuthority` 及其 `DTB`/`UEFI` 常量与 `input_object()`，让 `KernelInfo.authority`、`arch_boot`/`arch_boot_finish`、`validate_requiring_sources`、`authority_has_source_record` 与 wire 的 `ram_authority` 解码直接用 `InputObjectId`，D-I2 的引用同步改名；权威语义留在字段名与 `audit_source_coverage_for` 的过滤里，覆盖审计结果与 C 行为不变 — 依据: §Ch3. 决策清单, §Ch2. 四条不变量
- [P1] §Ch3. 决策清单 — P-7 已声明「五个有 Rust 读者字段（user_sp/nr_procs/nr_tasks/release/version）+ vir_kern_start（有生产者、仓内无读者）」，但 [KinfoStruct](os/libs/minix-types/src/types/kinfo.rs) 的文档仍写「six reader fields」，设计与代码对同一字段集给出两个计数，[ARCH] 口径不一致 — 最小修法：在 P-7 的当前落点注明 `kinfo.rs` 的 `KinfoStruct` 文档须与本节同口径（五个读者字段 + `vir_kern_start`），并把该文档的「six reader fields」改为「five reader fields plus `vir_kern_start` (producer only; no in-repo reader)」，不改代码行为 — 依据: §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量
- §Ch2. 四条不变量 OK — §Ch1. 核心抽象, §Ch3. 决策清单
- §Ch3. 决策清单 OPEN — F-cbb008bef456
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单
- §Ch4. 衔接声明 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch3. 决策清单
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS，按 U-Boot 交接序列交付"
- §Ch3. 决策清单 RESOLVED — F-6c791d9c9961 — "五个有 Rust 读者字段（user_sp/nr_procs/nr_tasks/release/version）+ vir_kern_start（有生产者、仓内无读者）"

## Probes
- CE-01: PASS — evidence: 表：failures 为空，freeze_failures 为空，代码集 9 个 os/**/*.rs
- CE-02: REPORT — evidence: 表：warnings 含 CE-02（errno 映射由 code-correctness 轴判）
- CE-03: PASS — evidence: 表：failures 为空
- CE-04: PASS — evidence: 表：failures 为空
- CE-05: REPORT — evidence: 表：warnings 含 CE-05（设计决策可追溯由 design-review 判）
- CE-06: REPORT — evidence: 表：warnings 含 CE-06；本角色按减法判据给出独立删法提案
- CE-08: REPORT — evidence: 表：CE-08 为 REPORT（测试真断言由 test-audit 轴判）
- 删法: §Ch3. 决策清单 P-2 / memmap_source.rs:struct RamAuthority — 删掉 newtype 后 `KernelInfo.authority`、`validate_requiring_sources`、`authority_has_source_record` 与 wire 的 `ram_authority` 直接用 `InputObjectId`；权威语义留在字段名与 `audit_source_coverage_for` 的过滤里，覆盖审计结果与 C 行为不变
- 减法棘轮: 设计契约无 `## SUBTRACTION-TABLE` 节；按 9 个代码文件清点新增 trait/newtype/间接层 8 项（FileLoader、KernelInfoView、RamAuthority、ValidationLevel、FileBytes、ValidatedKernelImage、BootStorage/BootReport、PreparedJump），除 RamAuthority 外均有两处以上实现或真实调用点，判保留
- 核对范围: 设计 5 个位置全读；代码集 9 个文件全读；C 源 main.c/pre_init.c 全读；逐条核对 P-1..P-8 的落点锚点、D-I1..D-I4 的代码门、Ch4 的 UEFI/U-Boot 交付链
- 结构判定: 设计-代码总体一致；未结的两处是 §Ch3 的 RamAuthority 薄 newtype 与 kinfo.rs 的 reader 计数，均不改外部行为，删除或改注释即可收敛

SUBAGENT WORK END
