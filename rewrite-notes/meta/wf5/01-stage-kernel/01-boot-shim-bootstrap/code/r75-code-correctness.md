<!-- wf5 {"body_sha": "0d2b5e4966ed4b88f8d2e620943c488e9e383f336c43c87d8ee6f1e80f5f5824", "commit": "038f28427896e207a40c45b02db2edbea7cbc15e", "dispatch": "ses_wf501bootcode75codec76b3fe199496", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r75-e0010230/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r75-e0010230/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r75", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch2. 四条不变量 — `os/libs/minix-boot/src/handoff_v1.rs:WireSourceRecord::decode` 只校验各字段的零值和 `end_hi`，不校验 `input_object` 与 `origin`/`kind` 的互斥，因此会把 DTB input 配 `UefiDescriptor` origin 这类任何生产端都不可能发出的记录当成合法来源（本 crate 的 `every_source_kind_and_origin_round_trips` 测试正是这样编码后断言 `decode` 返回 `Some`），使 D-I2 所依赖的来源记录在诊断面上可自相矛盾（覆盖审计仍按 `input_object`/`kind` 走，投影本身不受影响） — `decode` 按 `input_object` 限定 `origin_tag`（DTB 只允许 `MemoryNode`/`FirmwarePrefix`/`MrbEntry`/`ReservedMemoryChild`，UEFI 只允许 `UefiDescriptor`），并拒绝非 UEFI 输入的 `UefiExcluded` — 依据: §Ch2. 四条不变量, §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — 对照 §Ch1. 核心抽象, §Ch3. 决策清单
- §Ch2. 四条不变量 OPEN — 依据: §Ch2. 四条不变量, §Ch3. 决策清单
- §Ch3. 决策清单 OK — 对照 §Ch3. 决策清单, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — 对照 §Ch4. 衔接声明, §Ch2. 四条不变量

## Probes
- CE-01: PASS — evidence: 表：代码集 9 个 os/**/*.rs，failures 空，freeze_failures 空，warnings 仅 CE-02/CE-05/CE-06/CE-08
- 反例: §Ch2.四条不变量 × handoff_v1::WireSourceRecord::decode — DTB input + UefiDescriptor origin 的记录 encode→decode 仍为 Some，origin 的「输入对象内位置」与该记录的 input_object 不属于同一个对象。
- 结构判定: Ch1 三件套（BootReport/KernelInfo/BootHandoffV1）、Ch2 D-I1..D-I4、Ch3 P-1..P-8 与 Ch4 分工已逐条对照代码落点；除上面的 provenance 规范门外，其余断言与契约一致。
- 未读懂处: 设计 P-7 把 GET_KINFO 的 user_sp 定为常量，C 的 cstart ac_layout 分支归 03 篇，本单元不据此判 finding。

SUBAGENT WORK END
