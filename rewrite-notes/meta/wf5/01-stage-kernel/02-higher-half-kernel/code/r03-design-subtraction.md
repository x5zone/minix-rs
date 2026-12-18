<!-- wf5 {"body_sha": "9f7468d6590c58f6a939160b86feeac0ea5081e664633cb2a357ef12076a0d60", "commit": "6ee2d004ddb1b256383d3592a9213afbbe8e58f3", "dispatch": "ses_wf502highecode03design62a7c5432d42", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/qemu-tests/run_all.sh": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r03-ef4201b3/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r03-ef4201b3/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r03", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P3] §Ch3. 决策清单 — M-2 的否决理由「单一脚本 + 三入口：无法同时满足三种装载约定」与源码不符：三份 os/kernel-image/{x86_64,aarch64,riscv64}.ld 只在基址常量、收段/丢弃清单与 OUTPUT_ARCH 上不同，AT() 可统一写成 AT(ADDR(sec) - KERNEL_VIRT_BASE + KERNEL_PHYS_BASE)（x86 取 KERNEL_VIRT_BASE = KERNEL_HIGH_BASE + KERNEL_PHYS_BASE 时与现行 AT(ADDR(sec) - KERNEL_HIGH_BASE) 逐字节等价，首段 VMA/LMA 不变），所以「三种装载约定」本身不是分三份的理由。 — 最小修法：把否决理由改成真实约束（合并须同步 check-layout.sh 的 L0 预期表、os/kernel/src/lib.rs 的 linker_scripts_satisfy_boot_alignment_constraints 与 os/qemu-tests/test-kernel-image-riscv64.sh 对脚本内符号名的解析），或真正合并为一个模板 + build.rs --defsym（收段取并集）。 — 依据: fact:fact#F1
- [P3] §Ch2. 四条不变量 — [ARCH] 注记称「三处标注：本文档、os/arch/src/lib.rs:BOOT_IDENTITY_MAP_END、os/kernel/src/lib.rs 的 Step 1–3 注释」，但三处一致的口径是文档 + 设计 + 代码，这里实为设计一处加代码两处，正文侧（body-ch12 §2.4 的 Rust 侧对照只写「窗口外未映射」）没有 [ARCH: …] 标记；且 os/kernel/src/lib.rs 的英文标记写「cross-image paths map the high half only」，与设计/arch-lib 的「不再铺低 4 GiB」口径不一致（Step 1 仍铺最小恒等窗口）。 — 最小修法：把注记改成如实口径（设计 + 两处代码；正文标记随 Ch4 的 02 对照落），并把 kernel-lib 注释改成与设计同义的「minimal identity windows, not the blanket low 4 GiB」。 — 依据: body-ch12:§2.4
- [P3] §Ch3. 决策清单 — M-7 的 resume_additive 用空字符串当「本 leg 无 landmark」哨兵（stage_label/done_label 为 &str，x86/riscv 传 ""，aarch64 传真实文案，两处 if !label.is_empty() 把「有没有」编码进字符串）。 → 替代：Option<(&'static str, &'static str)> 或 enum StageLandmark { Silent, Print { stage, done } }，调用点分别传 None/Some，控制台输出逐字不变。 — 最小修法：换类型并删两处空串判断。 — 依据: fact:fact#F3
- [P3] §Ch4. 衔接声明 — os/kernel-image/src/gates.rs:module_gate 收 slot: usize 却只用 let _ = slot; 消化，调用点 os/kernel-image/src/bootface_common.rs 的 place_modules 传的是循环下标 i（i 已用于 NAME_POOL[i] 与 entries[i]），删参数后无任何判别力变化。 → 替代：module_gate(&NAME_POOL[i], ModuleCandidate { .. }, memmap, bump_start, bump_end)。 — 最小修法：从签名与调用点删去 slot 参数及 let _ 行。 — 依据: body-ch12:§2.2

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — fact:fact#F1, fact:fact#F3, body-ch12:§1.3, body-ch12:§2.8
- §Ch1. 核心抽象 OK — fact:fact#F1, fact:fact#F3, body-ch12:§1.1
- §Ch2. 四条不变量 OK — fact:fact#F1, fact:fact#F3, body-ch12:§1.2, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F1, fact:fact#F4, body-ch12:§2.2, body-ch12:§2.4
- §Ch4. 衔接声明 OK — body-ch12:§1.3, body-ch12:§2.8

## Probes

- 派发: r03-ef4201b3（ses_wf502highecode03design62a7c5432d42）
- CE-01: PASS — evidence: 表：failures=[]（机械层已跑，代码集 10 个 os/**/*.rs）
- CE-06: PASS — evidence: 表：failures=[]；本角色语义核对：HugePages 4 个实现（os/arch/src/{x86_64,arm64,riscv64}/paging.rs 与 os/servers/vm/src/pagetable/sim.rs:201）、HigherHalf 4 个实现（三架构 + os/kernel/src/lib.rs 的 MockHigherHalf）、resume_additive 3 个调用点、BootAlloc::init/resume 均有生产调用；冗余项见 Findings 的 [P3]
- 删法: §Ch3. 决策清单 M-2 + os/kernel-image/*.ld — 三份链接脚本可并为一个模板：KERNEL_VIRT_BASE/KERNEL_PHYS_BASE 由 build.rs 按 target 传 --defsym，收段取并集，PT_LOAD 平移量与首段 VMA/LMA 均不变；至少可删掉这条不成立的否决理由
- 减法棘轮: 本轮输入没有 ## SUBTRACTION-TABLE；按代码集自行点数：HugePages、HigherHalf、resume_additive、BootAlloc（init/resume）、BootWindows/CheckedWindows、PreparedJump、PlacementPool、SelfBootParams、PageSize/PageSupport/BootPageSupport、derive_kern_stack_top，均有生产实现或调用点，无零调用抽象、无占位行
- 核对范围: os/ 全仓 grep 统计 HugePages/HigherHalf/derive_kern_stack_top/BootAlloc/boot_pt_alloc/PageSupport 的 impl 与调用点；本单元代码集 10 个 .rs 文件全部读完（另核 os/boot-shim/src/loader.rs 与三份 higher_half.rs 的相关段）
- 范围疑问: 派发提示引用的 test-scope/qemu-scope 裁决文件不在本轮运行目录；本轮按 os/qemu-tests/run_all.sh 的现有清单核对 J4/test-higher-half

SUBAGENT WORK END
