<!-- wf5 {"body_sha": "0ff3699d9010988b0ab66c008822780af297e93256f4d49d59c3e30c0b7a35da", "commit": "b7bdfdc903f791344b9f95530aa394cd4c616137", "dispatch": "ses_wf502highecode10codece0ef35218b0e", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r10-732e24e3/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r10-732e24e3/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r10", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OPEN — F-867bca7c7a4a
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OPEN — F-bd8404c798cc
- §Ch1. 核心抽象 OK — 对照 §02-design.v4、body-ch12:§1.1：四时刻模型（链接、装载、映射、进入）与正文一致，本章只作索引、不重复按时刻切分的表。
- §Ch2. 四条不变量 OK — 对照 §02-design.v4、fact:fact#F1、fact:fact#F3、body-ch12:§1.2：J1–J4 与代码一致（三份生产镜像的 PT_LOAD 为单一 vaddr−paddr 组；Step1/2/2b(仅 aarch64)/2c/3 的次序；.ld 的 2 MiB 收口与 L5/L7/L9/L10 断言；栈顶由 kern_virt_base+kern_size 派生）。
- §Ch3. 决策清单 RESOLVED — F-69af35a171d2 — "Rust 的 `segment_iter` 对所有 `PT_LOAD` 无条件 yield"
- §Ch4. 衔接声明 OK — 对照 §02-design.v4、fact:fact#F3、body-ch12:§1.3：pre_init 五步/取参分工、head.S 两跳、L0–L10 权威清单归属与 check-layout.sh 的 CI 证据口径均与代码一致（run_all.sh 不调用该脚本，kernel-layout-assertions 腿执行 all）。

## Probes
- CE-01: PASS — evidence: 表：failures 为空、freeze_failures 为空（代码集 13 个 os/**/*.rs；warnings 仅 CE-02/CE-05/CE-06/CE-08）
- CE-03: PASS — evidence: 表：failures 为空（无硬件机制泄漏到通用层的失败项）
- CE-04: PASS — evidence: 表：failures 为空（无 Rc/RefCell 跨 CPU 的失败项）
- 反例: os/kernel-image/check-layout.sh:check_arch 的 L9 对 x86_64 恒判 PASS 后 return，跨距上界只剩 x86_64.ld 的 ASSERT 兜底；删掉该 ASSERT，x86_64 形态的 J2 跨距判据即完全空转。
- 未结项: F-867bca7c7a4a 与 F-bd8404c798cc 仍成立——bootface.rs 的 A1 引用与 .ld 手写行号已清，但 os/kernel/src/lib.rs 的 init_proc_and_boot 注释仍引失效的 x86_64/paging.rs:383/399（walk_alloc 的巨页拒绝在两个 AlreadyMapped 分支），且代码集仍含 FIXLOG #115、Old bug (P0, pinned by the retrospective audit of 2026-10-01)、Review fix (P1)、PD22S2E、C2D-A64SGI、M6、gh53/58 与多段修复史；状态行「已清代码集陈旧痕迹」因此不成立。

SUBAGENT WORK END
