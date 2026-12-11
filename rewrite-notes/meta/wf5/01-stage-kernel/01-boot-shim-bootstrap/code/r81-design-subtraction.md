<!-- wf5 {"body_sha": "539d76cbdb9ac9f48f674d3a2b0ac0b804ab190ac6579f4897260c48e02c2cdc", "commit": "2ecc38f904cd2869469c1ce0789b8b3a9a6eae45", "dispatch": "ses_wf501bootcode81design587f520988a8", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r81-1d80cdd6/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r81-1d80cdd6/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r81", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）
删法: §Ch3 P-1..P-8 + os/libs/minix-boot 代码集：逐块试删后没有覆盖不减的整层可删——FileLoader 有 2 个真实实现（UEFI / U-Boot）与 2 个泛型调用点，PageAllocator 有 UEFI 分配与 U-Boot bump 两实现；KernelImage→ValidatedKernelImage 的 validate 是唯一构造者，也是 unsafe 物理装载的前置证据（两个 layout 访问器是该私有内层的最小只读出口，属同族终态）；BootStorage 的六族 Option 前缀让「未提交 / 二次提交」不可表示；BootReport 九字段与 KernelInfo(report+authority) 的分离正是为了让 authority_has_source_record 不能退化为自洽检查；BootHandoffV1 与 Wire* 是 wire/语义分离的必需层，envelope_offsets 由 offset_of 派生而非手写数字。FileBytes↔Cow、RamAuthority↔InputObjectId、AddressDomain::Virtual 三处已由作者豁免（F-a7e8dcc1f1a1、F-cbb008bef456、F-c94f91ec00f1），本轮不重报；MapCounts / ParamStats / PlacementPool 这类聚合属 D 类，改元组只把字段名换成位置，不作为 finding。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — fact:fact#F1, fact:fact#F5, body-ch12:§1.1
- §Ch2. 四条不变量 OK — fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OK — fact:fact#F3, fact:fact#F4, body-ch12:§2.2
- §Ch4. 衔接声明 OK — fact:fact#F5, body-ch12:§2.0

## Probes
- CE-01: PASS — evidence: 表：代码集 9 个 os/**/*.rs 文件（failures 为空，无 FAIL 行）
- 未读懂处: 无；必读集 20 项全部读毕（misc.rs、memmap_source.rs、loader.rs 均分段读到末行）
- 可删句: 无阻断候选；MapCounts、ParamStats、PlacementPool 这类带字段名的聚合属 D 类，换成元组只是把字段名换成位置，不写 finding
- 回读: §Ch1 第 3 条（KernelInfo 与 BootReport 分离）与 §Ch2 D-I4 的权威绑定，在 kernel_info.rs、handoff_v1_read.rs、os/kernel/src/lib.rs 三处逐一对上
- 结构判定: 设计与代码两处 [ARCH] 标签一一对应（Ch1 内存表与 4 GiB、D-I2 取整、P-1/P-5/P-6/P-7/P-8），未发现只在代码标注而设计缺位的偏离

SUBAGENT WORK END
