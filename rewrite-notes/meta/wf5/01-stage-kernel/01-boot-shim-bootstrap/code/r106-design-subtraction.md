<!-- wf5 {"body_sha": "bb4e1acfa2536aff651f0b7097b9bb4d5c448f5fd4656727976fa783d57ec0f7", "commit": "49fd5a1296cc192024b9801369654c5b8f2f9b9b", "dispatch": "ses_wf501bootcode106design4433704a96ec", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r106-0a9dd19e/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r106-0a9dd19e/inputs/body-ch12-7e755af2.md": 1.0}, "role": "design-subtraction", "round": "r106", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "7e755af20201ea88a5a4767162d4cd684c2d0cb767dc2847815022d63854e154", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch3. 决策清单 — 现有形态：`SourceRecord.id` 在所有真实生产点都与 `local_source` 相等（`push_source` 两者同写 `n`，UEFI 分类器两者同写 `index`），且没有语义读者（`WireSourceRecord::decode` 只用 wire 的 `id` 做 `id == local` 规范性校验并原样回填）；替代：删掉 `SourceRecord.id`，`encode` 写 `id: record.local_source`，decode 保留该规范性校验，72 B wire 布局与分区偏移不变，语义覆盖不减（设计 P-4 自己说语义身份只用 `(input_object, local_source)`） — 最小修法：删字段并同步 `push_source`、`ebs_map.rs` 两个写点、`write_wire_source_at` 的 id 字节拷贝与相关测试夹具 — 依据: §Ch3. 决策清单, §Ch2. 四条不变量

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — fact:fact#F1, body-ch12:§1.1, body-ch12:§2.0, §Ch3. 决策清单
- §Ch2. 四条不变量 OK — fact:fact#F2, body-ch12:§1.2, body-ch12:§2.1
- §Ch3. 决策清单 OK — fact:fact#F5, body-ch12:§2.2, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — fact:fact#F3, body-ch12:§2.1, body-ch12:§2.3, §Ch3. 决策清单

## Probes
- CE-01: PASS — evidence: 表：failures 为空；warnings 仅 CE-02/CE-05/CE-06/CE-08，不含 CE-01
- CE-06: 本角色独立判定 PASS — 无单实现单导入的 trait（`FileLoader` 有 UEFI/U-Boot 两个生产实现加两个测试替身），三处 `[ARCH]` 在设计与代码间一一对应
- 删法: §Ch3 P-4 `SourceRecord.id` → 删掉语义字段，wire 的 2 字节由 `local_source` 派生，身份仍由 `(input_object, local_source)` 承担
- 结构判定: `BootStorage`（所有者）/`BootReport`（借用视图）/`KernelInfo`（接收侧加权威）三型各有独立读者，不是同一抽象的重复；代码集无 `Deref`/`DerefMut` 家族
- 可删句: `audit_source_coverage` 是 `audit_source_coverage_for(..., None)` 的单行转发（2 个生产调用点）；因它命名「单输入来源」语义而保留，不判 finding
- 回读: `records_cover` 与 `records_cover_mixed` 共享同一贪心覆盖循环；取整规则不同（raw 与 mixed），合并需加 span 闭包，收益约 20 行，保留两个具名函数
- 可删句: `BootHandoffV1.size`/`arena_len` 在 `check_header` 有校验读者，不是纯重述，保留
- 减法棘轮: 本设计文档无 v3 式 `## SUBTRACTION-TABLE`；按 CE-06 逐项对账，代码集新增抽象均落在 P-1..P-9 或 Ch1 §3 的裁决下，未见占位行或漏记
- 范围疑问: `Serializer::new`（handoff_v1_write.rs）以 `InputObjectId::tag()` 写 `BootHandoffV1.ram_authority`；设计 P-2 说 provenance 不能冒充权威，建议写侧改收 `RamAuthority`。该符号不在本篇判定范围，交后续篇目
- 教学概念账: 交接结构三件（`KernelInfo`/`BootReport`/`BootHandoffV1`）加来源层（`SourceRecord`/`SourceRange`/`SourceKind`/`SourceOrigin`/`AddressDomain`/`InputObjectId`/`RamAuthority`）已由 Ch1 §3 与 P-1..P-4 逐项说明；已豁免的三项不重复计入
- 未读懂处: 无（必读清单全部读完，含 9 个代码文件）

SUBAGENT WORK END
