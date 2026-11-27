# 08-system-init-boot-finish — C 源码事实（fact）

> _dims: 准确性优先，不要求文风。锚点路径相对仓库根；行号不手写。

## F1 翻转的三个开关

- 收尾段把中断、定时器与用户态切换三件事按顺序放行；顺序不可交换。
- `minix3/minix/kernel/main.c:kmain` 的尾段给出十二拍的固定次序。

覆盖: ML-1

## F2 system_init 三段装配

- `system_init` 完成三段装配，并用 `map` 宏在编译期决定表项；装配结果供后续 syscall 分派使用。

覆盖: ML-2

## F3 分配窗口的开与关

- `kernel_may_alloc` 在收尾期打开一个受控分配窗口，用完后关闭；窗口外不得再分配。

覆盖: ML-2

## F4 bsp_finish_booting 十二拍

- `minix3/minix/kernel/main.c:bsp_finish_booting` 逐拍完成收尾动作，定时器编程/注册/门放行在末段。
- `minix3/minix/kernel/proc.c:switch_to_user` 是最后一拍，进入用户态后不再返回。

覆盖: ML-2

## F5 smp_init 位次

- `smp_init` 在 BSP 收尾序列中有固定位次；无 AP 时按单核降级路径继续。

覆盖: ML-2
