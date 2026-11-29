# 04-platform-discovery — 知识范围

- **本篇主线**：
  - ML-1: 内核开机时向硬件追问的四组问题，以及三种固件的三种答法。
  - ML-2: C 侧 `cstart` 的发现调用序、ACPI RSDP/表索引/MADT 遍历与 ARM 板号位域。
  - ML-3: Rust 侧三来源一接口（trait + enum）、不透明标签交接、全局 Frozen 存储的取舍。
- **rerank 来源**：`rewrite-notes/01-stage-kernel/doc_rerank_HY4.md`
- **纳入范围**：Ch1 发现模型；Ch2 的 C 侧 ACPI/板级事实；Ch3 Rust 设计；Ch4 实现；Ch5 测试；Ch6 诊断；Ch7 参见。
- **排除范围**：交接结构本身归 01 篇；镜像布局与高半进入归 02 篇；初始化顺序归 03 篇；失败对照只在 Ch3。
- **越界检查**：本篇不重复前三篇的交接/镜像/初始化总纲；三架构对照点明「实现各异、语义同一」。
- **可核对锚点**：`minix3/minix/kernel/arch/i386/arch_system.c:acpi_init`（C 侧 ACPI 发现调用点）、
  `os/libs/minix-platform/src/global.rs:fn platform_desc`（Rust 三来源一接口的运行时判定入口）、
  `os/libs/minix-platform/src/acpi.rs:test_parse_rejects_bad_rsdp_checksum`（坏表拒绝的具名断言）——
  行号由工具派生，不手写。
