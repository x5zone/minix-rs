<!-- wf5 {"body_sha": "664c8d3a65649495f070bbf9969758fbbe0e11a173e437efd4b994d27bdc1056", "commit": "51907322cdc292e167a8ac57dfea7ea7f133a318", "dispatch": "ses_wf501bootcode51design11378fa00665", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r51-e54be721/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r51-e54be721/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r51", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
DISPATCH-ID: ses_wf501bootcode51design11378fa00665

## Findings
（无）
删法: §Ch1. 核心抽象 / §Ch3. 决策清单 逐条对到 os/libs/minix-boot/src/{kernel_info,boot_storage,handoff_v1,memmap_source}.rs、os/boot-shim/src/loader.rs、os/kernel-image/src/bootface_common.rs 与 os/kernel/src/misc.rs 的落点；未找到可整块删除且语义覆盖不减的载荷层或间接层——FileLoader 有 UEFI/U-Boot 两个生产实现与真实调用点，BootStorage 的提交前缀、BootReport/KernelInfo 的发送-接收分离、Wire 布局守卫与 SourceRecord 来源记录都是外部行为或非法态的载体，删掉会缩小覆盖。作者已豁免的 RamAuthority、FileBytes、AddressDomain::Virtual 三项不再重报。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F5
- §Ch1. 核心抽象 OK — 依据: §Ch2. 四条不变量, §Ch3. 决策清单, fact:fact#F5, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §Ch1. 核心抽象, fact:fact#F1, fact:fact#F2, body-ch12:§2.0
- §Ch3. 决策清单 OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, body-ch12:§2.2
- §Ch4. 衔接声明 OK — 依据: §Ch1. 核心抽象, fact:fact#F3, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：failures 为空（warnings: CE-02/CE-05/CE-06/CE-08）
- 减法表: 9 个代码文件逐一过账：新增 pub trait 只有 FileLoader（UEFI 与 U-Boot 两个生产实现、三个发送面共用，另有测试替身），其余为 wire 记录类型、单所有者存储与值类型；没有占位行，也没有“为将来”预留的注册表/回收接口/扩展点。
- 未读懂处: 无。Ch1 的三件载荷与 Ch2 的 D-I1–D-I4 都能在代码里落到具体函数：validate_view、store_kernel_info、resume_boot_pt_alloc、kmain 入口门、arch_boot_finish。
- 可删句: 未发现可整块删除的载荷或句子；Ch1 第 3 条对合并 BootReport/KernelInfo 的否决理由与 arch_boot_finish 及 arch_boot_resume_v1 的实际门链一致。
- 回读: 回读 kernel_info.rs 的 validate_view、boot_storage.rs 的 report()/fill_* 提交位、handoff_v1.rs 的布局守卫、misc.rs 的 kinfo_payload 与 bootface_common.rs 的 run_self_boot，设计与代码无事实冲突。
- 结构判定: 两表 + 来源记录 + 三件载荷是同一交接契约的分层投影，删任一层都会缩小外部行为或接收侧防御覆盖，维持现状。

SUBAGENT WORK END
