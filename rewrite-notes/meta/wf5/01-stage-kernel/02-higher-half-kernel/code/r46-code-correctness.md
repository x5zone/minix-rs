<!-- wf5 {"body_sha": "f6c2cf1dc7ea867de206fd4f2cd67bee264f610648bbd7af94e7649deb4e24e8", "commit": "9390a30a5472ff4055ae698103ebc49589e54ba9", "dispatch": "ses_wf502highecode46codec76e80de61336", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r46-6e611bdc/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r46-6e611bdc/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r46", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — 窗口校验段称 `build_bootstrap_root_and_enable` 在 `BootWindows::check(phys_addr_limit)` 之后「直接读 `as_slice()`」，但 `BootWindows` 只暴露 `windows()`（`os/kernel/src/lib.rs:BootWindows::windows` 返回 `ranges[..len].iter().flatten()`），仓库里没有 `as_slice`；读者按名检索找不到该调用，且与本设计后文「`windows()` 以 `iter().flatten()` 只暴露已登记窗口」自相矛盾。 — 把 `as_slice()` 改为 `windows()`，或删去调用名只保留「随后直接读已登记窗口」。 — 依据: §02-design.v4

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — fact:fact#F1, body-ch12:§2.4
- §Ch1. 核心抽象 OK — body-ch12:§1.1
- §Ch2. 四条不变量 OK — fact:fact#F1, body-ch12:§1.2, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F4, body-ch12:§2.2, body-ch12:§2.2A
- §Ch4. 衔接声明 OK — body-ch12:§1.3, body-ch12:§2.5

## Probes
- CE-01: PASS — evidence: 表：failures 为空；CE-01 不在 warnings（warnings 只有 CE-02/CE-05/CE-06/CE-08）
- 反例: os/kernel/src/lib.rs:BootWindows::windows — 假设未初始化槽会被迭代器暴露；实际 ranges[..len] 先截断、iter().flatten() 再丢弃 None，未登记槽不可见
- 回读: os/kernel-image 的三份 .ld 与 os/target 下已构建 ELF 的 readelf 段表逐段核对：vaddr−paddr 均为单组相等，末段 VMA+memsz−首段 VMA 恰好等于 0x400000
- 范围疑问: os/kernel/src/lib.rs:account_interrupt_stop_with 与其下游 os/kernel/src/clock.rs:decrement_quantum_in_with_delta 都取 smp.bsp_cpu_id() 的 TSC 基线；在 AP 上结算中断时可能记到 BSP 的当前进程。02 设计未认领该符号，交 10-switch-to-user / 16-smp 判定

SUBAGENT WORK END
