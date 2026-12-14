<!-- wf5 {"body_sha": "d5bd632498d3c2293c76559df9993a39731da9d27ab4d574b3f015b3e4251927", "commit": "1f5520d7e12fd4ea7d40d239b590b0f626857e4c", "dispatch": "ses_wf501bootcode108designc97b6265680c", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r108-1650184f/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r108-1650184f/inputs/body-ch12-7e755af2.md": 1.0}, "role": "design-subtraction", "round": "r108", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "7e755af20201ea88a5a4767162d4cd684c2d0cb767dc2847815022d63854e154", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

- [P3] §Ch3. 决策清单 — 第 35 行的 `CE-09` 没有定义，现行 code-excellence 只有 CE-01..CE-08，读者无法解析这个编号。 — 最小修法：删掉 `CE-09：` 前缀（后面的要求原样保留），或改为 `CE-08：`。 — 依据: §Ch3. 决策清单
- [P3] §Ch3. 决策清单 — 「`SourceRecord.id` 保留为 72 B wire 布局别名（与 `local_source` 同值）」只在 DTB 记录的 `decode` 里被校验（`local != id` 即拒绝）；UEFI 记录只校验 `local == a`，`id` 可为任意值（handoff_v1 的 UEFI 规范化测试就构造了 `id=1, local=3` 并被接受），因此「同值」不是接收侧可依赖的事实。 — 最小修法（二选一）：UEFI 规范化分支补 `self.id == self.local`（与 DTB 对称），或从语义 `SourceRecord` 删掉 `id`、encode 时写 `record.local_source`（wire 72 B 不变）。 — 依据: §Ch1. 核心抽象

删法: §Ch1 第 3 条 / os/libs/minix-boot/src/kernel_info.rs:KernelInfo — 本族三层（KernelInfo 类型、`report` 嵌套、KernelInfo 与 BootReport 共三条单行转发到 `validate_view`）已逐层核到终态：合并成单个带 authority 字段的 BootReport 可删类型与全部转发，但接收侧「authority 必有」的类型状态区分是真实收益（发送侧借用视图没有 authority），故不判删。

## Verdicts

- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — §01-design.v4, §Ch2. 四条不变量, fact:fact#F1, fact:fact#F5
- §Ch2. 四条不变量 OK — §Ch1. 核心抽象, §Ch4. 衔接声明, body-ch12:§1.2, fact:fact#F2
- §Ch3. 决策清单 OK — §Ch1. 核心抽象, body-ch12:§1.3, fact:fact#F3, fact:fact#F4
- §Ch4. 衔接声明 OK — §01-design.v4, §Ch2. 四条不变量, body-ch12:§1.3, fact:fact#F3

## Probes

- 未读懂处: 无；os/kernel/src/misc.rs 与 os/libs/minix-boot/src/memmap_source.rs 本轮已全文读到尾，设计引用的 in-scope 符号均核对到。
- 覆盖: 两个大文件全文读完后未见与设计矛盾之处（misc 只认领 getinfo_kinfo/kinfo_payload，memmap 只认领 Source* 与两条 audit）。
- 可删句: 无；文档头的「载荷边界补充」与 P-9 的理由各说一次零字节模块 fail-fast，属摘要重复，不单独判删。
- 回读: D-I4 的四条校验时序已回读 os/kernel/src/lib.rs（arch_boot_finish 227–239 行、跨镜像面 749–751 行、kmain 1862–1864 行），与设计一致。
- 结构判定: 五个位置全部可判，无 OPEN；§Ch3 的两条 P3 不改变该位置 OK。
- 减法棘轮: 设计文档没有 SUBTRACTION-TABLE 段；按代码集人工对账 19 项新增抽象（FileBytes、FileLoader、ValidatedKernelImage、SegmentSpans、MapCounts、BootStorage、BootReport、KernelInfo、RamAuthority、SourceKind、SourceOrigin、SourceRange、SourceRecord、AddressDomain、InputObjectId、BootHandoffV1、WireSourceRecord、DtbMapOwned、ParamStats），均有实现、调用点或作者裁决理由，无占位行。
- 三档口径: 设计里的 10 处 [ARCH] 标签逐条能在代码集找到对应标签（loader、boot_storage、BootStorage、handoff_v1、kinfo、misc、boot_params、memmap_source、bootface_common），未发现只在代码里标而设计缺记的偏离。

SUBAGENT WORK END
