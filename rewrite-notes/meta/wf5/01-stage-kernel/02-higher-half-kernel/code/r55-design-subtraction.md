<!-- wf5 {"body_sha": "22ee8f47d0d3cbd3782de1decf2a6f0636e6446d6f39e6672a9965b9726bb812", "commit": "36460563ef52e3381948f391d5b1bd330992aa5e", "dispatch": "ses_wf502highecode55design6dc4c8524431", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r55-85f96b24/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r55-85f96b24/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r55", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch4. 衔接声明 — 代码集的对外可见面大于实际读者：bootface_common 的 NAME_SLOT、PT_BUMP_PAGES、NAME_POOL、table_magic_ok、fdt_table_pa、fdt_bootargs、PlacementPool、place_modules 只在同文件使用却标 pub(crate)（跨模块真正需要的只有 KERN_SIZE、SelfBootParams、run_self_boot、write_hex），minix-elf 的 Elf64Phdr 是 pub 但唯一生产者 parse_phdr 是私有的、外部也没有读者（同族的 Elf64Ehdr 与 LoadSegment 都有公开生产者，保留）→ 把这 8 项收紧为私有、Elf64Phdr 改为私有（模块与类型语义不变，将来出现第二个读者时再放宽）→ 依据: §Ch4. 衔接声明

删法: 逐层核对可整块删除的抽象：HigherHalf 与 HugePages 各有三个架构实现且都有真实调用点，不能内联；PageSize 只在构造处校验，删掉会让字节数、页数与位移混用；derive_kern_stack_top 是预检与访问器的唯一算术来源；arch_boot_finish/resume_additive 各有三个调用者；未发现可整块删除的 trait、newtype 或间接层，唯一可收紧的是上述可见性。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, body-ch12:§2.1
- §Ch1. 核心抽象 OK — 依据: §Ch2. 四条不变量, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.3, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.4, body-ch12:§2.5
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, body-ch12:§2.2, body-ch12:§2.5, body-ch12:§2.8

## Probes
- CE-01: PASS — evidence: 表：failures: []，freeze_failures: []（代码集 12 个 os/**/*.rs 文件）
- 三处一致: M-11 的两条 [ARCH]（最小恒等窗口；Step 1 supervisor-only、仅设备窗口 DEVICE）在设计与 os/kernel/src/lib.rs 的 Step 1 注释同义出现；正式文档侧属尚未写的 Ch4，本步不判。
- 结构判定: J1→check-layout L4，J2→L5/L7/L9，J3→Step1/Step2/Step2b/Step2c/Step3，J4→三份 jump asm 加 kmain_verify，设计与代码落点一一对应。
- 教学概念账: J1–J4、L0–L10、M-1–M-11、Step 1/2/2b/2c/3/4 各有独立指称对象，未见可用既有概念表达的重复新词。
- 减法棘轮: 代码集新增抽象逐项都有实现或调用点，或封住可命名的非法态，未发现占位行与可整块删除的间接层。
- 回读: 必读清单 27 项全部从头读到尾，无截断跳过。

SUBAGENT WORK END
