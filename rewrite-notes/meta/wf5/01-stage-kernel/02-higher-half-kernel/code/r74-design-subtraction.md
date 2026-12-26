<!-- wf5 {"body_sha": "c54b55540477505a99db118e3483ba1acb784aef54cbbfd2c59308d3874a4ef4", "commit": "68c1519646e20d5ef5967e428f2dfb4844d52ade", "dispatch": "ses_wf502highecode74designd4eae2e90e7f", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r74-b4ea9b3f/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r74-b4ea9b3f/inputs/body-ch12-077d9adc.md": 1.0}, "role": "design-subtraction", "round": "r74", "rules": "bd09d2a4b7ff84ca", "unit": "code", "upstream": {"body-ch12": "077d9adce7c1aba6efb168d022d9a9c9fc51005a1c43b6c22dffb94e59a5eefb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, body-ch12:§1.1, body-ch12:§2.8
- §Ch1. 核心抽象 OK — §Ch2. 四条不变量, fact:fact#F1, fact:fact#F3, body-ch12:§1.1
- §Ch2. 四条不变量 OK — fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2A 两段式布局：unpaged 段与高半段, body-ch12:§2.3, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F1, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2A 两段式布局：unpaged 段与高半段, body-ch12:§2.3, body-ch12:§2.5, §Ch2. 四条不变量
- §Ch4. 衔接声明 OK — fact:fact#F3, body-ch12:§2.5, §Ch2. 四条不变量, §Ch3. 决策清单

## Probes
- CE-01: PASS — evidence: 表：failures=[]，CE-01 不在 warnings
- CE-03: PASS — evidence: 表：failures=[]，CE-03 不在 warnings
- CE-04: PASS — evidence: 表：failures=[]，CE-04 不在 warnings
- CE-warnings: 表列 CE-02/CE-05/CE-06/CE-08 为 warnings、failures 为空；按提示不重跑 code-excellence 工具
- 删法: §Ch3. 决策清单 M-8 + os/kernel/src/arch/x86_64/higher_half.rs:jump_to_kmain 与 os/kernel/src/arch/aarch64/higher_half.rs:jump_to_kmain —— 在 boot_validate_and_prepare 已断言 kern_stack_top 16 字节对齐、kmain_verify 又按 sp+24==top / sp==top 精确判等的前提下，两处 asm 里的 `and rsp, -16` 与 `and sp, sp, #-16`（含 x1/x2 四行）语义覆盖不减，可整段删除；两文件不在本篇代码集，故只列此 probe 与下方范围疑问，不写 finding
- 范围疑问: os/kernel/src/arch/x86_64/higher_half.rs 与 os/kernel/src/arch/aarch64/higher_half.rs 不在本篇代码集（必读清单只含 boot/higher_half.rs 与 riscv64/higher_half.rs），但 M-8「三个架构的 jump 只保留各自 asm」「16 字节对齐只在 boot_validate_and_prepare 预检」的契约直接牵涉这两个实现；其 asm 仍做二次 SP 对齐，建议归后续篇目或主对话顺手删除
- 教学概念账: 本篇代码集新增类型 PageSize/PageSupport/BootPageSupport/PageSupportError/BootWindows/PlacementPool/SelfBootParams/HigherHalf/ModuleCandidate/ModuleReject 均对应 C 或既有 OS 语义（大页能力、恒等窗口表、模块闸门、换栈跳转契约），未发现能用既有概念表达却另造新词的项
- 减法棘轮: 本轮输入的设计契约与 decision 表未附 `## SUBTRACTION-TABLE`；已按代码集逐个核对新增抽象：HugePages 有 4 个实现、PageSize/PageSupport/BootPageSupport 封住尺寸与能力事实、BootWindows 封住倒序/空窗口、HigherHalf 有三架构实现 + Mock、BootAlloc/BumpRegion 封住游标越界、PlacementPool 封住 u64 参数互换、SelfBootParams 封住薄壳重复常量；无 in-scope 可整块删除而语义覆盖不减的项
- 回读: 必读清单 1–27 全部 100% 读毕（lib.rs 分段读至 7827 行，kernel_info.rs 读至 1618 行，minix-elf 读至 995 行，body-ch12 读至 583 行，其余文件整篇读完）；设计声明与代码逐条对照：M-1..M-11 落点、[ARCH] 三处口径（最小恒等窗口、Step 1 supervisor-only/DEVICE、ELF PF_W/PF_X 过滤）、J1–J4 判据与 check-layout L0–L10、host 负例名与源码均一致

SUBAGENT WORK END
