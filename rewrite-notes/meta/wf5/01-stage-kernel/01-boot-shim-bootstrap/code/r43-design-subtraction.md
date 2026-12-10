<!-- wf5 {"body_sha": "1c257642a8e43c8da6fb2fca52a5eba9eae0b8ba45da4dd463ef47e087208029", "commit": "0ac5266fd8effa706a19aa172a3c99e012e52d35", "dispatch": "ses_wf501bootcode43design080ef27ac1d2", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r43-03b8a897/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r43-03b8a897/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r43", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch1. 核心抽象 — 现有形态：`KernelInfo` 同时实现 `Deref` 与 `DerefMut`，但 `DerefMut` 没有任何生产调用点（生产代码全部显式写 `k.report.*`，os/kernel/src/lib.rs:1722-1727），唯一使用者是测试里的字段赋值（os/libs/minix-boot/src/kernel_info.rs 测试段与 os/kernel/src/lib.rs:6059-6135），设计 Ch1 也只声明了 `Deref` → 具体替代：删掉 `DerefMut`，测试改写为 `info.report.<字段> = …`；同一字段、同一赋值，语义覆盖不减，且 `authority` 与 `report` 这对在校验时绑定的值不再能被分开改写。 — 最小修法：删除 `impl core::ops::DerefMut for KernelInfo`（os/libs/minix-boot/src/kernel_info.rs:170-174），测试改用 `info.report.<字段>`。 — 依据: §Ch1. 核心抽象, §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch4. 衔接声明
- §Ch1. 核心抽象 OPEN — 依据: §Ch1. 核心抽象, §Ch3. 决策清单
- §Ch2. 四条不变量 OK — §01-design.v4, fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 RESOLVED — F-2534eb3df750 — "`load_segments_into_buffer` 只在测试里编译，生产用 `load_segments_into_phys_memory`"
- §Ch4. 衔接声明 OK — §01-design.v4, fact:fact#F3

## Probes
- CE-01: PASS — evidence: 表："failures": []，warnings 仅 CE-02/CE-05/CE-06/CE-08，freeze_failures: []
- 删法: §Ch1. 核心抽象 + os/libs/minix-boot/src/kernel_info.rs:KernelInfo::deref_mut → 删除该 impl 后测试直接写 info.report.<字段>，生产无调用点，语义覆盖不减；FileBytes、RamAuthority、AddressDomain::Virtual 三项已由作者豁免，不重复提。
- 修复复核: F-2534eb3df750 的两个 Deref impl 已不在 os/boot-shim/src/loader.rs；调用点为 image.layout()（loader.rs:548-553），测试用 layout.kern_*。
- 教学概念账: Ch1/Ch3 的新概念（KernelInfo、BootReport、BootHandoffV1、RamAuthority、BootStorage、SourceRecord、FileBytes、FileLoader、KinfoStruct、MapCounts）各有唯一职责，未发现可用既有概念表达却新造的词。
- 减法棘轮: 本轮派发未附 ## SUBTRACTION-TABLE，无法做行数对账；按设计 P-1..P-8 逐项核对落点，均有真实实现与调用点，未见占位项。
- 结构判定: Ch1 的 KernelInfo/BootReport/BootHandoffV1 三件分别对应接收者内进程值、发送者借用视图与跨镜像 wire，生命周期与所有者不同，未找到可整块合并而语义覆盖不减的组合。
- 文档归属: os/libs/minix-boot/src/kernel_info.rs 中九个交接字段的文档挂在 `report` 字段上，而字段实际在 `BootReport`；建议迁回 boot_storage.rs 的字段声明，避免两处文档漂移。
- 可删句: os/kernel/src/misc.rs 的 kernel_virt_base_from 只有 getinfo_kinfo 一个调用点，可内联为 kernel_info().map(|ki| ki.kern_virt_base.0)；端到端测试已覆盖字段选择，删掉语义覆盖不减。

SUBAGENT WORK END
