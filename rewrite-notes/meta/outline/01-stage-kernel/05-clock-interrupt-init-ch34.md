# 05-clock-interrupt-init — Ch3&&Ch4 大纲

## 本质 / 大纲原则

C 侧的三行调用在 Rust 侧被拆成可独立验证的抽象：ClockArch 管硬件定时器、InterruptRouter 与 PerCpuInterruptUnit 分授权与每 CPU 应答、ArchInit 是阶段 trait；三段分离让「编程、注册、放行」各自可失败、可诊断，三架构实现各异但语义同一。

## 构件声明

- 章首第一句：本篇从「三行 C 调用为什么要拆成八条 Rust 决策」出发，追问每条边界守住了什么不变量。
- 小结声明：需要 —— 三段分离与接口拆分是后续测试覆盖与诊断映射的总纲。
- 术语候选：ClockArch；InterruptRouter；PerCpuInterruptUnit；ArchInit；三段分离
- 失败对照位置：Ch3（三档术语与 `[ARCH: K-1/K-2/K-3]` 的取舍处）

## Ch3 大纲（Rust 设计决策）

### 3.1 ClockArch：软件状态与硬件定时器分开

- 讲什么：ClockState 与 ClockArch 的职责边界。
- 学会什么：能说出为什么软件状态不碰硬件寄存器。
- 代码锚点：`os/arch/src/arch/clock.rs:trait ClockArch`
- 教学要点：用「若在软件状态里编程定时器会怎样」做失败对照。

### 3.2 DEFAULT_HZ 用编译时常量

- 讲什么：频率常量与构造器里的范围守卫。
- 学会什么：能解释常量与守卫为什么分处两地。
- 代码锚点：`os/kernel/src/lib.rs:fn clock_state_with`
- 教学要点：先讲常量的编译期确定性，再讲运行期守卫。

### 3.3 控制器拆成 Router 与 PerCpuUnit

- 讲什么：授权路径与每 CPU claim/complete 路径的切分。
- 学会什么：能对位两条路径各自的失败形态。
- 代码锚点：`os/plat/src/interrupt.rs:trait InterruptRouter` 与 `os/plat/src/interrupt.rs:trait PerCpuInterruptUnit`
- 教学要点：用「一条中断线放行需要凑齐哪几样」说明切分理由。

### 3.4 控制器的归宿是全局 IRQ_MANAGER

- 讲什么：注册与分发的全局访问契约。
- 学会什么：能解释为什么不用分散的局部状态。
- 代码锚点：`os/kernel/src/irq_manager.rs:fn dispatch_hardware_irq`
- 教学要点：以「谁来回答这条 IRQ 属于谁」引入全局管理器。

### 3.5 ArchInit 是阶段 trait

- 讲什么：架构杂项的阶段化接口。
- 学会什么：能区分阶段初始化与全局初始化。
- 代码锚点：`os/arch/src/arch/arch_init.rs:trait ArchInit`
- 教学要点：用「阶段边界为何不可越过」说明 trait 的必要。

### 3.6 内存裁剪不进 ArchInit

- 讲什么：内存收尾为何留在独立阶段。
- 学会什么：能判断某动作该归哪个阶段。
- 代码锚点：`os/kernel/src/lib.rs:fn init_post_and_memory`
- 教学要点：用依赖方向而非功能名称划边界。

### 3.7 定时器的三段分离

- 讲什么：编程、注册、放行三段各自独立。
- 学会什么：能说出三段各自的失败现象。
- 代码锚点：`os/kernel/src/lib.rs:fn boot_init_timer`
- 教学要点：先讲段间依赖，再讲可单独诊断的失败。

### 3.8 三架构差异与三档术语

- 讲什么：aarch64 GICv3/Generic Timer、riscv64 PLIC/CLINT/SSWI 与 `[ARCH: K-1/K-2/K-3]` 的落点。
- 学会什么：能对三处标记逐项解码，识别实现各异、语义同一。
- 代码锚点：`os/libs/minix-platform/src/arch/aarch64.rs:struct Gicv3Desc`、`os/libs/minix-platform/src/arch/riscv64.rs:struct PlicDesc` 与 `os/plat/src/arm64/interrupt.rs:const TIMER_IRQ`（该文件头注承载 `[ARCH: K-1]` 的架构演进落点）
- 教学要点：点明实现各异、语义同一；文档/设计/代码三处标记一致。

## Ch4 大纲（实现详解）

### 4.1 init_clock_and_interrupts 逐步走查

- 讲什么：三段在代码里的实际顺序与实例化来源。
- 学会什么：能从代码走查复述 §3 的取舍。
- 代码锚点：`os/kernel/src/lib.rs:fn init_clock_and_interrupts`
- 教学要点：逐段对应设计决策，不重复展开设计论证。

### 4.2 ClockState 的形状

- 讲什么：软件状态字段与访问入口。
- 学会什么：能区分状态与硬件编程。
- 代码锚点：`os/kernel/src/lib.rs:fn clock_state_with`
- 教学要点：由字段推出「为什么不需要硬件」。

### 4.3 ClockArch 三架构实现

- 讲什么：三架构的定时器实现与配置值。
- 学会什么：能对位三个实现到同一 trait。
- 代码锚点：`os/arch/src/arch/clock.rs:trait ClockArch`
- 教学要点：点明实现各异、语义同一。

### 4.4 InterruptRouter 三架构实现

- 讲什么：授权与路由的三架构落点。
- 学会什么：能定位某条 IRQ 的路由实现。
- 代码锚点：`os/plat/src/interrupt.rs:trait InterruptRouter`
- 教学要点：先讲共同接口再讲三份实现。

### 4.5 PerCpuInterruptUnit 三种回答

- 讲什么：claim/complete 在三架构的不同回答。
- 学会什么：能从回答反推硬件语义。
- 代码锚点：`os/plat/src/interrupt.rs:trait PerCpuInterruptUnit`
- 教学要点：用反例说明「不 claim 就 complete」为何错。

### 4.6 ArchInit 三架构实现

- 讲什么：三架构的阶段初始化内容。
- 学会什么：能说出阶段 trait 的实例差异。
- 代码锚点：`os/arch/src/arch/arch_init.rs:trait ArchInit`
- 教学要点：与 §3.5 的设计边界逐项对位。

### 4.7 boot_init_timer 三段

- 讲什么：编程、注册、放行的代码顺序。
- 学会什么：能定位三段各自的代码落点。
- 代码锚点：`os/kernel/src/lib.rs:fn boot_init_timer`
- 教学要点：与 §2.6 的 C 侧三段对位。

### 4.8 register_hook 注册路径

- 讲什么：钩子注册到全局管理器的路径。
- 学会什么：能解释注册与分发的衔接。
- 代码锚点：`os/kernel/src/irq_manager.rs:trait IrqNotify`
- 教学要点：用「注册后谁调用」说明必要性。

### 4.9 三架构 TIMER_IRQ 取值

- 讲什么：定时器 IRQ 号的取值与硬件理由。
- 学会什么：能解释数值而非背数值。
- 代码锚点：`os/plat/src/x86_64/interrupt.rs:const TIMER_IRQ`、`os/plat/src/arm64/interrupt.rs:const TIMER_IRQ`、`os/plat/src/riscv64/interrupt.rs:const TIMER_IRQ`
- 教学要点：把数值还原为硬件布线事实。

### 4.10 全局存储与访问契约

- 讲什么：时钟状态的全局访问入口与约束。
- 学会什么：能说出读取时机与前置条件。
- 代码锚点：`os/kernel/src/lib.rs:fn try_clock_state`
- 教学要点：用「过早读取会怎样」说明约束。
