<!-- wf5 {"body_sha": "fa3d1d6a59a6ff61154effb0c484f385f735574682e8c7d040b4d8b8f929a05f", "commit": "c9ff935daf7be0bca8e3e48758158b359d8b7c1f", "dispatch": "ses_wf501bootcode19design2ed1f6c0e6d8", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r19-e1703bf9/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r19-e1703bf9/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r19", "rules": "923163dadd81fa89", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch1. 核心抽象 — 交接结构列了三件，但 `BootReport` 的九个字段与 `KernelInfo` 完全相同（只少 `authority`），代码为此在 `kernel_info.rs` 另加九方法 `KernelInfoView` trait 和两份纯字段转发 impl，`write_envelope_report`/`write_envelope` 两个入口也各从一种类型取同一组标量；删 `BootReport` 与 trait 后语义覆盖不减：`KernelInfo<'a>` 的 `'a` 在发送侧是 `BootStorage` 的借用、接收侧是 `'static`，切片来源与校验体不变，`authority` 仍在构造时绑定（发送侧在 `BootStorage::report` 绑定），概念账少一个类型和一个 trait。 — 最小修法：把 `KernelInfo` 参数化为 `KernelInfo<'a>`（字段 `&'a [T]`），`BootStorage::report` 收 `RamAuthority` 并返回 `KernelInfo<'_>`，接收侧用 `KernelInfo<'static>`；删 `BootReport`/`KernelInfoView`，`write_envelope_report` 与 `write_envelope` 合并。 — 依据: §Ch1. 核心抽象, §Ch3. 决策清单
- [P3] §Ch2. 四条不变量 — D-I2 的括注写「只从信封 `ram_authority` 的 0/1 取」，但两条直核面（`run_self_boot` 的 riscv64/aarch64 面）没有信封，直接把 `RamAuthority::DTB` 传给 `arch_boot`；「只从信封」只对跨镜像面成立。 — 最小修法：把括注限定为「跨镜像面只从信封 `ram_authority` 的 0/1 取；直核面由取件面直接绑定」，未知值拒绝仍只属 wire 解码。 — 依据: §Ch1. 核心抽象, §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — fact#F1, body-ch12:§1.0
- §Ch1. 核心抽象 OPEN — 依据: §Ch1. 核心抽象（BootReport/KernelInfo 字段重复，KernelInfoView 为纯字段转发）, §Ch3. 决策清单
- §Ch2. 四条不变量 OK — fact#F2, body-ch12:§2.0, body-ch12:§2.1
- §Ch3. 决策清单 OK — fact#F3, fact#F5, body-ch12:§2.2
- §Ch4. 衔接声明 OK — fact#F4, body-ch12:§1.0, body-ch12:§2.1
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS，按 U-Boot 交接序列交付"

## Probes
- 删法: §Ch1. 核心抽象 + os/libs/minix-boot/src/kernel_info.rs:KernelInfoView — 删 BootReport/KernelInfoView，KernelInfo 参数化为 KernelInfo<'a>，接收侧 'static，校验体与切片所有权不变。
- CE-01: PASS — evidence: 表：failures 为空（warnings: CE-02/CE-05/CE-06/CE-08），代码集 9 个 os/**/*.rs；未重跑工具。
- 回读: 设计 Ch1–Ch4 与 loader/boot_storage/kernel_info/handoff_v1/memmap_source、main.c/pre_init.c 逐条对照。
- 结构判定: 01/02 分界与 body-ch12 §1.0/§2.3 的接收侧边界一致。

SUBAGENT WORK END
