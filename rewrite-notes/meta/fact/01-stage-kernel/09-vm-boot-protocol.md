# 09-vm-boot-protocol — C 源码事实（fact）

> _dims: 准确性优先，不要求文风。锚点路径相对仓库根；行号不手写。

## F1 协商的支点

- `setcr3` 与 `SETADDRSPACE` 是 VM 与被装载进程协商地址空间的支点；协商顺序固定。

覆盖: ML-1

## F2 exec_bootproc 全序

- `minix3/minix/servers/vm/main.c` 的 `exec_bootproc` 完成装载与放行的全序；每一步的失败都有对应处置。

覆盖: ML-2

## F3 其余子命令族

- MEMREQ、inhibit、TLB 三族子命令各有独立语义；不属 SETADDRSPACE 五步。

覆盖: ML-2

## F4 init_vm 取数与计费

- `minix3/minix/servers/vm/main.c:init_vm` 从 boot 参数取数并完成计费；冷启动由 `is_first_time()` 把关。

覆盖: ML-2
