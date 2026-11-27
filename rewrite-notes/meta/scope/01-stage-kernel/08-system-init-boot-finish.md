# 08-system-init-boot-finish — 知识范围

- **本篇主线**：
  - ML-1: 启动收尾翻转的三个开关与 `kmain` 尾段十二拍；交接时刻谁是唯一站着的人。
  - ML-2: C 侧 `system_init` 三段装配、`kernel_may_alloc` 窗口的开/用/关、`bsp_finish_booting` 十二拍、`smp_init` 位次与单核降级。
  - ML-3: Rust 侧分发表编译期穷尽、Phase A–F 重排、两个全局、bsp_finish_booting 参数化与前置钩子、bootstrap 内存扣减账与处置表。
- **rerank 来源**：`rewrite-notes/01-stage-kernel/doc_rerank_HY4.md`
- **纳入范围**：Ch1 概述；Ch2 的 C 侧收尾时序；Ch3 六条设计决策与处置表；Ch4 实现详解；Ch5 测试；Ch6 诊断；Ch7 参见。
- **排除范围**：交接结构与内存记账归 01 篇；高半进入归 02 篇；保护结构归 03 篇；平台描述符归 04 篇；时钟/中断归 05 篇；进程表与 boot 进程归 06 篇；跨空间页表归 07 篇；用户态切换后的运行时归 10 篇。
- **越界检查**：本篇停在「切到用户态之前」；三架构对照点明「实现各异、语义同一」；不把启动期扣减账写成运行期分配器。
