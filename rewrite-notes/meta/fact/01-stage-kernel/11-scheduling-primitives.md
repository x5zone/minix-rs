# 11-scheduling-primitives — C 源码事实（fact）

> _dims: 准确性优先，不要求文风。锚点路径相对仓库根；行号不手写。

## F1 核心不变量

- 进程在就绪队列里当且仅当它可运行；入队/出队必须保持这一不变量。

覆盖: ML-1

## F2 队列形状

- 16 条优先级链挂在每颗 CPU 上；选人时按优先级从高到低扫描。

覆盖: ML-1

## F3 入队两路

- `minix3/minix/kernel/proc.c:enqueue` 把进程放到队尾；`enqueue_head` 放到队首，用于被抢占后放回。

覆盖: ML-2

## F4 出队与选人

- `minix3/minix/kernel/proc.c:dequeue` 把进程从队列摘下；选人从最高非空优先级链取第一个。

覆盖: ML-2

## F5 策略面

- `minix3/minix/kernel/system.c:sched_proc` 设置优先级与量子；量子耗尽走两条分支之一。

覆盖: ML-2
