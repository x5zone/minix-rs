<!-- wf5 {"body_sha": "097b1f2c00e2dc1c46317bb4b2feaf91c56b65ce23f8b332f2ca43078e9da87d", "commit": "9d0127740548c73f20eaaeb07649e8cd63dbc1a9", "dispatch": "ses_wf502highecode25codec8294b563c2d1", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r25-3dfdd325/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r25-3dfdd325/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r25", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P2] §Ch3. 决策清单 — M-2 写「三份脚本的差异只在基址常量、收段/丢弃清单与 `OUTPUT_ARCH`」，但首段 VMA 约定也不同：`os/kernel-image/x86_64.ld:29` 的位置计数器从 `KERNEL_HIGH_BASE + KERNEL_PHYS_BASE` 起、各段 `AT()` 一律减 `KERNEL_HIGH_BASE`，而 `os/kernel-image/aarch64.ld:37` / `os/kernel-image/riscv64.ld:38` 从 `KERNEL_VIRT_BASE` 起、`AT()` 为 `ADDR − KERNEL_VIRT_BASE + KERNEL_PHYS_BASE`，`os/kernel-image/check-layout.sh:107-109` 明写 plus_phys 与 virt 两种约定、`:115-117` 按架构取用，两份 ASSERT 表达式也随约定变形；照此清单做模板合并时只换基址常量，x86_64 的首段 VMA 或 LMA 会算错 2 MiB（L3b/L3c/L4 与 ASSERT 失配）。最小修法：把「基址常量」改成「基址常量及其 VMA 约定（x86_64 首段含物理基址，aarch64/riscv64 不含）」。依据: §02-design.v4, §Ch1. 核心抽象

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — §02-design.v4, §Ch1. 核心抽象
- §Ch2. 四条不变量 OK — §02-design.v4, §Ch1. 核心抽象
- §Ch3. 决策清单 OPEN — 依据: §02-design.v4, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — §02-design.v4, §Ch1. 核心抽象

## Probes

- CE-01: PASS — evidence: 表：failures 为空；warnings 为 CE-02/CE-05/CE-06/CE-08，不含 CE-01
- 反例: Ch2.J1 os/kernel-image/*.ld:PT_LOAD — 反例尝试：未显式收段的孤儿输入节若继承相邻段的 LMA 平移，同一镜像的 vaddr−paddr 会出现第二组；核对结果：三份脚本显式收齐 .ltext/.ap_early_entry/.sdata/.sbss 等节，且 check-layout.sh 的 L4 对全部 PT_LOAD 逐段比较平移，未构成 finding。

SUBAGENT WORK END
