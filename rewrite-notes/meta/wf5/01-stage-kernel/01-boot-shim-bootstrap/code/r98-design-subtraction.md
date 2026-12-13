<!-- wf5 {"body_sha": "5885f2ce20506e4d6b270f6762b7ba36a69540e026810ffb67f5526e155a8011", "commit": "737e78ad4fb7ee8a9d0b4651b0cdb919609282d4", "dispatch": "ses_wf501bootcode98design516205659382", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r98-0aa777cf/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r98-0aa777cf/inputs/body-ch12-ffb20015.md": 1.0}, "role": "design-subtraction", "round": "r98", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "ffb2001595ae187ca42afe35be4ef8b3af6038989db57bf5134cdb2295a31f3c", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

- [P3] §Ch2. 四条不变量 — D-I4 只为直核发送面记了一次 `validate_requiring_sources`，而 `run_self_boot` 在填充 `BootStorage` 前先对收集器输出 `owned` 跑了一次 `audit_source_coverage`（`os/kernel-image/src/bootface_common.rs:run_self_boot`），同一组 free/reserved/sources 随后又被末尾的 `report.validate_requiring_sources(RamAuthority::DTB)` 审计一次，后者还做权威过滤、来源分区非空与内核跨度覆盖，前一次没有独立判据 — 删掉 `collect_owned` 之后、`memmap.is_empty()` 检查之前的那次 `audit_source_coverage(...).expect(...)`，只保留末尾 strict gate；失败仍是 fail-closed，差别只有早停位置与一条重复文案；已核四层是（1）`run_self_boot` 早审计、（2）`run_self_boot` 末尾 strict gate、（3）`arch_boot_finish` 接收面、（4）`kmain` 全局副本再校验，其中（3）（4）是 D-I4 明文要求，（1）被（2）覆盖 — 依据: §Ch2. 四条不变量, §Ch4. 衔接声明
- [P3] §Ch3. 决策清单 — P-4 的 `SourceRecord` 同时带 `id` 与 `local_source` 两个「输入对象内序号」字段：`push_source` 把两者都写成记录序号，UEFI 分类器把两者都写成描述符 index，wire 解码对 DTB 还要求两者相等，生产代码里没有只由 `id` 承担、`local_source` 不能替代的语义读者（wire 的 `id` 字由修法保留并按 `local_source` 写出） — 删除 `SourceRecord.id`，身份只用 `(input_object, local_source)`；`SourceOrigin::FirmwarePrefix.memory_id` 改指记忆记录的 `local_source`；`WireSourceRecord::encode` 仍用 `local_source` 填 wire 的 `id` 字，v1 的 72 B 布局不变，decode 不再把 wire 的 `id` 落回结构体；已核层次是 `SourceRecord.id`、`SourceRecord.local_source`、`WireSourceRecord.id`、`WireSourceRecord.local` 与 `SourceOrigin` 的声明坐标，其中声明坐标是另一语义（保留），其余四个是同一序号 — 依据: §Ch3. 决策清单, §Ch1. 核心抽象
- 删法: `run_self_boot` 的早期 `audit_source_coverage` 与 `SourceRecord.id` 是两处可整块删除的层；前者由同一函数的 strict gate 覆盖，后者由 `local_source` 承担，wire 布局不变（见两条 [P3]）

## Verdicts

- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch3. 决策清单, fact:fact#F5
- §Ch1. 核心抽象 OK — 依据: §Ch2. 四条不变量, §Ch3. 决策清单, fact:fact#F1
- §Ch2. 四条不变量 OK — 依据: §Ch1. 核心抽象, §Ch4. 衔接声明, body-ch12:§1.2
- §Ch3. 决策清单 OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, fact:fact#F5
- §Ch4. 衔接声明 OK — 依据: §Ch2. 四条不变量, fact:fact#F3, body-ch12:§1.3

## Probes

- CE-01: PASS — evidence: 表：failures=[]，freeze_failures=[]（机械层无 FAIL；warnings CE-02/05/06/08 归 design-review）
- 结构判定: Ch1 的三件交接物各有唯一职责与落点（接收态、发送借用视图、跨镜像 wire），删任一件都会丢掉一层语义，不合并。
- 未读懂处: 无；D-I2 的两条取整规则在 `push_span` 与 `records_cover_mixed` 里能逐条对上。
- 回读: 复读 Ch1 第 3 段与 P-1/P-5/P-6 后，三型交接与 `BootStorage` 的所有权边界一致，未发现第二份权威。
- 范围疑问: 同一文件的 `DtbMemoryMap`/`DtbMapOwned` 与 `envelope_offsets` 不在 01-code-scope.txt 的符号表内，本篇未对它们写 finding；必读与 CE 机械门仍按整文件核对。
- 教学概念账: 新增概念 FileLoader、FileBytes、RamAuthority、SourceRecord/SourceKind/SourceOrigin/AddressDomain/InputObjectId、BootStorage/BootReport/KernelInfo/BootHandoffV1 均有 P-1..P-6-B 的 decision 记录或作者豁免，未发现无记录的新抽象。
- 减法对账: 新增 trait 1（FileLoader，2 个生产实现 + 2 个测试替身）、newtype 1（RamAuthority，作者豁免）、间接层 0；未发现占位行或漏记。
- 族级终态: 审计族四层已核（早审计、strict gate、arch_boot_finish、kmain），只有早审计一层冗余；转发族已核 `BootReport::validate_before_tables`、`BootReport::validate_requiring_sources`、`KernelInfo::validate_requiring_sources` 都落到单一 `validate_view`。
- 豁免核对: F-cbb008bef456、F-a7e8dcc1f1a1、F-c94f91ec00f1 三条已由作者豁免，P-2/P-6-A/P-6-B 已按裁决落文，本轮未重报。
- 已读范围: 必读 20 项按覆盖率读完（misc.rs 与 memmap_source.rs 分段读全），C 侧只补核 main.c、pre_init.c、pg_utils.c、head.S 的相关段。
- 取证字段: `SourceRecord` 的 `snapshot_id`/`attribute`/`virtual_start`/`raw_type` 没有正常路径读者，但 `memmap_source.rs` 的字段注释把事后取证定为保留理由并给出重开条件（实测 arena 压力 + 逐字段证明），本轮按记录级取舍保留，不写成 finding。

SUBAGENT WORK END
