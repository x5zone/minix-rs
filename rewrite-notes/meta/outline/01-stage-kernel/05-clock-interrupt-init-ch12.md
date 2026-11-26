# 05-clock-interrupt-init — Ch1&&Ch2 大纲

## 本质 / 大纲原则

03 篇把「门里有真入口」做完了，但全部中断线仍屏蔽、持久 tick 源还没编程、架构杂项未就绪；本篇用三行 C 调用把这三件事串成不可交换的次序，再说明 Rust 侧如何把它拆成三段并收敛到全局访问契约。

## 构件声明

- 章首第一句：本篇从「能接住异常不等于会接到中断」出发，追问时间粒度与异步通知怎么建立。
- 小结声明：需要 —— 「有门可走」与「有源放行」的区分是后续 C 事实与 Rust 决策不重述的总纲。
- 术语候选：软件时钟状态；全屏蔽；持久 tick 源；三段分离
- 失败对照位置：无

## Ch1 大纲（理论）

### 1.1 03 篇之后缺的三样东西

- 讲什么：软件时钟状态、已知屏蔽态的中断控制器、架构杂项。
- 学会什么：能说出每样为什么必须在这一阶段就绪。
- 代码锚点：无（理论章）
- 教学要点：先讲「缺什么」再讲「三行调用怎么补」。

### 1.2 中断控制器在链上做什么

- 讲什么：「有门可走」与「有源放行」的区别，以及确定屏蔽态的必要。
- 学会什么：能解释控制器为什么必须先于放行建立。
- 代码锚点：`os/kernel/src/irq_manager.rs:fn dispatch_hardware_irq`
- 教学要点：用「先全屏蔽再逐线放行」的失败对照说明次序。

### 1.3 三架构的时钟源与控制器

- 讲什么：x86 的 8259/PIT/APIC、aarch64 的 GICv3/Generic Timer、riscv64 的 PLIC/CLINT/SSWI。
- 学会什么：能对应三架构入口各异、发现与消费语义同一。
- 代码锚点：`os/libs/minix-platform/src/arch/x86_64.rs:struct ApicDesc`
- 教学要点：点明实现各异、语义同一；`[ARCH: K-1/K-2/K-3]` 三处一致。

### 1.4 本篇范围与可安全跳过

- 讲什么：本篇停在放行一条线；tick 后分发与启动收尾外指他篇。
- 学会什么：能判断某问题该留本篇还是转交 14/08/15 篇。
- 代码锚点：无（范围章）
- 教学要点：用后续篇的明确指针替代就地展开。

## Ch2 大纲（C 源码分析）

### 2.1 cstart 的三行调用

- 讲什么：`init_clock` → `intr_init` → `arch_init` 的次序与准备关系。
- 学会什么：能从源码指出哪两步不可交换。
- 代码锚点：`minix3/minix/kernel/main.c:cstart`
- 教学要点：先给调用序，再逐行解释准备关系。

### 2.2 init_clock 只清软件状态

- 讲什么：软件时钟初始化与 `system_hz` 的回退。
- 学会什么：能区分软件状态与硬件编程。
- 代码锚点：`minix3/minix/kernel/clock.c:init_clock`
- 教学要点：用「若在此编程定时器会怎样」说明边界。

### 2.3 intr_init 的十次 outb

- 讲什么：8259 初始化序列与全屏蔽结束态；ARM 一侧的另一种答法。
- 学会什么：能从十次写推出「控制器已知屏蔽态」。
- 代码锚点：`minix3/minix/kernel/arch/i386/i8259.c:intr_init`
- 教学要点：先讲源码 12 行与十次写的对应，再讲结束态的意义。

### 2.4 arch_init 六件事与 system_hz

- 讲什么：x86 侧六件事、ACPI/APIC 相邻两步与对 `system_hz` 的依赖。
- 学会什么：能解释 ARCH_INIT 为何依赖前两步。
- 代码锚点：`minix3/minix/kernel/arch/i386/arch_system.c:arch_init`
- 教学要点：用反向依赖说明「为什么不能先调 arch_init」。

### 2.5 ARM 一侧的同一格

- 讲什么：`arch_init` 与 `intr_init` 在 ARM 一侧的不同答法。
- 学会什么：能对位两架构的同一职责。
- 代码锚点：`minix3/minix/kernel/arch/earm/arch_system.c:arch_init`
- 教学要点：点明实现各异、语义同一。

### 2.6 持久 tick 源不在 cstart

- 讲什么：`boot_cpu_init_timer` 的三段、PIT 校准窗口与它的位置。
- 学会什么：能解释「有源放行」为何是独立阶段。
- 代码锚点：`minix3/minix/kernel/clock.c:boot_cpu_init_timer`
- 教学要点：用三段序列对照「一次性初始化」的误区。

### 2.7 本章归纳

- 讲什么：三行调用与三段分离的对应关系。
- 学会什么：能把 C 事实映射到 Ch3 的 Rust 决策。
- 代码锚点：`os/kernel/src/lib.rs:fn init_clock_and_interrupts`
- 教学要点：以「C 做了什么 → Rust 拆成什么」的对照收束。
