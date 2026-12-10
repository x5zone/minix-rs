<!-- wf5 {"body_sha": "3d5dc99a1b4ddfbb5a182ba3e2a3b3be54f66e2251ffc236aac23b1466bf6b44", "commit": "0d6835b2f486ccb24c95c0da88a716d703c138eb", "dispatch": "ses_wf501bootcode54designd0947ac20bb4", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r54-d1e7b1ae/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r54-d1e7b1ae/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r54", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch3. 决策清单
- §Ch1. 核心抽象 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:fact#F1, §Ch3. 决策清单
- §Ch2. 四条不变量 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:fact#F5, §Ch3. 决策清单
- §Ch4. 衔接声明 OK — §Ch1. 核心抽象, §Ch3. 决策清单, body-ch12:§1
- §Ch3. 决策清单 RESOLVED — F-018e820f2c56 — "[ARCH: GET_KINFO 载荷收窄为五个有 Rust 读者字段（user_sp、nr_procs、nr_tasks、release、version）+ 4 B _padding 对齐填充，共 32 B；其余字段由 GET_IMAGE/GET_MONPARAMS/GET_KMESSAGES 等分开提供]"
- §Ch3. 决策清单 RESOLVED — F-24bcf0ad3ff6 — "[ARCH: C 无跨镜像 wire；接收侧在 `.bss` 重建]"

## Probes
- CE-01: PASS — evidence: 表：failures: []（代码集 9 个 os/**/*.rs 文件；warnings CE-02, CE-05, CE-06, CE-08）
- 删法: §Ch3. 决策清单 P-7 — 已按本轮修复删去 `vir_kern_start`/`freepde_start` 两个无 Rust 读者字段：`KinfoStruct` 收至 32 B（`test_kinfo_layout_frozen` 钉住偏移），`kinfo_payload` 与 `test_kinfo_payload_field_mapping` 只保留五个字段；`GET_IMAGE`/`GET_MONPARAMS`/`GET_KMESSAGES` 已分别提供其余语义，删除未减语义覆盖。
- 回读: 两条旧 finding 的修复均落在 §Ch3 当前文本且代码侧同口径：P-7 对应 `os/libs/minix-types/src/types/kinfo.rs` 的 32 B `KinfoStruct` 与 `os/kernel/src/misc.rs` 的 `kinfo_payload`；P-1 的 `[ARCH: C 无跨镜像 wire；接收侧在 `.bss` 重建]` 在 `os/libs/minix-boot/src/handoff_v1.rs` 模块头逐字重现。
- 结构判定: P-6-A `FileBytes`（作者裁决）、P-6-B `AddressDomain::Virtual`（作者豁免）、P-2 闭合 `RamAuthority` 均已裁决，按提示不复报；P-6 的 `FileLoader` 有多个行为不同实现（`UefiFileLoader`/`UbootFileLoader`/测试替身）与真实调用点，不判内联。
- 范围疑问: 范围裁决列出的 6 个符号在当前代码集中均不存在，按提示「按全量审」处理；设计对象内无 `## SUBTRACTION-TABLE`（该表属 design-review/CE-06 产物），本轮按 P-1..P-8 决策表对账新增抽象，无占位行，未另立 finding。

SUBAGENT WORK END
