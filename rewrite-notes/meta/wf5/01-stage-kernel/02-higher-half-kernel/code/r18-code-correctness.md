<!-- wf5 {"body_sha": "b3533e68d81fd997a3f1e9db94c6c1e555feca51499a52635a1f01a609451bb8", "commit": "44e3ebf470c4c12c463755f99dd788fb873cac5c", "dispatch": "ses_wf502highecode18codec57e3d25ea0ea", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r18-374d529c/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r18-374d529c/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r18", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — os/arch/src/lib.rs 的 kernel_identity_mmio_regions 文档括注写「QEMU virt PLIC (2 MiB window)」，而同一文件的 PLIC_WINDOW_LEN 被 const 断言钉为 0x40_0000（4 MiB，PLIC_RESOURCE_LEN = 0x24_0000），读者会按 2 MiB 估算 Step 1 的设备片范围。 — 把括注改为 4 MiB（或「按 2 MiB 片上取整后的 4 MiB 窗口」）。
- [P3] §Ch2. 四条不变量 — os/arch/src/lib.rs 的 `const _: () = assert!(UART_PAGE_BASE == 0x1000_0000);` 是自证恒真式（左侧就是同文件刚定义的同值常量），不提供任何约束，形似检查却永远通过。 — 删除该断言，或改为与平台 UART 基址常量比较而不是与自身字面量比较。
- [P3] §Ch2. 四条不变量 — os/kernel-image/src/main.rs 的 aarch64 `_start` 用 32 位独占对 `ldaxr w11` / `stlxr w12, w10` 写 `AtomicU64` 的 BOOT_HART_ELECTED，而内核侧 elected_bsp_hw_id 用 64 位 Acquire 读；宽度不一致，一旦该槽高 32 位非零（当前在 .data 中初始化为 0），胜者写入会保留旧高位、读者会读到错误 hart id。 — 改成 64 位独占对：`ldaxr x11`、`cbnz x11`、`stlxr w12, x10`。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — 依据: body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, fact:fact#F3, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 依据: fact:fact#F4, body-ch12:§2.2, body-ch12:§2.3
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, body-ch12:§2.5

## Probes
- CE-01: PASS — evidence: 表：代码集 13 个 os/**/*.rs 文件；failures 为空、freeze_failures 为空（warnings: CE-02, CE-05, CE-06, CE-08）
- 反例: os/kernel-image/src/main.rs:_start（aarch64）——32 位 ldaxr/stlxr 写 64 位 AtomicU64 BOOT_HART_ELECTED，与 os/kernel/src/lib.rs:elected_bsp_hw_id 的 64 位 Acquire 读宽度不一致；已核对 BOOT_HART_ELECTED 定义在 .data、初始值 0，故当前无错误结果。
- 范围疑问: os/kernel/src/clock.rs:decrement_quantum_in_with_delta 取 smp.bsp_cpu_id() 的 TSC 基线，AP 上中断记账会落到 BSP 的 proc_ptr 与基线；该文件不在本篇代码集，只记录不判。

SUBAGENT WORK END
