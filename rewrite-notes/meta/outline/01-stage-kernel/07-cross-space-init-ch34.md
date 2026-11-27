# 07-cross-space-init — Ch3&&Ch4 大纲

## 本质 / 大纲原则

32 位的临时窗口生命周期在 Rust 侧被重组成五条决策：常数加法取代借窗口循环、双视图地址空间逼出两个窗口、`DirectMapArch` 只抽象布局差、`map_kernel` 复刻内核映射、阶段 D 从两个函数缩成三条断言；废弃项与存活项逐条交代。

## 构件声明

- 章首第一句：本篇从「临时窗口生命周期为什么能在 Rust 侧消失」出发，追问每条决策守住了什么不变量。
- 小结声明：需要 —— 五条决策与废弃/存活清单是后续测试覆盖与诊断映射的总纲。
- 术语候选：常数加法；双视图地址空间；DirectMapArch；DmRange；三条断言
- 失败对照位置：Ch3（32→64 方向性区别与 `[ARCH]` 取舍处）

## Ch3 大纲（Rust 设计决策）

### 3.1 常数加法取代借窗口循环

- 讲什么：64 位下跨空间访问的直接计算。
- 学会什么：能解释循环为何消失。
- 代码锚点：`os/arch/src/arch/boot_dm.rs:struct DmRange`
- 教学要点：用 32 位循环做失败对照。

### 3.2 双视图地址空间

- 讲什么：U/S 位一次一值逼出两个窗口。
- 学会什么：能说明两个窗口为何不可合并。
- 代码锚点：`os/arch/src/arch/direct_map.rs:trait DirectMapArch`
- 教学要点：由 U/S 位语义推出双视图。

### 3.3 DirectMapArch 只抽象布局差

- 讲什么：接口只表达布局差异、机制留在架构实现。
- 学会什么：能区分语义抽象与硬件机制。
- 代码锚点：`os/arch/src/arch/direct_map.rs:trait DirectMapArch`
- 教学要点：点明实现各异、语义同一。

### 3.4 map_kernel 复刻内核映射

- 讲什么：为何内核无常驻页表。
- 学会什么：能说明复刻的边界。
- 代码锚点：`os/kernel/src/lib.rs:fn arch_boot_impl`
- 教学要点：用「谁需要这张表」说明取舍。

### 3.5 阶段 D 从两函数缩成三条断言

- 讲什么：`arch_post_init`/`memory_init` 被断言化。
- 学会什么：能说出每条断言证明什么。
- 代码锚点：`os/kernel/src/lib.rs:fn current_root_phys`
- 教学要点：由断言反推被消除的机制。

### 3.6 废弃清单与存活项

- 讲什么：逐条交代 C 机制的去留。
- 学会什么：能双向检索废弃与存活。
- 代码锚点：`os/arch/src/arch/boot_dm.rs:trait BootDmInstaller`
- 教学要点：以清单收束，不新增事实。

## Ch4 大纲（实现详解）

### 4.1 DirectMapArch 接口与三架构地址表

- 讲什么：接口签名与三份地址常量。
- 学会什么：能对位三实现到同一 trait。
- 代码锚点：`os/arch/src/arch/direct_map.rs:trait DirectMapArch`
- 教学要点：点明实现各异、语义同一。

### 4.2 阶段 D 入口与全链时序

- 讲什么：入口位置与调用时序。
- 学会什么：能定位阶段 D 的代码落点。
- 代码锚点：`os/kernel/src/lib.rs:fn arch_boot_impl`
- 教学要点：与 §2 的 C 时序对位。

### 4.3 覆盖建立三件套

- 讲什么：`DmRange`、`plan_range_units`、`BootDmInstaller` 的分工。
- 学会什么：能说明三者如何衔接。
- 代码锚点：`os/arch/src/arch/boot_dm.rs:struct DmRange` 与 `os/arch/src/arch/boot_dm.rs:fn plan_range_units` 与 `os/arch/src/arch/boot_dm.rs:trait BootDmInstaller`
- 教学要点：先讲分工再讲调用。

### 4.4 establish_boot_dm 安装次序

- 讲什么：安装次序、验证与调用点。
- 学会什么：能复述安装步骤。
- 代码锚点：`os/arch/src/arch/boot_dm.rs:trait BootDmInstaller`
- 教学要点：与 §3.2 双视图对位。

### 4.5 四个候选源与下溢修复

- 讲什么：候选源的选择与下溢边界的处理。
- 学会什么：能解释下溢为何必须修。
- 代码锚点：`os/arch/src/arch/boot_dm.rs:fn plan_range_units`
- 教学要点：用反例说明下溢后果。
