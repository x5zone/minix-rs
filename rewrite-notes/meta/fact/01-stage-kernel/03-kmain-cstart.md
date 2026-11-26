# 03-kmain-cstart — C 源码事实（fact）

> _dims: 准确性优先，不要求文风。锚点路径相对仓库根；行号不手写。

## F1 cstart 的调用序列

- `minix3/minix/kernel/main.c:cstart` 是交接后的第一次 C 初始化；它按顺序调用 `prot_init`、`init_clock`、`env_get` 处理、`intr_init(0)`、`arch_init`。
- `minix3/minix/kernel/main.c:kmain` 在 `cstart` 之后进入，先本地化 `kinfo_t` 再继续初始化。

覆盖: ML-1

## F2 环境变量到内核状态

- `minix3/minix/kernel/main.c:cstart` 用 `env_get` 读取 `VERBOSEBOOTVARNAME`、`ac_layout`、`no_apic`、`apic_timer_x` 等键，填充 `kinfo`/进程任务数。
- `minix3/minix/kernel/main.c:kmain` 用 `env_get(BOARDVARNAME)` 取板卡身份。

覆盖: ML-2

## F3 三入口收敛

- x86/ARM/v1 三条入口最终都调用 `minix3/minix/kernel/main.c:cstart` 与 `kmain`；`prot_init` 在 `cstart` 里重建页表并加载选择器。

覆盖: ML-3
