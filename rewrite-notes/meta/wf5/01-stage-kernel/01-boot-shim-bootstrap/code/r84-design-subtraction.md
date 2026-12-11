<!-- wf5 {"body_sha": "3e4d755843445d63fcbb445a76f61dd50e72c838a9155c042b0461c47a30fad5", "commit": "cff8d6a23fe60e043ea3965104f6399b11a1a3bd", "dispatch": "ses_wf501bootcode84designe1d9e7a9e1da", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r84-c43892fd/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r84-c43892fd/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r84", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F5, body-ch12:§1.2
- §Ch1. 核心抽象 OK — 对照 fact:fact#F1, fact:fact#F3, body-ch12:§1.1, body-ch12:§2.2
- §Ch2. 四条不变量 OK — 对照 fact:fact#F2, fact:fact#F5, body-ch12:§1.2, body-ch12:§2.0
- §Ch3. 决策清单 RESOLVED — F-090e4661529c — "C 在 ac_layout 下由 cstart 改写运行期值的分支未移植"
- §Ch4. 衔接声明 OK — 对照 fact:fact#F1, fact:fact#F3, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：failures 为空、freeze_failures 为空（warnings 仅 CE-02/CE-05/CE-06/CE-08）
- 删法: §Ch3. 决策清单 + os/libs/minix-boot/src/{boot_storage,kernel_info,memmap_source}.rs + os/boot-shim/src/loader.rs：逐层核过 FileLoader（两个生产实现）、BootStorage 六族 fill_*（每族每次启动只提交一次）、MapCounts（两字段具名结构，删掉只剩位置元组）、ValidatedKernelImage（私有字段 typestate）、KernelInfo/BootReport 拆分（发送侧借用视图 vs 接收侧 'static 副本）与 SourceRecord（UEFI 生产者写满字段）；RamAuthority、FileBytes、AddressDomain::Virtual 已由作者豁免（F-cbb008bef456 / F-a7e8dcc1f1a1 / F-c94f91ec00f1），本轮不重复，未找到可整块删除且语义覆盖不减的新候选。
- 教学概念账: Ch1 的三个接收对象（KernelInfo、BootReport、BootHandoffV1）各有独立读者、生命周期与 ABI 边界，D-I1–D-I4 沿用已有不变量编号；未发现可用既有概念表达却新造的词。
- ARCH三处一致: 设计 P-1/P-5/P-6/P-7/P-8 与 D-I2 的 [ARCH] 在代码集内均有英文对应（handoff_v1 模块头、BootStorage/BootReport 的 @c-anchor、bootface_common run_self_boot、KinfoStruct 与 kinfo_payload、boot_params 模块头、memmap_source push_span），口径一致，未发现只在代码里标的偏离。
- 减法棘轮: 本轮输入（prompt、plan.json、设计正文）没有 ## SUBTRACTION-TABLE 段落可对账；以 P-1..P-8 决策行对代码集新增抽象逐项点名，未发现表外新增抽象，若下游需要棘轮行数则应由设计补表（note，非 finding）。

SUBAGENT WORK END
