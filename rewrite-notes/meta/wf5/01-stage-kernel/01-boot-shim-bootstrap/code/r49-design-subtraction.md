<!-- wf5 {"body_sha": "ed2deb34c5c656be30f8a508df16582f41bcfbc24864d539d713461a048ec1a2", "commit": "210aa8cd83d8ba6f4e0f15253360dab3a4f4180f", "dispatch": "ses_wf501bootcode49designeb04131c4dff", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r49-74eef068/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r49-74eef068/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r49", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, fact:fact#F5
- §Ch1. 核心抽象 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch3. 决策清单, fact:fact#F1, fact:fact#F5, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量, fact:fact#F2, fact:fact#F4, body-ch12:§1.2, body-ch12:§2.0
- §Ch3. 决策清单 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch3. 决策清单, fact:fact#F1, fact:fact#F3, fact:fact#F5, body-ch12:§1.3
- §Ch4. 衔接声明 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch4. 衔接声明, fact:fact#F3, fact:fact#F4, body-ch12:§2.1

## Probes
- 删法: 按 P-1..P-8 逐项点算可整块删除的抽象：`RamAuthority`、`FileBytes`、`AddressDomain::Virtual` 三项已有作者豁免且 P-2/P-6-A/P-6-B 的现文理由成立；`BootStorage`/`BootReport`/`KernelInfo`/`BootHandoffV1`/`FileLoader` 分别由单所有者提交前缀、发送/接收权威分离、跨镜像固定宽度 wire、UEFI 与 U-Boot 双实现支撑，本轮未找到删去后语义覆盖不减的整块替代。
- SUBTRACTION-TABLE: 设计正文没有独立的 `## SUBTRACTION-TABLE` 表；按 P-1..P-8 的落点逐项点算新增 trait/newtype/状态类型，未发现漏记项与占位行，三项作者豁免项也不重复计入。
- 教学概念账: 三份数据加一条衔接、`KernelInfo`/`BootReport` 的分工、`BootHandoffV1`、`RamAuthority`、`SourceRecord`、`FileLoader` 都能回指一个跨路径差异或跨镜像 ABI 需要，未发现可用既有概念表达却另造新词的多余项。
- CE-01: PASS — evidence: 表：failures 为空（warnings: CE-02/CE-05/CE-06/CE-08；引擎机械层已跑，未复跑工具）
- CE-06: REPORT — evidence: 表：warnings 含 CE-06；本轮减法轴见「删法」行，未新增阻断项
- 核对: §Ch1.1 的 memmap 归属 ↔ `os/libs/minix-boot/src/boot_storage.rs` 的 `BootReport.memmap` 文档；D-I1 wire 守卫 ↔ `os/libs/minix-boot/src/handoff_v1.rs` 的布局断言与 round-trip 测试；D-I4 时序 ↔ `os/kernel/src/lib.rs` 的 `arch_boot_finish`、v1 decode 后的 `validate_requiring_sources`/`resume_boot_pt_alloc`、`kmain` 入口；Ch4 UEFI 落点 ↔ `os/boot-shim/src/uefi_helpers.rs` 的 `pair_and_classify`/`cross_validate_config_dtb`/`assert_bootstrap_outside_memmap`；U-Boot 审计 ↔ `os/boot-shim/src/opensbi_helpers.rs` 的 `audit_source_coverage`。
- 回读: Ch1 的三份数据与一条衔接、Ch2 的 D-I1..D-I4 都能在代码找到单一落点；Ch4 的 UEFI/EBS、U-Boot、直核与 `pre_init`/`head.S` 边界逐条对上，未发现设计与代码相反的主张。
- 结构判定: 5 个位置全部 OK；本轮无 P0/P1/P2/P3，未触发 OPEN。

SUBAGENT WORK END
