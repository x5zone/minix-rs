# 01-boot-shim-bootstrap — C 源码事实（fact）

> _dims: 准确性优先，不要求文风。锚点路径相对仓库根；行号不手写。

## F1 交接载荷的接收形状

- `minix3/minix/kernel/main.c:kmain` 以 `kinfo_t *local_cbi` 接收引导器交接块；入口先
  `memcpy(&kinfo, local_cbi, sizeof(kinfo))` 复制到全局 `kinfo`，再
  `memcpy(&kmess, kinfo.kmess, sizeof(kmess))`。
- `kinfo_t` 的定义在 `minix3/minix/include/minix/param.h`：含 `mbi`、
  `module_list`、`memmap`、`mem_high_phys`、`mmap_size`、`boot_procs`、`nr_procs`、
  `nr_tasks` 等字段。接收侧消费的就是这份结构，而不是重新解析引导器私有格式。

覆盖: ML-1

## F2 接收侧的四条不变量

- 复制先于使用：`kmain` 在 `cstart()` 之前完成 `kinfo`/`kmess` 复制
  （`minix3/minix/kernel/main.c:kmain`）。
- 形状一致：`assert(sizeof(kinfo.boot_procs) == sizeof(image))`，随后
  `memcpy(kinfo.boot_procs, image, sizeof(kinfo.boot_procs))`。
- 下游顺序：`cstart()` 在复制之后、`BKL_LOCK`/`proc_init` 之前；`cstart` 内部初始化
  归 03 篇（`03-kmain-cstart`）。
- 引导参数可缺省：`env_get(BOARDVARNAME)` 的返回值由 `get_board_id_by_name` 处理；
  缺省值不阻止 `kmain` 继续（`minix3/minix/kernel/main.c:kmain`）。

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
