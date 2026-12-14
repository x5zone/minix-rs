<!-- wf5 {"body_sha": "a4ef50479eded22e0ca7d01a22b541455fe2cf2ccde504a5edbde6e1fdf11c5b", "commit": "bb5e5877acafbd5a9816acd842d830c4a234a642", "dispatch": "ses_wf501bootcode111designfc0fc76d3382", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r111-1ab0f051/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r111-1ab0f051/inputs/body-ch12-7e755af2.md": 1.0}, "role": "design-subtraction", "round": "r111", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "7e755af20201ea88a5a4767162d4cd684c2d0cb767dc2847815022d63854e154", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 fact:pre、fact:fact#F1、fact:fact#F2、fact:fact#F5、body-ch12:§1
- §Ch1. 核心抽象 OK — 对照 §01-design.v4、fact:fact#F1、fact:fact#F4、body-ch12:§1.1、body-ch12:§1.3
- §Ch2. 四条不变量 OK — 对照 §01-design.v4、fact:fact#F2、body-ch12:§1.2、body-ch12:§2.0、body-ch12:§2.1
- §Ch3. 决策清单 OK — 对照 §01-design.v4、fact:fact#F3、fact:fact#F5、body-ch12:§2.2
- §Ch4. 衔接声明 OK — 对照 §01-design.v4、fact:pre、fact:fact#F3、fact:fact#F5、body-ch12:§2.1

## Probes
- CE-01: PASS — evidence: 表：failures=[]、freeze_failures=[]；代码集 9 个 os/**/*.rs 文件（机械层由引擎开轮前执行，本轮未复跑）。
- 删法: §Ch3 / os/libs/minix-boot/src/memmap_source.rs:SourceRecord.id — 该字段与 local_source 恒等、语义身份只用 (input_object, local_source)；删掉结构字段后 wire 的 72 B id 槽仍由 encode 写 local_source、decode 继续校验 id==local，语义覆盖不减；全仓 76 行 SourceRecord 字面量/定义命中（含测试夹具），不属于当轮顺手的记录级改动，故只记探针不报 finding。
- 同族核对: BootStorage::boot_modules 有 uefi_helpers.rs 的外部调用；envelope_offsets 的 18 个常量都至少有一个 handoff_v1_write/read 或 boot-shim 使用点；KernelInfo 是 kernel 全局的接收形态；MapCounts 让两张表一次提交；这一族没有可整块删除的层。
- 减法棘轮: 本轮输入没有 SUBTRACTION-TABLE（它是 design-review 报告的产物），无法逐行对账；已按代码集独立核对 trait/newtype/间接层，未发现没有去留理由的占位项。
- 结构判定: 五个位置的契约都能在代码里找到对应实现（BootHandoffV1、BootStorage、BootReport、KernelInfo），D-I1 到 D-I4 逐条成立，未发现为对称而存在的抽象。

SUBAGENT WORK END
