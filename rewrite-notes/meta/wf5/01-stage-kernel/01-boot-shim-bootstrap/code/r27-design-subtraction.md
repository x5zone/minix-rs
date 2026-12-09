<!-- wf5 {"body_sha": "5a5a4c5c9251e2bacb2f9babe863af56394267ad96ff05687599335138207441", "commit": "56ff6f7f88096e69a40094ed535b091d5e035aff", "dispatch": "ses_wf501bootcode27designfb9014121078", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r27-35a1d4fd/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r27-35a1d4fd/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r27", "rules": "f96673e6b57d2938", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch1. 核心抽象 — `BootReport` 在代码里带 `[ARCH: no direct C equivalent; C passes kinfo_t* + globals]`，设计里只有「发送侧借用视图」的描述、没有同口径的 `[ARCH]` 标注，设计与代码的标注不一致。 — 在 Ch1 第 3 条给 `BootReport` 补一行同口径的 `[ARCH: ...]`，与 `os/libs/minix-boot/src/boot_storage.rs` 的标签一致。 — 依据: §Ch1. 核心抽象, §Ch3. 决策清单
- [P2] §Ch2. 四条不变量 — D-I2 记录了 Rust 与 C `add_memmap` 的取整基准差异（非页对齐的边界上可能差一页），这是可观察行为差异，却没有三档分类（保留/重设计/`[ARCH]`）与理由，代码 `push_span` 也只有普通注释。 — 把该差异升级为 `[ARCH: ...]` 并补一句理由（或在 D-I2 改为明确照 C 的 roundup 起点 + rounddown 长度实现以保持外部行为），代码注释用同一口径。 — 依据: §Ch2. 四条不变量, fact:fact#F5

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, fact:fact#F5, body-ch12:§1.1, body-ch12:§2.2
- §Ch1. 核心抽象 OPEN — 依据: §01-design.v4, fact:fact#F1, fact:fact#F5
- §Ch2. 四条不变量 OPEN — 依据: §01-design.v4, fact:fact#F2, fact:fact#F5, body-ch12:§2.0, body-ch12:§2.1
- §Ch3. 决策清单 OK — 依据: fact:fact#F3, fact:fact#F4, fact:fact#F5, body-ch12:§1.3
- §Ch4. 衔接声明 OK — 依据: fact:pre, fact:fact#F1, fact:fact#F3, body-ch12:§1.0, body-ch12:§2.0
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS，按 U-Boot 交接序列交付"

## Probes
- 删法: §Ch2 D-I4 / os/libs/minix-boot/src/kernel_info.rs:ValidationLevel::Standard — 试删它把三态并成 strict 布尔，但 Standard 是宿主测试唯一「要求 boot modules、不要求来源记录」的组合：并成 Strict 要额外造来源记录，并成 BeforeTables 会丢模块必填断言，语义覆盖减少，判不可删。
- 结构判定: §Ch1–§Ch3 列出的抽象（BootStorage、BootReport、KernelInfo、BootHandoffV1、RamAuthority、SourceRecord）逐个核对都有两个以上真实使用点或封住可命名的非法态，没有可整块删除的间接层。

SUBAGENT WORK END
