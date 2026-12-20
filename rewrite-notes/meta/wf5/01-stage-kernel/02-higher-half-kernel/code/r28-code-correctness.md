<!-- wf5 {"body_sha": "b6461d2a8b78978a41bd00b880da42a64285b1bb574b1c849eec3cebe8c770c6", "commit": "704fc84d3e7bb7637b3a74bf679576c36f90d828", "dispatch": "ses_wf502highecode28codec7bbcf830f15a", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r28-b99be165/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r28-b99be165/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r28", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）
反例: §Ch2.J1（os/kernel-image/{x86_64,aarch64,riscv64}.ld）— 试构造“某段平移偏离同组”的反例：只要任一段把 AT(ADDR(sec) − BASE) 改成 AT(_kern_phys_base)，该段 vaddr−paddr 就与同组其余段不同，check-layout L4 的逐段比较会红；当前三份脚本的全部 PT_LOAD 平移一致，未构造出反例。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch1. 核心抽象 OK — §Ch1. 核心抽象, body-ch12:§1.1, fact:fact#F3
- §Ch2. 四条不变量 OK — §Ch2. 四条不变量, fact:fact#F1, fact:fact#F4, body-ch12:§2.4
- §Ch3. 决策清单 OK — §Ch3. 决策清单, body-ch12:§2.2A 两段式布局：unpaged 段与高半段, fact:fact#F1
- §Ch4. 衔接声明 OK — §Ch4. 衔接声明, body-ch12:§1.3, body-ch12:§2.5

## Probes
- CE-01: PASS — evidence: 表：failures=[]（代码集 12 个 os/**/*.rs 文件；warnings 仅 CE-02/CE-05/CE-06/CE-08，均为 REPORT 级，非失败）
- 范围疑问: os/kernel-image/src/gates.rs:boot_table_addr_ok 未拒绝 pa == 0；若 /chosen 的 opensbi,boot-file-table 为 0 且 memmap 含物理 0，table_magic_ok 会对空指针做 read_volatile（UB）。本设计未认领该符号，留给后续篇目。
- 范围疑问: os/kernel/src/lib.rs:account_interrupt_stop_with 与 clock.rs:decrement_quantum_in_with_delta 用 smp.bsp_cpu_id() 取 TSC 基线；AP 上中断记账会落到 BSP 的 CpuLocal。SMP 下是否正确留给后续篇目。
- 回读: 必读 27 项全部读到文件末尾；三份 .ld 的 PT_LOAD 平移、check-layout L0–L10 与 CI 腿均已对照。

SUBAGENT WORK END
