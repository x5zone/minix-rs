# 10-switch-to-user — C 源码事实（fact）

> _dims: 准确性优先，不要求文风。锚点路径相对仓库根；行号不手写。

## F1 汇聚点模型

- `minix3/minix/kernel/proc.c:switch_to_user` 是三条进入路径的汇聚点；调度循环不是一个线程，而是每次分派都经过的函数。
- 出口只有一条：恢复用户上下文后不再返回。

覆盖: ML-1

## F2 五拍循环

- 主函数按固定五拍走查：选人、账单、恢复、切表、放行；次序不可交换。

覆盖: ML-2

## F3 idle 与切表

- 无就绪进程时走 `idle` 路径；`switch_address_space_idle` 负责空闲态的页表切换。

覆盖: ML-2

## F4 选人与出去

- `pick_proc` 从就绪集合里选出下一个进程；`restore_user_context` 完成最后的现场恢复。

覆盖: ML-2
