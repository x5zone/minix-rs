<!-- wf5 {"body_sha": "5f046685fe1a3004f4903cd0c1d08b277b4cee64602a00547cf622d0144400f5", "commit": "475b7f49cffcfb0ef97922c520a0b7ca8bd87ba3", "dispatch": "ses_wf502highecode16codecc96fe287bbff", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r16-354435eb/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r16-354435eb/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r16", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — `HigherHalf::jump_to_kmain` 的 Safety 前置条件写「`kinfo` pointer is valid and accessible at high address」，而 riscv64 实现的 SAFETY 注释与 `kmain` 的别名检查都承认 direct-core 腿传入的是物理视图别名（`os/kernel/src/arch/riscv64/higher_half.rs` 的 `impl HigherHalf for Riscv64HigherHalf`；`os/kernel/src/lib.rs:kmain`），同一契约两处说法相反。 — 把 trait 那条改成「`kinfo` 在当前执行视图有效可访问（高半地址，或 direct-core 腿的恒等映射物理别名）」。 — 依据: body-ch12:§2.3

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — fact:pre, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§1, body-ch12:§2
- §Ch1. 核心抽象 OK — body-ch12:§1, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§1.2, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.4
- §Ch4. 衔接声明 OK — body-ch12:§1.3, body-ch12:§2.2A 两段式布局：unpaged 段与高半段, body-ch12:§2.5, body-ch12:§2.8

## Probes
- CE-01: PASS — evidence: 表：failures 为空，CE-01 未列于 warnings
- 反例: §Ch2/J3 — 试构造的最强反例是 Step 1 恒等映射与 Step 2 内核映射次序颠倒（C 的 pg_identity 会覆盖 pg_mapkernel 写的条目）；Rust 侧 build_bootstrap_root_and_enable 固定 Step1→Step2→Step2b→Step2c→Step3，且恒等窗口与内核高半落在不同 VA 区，重叠条目只会以相同标志重写，构造不出具体错误后果。
- 覆核: 三份 target release kernel 的 readelf/nm 实测（x86_64/aarch64/riscv64）：每个 PT_LOAD 的 vaddr−paddr 全等；末段 VMA+memsz−首段 VMA 均为 0x400000（= bootface_common::KERN_SIZE，2 MiB 对齐）；kernel_boot_stack_top 落在末段内且栈跨 0x10000；entry 等于首段 VMA。
- 覆核: 三份产物的 .rodata 都是独立 PF_R-only PT_LOAD，支持 M-3「segment_iter 必须产出全部 PT_LOAD」；check-layout.sh 的 L0–L10 清单与 CI 的 kernel-layout-assertions 腿（.github/workflows/kernel-tests.yml）和 Ch4 的说明一致。
- 未读懂处: （无）

SUBAGENT WORK END
