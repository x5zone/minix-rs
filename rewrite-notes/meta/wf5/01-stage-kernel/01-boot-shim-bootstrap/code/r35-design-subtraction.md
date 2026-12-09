<!-- wf5 {"body_sha": "a1a354e76e9e19394f5728e7f47ed5a2e7703f74fd2eaab48ed7d147df152864", "commit": "2f8c3d27a03830e80fe34936e0fab4e10a10d188", "dispatch": "ses_wf501bootcode35design3b11462da9e9", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r35-eebf0f2f/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r35-eebf0f2f/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r35", "rules": "b384e408983c9ffe", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）
删法: §Ch3 决策清单 + os/libs/minix-boot/src/boot_storage.rs:BootStorage/BootReport、os/libs/minix-boot/src/kernel_info.rs:KernelInfo、os/libs/minix-boot/src/handoff_v1.rs:BootHandoffV1、os/boot-shim/src/loader.rs:FileBytes、os/libs/minix-boot/src/memmap_source.rs:RamAuthority/AddressDomain 逐项验过：进程内值、借用视图、跨镜像 wire 三种形态各有不可替代的机器状态，后三者已有作者豁免；删任一项语义覆盖都会减少，本轮无新删法提案。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 fact:pre、fact:fact#F1、fact:fact#F3、fact:fact#F5、body-ch12:§1.0、body-ch12:§2.0
- §Ch1. 核心抽象 OK — 对照 fact:fact#F1、fact:fact#F5、body-ch12:§1.1、body-ch12:§1.3
- §Ch2. 四条不变量 OK — 对照 fact:fact#F2、body-ch12:§1.2、body-ch12:§2.0、body-ch12:§2.1
- §Ch3. 决策清单 OK — 对照 fact:fact#F4、fact:fact#F5、body-ch12:§1.1、body-ch12:§2.2
- §Ch4. 衔接声明 OK — 对照 fact:pre、fact:fact#F3、body-ch12:§1.0

## Probes
- CE-01: PASS — evidence: 表：failures 为空、freeze_failures 为空；代码集 9 个 os/**/*.rs 文件（warnings 只有 CE-02/CE-05/CE-06/CE-08 这些 AI/报告判据，无 FAIL）
- 结构判定: 五个位置全给 OK；无 P0/P1/P2/P3；设计 Ch1–Ch4 的代码锚点逐条对上（KernelInfo/BootReport/BootHandoffV1、D-I1–D-I4、P-1–P-8），含 arch_boot_finish 的先校验后建表、跨镜像面 validate 先于 resume_boot_pt_alloc、kmain 入口复检。
- 减法对账: 设计文档没有 v3 时代的 `## SUBTRACTION-TABLE`；按 Ch3 的 P-1..P-8 逐项对账：除已豁免的 P-2/P-6-A/P-6-B 外，删任一项都会丢语义或让不变量退化为口头约定，无新提案。
- 范围疑问: 01-code-scope.txt 仍列旧符号 ValidationLevel 与 getinfo_kinfo_payload（现行名为 validate_view 与 kinfo_payload）；派发提示已裁定这两个文件按全量审，不影响本轮结论。

SUBAGENT WORK END
