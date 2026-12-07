<!-- wf5 {"body_sha": "ab0627e6ee7e7e44c92a2ba53a814621d6516b5efe9ed3d966ebd144bb187208", "commit": "a6fc19a0317a5d82f1e4b733a400771e252574d3", "dispatch": "ses_wf501bootcode12codec9aef1658cfa9", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r12-854039fa/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r12-854039fa/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r12", "rules": "e290b256b35f9b3c", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch3. 决策清单 — 落点注释仍保留与 P-7/当前实现不符的旧陈述：`os/libs/minix-types/src/types/kinfo.rs` 模块头称 GET_KINFO 有 `six reader fields`，而 P-7 的契约是五个有 Rust 读者的字段加 `vir_kern_start`（有生产者、仓内无读者）；`os/kernel/src/misc.rs` 仍称 TRACE 第 5 步 `partially implemented`、SPROF 的 timer/data_copy 主体 `deferred`、`KernelInfo.param_buf` 为空直到 UEFI load options 接线，而这三处均已在代码中实现。 — 最小修法：把 `six reader fields` 改成五个读者字段并注明 `vir_kern_start` 仅生产者；把 misc.rs 的三处旧状态句（含测试里的同类句）改为当前行为的描述或删除，行为不变。 — 依据: §Ch3. 决策清单
- [P3] §Ch3. 决策清单 — 同一批落点注释还有形式残留：`os/libs/minix-boot/src/handoff_v1.rs` 模块头在 `...01-code-design.md` 后缺句号，`os/libs/minix-boot/src/kernel_info.rs` 的 ValidationLevel 文档留下悬空句 `a fourth, invalid combination.`，`os/libs/minix-boot/src/memmap_source.rs` 的 DtbMapOwned 文档有两段重复导语、clip_reserved 说明在 `not by fw_end` 前缺左括号。 — 最小修法：补句号、删悬空句与重复导语、补左括号。 — 依据: §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照: fact:fact#F1, fact:fact#F5, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — 对照: fact:fact#F1, fact:fact#F5, body-ch12:§1.1, body-ch12:§1.3
- §Ch2. 四条不变量 OK — 对照: fact:fact#F2, body-ch12:§1.2, body-ch12:§2.0
- §Ch4. 衔接声明 OK — 对照: fact:fact#F3, fact:fact#F4, fact:fact#非主线
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单
- §Ch3. 决策清单 RESOLVED — F-c13a3448ecfb — "英文、无台账编号/修复史、不写死 C 源行号，行号由工具派生"
- §Ch3. 决策清单 RESOLVED — F-d3cd52ee393a — "落点代码的注释遵守 `prompt/review-rules/code-review.md` 的注释纪律：英文"

## Probes
- CE-01: PASS — evidence: 表：failures 为空，CE-01 不在 warnings（warnings: CE-02/CE-05/CE-06/CE-08）
- 反例: §Ch2 D-I4 / os/kernel/src/lib.rs:756 — 若先 `resume_boot_pt_alloc` 再审计，D-I4 的「消费前」就不成立；实际顺序是 validate_requiring_sources→check_boot_postconditions→resume_boot_pt_alloc，反例不成立。
- 核对范围: 9 个 os/**/*.rs 必读文件逐行全读（13,398 行），minix3 main.c 与 i386 pre_init.c 全读；D-I4 五个调用点、wire 布局常量、CE 机械表逐项核对。
- 结构判定: Ch1/Ch2/Ch4 与 C fact、代码锚点一致；Ch3 的旧计数与旧状态注释未清（见 P2/P3）。
- 回读: §Ch3 P-7 改为五个读者字段后，kinfo.rs 的 `six reader fields` 未同步；misc.rs 三处状态句与实现相反；其余落点注释为英文、无台账编号、无修复史。

SUBAGENT WORK END
