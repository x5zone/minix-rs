<!-- wf5 {"body_sha": "7dada81b1e646fd26b442202b4bbf3d5418f60a17838e690c89ab1b3f3c46abb", "commit": "044049739dbd6d0587b084990b29585e5ac42244", "dispatch": "ses_wf502highecode62design93619b0919f1", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r62-e529bf38/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r62-e529bf38/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r62", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明；M-1..M-11 的「当前落点」符号在代码集中逐一存在，Ch2/Ch4 的陈述与代码和 `.ld` 对得上。
- §Ch1. 核心抽象 OK — 依据: §Ch2. 四条不变量, body-ch12:§1.1, body-ch12:§1.2；四时刻只作索引、判据集中在 J1–J4，与正文 §1.1 的表和 §1.2 的定义一致。
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.4, body-ch12:§2.5；J1 的 AT() 平移、J2 的 2 MiB 收口与栈在末段、J3 的五步次序、J4 的换栈跳转都有 C 事实与代码落点，「_kern_size 本身不要求 2 MiB 对齐」经 i386 `kernel.lds` 的 4 KiB ALIGN 复核成立。
- §Ch3. 决策清单 OK — 依据: fact:fact#F1, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2；M-1..M-11 均有档位、C 锚点、备选与否决理由、当前落点与 delta，M-3 的解析器偏离（C 跳过 PF_R-only 段、Rust 必须装载 `.rodata`）由 minix-elf 的段枚举与三份 `.ld` 的独立 rodata 段佐证。
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, body-ch12:§2.8, §Ch3. 决策清单；01/02 分工与跨模块可见面（`KERN_SIZE`、`SelfBootParams`、`run_self_boot`、`write_hex`）和 bootface_common 的实际导出一致，`check-layout.sh` 头注 L0–L10 与实现逐项对应（L3a/b/c、L9 三架构同判、L10 C 段归属均实有）。

## Probes
- CE-01: PASS — evidence: 表：failures: []（无 CE-01 条目；warnings 仅 CE-02、CE-05、CE-06、CE-08）
- 删法: os/arch/src/arch/paging_ext.rs:BootPageSupport<A>（PhantomData 与手写 Copy/Clone/Debug 本可删成 derive）— 但 A 是把能力快照绑到 plan_boot_pages::<A> 的唯一类型约束，删掉会允许跨架构混用能力事实；同族核对过 gates.rs 的单行转发 module_source_overlaps_kernel（唯一调用点在 bootface_common.rs，本可直调已导入的 span_overlaps），只省一个名字、语义覆盖不减，按 D 类不报。

SUBAGENT WORK END
