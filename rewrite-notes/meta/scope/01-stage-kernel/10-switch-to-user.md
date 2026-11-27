# 10-switch-to-user — 知识范围

- **本篇主线**：
  - ML-1: 调度为何不是线程而是汇聚点；三条进入路径与一个出口；C 的五拍循环。
  - ML-2: C 侧 `switch_to_user` 主函数、`idle`/`switch_address_space_idle`、`pick_proc`/`restore_user_context` 的选人与出去。
  - ML-3: Rust 侧汇聚点 `-> !` 与持锁见证、首次分派合并、KCALL_RESUME 循环侧重派、`finish_and_restore` 步骤化与 BKL 释放点、三条恢复通路。
- **rerank 来源**：`rewrite-notes/01-stage-kernel/doc_rerank_HY4.md`
- **纳入范围**：Ch1 概述；Ch2 的 C 循环时序；Ch3 五条设计决策与处置表；Ch4 实现详解；Ch5 测试；Ch6 诊断；Ch7 参见。
- **排除范围**：交接结构归 01 篇；高半进入归 02 篇；保护结构归 03 篇；平台描述符归 04 篇；时钟/中断归 05 篇；进程表与 boot 进程归 06 篇；跨空间页表归 07 篇；启动收尾归 08 篇；VM 启动协议归 09 篇；调度算法归 11 篇；IPC 归 12 篇。
- **越界检查**：本篇停在「切到用户态」；三架构对照点明「实现各异、语义同一」；不展开调度策略与消息流程。
