<!-- wf5 {"body_sha": "e8b09823f2166df3082d186075ab80c34296c3517bc56b06bc134d5449db766e", "commit": "9390a30a5472ff4055ae698103ebc49589e54ba9", "dispatch": "ses_wf502highecode46designc64c54f823c2", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r46-6e611bdc/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r46-6e611bdc/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r46", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P3] §Ch2. 四条不变量 — 现在时描述与代码现状不符：第 25 行说 `build_bootstrap_root_and_enable` 随后直接读 `as_slice()`，但 `BootWindows` 只有 `windows()`（`os/kernel/src/lib.rs:BootWindows::windows`），没有 `as_slice`；同一类的旧事实还有 `os/kernel-image/src/bootface_common.rs:PlacementPool` 的文档，它说「三个物理地址」，字段实为五个（names、bump_start、bump_end、kern_start、kern_end）。这两句都是给读者指路的旧名称/旧计数，删旧写新即可，语义覆盖不减。最小修法：`as_slice()` 改为 `windows()`；`PlacementPool` 文档改为五个地址并删掉「三个」。 — 依据: §Ch2. 四条不变量, body-ch12:§2.4
- [P3] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — 变更史残留：头部 r43/r45 清理注记，Ch2 的「不再保留 CheckedWindows token」「`SelfBootParams` 不再携带 `kern_size`」「不再残留已删字段说明」，Ch4 的「已并入 `resume_after_v1_decode`」「空占位小节标题已删除」，以及 Ch3 delta 列 10 行重复的「相对上轮无变化」。这些句子描述已不存在的旧形态或复写同一事实；删掉后语义覆盖不减，因为现行结构与判据已由 Ch2 的 J1–J4 表与 Ch3 的决策表完整给出。最小修法：删除旧形态句，delta 列改为表下一行「除 M-11 外，本轮决策相对上轮无变化」。 — 依据: §02-design.v4, §Ch3. 决策清单
- [P3] §Ch4. 衔接声明 — 单调用转发家族：`jump_kernel_image_v1` 的唯一调用者是 `enter_kernel_image_v1`（os/kernel/src/lib.rs）；`boot_table_addr_ok` 的唯一调用者是 `select_boot_table`（os/kernel-image/src/gates.rs）。同族已核并建议保留：`init_boot_pt_alloc` 是 `resume(base, base, end)` 的 fresh 语义别名，调用点很多，删掉只会让每个调用点重复写两次 base。最小修法：把 `jump_kernel_image_v1` 的 asm 尾并入 `enter_kernel_image_v1`；把 `boot_table_addr_ok` 的对齐与区间两个合取并入 `select_boot_table`（`in_memmap_range` 仍被 `module_gate` 使用）。终态：每个具名入口只留一个导出面，语义覆盖不减。 — 依据: §Ch4. 衔接声明, §Ch2. 四条不变量

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4, §Ch1. 核心抽象, fact:fact#F1
- §Ch1. 核心抽象 OK — §Ch1. 核心抽象, body-ch12:§1
- §Ch2. 四条不变量 OK — §Ch2. 四条不变量, body-ch12:§2.4, body-ch12:§2.5, fact:fact#F1
- §Ch3. 决策清单 OK — §Ch3. 决策清单, body-ch12:§2.1, body-ch12:§2.2, fact:fact#F4
- §Ch4. 衔接声明 OK — §Ch4. 衔接声明, body-ch12:§1.3, body-ch12:§2.5

## Probes

- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs 文件，failures 为空，CE-01 不在 warnings（CE-02/05/06/08）。
- 删法: §Ch4 与 os/kernel/src/lib.rs:jump_kernel_image_v1、os/kernel-image/src/gates.rs:boot_table_addr_ok 两处单调用转发层可删；终态是每个具名入口只留一个导出面（详见 P3 条）。
- 可删句: 02-design.v4 头部 r43/r45 清理记录、Ch2 的「不再……」句、Ch4 的「已并入/已删除」句、Ch3 delta 列的 10 次「相对上轮无变化」。
- 范围疑问: [ARCH: kernel-text-rx]（os/kernel/src/lib.rs:harden_kernel_text）与 [ARCH: mmio-device]（同文件 Step 2b）只在代码与注释里出现，02-design.v4 与正文未登记；若它们属 02 轴则需文档、设计、代码三处一致，若不属则应由对应篇目登记。
- 减法棘轮: 本轮材料里没有 ## SUBTRACTION-TABLE（它由 design-review 单元产出）；我按代码集手工清点的新增抽象为 HugePages、PageSize、PageSupport、BootPageSupport、HigherHalf、BootWindows、BootAlloc、PreparedJump、PlacementPool、SelfBootParams，设计正文未逐项给教学概念账。
- 回读: 02-design.v4 全文 66 行、body-ch12 全文 605 行与代码集 12 个文件全部读完；五处 verdict 位置都有对应内容。

SUBAGENT WORK END
