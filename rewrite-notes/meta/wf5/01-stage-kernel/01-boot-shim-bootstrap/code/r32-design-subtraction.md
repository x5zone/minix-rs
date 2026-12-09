<!-- wf5 {"body_sha": "e8db87cef82e8b4465ec02ac7f28661df88c49ad469b1ee5a92948e5c8a781c7", "commit": "c81ff5097aa70204a0fc0fafd95da4c7a092edcd", "dispatch": "ses_wf501bootcode32design633f6d3e99cb", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r32-c55cd23f/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r32-c55cd23f/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r32", "rules": "f96673e6b57d2938", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §Ch3. 决策清单 — P-6-A 的理由句两处用「腿」指代启动通路（「U-Boot 借用腿」「两条腿的归属合同」），命中术语表的禁用词，应统一为「通路」。 — 最小修法：两处分别改为「U-Boot 借用通路」「两条通路的归属合同」，理由句其余不动。 — 依据: §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: fact:fact#F1, body-ch12:§1.2
- §Ch1. 核心抽象 OK — 依据: fact:fact#F1, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OPEN — F-a7e8dcc1f1a1
- §Ch3. 决策清单 OPEN — F-c94f91ec00f1
- §Ch4. 衔接声明 OK — 依据: fact:fact#F4, body-ch12:§1.0
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS，按 U-Boot 交接序列交付"

## Probes
- 删法: rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md §Ch3 P-1..P-8 逐项核过：可整块删的只有 FileBytes 与 AddressDomain::Virtual（均已挂未结 finding），其余抽象都有至少两个真实实现或有生产调用点，删掉会缩小语义覆盖。
- CE-01: PASS — evidence: 表：failures=[]、freeze_failures=[]（代码集 9 个 os/**/*.rs 文件；warnings 仅 CE-02/CE-05/CE-06/CE-08）

SUBAGENT WORK END
