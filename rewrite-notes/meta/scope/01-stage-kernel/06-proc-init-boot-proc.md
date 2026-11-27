# 06-proc-init-boot-proc — 知识范围

- **本篇主线**：
  - ML-1: 两张编译期定容表（261 进程槽 / 64 特权槽）与 16 位状态位的结构与索引关系，零堆启动的三层约束。
  - ML-2: C 侧 `struct proc`/`struct priv` 字段、`p_rts_flags` 逐位、17 项 boot image 清单、`proc_init` 清表、boot 循环 12 动作、`arch_boot_proc` 与 VM ELF 装载。
  - ML-3: Rust 侧两张表的类型化重建（`ProcKind`/`EntrySpec`/`KProcess`/`KPriv`）、权限模板、RTS/MF 位图、CPU 上下文 trait、FPU 策略与错误模型。
- **rerank 来源**：`rewrite-notes/01-stage-kernel/doc_rerank_HY4.md`
- **纳入范围**：Ch1 概述；Ch2 的 C 侧存储/字段/位表/boot image/初始化流程；Ch3 设计决策；Ch4 实现详解；Ch5 测试；Ch6 诊断；Ch7 参见。
- **排除范围**：`kmain` 分段归 03 篇；平台描述符归 04 篇；时钟与中断建立归 05 篇；启动收尾与切用户归 08 篇；调度队列与 `pick_proc` 归 11 篇；IPC 消息归 12 篇；FPU 运行时保存归 31 篇。
- **越界检查**：本篇停在「进程就位但暂停」，不展开调度/IPC/用户态运行时；三架构对照点明「实现各异、语义同一」；`[ARCH: K-2/K-4]` 三处一致。
