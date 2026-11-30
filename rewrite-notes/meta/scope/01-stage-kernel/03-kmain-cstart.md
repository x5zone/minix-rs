# 03-kmain-cstart — 知识范围

- **本篇主线**：
  - ML-1: `cstart` 在引导交接后如何按来源、所有权与顺序约束初始化内核。
  - ML-2: 环境变量（`env_get`）到 `KernelInfo`/进程与任务数的填充链。
  - ML-3: `cstart` 如何消费 01 已收敛的交接状态并推进到可调度状态；三条入口的收敛模型归 01，不在本篇重述。
- **rerank 来源**：`rewrite-notes/01-stage-kernel/doc_rerank_HY4.md`
- **纳入范围**：Ch1 初始化模型；Ch2 的 C 侧 `cstart`/`main.c` 事实；Ch3 Rust 设计；Ch4 实现；Ch5 测试；Ch6 诊断；Ch7 参见。
- **排除范围**：`kmain` 入口之前的交接状态与三条入口收敛归 01 篇；镜像四时刻与进入高半的完整机制归 02 篇；调度/IPC 归后续篇；失败对照只在 Ch3。
- **越界检查**：本篇不重复 02 篇的镜像布局与高半进入；三架构对照点明「实现各异、语义同一」。
- **可核对锚点**：`minix3/minix/kernel/main.c:cstart`（交接后初始化入口与 `env_get` 汇聚）、
  `minix3/minix/kernel/main.c:kmain`（保护结构安装入口）——行号由工具派生，不手写。
