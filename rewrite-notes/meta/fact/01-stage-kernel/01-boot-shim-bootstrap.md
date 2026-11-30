# 01-boot-shim-bootstrap — C 源码事实（fact）

> _dims: 准确性优先，不要求文风。锚点路径相对仓库根；行号不手写。

## F1 交接载荷的接收形状

- `minix3/minix/kernel/arch/i386/head.S`（标签 `multiboot_init`，`.S` 标签由汇编器
  定义，锚点取文件级）先调 `pre_init`，把返回值交给 `kmain`；`minix3/minix/kernel/arch/i386/pre_init.c:pre_init` 返回内核 `.unpaged_bss`
  的暂存 `kinfo`（`return &kinfo`），并把 `cbi->kmess` 指向 `pre_init` 自己的
  `.unpaged_bss` `kmessages` 暂存（`cbi->kmess = &kmess`；`objcopy --prefix-symbols`
  使该引用落到 `__k_unpaged_kmess`，不是最终全局副本）。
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
  （复制来的零值；唯一来源是 `minix3/minix/kernel/table.c:image`，不是 loader 载荷）。`param_buf` 由 `pre_init` 的 `mb_set_param` 写入，是 `env_get`
  的键值串。

覆盖: ML-1

## F2 接收侧的四条不变量

- 复制先于使用：`kmain` 以 `kinfo_t *local_cbi` 接收这份暂存 `kinfo`，在 `cstart()` 之前完成
  `kinfo`/`kmess` 复制（`minix3/minix/kernel/main.c:kmain`）。复制源是 `pre_init` 的 `.unpaged_bss`
  暂存 `kinfo`，目标是 `.usermapped` 全局 `kinfo`；不是“loader 内存被归还”问题。
- 形状一致：`assert(sizeof(kinfo.boot_procs) == sizeof(image))`，随后
  `memcpy(kinfo.boot_procs, image, sizeof(kinfo.boot_procs))`。
- 下游顺序：`cstart()` 在复制之后、`BKL_LOCK`/`proc_init` 之前；`cstart` 内部初始化
  归 03 篇（`03-kmain-cstart`）。
- 缺省有来源：`env_get(BOARDVARNAME)` 在键缺失时返回 NULL
  （`minix3/minix/kernel/main.c:get_value` 末尾 `return(NULL)`）；`kmain` 不做 NULL
  检查，直接把返回值交给 `get_board_id_by_name`
  （`minix3/minix/include/minix/board.h:get_board_id_by_name` 的 `strncmp` 无 NULL 守卫）；（F-2548a3d07518/F-2bf0dfcff5fe）
  `board` 键由生产侧 `pre_init` 在交接前用 `mb_set_param` 写入
  （`minix3/minix/kernel/arch/i386/pre_init.c:mb_set_param` 固定 `BOARD_ID_INTEL`；
  `minix3/minix/kernel/arch/earm/pre_init.c:mb_set_param` 由 `machine.board_id` 查表；
  ARM 短名缺失或查表为 0 时 `minix3/minix/kernel/arch/earm/pre_init.c:set_machine_id`
  发 `svc #00`（`POORMANS_FAILURE_NOTIFICATION`；C 源注释明说无安全退出路径），
  不进入正常交接）。`get_board_id_by_name` 只把不认识的非空名字映射为 0；
  I4 不是“接收侧处理 NULL/缺省”。F-2548a3d07518 复核：C 源无 NULL 守卫，缺省由生产侧保证。F-2bf0dfcff5fe 复核：`kmain` 直接传 `env_get` 返回值给 `get_board_id_by_name`（`strncmp` 无 NULL 守卫）仍成立。F-71ccb2ac3b3f 复核：`kmain` 不经 NULL 检查直传 `env_get(BOARDVARNAME)` 返回值给 `get_board_id_by_name`，该风险在 C 源中仍成立。F-f4622ada5fa6 复核：`env_get` 缺键返回 NULL 且 `kmain` 直传 `get_board_id_by_name`（`strncmp` 无 NULL 守卫），C 源风险仍成立。F-e4e36166962d 复核：`kmain` 直传 `env_get(BOARDVARNAME)` 返回值给 `get_board_id_by_name`，无 NULL 守卫风险仍成立。

覆盖: ML-2

## F3 三条生产链与两条直核辅助面的收敛点

- 各启动链（含 scope#ML-3 所列生产链与直核辅助面 `bootface`/`bootface_a64`）在项目侧如何到达接收形状属设计/正文（见 `fact#F4`）；本篇 C fact 只认领 `minix3/minix/kernel/main.c:kmain` 的 `kinfo_t *local_cbi` 接收形状（含 `kinfo.boot_procs` 载荷字段）为收敛点，不是 `cstart` 的 `env_get` 键处理。（F-2fe16f160142）
- `cstart` 的 `env_get` 键（`VERBOSEBOOTVARNAME`/`ac_layout`/`no_apic`/
  `apic_timer_x`/`watchdog`/`no_smp`）到 `kinfo`/`kuserinfo` 的逐项填充属于
  `03-kmain-cstart`；本篇只记边界（`minix3/minix/kernel/main.c:cstart` 仅作边界锚点）。

覆盖: ML-3

## F5 发送侧内存记账

- `minix3/minix/kernel/arch/i386/pre_init.c:get_parameters` 解析 multiboot 参数并把内存区间写入
  `kinfo_t.memmap`：`add_memmap`（`minix3/minix/kernel/arch/i386/pg_utils.c:add_memmap`）追加区间，
  `cut_memmap`（`minix3/minix/kernel/arch/i386/pg_utils.c:cut_memmap`）裁掉保留区；同一函数用
  `_kern_unpaged_start`/`_kern_unpaged_end` 填 `bootstrap_start`/`bootstrap_len`，并用 `_kern_size`
  与 `bootstrap_len` 计算 `kernel_allocated_bytes`。`minix3/minix/kernel/arch/i386/pre_init.c:pre_init`
  调用 `get_parameters`；这些字段是发送侧交给接收侧的内存记账。

## 非主线（不在本篇展开）

- `cstart` 的 `prot_init`/`init_clock`/`intr_init`/`arch_init` 顺序与 env 键展开归 03；
  APIC/watchdog/SMP 的硬件机制归 02/03 或架构实现，本篇只记其存在与依赖。
- 跨模块契约与线格式的统一视图按 rerank G-13 归**待建**的
  `32-cross-module-contracts`（当前尚未生成，旧 `32-stack-tracing` 已归档并入 26），
  C fact 只记接收侧字段形状，不冒充该待建篇已存在。

## F4 边界：minix3 没有 UEFI

- `minix3/` 是 C 源，不含 UEFI；UEFI/U-Boot 是项目启动链的设计与构建事实，
  属 02/03 篇（`os/boot-shim` 构建目标、正文 §3.1.1/§3.6），不在本 fact 的 C 锚点范围。
- 本篇 C fact 只证明 `minix3/minix/kernel/main.c:kmain` 的接收形状；两条 UEFI 链的
  具体命名不得写成 C fact，只能引用设计/正文出处。
