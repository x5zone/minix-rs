# 11-scheduling-primitives — 知识范围

- **本篇主线**：
  - ML-1: 核心不变量「在队列里 ⇔ 可运行」；16 条优先级链挂在每颗 CPU 上；量子耗尽的两条分支。
  - ML-2: C 侧 `enqueue`/`enqueue_head`、`dequeue`/`pick_proc`、`proc_no_time`/`notify_scheduler`/`sched_proc` 四原语与两策略面。
  - ML-3: Rust 侧机制/策略显式拆分、量子耗尽两分支的形态与判据核对、per-CPU 队列与 PREEMPTIBLE 置位面现状。
- **rerank 来源**：`rewrite-notes/01-stage-kernel/doc_rerank_HY4.md`
- **纳入范围**：Ch1 概述；Ch2 的 C 四原语与策略面；Ch3 设计决策与处置表；Ch4 实现详解；Ch5 测试；Ch6 诊断；Ch7 参见。
- **排除范围**：交接结构归 01 篇；高半进入归 02 篇；保护结构归 03 篇；平台描述符归 04 篇；时钟/中断归 05 篇；进程表归 06 篇；跨空间页表归 07 篇；启动收尾归 08 篇；VM 协议归 09 篇；切用户归 10 篇；IPC 归 12 篇。
- **越界检查**：本篇停在调度原语与不变量，不展开调度策略的效果评估与真实工作负载；三架构对照点明「实现各异、语义同一」。
