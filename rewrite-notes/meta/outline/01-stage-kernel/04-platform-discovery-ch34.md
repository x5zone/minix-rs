# 04-platform-discovery — Ch3&&Ch4 大纲

## 本质 / 大纲原则

Rust 侧把 C 的平台发现重表达为“trait 做接口、enum 做存储”；boot-shim 只定位、kernel 自己解析，不透明标签承载多来源交接，全局 Frozen 存最终描述。

## 构件声明

- 章首第一句：本篇从“C 用全局 machine 结构存发现结果”出发，追问 Rust 侧如何用类型与 trait 重表达。
- 小结声明：需要 —— 解析切分/三来源一接口/不透明标签/全局 Frozen 是 Ch4 实现的总纲。
- 术语候选：不透明标签；有序切片；Frozen；能力探测
- 失败对照位置：Ch3.7

## Ch3 大纲（Rust 设计决策）

### 3.1 解析职责切分

- 讲什么：boot-shim 只定位、kernel 自己解析的理由。
- 学会什么：能说明切分边界。
- 代码锚点：`os/boot-shim/src/main.rs:fn main`
- 教学要点：用“不切会怎样”开场。

### 3.2 三来源一接口

- 讲什么：trait 做接口、enum 做存储。
- 学会什么：能说明多来源如何统一。
- 代码锚点：`os/libs/minix-boot/src/platform.rs:enum PlatformSource`（三来源枚举）与 `os/libs/minix-boot/src/platform.rs:trait PlatformDesc`（接口）
- 教学要点：先讲接口再讲存储。

### 3.6/3.7 不透明标签与 Frozen

- 讲什么：多来源交接的标签+切片、全局存储从 AssumeSyncCell 到 Frozen。
- 学会什么：能说明交接与发布的边界。
- 代码锚点：`os/libs/minix-boot/src/boot_storage.rs:struct BootStorage`
- 教学要点：找不到描述时的兜底代价在不透明标签首次出现处（§3.6/§3.7）展开。

## Ch4 大纲（实现详解）

### 4.1/4.2 发现提前与三架构扫描

- 讲什么：发现提到消费者之前、boot-shim 三架构扫描。
- 学会什么：能重建发现调用链。
- 代码锚点：`os/kernel/src/lib.rs:fn kmain`
- 教学要点：按调用顺序讲落点。

### 4.4/4.5 ACPI 与设备树解析

- 讲什么：ACPI/DTB 解析器的实现。
- 学会什么：能说明三来源如何落到实例字段。
- 代码锚点：`os/kernel/src/lib.rs:fn init_protection`
- 教学要点：先讲共同语义再讲差异。

### 4.6/4.7 QemuVirtDesc 与 C 对照

- 讲什么：三份 per-arch 常量表、与 C 的语义对照。
- 学会什么：能点明实现各异语义同一。
- 代码锚点：`minix3/minix/kernel/main.c:cstart`
- 教学要点：用对照表收束。
