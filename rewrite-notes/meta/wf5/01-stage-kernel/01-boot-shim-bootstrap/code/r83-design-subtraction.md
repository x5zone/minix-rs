<!-- wf5 {"body_sha": "69f9f9fa30d3470d928f1390172592691618a3946d55c26c33d9be6a848154dd", "commit": "43ac20b7bc06f5b80bc58b9a2dfb6aff3ac79173", "dispatch": "ses_wf501bootcode83designaa2ed72e1474", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r83-11310dad/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r83-11310dad/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r83", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §Ch3. 决策清单 — 现有形态：`os/kernel/src/misc.rs:kinfo_payload` 把 `user_sp` 钉成编译期 `USER_STACK_TOP` 并称其为常量，P-7 只记字段收窄 → 替代：保留常量时在设计 P-7 与 `KinfoStruct`、`kinfo_payload` 两处代码注释补同一句 `[ARCH: ac_layout compact layout not ported; user_sp fixed to USER_STACK_TOP]`，或把 C 在 `ac_layout` 下改写的运行期值接回 `KernelInfo`，语义覆盖不减因为 C 的 `cstart`（`minix3/minix/kernel/main.c`）在 `ac_layout` 非零时会改写 `kinfo.user_sp`、RS 的 exec 路径又经 GET_KINFO 读它，标注后该分支从未移植变为已声明 → 最小修法：三处补同一 `[ARCH]` 标注。依据: §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch4. 衔接声明、fact:fact#F1、fact:fact#F2、fact:fact#F5、body-ch12:§1.1、body-ch12:§2.0
- §Ch1. 核心抽象 OK — 对照 §01-design.v4、fact:fact#F1、fact:fact#F3、fact:fact#F5、body-ch12:§1.1、body-ch12:§1.3
- §Ch2. 四条不变量 OK — 对照 §01-design.v4、fact:fact#F2、body-ch12:§1.2、body-ch12:§2.0、body-ch12:§2.1
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单
- §Ch4. 衔接声明 OK — 对照 §01-design.v4、fact:fact#F3、fact:fact#F4、body-ch12:§1.3、body-ch12:§2.3

## Probes
- CE-01: PASS — evidence: 表：failures 为空，warnings 只有 CE-02/CE-05/CE-06/CE-08，CE-01 不在其中
- 删法: os/libs/minix-boot/src/boot_storage.rs:BootStorage/BootReport 族（连带 BootHandoffV1、KernelInfo、SourceRecord 族、FileLoader/FileBytes、ValidatedKernelImage、MapCounts、ParamStats）逐项问过「整块删」；唯一有具体替代方案的三条（RamAuthority、FileBytes、AddressDomain::Virtual）已在作者豁免清单，其余各自封住一个状态或消除一份重复，终态保留。
- 核对范围: 本单元 9 个代码文件与 44 个判定符号逐一对照 design 的 P-1..P-8 和 Ch4 衔接声明；20 项必读材料全部读全；未重报已豁免的 RamAuthority、FileBytes、AddressDomain::Virtual 三条。
- 减法棘轮: 设计与本轮提示里没有独立的 `## SUBTRACTION-TABLE`；按 decision 表 P-1..P-8 对账代码集里的新增抽象（wire 族、BootStorage/BootReport、KernelInfo、RamAuthority、SourceRecord 族、FileLoader/FileBytes、KernelImage 证物对、MapCounts、ParamStats），没有占位行，也没有未记账的 trait。
- 回读: D-I4 的四个校验点分别对照 `arch_boot_finish`、v1 跨镜像 decode、`kmain` 入口与 `resume_boot_pt_alloc` 的先后；Ch1 的「九字段」与 `BootReport` 定义逐字段对上；D-I2 的页取整口径与 `push_span`/`records_cover_mixed` 对上。
- 可删句: 无（三条减法候选已豁免，其余抽象删掉都会少一个状态证明或引入重复）。
SUBAGENT WORK END
