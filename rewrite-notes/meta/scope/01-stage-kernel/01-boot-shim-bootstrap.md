# 01-boot-shim-bootstrap — 知识范围

- **本篇主线**：
  - ML-1: 引导器交给内核的载荷（`kinfo_t`、`boot_image`、`kmess`）——`kmain` 在入口
    用 `memcpy(&kinfo, local_cbi, sizeof(kinfo))` 接收，`kinfo.boot_procs` 与
    `image` 同形。
  - ML-2: 交接成立的四条不变量：
    1. `local_cbi` 在 `kmain` 入口先整体复制到全局 `kinfo`，之后才允许使用；
    2. `kinfo.boot_procs` 与 `image` 的 `sizeof` 必须相等（`assert`）；
    3. `cstart` 必须在 `kmain` 的复制之后、`main` 初始化之前运行；
    4. 引导参数/环境字符串可缺省，接收侧必须能处理缺省值（`env_get` 返回 NULL）。
  - ML-3: 五条生产路径（两条 UEFI 链、riscv64 U-Boot shim、riscv64 `bootface`、
    aarch64 `bootface_a64`）如何收敛到同一份 `kinfo_t`/`boot_image` 交接状态。
- **rerank 来源**：`rewrite-notes/01-stage-kernel/doc_rerank_HY4.md`
- **纳入范围**：Ch1 的交接理论与本质建模；Ch2 的 C 侧接收契约
  （`main.c:kmain` 的 `memcpy`/`assert` 与 `param.h:kinfo_t`）。
- **排除范围**：`cstart` 中 `env_get` 键到 `kinfo`/`kuserinfo` 的逐项填充归 03 篇
  （`03-kmain-cstart`）；链接布局、ELF 摆放、进入高半归 02 篇；Rust 设计结论归 Ch3。
- **越界检查**：本篇只把 `cstart` 当作“接收后初始化”的下游边界，不展开其内部；
  不提前给 Ch3 设计取舍；失败对照只在 Ch3。
- **可核对锚点**：`minix3/minix/kernel/main.c:kmain`（接收 `local_cbi` 与
  `boot_procs` 复制）、`minix3/minix/include/minix/param.h:kinfo_t`（载荷形状）。
