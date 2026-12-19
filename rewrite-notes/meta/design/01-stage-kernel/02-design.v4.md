# 02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）

> 状态：DESIGN；轴：02 = 内核镜像；01 = 交接载荷。
> 前序：`02-design.v3.md`（事实来源，非结构契约）。

## Ch1. 核心抽象

镜像有四个时刻：链接、摆放、映射、进入。每个时刻对应哪条不变量、用什么证据判，统一列在 Ch2 的 J1–J4 表（`时刻` 列）；本章只作索引，不重复按时刻切分的表。

## Ch2. 四条不变量

| ID | 时刻 | 不变量 | 判据 | 失败落点 |
|---|---|---|---|---|
| J1 | 链接/摆放 | 同一组 `PT_LOAD` 的 `vaddr−paddr` 相等（C 两组；Rust 生产镜像一组） | L4；`kernel.lds`/`*.ld` 的 `AT()` 一致 | 段拷贝到错误物理地址 |
| J2 | 摆放/映射 | 跨距 2 MiB 对齐，栈在末段 | L5/L7/L9/L10；`*_stack_*` 符号（L10 对应正文 §2.5 的 C 段归属） | `NoKernelPageSize`；栈落 `.bss` 中间 |
| J3 | 映射 | 映射先于进入 | Step1 恒等/Step2 内核/Step2b/2c/Step3 enable | 开分页后取指 fault |
| J4 | 进入 | 换栈与跳转成对且不返回 | 三份 asm；`-> !`；SP/PC/FP 断言 | 返回地址留在旧栈；SP 低半 |

`[ARCH: boot 最小恒等窗口；跨镜像通路不再铺低 4 GiB]`：J3 的 Step 1 只铺实际窗口（`BootWindows`），不继承 C 的低 4 GiB 全铺；Direct Map 在 Step 4 单独建立。本轮标注口径：设计（本段）+ 两处代码（`os/arch/src/lib.rs:BOOT_IDENTITY_MAP_END`、`os/kernel/src/lib.rs` 的 Step 1–3 注释，英文标记改为 “minimal boot identity windows”）；正文侧的 `[ARCH]` 标记随 Ch4 的 02 对照落。

窗口校验不再用 `CheckedWindows` token：`build_bootstrap_root_and_enable` 首句调用 `BootWindows::check(phys_addr_limit)`，随后直接读 `as_slice()`；三个调用点各传一次平台上限。

`check-layout.sh` 的 L3c/L4/L5/L7/L9/L10 都是手动检查，未接入 `os/qemu-tests/run_all.sh` 或 CI；J1/J2 表中引用这些断言时按手动证据口径记。

## Ch3. 决策清单

本轮是决策表首轮评审：无上轮基线，M-1..M-11 的 delta 统一记「首轮无基线」。

| # | 决策 | 档位 | 理由 | C 源锚点 | 备选与否决 | 当前落点 | delta |
|---|---|---|---|---|---|---|---|
| M-1 | 生产脚本保留 `AT()` | 保留 | 装载器按 `p_paddr` 摆放；删 `AT()` 会把段体写到 VMA | [`_kern_offset`](minix3/minix/kernel/arch/i386/kernel.lds) | 固定物理基址：多段 LMA 重叠，否决 | `os/kernel-image/*.ld` | 首轮无基线 |
| M-2 | 三形态链接脚本 | 重设计 | 三份脚本的差异只在基址常量、收段/丢弃清单与 `OUTPUT_ARCH` | [`kernel.lds`](minix3/minix/kernel/arch/i386/kernel.lds)、[`kernel.lds`](minix3/minix/kernel/arch/earm/kernel.lds) | 合并模板 + `build.rs --defsym`：可行，但新增生成层并须同步 `check-layout.sh` 的 L0 预期表、`linker_scripts_satisfy_boot_alignment_constraints` 与 `test-kernel-image-riscv64.sh` 的符号解析；当前选三份明文脚本，否决模板生成 | `x86_64.ld`/`aarch64.ld`/`riscv64.ld` | 首轮无基线 |
| M-3 | ELF 解析器自建 | 重设计 | 输入字节无对齐保证，错误变体可测 | [`loadfile`](minix3/sys/lib/libsa/loadfile_elf32.c) | 复用 C `loadfile`：无对齐保证、错误不可测，否决 | `os/libs/minix-elf/src/lib.rs`（落点按仓库根记） | 首轮无基线 |
| M-4 | 栈顶由 `kern_virt_base+kern_size` 派生 | 重设计 | 符号值随形态变；测试载体无符号 | [`k_initial_stack`](minix3/minix/kernel/arch/i386/mpx.S)、[`multiboot_init`](minix3/minix/kernel/arch/i386/head.S) | wire 携带栈顶：重复算术恒等式、载体无符号，否决 | `os/libs/minix-boot/src/kernel_info.rs:fn derive_kern_stack_top`（`fn kern_stack_top` 与 `boot_validate_and_prepare` 都调用它） | 首轮无基线 |
| M-5 | `HugePages` 扩展 trait | 重设计 | 大页是能力，策略与机制分离 | [`pg_identity`](minix3/minix/kernel/arch/i386/pg_utils.c)、[`pg_mapkernel`](minix3/minix/kernel/arch/i386/pg_utils.c) | 各架构直接写大页分支：策略与机制耦合，否决 | `paging_ext.rs:trait HugePages` | 首轮无基线 |
| M-6 | 2 MiB 收口 + 链接期 ASSERT | 重设计 | 满足大页阶梯；L5/L9 | [`_kern_size`](minix3/minix/kernel/arch/i386/kernel.lds) | 不 2 MiB 收口：大页阶梯与栈顶对齐要求不成立，否决 | 三份 `.ld` | 首轮无基线 |
| M-7 | 自举根 additive 恢复 | 重设计 | 接收侧不重建活动根 | [`pre_init`](minix3/minix/kernel/arch/i386/pre_init.c) | 重建活动根：会丢已有映射，否决 | `resume_additive`（`stage_label`/`done_label` 用 `Option<&str>`，无 landmark 传 `None`） | 首轮无基线 |
| M-8 | 换栈+跳转 trait | 重设计 | 契约单一落点；`-> !` | [`multiboot_init`](minix3/minix/kernel/arch/i386/head.S) | 各架构各写跳转：契约分裂，否决 | `boot/higher_half.rs` | 首轮无基线 |
| M-9 | riscv64 条件 `delta` | 重设计 | direct/resume 两条路径 PC 视图不同 | 无（C 只有 i386/earm） | 统一 `delta` 处理：两条路径 PC 视图不同，否决 | `riscv64/higher_half.rs` | 首轮无基线 |
| M-10 | 分配器换手用 `init`/`resume` | 重设计 | 跨镜像续游标，不重发页；归 02 映射/换手，不属 01 载荷契约 | [`kmain`](minix3/minix/kernel/main.c)（`add_memmap`） | 单一 `init`：跨镜像游标不连续，否决 | `os/kernel/src/boot_alloc.rs:fn init_boot_pt_alloc`、`os/kernel/src/boot_alloc.rs:fn resume_boot_pt_alloc` | 首轮无基线 |
| M-11 | Step 1 只铺实际恒等窗口 | [ARCH] | 32 位 C 在内核运行的 4 GiB 窗口内必须全铺；64 位 Rust 不需要，未登记空洞保持 PRESENT 会掩盖野访问，最小窗口把它们变成页错误 | [`pg_identity`](minix3/minix/kernel/arch/i386/pg_utils.c) | 继承 C 的全铺恒等映射：掩盖野访问且无收益，否决 | `os/kernel/src/lib.rs` 的 Step 1 | 首轮无基线 |

## Ch4. 衔接声明

- 02 管：链接布局、ELF 摆放、运行期映射、换栈进入。
- 01 管：wire 字段、内存账来源、bootstrap 资源、发送侧。
- `pre_init`：`pg_*` 五步在 02；`get_parameters` 在 01。
- `head.S`：第一跳在 01；第二跳（`k_initial_stktop → kmain`）在 02。
- L0–L10 只在 02 有权威清单；五条生产通路计数只在 01。
- `check-layout.sh` 头部断言清单覆盖 L0–L10（L3 分 L3a/b/c；L9 跨距对 `KERN_SIZE`，x86_64 不判该行、由 `x86_64.ld` 的 ASSERT 上界覆盖；L10 为 C 段归属）；该脚本是手动检查，未被 `run_all.sh` 或 CI 调用，引用这些断言时按手动检查记证据口径。
- `module_gate` 不收 `slot`（循环下标只用于 `NAME_POOL[i]`/`entries[i]`）；表项数由 `module_table_ok` 单独判，`ModuleReject` 只有四个可构造变体。
