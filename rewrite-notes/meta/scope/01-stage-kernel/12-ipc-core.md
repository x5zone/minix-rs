# 12-ipc-core — 知识范围

- **本篇主线**：
  - ML-1: 无共享内存的消息交换；六原语与两条规则；端点即地址的通信身份前提。
  - ML-2: C 侧 `do_ipc` 分派、`deadlock` 环等待检测与 XOR 豁免、`mini_send`/`mini_receive` 三级匹配、`mini_notify`、SENDA 三方函数、delivermsg 延迟拷贝。
  - ML-3: Rust 侧 `IpcEngine` 侵入式 FIFO 零堆中转、`detect_deadlock` 结构化返回、send/receive/notify 形状差异与 `IpcOutcome`、拷贝边界与处置表。
- **rerank 来源**：`rewrite-notes/01-stage-kernel/doc_rerank_HY4.md`
- **纳入范围**：Ch1 概述；Ch2 的 C IPC 时序；Ch3 五条设计决策与处置表；Ch4 实现详解；Ch5 测试；Ch6 诊断；Ch7 参见。
- **排除范围**：交接结构归 01 篇；高半进入归 02 篇；保护结构归 03 篇；平台描述符归 04 篇；时钟/中断归 05 篇；进程表归 06 篇；跨空间页表归 07 篇；启动收尾归 08 篇；VM 协议归 09 篇；切用户归 10 篇；调度原语归 11 篇；系统调用分派归 13 篇。
- **越界检查**：本篇停在消息交付与通知，不展开系统调用分发表与用户态 IPC 语义；三架构对照点明「实现各异、语义同一」。
