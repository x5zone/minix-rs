# 03-kmain-cstart — 知识范围

- **本篇主线**：
  - ML-1: `cstart` 的初始化前置：先由 `prot_init` 重建保护结构（GDT/IDT/TSS）与页表/选择器，再按来源、所有权与顺序约束初始化内核。
  - ML-2: `env_get` 到 `kinfo_t` 的变量填充链与 `nr_procs`/`nr_tasks` 常量赋值（区分环境键与常量）。
  - ML-3: `kmain`/`cstart` 路径如何消费 01 已收敛的交接状态；三条入口的收敛模型归 10 篇，不在本篇重述。
- **rerank 来源**：`rewrite-notes/01-stage-kernel/doc_rerank_HY4.md`
- **纳入范围**：Ch1 初始化模型；Ch2 的 C 侧 `cstart`/`main.c` 事实；Ch3 Rust 设计；Ch4 实现；Ch5 测试；Ch6 诊断；Ch7 参见。
- **排除范围**：`kmain` 入口之前的交接状态与三条入口收敛归 01/10 篇（三条入口收敛模型归 10 篇）；`cstart` 之前的 `kmain` 接收侧动作（`local_cbi`/`kmess` 复制、`boot_procs` 覆盖、板号缺省）归 01 篇；镜像四时刻与进入高半的完整机制归 02 篇；`cstart` 后半段（`init_clock`/`intr_init`/`arch_init`）归 05 篇；调度/IPC 归 10/11/12 篇；失败对照只在 Ch3。
- **越界检查**：本篇不重复 02 篇的镜像布局与高半进入；与 01/02 共享 `main.c:kmain`、与 05 分 `cstart` 前后半段——边界成立理由：01 只认领交接接收，03 认领 `cstart` 前半段与保护结构，后半段归 05，推进细节归 06/08/10；三架构对照点明「实现各异、语义同一」。
- **可核对锚点**：`minix3/minix/kernel/main.c:cstart`（交接后初始化入口、`env_get` 汇聚与 `prot_init` 保护结构重建）、
  `minix3/minix/kernel/main.c:kmain`（`cstart` 调用入口）、`minix3/minix/kernel/arch/i386/protect.c:prot_init`（保护结构重建）——行号不手写。
