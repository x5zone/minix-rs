# 02-higher-half-kernel — 知识范围

- **本篇主线**：
  - ML-1: 同一份内核镜像在链接、装载、运行期映射、跳入 kmain 四个时刻以四种身份出现，靠什么机制不脱节。
  - ML-2: 链接期符号值与装载期物理摆放如何对账（`PT_LOAD`、`p_vaddr`/`p_paddr`、镜像尾与栈）。
  - ML-3: 运行期地址可用性（恒等映射、高半）如何建立，以及进入高半的控制流；Direct Map 归 07 篇（`07-cross-space-init`），本篇只在接缝给指针。
- **rerank 来源**：`rewrite-notes/01-stage-kernel/doc_rerank_HY4.md`
- **纳入范围**：Ch1 镜像四时刻模型；Ch2 的 C 侧链接布局与装载事实；Ch3 的 Rust 设计决策；Ch4 实现详解；Ch5 测试；Ch6 诊断；Ch7 参见。
  可核对锚点：`minix3/minix/kernel/main.c:kmain`、`minix3/minix/kernel/arch/i386/head.S:multiboot_init`、`minix3/minix/kernel/arch/i386/pre_init.c:pre_init`。三条主线必须能从这 3 个 C 符号的 4 个时刻追溯；不得把 01 篇的交接载荷机制纳入本篇。
- **排除范围**：交接载荷（`KernelInfo`、内存账、bootstrap 资源、发送侧）的完整机制归 01 篇，本篇只在接缝给指针；进程/调度/IPC 归后续篇（`06-proc-init-boot-proc`、`10-switch-to-user`、`11-scheduling-primitives`、`12-ipc-core` 等，按 rerank 篇目）。
- **越界检查**：本篇不重复 01 篇的交接理论；失败对照只在 Ch3；三架构差异点明「实现各异、语义同一」。
