# 06-proc-init-boot-proc — Ch3&&Ch4 大纲

## 本质 / 大纲原则

C 侧的定容数组、位表与 17 项清单在 Rust 侧被类型化成 `ProcessTable`/`KProcess`/`KPriv`、`ProcKind`/`EntrySpec` 与 8 子结构；四道抑制位的就位与解除责任被显式分开，FPU 模型按三架构各自演化但语义同一。

## 构件声明

- 章首第一句：本篇从「定容 C 结构为什么要类型化重建」出发，追问每条边界守住了什么不变量。
- 小结声明：需要 —— 类型化、索引化与抑制位责任分离是后续测试覆盖与诊断映射的总纲。
- 术语候选：ProcessTable；KProcess；KPriv；ProcKind；抑制位
- 失败对照位置：Ch3（FPU 模型与 `[ARCH: K-4/K-2]` 的取舍处）

## Ch3 大纲（Rust 设计决策）

### 3.1 两张表的存储

- 讲什么：编译期定容 + 索引化访问。
- 学会什么：能解释为什么不用指针与堆。
- 代码锚点：`os/kernel/src/proc_table.rs:struct ProcessTable`
- 教学要点：由零堆约束推出定容与索引选择。

### 3.2 权限模板与能力授予

- 讲什么：模板族到具体槽位的授予路径。
- 学会什么：能定位某权限的授予来源。
- 代码锚点：`os/kernel/src/kpriv.rs:struct PrivTable`
- 教学要点：先讲模板再讲槽位。

### 3.3 RTS/MF 位图类型化

- 讲什么：位表的类型表达与解除责任。
- 学会什么：能由位值反推抑制来源。
- 代码锚点：`os/kernel/src/proc.rs:struct KProcess`
- 教学要点：用「全零才可运行」收束。

### 3.4 boot image 类型重建

- 讲什么：`ProcKind` + `EntrySpec` 对清单的类型化。
- 学会什么：能区分清单成员类型与编号。
- 代码锚点：`os/arch/src/arch/boot.rs:enum ProcKind` 与 `os/arch/src/arch/boot.rs:struct EntrySpec`
- 教学要点：用反例说明类型重建防住了什么错。

### 3.5 CPU 上下文三函数收敛

- 讲什么：三个 C 函数收成 trait 与自由函数。
- 学会什么：能对位 C 三函数到 trait 方法。
- 代码锚点：`os/arch/src/arch/boot.rs:trait CpuContextArch`
- 教学要点：先讲共同接口再讲三架构实现。

### 3.6 FPU 策略不翻译 32 位模型

- 讲什么：三架构懒初始化模型与 `[ARCH: K-4]`。
- 学会什么：能解释为什么不照搬 `fnsave/fxrstor`。
- 代码锚点：`os/arch/src/arch/boot.rs:trait CpuContextArch`
- 教学要点：点明实现各异、语义同一；文档/设计/代码三处标记一致。

### 3.7 VM ELF 装载错误模型

- 讲什么：逐页装载的错误传播与共享边界页。
- 学会什么：能说明错误由谁处理。
- 代码锚点：`os/arch/src/arch/boot.rs:fn load_vm_elf`
- 教学要点：用失败对照说明为何不吞错。

### 3.8 零堆启动工程实现

- 讲什么：静态数组、无分配路径与常量表达。
- 学会什么：能识别运行期分配被排除的地方。
- 代码锚点：`os/kernel/src/proc_table.rs:const NR_PROCS`
- 教学要点：把约束还原为代码可见的形状。

### 3.9 四道抑制位与解除责任

- 讲什么：就位时的抑制与后续篇的解除。
- 学会什么：能说出某位由谁解除。
- 代码锚点：`os/kernel/src/proc.rs:struct KProcess`
- 教学要点：用「谁负责解除」明确跨篇边界。

### 3.10 KPriv 8 子结构

- 讲什么：子结构划分与 wire 边界。
- 学会什么：能定位某权限字段所属子结构。
- 代码锚点：`os/kernel/src/kpriv.rs:struct KPriv`
- 教学要点：按子结构分组讲，不逐字段罗列。

### 3.11 调度与统计字段

- 讲什么：哪些字段属调度、哪些属统计。
- 学会什么：能判断某字段的读者在哪篇。
- 代码锚点：`os/kernel/src/proc.rs:struct KProcess`
- 教学要点：用读者反推字段归属。

### 3.12 boot→running 转换形状

- 讲什么：从就位到可运行的转换条件。
- 学会什么：能复述四道闸的解除次序。
- 代码锚点：`os/kernel/src/lib.rs:fn init_proc_and_boot`
- 教学要点：以「就位但暂停」为起点讲转换。

### 3.13 fork 与上下文继承

- 讲什么：CPU 上下文在 fork 中的继承规则。
- 学会什么：能区分继承与重建的字段。
- 代码锚点：`os/arch/src/arch/boot.rs:trait CpuContextArch`
- 教学要点：用反例说明继承错会怎样。

### 3.14 C→Rust 去向表

- 讲什么：章末总表汇总各决策的 C 对应物。
- 学会什么：能双向检索 C 机制与 Rust 决策。
- 代码锚点：`os/kernel/src/lib.rs:fn init_proc_and_boot`
- 教学要点：以表收束，不重复前文论证。

## Ch4 大纲（实现详解）

### 4.1 CpuContextArch 三架构实现

- 讲什么：三份上下文实现与 per-arch FPU 策略字段。
- 学会什么：能对位三实现到同一 trait。
- 代码锚点：`os/arch/src/arch/boot.rs:trait CpuContextArch`
- 教学要点：点明实现各异、语义同一。

### 4.2 load_vm_elf 逐页装载

- 讲什么：逐页装载与共享边界页处理。
- 学会什么：能定位装载每一步的代码。
- 代码锚点：`os/arch/src/arch/boot.rs:fn load_vm_elf`
- 教学要点：与 §2.7 的 C 侧对位。

### 4.3 ProcessTable/PrivTable 落地

- 讲什么：两张表的实际存储与访问入口。
- 学会什么：能定位某槽位的访问路径。
- 代码锚点：`os/kernel/src/proc_table.rs:struct ProcessTable`
- 教学要点：与 §3.1 的设计边界逐项对位。

### 4.4 KProcess 字段分组

- 讲什么：字段分组与读者定位。
- 学会什么：能说明某字段为何在此组。
- 代码锚点：`os/kernel/src/proc.rs:struct KProcess`
- 教学要点：按读者分组而非按字母序。

### 4.5 能力授予与 IPC 掩码

- 讲什么：授予路径与掩码落地。
- 学会什么：能解释某端点为何可发。
- 代码锚点：`os/kernel/src/kpriv.rs:struct PrivTable`
- 教学要点：与 §3.2 的模板设计对位。

### 4.6 KPriv 8 子结构与 wire 边界

- 讲什么：子结构在 wire 上的边界。
- 学会什么：能区分跨二进制与本地字段。
- 代码锚点：`os/kernel/src/kpriv.rs:struct KPriv`
- 教学要点：用 wire 边界说明不可随意移动字段。

### 4.7 init_proc_and_boot 走查

- 讲什么：主流程的逐步实例化。
- 学会什么：能按动作序列复述流程。
- 代码锚点：`os/kernel/src/lib.rs:fn init_proc_and_boot`
- 教学要点：逐段对应设计决策，不重复论证。

### 4.8 boot→running 解除

- 讲什么：抑制位的解除与交接。
- 学会什么：能说出解除发生在哪一步。
- 代码锚点：`os/kernel/src/lib.rs:fn init_proc_and_boot`
- 教学要点：明确后续篇的职责边界。

### 4.9 与 Minix3 C 的对照

- 讲什么：C 机制到 Rust 落点的逐项对照。
- 学会什么：能双向检索两侧实现。
- 代码锚点：`minix3/minix/kernel/proc.c:proc_init`
- 教学要点：以对照表收束，不新增事实。
