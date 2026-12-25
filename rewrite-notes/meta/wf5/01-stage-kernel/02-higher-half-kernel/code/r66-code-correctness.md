<!-- wf5 {"body_sha": "562ca9dee065ffdf8e0e84385e4b3218d9447ea247e014b36f3a7095c9eaab1d", "commit": "849e40ff15a0c2d08ddaa2743f30b615b8242be9", "dispatch": "ses_wf502highecode66codec663b32da3ed6", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r66-f1dd3f8b/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r66-f1dd3f8b/inputs/body-ch12-6b123ce0.md": 1.0}, "role": "code-correctness", "round": "r66", "rules": "bd09d2a4b7ff84ca", "unit": "code", "upstream": {"body-ch12": "6b123ce08d0fdcdd5e581d07551e318c6b40f058a0bc995a1758b8a055275225", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P1] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — `os/kernel-image/src/main.rs` 的 riscv64 直接引导 `_start` 用无条件 `amoswap.d.aq` 选举 hart：落选 hart 在 `bnez t2, park` 跳走前已把 `BOOT_HART_ELECTED` 改成自己的 `hartid+1`，首个胜者的记录被后续落选者覆盖，多 hart 进入 `_start` 时 `elected_bsp_hw_id`/`smp_init` 会把停驻的落选 hart 误当 BSP，使 `init_smp_state`/`init_protection` 的每 CPU 槽位、ptproc 与掩码绑到未运行内核的 CPU — 最小修法：改为与 aarch64 `ldaxr/stlxr` 同形的 `lr.d.aq`/`sc.d.rl` 重试循环，仅当旧值为 0 时写入 `hartid+1`，看到非零旧值直接跳 `park` 且不写 — 依据: §Ch2. 四条不变量, §Ch3. 决策清单

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OPEN — 依据: §Ch2. 四条不变量, §Ch3. 决策清单
- §Ch1. 核心抽象 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量
- §Ch2. 四条不变量 OK — fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§1.2, body-ch12:§2.1, body-ch12:§2.3, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.3, body-ch12:§2.4, body-ch12:§2.5, body-ch12:§2.7, body-ch12:§2.8
- §Ch4. 衔接声明 RESOLVED — F-5768c9201a8c — "`store_kernel_info` 的落地路径在创建任何 `&mut` 之前用原始指针比较源与各存储的地址，同址时整段跳过"

## Probes
CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs 文件；failures: []；warnings: CE-02, CE-05, CE-06, CE-08；freeze_failures: []
反例: os/kernel-image/src/main.rs:_start 的 riscv64 hart 选举用 amoswap，落选者会覆盖 BOOT_HART_ELECTED（已作为上面的 P1 finding 记录）
回读: 已核对设计各节与三份 .ld、bootface_common、gates、higher_half、boot_alloc、kernel_info、minix-elf 及 land_and_store 原始指针路径

SUBAGENT WORK END
