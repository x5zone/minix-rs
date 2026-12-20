<!-- wf5 {"body_sha": "a324e5dc5485fb92a07be156d0d3ff11739723417a950774144921f450d86793", "commit": "0b5ce85470c22e00f543f1c390f43608fdefe75c", "dispatch": "ses_wf502highecode43codec8874f941b8d7", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r43-872a9e3b/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r43-872a9e3b/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r43", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — `os/kernel/src/boot_alloc.rs` 的 `test_zero_size_region` 上 `#[test]` 连写两次（第 254–255 行），编译测试目标时 rustc 报 `duplicated attribute` 警告，属残留重复。 — 删掉第 255 行那一句 `#[test]`。

反例: os/kernel-image/src/gates.rs:dtb_bounded — 试图用 `dtb_pa + total` 回绕、或让 DTB 与内核镜像区间重叠来绕过该门：回绕被 `checked_add` 直接拒绝，内核区间先 `checked_add` 再按半开区间判交，两种构造都被拒，未能给出反例。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.4
- §Ch1. 核心抽象 OK — 依据: body-ch12:§1.1, §Ch2. 四条不变量
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, fact:fact#F3, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 依据: fact:fact#F2, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2A
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, body-ch12:§2.5, §Ch3. 决策清单

## Probes
- CE-01: PASS — evidence: 表：failures 为空（引擎机械层已跑，本角色未复跑工具）
- CE-03: PASS — evidence: 表：failures 为空
- CE-04: PASS — evidence: 表：failures 为空
- CE-08: REPORT（表） — evidence: 语义判定归 design-review / test-audit，本角色只核代码正确性

SUBAGENT WORK END
