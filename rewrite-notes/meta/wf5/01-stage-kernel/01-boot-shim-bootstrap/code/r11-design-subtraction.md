<!-- wf5 {"body_sha": "d230a4ff78933e1054bd77f31032f72a630323660dc708e0e5b122cb065e684b", "commit": "192cfc4d385f23ab5644a1481cddd2dd43a90749", "dispatch": "ses_wf501bootcode11design6703c435e7c9", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kerninfo.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r11-8355c435/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r11-8355c435/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r11", "rules": "e290b256b35f9b3c", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §Ch3. 决策清单 — P-7 的 [ARCH] 标签把 `vir_kern_start` 计入「六个有读者字段」，但 [kinfo_payload](os/kernel/src/misc.rs) 只写这个字段，仓内 [render_kenv](os/servers/is/src/dump_kernel.rs) 只读 `nr_procs`/`nr_tasks`/`release`/`version`，[user_sp](os/servers/rs/src/trap_api.rs) 只读 `user_sp`，没有读者读 `vir_kern_start`；正文 §3.2.2 的同一 [ARCH] 标签写「五个有 Rust 读者字段 + `vir_kern_start`（有生产者、仓内无读者）」，两处口径不一致 — 最小修法：把 P-7 改为「五个有 Rust 读者字段（`user_sp`/`nr_procs`/`nr_tasks`/`release`/`version`）+ `vir_kern_start`（有生产者、仓内无读者）+ `freepde_start` 占位 + 4 B `_padding`」，并同步 [kinfo.rs](os/libs/minix-types/src/types/kinfo.rs) 模块注释里的「six reader fields」 — 依据: §Ch3. 决策清单, §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）
- [P2] §Ch3. 决策清单 — P-2 的 `RamAuthority` 只是 `InputObjectId` 的薄 newtype：当前 `InputObjectId` 的两个变体（DTB、UEFI）都是合法 RAM 权威，newtype 没有封住任何可命名的非法态，只是给「第三个将来输入类」预留限制 → 删 `RamAuthority`，让 `KernelInfo.authority`、`arch_boot`/`arch_boot_finish`、`validate_requiring_sources`、`authority_has_source_record` 与 wire 的 `ram_authority` 解码直接用 `InputObjectId`；权威语义保留在字段名和 `audit_source_coverage_for` 的过滤里，C 行为与审计结果不变 — 最小修法：P-2 改为「权威即声明的输入对象，直接使用 `InputObjectId`」，删除 `RamAuthority` 及其常量/方法（D-I2 的引用同步改名） — 依据: §Ch3. 决策清单, §Ch2. 四条不变量
- [P3] §Ch3. 决策清单 — P-7 的落点同时列了 `os/libs/minix-types/src/types/kerninfo.rs`，但该文件定义的是 [MinixKerninfo](os/libs/minix-types/src/types/kerninfo.rs) 这个 `MINIX_KERNINFO` 共享页 ABI，不是 48 B 的 [KinfoStruct](os/libs/minix-types/src/types/kinfo.rs) 的 `GET_KINFO` 载荷，按锚点会读到另一个结构 — 最小修法：从 P-7 落点删去 `kerninfo.rs`，或另立一行说明它承载的是 `MINIX_KERNINFO` 页 — 依据: §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, fact:fact#F1
- §Ch1. 核心抽象 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, fact:fact#F1, fact:fact#F5
- §Ch2. 四条不变量 OK — §Ch2. 四条不变量, §Ch1. 核心抽象, fact:fact#F2
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单, §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）（P-7 读者口径 [P1]；P-2 薄 newtype [P2]；P-7 落点 [P3]）
- §Ch4. 衔接声明 OK — §Ch2. 四条不变量, §Ch3. 决策清单, fact:fact#F3
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS"

## Probes
- CE-01: PASS — evidence: 表：failures: []
- 删法: os/libs/minix-boot/src/memmap_source.rs:struct RamAuthority — 删掉 `InputObjectId` 外面的 newtype，`KernelInfo.authority` 与 `arch_boot`/校验/审计统一用 `InputObjectId`；当前两个输入类都合法，审计过滤与 C 行为不变，语义覆盖不减。
- 结构判定: §Ch1 的「三份数据 + 一条衔接」与 §Ch3 P-1/P-5/P-6 的载荷/所有者分工一致；§Ch2 D-I1..D-I4 的判据在 `handoff_v1`/`kernel_info`/`boot_storage` 可逐条落到代码；`KernelInfoView` 为两个所有权形态各写 9 个访问器，但同一校验体的两形态隔离是真实差异，本轮评估后保留。
- 回读: 从 §Ch2 D-I4 追到 `os/kernel/src/lib.rs` 的 `arch_boot_finish`、`arch_boot_resume_v1`/`resume_boot_pt_alloc` 与 `kmain` 三处顺序，均与「校验先于消费」一致；没有发现遗漏的消费点。
- 核对范围: §Ch1 四项、§Ch2 D-I1..D-I4、§Ch3 P-1..P-8、§Ch4 全部条目；对照 `main.c`/`pre_init.c` 的 C 行为与 `handoff_v1`/`boot_storage`/`kernel_info`/`memmap_source`/`loader`/`bootface_common`/`misc`/`kinfo`/`kerninfo` 的实现。

SUBAGENT WORK END
