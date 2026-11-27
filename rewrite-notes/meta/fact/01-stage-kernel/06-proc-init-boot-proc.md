# 06-proc-init-boot-proc — C 源码事实（fact）

> _dims: 准确性优先，不要求文风。锚点路径相对仓库根；行号不手写。

## F1 编译期定容存储

- `minix3/minix/kernel/proc.c:proc_init` 清零编译期定容的进程表；Rust 侧对应 `NR_TASKS`/`NR_PROCS` 静态数组。
- 容量是编译期常量，不随运行期配置增长；这是零堆启动的第一层约束。

覆盖: ML-1

## F2 struct proc 与位表

- `minix3/minix/kernel/proc.h:struct proc` 的字段按用途分组；`p_rts_flags` 是 16 位位表，各位由不同调用面置位/解除。
- `p_misc_flags` 的位值与语义分散在各功能篇。

覆盖: ML-2

## F3 struct priv 与权限模板

- `minix3/minix/kernel/priv.h:struct priv` 有 31 个字段，权限按模板族授予。

覆盖: ML-2

## F4 boot image 清单与顺序

- boot image 是编译期写死的 17 项静态表；表内顺序决定模块序号与 proc 号的映射。
- `minix3/minix/kernel/arch/i386/protect.c:arch_boot_proc` 负责把一项填进槽位。

覆盖: ML-2

## F5 VM ELF 装载

- VM 的 ELF 由内核亲自装载，不经用户态加载器；逐页装载并处理共享边界页。
- boot 循环按 12 个动作逐项填充；结束时进程就位但暂停。

覆盖: ML-2
