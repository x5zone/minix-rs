<!-- wf5 {"body_sha": "f3570b5f199a2565d5682f1faed5e5b450ae36b76d88ddbc331249059acc5b81", "commit": "6e473c0b66728957a2594e7fe2288cd63f941948", "dispatch": "ses_wf501bootcode16designdeba9fb00c99", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r16-a316c589/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r16-a316c589/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r16", "rules": "e290b256b35f9b3c", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量, fact:fact#F5, body-ch12:§1.3
- §Ch2. 四条不变量 OK — §Ch1. 核心抽象, §Ch3. 决策清单, fact:fact#F5, body-ch12:§1.2
- §Ch4. 衔接声明 OK — §Ch1. 核心抽象, §Ch3. 决策清单, fact:pre, body-ch12:§2.0
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS"
- §Ch3. 决策清单 RESOLVED — F-388c278dc8c1 — "取件面按启动路径分叉"

## Probes
- 删法: 逐块核对 §Ch1–§Ch4 与代码集，未找到可整块删除且语义覆盖不减的 trait/newtype/间接层：KernelInfoView 有两个真实实现、ValidationLevel 封住三态、BootReport/KernelInfo 按生命周期分工，均有调用点；唯一疑似可删的 UEFI source-record 旁路（D-I3）受 BootStorage 的 16 KiB 栈上限约束（bootface_common.rs 的 const assert），把 DTB_SOURCE_CAP 从 40 扩到 296 会多出 18 KiB，删除旁路反而破坏直核栈预算，故保留。
- CE-01: PASS — evidence: 表：failures 为空、freeze_failures 为空，CE-01 不在 warnings 内
- 回读: 对照 main.c:kmain 的两次 memcpy、image[] 覆盖与 cstart 边界，以及 pre_init.c 的 get_parameters/pg_* 分工，确认 §Ch4 的 01/02 分界与 D-I4 无漂移。
- 结构判定: 设计把「内存表 / 内核位置 / 交接结构 + 01-02 衔接」压到一条主轴，P-1..P-8 每条都能落到代码符号；没有为将来预留的注册表、回收接口或生命周期体系。

SUBAGENT WORK END
