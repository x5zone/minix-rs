# 02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）

> 状态：DESIGN；轴：02 = 内核镜像；01 = 交接载荷；代码注释为英文自解释结论且不含台账编号（与各 `.ld` 头注一致）；宿主测试不覆盖的臂在 Ch2 显式登记；minix-elf 测试只覆盖解析与段枚举，不镜像消费者拷贝/BSS 逻辑；测试模块不保留未使用导入、别名假用、假用型标注、未使用的具名导入或多余 `mut`。
> 前序：`02-design.v3.md`（事实来源，非结构契约）。

## Ch1. 核心抽象

镜像的四个时刻为链接、装载、映射、进入。每个时刻对应哪条不变量、用什么证据判，统一列在 Ch2 的 J1–J4 表（`时刻` 列）；本章只作索引，不重复按时刻切分的表。

## Ch2. 四条不变量

| ID | 时刻 | 不变量 | 判据 | 失败落点 |
|---|---|---|---|---|
| J1 | 链接/装载 | 同一组 `PT_LOAD` 的 `vaddr−paddr` 相等（C 两组；Rust 生产镜像一组） | L3c、L4；`kernel.lds`/`*.ld` 的 `AT()` 一致 | 段拷贝到错误物理地址 |
| J2 | 装载/映射 | Rust 生产镜像跨距 2 MiB 对齐，栈在末段（i386 的 `pg_mapkernel` 按 4MB 大页向上取整（earm 按 1MB section）；`_kern_size` 本身不要求 2 MiB 对齐）；Rust 侧跨度字面量以 `bootface_common::KERN_SIZE` 为准；三份 `.ld` 的 ASSERT 另有同值链接期上界兜底 | L5/L7/L9/L10；L7 要求栈在 `.bss` 尾部（`kernel_boot_stack_top == __bss_end`），栈上方是 2 MiB 对齐填充；L10 对应正文 §2.5 的 C 段归属 | `NoKernelPageSize`；栈落 `.bss` 中间 |
| J3 | 映射 | 映射先于进入 | Step1 恒等/Step2 内核/Step2b（仅 aarch64；其余两架构无此步）/Step2c/Step3 enable | 开分页后取指 fault |
| J4 | 进入 | 换栈与跳转成对且不返回 | 三份 asm；`-> !`；SP/PC/FP 断言 | 返回地址留在旧栈；SP 低半 |

`[ARCH: boot 最小恒等窗口；跨镜像通路不再铺低 4 GiB]`：J3 的 Step 1 只铺实际窗口（`BootWindows`），不继承 C 的 4 GiB 全铺；Direct Map 由内核在 Step 4 单独建立。

`[ARCH: Step 1 supervisor-only、仅设备窗口 DEVICE；不继承 C 的 USER/PWT/PCD]`：Step 1 的 PDE 标志用 supervisor-only，只对登记设备窗口置 `DEVICE`，不继承 C 的 `USER` + `PWT/PCD`。

`[ARCH: ELF 段过滤不继承 C 的 PF_W/PF_X 过滤，所有 PT_LOAD 均装载]`：M-3 的 `segment_iter` 对所有 `PT_LOAD` 无条件产出；C `loadfile` 跳过 `(p_flags & (PF_W|PF_X)) == 0` 的段，三份 `.ld` 的 `.rodata` 是独立 PF_R-only 段，必须装载。

窗口校验：`build_bootstrap_root_and_enable` 首句调用 `BootWindows::check(phys_addr_limit)`（首次映射前对窗口表做一次批量上界预检；`map_huge` 内部另有逐段上界检查），随后直接读 `windows()`；三个调用点各传一次平台上限。宿主负例还钉住窗口越过 `IDENTITY_MAP_END` 时 Step 1 的 boot VA ceiling 断言（`build_bootstrap_root_rejects_window_past_va_ceiling`）。

check_boot_postconditions 拒绝 `kern_virt_base <= kern_phys_base`（宿主负例已钉住），riscv64 跳转里的 `checked_sub(...).expect(...)` 因此只是静态守卫；`PageSize::try_as_usize` 的 `None` 臂仅 32 位可达，宿主测试不覆盖，登记为已知限制。

`BootPageSupport::validate` 只保留运行期物理地址上界检查，静态尺寸关系改由各架构 `HugePages` 实现旁的 const 断言钉住（测试专用 `from_parts` 仅注入运行期回答）；宿主负例覆盖 `phys_addr_limit() == 0`（`detect_boot_page_support` 返回 `InvalidPhysAddrLimit`）。

`BootWindows::push` 用单次 `PhysRange` 构造判空/倒序；`validate` 零上界臂、huge 布局四条件、非法基页与栈顶对齐均有宿主负例，`InvalidBasePageSize` 文档只保留运行期含义。

页大小文字量统一读 `minix_boot::BUMP_PAGE_SIZE`（PT 清零、模块页取整、bump 池尾计算）；`kmain_verify` 按架构精确校验入口 SP，不再只验高地址与对齐。

`module_dest_ok` 的页跨度也读 `minix_boot::BUMP_PAGE_SIZE`（边界用例同源）；`check_boot_postconditions` 的文档同时声明 4 GiB 下界与 `virt > phys` 两条后置条件。

## Ch3. 决策清单

M-8 的栈顶对齐由 `boot_validate_and_prepare` 预检，入口 SP 由 QEMU `kmain_verify` 检查；三个架构的 jump 只保留各自 asm。

| # | 决策 | 档位 | 理由 | C 源锚点 | 备选与否决 | 当前落点 | delta |
|---|---|---|---|---|---|---|---|
| M-1 | 生产脚本保留 `AT()` | 保留 | 装载器按 `p_paddr` 写入；删 `AT()` 会把段体写到 VMA | [`_kern_offset`](minix3/minix/kernel/arch/i386/kernel.lds) | 固定物理基址：多段 LMA 重叠，否决 | `os/kernel-image/*.ld` | — |
| M-2 | 三形态链接脚本 | 重设计 | 三份脚本的差异只在基址常量及其 VMA 约定（bootface 基址、DRAM/BUMP 边界与链接脚本由宿主测试逐值对账）（x86_64 首段 VMA 含物理基址，aarch64/riscv64 不含）、收段/丢弃清单与 `OUTPUT_ARCH`（`riscv64.ld` 头注列出完整清单，`build.rs` 同此口径） | [`kernel.lds`](minix3/minix/kernel/arch/i386/kernel.lds)、[`kernel.lds`](minix3/minix/kernel/arch/earm/kernel.lds) | 合并模板 + `build.rs --defsym`：可行，但新增生成层并须同步 `check-layout.sh` 的 L0 预期表、`linker_scripts_satisfy_boot_alignment_constraints` 与 `test-kernel-image-riscv64.sh` 的符号解析；当前选三份明文脚本，否决模板生成 | `x86_64.ld`/`aarch64.ld`/`riscv64.ld` | — |
| M-3 | ELF 解析器自建 | [ARCH] | 输入字节无对齐保证，错误变体可测；Rust 的 `segment_iter` 对所有 `PT_LOAD` 无条件产出，C `loadfile` 跳过 `(p_flags & (PF_W\|PF_X)) == 0` 的段；三份 `.ld` 的 `.rodata` 是独立 PF_R-only 段，必须装载 | [`loadfile`](minix3/sys/lib/libsa/loadfile_elf32.c) | 复用 C `loadfile`：无对齐保证、错误不可测，否决 | `os/libs/minix-elf/src/lib.rs` | 档位改标 [ARCH]（理由见理由栏） |
| M-4 | 栈顶由 `kern_virt_base+kern_size` 派生 | 重设计 | 符号值随形态变；测试载体无符号 | [`k_initial_stack`](minix3/minix/kernel/arch/i386/mpx.S)、[`multiboot_init`](minix3/minix/kernel/arch/i386/head.S) | wire 携带栈顶：重复算术恒等式、载体无符号，否决 | `os/libs/minix-boot/src/kernel_info.rs:fn derive_kern_stack_top`（`fn kern_stack_top` 与 `boot_validate_and_prepare` 都调用它） | — |
| M-5 | `HugePages` 扩展 trait | 重设计 | 大页是能力，策略与机制分离；`split_huge` 也在 `HugePages`，大页机制只放在 `HugePages` 一个 trait | [`pg_identity`](minix3/minix/kernel/arch/i386/pg_utils.c)、[`pg_mapkernel`](minix3/minix/kernel/arch/i386/pg_utils.c) | 各架构直接写大页分支：策略与机制耦合，否决 | `os/arch/src/arch/paging_ext.rs:trait HugePages` | — |
| M-6 | 2 MiB 收口 + 链接期 ASSERT | 重设计 | 满足大页阶梯；L5/L9 | [`_kern_size`](minix3/minix/kernel/arch/i386/kernel.lds) | 不 2 MiB 收口：大页阶梯与栈顶对齐要求不成立，否决 | 三份 `.ld` | — |
| M-7 | 自举根 additive 恢复 | 重设计 | 接收侧不重建活动根 | [`pre_init`](minix3/minix/kernel/arch/i386/pre_init.c) | 重建活动根：会丢已有映射，否决 | `os/kernel/src/lib.rs:fn resume_additive`（单个 `landmarks: Option<(&'static str, &'static str)>`，无 landmark 传 `None`） | — |
| M-8 | 换栈+跳转 trait | 重设计 | 契约单一落点；`-> !` | [`multiboot_init`](minix3/minix/kernel/arch/i386/head.S) | 各架构各写跳转：契约分裂，否决 | `os/kernel/src/boot/higher_half.rs`（Mock 只验签名；调用契约由 QEMU `kmain_verify` 验证，`-> !` 使时序不可观察） | — |
| M-9 | riscv64 条件 `delta` | 重设计 | direct/resume 两条路径 PC 视图不同；实现注释列实际输出寄存器 | 无（C 只有 i386/earm） | 统一 `delta` 处理：两条路径 PC 视图不同，否决 | `os/kernel/src/arch/riscv64/higher_half.rs` | — |
| M-10 | 分配器换手用 `resume` 单一入口 | 重设计 | 跨镜像续游标，不重发页；归 02 映射/换手，不属 01 载荷契约；`resume(base, next, end)` 是唯一初始化/续游标入口，三处状态读取共用私有 `snapshot()` | [`kmain`](minix3/minix/kernel/main.c)（`add_memmap`） | 单一 `init`：跨镜像游标不连续，否决 | `os/kernel/src/boot_alloc.rs:fn init_boot_pt_alloc`、`os/kernel/src/boot_alloc.rs:fn resume_boot_pt_alloc` | — |
| M-11 | Step 1 的窗口范围与 PDE 标志 | [ARCH] | 32 位 C 在 4 GiB 地址空间内全铺（廉价手段，非硬性要求），每项置 USER、上界（向下取整到 4MB）及以上置 PWT/PCD；64 位 Rust 只铺登记窗口、用 supervisor-only 标志，只对登记设备窗口置 DEVICE。窗口内非设备段按可缓存映射，窗口外不映射；两者均以运行期没有访问者为前提，当前没有运行期断言 | [`pg_identity`](minix3/minix/kernel/arch/i386/pg_utils.c) | 继承 C 的全铺 + USER + PWT/PCD：掩盖野访问且无收益，否决 | `os/kernel/src/lib.rs` 的 Step 1 | 扩写，并入 Step 1 的 PDE 标志偏离，回应 F-66dfbb80510e |

除 M-3 档位改标 `[ARCH]` 与 M-11 外，本轮决策相对上轮无变化。

bootface 布局常量由宿主测试 `bootface_bases_match_linker_scripts` 与 `.ld` 对账。

M-4/M-10 的派生视图与零长负例按上述落点收敛；纯解析辅助的可测落点改为 gates 库。


aarch64.ld 头注把 `KERN_VIRT_BASE` 标为 kernel image window（slot 256），并注明 Direct Map 在 `0xFFFF_8080_0000_0000`（slot 257）；`bootface_span_literals_are_pinned` 与数值 pin 重复，已删除。

M-10 的 `region()` 倒序负例改为 valid resume 后 corruption，独立钉住读取侧守卫而非重复 `resume` 的拒绝。

M-3 的 `e_machine` 与 `machine_type` 因无读者已删除；M-8 的栈顶派生保持算术唯一来源，16 字节对齐只在 `boot_validate_and_prepare` 预检，入口 SP 由 QEMU `kmain_verify` 检查；x86 的恒真二次断言已删除。跳转准备改为返回带类型的二元组，无调用者的 mock 启动助手已删；panic 诊断钩子由三条启动腿幂等注册。

M-10 的空分配器直接由 `BootAlloc::new()` 构造，无调用点的 `Default` 转发已删；`BootWindows` 容量上限有宿主 `should_panic` 负例。

M-2 的两份非 x86 链接脚本头注按同一口径列差异；`HigherHalf::jump_to_kmain` 的 Safety 前置条件包含栈顶 16 字节预检。

## Ch4. 衔接声明

`span_overlaps` 对空区间返回假；模块落点转调该谓词，溢出由 `checked_mul` 与 `span_overlaps` 保守覆盖拒绝。

半开区间相交判据统一为 `kernel_image_gates::span_overlaps`，模块源/落点与两个自举保留区共用；溢出采取保守覆盖。

`HigherHalf` 模块文档区分 direct-core 腿（低地址）与 v1 resume 腿（已在高半 `_start`）；`BootAlloc::region` 仅在三值全零时返回未初始化。

qemu_test 载体的 SP 判据为 x86 `sp + 24 == kern_stack_top`、aarch64/riscv64 `sp == kern_stack_top`；方向与对齐检查保留。

v1 resume 腿把解码结果直接落在 `.bss` 落地存储；`store_kernel_info` 的落地路径在创建任何 `&mut` 之前用原始指针比较源与各存储的地址，同址时整段跳过，只通过原始指针写入不相交的目标，避免与已发布 `KernelInfo` 切片别名。

跨模块可见面只保留 `KERN_SIZE`、`SelfBootParams` 与 `run_self_boot`；同文件内的 bootface 辅助与 `Elf64Phdr` 收为私有；`write_hex` 由 `bootface.rs` 直接从 `kernel_image_gates` 导入，两个自举薄壳把各自的 `early_console::write_str` 直接交给共享流程。

M-3 的 `e_type` 只作局部校验、不再存进 `Elf64Ehdr`（错误臂由独立测试钉住）。

单调用入口收敛：`jump_kernel_image_v1` 与 `boot_table_addr_ok` 已并入各自唯一调用者；`init_boot_pt_alloc` 作为 fresh 语义别名保留。

M-8 的测试口径收口：Mock 验证签名，入口 SP/PC/FP 由 QEMU `kmain_verify` 验证，`-> !` 使时序不可观察。

- 02 管：链接布局、ELF 装载、运行期映射、换栈进入。
- 01 管：wire 字段、内存账来源、bootstrap 资源、发送侧。
- `pre_init`：`pg_*` 五步在 02；`get_parameters` 在 01。
- `head.S`：第一跳在 01；第二跳（`k_initial_stktop → kmain`）在 02。
- L0–L10 只在 02 有权威清单；五条生产通路计数只在 01。
- `check-layout.sh` 头部断言清单覆盖 L0–L10（L3 分 L3a/b/c；L9 三架构同判（跨距须恰好等于 `KERN_SIZE`），三份 `.ld` 的 ASSERT 均为链接期上界兜底；L10 为 C 段归属）；该脚本由 CI 的 `kernel-layout-assertions` 腿执行（`run_all.sh` 仍不调用它），引用这些断言时以该 CI 腿为证据口径。
- `module_gate` 不收 `slot`（`place_modules` 内循环下标仍用于 `NAME_POOL[i]`、`entries[i]`、`module_table[i]` 与拒收诊断的模块序号输出）；表项数在 `place_modules` 内直接比较，`ModuleReject` 只有四个可构造变体；模块源区间与内核镜像相交由 `span_overlaps` 拒收。 `NAME_POOL` 的截断/NUL 终止由 `name_slot` 内的长度断言保证，不另做逐字节回读。 `land_and_store` 对非 ASCII 模块名截断保留合法 UTF-8 前缀。`PlacementPool` 改为 `names: PhysBytes` + `bump/kern: PhysRange` 三个有类型字段，`kern.end` 由 `start + KERN_SIZE` 在构造处派生；`/chosen` 查找收敛到单一 `chosen_property`（`fdt_table_pa`/`fdt_bootargs` 薄包装已删）；自举面 bump 游标由 `run_self_boot` 内的 `BumpRegion` 自持，两个薄壳不再传 `bump_alloc_pages` 回调；`fw_end` 参数改为 `Option<NonZeroU64>`（riscv 侧为 const），仅在调用上游 `DtbMemoryMap` 边界映射为 0。 自举负例覆盖缺 `/memory` 节点与坏 `status`；坏 FDT 容器由 QEMU 在递入前拒绝（已知限制）。
