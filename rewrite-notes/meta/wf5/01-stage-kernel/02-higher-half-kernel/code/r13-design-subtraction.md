<!-- wf5 {"body_sha": "2d7ef917d82370b8c7bf2a20a602263558ba66a89f132b787e6deef8a53e6c40", "commit": "0b15cc73223ca4f34cc0d45a120266ce5c7e190a", "dispatch": "ses_wf502highecode13designae2a1eae34d2", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r13-0aac93dc/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r13-0aac93dc/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r13", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — J2 判据称「跨度字面量集中在 `bootface_common::KERN_SIZE` 一处」，但三份 .ld 的 ASSERT 各自硬编码 `0x400000`（错误文本还指示去改 `src/bootface_common.rs` 的 KERN_SIZE），`check-layout.sh` 的 L9 又从 `bootface_common.rs` 读同一个值：两处必须同步，单一处不成立 — 最小修法：改为「Rust 侧跨度字面量以 `bootface_common::KERN_SIZE` 为准；三份 .ld 的 ASSERT 另有同值链接期上界」 — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量
删法: os/libs/minix-elf/src/lib.rs:SegmentIter 与 os/kernel-image/src/bootface_common.rs:NAME_POOL 已按全仓调用点核对：NAME_POOL 由 MODULE_NAMES 单源构造，HugePages/HigherHalf 各有 3–4 个真实实现与调用点，无单实现 trait 或薄转发层可整块删除。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单、§Ch4. 衔接声明 与 fact:fact#F1、body-ch12:§2.1
- §Ch1. 核心抽象 OK — 四时刻索引与 §Ch2 的 J1–J4 表「时刻」列一一对应，未重复按时刻切分的表：对照 §Ch2. 四条不变量、body-ch12:§1.1
- §Ch2. 四条不变量 OK — J1/J2/J3/J4 的分组、2 MiB 收口、Step 次序与 .ld/check-layout.sh/lib.rs 一致（含一条 P3 措辞）：对照 §02-design.v4、fact:fact#F1、body-ch12:§2.4
- §Ch3. 决策清单 OK — M-1..M-11 的当前落点逐项在代码中成立（AT()、segment_iter、derive_kern_stack_top、HugePages、BootWindows、snapshot、landmarks、条件 delta、[ARCH] 标记）：对照 §02-design.v4、fact:fact#F3、body-ch12:§2.5
- §Ch4. 衔接声明 RESOLVED — F-59d38b85fa8c — "L9 三架构同判（跨距须恰好等于 `KERN_SIZE`），`x86_64.ld` 的 ASSERT 只是链接期上界兜底"

## Probes
CE-01: PASS — evidence: 表：代码集 13 个 os/**/*.rs；"failures": []（warnings: CE-02, CE-05, CE-06, CE-08，语义部分归 design-review）
教学概念账: 本轮设计只引入四时刻、J1–J4、[ARCH] 标注与 KERN_SIZE；均由正文或判据使用，未发现可用既有概念替代的新词。
[ARCH] 三处: 设计段与 os/arch/src/lib.rs:BOOT_IDENTITY_MAP_END、os/kernel/src/lib.rs Step 1–3 两处代码口径一致；正文侧标记按设计声明待 Ch4。
减法棘轮: 设计正文无 ## SUBTRACTION-TABLE 可对账；代码集新增抽象 HugePages、HigherHalf、BootWindows、PageSize 均多实现或多调用点，无占位行。

SUBAGENT WORK END
