<!-- wf5 {"body_sha": "6b28f524d1d87713d4f24a6090f6a9d70595a8a318001f934b4e0dbdd269a94b", "commit": "ce08681fca522656ebaf83bc27f1d92053b635c9", "dispatch": "ses_wf501bootcode13design2cb3ada63ad3", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r13-1123fb29/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r13-1123fb29/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r13", "rules": "e290b256b35f9b3c", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）
删法: §Ch3. 决策清单 P-2 与 §Ch2 D-I2 的 `RamAuthority` 可整块删除：它只是 `InputObjectId` 的薄 newtype，两个变体都是合法 RAM 权威；删后 `KernelInfo.authority`、`arch_boot`/`arch_boot_finish`、`validate_requiring_sources`、`authority_has_source_record` 与 wire 的 `ram_authority` 解码直接使用 `InputObjectId`，权威语义留在字段名与 `audit_source_coverage_for` 的过滤里，覆盖审计结果与 C 行为不变。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — 依据: fact:fact#F1, body-ch12:§1.1, §Ch4. 衔接声明
- §Ch2. 四条不变量 OK — 依据: fact:fact#F2, fact:fact#F5, body-ch12:§1.2
- §Ch3. 决策清单 OPEN — F-cbb008bef456
- §Ch3. 决策清单 OPEN — F-db8ac91a65e2
- §Ch4. 衔接声明 OK — 依据: §Ch2. 四条不变量, fact:fact#F5, body-ch12:§1.0
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS"
- §Ch3. 决策清单 RESOLVED — F-25dec3810111 — "五个有 Rust 读者字段（user_sp/nr_procs/nr_tasks/release/version）+ vir_kern_start（有生产者、仓内无读者）"

## Probes
- CE-01: PASS — evidence: 表：failures 为空（warnings 仅 CE-02/CE-05/CE-06/CE-08）
- 回读: 必读 20 项已全量读完；9 个代码文件里的抽象逐项过了一遍，除 `RamAuthority` 外没有单实现加单导入者的 trait，也没有只起对称作用的 newtype。
- 未结: F-cbb008bef456 与 F-db8ac91a65e2 仍成立——P-2、D-I2 和 `os/libs/minix-boot/src/memmap_source.rs` 仍以 `RamAuthority` 为权威类型，该薄 newtype 不封住任何可命名的非法态。
- 三处一致: P-6、P-7、P-8 的 `[ARCH]` 在文档 §3.6/§3.6/§3.2.2、设计 decision 表与对应代码注释三处都能对上，口径一致。

SUBAGENT WORK END
