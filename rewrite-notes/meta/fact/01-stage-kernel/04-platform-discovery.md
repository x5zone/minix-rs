# 04-platform-discovery — C 源码事实（fact）

> _dims: 准确性优先，不要求文风。锚点路径相对仓库根；行号不手写。

## F1 发现调用序

- `minix3/minix/kernel/main.c:cstart` 把平台发现放在初始化序列里，先于消费者。
- `minix3/minix/kernel/arch/i386/acpi.c:get_acpi_rsdp` 两次扫描 RSDP，校验和只算 20 字节。

覆盖: ML-1

## F2 ACPI 表索引与 MADT

- `minix3/minix/kernel/main.c:acpi_read_sdt_at` 与 `sdt_count` 用一张 32 位表索引。
- MADT 记录用游标遍历，得到 CPU 拓扑雏形；LAPIC 基址 C 只发现半格。

覆盖: ML-2

## F3 ARM 板级

- ARM 侧由板级常量、板号位域与启动参数决定发现结果；发现结果存进 `machine` 结构。

覆盖: ML-3
