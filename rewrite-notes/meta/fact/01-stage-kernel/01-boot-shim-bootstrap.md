# 01-boot-shim-bootstrap — C 源码事实（fact）

> _dims: 准确性优先，不要求文风。锚点路径相对仓库根；行号不手写。

## F1 交接数据的来源

- `minix3/minix/kernel/main.c:cstart` 是引导交接后的第一次内核 C 初始化入口；它读取环境串（`env_get`）而不是直接信任引导器地址。
- `kinfo` 记录进程/任务数与 OS 版本：见 `minix3/minix/kernel/main.c:init_clock` 之后的赋值块（`kinfo.nr_procs`、`kinfo.nr_tasks`、`kinfo.release`）。
- 用户态映射结构 `kuserinfo` 在 `cstart` 内清零并填 `kui_size`/`kui_user_sp`。

覆盖: ML-1

## F2 交接成立的顺序约束

- `cstart` 的调用顺序固定：`prot_init()` → `init_clock()` → `env_get` 处理 → `intr_init(0)` → `arch_init()`（锚点 `minix3/minix/kernel/main.c:cstart`）。
- `init_clock()` 只初始化软件时钟变量，不使能硬件定时器；硬件定时器由后续步骤配置。
- `intr_init(0)` 之后才 `arch_init()`：x86 的 `arch_init` 依赖已配置的中断控制器状态。

覆盖: ML-2

## F3 收敛路径

- 五条生产路径在 C 侧体现为 `env_get` 的多个键（`VERBOSEBOOTVARNAME`、`ac_layout`、`no_apic`、`apic_timer_x`、`watchdog`、`no_smp`）在 `cstart` 中汇聚到同一份 `kinfo`/`kuserinfo` 状态（锚点 `minix3/minix/kernel/main.c:cstart`）。
- `config_no_smp` 的取值依赖 `config_no_apic` 与 `no_smp` 的组合，说明路径间存在依赖而非彼此独立。

覆盖: ML-3

## 非主线（不在本篇展开）

- APIC 寄存器细节、watchdog 栈行为、SMP 启动的硬件机制：属 02/03 篇或架构实现，本篇只记其存在与依赖，不展开。
