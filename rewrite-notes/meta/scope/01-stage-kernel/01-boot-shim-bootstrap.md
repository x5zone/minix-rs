# 01-boot-shim-bootstrap — 知识范围

- **本篇主线**：
  - ML-1: 接收段必须处理的三个对象：`pre_init` 在内核 `.unpaged_bss` 里构建、由
    `local_cbi` 指向的 `kinfo_t` 暂存副本（含零值 `boot_procs` 字段、`memmap`、`module_list`、
    `param_buf`）、`pre_init` 在内核 `.unpaged_bss` 里构建的 `kmessages`/`kmess`
    暂存（`cbi->kmess` 指向它；`kmain` 第二次复制到 `.usermapped` 最终 `kmess`）、
    kernel 的 `image[]`（`table.c` 定义；`kmain` 用
    `memcpy(kinfo.boot_procs, image, ...)` 覆盖全局 `kinfo.boot_procs`（复制来的零值；唯一来源是 `minix3/minix/kernel/table.c:image`，不是 loader 载荷））。
    `image[]` 不是 loader 载荷；`kmessages`/`kmess` 也不是 loader 载荷（`kmess` 是 `kmessages` 的宏别名）；
    `param_buf` 由 `pre_init` 写。
  - ML-2: 交接成立的四条不变量：
    1. `local_cbi` 在 `kmain` 入口先整体复制到全局 `kinfo`，之后才允许使用；
       `local_cbi` 指向的 `kinfo_t` 是 `pre_init` 的暂存副本（指针本身在 `kmain` 栈帧），全局 `kinfo` 是 `.usermapped` 最终副本；
    2. `kinfo.boot_procs` 与 `image` 的 `sizeof` 必须相等（`assert`）；
    3. `cstart` 必须在 `kmain` 的复制之后、`main` 初始化之前运行；
    4. 引导参数的缺省有来源：`board` 键由生产侧 `pre_init` 在交接前写入；`kmain` 的
       `get_board_id_by_name` 只把未知的非空名字映射为 0，NULL 不由 `kmain` 处理
       （ARM 短名缺失或查表为 0 时 `set_machine_id` 发 `svc #00`
       （`POORMANS_FAILURE_NOTIFICATION`），不进入正常交接）。
  - ML-3: 三条生产链（两条 UEFI 链、riscv64 U-Boot shim）与两条直核辅助面
    （riscv64 `bootface`、aarch64 `bootface_a64`，源码自述用于 QEMU `-kernel`
    覆盖测试；具体命名见正文 §3.1.1/§3.6，minix3 C 源不含 UEFI）如何
    收敛到同一份 `kinfo_t`/`boot_image` 交接状态；辅助面不与生产链等量齐观。
- **rerank 来源**：`rewrite-notes/01-stage-kernel/doc_rerank_HY4.md`
- **纳入范围**：Ch1 的交接理论与本质建模；Ch2 的 C 侧接收契约
  （`minix3/minix/kernel/main.c:kmain` 的 `memcpy`/`assert` 与
  `minix3/minix/include/minix/param.h:kinfo_t`）。
- **排除范围**：`cstart` 中 `env_get` 键到 `kinfo`/`kuserinfo` 的逐项填充归 03 篇
  （`03-kmain-cstart`）；链接布局、ELF 摆放、进入高半归 02 篇；Rust 设计结论归 Ch3。
- **锚点补充**：`minix3/minix/kernel/table.c:image`（`boot_image image[NR_BOOT_PROCS]`，17 项）、
  `os/boot-shim/src/main.rs:main`、`os/boot-shim/src/uboot_main.rs:uboot_main`、
  `os/kernel-image/src/bootface.rs:bootface`、`os/kernel-image/src/bootface_a64.rs:bootface_a64`。
- **边界补充**：`image[]` 的 17 项内容与 boot 循环的 12 个动作归 06 篇；本篇自行认领
  循环末 `memcpy(kinfo.boot_procs, image, ...)` 的接收侧复制与唯一来源判定（不展开循环本身），
  避免 01/06 两空白。跨模块契约与线格式的统一视图按 rerank G-13 归
  **待建**的 `32-cross-module-contracts`（当前尚未生成；旧 `32-stack-tracing`
  已归档并入 26），本篇只记「不在此展开」并指名该待建落点，不冒充已存在文档；
  Rust 设计归 Ch3。
- **越界检查**：本篇只把 `cstart` 当作“接收后初始化”的下游边界，不展开其内部；
  不提前给 Ch3 设计取舍；失败对照只在 Ch3。
- **可核对锚点**（汇编文件只记文件级锚点，标签由汇编器定义）：`minix3/minix/kernel/main.c:kmain`（接收 `local_cbi` 与
  `boot_procs` 复制）、`minix3/minix/include/minix/param.h:kinfo_t`（载荷形状）、
  `minix3/minix/kernel/arch/i386/pre_init.c:pre_init`（`return &kinfo`）、
  `minix3/minix/kernel/arch/i386/pre_init.c:get_parameters`（`cbi->kmess = &kmess`；
  不在 `pre_init` 函数体内）、`minix3/minix/kernel/arch/i386/head.S`（标签 `multiboot_init`
  把 `pre_init` 返回值交给 `kmain`；`.S` 标签由汇编器定义，锚点取文件级）、
  `minix3/minix/kernel/arch/i386/kernel.lds:unpaged_bss`
  （`.unpaged_bss ALIGN(4096)` 决定 `unpaged_*.o(.bss COMMON)` 的落段；
  `Makefile.inc:unpaged_pre_init` 的 `objcopy --prefix-symbols` 只加符号前缀，不决定落段）、
  `minix3/minix/kernel/usermapped_data.c:kmessages`（`.usermapped` 最终副本）。
