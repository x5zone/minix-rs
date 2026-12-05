# 01-design.v4 — 引导交接载荷（2026-11-21 重写轴）

> 状态：DESIGN；轴：01 = 交接载荷；02 = 内核镜像。
> 前序：`01-design.v3.md`（事实来源，非结构契约）。

## Ch1. 核心抽象

内核接手时只需要三份数据，外加一条接缝：

1. **内存表**：`memmap` 与 `reserved_regions` 两张表，加来源记录。`memmap` 是未预过滤的 conventional 投影（C 侧的 `mmap_size` 只增不减，是已用槽位上界；`cut_memmap` 把被裁条目的 base/length 清零，`add_memmap` 复用首个空槽；Rust 用切片长度表示活条目数）；内核镜像在直核/自举与 U-Boot shim 腿留在表内、UEFI 腿在分类时已标为 `LOADER_DATA`，模块 blob 的归属同样按腿不同 `[ARCH: C 的 get_parameters/cut_memmap 会从 memmap 裁掉 kernel 与模块占用（pre_init.c/pg_utils.c）；Rust 按腿保留或标记，消费者各自扣除]`。消费者各自扣除自己不能碰的区间。
2. **内核位置记录**：`kern_virt_base`/`kern_phys_base`/`kern_size` 三个标量；镜像如何摆放归 02。发送侧的 `entry_point` 只用于 ELF 校验，不属于交接载荷。
3. **交接结构**：`KernelInfo`（进程内、按值）、`BootReport`（发送侧借用视图）、`BootHandoffV1`（跨镜像 wire，固定宽度）三件。
4. **接缝**：`pre_init` 的 `get_parameters` 属 01，`pg_*` 五步属 02；`head.S` 第一跳属 01，第二跳属 02。

三份数据与一条接缝的落点注释纪律见 Ch3。

## Ch2. 四条不变量

> 本表的 D-I1–D-I4 是设计侧交接不变量；正文 §1.2 的 I1–I4 是接收侧交接不变量。两组编号独立，引用时以所在文档为准。

| ID | 不变量 | 判据 | 失败落点 |
|---|---|---|---|
| D-I1 | 值可跨镜像，指针/句柄不可 | wire 只写固定宽度标量与字节分区；接收侧重建切片；字段类型限定为标量/数组，并用布局守卫 + 无指针值扫描测试 | 把 `&'static` 指针写进 wire |
| D-I2 | 来源可追溯 | 每个投影字节有 `SourceRecord`；`audit_source_coverage`，混合来源腿按声明的 `RamAuthority` 用 `audit_source_coverage_for` 过滤 | 覆盖审计报 `FreeSpanWithoutMemorySource` 或 `ReservedSpanWithoutSource` |
| D-I3 | 所有权明确 | `BootStorage` 是 memmap/reserved/modules/platform/param 五类表与 U-Boot shim、直核腿 source records 的单所有者，每族 `fill_*` 只接受一次调用，`report()` 只暴露已提交前缀；UEFI 腿的来源记录由发送侧分类器直接写入 wire arena 的 source 分区，接收侧解码后落 `.bss`，不经 `BootStorage` | 第二次 fill panic；slice 活过 backing |
| D-I4 | 校验先于消费 | 直核发送面在交接前跑 `validate_requiring_sources`；直核接收面 `arch_boot_finish` 在建表前跑 `validate_before_tables` + `check_boot_postconditions`；跨镜像面在解码时跑 `validate_requiring_sources` + `check_boot_postconditions`，再 store 与建表；`kmain` 在入口对全局副本再跑 `validate_requiring_sources` + `check_boot_postconditions`（defense-in-depth），之后才消费 | 非法布局进入建表 |

## Ch3. 决策清单

| # | 决策 | 理由 | 当前落点 |
|---|---|---|---|
| P-1 | `KernelInfo` 按值交接，不做跨镜像 ABI | 两个镜像各有 `.bss`；wire 固定宽度，分区容量取显式上限：`WIRE_MEMMAP_CAP = 128`、`WIRE_RESERVED_CAP = 256`，超出即 fail-closed | `kernel_info.rs:struct KernelInfo`、`handoff_v1.rs:struct BootHandoffV1`、`handoff_v1.rs:WIRE_MEMMAP_CAP`、`handoff_v1.rs:WIRE_RESERVED_CAP` |
| P-2 | `RamAuthority` 区分输入对象与 RAM 权威 | `InputObjectId` 是来源身份，权威是子集 | `memmap_source.rs:struct RamAuthority` |
| P-3 | 两张内存表分离 | free 与 reserved 的消费语义不同 | `kernel_info.rs:struct KernelInfo` 的 `memmap`/`reserved_regions` 两字段（`struct MemoryRegion` 只是共用元素类型）；双表一次提交见 `boot_storage.rs:fn fill_map_tables` |
| P-4 | `SourceRecord` 带 provenance | 投影必须可解释 | `memmap_source.rs:struct SourceRecord` |
| P-5 | `BootStorage` 单所有者 + `fill_*` | 每族二次 fill 运行期拒绝；字段私有，`report()` 只读已提交前缀 | `boot_storage.rs:struct BootStorage` |
| P-6 | 分配器换手用 `init`/`resume` | 跨镜像续游标，不重发页 | `boot_alloc.rs:fn init_boot_pt_alloc`、`boot_alloc.rs:fn resume_boot_pt_alloc` |
| P-7 | 直核面共享 `run_self_boot` `[ARCH: FW_PAYLOAD 直核形态（Minix3 无对应）]` | 流程单源，两壳只留常量、各自的 bump 池与平台输出；分配器以回调传入（riscv64 复用 `opensbi_helpers` 的游标） | `bootface_common.rs:fn run_self_boot` |
| P-8 | 三条生产链 + 两条直核辅助面按发送语义收敛（直核辅助面标 `[ARCH: FW_PAYLOAD 直核形态（Minix3 无对应）]`） | 差异在取件来源，不在载荷形状；文件路径共用 `FileLoader`，直核路径共用 `run_self_boot` | `loader.rs:trait FileLoader`（UEFI×2 + U-Boot shim）、`bootface_common.rs:fn run_self_boot`（riscv64/aarch64 直核面）、`boot_storage.rs:struct BootReport`（共同载荷形状） |
| P-9 | `[ARCH: GET_KINFO 载荷收窄为五个 used 字段 + 两个 C 布局占位；其余字段由 GET_IMAGE/GET_MONPARAMS/GET_KMESSAGES 等分开提供]` | C 的整结构拷贝把进程内布局暴露给用户态；Rust 只保留有读者的语义字段与两个 C 布局位 | `os/libs/minix-types/src/types/kinfo.rs`、`os/libs/minix-types/src/types/kerninfo.rs`、`os/kernel/src/misc.rs` 的 `getinfo_kinfo` |
| P-10 | `[ARCH: 参数表语义规约化；十条可观察分歧见正文 §3.2.2]` | C 的 `mb_set_param` 边写边删、重复键语义分裂；Rust 统一分词、拒绝与整条丢弃规则，UEFI 与 DTB 两源共用 | `os/libs/minix-boot/src/boot_params.rs:fn normalize_param_buf` |

落点代码的注释遵守 `prompt/review-rules/code-review.md` 的注释纪律：英文、无台账编号/修复史、不写死 C 源行号，行号由工具派生；不写机器轮次/调试计数或跨仓文件行号；也不保留 old/former/retired/gone/replaced/used-to/tried/reverted/migrated 之类的过程叙事与失败史。

## Ch4. 接缝声明

- 01 管：取到字节、记账、构造载荷、发送；直核发送面在交接前跑 `validate_requiring_sources`；跨镜像 UEFI 发送面做分类/序列化（生产落点 `prepare_and_enter_kernel_image` 的 `fill_map_tables` 配对面，分类经 `ebs_pair::pair_and_classify`；`build_memmaps` 仅 QEMU 测试路径），在 `pair_and_classify` 内完成 `ExitBootServices`，EBS 后用已拷贝的配置 DTB 做配置校验（`cross_validate_config_dtb`），并用 `report.memmap` 与 bootstrap 区间做边界校验（`assert_bootstrap_outside_memmap`），再经 `enter_kernel_image_v1` 交付；U-Boot shim 腿没有 EBS，按 U-Boot 交接序列交付，并在把投影交给 wire/内核之前跑 `audit_source_coverage`；严格校验由接收侧在解码时执行；直核接收面 `arch_boot_finish` 在建表前跑 `validate_before_tables` + `check_boot_postconditions`。
- 02 管：把字节解释成镜像、patch 运行期 scalar、摆放、映射、进入。
- 01 不写页表建立/映射细节；02 不改来源覆盖与载荷形状。
- `pre_init`：`get_parameters` 属 01，`pg_clear`/`pg_identity`/`pg_mapkernel`/`pg_load`/`vm_enable_paging` 属 02。
- `head.S`：`load_stack_start → pre_init` 属 01；`k_initial_stktop → kmain` 属 02。
