DOC: 01-boot-shim-bootstrap.md
CHAPTER: 6
INPUT-SHA256: 2a3a6fd1f29830d4639d0043ce5f6464648ed181d6c244a0f826497b5d85c7d2

- 定位：本章回答“引导失败了怎么查”，按用途查、不按执行顺序读；6.1 讲通道与里程碑、6.2 讲 panic 路径、6.3 列失败模式与信号、6.4 给可复制命令、6.5–6.8 是对照/示例/小结/术语（§6.0，第 7 行）。
- 前置依赖：第 1 章 I1–I4；第 2 章 `get_parameters` 与 `pg_*` 五步的接缝；第 3 章五条生产腿、v1 腿与直核面之分；第 4 章入口链与 Step 0–4 编号；第 5 章 5.4 节的五个真机门脚本与 5.5 节的已知诊断边界（§6.0，第 11–15 行）。
- 两条主线的互指：6.3 只给“哪个信号说明什么”，6.4 才给三层捕获手段；复现失败的通用命令统一放在 6.4（§6.3，第 88 行）。

- 通道分界：UEFI 腿上两条通道按 `ExitBootServices` 分界——EBS 之前是固件控制台（`uefi::println!`，经 ConOut，即固件的控制台输出协议），EBS 之后是裸串口；因此里程碑输出分两段（§6.1，第 19 行）。
- U-Boot shim 与两个直核面没有 EBS 这一步，只有裸串口（§6.1，第 19 行；§6.7，第 187 行）。
- 名字易混：`raw_serial` 与 `raw_serial_line` 是同一条裸串口通道内的两种写法，不是两条通道，不要把二者读成“两条路”（§6.1，第 19 行）。
- `raw_serial` 的节选只剩一行 asm `out dx, al`（端口 0x3f8）；被省略的 SAFETY 注释给安全性依据：COM1 数据口是 QEMU/PC 平台的固定 I/O 资源，引导准备阶段 boot-shim 是唯一写者，`out` 指令没有内存副作用（§6.1，第 22–27 行）。
- 两者差别在“等不等发送侧腾空、补不补 `\r`”：`raw_serial_line` 写之前等发送侧腾空（x86_64 读 LSR bit5，有界轮询）并在 `\n` 前补 `\r`，`raw_serial` 在 x86_64 上不等也不补（§6.1，第 29 行）。
- aarch64 上这两个函数共用同一个带节流的发射器（源码注释明写本架构上“等腾空”与“不等”没有区别），差别只剩 `\n` 前补不补 `\r`（§6.1，第 29 行）。
- 选型：`raw_serial` 用于“已经知道自己在写什么、只想尽快留下痕迹”（例如 EBS 之后的第一行），`raw_serial_line` 用于 panic 路径（§6.1，第 29 行；§6.7，第 188 行）。

- 里程碑表每行给源码位置与**适用腿**，这些字符串是排查时的定位依据；清单里没有独立的 step3 路标——开分页夹在 `step1+2` 与 `step4` 之间，源码未单独打点（§6.1，第 31 行）。
- 不少行标“仅直核面”：`kernel: arch_boot entered` 仅 x86_64 测试内核打印（x86_64 的 UEFI 生产接收侧走 `arch_boot_resume_v1`，不打印），`kernel: step0 validate ok` 与 `kernel: step4 DM coverage ok` 同样是直核面的完成标记（§6.1，第 44 行,48,50）。
- `kernel: step2c device window empty (skip)` 仅 aarch64 可能打印（直核与 v1 发送侧；x86/riscv 的 `device_window_regions()` 非空）；`entering scheduler` 是启动链终点（§6.1，第 51 行,53）。
- `  param_buf bytes=… first=…`（两个前导空格、无 `boot-shim:` 前缀）是两个直核面的参数源读数（§6.1，第 54 行）。
- v1 腿上 `v0`–`v4` 这组子步打印**两次**：发送侧 `prepare_kernel_image_v1` 跳转前一次，接收侧 arena 解码后（`resume_additive` 内）再一次；出现第二组才是接收端已开始跑；看到 `v4` 不等于看到 `step0`，没看到 `step0` 也不等于没走校验，先确认该腿是否属于“仅直核面”那一列（§6.1，第 45 行,48,56）。
- 分界行：第二组 `v0` 之前必有 `### minix-rs kernel-image: resuming high-half boot…`（x86_64 带 `, x86_64`、aarch64 无后缀、riscv64 带 `, riscv64`），日志不完整时用该行作发送/接收分界（§6.1，第 45–46 行）。
- `kernel-image: step4 DM coverage (additive on active root)` 与 `kernel-image: DM ok, jumping to kmain (high half)` 仅 aarch64 v1 接收腿打印，x86_64/riscv64 的 `resume_after_v1_decode` 给 `resume_additive` 传空串（§6.1，第 47 行）。
- 表的复算命令按文件覆盖多数来源：`grep -n 'uefi::println!\|raw_serial' os/boot-shim/src/main.rs os/boot-shim/src/uefi_helpers.rs` 与 `grep -n 'boot_stage!\|### minix-rs kernel-image' os/kernel/src/lib.rs os/kernel-image/src/main.rs os/kernel-image/src/bootface*.rs`；`ebs_pair.rs`、`opensbi_helpers.rs`、`uboot_main.rs` 需按各行位置列单独核对（§6.1，第 60 行）。
- `build_memmaps` 的 `boot-shim: memmaps conv=… reserved=… unmapped=…`（空表打完整串 `(empty map)`）是测试内核调用时的诊断读数，不进主路径里程碑（§6.1，第 58 行）。

- `step1+2` 陷阱：`kernel: step1+2 mappings ok` 由发送侧 shim 进程内的 `build_bootstrap_root_and_enable` 在**跳转前**打印，三条 v1 发送腿共用；它不是“已经在独立镜像里”的信号（§6.1，第 49 行,64）。
- 判断接收端是否已起，只能看 `step1+2` 之后有没有 `###` 或第二组 `v0`；`kernel:` 前缀同样不代表已在独立镜像里（§6.1，第 64 行）。
- 串口最后一行是 `step1+2` 时有两种可能：“建根完成、还没执行到跳转”与“已经跳转、接收端没出声”，这一行本身区分不了；`step1+2` 之后到 `jump_kernel_image_v1` 之间仍有代码（§6.1，第 64 行）。
- 这段间隙没有专用发送侧路标，是已知诊断边界：CR3 切换后 shim 侧不可观测属 PE/CR3 架构特性，这段由 QEMU `-d int` 异常追踪覆盖、门链全过为实证背书（§6.1，第 66 行）。
- 若 `[raw] entering kernel image v1` 这一行缺失：按三档读串口停点——`[raw] arena=…` 表示还没进调用（仅两条 UEFI 腿有这一档）、`kernel: v4 capability facts ok` 表示已进调用但建根前半、`step1+2` 表示 Step 1/2 已过（建根后半、跳转前）（§6.1，第 62 行）。

- panic handler 用固定 256 字节栈缓冲而不是 `format!`：EBS 之后堆不可用（UEFI 池分配器返回空），`StackWriter` 只做逐字节搬运（§6.2，第 72–79 行）。
- 超出 256 字节丢尾部而不中断格式化过程，源码注释写明“诊断信息截断好于静默”；输出经 `raw_serial_line`（补 `\r` 且等发送侧腾空），只走裸串口、不碰可能已失效的固件通道（§6.2，第 80–81 行）。
- 最后一步尝试诊断钩子，但钩子静态量随 `minix-types` 编进每个二进制各自一份 `.bss`，跨镜像交接后 shim 侧钩子恒未注册——于是兜底信息是*无条件*行为，不携带“早于注册”的诊断含义（§6.2，第 82 行）。
- 内核侧另有注册点：直核家族在 `arch_boot` 入口调 `register_panic_diagnostic`，v1 接收侧在 `resume_additive` 的 `store_kernel_info` 之后调同一函数；因此“未注册”只在直核路径才是“panic 早于注册”的真实信号（§6.2，第 82 行）。
- 由此得到约束：panic 路径不能分配、不能调固件服务，只能纯 CPU 操作加裸串口；否则第二次故障发生在处理第一次故障的过程中，原始 panic 的消息与位置被彻底覆盖（§6.2，第 84 行；§6.5，第 174 行）。

- 失败模式表四列：失败模式 / 触发点 / 现场信号 / 下一步确认；前两行是 C 原作的失败模式（`boot.cfg` 指令次序、`head.S` 的 `push` 次序），重写产品没有这两个触发点，列出只为对照第 2 章 2.1/2.2 节的断言行为，排查重写链时直接跳过（§6.3，第 90–92 行）。
- C 那两行的信号对照本身有教学价值：第一条断言排在命令行解析之后，写了 `cttyline=` 时 panic 由串口同步输出后立即复位，未开串口调试才刷屏等按键；第二条断言在解析之前，串口一定不出声（§6.3，第 94–95 行）。
- 装载类两行：模块缺失给 `boot-shim: required boot module 'X' not found at <路径>`，下一步核盘上 12 个模块名；内核 ELF 读不到给 `required file not found: /EFI/minix/kernel.elf`，下一步核 ESP 与该分区挂载（§6.3，第 96–97 行）。
- 预算类两行：bump 区间耗尽（`BootAlloc::alloc` 返回 `AllocationFailed`）与区间未注册（`enter_kernel_image_v1: bump region not registered`），下一步都复算页数预算（页数 = ceil(镜像跨度 / 2 MiB) + 根/设备窗口页数）与镜像规模（§6.3，第 98–99 行）。
- v1 信封/载荷无效给 `kernel-image: handoff v1 envelope invalid: <变体>` 或 memmap/reserved/modules/platform/param/source 六个分区中任一段的对应行；下一步核对序列化顺序与描述符长度，先看 `[raw] arena=… conv=… res=…` 是否已打印（§6.3，第 100 行）。
- “发送侧走完、接收端未起（无声卡死）”一行的信号：串口最后一行通常是 `step1+2`（卡在 Step 3 `enable` 或跳转），更早则是 `v4` 或 `[raw] arena=…`，接收侧第二组 `v0` 不出现；下一步按三档定位，或到第三层在 `enter_kernel_image_v1`/接收侧委托链下断点（§6.3，第 101 行）。
- 其余行同样一信号一动作：快照位置错给 `conventional memmap [a,b) overlaps bootstrap allocation [c,d)`，下一步核快照调用点在三次分配（root/bump/arena）之后（§6.3，第 103 行）；页表切换后取指故障看 `-d int` 的异常记录，`CR2` 是页错误地址、`EPC` 是异常 PC（§6.3，第 105 行）。
- 三条补充行：boot-shim 镜像被装载在 4 GiB 之上时 `BOOT_IDENTITY_MAP_END` 窗口断言以可读消息 fail-closed（§6.3，第 102 行）；固件不设 `WRITE_BACK` 把内核跨度分类成 `Side` 时 strict 门报 `declared RAM authority … has no source records`，下一步看 `conv/res` 与 WB 位（§6.3，第 106 行）；`KernelInfo` 切片读回全零时 VM 侧 panic `no free memory regions`，下一步核 `store_kernel_info` 是否落了六块（§6.3，第 107 行）。
- 大页阶梯无档：两族前缀 `arch_boot: page-size policy: …`（直核）与 `enter_kernel_image_v1: page-size policy: …`（v1 发送三腿），消息体分 `no kernel page size satisfies the layout` 与 `fallback page size <N> is not supported`（后者表示回退档本身不被硬件支持），下一步跑 `os/kernel-image/check-layout.sh` 的 L3/L4/L5（§6.3，第 104 行）。
- `assert_bootstrap_outside_memmap` 只在两条 UEFI 腿的 `prepare_and_enter_kernel_image` 里运行（配对循环成功之后、建根之前，检查 root/bump/arena 三段），不在 `prepare_boot` 路径、也不在两个直核面；降级为 `debug_assert` 等于把可读坐标换成一次无坐标崩溃，其余三腿本就没有这条消息，但有各自的保护：U-Boot shim 用 ELF 程序头算 LMA 跨度对链接上界与 bump 池做断言，两个直核面用 `place_modules` 的源区间 × bump 池检查，内核侧由 `vm_handoff::classify` 按 `for_each_live_bootstrap` 整段扣除；排查时不要按这条消息去找它们（§6.3，第 109 行）。

- 命令按三层排列：看输出 → 看异常与页表活动 → 看寄存器与内核结构值；前两层给预期输出关键行，第三层给 GDB 断点与要查的字段/寄存器（§6.4，第 113 行）。
- 第一层用五条真机门脚本：`test-shim-bootmarks-x86.sh`、`test-shim-bootmarks-aarch64.sh`、`test-riscv64-uboot.sh`、`test-riscv64-uboot-shim.sh`、`test-kernel-image-riscv64-bootface.sh`；aarch64 直核面不在五条内，由 `test-smp-aps-aarch64.sh` 间接驱动，判据是 SMP 交付（§6.4，第 116–123 行）。
- 第一层关键行：x86 UEFI 至少看 `kernel loaded (entry staged)`、`12 boot modules loaded`、`[raw] entering kernel image v1`、`resuming high-half boot`、`entering scheduler`；aarch64 UEFI 看两条固定标记 + 第三条变体之一；riscv64 三条链判据各不相同——`### TEST_RESULT: PASS hello-boot-riscv64 ###`、六路标、表址行与失败行序（§6.4，第 124–128 行）。
- 缺失关键行时：U-Boot 脚本在宿主兼容缺口时打印 SKIP 原因与 U-Boot 版本、不再回打尾部 20 行；aarch64 脚本打印“出现在/未出现”两行；bootface 脚本回打尾部 20 行。按各脚本的实际输出排查（§6.4，第 129 行）。
- 裸 QEMU 兜底：两条 UEFI 路径按脚本的 pflash 对配置——代码只读、VARS 先复制成可写副本，x86_64 用 `-machine q35`、aarch64 用 `-machine virt,gic-version=3`，两者都带 `-serial stdio`；riscv64 用 `-bios default -kernel`（§6.4，第 131–143 行）。
- 第二层 `-d int,mmu,cpu_reset -D qemu.log`：异常记录形如 `riscv_cpu_do_interrupt: hart:0, async:0, cause:…, epc:0x…, desc=…`；关键行缺失说明 CPU 没产生异常，问题在输出通道或更早的停机（例如 halt 驻留）（§6.4，第 145–149 行）。
- `-d mmu` 的日志量与 `-d int` 不在一个数量级，只用于定位单次页表遍历；`page` 是 user-mode 专用项，system 模式不产生页表遍历（§6.4，第 145 行,165）。
- 第三层 `-s -S` 起 gdbstub：`break kernel::rust_image_main`（`kernel` 是 kernel-image 这个 bin 的 crate 名，裸短名匹配不到 mangled 符号）、`break minix_kernel::arch_boot`（三个 cfg 版本互斥，断点落在当前架构那一份）、`break minix_kernel::arch_boot_resume_high_half`（仅 aarch64 镜像有）；riscv 直核会话改 `break minix_kernel::arch_boot`（§6.4，第 151–157 行）。
- 三层分工：第一层答“哪一步没走到”（里程碑把 shim 动作切成十几段），第二层答“卡的时候 CPU 在做什么”，第三层答“值是什么”（查 `KernelInfo` 字段与 `root_page`：`kern_size`、`memmap` 切片长度、`kern_virt_base + kern_size` 或 `kern_stack_top()` 是否等于镜像尾）（§6.4，第 164–166 行）。
- 只用第三层的反例：页表切换后的故障是“取指即失败”，GDB 断在切换后第一条指令时故障已经发生，`epc`/`CR2` 只有 QEMU 异常记录给；缺第二层，现场只剩“停在了某处”（§6.4，第 168 行）。
- 最小示例：跑 `bash os/qemu-tests/test-shim-bootmarks-x86.sh`，预期关键行依次为 `kernel loaded (entry staged)`、`12 boot modules loaded`、`[raw] entering kernel image v1`、`resuming high-half boot`、`entering scheduler`（§6.6，第 178–183 行）。

- 小结口径：通道按 EBS 分界、U-Boot shim 与直核面只有裸串口；`raw_serial` 尽快留痕、`raw_serial_line` 等腾空并补 `\r` 用于 panic；里程碑按腿标注且 `step1+2` 到跳转之间没有发送侧路标；排查按三层；`assert_bootstrap_outside_memmap` 只在两条 UEFI 腿的发送侧（§6.7，第 187–191 行）。
- 术语可直接复用：EBS 即 `ExitBootServices`，调用后 Boot Services（文件、分配、控制台）全部失效；裸串口在 x86_64 直接 `out` 到 COM1、其它架构写各自 UART；里程碑路标是带固定文案的串口打印；`CR2` 是 x86 页错误地址寄存器、`epc` 是 RISC-V 异常 PC（§6.8，第 195–201 行）。
- 下游口径：五条生产腿见第 3 章 3.6 节；v1 腿 = 跨镜像 arena 交接的三条腿，直核面 = 同镜像直接调 `arch_boot` 的两个直核面（§6.8，第 199–200 行）；接收侧委托链分派见 02 篇 4.5 节、恒等映射覆盖见 02 篇 4.3 节（§6.4，第 166 行；§6.3，第 105 行）。
- 本章明写两处诊断空白——无独立 step3 路标、`step1+2` 到跳转无发送侧路标——它们不能当作“没有执行”的证据，下游解释日志时不得据空白推断执行状态（§6.1，第 31 行,64-66）。
VERDICT: READY
