# 01-boot-shim-bootstrap — Ch6 大纲

## 本质 / 大纲原则

诊断章按现象查，不按正文顺序读；每条命令要说出它能证明什么、不能证明什么。

## 构件声明

- 章首第一句：前面都是顺读的讲解，这一章反过来：从你看到的现象出发定位阶段。
- 小结声明：需要 —— 现象→小节路由表；章末落一张现象到 §6.1–§6.5 的路由表。
- 术语候选：EBS 分界：引导服务退出前后的边界；路标：脚本与内核打印的阶段标记；panic 路径：交接前后失败时只走裸串口的可读信号
- 失败对照位置：无
- 边界说明：§6.5 只列诊断反例与 panic 重入边界，不重开 Ch3 的设计失败对照。

## Ch6 大纲

### 6.1 EBS 分界、两种裸串口写法与里程碑清单

- 讲什么：先讲 EBS 分界只在 UEFI 发送路径上：UEFI 在 `pair_and_classify` 内完成 `ExitBootServices`，EBS 前是固件控制台（`uefi::println!`），EBS 后改用裸串口；U-Boot shim 与两个直核面没有 EBS，只有裸串口。再给一张「阶段 → 串口输出/路标 → 能证明 → 不能证明」的表：`boot-shim: kernel loaded (entry staged)`、`[raw] entering kernel image v1`、第二组 `kernel: v0` 与 `### minix-rs kernel-image: resuming high-half boot…`、`entering scheduler` 等关键行，并逐行标明适用路径（UEFI 发送/接收、U-Boot shim、两条直核面）。两种裸串口写法按架构与阶段分：x86_64 上 `raw_serial` 不等发送侧、不补 `\r`（用于 `[raw]` 行），`raw_serial_line` 等发送侧腾空并在 `\n` 前补 `\r`（panic 路径）；aarch64 上二者共用带节流发射器，差别只剩补 `\r`；riscv64 上 `raw_serial` 走 `early_console::write_str`（在 `\n` 前自动补 `\r`，等待与否由 SBI 控制台决定），`raw_serial_line` 走同一发射器并在 `\n` 前补 `\r`；`[raw]` 行与 panic 行在各路径上的实际写法按架构不同，表中逐路径标注。失败形态：把 `kernel:` 前缀或 `kernel: step1+2 mappings ok` 当成“已进入独立镜像”；删去 `[raw] entering kernel image v1` 时按 `[raw] arena=…`、`kernel: v4 capability facts ok`、`kernel: step1+2 mappings ok` 三档读停点。
- 学会什么：拿到一段串口日志，先按 EBS 与适用路径确认分界，再判断每条路标能证明到哪一步、不能证明什么。
- 代码锚点：`os/boot-shim/src/ebs_pair.rs:pair_and_classify`；`os/boot-shim/src/lib.rs:raw_serial`；`os/plat/src/riscv64/early_console.rs:write_str`；`os/kernel/src/lib.rs:boot_stage`
- 教学要点：按阶段给路标，不按调用顺序列；表每行注明适用路径与不能证明什么；不把 `step1+2` 或 `kernel:` 前缀当归因终点。

### 6.2 panic 路径

- 讲什么：四条 panic 入口，逐条给消息、触发点、对应不变量与交接前后位置：① UEFI 发送侧 boot-shim panic `boot-shim panic: <消息>`（`os/boot-shim/src/main.rs:panic`），交接前、EBS 前后都可能触发；固定 256 字节栈缓冲，超长丢尾，经 `raw_serial_line` 输出，不分配、不调固件服务；由触发点对应不变量自述（例如二次填充与预算失败属 D-I3）。② U-Boot shim 发送侧 panic `boot-shim(uboot) panic: <消息>`（`os/boot-shim/src/uboot_main.rs:panic`），交接前、无 EBS；固定 200 字节栈缓冲，经 `raw_serial`/`raw_serial_line` 输出后停机。③ `### minix-rs kernel image: PANIC — <消息> — halting`（`os/kernel-image/src/main.rs:panic`），交接后接收端已开始执行，经 early console 输出；触发点决定失败归因，输出带消息与位置。④ `KernelInfo: declared RAM authority … has no source records` / `does not cover the projected map`（`os/libs/minix-boot/src/kernel_info.rs:validate_view`），接收侧解码后、建表前由 D-I2 来源可追溯拒绝；同层区间非法（`is not ascending` / `has overlapping ranges` / `is not page-aligned`）由 D-I4 校验先于消费拒绝。识别判据：消息是否带阶段前缀或字段/authority 名、是否给出期望与实际；诊断钩子分两侧（boot-shim 与内核各有 `.bss`，shim 侧未注册不是早期 panic 信号，直核路径未注册才是）。
- 学会什么：能从 panic 消息前缀、字段与位置判定触发在交接前还是交接后、由哪条不变量拒绝。
- 代码锚点：`os/boot-shim/src/main.rs:panic`；`os/boot-shim/src/uboot_main.rs:panic`；`os/kernel-image/src/main.rs:panic`；`os/libs/minix-boot/src/kernel_info.rs:validate_view`
- 教学要点：先给三条入口的消息形态与判据，再给固定缓冲、裸串口与诊断钩子的理由；不给堆栈流水账。

### 6.3 典型失败模式

- 讲什么：本章统一引用设计侧 D-I1–D-I4（与 §1.2 接收侧 I1–I4 编号独立）。三类现象各给一条映射：来源缺失 → D-I2（`KernelInfo: declared RAM authority … has no source records` 或覆盖审计拒绝）；区间非法 → D-I4（解码后校验、建表前的 `is not ascending` / `has overlapping ranges` / `is not page-aligned` 拒绝）；交接后数据错 → D-I3（`report()` 只暴露已提交前缀、`store_kernel_info` 落盘六块完整；切片读回全零属此类），若为 wire 值截断或字段错位则回 D-I1。再按 Rust 链的失败模式表给「触发点 → 现场信号 → 下一步确认」：模块/内核 ELF 缺失、bump 耗尽或未注册、v1 信封/载荷无效、发送侧走完接收端未起、bootstrap 区间重叠、大页阶梯无档、页表切换后取指故障、固件不设 WRITE_BACK 导致来源缺失、`KernelInfo` 切片全零；C 原作两条（`boot.cfg` 指令次序、`head.S` 压栈次序）只作 §2.1/§2.2 对照，排查 Rust 链时跳过。
- 学会什么：把一个现场现象映射回 D-I1–D-I4 中的一条，并按失败表选下一步确认。
- 代码锚点：`os/libs/minix-boot/src/kernel_info.rs:validate_view`；`os/kernel/src/lib.rs:store_kernel_info`
- 教学要点：一现象一问；每条给触发点、现场信号、下一步确认；C 原作两行只作对照。

### 6.4 可复制命令

- 讲什么：按“串口捕获 → 异常与页表 → GDB”三层给命令清单，每条写清命令、运行环境、预期输出、退出状态与能证明/不能证明。环境前提：宿主 Linux，QEMU 三架构；UEFI 用 OVMF/AAVMF pflash（VARS 复制为可写副本），riscv 直核脚本走 OpenSBI `-bios default -kernel`，U-Boot 脚本用宿主 U-Boot；需要已构建的 `kernel.elf`、`disk.img`、`dtc`/`fdtput` 或测试内核。第一层（五条脚本逐条列出，退出码统一 0=PASS、1=FAIL、2=SKIP；SKIP 是前置件缺失或宿主兼容缺口，看原因，不当失败）：① `test-shim-bootmarks-x86.sh` 前置 `qemu-system-x86_64`、`mdir`（mtools）、OVMF，预期 `### TEST_RESULT: PASS test-shim-bootmarks-x86 ###` / `FAIL`；② `test-shim-bootmarks-aarch64.sh` 前置 `qemu-system-aarch64`、`mdir`（`D1_DUMPDTB=1` 还需 `mcopy`）、AAVMF，预期 `### TEST_RESULT: PASS test-shim-bootmarks-aarch64 ###` / `FAIL`；③ `test-riscv64-uboot.sh` 前置 `qemu-system-riscv64`、`mkimage`、`mkfs.vfat`、`mdir`、U-Boot，预期 `RESULT: PASS (riscv64 U-Boot chain: …)` 或 `FAIL:`，串口判据是 `### TEST_RESULT: PASS hello-boot-riscv64 ###`；④ `test-riscv64-uboot-shim.sh` 前置同上加 smode `uboot.elf`，预期 `RESULT: PASS (D-73 … 6/6 markers …)` 或 `FAIL: progress stalled…`，判据是 `boot-shim: uboot leg enter`、`boot-shim: table built (MNXBOOT1`、`boot-shim: kernel + 12 modules loaded`、`boot-shim: [raw] entering kernel image v1`、`### minix-rs kernel-image: resuming high-half boot (handoff v1 arena, riscv64)`、`entering scheduler` 六标记；⑤ `test-kernel-image-riscv64-bootface.sh` 走 OpenSBI `-bios default -kernel`，前置 `qemu-system-riscv64`、`dtc`、`fdtput` 与 kernel ELF、不依赖 U-Boot，预期 `### TEST_RESULT: PASS test-kernel-image-riscv64-bootface ###` / `FAIL`（表址行与失败行序）。第一层回答“哪一步没走到”，不证明真实硬件与覆盖范围外路径。第二层：裸 QEMU `-d int,mmu,cpu_reset -D qemu.log`，预期出现 `riscv_cpu_do_interrupt` 等异常记录，回答“卡住时 CPU 在做什么”，不证明未产生异常时的输出通道或更早停机。第三层：`-s -S` 加 `target remote :1234`，断点 `kernel::rust_image_main`、`minix_kernel::arch_boot`、`minix_kernel::arch_boot_resume_high_half`，核对 `KernelInfo` 字段与 `root_page`，回答“值是什么”，不能替代第二层的故障地址。
- 学会什么：不把绿色输出误读成全链通过；能按现象选层，并为每条命令说出环境、预期与边界。
- 代码锚点：`os/boot-shim/src/uefi_helpers.rs:prepare_and_enter_kernel_image`；`os/kernel/src/lib.rs:boot_stage`
- 教学要点：命令、环境、预期成套；每条命令紧跟能证明/不能证明；只展开有学习价值的关键行。

### 6.5 反例与边界

- 讲什么：两类诊断反例。① 误读路标：只看路标不看分界（把 `step1+2` 或 `kernel:` 前缀当成已进入独立镜像）；把 SKIP 当失败（SKIP 是宿主兼容缺口，须看版本与原因）；只看 panic 文本不看阶段与期望值。② panic 路径重入：在 panic handler 里调用 `format!` 或固件服务，第二次故障覆盖原始消息；正确路径是固定栈缓冲 + `raw_serial_line` + 可选诊断钩子。边界：panic 只走裸串口，不碰可能已失效的固件通道；与 §6.1/§6.2 回指，不重开 Ch3 的设计失败对照。章末落现象→小节路由表：无输出或停在某路标 → §6.1；出现 panic 文本 → §6.2；报来源缺失/区间非法/交接后数据错 → §6.3；要选命令与预期 → §6.4；误读判据或 panic 重入 → §6.5。
- 学会什么：识别误读路标与 panic 重入两类反例，并说出诊断判据的边界。
- 代码锚点：`os/boot-shim/src/main.rs:panic`；`os/boot-shim/src/lib.rs:raw_serial_line`
- 教学要点：只讲有学习价值的反例；与 §6.1/§6.2 回指，不重复。

## 审查

三架构: 无新语义（本章是诊断章，不引入新机制；§6.1 的阶段路标与 §6.4 的命令按各自固件路径实现不同，判据与失败归因同一，实现各异、语义同一）。
大纲必须过 instructional-outline + editor-outline + reader-b 三份 3/3（`HARD-REJECTIONS: 0`）；
`INPUT-SHA256` 等于大纲 sha。
