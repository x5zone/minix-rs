# 04-platform-discovery — Ch5 大纲

## 本质 / 大纲原则

平台发现的保证分散在宿主单测、来源分类测试与真机门链三层；本章把每条发现不变量映射到可执行证据。

## 构件声明

- 章首第一句：本篇从“发现跑过不等于来源正确”出发，追问每条发现契约由哪层证据守住。
- 小结声明：需要 —— 三层证据分工是判断发现语义成立的总纲。
- 术语候选：宿主单测；来源分类测试；真机门链；Frozen 发布
- 失败对照位置：无

## Ch5 大纲（测试要点）

### 5.1 宿主单测

- 讲什么：ACPI/DTB 解析的宿主单测覆盖。
- 学会什么：能说出每层证明的语义。
- 代码锚点：`os/libs/minix-boot/src/boot_storage.rs:struct BootStorage`
- 教学要点：先讲覆盖再讲边界。

### 5.2 来源分类测试

- 讲什么：多来源分类与不透明标签的测试。
- 学会什么：能对应三来源一接口。
- 代码锚点：`os/libs/minix-boot/src/memmap_source.rs:fn audit_source_coverage`（多来源分类校验）与 `os/libs/minix-boot/src/platform.rs:struct PlatformDescKind`（不透明 u32 标签）
- 教学要点：用反例说明必要性。

### 5.3 真机门链

- 讲什么：三架构发现的真机路标。
- 学会什么：能从路标反推发现阶段。
- 代码锚点：`os/kernel/src/lib.rs:fn kmain_verify`（真机门链的裸入口；阶段 A–D 的路标点由 `boot_stage!` 宏打印）
- 教学要点：先讲路标顺序再讲失败定位；点明三架构入口与路标名各异、发现不变量的语义同一。
