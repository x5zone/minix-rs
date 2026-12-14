# 01-design.v4 — 引导交接载荷（2026-11-21 重写轴）

> 状态：DESIGN；轴：01 = 交接载荷；02 = 内核镜像。
> 前序：`01-design.v3.md`（事实来源，非结构契约）。
> 载荷边界补充：零字节或裁剪后为空的 boot module 在取页前 fail-fast，不构造 `len = 0` 的 `BootModule`。

## Ch1. 核心抽象

内核接手时只需要三份数据，外加一条衔接：

1. **内存表**：`memmap` 与 `reserved_regions` 两张表，加来源记录。`memmap` 是 conventional（可用 RAM）的投影，未按消费者预裁剪（Rust 以切片长度表示活条目数；C 侧记账细节见 fact#F5）；内核镜像在两条直核面（`run_self_boot` 的 riscv64 与 aarch64 面）与 U-Boot shim 通路留在表内、UEFI 通路在分类时已标为 `LOADER_DATA`，模块 blob 的归属同样按通路不同 `[ARCH: C 的 get_parameters/cut_memmap 会从 memmap 裁掉 kernel 与模块占用（pre_init.c/pg_utils.c）；Rust 按通路保留或标记，消费者各自扣除。另：C 的两个 32 位端口（i386/earm）的 add_memmap 都把可用内存截在 4 GiB（pg_utils.c LIMIT 0xFFFFF000），Rust 三架构保留 4 GiB 以上的 RAM]`。消费者各自扣除自己不能碰的区间。
2. **内核位置记录**：`kern_virt_base`/`kern_phys_base`/`kern_size` 三个标量；镜像如何摆放归 02。发送侧的 `entry_point` 只用于 ELF 校验，不属于交接载荷。
3. **交接结构**：`KernelInfo`（进程内、按值）、`BootReport`（发送侧借用视图）`[ARCH: C 无对应类型，直接传 `kinfo_t*` 与一组全局]`、`BootHandoffV1`（跨镜像 wire，固定宽度）三件。`BootReport` 的九个字段在 `KernelInfo` 里只存一份（`report` 字段），但两个类型仍分开：发送侧此刻**尚未宣称** RAM 权威（`report()` 只收三个标量），权威由直核实参给出（`arch_boot` 在 `arch_boot_finish` 里消费）或由信封 `ram_authority` 解码进 `KernelInfo.authority`（跨镜像面在 `resume_boot_pt_alloc` 前由 `validate_requiring_sources` 绑定，不经过 `arch_boot_finish`）；合并会让发送边界出现第二份权威，`authority_has_source_record` 退化为自洽检查。两者共用的校验体收 `&BootReport<'_>`；`KernelInfo` 显式以 `&self.report` 传入，校验体因此只有一份。
4. **衔接**：01/02 分界见 Ch4；校验时序（D-I4）见 Ch2。

三份数据与一条衔接的落点注释纪律见 Ch3。

## Ch2. 四条不变量

入口检查用 VMA 而非物理装载地址的鉴别力来自生产断言与 VMA≠LMA 夹具，不在测试里重复生产断言本身。

> 本表的 D-I1–D-I4 是设计侧交接不变量；正文 §1.2 的 I1–I4 是接收侧交接不变量。两组编号独立，引用时以所在文档为准。

| ID | 不变量 | 判据 | 失败落点 |
|---|---|---|---|
| D-I1 | 值可跨镜像，指针/句柄不可 | wire 只写固定宽度标量与字节分区；接收侧重建切片；字段类型限定为标量/数组，并用布局守卫 + 固定宽度 plain round-trip 守卫测试 | 把 `&'static` 指针写进 wire |
| D-I2 | 来源可追溯 | 每个投影字节有来源约束：reserved 逐段带 `SourceRecord`，memmap 常规可用区由经审计收集器产出并受 `RamAuthority`（权威域独立：跨镜像面只从信封 `ram_authority` 的 0/1 取、未知值拒绝，两条直核面按构造直接传 `RamAuthority`；来源记录的 `input_object` tag 在任何面上都不能充当权威）约束；`reg` 字节长度不是元组宽度的整数倍时在投影前拒绝（`/memory` 与 `/reserved-memory` 各自报错）；`audit_source_coverage` / `audit_source_coverage_for` 校验覆盖（审计与投影同一取整：声明保留向外取整到整页；固件前缀由 `/memory` 经 `push_span` 内向取整，`[ARCH: /memory 的页对齐与 C 的 add_memmap 不同：C 对起点 roundup、对长度独立 rounddown，`addr=0x1001,len=0x1000` 时投影 `[0x2000,0x3000)`，越过声明末端；Rust 取 `rounddown(addr+len)` 作末端，同一输入投影为空、整段丢弃（不把未声明的页交给分配器）]`；审计按类分别处理后再逐段链接） | 覆盖审计报 `FreeSpanWithoutMemorySource` 或 `ReservedSpanWithoutSource` |
| D-I3 | 所有权明确 | `BootStorage` 是 memmap/reserved/modules/platform/param 五类表与 U-Boot shim、直核通路 source records 的单所有者，每族 `fill_*` 只接受一次调用，`report()` 只暴露已提交前缀；UEFI 通路的来源记录由发送侧分类器直接写入 wire arena 的 source 分区，接收侧解码后落 `.bss`，不经 `BootStorage` | 第二次 fill panic；slice 活过 backing |
| D-I4 | 校验先于消费 | 直核发送面在交接前跑 `validate_requiring_sources`；直核接收面 `arch_boot_finish` 在建表前跑 `validate_before_tables` + `check_boot_postconditions`；跨镜像面 decode/store 后、`resume_boot_pt_alloc`/消费前跑 `validate_requiring_sources` + `check_boot_postconditions`；`kmain` 在入口对全局副本再跑 `validate_requiring_sources` + `check_boot_postconditions`（所有引导形式的共同终点，defense-in-depth），之后才消费；`authority_has_source_record` 只做 `input_object` 比对（不是一份通用字段视图）；`validate_view` 只按「是否声明了 RAM 权威」区分宽松/严格两级（`Some` 严格、`None` 宽松），宿主测试经 `BootReport::validate_before_tables` 校验手工构造的布局 | 非法布局进入建表 |

## Ch3. 决策清单

CE-08：P-9 的模块长度裁剪必须由带 `#[test]` 的集成测试钉住；注释与属性不得叠到相邻测试上。

`SourceRecord.id` 保留为 72 B wire 布局别名（与 `local_source` 同值）；`WireSourceRecord::decode` 的 DTB 与 UEFI 分支都拒绝 `id != local_source`，语义身份只用 `(input_object, local_source)`，删除它只省结构字段、不省 wire 字节。

补充：`FileLoader::read_required` 与缺失 boot module 的 panic 文案分别由 `should_panic(expected = "required file not found")` / `"required boot module"` 钉住。

| # | 决策 | 理由 | 当前落点 |
|---|---|---|---|
| P-1 | 进程内按值交接；跨镜像面不用 `KernelInfo` 的内存布局，改由 `BootHandoffV1` 的固定宽度 wire 承载、接收侧在 `.bss` 重建 `[ARCH: C 无跨镜像 wire；接收侧在 `.bss` 重建]` | 两个镜像各有 `.bss`；wire 固定宽度，分区容量取显式上限：`WIRE_MEMMAP_CAP = 128`、`WIRE_RESERVED_CAP = 256`，超出即 fail-closed | `os/libs/minix-boot/src/kernel_info.rs` 的 `KernelInfo`、`os/libs/minix-boot/src/handoff_v1.rs` 的 `BootHandoffV1` / `WIRE_MEMMAP_CAP` / `WIRE_RESERVED_CAP` |
| P-2 | `RamAuthority` 把「来源身份」与「RAM 权威」分成两个独立枚举 | `InputObjectId` 从 wire tag 解码，会随新的输入类增长；`RamAuthority` 是自己的 DTB/UEFI 两变体枚举，权威域比输入对象域**窄**：新增一个 `InputObjectId` 变体不会自动成为 RAM 权威，必须在这里显式加变体。`input_object()` 是显式的单向映射（故意丢信息），`RamAuthority` 自身没有 `From<InputObjectId>`、没有 `from_tag`（`InputObjectId::from_tag` 是 wire 解码用的另一个类型），provenance 不能冒充权威 | `os/libs/minix-boot/src/memmap_source.rs` 的 `RamAuthority`（闭合枚举） |
| P-3 | 两张内存表分离 | free 与 reserved 的消费语义不同 | `os/libs/minix-boot/src/kernel_info.rs` 的 `KernelInfo.report` 的 `memmap`/`reserved_regions` 两字段（`MemoryRegion` 只是共用元素类型）；双表一次提交见 `os/libs/minix-boot/src/boot_storage.rs` 的 `fill_map_tables` |
| P-4 | `SourceRecord` 带 provenance | 投影必须可解释；`id` 保留为 wire 72 B 布局别名，语义身份只用 `(input_object, local_source)` | `os/libs/minix-boot/src/memmap_source.rs` 的 `SourceRecord` |
| P-5 | `BootStorage` 单所有者 + `fill_*` `[ARCH: C 侧没有这个所有者类型；C 的暂存放在 `pre_init` 的分散全局与 `kinfo_t` 里，Rust 把它收成一份带提交位的前缀存储]` | 每族二次 fill 运行期拒绝；字段私有，`report()` 只读已提交前缀 | `os/libs/minix-boot/src/boot_storage.rs` 的 `BootStorage` |
| P-6 | 三条生产链 + 两条直核辅助面按发送语义收敛 `[ARCH: 取件面按启动路径分叉（UEFI×2 / U-Boot shim / 直核 riscv64 / 直核 aarch64），载荷形状同一；Minix3 只有 i386 与 earm 两条]`（直核辅助面另标 `[ARCH: FW_PAYLOAD 直核形态（Minix3 无对应）]`） | 差异在取件来源，不在载荷形状；文件路径共用 `FileLoader`，直核路径共用 `run_self_boot` | `os/boot-shim/src/loader.rs` 的 `FileLoader`（UEFI×2 + U-Boot shim；`load_segments_into_buffer` 只在测试里编译，生产用 `load_segments_into_phys_memory`，越界与低于 `buf_base` 的段各有夹具）、`os/kernel-image/src/bootface_common.rs` 的 `run_self_boot`（riscv64/aarch64 直核面）、`os/libs/minix-boot/src/boot_storage.rs` 的 `BootReport`（共同载荷形状） |
| P-6-A | `FileLoader` 的字节载体保留显式 `FileBytes`，不换成 `Cow` | 两者表示同构，但 `Cow` 的 `to_mut`/`make_mut`/`From` 让调用点把 U-Boot 借用通路静默变成堆拷贝；`FileBytes` 无变异 API，「借用期背衬不得覆盖」与「UEFI 必读进堆」两条合同只在构造点可见 | `os/boot-shim/src/loader.rs` 的 `FileBytes`（作者裁决） |
| P-6-B | `AddressDomain::Virtual` 保留为 wire tag 1 的保留值 | `from_tag(1)` 解码为已知域后由来源门拒绝普通记录（`UefiExcluded` 例外仅作 provenance），而不是把它当未知 tag；v1 协议常量已钉住，不在无升版本时改变接受集 | `os/libs/minix-boot/src/memmap_source.rs` 的 `AddressDomain`、`os/libs/minix-boot/src/handoff_v1.rs` 的 tag 测试 |
| P-7 | `[ARCH: GET_KINFO 载荷收窄为五个有 Rust 读者字段（user_sp、nr_procs、nr_tasks、release、version）+ 显式 4 B _padding 尾部对齐填充并保证零值，共 32 B；user_sp 固定为编译期 USER_STACK_TOP，C 在 ac_layout 下由 cstart 改写运行期值的分支未移植；其余字段由 GET_IMAGE/GET_MONPARAMS/GET_KMESSAGES 等分开提供]` | C 的整结构拷贝把进程内布局暴露给用户态；Rust 只保留有读者的语义字段与对齐填充 | `os/libs/minix-types/src/types/kinfo.rs`、`os/kernel/src/misc.rs` 的 `getinfo_kinfo` |
| P-8 | `[ARCH: 参数表语义规约化；十条可观察分歧见正文 §3.2.2]` | C 的 `mb_set_param` 边写边删、重复键语义分裂；C 先接受命令行同名记录，随后生成的 `ARCH` 键删除或替换它；Rust 统一分词、拒绝与整条丢弃规则，且 `BOARD` 记录不生成，UEFI 与 DTB 两源共用 | [normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) |
| P-9 | `[ARCH: module length is trimmed to the last PT_LOAD file end; C reports the whole module file span]` | C reports the loader-supplied whole module file; Rust trims to the loaded range so VM and `GET_IMAGE` see only bytes with a PT_LOAD reader; a zero-byte/trimmed-empty module fails fast before page allocation | `os/boot-shim/src/loader.rs` 的 `load_boot_modules_into` |

落点代码的注释遵守 `prompt/review-rules/code-review.md` 的注释纪律：英文、无台账编号/修复史、不写死 C 源行号，行号由工具派生；不写机器轮次/调试计数或跨仓文件行号；也不保留 old/former/retired/gone/replaced/used-to/tried/reverted/migrated 之类的过程叙事与失败史；`[ARCH: ...]` 标签同样按英文抄录，不把设计里的中文标签逐字搬进代码。

## Ch4. 衔接声明

直核辅助面的 DTB 几何/halt 臂与两处 bump 重叠 assert 由宿主 `kernel_image_gates` 谓词与 QEMU 脚本注释登记；QEMU 只合成三条可稳定负例，其余臂明确写为不可稳定合成。

- 01 管：取到字节、记账、构造载荷、发送；校验时序见 D-I4。跨镜像 UEFI 发送面做分类/序列化（生产落点 `prepare_and_enter_kernel_image` 的 `fill_map_tables` 配对面，分类经 `ebs_pair::pair_and_classify`；`build_memmaps` 仅 QEMU 测试路径），在 `pair_and_classify` 内完成 `ExitBootServices`，EBS 后用已拷贝的配置 DTB 做配置校验（`cross_validate_config_dtb`），并用 `report.memmap` 与 bootstrap 区间做边界校验（`assert_bootstrap_outside_memmap`），再经 `enter_kernel_image_v1` 交付。U-Boot shim 通路无 EBS，按 U-Boot 交接序列交付，且在投影交给 wire/内核前跑 `audit_source_coverage`。
- 02 管：把字节解释成镜像、patch 运行期 scalar、映射、进入；01 的 loader 只按 02 的链接/ELF 布局契约搬运段体，不建立映射。
- 01 不写页表建立/映射细节；02 不改来源覆盖与载荷形状。
- `pre_init`：`get_parameters` 属 01，`pg_clear`/`pg_identity`/`pg_mapkernel`/`pg_load`/`vm_enable_paging` 属 02。
- `head.S`：`load_stack_start → pre_init` 属 01；`k_initial_stktop → kmain` 属 02。
- `run_self_boot` 的 DTB 对齐/header 越界/blob 越界/bump 耗尽四个几何条件的放行侧由 QEMU 固定 DTB 放置稳定执行；halt 侧与 container invalid/DTB parse failed/无可用 `/memory` 三个内容条件臂一并由 fail-closed 分支与代码审阅兜底。qemu 脚本覆盖 BootFileTable magic bad、no BootFileTable、module placement failed 三条可合成负例，DTB magic bad 由宿主 `dtb_magic_ok` 谓词钉住（QEMU 自己会先拒绝坏 magic，内核 halt 臂不可达）；bump 池重叠两条 halt 臂只靠代码审阅兜底，宿主/QEMU 不构造冲突常量。
