<!-- wf5 {"body_sha": "cf7d538459d7007b9b438b3021413bdf7ac3f98dfe1be799df53f4d2c0ffa720", "commit": "ce63ddf7b86aae3ecc7788095f4806caee160f2d", "dispatch": "ses_wf501bootcode20design92432ff120a8", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r20-eb64b4ba/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r20-eb64b4ba/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r20", "rules": "923163dadd81fa89", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, fact:fact#F1, fact:fact#F5
- §Ch1. 核心抽象 RESOLVED — F-41a5c701ca2a — "发送侧此刻**尚未宣称** RAM 权威（`report()` 只收三个标量）"
- §Ch2. 四条不变量 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:fact#F5, body-ch12:§1.1
- §Ch4. 衔接声明 OK — 依据: §Ch1. 核心抽象, fact:pre, body-ch12:§2.2
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS，按 U-Boot 交接序列交付"

## Probes
- CE-01: PASS — evidence: 表：代码集 9 个 os/**/*.rs 文件；failures=[]、freeze_failures=[]；warnings=CE-02/CE-05/CE-06/CE-08（REPORT）
- 删法: §Ch1/§Ch3 — 主要删除候选是 BootReport 与 KernelInfoView；§Ch1 新增段给出保留理由（发送侧权威由直核实参或 wire 信封单独声明，删后要在 Serializer 侧重复权威），故本轮不再作为删项。
- 结构判定: 三件交接结构、四条不变量、八条决策与九个代码文件一一对应；§Ch4 的 UEFI 发送面、U-Boot 通路与 pre_init/head.S 边界都有落点。
- 回读: §Ch1 新增段与 §Ch2 D-I2 的权威域说明、§Ch4 的交付时序一致；§Ch4 标题与正文已无旧用词。
- 减法棘轮: 本轮无新增抽象提案，无 SUBTRACTION-TABLE 数据行需要核对。

SUBAGENT WORK END
