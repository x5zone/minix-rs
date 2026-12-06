# 01-boot-shim-bootstrap — 知识范围

- **本篇主线**：
  - ML-1: 接收段必须落位的三份数据是什么：`kinfo_t`、`kmessages`/`kmess`、`image[]`（源；落位的是其接收侧副本 `kinfo.boot_procs`）。
  - ML-2: 交接成立的四条接收侧不变量分别是什么：复制时机、形状一致、下游顺序、缺省来源。
  - ML-3: 本篇只认领 `kinfo_t` 作为 `kmain` 接收参数的唯一 C 侧形状与接收侧不变量；构造侧路径的身份与数量（含辅助面）不在 Ch1/Ch2 核对，由 Ch3 依据 fact/design 锚定。
  - 最强边界风险：01 与 03 共享 `minix3/minix/kernel/main.c:kmain` 锚点；完整边界见「边界补充」。
- **rerank 来源**：`rewrite-notes/01-stage-kernel/doc_rerank_HY4.md`
- **纳入范围**：Ch1 的交接理论与本质建模；Ch2 的构造侧（`pre_init`/`get_parameters` 的 multiboot 参数与 `memmap` 构造、`cut_memmap`、`bootstrap_start`/`bootstrap_len`、`kernel_allocated_bytes`）与接收侧（`kmain` 的 `memcpy`/`assert`、`kinfo_t`、板号缺省）；Ch3 的 Rust 发送侧事实（构造侧路径身份与数量由 fact/design 锚定）与设计；Ch4–Ch7 的章节落点：实现、测试、诊断、参见。
- **排除范围**：`cstart` 内部初始化与 `env_get` 键填充归 `03-kmain-cstart`；`system_init`、`kmain` 尾段的 bootstrap 内存回收（`add_memmap(&kinfo, kinfo.bootstrap_start, kinfo.bootstrap_len)`）与 `bsp_finish_booting` 归 `08-system-init-boot-finish`；链接布局、ELF 摆放、进入高半归 `02-higher-half-kernel`；`image[]` 的 17 项内容与 boot 循环的 12 个动作归 `06-proc-init-boot-proc`；UEFI/OpenSBI 协议细节（旧附录 A）与跨模块契约/线格式统一视图（rerank G-13）归待建 `32-cross-module-contracts`。
- **锚点补充**：`minix3/minix/kernel/table.c:image`、`minix3/minix/include/minix/board.h:get_board_id_by_name`、`minix3/minix/include/minix/const.h:BOARDVARNAME`、`minix3/minix/kernel/arch/earm/pre_init.c:set_machine_id`。scope 只划定 C 源的语义范围；Rust 侧的落点与类型归属由 Ch3 的设计文档声明，不写进 scope。
- **边界补充**：本篇负责交接接收段的全部接收侧动作（`local_cbi` 复制、`kmess` 复制、`kinfo.boot_procs` 接收侧覆盖、`sizeof(kinfo.boot_procs)` 形状断言、板号缺省映射），到 `cstart` 调用为止；`cstart` 内部与 env 键填充归 03。`memcpy(kinfo.boot_procs, image, ...)` 以 `cstart()` 之前的那一次复制为准，不含 boot 循环后 “update boot procs info for VM” 的副本（两处都在 `minix3/minix/kernel/main.c:kmain`，行号由工具派生）。本篇只认领接收侧复制，不展开循环本身。最强边界风险在本条完整陈述，本篇主线只留指针：01 与 03 共享 `minix3/minix/kernel/main.c:kmain` 锚点；01 只认领交接接收，03 认领 `cstart`/env 填充与向可调度推进，因此边界仍成立。01 与 02 在三处锚点重叠（`kmain`、`multiboot_init`、`pre_init`）：02 讲镜像四时刻与进入高半的控制流，01 只讲交接载荷的接收，`multiboot_init`/`pre_init` 在本篇只作为「载荷从哪来」的引用，不重复展开其机制。
- **越界检查**：本篇只把 `cstart` 当作“接收后初始化”的下游边界，不展开其内部；不提前给 Ch3 设计取舍；失败对照只在 Ch3；三架构对照必须点明「实现各异、语义同一」。
- **可核对锚点**（汇编入口按 `文件:标签` 记）：`minix3/minix/kernel/main.c:kmain`（接收 `local_cbi` 与 `boot_procs` 复制）、`minix3/minix/include/minix/param.h:kinfo_t`（载荷形状）、`minix3/minix/kernel/arch/i386/pre_init.c:pre_init`（`return &kinfo`）、`minix3/minix/kernel/arch/i386/pre_init.c:get_parameters`（`cbi->kmess = &kmess`；不在 `pre_init` 函数体内）、`minix3/minix/kernel/arch/i386/head.S:multiboot_init`（把 `pre_init` 返回值交给 `kmain`）、`minix3/minix/kernel/arch/i386/pg_utils.c:add_memmap`（memmap 追加）、`minix3/minix/kernel/arch/i386/pg_utils.c:cut_memmap`（memmap 裁剪）、`minix3/minix/kernel/usermapped_data.c:kmessages`（`.usermapped` 最终副本）。
