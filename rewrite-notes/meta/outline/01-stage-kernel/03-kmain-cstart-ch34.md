# 03-kmain-cstart — Ch3&&Ch4 大纲

## 本质 / 大纲原则

Rust 侧把 C 的段/页表初始化重表达为 trait 契约与静态表装填；64 位下三张表的去留、顺序依赖拆 trait、地址稳定性成为接口外契约。

## 构件声明

- 章首第一句：本篇从“C 用全局变量建表”出发，追问 Rust 侧如何用类型与 trait 重表达同一初始化语义。
- 小结声明：需要 —— 表去留/顺序拆 trait/地址稳定三条设计线是 Ch4 实现的总纲。
- 术语候选：表去留；顺序依赖 trait；static 装填；用户态入口标签
- 失败对照位置：Ch3.6

## Ch3 大纲（Rust 设计决策）

### 3.1 64 位下三张表的去留

- 讲什么：GDT/LDT/IDT 在 64 位下哪些保留、哪些退场。
- 学会什么：能说明去留理由。
- 代码锚点：`os/kernel/src/lib.rs:fn init_protection`
- 教学要点：先讲硬件事实再讲 Rust 取舍。

### 3.2 顺序依赖拆 trait

- 讲什么：prot_init 与 load 的顺序依赖如何拆成两个 trait。
- 学会什么：能说明拆分的契约边界。
- 代码锚点：`os/kernel/src/lib.rs:fn init_protection`
- 教学要点：用“不拆会怎样”开场。

### 3.6 cstart 拆两个里程碑

- 讲什么：cstart 如何拆成阶段 A/B。
- 学会什么：能对应 C 的调用序列。
- 代码锚点：`os/kernel/src/lib.rs:fn boot_validate_and_prepare`
- 教学要点：失败对照在本节。

## Ch4 大纲（实现详解）

### 4.1/4.2 阶段A与init_protection落地

- 讲什么：阶段 A 与 init_protection 的逐步实现。
- 学会什么：能重建初始化调用链。
- 代码锚点：`os/kernel/src/lib.rs:fn init_protection`
- 教学要点：按调用顺序讲落点。

### 4.3/4.4 GDT/TSS 与 IDT 装填

- 讲什么：x86_64 的表装填与门覆盖。
- 学会什么：能说明表生效路径。
- 代码锚点：`os/kernel/src/lib.rs:fn init_protection`
- 教学要点：先讲装填再讲覆盖。

### 4.6/4.7 三架构与 C 对照

- 讲什么：aarch64/riscv64 落地与 C 语义对照。
- 学会什么：能点明实现各异语义同一。
- 代码锚点：`minix3/minix/kernel/main.c:cstart`
- 教学要点：用对照表收束。
