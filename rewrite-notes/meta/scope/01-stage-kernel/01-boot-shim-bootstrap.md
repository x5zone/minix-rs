# 01-boot-shim-bootstrap — 知识范围

- **本篇主线**：
  - ML-1: 接收段必须落位的三份数据是什么：`kinfo_t`、`kmessages`/`kmess`、`image[]`。
  - ML-2: 交接成立的四条接收侧不变量分别是什么：复制时机、形状一致、下游顺序、缺省来源。
  - ML-3: 三条生产链（两条 UEFI 链、riscv64 U-Boot shim）与两条直核辅助面（riscv64 `bootface`、aarch64 `bootface_a64`）如何收敛到同一接收形状 `kinfo_t`？辅助面不与生产链等量齐观。
  - 最强边界风险：01 与 03 共享 `minix3/minix/kernel/main.c:kmain` 锚点；01 只认领交接接收（`local_cbi` 复制、`kinfo.boot_procs` 接收侧复制、板号缺省），03 认领 `cstart`/env 填充与向可调度推进，因此边界仍成立。
- **rerank 来源**：`rewrite-notes/01-stage-kernel/doc_rerank_HY4.md`
- **纳入范围**：Ch1 的交接理论与本质建模；Ch2 的构造侧（`pre_init`/`get_parameters` 的 multiboot 参数与 `memmap` 构造、`cut_memmap`、`bootstrap_start`/`bootstrap_len`、`kernel_allocated_bytes`）与接收侧（`kmain` 的 `memcpy`/`assert`、`kinfo_t`、板号缺省）；Ch3 的 Rust 发送侧事实（三链+两直核辅助面）与设计；Ch4–Ch7 的章节落点：实现、测试、诊断、参见。
- **排除范围**：`cstart` 调用之后的初始化与 `env_get` 键填充归 `03-kmain-cstart`；链接布局、ELF 摆放、进入高半归 `02-higher-half-kernel`；`image[]` 的 17 项内容与 boot 循环的 12 个动作归 `06-proc-init-boot-proc`；UEFI/OpenSBI 协议细节（旧附录 A）与跨模块契约/线格式统一视图（rerank G-13）归待建 `32-cross-module-contracts`。
- **锚点补充**：`minix3/minix/kernel/table.c:image`、`os/boot-shim/src/main.rs:main`、`os/boot-shim/src/uboot_main.rs:uboot_main`、`os/kernel-image/src/bootface.rs:bootface`、`os/kernel-image/src/bootface_a64.rs:bootface_a64`、`minix3/minix/include/minix/board.h:get_board_id_by_name`、`minix3/minix/include/minix/const.h:BOARDVARNAME`、`minix3/minix/kernel/arch/earm/pre_init.c:set_machine_id`；Rust 侧的同一语义共享接收值是 `os/libs/minix-boot/src/kernel_info.rs:KernelInfo`——三生产链经 `BootHandoffV1`、两直核辅助面经 `BootReport`，五条路径只在 `KernelInfo` 这一层同形。
- **边界补充**：本篇负责交接接收段的全部接收侧动作（`local_cbi` 复制、`kmess` 复制、`kinfo.boot_procs` 接收侧覆盖、`sizeof(kinfo.boot_procs)` 形状断言、板号缺省映射），到 `cstart` 调用为止；`cstart` 内部与 env 键填充归 03。`memcpy(kinfo.boot_procs, image, ...)` 以 `cstart()` 之前的那一次复制为准，不含 boot 循环后 “update boot procs info for VM” 的副本（两处都在 `minix3/minix/kernel/main.c:kmain`，行号由工具派生）。本篇只认领接收侧复制，不展开循环本身。最强边界风险：01 与 03 共享 `minix3/minix/kernel/main.c:kmain` 锚点；01 只认领交接接收，03 认领 `cstart`/env 填充与向可调度推进，因此边界仍成立。
- **越界检查**：本篇只把 `cstart` 当作“接收后初始化”的下游边界，不展开其内部；不提前给 Ch3 设计取舍；失败对照只在 Ch3；三架构对照必须点明「实现各异、语义同一」。
- **可核对锚点**（汇编入口按 `文件:标签` 记）：`minix3/minix/kernel/main.c:kmain`（接收 `local_cbi` 与 `boot_procs` 复制）、`minix3/minix/include/minix/param.h:kinfo_t`（载荷形状）、`minix3/minix/kernel/arch/i386/pre_init.c:pre_init`（`return &kinfo`）、`minix3/minix/kernel/arch/i386/pre_init.c:get_parameters`（`cbi->kmess = &kmess`；不在 `pre_init` 函数体内）、`minix3/minix/kernel/arch/i386/head.S:multiboot_init`（把 `pre_init` 返回值交给 `kmain`）、`minix3/minix/kernel/arch/i386/pg_utils.c:add_memmap`（memmap 追加）、`minix3/minix/kernel/arch/i386/pg_utils.c:cut_memmap`（memmap 裁剪）、`minix3/minix/kernel/usermapped_data.c:kmessages`（`.usermapped` 最终副本）。
