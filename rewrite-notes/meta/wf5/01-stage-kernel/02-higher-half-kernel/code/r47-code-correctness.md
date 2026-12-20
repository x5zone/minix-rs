<!-- wf5 {"body_sha": "f665f97cb54d24ac33ac1a694638713fdb0c0240159fb6fb2aefc38aff7f1640", "commit": "b3d380ddde68525266acb21f722f463e6a771363", "dispatch": "ses_wf502highecode47codec52c20d0c9fbb", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r47-5a1db738/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r47-5a1db738/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r47", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch3. 决策清单 — [KERN_VIRT_BASE](os/kernel-image/aarch64.ld) 头注称「kernel direct-map window starts at 0xFFFF800000000000 (L0 slot 256)」，而 [KERNEL_DIRECT_MAP_BASE](os/arch/src/arch/direct_map.rs) 是 0xFFFF808000000000（TTBR1 L0 slot 257），读者会把内核镜像窗口当成 Direct Map 基址、据此推算 DM 地址偏差 512 GiB。 — 最小修法：改称 kernel image window（slot 256）并注明 Direct Map 在 0xFFFF808000000000（slot 257）。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — fact:fact#F1, body-ch12:§1.1
- §Ch1. 核心抽象 OK — body-ch12:§1.1, §02-design.v4
- §Ch2. 四条不变量 OK — fact:fact#F3, body-ch12:§2.4
- §Ch3. 决策清单 OK — fact:fact#F1, body-ch12:§2.1
- §Ch4. 衔接声明 OK — body-ch12:§1.3, §02-design.v4

## Probes
- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs 文件，failures 为空
- CE-02: REPORT（警告，语义判定归 design-review）— evidence: 表：warnings 含 CE-02
- CE-03: PASS — evidence: 表：failures 为空，CE-03 不在 warnings
- CE-04: PASS — evidence: 表：failures 为空，CE-04 不在 warnings
- CE-05: REPORT（警告，语义判定归 design-review）— evidence: 表：warnings 含 CE-05
- CE-06: REPORT（警告，语义判定归 design-review）— evidence: 表：warnings 含 CE-06
- CE-07: 表未把它列入 failures 或 warnings，无 FATAL
- CE-08: REPORT（警告，测试语义归 test-audit）— evidence: 表：warnings 含 CE-08
- 反例: os/kernel/src/arch/riscv64/higher_half.rs:jump_to_kmain — 试图构造「resume 腿仍在恒等窗口」使 bltu t3,t4 走 add t1,t2 分支、把已经含 delta 的 la 结果再加一次 delta：但 enter_kernel_image_v1 的跳转 entry 取 report.kern_virt_base，resume 腿入口 PC 恒不低于 kern_virt_base，该反例不成立。

SUBAGENT WORK END
