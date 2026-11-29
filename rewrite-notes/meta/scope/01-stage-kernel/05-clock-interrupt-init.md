# 05-clock-interrupt-init — 知识范围

- **本篇主线**：
  - ML-1: 03 篇之后仍缺的三样东西（软件时钟状态、已知屏蔽态的中断控制器、架构杂项）与 `cstart` 三行调用的次序。
  - ML-2: C 侧 `init_clock` 纯软件、`intr_init` 的十次 `outb`、`arch_init` 六件事与 `system_hz` 依赖、持久 tick 源 `boot_cpu_init_timer` 的三段与位置。
  - ML-3: Rust 侧八条设计决策（ClockArch / DEFAULT_HZ / InterruptRouter+PerCpuInterruptUnit / IRQ_MANAGER / ArchInit 阶段 trait / 内存裁剪不进 ArchInit / 三段分离 / 三架构差异与三档术语）。
- **rerank 来源**：`rewrite-notes/01-stage-kernel/doc_rerank_HY4.md`
- **纳入范围**：Ch1 概述；Ch2 的 C 侧三行调用、时钟/控制器/架构/定时器事实；Ch3 八条设计取舍；Ch4 实现详解；Ch5 测试；Ch6 诊断；Ch7 参见。
- **排除范围**：交接结构与内存记账归 01 篇；高半地址与恒等窗口归 02 篇；保护结构与 `cstart` 前半段归 03 篇；平台描述符归 04 篇；tick 到达后的分发与 claim/complete 归 14 篇；启动收尾归 08 篇。
- **越界检查**：本篇停在「时钟与中断建立、放行一条线」；三架构对照点明「实现各异、语义同一」；`[ARCH: K-1/K-2/K-3]` 三处一致标在文档/设计/代码。
- **可核对锚点**：`minix3/minix/kernel/main.c:kmain`（`init_clock`/`intr_init`/`arch_init` 三行调用的次序）、
  `os/kernel/src/clock.rs:test_clock_irq_handler_delivers_alarm_notification`（时钟中断递送闹钟通知的具名断言）、
  `os/kernel/src/irq_manager.rs:register_hook_at_slot`（首个处理者注册时放行 IRQ 的落点）——
  行号由工具派生，不手写。
