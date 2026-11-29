# 01-boot-shim-bootstrap — C 源码事实（fact）

> _dims: 准确性优先，不要求文风。锚点路径相对仓库根；行号不手写。

## F1 交接载荷的接收形状

- `minix3/minix/kernel/arch/i386/head.S:multiboot_init` 先调 `pre_init`，把返回值交给
  `kmain`；`minix3/minix/kernel/arch/i386/pre_init.c:pre_init` 返回内核 `.unpaged_bss`
  的暂存 `kinfo`（`return &kinfo`），并把 `cbi->kmess` 指向内核 `.usermapped` 的
  `kmessages`（`cbi->kmess = &kmess`）。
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
  `memcpy(kinfo.boot_procs, image, sizeof(kinfo.boot_procs))` 覆盖 loader 带来的
  `boot_procs`。`param_buf` 由 `pre_init` 的 `mb_set_param` 写入，是 `env_get`
  的键值串。

覆盖: ML-1

## F2 接收侧的四条不变量

- 复制先于使用：`kmain` 在 `cstart()` 之前完成 `kinfo`/`kmess` 复制
  （`minix3/minix/kernel/main.c:kmain`）。复制源是 `pre_init` 的 `.unpaged_bss`
  暂存 `kinfo`，目标是 `.usermapped` 全局 `kinfo`；不是“loader 内存被归还”问题。
- 形状一致：`assert(sizeof(kinfo.boot_procs) == sizeof(image))`，随后
  `memcpy(kinfo.boot_procs, image, sizeof(kinfo.boot_procs))`。
- 下游顺序：`cstart()` 在复制之后、`BKL_LOCK`/`proc_init` 之前；`cstart` 内部初始化
  归 03 篇（`03-kmain-cstart`）。
- 缺省有来源：`env_get(BOARDVARNAME)` 在键缺失时返回 NULL
  （`minix3/minix/kernel/main.c:get_value` 末尾 `return(NULL)`）；`kmain` 不做 NULL
  检查，直接把返回值交给 `get_board_id_by_name`
  （`minix3/minix/include/minix/board.h:get_board_id_by_name` 的 `strncmp` 无 NULL 守卫）；
  `board` 键由生产侧 `pre_init` 在交接前用 `mb_set_param` 写入
  （`minix3/minix/kernel/arch/i386/pre_init.c:mb_set_param` 固定 `BOARD_ID_INTEL`；
  `minix3/minix/kernel/arch/earm/pre_init.c:mb_set_param` 由 `machine.board_id` 查表；
  ARM 短名缺失或查表为 0 时 `minix3/minix/kernel/arch/earm/pre_init.c:set_machine_id`
  在进 `kmain` 前停机）。`get_board_id_by_name` 只把不认识的非空名字映射为 0；
  I4 不是“接收侧处理 NULL/缺省”。

覆盖: ML-2

## F3 五条生产路径的收敛点

- 五条生产路径（两条 UEFI 链、riscv64 U-Boot shim、riscv64 `bootface`、
  aarch64 `bootface_a64`）在 C 侧的收敛点是 `kmain` 的 `local_cbi` 接收形状；
  不是 `cstart` 的 `env_get` 键处理。
- `cstart` 的 `env_get` 键（`VERBOSEBOOTVARNAME`/`ac_layout`/`no_apic`/
  `apic_timer_x`/`watchdog`/`no_smp`）到 `kinfo`/`kuserinfo` 的逐项填充属于
  `03-kmain-cstart`；本篇只记边界（`minix3/minix/kernel/main.c:cstart` 仅作边界锚点）。

覆盖: ML-3

## 非主线（不在本篇展开）

- `cstart` 的 `prot_init`/`init_clock`/`intr_init`/`arch_init` 顺序与 env 键展开归 03；
  APIC/watchdog/SMP 的硬件机制归 02/03 或架构实现，本篇只记其存在与依赖。

## F4 边界：minix3 没有 UEFI

- `minix3/` 是 C 源，不含 UEFI；UEFI/U-Boot 是项目启动链的设计与构建事实，
  属 02/03 篇（`os/boot-shim` 构建目标、正文 §3.1.1/§3.6），不在本 fact 的 C 锚点范围。
- 本篇 C fact 只证明 `minix3/minix/kernel/main.c:kmain` 的接收形状；两条 UEFI 链的
  具体命名不得写成 C fact，只能引用设计/正文出处。
