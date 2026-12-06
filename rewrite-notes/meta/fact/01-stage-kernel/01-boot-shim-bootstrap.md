# 01-boot-shim-bootstrap — C 源码事实（fact）

> _dims: 准确性优先，不要求文风。锚点路径相对仓库根；行号不手写。

## F1 交接载荷的接收形状

- `minix3/minix/kernel/arch/i386/head.S`（标签 `multiboot_init`，`.S` 标签由汇编器
  定义，锚点取文件级）先调 `pre_init`，把返回值交给 `kmain`；`minix3/minix/kernel/arch/i386/pre_init.c:pre_init` 返回
  `pre_init.c` 文件作用域的暂存 `kinfo`（`return &kinfo`）。`pre_init` 调用的
  `minix3/minix/kernel/arch/i386/pre_init.c:get_parameters` 把 `cbi->kmess` 指向
  `pre_init.c` 文件作用域的 `kmessages` 暂存（`cbi->kmess = &kmess`）；
  该暂存不是 `minix3/minix/kernel/usermapped_data.c:kmessages` 所定义的最终 `.usermapped` 全局副本。
- `minix3/minix/kernel/main.c:kmain` 以 `kinfo_t *local_cbi` 接收这份暂存 `kinfo`；入口先
  `memcpy(&kinfo, local_cbi, sizeof(kinfo))` 复制到全局 `.usermapped` `kinfo`，再
  `memcpy(&kmess, kinfo.kmess, sizeof(kmess))`。`param.h` 的字段名是
  `kmessages`，`minix3/minix/kernel/glo.h` 用 `#define kmess kmessages` 做别名。
  `kmessages`/`kmess` 是内核 BSS 缓冲，不是 loader 载荷。
- `kinfo_t` 的定义在 `minix3/minix/include/minix/param.h`：含 `mbi`、
  `module_list`、`param_buf`（`env_get` 的键值串）、`memmap`、`mem_high_phys`、
  `mmap_size`、`boot_procs`、`nr_procs`、`nr_tasks` 等字段。接收侧消费的就是这份
  结构，而不是重新解析引导器私有格式。
- `image` 的定义在 `minix3/minix/kernel/table.c:image`，声明在
  `minix3/minix/kernel/glo.h`；`kinfo.boot_procs` 与它同元素类型。
- `image[]` 是内核自带进程镜像表，不是 loader 载荷；`kmain` 在 `assert` 后用
  `memcpy(kinfo.boot_procs, image, sizeof(kinfo.boot_procs))` 覆盖全局 `kinfo.boot_procs`
  （复制来的零值；唯一来源是 `minix3/minix/kernel/table.c:image`，不是 loader 载荷）。`param_buf` 由 `pre_init` 调用的
  `get_parameters` 经 `mb_set_param` 写入，是 `env_get`
  的键值串。

覆盖: ML-1

## F2 接收侧的四条不变量

- 复制先于使用：`kmain` 以 `kinfo_t *local_cbi` 接收这份暂存 `kinfo`，在 `cstart()` 之前完成
  `kinfo`/`kmess` 复制（`minix3/minix/kernel/main.c:kmain`）。复制源是 `minix3/minix/kernel/arch/i386/pre_init.c:pre_init` 返回的文件作用域
  暂存 `kinfo`，目标是 `minix3/minix/kernel/usermapped_data.c:kinfo` 所定义的 `.usermapped` 全局 `kinfo`；不是“loader 内存被归还”问题。
- 形状一致：`assert(sizeof(kinfo.boot_procs) == sizeof(image))`，随后
  `memcpy(kinfo.boot_procs, image, sizeof(kinfo.boot_procs))`。
- 下游顺序：`cstart()` 在复制之后、`BKL_LOCK`/`proc_init` 之前；`cstart` 内部初始化
  归 03 篇（`03-kmain-cstart`）。
- 缺省有来源：`env_get(BOARDVARNAME)` 在键缺失时返回 NULL
  （`minix3/minix/kernel/main.c:get_value` 末尾 `return(NULL)`）；`kmain` 不做 NULL
  检查，直接把返回值交给 `get_board_id_by_name`
  （`minix3/minix/include/minix/board.h:get_board_id_by_name` 的 `strncmp` 无 NULL 守卫）。
  正常路径上 `board` 键由生产侧 `pre_init` 在交接前写入：`minix3/minix/kernel/arch/i386/pre_init.c:get_parameters`
  调 `mb_set_param` 时把 `BOARDVARNAME` 的实参固定为 `get_board_name(BOARD_ID_INTEL)`；
  `minix3/minix/kernel/arch/earm/pre_init.c:get_parameters` 调 `mb_set_param` 时用
  `machine.board_id` 查表。
  ARM 短名缺失或查表为 0 时 `minix3/minix/kernel/arch/earm/pre_init.c:set_machine_id`
  发 `svc #00`（`POORMANS_FAILURE_NOTIFICATION`；C 源注释明说无安全退出路径），
  但函数返回后 `pre_init` 仍继续 `bsp_ser_init()` 与 `get_parameters`；
  若 `machine.board_id` 仍为 0，`get_board_arch_name` 与 `get_board_name` 都返回 NULL，
  `minix3/minix/kernel/arch/earm/pre_init.c:mb_set_param` 无 NULL 守卫直接 `strlen(value)`；
  而 `get_parameters` 先写 `ARCHVARNAME` 再写 `BOARDVARNAME`，因此最早崩溃点发生在 `ARCHVARNAME` 参数，
  该故障路径上键写入与交接均未完成。`get_board_id_by_name` 只把不认识的非空名字映射为 0；
  这不是“接收侧处理 NULL/缺省”，而是查表失败的既有行为。

覆盖: ML-2

## F3 三条生产链与两条直核辅助面的收敛点

- 各启动链（含 scope#ML-3 所指生产链与直核辅助面，具体命名见 Ch3 设计/正文）在项目侧如何到达接收形状属设计/正文（见 `fact#F4`）；本篇 C fact 只认领 `minix3/minix/kernel/main.c:kmain` 的 `kinfo_t *local_cbi` 接收形状（含 `kinfo.boot_procs` 载荷字段）为收敛点，不是 `cstart` 的 `env_get` 键处理。
- `cstart` 的 `env_get` 键（`VERBOSEBOOTVARNAME`/`ac_layout`/`no_apic`/
  `apic_timer_x`/`watchdog`/`no_smp`）处理与 `kinfo`/`kuserinfo` 填充属于
  `03-kmain-cstart`；本篇只记边界（`minix3/minix/kernel/main.c:cstart` 仅作边界锚点）。

覆盖: ML-3

## F5 发送侧内存记账

- `minix3/minix/kernel/arch/i386/pre_init.c:get_parameters` 解析 multiboot 参数并把内存区间写入
  `kinfo_t.memmap`：`add_memmap`（`minix3/minix/kernel/arch/i386/pg_utils.c:add_memmap`）追加区间，
  `cut_memmap`（`minix3/minix/kernel/arch/i386/pg_utils.c:cut_memmap`）裁掉内核与模块占用区间；同一函数用
  `_kern_unpaged_start`/`_kern_unpaged_end` 填 `bootstrap_start`/`bootstrap_len`，并按 rounddown 前的 `bootstrap_len`
  从 `_kern_size` 扣减得到 `kernel_allocated_bytes`，随后再把 `bootstrap_len` 向下页对齐。`minix3/minix/kernel/arch/i386/pre_init.c:pre_init`
  调用 `get_parameters`；这些字段是发送侧交给接收侧的内存记账。

## 非主线

本篇这里只列不入 Ch1/Ch2 的相邻范围，具体机制不在本篇展开。

- `cstart` 的 `prot_init`/`init_clock`/`intr_init`/`arch_init` 顺序与 env 键展开归 03；
  APIC/watchdog/SMP 的硬件机制归后续平台/时钟中断篇或架构实现，本篇只记其存在与依赖。
- （规划路由，非 C fact）跨模块契约与线格式的统一视图按 rerank G-13 归**待建**的
  `32-cross-module-contracts`（当前尚未生成；旧 `32-stack-tracing` 按 rerank C-34/C-35
  拟归档并入 26）；C fact 只记接收侧字段形状，不冒充该待建篇已存在。

## F4 边界：minix3 没有 UEFI

- `minix3/` 的 C 内核与 multiboot 启动路径不含 UEFI（`minix3/minix/kernel` C 源中无 UEFI 启动协议实现）；UEFI/U-Boot 属项目启动链的设计与构建事实，
  属本篇 Ch3（`os/boot-shim` 构建目标、正文 §3.1.1/§3.6），不在本 fact 的 C 锚点范围。
- 本篇 C fact 只证明 `minix3/minix/kernel/main.c:kmain` 的接收形状；两条 UEFI 链的
  具体命名不得写成 C fact，只能引用设计/正文出处。
