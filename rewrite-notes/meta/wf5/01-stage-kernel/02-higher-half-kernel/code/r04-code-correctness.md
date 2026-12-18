<!-- wf5 {"body_sha": "0335673ea5090d7b34fe8a56027d90d7671916ce3bc485c6b97206984239179d", "commit": "6088141713ea5cb1bfe4418ff7311d54ae1b611c", "dispatch": "ses_wf502highecode04codecbcf8f3c26304", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "os/qemu-tests/run_all.sh": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r04-da04ad4f/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r04-da04ad4f/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r04", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, fact:fact#F1, fact:fact#F3, body-ch12:§1.2
- §Ch1. 核心抽象 OK — §Ch2. 四条不变量, body-ch12:§1.1, body-ch12:§2.8
- §Ch2. 四条不变量 OK — fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§1.2, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F1, fact:fact#F2, fact:fact#F3, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.4
- §Ch4. 衔接声明 OK — body-ch12:§1.3, body-ch12:§2.3, body-ch12:§2.4, body-ch12:§2.5

## Probes
- CE-01: PASS — evidence: 表：代码集 11 个 os/**/*.rs 文件；failures=[]，freeze_failures=[]
- 反例: §Ch2.J1（平移一致）— 若任一输出段漏写 AT()，该段 LMA 退化为 VMA，装载器按 p_paddr 把段体写到高半虚拟地址，而页表在该地址只有高半别名，段体落不到内核物理区；check-layout 的 L4 会在「所有 PT_LOAD 的 vaddr−paddr 相同」处报违例。当前 x86_64.ld 每段减 KERNEL_HIGH_BASE，aarch64.ld/riscv64.ld 每段减 KERNEL_VIRT_BASE 再加 KERNEL_PHYS_BASE，未触发

SUBAGENT WORK END
