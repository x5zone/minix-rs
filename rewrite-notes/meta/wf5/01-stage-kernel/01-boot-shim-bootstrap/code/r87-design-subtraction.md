<!-- wf5 {"body_sha": "e03c71b03dd995406868d07903a5363df00dca535c10aecdfc816068eba42f9c", "commit": "c480dd3aaaf5e0a062b882385f7ce648897305bb", "dispatch": "ses_wf501bootcode87design4e2632730566", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r87-a42a82b6/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r87-a42a82b6/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r87", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch1. 核心抽象 — [DtbMemoryMap::collect_owned](os/libs/minix-boot/src/memmap_source.rs) 只是对私有 [collect_arrays](os/libs/minix-boot/src/memmap_source.rs) 的一行转发，全仓唯一调用点就是这层包装，删掉包装后语义覆盖不减。 — 把 collect_arrays 重命名为 pub collect_owned，删除现有的一行包装方法。 — 依据: §Ch1. 核心抽象

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — fact:fact#F1, fact:fact#F5, body-ch12:§1.2, body-ch12:§2.2
- §Ch1. 核心抽象 OK — fact:fact#F1, fact:fact#F5, body-ch12:§1.1
- §Ch2. 四条不变量 OK — fact:fact#F2, body-ch12:§1.2, body-ch12:§2.1
- §Ch3. 决策清单 OK — fact:fact#F3, fact:fact#F4, body-ch12:§1.3
- §Ch4. 衔接声明 OK — fact:pre, fact:fact#F3, body-ch12:§2.0

## Probes
- 删法: §Ch1/§Ch3 核过本单元 9 个代码文件的 trait/newtype/转发层族（FileLoader、FileBytes、KernelImage/ValidatedKernelImage、BootStorage/BootReport、KernelInfo、Wire* 四件、SourceRecord/SourceRange、KinfoStruct、ParamStats、MapCounts、DtbMapOwned）：唯一整块可删的是 memmap_source.rs:DtbMemoryMap 的 collect_owned→collect_arrays 单行转发（见 [P3]）；其余各有单一权威、类型态或冻结 wire 的理由。
- 减法棘轮: dispatch 模板本轮不含 `## SUBTRACTION-TABLE`；按族对账的新增抽象均在 P-1..P-8 或代码模块注释里有独立理由，未发现占位行或漏记的扩展点。
- CE-01: PASS — evidence: 表：failures []；warnings 仅 CE-02/CE-05/CE-06/CE-08，不含 CE-01；代码集 9 个 os/**/*.rs 文件、freeze_failures []。

SUBAGENT WORK END
