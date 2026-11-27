# 12-ipc-core — C 源码事实（fact）

> _dims: 准确性优先，不要求文风。锚点路径相对仓库根；行号不手写。

## F1 六原语与两条规则

- 消息交换由 send/receive/notify/SENDA 等原语构成；原语之间遵守阻塞与非阻塞两条规则。

覆盖: ML-1

## F2 do_ipc 分派

- `minix3/minix/kernel/proc.c:do_ipc` 按调用号分派到各原语，并做跟踪预占与 KERNINFO 臂处理。

覆盖: ML-2

## F3 死锁检测

- `minix3/minix/kernel/proc.c:deadlock` 做环等待检测，含 XOR 豁免 shape；检测在 send/receive 阻塞前执行。

覆盖: ML-2

## F4 直接交付与三级匹配

- `minix3/minix/kernel/proc.c:mini_send` 尝试直接交付，失败则阻塞排队；`mini_receive` 按三级匹配序选消息。

覆盖: ML-2
