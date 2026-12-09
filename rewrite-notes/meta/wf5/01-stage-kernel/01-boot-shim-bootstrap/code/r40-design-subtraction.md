<!-- wf5 {"body_sha": "b52193d384311f35471dd1a984f79dcff7f876bf925e8ea37eef7e77af361ffe", "commit": "6ce4e7a5cccb5d45b4fc301204a00b2449cf6bbd", "dispatch": "ses_wf501bootcode40design7d3b1c8eb6df", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r40-d297d333/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r40-d297d333/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r40", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch1. 核心抽象 — `KernelInfo::as_report` 只是把已存的 `BootReport<'static>` 复制成借用视图，而 `KernelInfo` 已有 `Deref<Target = BootReport>`，三处生产调用点（`validate_requiring_sources`、`check_boot_postconditions`、`store_kernel_info`）与测试都能直接传 `&KernelInfo` 经 deref coercion 得到同一个 `&BootReport`，删除后不改变任何可观察行为 — 删除 `as_report`，改为 `validate_view(self, Some(self.authority))`、`check_boot_postconditions_view(self)`、`land_and_store(kernel_info, kernel_info.authority)`，测试改用 `info.validate_before_tables()` 一类直接调用 — 依据: §Ch1. 核心抽象
- 删法: `KernelInfo::as_report`（os/libs/minix-boot/src/kernel_info.rs）删掉后，调用点直接传 `&KernelInfo` 由 `Deref` 得到 `&BootReport`，语义覆盖不减

## Verdicts
- §01-design.v4 OK — §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OPEN — 依据: §Ch1. 核心抽象
- §Ch2. 四条不变量 RESOLVED — F-43c50b45340e — "`validate_view` 只按「是否声明了 RAM 权威」区分宽松/严格两级（`Some` 严格、`None` 宽松）"
- §Ch3. 决策清单 RESOLVED — F-d678a107dae6 — "Rust 统一分词、拒绝与整条丢弃规则，UEFI 与 DTB 两源共用"
- §Ch4. 衔接声明 OK — §Ch4. 衔接声明, fact:fact#F4

## Probes
- CE-01: PASS — evidence: 表：failures 为空（warnings: CE-02、CE-05、CE-06、CE-08；freeze_failures 为空）
- 结构判定: 五个位置逐一对照代码落点；Ch2/Ch3 两条旧 finding 在当前代码上核实已修复；Ch1 新报一条投影层减法。
- 未读懂处: 无（必读集 20 个文件全部读完）。
- 范围疑问: `records_cover` 与 `records_cover_mixed` 是同一条贪心链的两个副本（os/libs/minix-boot/src/memmap_source.rs），不在本篇符号范围，只记录不判。
- 减法棘轮: 设计文档是 v4 压缩稿，没有旧 v3 的 `## SUBTRACTION-TABLE`；CE-06 在机械层是 warning 而非 FAIL，故不报 FATAL。

SUBAGENT WORK END
