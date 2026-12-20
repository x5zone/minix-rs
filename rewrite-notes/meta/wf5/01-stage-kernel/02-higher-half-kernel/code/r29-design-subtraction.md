<!-- wf5 {"body_sha": "fbe71aac8f003bb6cfd9241729834e3fe71dbf6a271bfa6c3eeb6291c07cf9b3", "commit": "c6804b29b149c6f10422eeb545736e99b8e8eb9c", "dispatch": "ses_wf502highecode29designcc28f335d518", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r29-95158d91/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r29-95158d91/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r29", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

（无）

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1
- §Ch1. 核心抽象 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§1.2, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §Ch3. 决策清单 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5, fact:fact#F4
- §Ch4. 衔接声明 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§1.3

## Probes

- CE-01: PASS — evidence: 表：{"failures": [], "warnings": ["CE-02","CE-05","CE-06","CE-08"], "freeze_failures": []}
- 删法: §Ch3 M-2（os/kernel-image/{x86_64,aarch64,riscv64}.ld）— 三份脚本的共享尾段（boot stack、2 MiB 收口、ASSERT）逐字重复，INCLUDE 一份公共尾段可删二十余行且语义覆盖不减；代价是要同步 check-layout L0 与 linker_scripts_satisfy_boot_alignment_constraints，与 M-2 已否决模板生成的理由同构，故只记 note 不立 finding。核对范围：代码集 12 个 .rs 的 pub trait/impl、Deref 与单行转发族、bool/哨兵残留；HugePages 有 5 个实现、HigherHalf 有 4 个实现，无单实现单导入者 trait。

SUBAGENT WORK END
