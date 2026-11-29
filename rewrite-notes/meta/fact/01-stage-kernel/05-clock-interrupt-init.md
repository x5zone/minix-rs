# 05-clock-interrupt-init — C 源码事实（fact）

> _dims: 准确性优先，不要求文风。锚点路径相对仓库根；行号不手写。

## F1 cstart 的三行调用与次序

- `minix3/minix/kernel/main.c:cstart` 依次调用 `init_clock`、`intr_init`、`arch_init`；三者之间有准备关系，次序不可交换。
- `arch_init` 在 `intr_init` 之后，且 `arch_init` 依赖 `system_hz` 的值。

覆盖: ML-1

## F2 init_clock 只清软件状态

- `minix3/minix/kernel/clock.c:init_clock` 只初始化软件时钟状态，不编程硬件定时器。
- `system_hz` 由配置决定，并有回退路径；持久 tick 源不在此处启动。

覆盖: ML-2

## F3 intr_init 的十次写与全屏蔽

- `minix3/minix/kernel/arch/i386/i8259.c:intr_init` 用十次 `outb` 初始化 8259（源码 12 行），结束状态是全部中断线屏蔽。
- ARM 一侧 `minix3/minix/kernel/arch/earm/bsp/ti/omap_intr.c:intr_init` 是另一种答法。

覆盖: ML-2

## F4 arch_init 六件事

- `minix3/minix/kernel/arch/i386/arch_system.c:arch_init` 做六件事，其中包含 ACPI 表初始化与 APIC 初始化（相邻两步）。
- `minix3/minix/kernel/arch/earm/arch_system.c:arch_init` 是 ARM 一侧的对应物。

覆盖: ML-2

## F5 持久 tick 源不在 cstart

- `minix3/minix/kernel/clock.c:boot_cpu_init_timer` 分三段建立持久 tick 源；APIC 形态另有一段 PIT 校准窗口。
- 它的调用点在 `cstart` 之外，因此「有门可走」与「有源放行」是两个不同阶段。

覆盖: ML-1, ML-2

## F6 C 侧没有可复用的时钟/中断 trait 抽象

- C 的 `init_clock`/`intr_init`/`arch_init` 是三处直接调用，没有统一的能力接口；
  `minix3/minix/kernel/arch/i386/arch_system.c:arch_init` 与
  `minix3/minix/kernel/arch/earm/arch_system.c:arch_init` 是两份各自实现的答法。
- 这是 Rust 侧引入 `ClockArch` / `InterruptRouter` 等 trait 的 C 侧事实依据（外部行为不变，
  属 Rewrite/Refactor，不是新增外部语义）。

覆盖: ML-3
