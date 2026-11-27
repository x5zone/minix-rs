# 09-vm-boot-protocol — 知识范围

- **本篇主线**：
  - ML-1: 被别人建好地址空间的进程怎样接管内存管理；五步协商与交接页的世界状态清单。
  - ML-2: C 侧 `setcr3`/`SETADDRSPACE` 支点、`exec_bootproc` 装载放行全序、MEMREQ/inhibit/TLB 三族子命令、`init_vm` 的取数与计费。
  - ML-3: Rust 侧一页 `VmBootHandoff` 契约、A1 采纳与 A2 凭证核验、`VmCtlParam` 两段分派并一张 match、SETADDRSPACE 五步重写、恒等窗口一次性清单。
- **rerank 来源**：`rewrite-notes/01-stage-kernel/doc_rerank_HY4.md`
- **纳入范围**：Ch1 概述；Ch2 的 C 协商时序；Ch3 六条设计决策与处置表；Ch4 实现详解；Ch5 测试；Ch6 诊断；Ch7 参见。
- **排除范围**：交接结构与内存记账归 01 篇；高半进入归 02 篇；保护结构归 03 篇；平台描述符归 04 篇；时钟/中断归 05 篇；进程表与 boot 进程归 06 篇；跨空间页表归 07 篇；启动收尾归 08 篇；页表与帧分配器归 02-stage-vm 系列。
- **越界检查**：本篇停在「VM 接过内存管理」，不展开调度、IPC 与用户态服务运行时；`[ARCH: V20-P1-1]` 三处一致。
