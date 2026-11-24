DOC: 01-boot-shim-bootstrap.md
CHAPTER: 6
INPUT-SHA256: 2a3a6fd1f29830d4639d0043ce5f6464648ed181d6c244a0f826497b5d85c7d2
HARD-REJECTIONS: 0
VERDICT: READABLE

以下行号均指本章切片 ch6-5fc84ca3.md（共 201 行）。诊断章的价值全在“按现象查路标、按路标查命令”，本报告按这两类查表逐项核对。

## 下游作者需要的五个事实与查找路径

1. 某个串口里程碑字符串属于哪条腿、在哪段代码打印。
   查找路径：§6.1 第 33–54 行表，列头是“输出 / 阶段 / 适用腿 / 位置”，19 行；多数行在“适用腿”列明写“UEFI 发送腿”“三条 v1 发送腿”“仅直核面”“仅 aarch64”等限定。`entering scheduler` 在第 53 行，`param_buf bytes=… first=…`（两个前导空格、无 `boot-shim:` 前缀）在第 54 行。可查，是本章最强的查表面。
2. EBS 前后两条输出通道，以及 `raw_serial` 与 `raw_serial_line` 的区别。
   查找路径：第 19 行说两条通道按 `ExitBootServices` 分界、U-Boot shim 与两个直核面没有 EBS；第 29 行说两者的差别在“等不等发送侧腾空、补不补 `\r`”，并给 aarch64 上共用发射器的例外；第 22–27 行给 `raw_serial` 的汇编与 SAFETY 依据。可查。
3. 给定失败模式，现场信号是什么、下一步查什么。
   查找路径：§6.3 第 92–107 行表，列头是“失败模式 / 触发点 / 现场信号 / 下一步确认”；前两行是 C 原作失败模式，第 90 行明说“重写产品没有这两个触发点，排查重写链时直接跳过”。可查。
4. 三层排查各用什么命令、看什么关键行。
   查找路径：§6.4 第 115–160 行。第一层五条脚本在第 119–123 行，关键行注释在第 124–128 行；第二层 `-d int,mmu,cpu_reset -D qemu.log` 在第 146 行，关键行在第 148 行；第三层 `-s -S` 与三条 GDB 断点在第 152–157 行。可查，但第二、三层只给 riscv64 命令（见下）。
5. `step1+2` 到底证明什么、不能证明什么。
   查找路径：第 56 行说它是 `build_bootstrap_root_and_enable` 在跳转前打印、不是“已经在独立镜像里”的信号；第 64 行给两种可能的读法；第 66 行说这段间隙没有专用发送侧路标，是已知诊断边界。可查，三处说法一致。

## 缺失的查找路径与歧义标签

- 第二、三层命令只有 riscv64 版。第 146 行与第 152 行的 QEMU 调用都是 `-machine virt … -kernel image.elf`；而第一层的主力是 x86_64 与 aarch64 UEFI（第 119–120 行），它们从 pflash 磁盘镜像起，没有 `image.elf` 可以 `-kernel`。章内没有 x86_64 UEFI 的 `-d int` 命令，也没有“如何把 GDB 连到 x86 UEFI 会话”的成品命令；第二层的“关键行”也只给 RISC-V 的 `riscv_cpu_do_interrupt: hart:0…`（第 148 行）。按 MINOR 记，理由见 HARD 说明；但这仍是本章最该补的速查缺口——排障读者最常面对的是 x86_64 UEFI 腿。
- “位置”列的锚点粗细不一。第 45 行把符号写进链接路径（`[boot_validate_and_prepare](<os/kernel/src/lib.rs:fn boot_validate_and_prepare>)`）；第 49、50、52、53 行只写 `lib.rs` 或 `os/kernel/src/lib.rs`，不带符号（`lib.rs` 在仓库里不止一处）；第 96 行 `loader.rs:load_boot_modules_into`、第 98 行 `BootAlloc::alloc`、第 106 行 `ebs_map` 没有仓库相对路径。第 60 行的两条 `grep` 只覆盖部分行，且第 60 行自己说 `ebs_pair.rs`、`opensbi_helpers.rs`、`uboot_main.rs` 要按各行位置单独核对。下游按“位置”列去找会撞空或只能找到整个文件。按 MINOR 记。
- 术语表（第 195–201 行）只收 EBS、裸串口、里程碑路标、`-d int`、生产腿、v1 腿/直核面、`CR2`/`epc`；§6.1 表的“适用腿”列与 §6.3 大量使用的 `发送腿`/`接收腿`/`Side`/`high-half` 未收。这些词在第 3 章有定义，但本章作为独立查表使用时不複述。按 MINOR 记。
- 第 31 行说“清单里没有独立的 step3 路标——开分页夹在 `step1+2` 与 `step4` 之间”，第 49 行的 `kernel: step1+2 mappings ok` 与第 50 行的 `kernel: step4 DM coverage ok` 确实没有 step3 行；但第 21 行的类型名为 `step4 DM coverage (additive on active root)` / `DM ok, jumping to kmain` 的注释在第 47 行，不在第 50 行。查“step4 有几种文案”要并读第 47、50、52 行三处。按 MINOR 记。

## HARD 说明

HARD 为 0。对第一条缺口做过降级判断：第二层工具（`-d int`）与第一层 x86_64/aarch64 命令行都在章内，把它们拼成成品命令是机械步骤；本章也从未声称 x86 会打印 RISC-V 的 `riscv_cpu_do_interrupt` 行。缺的是逐腿可复制命令，不是无法推导的事实，因此按 MINOR 计并在上条写明。若编委会认定“可复制命令”必须五条腿齐全，应把这一条升为 MAJOR 并计入 HARD。

第 53 行的 `entering scheduler` 与第 54 行的 `param_buf` 读数行已经在表内，第 6 章与第 5 章 §5.4 的路标集合对齐；冻结前若要改第 5 章判据列，必须同步改本章第 33–54 行的表。
