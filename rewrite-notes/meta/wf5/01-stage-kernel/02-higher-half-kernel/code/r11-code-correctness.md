<!-- wf5 {"body_sha": "550d7bb0339130664a7877c147e30a38357a0a5dfdda5d5dc5d0b4773daf49f0", "commit": "7e4d3c335fdad3119f85f24eab7ae2c3cc16fcad", "dispatch": "ses_wf502highecode11codec0bbf0827d63d", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r11-40a87f53/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r11-40a87f53/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r11", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P1] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — 代码集注释仍含台账/阶段编号与修复史（`os/kernel/src/lib.rs:kmain_verify` 的 `B-X`、`os/kernel/src/lib.rs:init_clock_and_interrupts` 的 `PD22S2H diag`、`os/kernel/src/lib.rs:init_smp_state` 的 `C2D-A64SGI`、`os/kernel/src/lib.rs:init_proc_and_boot` 的 `B-X (2026-09-09)`、`os/kernel/src/lib.rs:account_process_stop` 的 `FIXLOG #115`），读者没有账本、编号零信息 → 注释不能自解释（承接 F-bd8404c798cc：其列举的五处已清、中文注释已全部改为英文，但该类问题仍在） — 最小修法：删除这些编号与阶段名，改写为一句自解释的英文结论或 `[symbol](path)` 锚点 — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OPEN — F-bd8404c798cc
- §Ch1. 核心抽象 OK — 对照 §02-design.v4、body-ch12:§1.1（四时刻表与符号值/可访问性区分）
- §Ch2. 四条不变量 OK — 对照 §02-design.v4、fact:fact#F1、fact:fact#F4、body-ch12:§1.2（J1–J4 与 C 组数、2 MiB 收口、Step 次序、三份 asm 逐项核对）
- §Ch3. 决策清单 OK — 对照 §02-design.v4、fact:fact#F1、body-ch12:§2.1、body-ch12:§2.4（M-1–M-11 的落点符号与 C 锚点逐个核实）
- §Ch4. 衔接声明 OK — 对照 §02-design.v4、body-ch12:§1.3、body-ch12:§2.5（01/02 边界、L0–L10 清单、module_gate 三个论断均与代码一致）
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） RESOLVED — F-867bca7c7a4a — "状态：DESIGN；轴：02 = 内核镜像；01 = 交接载荷。"

## Probes
- CE-01: PASS — evidence: 表：failures=[]，warnings=[CE-02,CE-05,CE-06,CE-08] 不含 CE-01，freeze_failures=[]
- 反例: os/kernel-image/src/bootface.rs:KERN_SIZE — 若该字面量小于真实镜像跨距，`kern_stack_top`（kern_virt_base+kern_size）会落在 `.bss` 中间并压进栈增长区；我核对了三重守卫一致：`const _: () = assert!(KERN_SIZE == 0x40_0000)`、check-layout.sh L9 的 ELF 跨距对账、三份 `.ld` 的 `ALIGN(0x200000)` 收口。

SUBAGENT WORK END
