<!-- wf5 {"body_sha": "0296cf3d4a9cc6e3e7a771079cd59f6f4104b136c511ec8c6bedf9417aecc190", "commit": "415fb4cfb7ba8d70612778524e1a0622540a8117", "dispatch": "ses_wf502highecode60design8e8ae8fe9496", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r60-d50df63d/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r60-d50df63d/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r60", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch4. 衔接声明 — 同一「半开区间相交」判据在四处各写一遍（`module_gate` 的 bump 检查、`module_source_overlaps_kernel`、`run_self_boot` 里 DTB 与 BootFileTable 对 bump 池的两处内联 De Morgan 表达式）→ 抽成 `kernel_image_gates::span_overlaps(pa, len, lo, hi)`（内部 `saturating_add`）后四处共用，两处内联表达式直接删除；语义覆盖不减（同一个半开区间谓词，溢出侧只会更保守）— 最小修法：在 `kernel_image_gates` 增该谓词并替换四处调用点 — 依据: §Ch4. 衔接声明

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — §02-design.v4, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — §02-design.v4, §Ch4. 衔接声明
- §Ch3. 决策清单 RESOLVED — F-7171a58b606e — "M-10 的 `region()` 倒序负例改为 valid resume 后 corruption，独立钉住读取侧守卫而非重复 `resume` 的拒绝"
- §Ch2. 四条不变量 RESOLVED — F-83d3f16254fb — "`module_dest_ok` 的页跨度也读 `minix_boot::BUMP_PAGE_SIZE`（边界用例同源）"

## Probes
- 删法: 逐一核对本单元 12 个 os/**/*.rs 的抽象能否整块删除：HugePages（x86_64/arm64/riscv64 三个实现，默认 split_huge 只被 Mock 使用）、HigherHalf（三个架构实现 + Mock）、PageSize/PageSupport/BootPageSupport、BootWindows、PlacementPool、SelfBootParams、BootAlloc 的 snapshot 与全局包装、SegmentIter/segment_iter；结论：没有单实现+单导入者的 trait，也没有语义覆盖不减即可整块删除的间接层，SUBTRACTION-TABLE 对应 0 个新增抽象。
- CE-01: PASS — evidence: 表：failures []（代码集 12 个 os/**/*.rs；warnings 仅 CE-02/CE-05/CE-06/CE-08 这类 AI/report 项）
- 结构判定: M-1..M-11 每项在代码里有对应落点，未发现设计契约偏离；[ARCH] 标注与 lib.rs 中 Step 1/Step 2b 的注释口径一致。
- 回读: 两条旧 finding 已由当前文本与代码闭合（gates.rs 的 BUMP_PAGE_SIZE；boot_alloc.rs 的三值全零守卫及两个 corruption 负例）。

SUBAGENT WORK END
