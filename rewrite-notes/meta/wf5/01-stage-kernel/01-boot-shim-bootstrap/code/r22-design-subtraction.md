<!-- wf5 {"body_sha": "7af574f9fbe3b01c98f336049abda1107db258891f6bcb0f6ee3b8cc7cb73ccc", "commit": "eeb39a45a7830485490ce6cd160ed15c52a63de1", "dispatch": "ses_wf501bootcode22design7fdee81d19b2", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r22-2e40526b/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r22-2e40526b/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r22", "rules": "f96673e6b57d2938", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch1. 核心抽象 — `KernelInfoView` 是为共享校验与落盘而加的 9 个 getter 转发层，两个实现读取同形字段，行为不比一个 `BootReport<'_>` 借用视图多 — Ch1 该句改为「两者共用的校验体收 `&BootReport` 借用视图」；给 `KernelInfo` 加 `as_report(&self) -> BootReport<'_>`（逐字段借用），让 `validate_view` 与 `land_and_store` 直接收 `&BootReport`，删掉 trait 及两个 impl（18 个 getter），调用点先取 report 视图；字段、authority 与校验档语义不变 — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, fact:fact#F1, body-ch12:§1.1
- §Ch1. 核心抽象 OPEN — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OK — 依据: fact:fact#F3, fact:fact#F4, fact:fact#F5
- §Ch4. 衔接声明 OK — 依据: fact:pre, body-ch12:§1.2, body-ch12:§2.0
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS"

## Probes
- 删法: §Ch1. 核心抽象 / os/libs/minix-boot/src/kernel_info.rs:KernelInfoView — 删掉这个 9 个 getter 的转发 trait，改由 `KernelInfo::as_report()` 构造 `BootReport<'_>` 借用视图，`validate_view` 与 `land_and_store` 直接收 `&BootReport`，校验与落盘读取的字段、authority 与档位完全不变。
- 结构判定: 三份交接结构按所有权与生命周期分工，无法合并；FileLoader 有三个行为不同的实现，保留；KernelInfoView 有两个实现但读取同形字段，已按转发层写成 P2；MapCounts 用命名字段封住两表计数互换，不是对称性包装。
- 教学概念账: 设计点名的概念（衔接、直核面、取件面、投影、来源记录、RAM 权威）都有定义且与正文 §1.3、§3.5 口径一致；与标准库概念重叠的只有 FileBytes，已在删法探针里评估并保留。
- 减法棘轮: 被审对象是设计契约而非实现报告，没有 SUBTRACTION-TABLE 节；按 Ch1 与 P-1..P-8 点名的抽象逐项核对，均有实现与调用点，无占位行；RamAuthority 的薄度已由作者豁免 F-cbb008bef456，不再重报。
- 回读: 重读 §Ch1 第 10–12 行、§Ch2 四条不变量、§Ch3 P-1..P-8 与 §Ch4 全文，对照 kernel_info.rs、boot_storage.rs、handoff_v1.rs、bootface_common.rs、loader.rs、misc.rs、kinfo.rs 的落点，未发现事实或契约矛盾。
- 未读懂处: 必读文件均从头读完，未发现需要提问的歧义。
- CE-01: PASS — evidence: 表：failures: []，warnings 仅 CE-02/05/06/08（CE-01 无 FAIL；代码集 9 个 os/**/*.rs 文件）

SUBAGENT WORK END
