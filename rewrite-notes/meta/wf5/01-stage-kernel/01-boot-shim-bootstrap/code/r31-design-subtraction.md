<!-- wf5 {"body_sha": "a1d45528987dd836ba915ed28a14d8ef065fa58001f5cc5e80f77bac83d71ae4", "commit": "5260a2faa4e8430bb9a90ecb05415d27aa8de308", "dispatch": "ses_wf501bootcode31design58fa26674b23", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r31-d8380755/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r31-d8380755/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r31", "rules": "f96673e6b57d2938", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch3. 决策清单 — `AddressDomain::Virtual`（`os/libs/minix-boot/src/memmap_source.rs`）没有生产者：生产代码只构造 `Physical` 与 `UefiMmioPortSpace`，`Virtual` 只出现在 `handoff_v1` 的 tag/解码测试里，是提前预留的地址域 → 删掉该变体后 tag 0/2 的编号不变，`from_tag(1)` 返回 `None` 让 wire 解码对未知域 fail-closed（比现在解码成 provenance-only 变体更保守），tag 测试改断言 `None`、非物理解码测试改用 `UefiMmioPortSpace`，注释保留「tag 1 reserved」；v1 记录本就只有物理域，语义覆盖不减 — 最小修法：删除 `Virtual` 变体、`tag()`/`from_tag()` 的两个 match 臂与测试引用。依据: §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §01-design.v4, §Ch1. 核心抽象
- §Ch1. 核心抽象 RESOLVED — F-23a9759d43bb — "`BootReport` 的九个字段在 `KernelInfo` 里只存一份（`report` 字段）"
- §Ch2. 四条不变量 RESOLVED — F-79642cda0dc1 — "`ValidationLevel` 只有 `BeforeTables` / `Strict` 两级"
- §Ch3. 决策清单 OPEN — F-a7e8dcc1f1a1
- §Ch4. 衔接声明 OK — 依据: §01-design.v4, §Ch1. 核心抽象
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS"

## Probes
- 删法: §Ch3. 决策清单 / AddressDomain::Virtual 与 FileBytes：删掉无生产者的地址域变体，FileBytes 换成 Cow<'a, [u8]>
- CE-01: PASS — evidence: 表：failures 为空；代码集 9 个 os/**/*.rs 文件
- CE-03: PASS — evidence: 表：failures 为空
- CE-04: PASS — evidence: 表：failures 为空

SUBAGENT WORK END
