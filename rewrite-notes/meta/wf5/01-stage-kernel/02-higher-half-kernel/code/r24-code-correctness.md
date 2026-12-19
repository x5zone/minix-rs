<!-- wf5 {"body_sha": "d5c7717a7074f72df3194ce340a8f5b1fcc5809eb0b6cb0453347461151b586f", "commit": "2f70d3743c11c21a53c0e251a484a55f4c06df2f", "dispatch": "ses_wf502highecode24codecc6e6a4170150", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r24-fd0a9d5b/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r24-fd0a9d5b/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r24", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
反例: §Ch2 J2 / os/kernel-image/x86_64.ld:ASSERT(KERN_SIZE) 与 check-layout.sh:L9 — 跨距若是 2 MiB 的倍数但小于 KERN_SIZE（例如 0x200000），三份 .ld 的上界 ASSERT 全部通过，只有 L9 的等值检查会失败；设计已把 L9 与「上界兜底」分开写进 J2 判据，因此这是有意的分工，不构成 finding。
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明（各节逐条对照代码后均成立）
- §Ch1. 核心抽象 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量（四时刻只作索引，J1–J4 表统一放在 Ch2，未重复切分）
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, fact:fact#F3, body-ch12:§2.4, body-ch12:§2.5（J1 的 C 两组/Rust 一组、J2 的 4MB 取整与 2 MiB 收口、J3 的 Step1/2/2b/2c/enable 次序、J4 的三份 asm 与断言，均与代码和正文对得上）
- §Ch3. 决策清单 OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.2A（M-1..M-11 的 C 锚点逐个存在，当前落点符号（derive_kern_stack_top、resume_additive、init/resume_boot_pt_alloc、HugePages、riscv64 条件 delta）逐个解析成功）
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, body-ch12:§2.5（L0–L10 清单覆盖、kernel-layout-assertions CI 腿、run_all.sh 不调用、module_gate 不收 slot 与 ModuleReject 四变体，均与代码一致）

## Probes
- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs 文件；failures: []；CE-01 不在 warnings
- 回读: 三份 .ld 的 AT() 平移与 ASSERT、check-layout.sh 的 L0–L10、boot_alloc 的 init→resume 委托、resume_additive 的单个 landmarks 参数均已对照当前代码复核。
- 未读懂处: 无（必读集全部读完，无遗留疑问）。

SUBAGENT WORK END
