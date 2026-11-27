# 06-proc-init-boot-proc — Ch1&&Ch2 大纲

## 本质 / 大纲原则

05 篇让 CPU 能听见硬件，但进程表仍是空白；本篇用两张定容表、两组状态位与一份编译期清单，把「可被调度的执行流」从数据结构到实例化流程读完，终点是就位但暂停。

## 构件声明

- 章首第一句：本篇从「能听见硬件不等于有谁可被中断」出发，追问执行流如何被建立。
- 小结声明：需要 —— 定容表、状态位与清单三者是后续 C 事实与 Rust 决策不重述的总纲。
- 术语候选：编译期定容（容量写死、零堆启动的约束）；RTS 位（四道抑制位组成的位图，决定执行流何时可运行）；boot image（编译期写死的 17 项清单）；就位但暂停（四道抑制位仍在、不可运行的终点态）
- 失败对照位置：无

## Ch1 大纲（理论）

### 1.1 05 篇交出的状态与还缺的那件东西

- 讲什么：时钟与中断已就绪，但进程表空白。
- 学会什么：能说出「谁被打断去服务」为什么是独立问题。
- 代码锚点：无（理论章）
- 教学要点：用「tick 进来找不到记账对象」说明本篇动机（纯理论陈述，不设独立失败对照）。

### 1.2 两张表、一组状态位与容量

- 讲什么：261 进程槽、64 特权槽与 16 位状态的容量与索引关系。
- 学会什么：能解释为什么是编译期定容静态数组。
- 代码锚点：`os/kernel/src/proc_table.rs:const NR_PROCS`
- 教学要点：先给三层约束，再给容量数值。

### 1.3 boot image 清单

- 讲什么：编译期写死的 17 项清单与两类成员。
- 学会什么：能区分清单成员的类型与顺序语义。
- 代码锚点：`minix3/minix/include/minix/type.h:boot_image` + `os/arch/src/arch/boot.rs:struct EntrySpec`（C→Rust 对位）
- 教学要点：用「清单顺序决定编号」说明不可交换。

### 1.4 本篇终点状态

- 讲什么：进程就位但暂停（四道抑制位仍在）。
- 学会什么：能说出终点与运行态的边界。
- 代码锚点：`os/kernel/src/lib.rs:fn init_proc_and_boot`
- 教学要点：点明解除责任在后续篇而非本篇。

### 1.5 本篇范围与可安全跳过

- 讲什么：调度/IPC/用户态运行时外指他篇。
- 学会什么：能判断某问题归属本篇还是后续篇。
- 代码锚点：无（范围章）
- 教学要点：用明确指针替代就地展开。

## Ch2 大纲（C 源码分析）

### 2.0 存储约束与容量

- 讲什么：编译期定容的三层约束。
- 学会什么：能解释零堆启动对数据结构的要求。
- 代码锚点：`os/kernel/src/proc_table.rs:struct ProcessTable`
- 教学要点：由约束推出定容选择。

### 2.1 struct proc 字段全集

- 讲什么：字段分组与各自语义。
- 学会什么：能为某字段找到它的读者。
- 代码锚点：`minix3/minix/kernel/proc.h:proc` + `os/kernel/src/proc.rs:struct KProcess`（C→Rust 对位）
- 教学要点：按用途分组讲，不逐字段罗列。

### 2.2 p_rts_flags 16 位逐位

- 讲什么：每位谁置位、谁解除。
- 学会什么：能由位值反推抑制来源。
- 代码锚点：`minix3/minix/kernel/proc.h:proc` + `os/kernel/src/proc.rs:struct KProcess`（C→Rust 对位）
- 教学要点：用「全零才可运行」收束。

### 2.3 struct priv 31 字段与模板族

- 讲什么：权限字段与模板授予关系。
- 学会什么：能说明某权限从何而来。
- 代码锚点：`minix3/minix/kernel/priv.h:s_proc_nr` + `os/kernel/src/kpriv.rs:struct KPriv`（C→Rust 对位）
- 教学要点：先讲模板再讲字段。

### 2.4 boot image 静态表与顺序

- 讲什么：17 项清单与三套编号映射。
- 学会什么：能把清单序号映射到 proc 号。
- 代码锚点：`minix3/minix/include/minix/type.h:boot_image` + `os/arch/src/arch/boot.rs:struct EntrySpec`（C→Rust 对位）
- 教学要点：用映射表消除编号混淆。

### 2.5 proc_init 清表流程

- 讲什么：261 槽的清零与初值设置。
- 学会什么：能复述清表顺序。
- 代码锚点：`minix3/minix/kernel/proc.c:proc_init`
- 教学要点：以「清表为何必须先于填充」说明次序。

### 2.6 boot 循环 12 动作

- 讲什么：逐项填充的动作序列与抑制位设置。
- 学会什么：能定位某字段在哪一步被写入。
- 代码锚点：`minix3/minix/kernel/main.c:cstart` + `os/kernel/src/lib.rs:fn init_proc_and_boot`（C→Rust 对位）
- 教学要点：按动作编号走查，不重复字段语义。

### 2.7 arch_boot_proc 与 VM ELF 装载

- 讲什么：CPU 上下文初始化与内核亲自装载 VM 的理由。
- 学会什么：能解释为什么不让 VM 自己装载。
- 代码锚点：`minix3/minix/kernel/arch/i386/protect.c:arch_boot_proc` + `os/arch/src/arch/boot.rs:fn load_vm_elf`（职责不同，C 是上下文写入、Rust 是 ELF 装载）
- 教学要点：用逐页装载与共享边界页说明内核职责。

### 2.8 endpoint/generation 与常量体系

- 讲什么：端点编号、代次与槽位常量的关系。
- 学会什么：能解释 generation 防复用错误的机制。
- 代码锚点：`minix3/minix/kernel/proc.h:proc` + `os/kernel/src/proc_table.rs:const NR_TASKS`（C→Rust 对位）
- 教学要点：由槽位重用风险引入 generation。

### 2.9 本章归纳

- 讲什么：C 事实到 Rust 决策的映射总表。
- 学会什么：能把每条 C 机制对位到设计取舍。
- 代码锚点：`minix3/minix/kernel/proc.c:proc_init` + `os/kernel/src/lib.rs:fn init_proc_and_boot`（C→Rust 对位）
- 教学要点：以「C 做了什么 → Rust 拆成什么」收束。
