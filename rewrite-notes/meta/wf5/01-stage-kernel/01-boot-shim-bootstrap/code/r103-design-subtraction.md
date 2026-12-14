<!-- wf5 {"body_sha": "e0296d3648f8666cdfb15312be85299da5d7c97f4c1f57af47310e1729faf4d4", "commit": "a9398bd229dd1cc68b2b1629a257f225eaf36a67", "dispatch": "ses_wf501bootcode103designb00ec0118485", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r103-44535773/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r103-44535773/inputs/body-ch12-7e755af2.md": 1.0}, "role": "design-subtraction", "round": "r103", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "7e755af20201ea88a5a4767162d4cd684c2d0cb767dc2847815022d63854e154", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）
删法: §Ch3 决策清单 / os/libs/minix-boot 全族逐项核过：P-1..P-9 的落点都在码（FileLoader 两实现四调用点、BootStorage 五族 fill、BootReport 九字段、BootHandoffV1 分区、SourceRecord 72 B），没有可整块删除而语义覆盖不减的抽象；最接近的两个替代也不采纳——把 KernelInfo 并入 BootReport 会让发送边界重复携带 RAM 权威，把 misc.rs:kinfo_payload 内联进 getinfo_kinfo 会失去字段映射的直接测试点；三处 newtype/枚举候选（RamAuthority、FileBytes、AddressDomain::Virtual）已由作者豁免。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — body-ch12:§1.1, body-ch12:§1.2, fact:fact#F1
- §Ch2. 四条不变量 OK — body-ch12:§1.2, body-ch12:§2.0, body-ch12:§2.1, fact:fact#F2
- §Ch3. 决策清单 OK — fact:fact#F3, fact:fact#F4, fact:fact#F5, §01-design.v4
- §Ch4. 衔接声明 OK — body-ch12:§1.3, fact:fact#F3

## Probes
- CE-01: PASS — evidence: 表：{"failures": [], "freeze_failures": []}（代码集：9 个 os/**/*.rs 文件；CE-02/05/06/08 仅为机械层 warning）
- 减法棘轮: design.v4 不含 SUBTRACTION-TABLE（该表属 design-review 报告）；按认领符号独立计数为 17 个新增抽象（FileLoader + FileBytes/ParamStats/BootStorage/BootReport/BootHandoffV1/WireSourceRecord/KernelInfo/MemoryRegion/SourceRecord/SourceRange/SourceKind/SourceOrigin/AddressDomain/InputObjectId/RamAuthority/KinfoStruct），每项都有实现/调用点或 wire 协议理由，无占位项。
- 可删句: loader.rs 的 ZERO_MODULE 与 boot_storage.rs 的 ZERO_MODULE 是两个 crate 里同形的数组占位常量；合成一个公共常量要新增跨 crate 导出，省下的两行不抵新增的公共面，故保留。
- 回读: pre_init.c:get_parameters 的 bootstrap_len「先扣减后 rounddown」与 body-ch12:§2.2 逐行一致；design §Ch1 的 4 GiB 截断说法与 i386/earm pg_utils.c:add_memmap 的 LIMIT 0xFFFFF000 一致。

SUBAGENT WORK END
