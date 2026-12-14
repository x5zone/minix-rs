<!-- wf5 {"body_sha": "88d32c67e243418509c2bb55a3fa5e88b13bc3cd03063261837ea519694137dc", "commit": "14a3c7dbaf31b0af03b5cf391ef16654b4f86e58", "dispatch": "ses_wf501bootcode104designdb1dfb5959ff", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r104-3e567b05/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r104-3e567b05/inputs/body-ch12-7e755af2.md": 1.0}, "role": "design-subtraction", "round": "r104", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "7e755af20201ea88a5a4767162d4cd684c2d0cb767dc2847815022d63854e154", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象, §Ch2. 四条不变量, fact:fact#F5, body-ch12:§1.2
- §Ch1. 核心抽象 OK — 对照 §01-design.v4, §Ch3. 决策清单, fact:fact#F1, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 对照 §Ch1. 核心抽象, fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OK — 对照 §Ch2. 四条不变量, fact:fact#F5, body-ch12:§2.2
- §Ch4. 衔接声明 OK — 对照 §Ch3. 决策清单, fact:fact#F3, body-ch12:§2.1

## Probes
- 删法: §Ch1.3/§Ch3/§Ch4 + os/boot-shim/src/loader.rs、os/kernel-image/src/bootface_common.rs、os/kernel/src/misc.rs、os/libs/minix-boot/src/{boot_params,boot_storage,handoff_v1,kernel_info,memmap_source}.rs、os/libs/minix-types/src/types/kinfo.rs：逐层问过整块删，FileLoader 有 UEFI/U-Boot 两个生产实现，ValidatedKernelImage 是前置校验票据，BootStorage/BootReport 与 KernelInfo 的两分是冻结决策 P-5 与 Ch1.3，SourceRecord/SourceRange/AddressDomain/InputObjectId 都有 wire 或审计读者；三个此前已裁定的候选不再重报，无新增可删块。
- 回读: 设计 54 行与代码集 9 个文件全部读完（misc.rs 与 memmap_source.rs 分段读到底），D-I1–D-I4、P-1–P-9 的每条落点都回到代码核实。
- 结构判定: 五处位置均无 P0/P1/P2；代码与冻结设计同形，未发现新的整块可删项。
- 减法棘轮: 本轮派发未附 SUBTRACTION-TABLE，按代码集直接清点：新增 trait 1（FileLoader）、封口 newtype 1（ValidatedKernelImage）、所有权分层 2（BootStorage/BootReport、KernelInfo/BootReport）；无占位、无漏记。
- 教学概念账: 本单元引入的概念（FileBytes 所有权、ValidatedKernelImage 票据、BootStorage/BootReport 两分、SourceRecord provenance、KinfoStruct 收窄）都有设计或正文落点，未见可用既有概念表达的新词。
- arch-三处: 设计侧 [ARCH] 标签与代码侧英文标签逐条对上（memmap 通路、4 GiB、wire、BootStorage、GET_KINFO、参数表、模块裁剪）；正文只到 Ch2，Ch3–Ch6 的正文标签归后续单元。
- CE-01: PASS — evidence: 表：代码集 9 个 os/**/*.rs 文件，failures 为空，freeze_failures 为空
- 未读懂处: 无

SUBAGENT WORK END
