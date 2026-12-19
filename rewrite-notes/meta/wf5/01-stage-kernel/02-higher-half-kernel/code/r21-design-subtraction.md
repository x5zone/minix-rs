<!-- wf5 {"body_sha": "3d4500094da8a3f470fe7b3cf8a3d011fd7bab6e0cd67d2ba0bf0a4f43b13c59", "commit": "dfc947a1fcc95125055b85599febe24e17d7dbe3", "dispatch": "ses_wf502highecode21design0f50a7584eee", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r21-8d42376c/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r21-8d42376c/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r21", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §Ch2. 四条不变量 — [ARCH] 口径三处不一致：设计本段一条标签把“最小恒等窗口”与“supervisor-only + DEVICE 标志”合在一起，正文 §4.3 的标签只写“boot 最小恒等窗口；跨镜像通路不再铺低 4 GiB”（标志偏离只在紧邻说明段里，未进标签），两处代码标签则两者都写；设计还说“正文侧的 [ARCH] 标记随 Ch4 的 02 对照落”，而正文的标记实际已在 §4.3。 → 拆成两条与落点一一对应的标签：`[ARCH: boot 最小恒等窗口；跨镜像通路不再铺低 4 GiB]`（设计 + 正文 §4.3）与 `[ARCH: Step 1 supervisor-only、仅设备窗口 DEVICE；不继承 C 的 USER/PWT/PCD]`（设计 + 正文 §4.3 + 两处代码）。 — 最小修法：统一四处标签文本，正文 §4.3 补标志半句，并删掉“本轮标注口径”的轮次记账。 — 依据: §02-design.v4, body-ch12:§2.4
- [P3] §Ch2. 四条不变量 — check-layout.sh 由 CI 的 kernel-layout-assertions 腿执行、引用断言时以该腿为证据口径，这件事在 §Ch2 与 §Ch4 各写一遍，措辞几乎逐字重复。 — 最小修法：删 §Ch2 的这句，保留 §Ch4 的版本（它另有 run_all.sh 不调用的事实）；J1/J2 表引用的 L 号不依赖这句。 — 依据: §Ch4. 衔接声明

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, body-ch12:§2.1
- §Ch1. 核心抽象 OK — §02-design.v4, §Ch2. 四条不变量
- §Ch2. 四条不变量 OPEN — 依据: §02-design.v4, body-ch12:§2.4
- §Ch3. 决策清单 OK — §02-design.v4, §Ch2. 四条不变量, fact:fact#F1, body-ch12:§2.4
- §Ch4. 衔接声明 OK — §02-design.v4, body-ch12:§2.5

## Probes
- CE-01: PASS — evidence: 表：failures []，warnings 仅 CE-02/CE-05/CE-06/CE-08
- 删法: §Ch2 第 23 行的 check-layout CI 句与 §Ch4 第 48 行重复；删 §Ch2 整句、留 §Ch4 的权威口径，J1/J2 表的 L 号引用不变。
- 范围: 核过 HugePages/PageSize/PageSupport 族、kern_stack_top 与 derive_kern_stack_top 族、BootAlloc 的 init/resume/snapshot 族、HigherHalf 四实现、三份 .ld 的 ASSERT 与 KERN_SIZE、check-layout 的 L0–L10、module_gate/ModuleReject、BootWindows/CheckedWindows、resume_additive 的 landmarks；全代码集 rg 未发现 Deref/AsRef/From 转发族。
- 保留: HigherHalf（3 个真实实现 + mock）与 HugePages（3 架构 + mock）不是单实现 trait；BootAlloc::init 是 resume 的语义别名，snapshot 已收口三处读取。

SUBAGENT WORK END
