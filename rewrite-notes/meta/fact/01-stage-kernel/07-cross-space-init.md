# 07-cross-space-init — C 源码事实（fact）

> _dims: 准确性优先，不要求文风。锚点路径相对仓库根；行号不手写。

## F1 一张页表的困难

- x86 连续地址空间被分成多个进程空间，CPU 每次只装一张页表；跨空间拷贝必须临时借出窗口。
- 64 位形态的方向性区别：从「每次开工的机制」变为「常驻的常数加法」。

覆盖: ML-1

## F2 四步生命周期

- `minix3/minix/kernel/arch/i386/protect.c:arch_post_init` 记录每个表的归属与位置。
- `minix3/minix/kernel/arch/i386/memory.c:memory_init` 拨出两个窗口槽。

覆盖: ML-2

## F3 createpde 判定

- `minix3/minix/kernel/arch/i386/memory.c:createpde` 决定是否借窗口、如何切页表，是一次完整判定的核心。

覆盖: ML-2

## F4 两个消费现场

- `lin_lin_copy` 与 `vm_memset` 都经 `createpde` 获取可写指针。
- `minix3/minix/kernel/arch/i386/memory.c:mem_clear_mapcache` 负责清理映射缓存，触发面与窗口使用绑定。

覆盖: ML-2
