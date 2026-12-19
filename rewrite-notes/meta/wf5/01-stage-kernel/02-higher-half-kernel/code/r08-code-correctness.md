<!-- wf5 {"body_sha": "054c461f3254d202abaeddc5dd0d714415e9fd7944aa4d29ec3b1fe35b4c0be6", "commit": "7491e632e91a30bd5759b8bac3fd2037beec5eb9", "dispatch": "ses_wf502highecode08codec0b7a368243e5", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r08-6aee911c/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r08-6aee911c/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r08", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch3. 决策清单 — M-11 的 delta 列仍写「新增，回应 F-82e25ab2255e」，与本节首句「M-11 扩写，并入 Step 1 的 PDE 标志偏离，回应 F-66dfbb80510e」矛盾，读者无法判断本轮 M-11 是新增还是扩写、对应哪条 finding。最小修法：把 delta 列改为「扩写，并入 Step 1 的 PDE 标志偏离，回应 F-66dfbb80510e」，与首句一致。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单、§Ch4. 衔接声明：全文与代码集、fact、body-ch12 逐条对读，无阻断级不一致
- §Ch1. 核心抽象 OK — 对照 §02-design.v4、body-ch12:§1.1：四时刻模型与 J1–J4 索引一致
- §Ch2. 四条不变量 RESOLVED — F-35ba18e79878 — "`os/arch/src/lib.rs:BOOT_IDENTITY_MAP_END` 的 `[ARCH: minimal boot identity windows / supervisor-only / DEVICE flags]`"
- §Ch3. 决策清单 OK — 对照 fact:fact#F1、fact:fact#F2、fact:fact#F3、fact:fact#F4、body-ch12:§2.1、body-ch12:§2.3、body-ch12:§2.5：M-1..M-11 的当前落点在代码集中逐条存在（另有一条记录级 P3）
- §Ch4. 衔接声明 OK — 边界归属与 check-layout/CI 口径在代码与脚本中成立；对照 body-ch12:§1.3, body-ch12:§2.2A, body-ch12:§2.5

## Probes
- CE-01: PASS — evidence: 表：failures 为空（warnings: CE-02、CE-05、CE-06、CE-08）
- 反例: §Ch2.J1 / os/kernel-image/x86_64.ld:AT() 与 minix3/minix/kernel/arch/i386/kernel.lds:unpaged_* — 尝试证伪「Rust 一组、C 两组」：三份 .ld 的 AT(ADDR−基址) 与首段 VMA=基址+物理基址给出同一平移，C 侧三段 unpaged 无 AT、五段 AT 同减 _kern_offset，仍为两组，未找到反例。

SUBAGENT WORK END
