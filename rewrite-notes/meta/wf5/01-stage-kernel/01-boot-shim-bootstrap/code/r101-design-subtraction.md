<!-- wf5 {"body_sha": "33ed3e1dc1f0021eb744d465d4d7d19d588a740608335513db415b9b7f3af159", "commit": "854ccfba34777845f8d99f04308a13e8e82e18c9", "dispatch": "ses_wf501bootcode101designcb87e3076c0b", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r101-14e57cbc/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r101-14e57cbc/inputs/body-ch12-7e755af2.md": 1.0}, "role": "design-subtraction", "round": "r101", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "7e755af20201ea88a5a4767162d4cd684c2d0cb767dc2847815022d63854e154", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §01-design.v4, §Ch1. 核心抽象, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F5, fact:fact#F4, body-ch12:§1.0, body-ch12:§2.0
- §Ch1. 核心抽象 OK — §Ch1. 核心抽象, fact:fact#F1, body-ch12:§1.1, body-ch12:§2.2
- §Ch2. 四条不变量 OK — §Ch2. 四条不变量, fact:fact#F2, body-ch12:§1.2, body-ch12:§2.1
- §Ch3. 决策清单 OK — §Ch3. 决策清单, fact:fact#F5, body-ch12:§2.2
- §Ch4. 衔接声明 OK — §Ch4. 衔接声明, fact:fact#F2, body-ch12:§2.1

## Probes
- 删法: loader.rs:FileBytes、memmap_source.rs:RamAuthority、memmap_source.rs:AddressDomain::Virtual、memmap_source.rs:audit_source_coverage 是本单元仅有的四个可删候选；前三个已由作者豁免（P-6-A / P-2 / P-6-B，各自在设计 Ch3 有保留理由），audit_source_coverage 是 audit_source_coverage_for(…, None) 的单行转发，但全仓有 4 个生产调用点与 20 余个测试点，删掉只会把 None 散布到各处、总复杂度反增，故没有删除提案。
- 减法棘轮: 01-design.v4.md 没有 ## SUBTRACTION-TABLE 小节；我按代码集逐项数了新增抽象（FileLoader、FileBytes、ValidatedKernelImage、BootStorage、BootReport、MapCounts、KernelInfo、RamAuthority、SourceRecord、DtbMapOwned、ParamStats、BootHandoffV1、WireSourceRecord、PlacementPool、SelfBootParams、KinfoStruct），每项都有非占位理由（≥2 个行为不同的实现、真实调用点、封住可命名非法态或协议边界），没有占位行，也没有该记而未记的项。
- 结构判定: 设计里的 9 条 [ARCH] 标签与代码里的 12 条全部双向对上（P-6、P-7、Ch1.1 各一处设计对两处代码），没有只在代码里标、设计里不标的情形；每条口径一致（同一偏离、同一理由）。
- 回读: minix3 的 pre_init.c:get_parameters 写暂存 kinfo（含 kernel_allocated_bytes 先扣减后页对齐），main.c:kmain 两次 memcpy 后 cstart；kinfo.rs 收窄为五字段 + 4 B 零填充共 32 B，与设计 P-7 及其 [ARCH] 一致。
- 未读懂处: 无。跨镜像面的顺序在 kernel/src/lib.rs 里核对过：decode/store → validate_requiring_sources → check_boot_postconditions → resume_boot_pt_alloc，与 D-I4 逐字对应；直核面 arch_boot_finish 也是先 validate_before_tables + check_boot_postconditions 再建表。
- CE 机械层: 本轮表 failures 为空、freeze_failures 为空（warnings: CE-02/CE-05/CE-06/CE-08），无 FATAL 可报；按提示没有重复执行 code-excellence 工具。

SUBAGENT WORK END
