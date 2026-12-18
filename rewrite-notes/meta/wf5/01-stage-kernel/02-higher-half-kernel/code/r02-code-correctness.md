<!-- wf5 {"body_sha": "f7a90a0bca94f19fa975ce278208716bd97a5d67ec7a7186892119aa75ded1f7", "commit": "34b7620530a637d57a808faa07773dbb2d41b70a", "dispatch": "ses_wf502highecode02codec67f06449de60", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/qemu-tests/run_all.sh": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r02-8826f1cf/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r02-8826f1cf/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r02", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — 第 28 行只把 L3c/L4/L5/L9 记作手动检查，但本节 J2 的证据还引用 L7/L10（两者同在 check-layout.sh，同样未被 run_all.sh 或 CI 调用），照原文读会把 L7/L10 当成自动门。 — 最小修法：把该句改成「check-layout.sh 的 L0–L10 都是手动检查」或补入 L7/L10。 — 依据: body-ch12:§2.5

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, fact:fact#F3, body-ch12:§2.4, body-ch12:§2.5
- §Ch1. 核心抽象 OK — 对照: §02-design.v4, §Ch2. 四条不变量, fact:fact#F3, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 对照: §02-design.v4, fact:fact#F1, fact:fact#F3, body-ch12:§1.2, body-ch12:§2.5
- §Ch3. 决策清单 OK — 对照: §02-design.v4, §Ch4. 衔接声明, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §Ch4. 衔接声明 OK — 对照: §02-design.v4, §Ch3. 决策清单, fact:fact#F3, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：failures 为空（代码集 10 个 os/**/*.rs 文件）
- CE 其余: 表 warnings = CE-02/CE-05/CE-06/CE-08，无 failures、无 freeze_failures；语义判定归 design-review，本轮不据此报 finding。
- 反例: §Ch2.J2 / os/kernel-image/aarch64.ld:.bss → __image_end — 若末段 ALIGN(0x200000) 收口缺失，kern_size 不再是 2MiB 的倍数，plan_kernel_mapping 的 layout_satisfies 对 2MiB 回退档失败并报 NoKernelPageSize（os/kernel/src/boot_policy.rs:127）；已核对 x86_64/aarch64/riscv64 三份 .ld 都带 ALIGN(0x200000) 与两条 ASSERT，L5 是这条的宿主判据。
- 回读: J1–J4 的证据锚点、M-1..M-10 的当前落点（AT()/三份 .ld/derive_kern_stack_top/HugePages/resume_additive/HigherHalf/条件 delta/init+resume）、[ARCH] 三处标注与 check-layout.sh 的调用面（run_all.sh/CI 无调用）均已逐一对照。

SUBAGENT WORK END
