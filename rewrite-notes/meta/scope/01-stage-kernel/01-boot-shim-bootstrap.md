# 01-boot-shim-bootstrap — 知识范围

- **本篇主线**：
  - ML-1: 引导器交给内核的三类数据（内存图、引导参数、内核镜像落点）。
  - ML-2: 交接成立的四条不变量。
  - ML-3: 五条生产路径如何收敛到同一份可消费的交接状态。
- **rerank 来源**：`rewrite-notes/01-stage-kernel/doc_rerank_HY4.md`
- **纳入范围**：Ch1 的交接理论与本质建模；Ch2 的 C 侧事实（`main.c`/`cstart` 交接路径）。
  可核对锚点：`minix3/minix/kernel/main.c:cstart` 与 `minix3/minix/kernel/main.c:kmain`——
  所有 3 条主线必须能从这两个 C 符号的 2 段调用路径追溯；不得把链接布局（02 篇）纳入本篇。
- **排除范围**：链接布局、ELF 摆放、运行期映射的完整机制（归 02 篇）；Rust 设计结论（归 Ch3）。
- **越界检查**：本篇不提前给 Ch3 设计取舍；失败对照只在 Ch3 出现。
