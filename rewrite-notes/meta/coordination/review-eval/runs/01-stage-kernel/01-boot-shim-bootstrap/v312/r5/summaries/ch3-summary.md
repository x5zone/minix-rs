DOC: 01-boot-shim-bootstrap.md
CHAPTER: 3
INPUT-SHA256: b714a082c5bd76e45de909e48f4145f127a212f91ee4ec93b0751357fe6b413a

# 第 3 章 下游摘要：按值交接的设计契约

## 章定位与主计数

- 本章只给设计契约与取舍，关键行与实现走读交给第 4 章（第 28 行）。
- 问题入口：三条 v1 腿跨镜像、两个直核腿同镜像，三个架构的固件接口各不相同；用一套按值交接的 `KernelInfo`、两张带来源记录的内存表与一条校验门链把五条腿收敛到同一接收方，且不把硬件差异带进内核（第 7 行）。
- 五条生产腿 = x86_64 UEFI、aarch64 UEFI、riscv64 U-Boot shim、riscv64 `bootface`、aarch64 `bootface_a64`；前三条跨镜像，后两条直核（第 15 行）。
- “生产腿”的判据是当前源码里接线的完整启动路径：主线 3 条加辅助/测试 2 条，直载测试链不计入生产腿（第 549 行）。
- 接线状态以 §3.1.1 表为唯一权威：两条 UEFI 产线与 riscv64 U-Boot shim 已接线，riscv64 UEFI shim 因编译器无 riscv64 UEFI 目标而未接线，两个直核面分别是辅助/嵌入式形态与测试通道（第 64–68 行）。

## 六个关键名字与交接主线

- `BootReport<'_>` 是发送侧统一的借用视图，含六个切片字段与三个镜像跨度字段，不拥有载荷，`authority` 由调用点另传（第 19 行）；`BootStorage` 是发送侧自有的定长存储，被 `BootReport` 借用、跨镜像时再序列化进 arena（第 20 行）。
- wire 是跨镜像交接的固定字节布局，v1 的 wire 是 `BootHandoffV1` 信封加六个分区（第 21 行）；arena 是三条 v1 腿交接用的八页物理区，wire 写在这里、接收侧从这里解码（第 22 行）。
- `KernelInfo` 是接收侧最终唯一的进程内结构，切片字段指向内核 `.bss` 落地区（第 23 行）；`land_and_store` 负责把视图切片深拷进 `.bss` 并构造它（第 24 行）。
- 主线一：发送侧只构造 `BootReport<'_>`，借用 `BootStorage` 或调用方给的切片，不拥有载荷（第 83 行）。
- 主线二：三条 v1 腿把 `BootReport` 序列化进 arena 的 `BootHandoffV1` 信封，两个直核腿跳过 wire、同镜像内直接传借用视图（第 84 行）。
- 主线三：接收侧把切片深拷进内核 `.bss` 落地区，v1 腿走 `decode_envelope` 加 `store_kernel_info`，直核腿走 `store_boot_report`（第 85 行）。
- 主线四：深拷完成后构造唯一 `KernelInfo`，切片字段都是 `&'static [T]`，指向 `.bss` 落地区而非发送侧内存（第 86 行）。
- 主线五：两张内存表（`memmap`、`reserved_regions`）加 `SourceRecord` 记录来源，`authority` 说明内存图来自 DTB 还是 UEFI 快照（第 87 行）。
- 通道形态随交接形态变，载荷内容三形态一致：必须按值深拷进接收方私有存储；跨镜像两个二进制各有 `.bss`，指针在对方无意义（第 93、95 行）。

## 协议换代（§3.1）

- C 的前提是引导器把内核与模块读进内存、填结构体、用两个寄存器把结构体地址交给内核第一段代码；内核自己不做任何 IO（第 32 行）。
- 重写目标 x86-64/aarch64/riscv64，后两者没有 Multiboot 等价物；UEFI 启动模型只给 Boot Services 环境与页/池两个分配接口，不替谁加载内核（第 34 行）。
- 分工被重切：UEFI 腿由 boot-shim 自己用 `SimpleFileSystem` 读文件，U-Boot 腿由 U-Boot `fatload` 代劳、shim 按 `BootFileTable` 查地址（第 39 行）；内存布局分别取固件内存图与 DTB `/memory`（第 40 行）。
- 只有 UEFI 腿多出 `ExitBootServices` 一步，文件访问必须在它之前完成：读文件在动作 2、EBS 在动作 6（第 42、44 行）。
- 三否一采：否决 Multiboot2 扩展、各架构独立引导、UEFI 形态的内核自带 stub；采纳 opensbi 形态的内核自带 stub，即直核自引导，它只反向依赖 boot-shim 的库函数而非引导器产物（第 53–56 行）。
- 直核自引导是辅助启动路径而非三架构主线：x86_64 无对应形态，aarch64 以覆盖测试为主，riscv64 测试与真板嵌入式并存（第 539–541、543 行）。

## `KernelInfo` 的 10 个字段（§3.2.1）

- 现役 10 个字段：`memmap`、`reserved_regions`、`boot_modules`、`platform_sources`、`param_buf`、`source_records`、`authority`、`kern_virt_base`、`kern_phys_base`、`kern_size`（第 101 行）。
- 字段计数链 16 → 13 → 14 → 10：13 去掉 `free_upper_idx`/`bootstrap_start`/`bootstrap_len`，14 加入 `authority`，v10 再删 `startup_objects`/`user_sp`/`kern_stack_top`/`syscall_entry`（第 105 行）。
- 22 是 C `kinfo_t` 的累计退场数，不是本结构字段数；字段台账按保留、改型、改名、升为字段、删除、新增六类关系读（第 105、109–116 行）。
- `authority` 是 `RamAuthority::DTB`/`::UEFI`，内含 `InputObjectId`；v1 腿由 `decode_envelope` 从信封复制，两个直核面在 `arch_boot` 调用点直接传 `RamAuthority::DTB`（第 122、124 行）。
- 三个布局数字由 shim 从 ELF 的 PT_LOAD 段算出（`compute_kernel_layout` 取 `min(paddr)`、`min(vaddr)`、`max(paddr+memsz)-min(paddr)`），不由调用者传入（第 154 行）；`entry_point` 不进 `KernelInfo`/wire，shim 断言 `e_entry == kern_virt_base`（第 156 行）。
- 两个直核面是例外：用自己文件里的 `KERN_VIRT_BASE`/`KERN_PHYS_BASE`/`KERN_SIZE` 常量，靠 `check-layout.sh` 的 L9 与三份 `.ld` 断言对账（第 158 行）。
- `memmap` 容量口径：Rust 落地区 128 槽，VM 交接消费上限 64 条，`VmBootHandoff.deducted` 另有 47 条；C 的 16 条静默截断不再继承（第 119 行）。
- v10 的 wire 后果：信封 160 → 128 B，startup 分区（20 × 72 = 1440 B）退场，八页 arena 余量 2144 → 3584 B，`BOOT_HANDOFF_V1_VERSION` 9 → 10 且收发两侧精确比较、互相拒收（第 120 行）。
- 进程内结构不用 `#[repr(C)]`，只有 `PlatformDescSource` 例外（钉 16 B 句柄形状，字段顺序仍不是跨镜像 ABI）（第 239 行）；跨镜像三腿改用 `BootHandoffV1`，标量固定宽度、描述符只记 `byte_len`、地址由 arena 基址加协议偏移推导，wire 上没有指针（第 241、281 行）。
- 协议身份恒为 v1，信封版本号当前 10；本篇裸写的 v9/v10 指信封版本，`VmBootHandoff` 写 `handoff vN`（第 243 行）。

## 两张内存表与 `SourceRecord`（§3.2.1/§3.3）

- `memmap` 是可用内存，物理内存管理器从这里分配帧，但列表不保证已扣除全部占用区；内核镜像在两个直核腿与 U-Boot shim 腿的表内，两条 UEFI 腿把 `[kern_phys_base, +kern_size)` 预订为 `LOADER_DATA` 因而不在表内（第 134 行）。
- `reserved_regions` 是固件声明为保留、运行期可经 Direct Map 访问但不进入空闲分配的内存（第 135 行）。
- 三种产出方式：UEFI 腿在 EBS 配对循环里按固件类型标签分流且必须共用同一 MapKey；U-Boot shim 读 DTB `/memory` 的 `reg` 并用 `KERN_PHYS_BASE` 削出保留段（OpenSBI 占 `[0x8000_0000, 0x8020_0000)`）；两个直核面共用同一份 DTB 解析、aarch64 传 `fw_end = 0`（第 139–141 行）。
- 收敛点是数据形状加统一发送视图（五条腿都构造 `BootReport<'_>`），不是行为多态；报告视图是 `KernelInfo` 去掉 `authority` 的九字段视图，接收侧统一经 `land_and_store` 落 `.bss`（第 143 行）。
- 内存图生产分四层，责任不得混谈：UEFI 固件事务层（MapKey 与 EBS 原子配对）、描述符解析层、OS 语义分类层（完整落点是可分配/`ReservedMapped`/`Excluded`/`DevicePath`/`Side` 五类）、内核映射与分配层（第 147–150 行）。
- `SourceRecord` 共 11 个字段，按四组读：身份组 `id`/`local_source`/`snapshot_id`，范围组 `range`/`address_domain`/`virtual_start`，分类组 `kind`/`origin`/`input_object`，固件原值组 `attribute`/`raw_type`（第 299、303–306 行）。
- 覆盖审计是 I2 的判据：free 表每个字节必须能被 `kind = Memory` 的记录解释，reserved 表每个字节必须能被 reservation 类记录解释，strict 门里说不出来源即 fail-closed（第 310 行）。
- 深拷不变量由真机读数支撑：`res=127 zeroed=127`，以及 15 条 conventional 条目到 VM 交接分类点长度全读成 0、VM 自由清单塌成零条（第 289 行）；两条机制候选（页表不重放、复用清零）都未排除，N-5 探针为 print-only（第 291 行）。

## 分配器换手（§3.4）

- C 的页表页来自 `alloc_pagetable` 的 6 页静态池、用完 panic；`pg_alloc_page` 取的是 4KB 被映射数据页，不是页表页（第 351 行）。
- 把 6 页池搬到 64 位会坏：4 级页表下 6 页只够两个 PML4 槽，第三个槽就 `panic("no more pagetables")`，而“6 页”在 64 位没有任何依据（第 353 行）。
- Rust 把页表页分配抽成无参函数指针槽（`pt_alloc.rs` 的 `register`/`alloc_pt_page`），boot 阶段实现是 `BootAlloc` bump 分配器，从区间起点向上取页并记 `used_bytes`（第 355、357 行）。
- 换手由一次 bump 池初始化、三次 `PT_ALLOC` 注册（shim 与接收镜像各一份，经 `is_registered()` 守卫；VM 一次）与一次 VM `PT_FREE` 归还钩子注册组成（第 359、363–365 行）；槽是写一次的，重写是 bug（第 367 行）。
- C 的两套池不能混：内核自举页表的 6 页静态池从不归还，VM 用户页表池经 `pt_free`/`free_mem` 还回同一池；Rust 注册槽同时服务两者，`register_free` 只对应 VM 侧池，未注册归还钩子时中间页表页泄漏（第 367 行）。
- 扣除按整段而非已用部分：`build_vm_handoff`/`classify` 的口径是“consumed pages and remainder are both kernel-reserved”，所有启动模块字节（含 VM 自己）都算内核保留（第 371 行）；这是保守截止点，代价是 VM 发布前未被取用的尾部页（第 375 行）。
- C 的 `bootstrap_start/len` 指向 unpaged 段，`kmain` 后段用 `add_memmap` 归还（第 327 行）；Rust 所有生产链接布局都是高半 VMA，不存在“链接上可单独界定、分页后不再需要”的内核段，字段整体删除（第 333、335 行）。
- 误设 `bootstrap_len = kern_phys_base.0` 会把 OpenSBI、DTB、U-Boot 与 shim 扫进空闲清单，字段删除后险情在类型上不可复发（第 348 行）。
- `free_upper_idx` 的借槽机制在 64 位退场：改用 Direct Map 窗口加软件页表走查，三架构都实现 `Paging::inherit_supervisor_half` 把高半条目复制进新进程根（第 380、382 行）；字段删除后 `KinfoStruct.freepde_start` 恒填 0、48 字节 GET_KINFO 载荷不变（第 387 行）。

## 逐腿门链（§3.7）

- I3/I4 是两条相邻检查：载荷先落到自己的存储再发布；接收侧校验在消费（建表/映射/分配）之前完成（第 565 行）。
- “消费前”不等于“发布前”，两族包装调用次序相反：直核面先 `store_boot_report` 再 `boot_validate_and_prepare`，v1 接收面先 `boot_validate_and_prepare` 再 `store_kernel_info`（第 567 行）；发布指把 `KernelInfo` 写进 `KERNEL_INFO` 槽（第 568 行）。
- 所有权按腿分：U-Boot shim 腿的 `BootStorage` 拥有六类载荷，UEFI 腿只拥有五类（四个 `fill_*`，`fill_map_tables` 一次提交两表）；source 分区在 UEFI 腿由分类器与 DTB claims 两阶段直写 wire，storage 的 source 切片为空（第 575、577 行）。
- 两个直核腿各有一份栈上的 `BootStorage`，六类载荷齐全（包括 `fill_source_records` 写入的 source 记录）（第 576 行）；`BootReport<'a>` 只是借用视图，`'static` 只由 `.bss` 落地区支撑，不从堆上泄漏（第 580 行）。
- 直核面门链：`validate_requiring_sources` → `validate_before_tables` → `check_boot_postconditions` → `store_boot_report` → `boot_validate_and_prepare` → `kmain` 的 strict `validate` 与 postconditions 复核（第 584 行）。
- v1 接收面门链：`validate_requiring_sources` → `check_boot_postconditions` → `resume_boot_pt_alloc` → `boot_validate_and_prepare` → `store_kernel_info` → `establish_boot_dm` → `jump_to_kmain` → `kmain` 复核，且不经过 `validate_before_tables`（第 585 行）。
- v10 之后 `check_boot_postconditions` 只剩 `kern_virt_base > u32::MAX` 一条断言，半开区间重叠检查在共享校验体 `validate_view` 里三档都跑（第 587 行）。
- 直核面发布前另有断言：记录非空时 `authority` 必须等于至少一条记录的 `input_object`（第 587 行）。
- 五类错误各有落点：缺来源记录 → `FreeSpanWithoutMemorySource`；权威与记录不匹配 → 指名 authority 无记录的报错；重复提交 → 走 `fill_*` 的腿第二次调用 panic；半提交在现行 API 不可表示；跨镜像指针 → 接收侧读到零或 fault（第 589 行）。

## 与 C 的关键差异

- 交接载体：C 的全局 `kinfo` 地址链（`get_parameters(ebx, &kinfo)`、`pre_init` 返回 `&kinfo`）换成按值深拷的 `KernelInfo`，跨镜像三腿再加一层版本 10 的 `BootHandoffV1` wire（第 77、241、243 行）。
- 引导分工：C 内核不做 IO、由引导器填 `multiboot_info_t`；Rust 由 boot-shim 自己读（UEFI）或由 U-Boot `fatload` 代劳（riscv64），且只有 UEFI 腿需要 `ExitBootServices`（第 32、39–42 行）。
- 依赖形状：C 的引导器与内核只隔 multiboot 协议、没有编译期关系（第 457 行）；Rust 的 boot-shim 是独立产物却要与内核共享类型，依赖必须单向——`minix-kernel` 不依赖 boot-shim 也不依赖 `uefi`，`kernel-image` 只在 riscv64/aarch64 下反向依赖 boot-shim 的库（第 455、468 行）。
- 字段面：C `kinfo_t` 的 22 个字段退场、`KernelInfo` 收窄到 10 个，退场分三类（上浮为常量、移交专门设施、换表达不换信息）（第 105、166 行）。
- 外部面：`GET_KINFO` 从整个 `struct kinfo` 收窄为 48 B `KinfoStruct`（五个有读者字段加两个 C 布局位加 4 B padding）；模块表走 `GET_IMAGE`、`param_buf` 走 `GET_MONPARAMS`、`kmessages` 走新增 `GET_KMESSAGES`、内存账走固定地址的 `VmBootHandoff`（第 199、205 行）。
- 参数表：`param_buf` 语义规约化后有十条可观察分歧（重复键改首条生效、内部键大小写不敏感拒绝、容量耗尽丢当前条及其后全部记录等），全部落在 `GET_MONPARAMS` 的 wire 上可观察（第 220、233 行）。
- 内存账：C 的定长 `memmap` 数组（`MIN(MAXMEMMAP, NR_MEMS) = 16` 静默截断）换成两张切片表加 `SourceRecord` 覆盖审计；C 没有来源记录结构，来源隐含在“引导器给的”这个前提里（第 119、310 行）。
- 自举资源：C 有可回收的 unpaged 段、6 页静态页表池与页目录借槽；Rust 三者分别改为“没有这样的段”、注册槽加 bump 分配器、Direct Map 窗口加软件页表走查（第 327、333、351、355、382 行）。

VERDICT: READY
