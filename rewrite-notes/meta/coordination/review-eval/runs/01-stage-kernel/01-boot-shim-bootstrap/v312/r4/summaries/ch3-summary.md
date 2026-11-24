DOC: 01-boot-shim-bootstrap.md
CHAPTER: 3
INPUT-SHA256: e9f24e0609f67911648256b035481c27ce2646a4c087133764292208d325a8f1a

# 第 3 章 交接契约：下游章作者摘要

## 章定位与主计数
- 本章给出设计契约与取舍，关键行与实现走读交给第 4 章（§3.1，第 19 行）。
- 主计数是“五条生产腿”：两条 UEFI 链（x86_64、aarch64）+ riscv64 U-Boot shim + riscv64 `bootface` + aarch64 `bootface_a64`；五条腿都是一个引导面加一个它交付的内核镜像（§3.0，第 15 行；§3.5.1，第 383 行）。
- 设计轴另有三种交接形态（同镜像内调用、跨镜像跳转、直核自引导）；当前生产腿只用后两类，同镜像内调用是已退役的测试形态（§3.0，第 15 行）。
- 接线状态以 §3.1.1 的现状表为唯一权威：x86_64/aarch64 UEFI 与 riscv64 U-Boot shim 已接线；riscv64 UEFI shim 因编译器无 riscv64 UEFI 目标而未接线；两个直核面分别是辅助/嵌入式形态与测试通道，其中 riscv64 直核门只验证 DTB 表址与模块定位失败的错误路径，“启动成功”的主线证据是 U-Boot shim 的六个串口路标门，两者不能混读（§3.1.1，第 55–59 行）。
- 其余计数（三类链 6、真机门链 5、有门链的腿 4 等）的换算以 §3.6 节末表为唯一基准，不得另立计数（§3.6，第 523 行）。

## 3.1 协议换代
- C 的前提是引导器把内核与模块读进内存、填结构体、用两个寄存器把结构体地址交给内核第一段代码；内核自己不做任何 IO（§3.1，第 23 行）。
- 重写目标 x86-64/aarch64/riscv64，后两个没有 Multiboot 等价物；UEFI 只提供 Boot Services 环境与页/池两个分配接口，并不替谁加载内核（§3.1，第 25 行）。
- 分工被重切：UEFI 腿由 boot-shim 自己读文件（`SimpleFileSystem`）并取固件内存图，U-Boot 腿由 U-Boot 代劳读文件、shim 按 `BootFileTable` 查地址（§3.1，第 30–31 行）。
- UEFI 腿多出退出固件服务这一步；文件访问必须在 `ExitBootServices` 之前完成，生产入口把它排在九动作表的动作 2 与动作 6（§3.1，第 33–35 行）。
- 三条否决与一条采纳：否决 Multiboot2 扩展、各架构独立引导、UEFI 形态的内核自带 stub；采纳 opensbi 形态的内核自带 stub，即直核自引导，理由是它只反向依赖 boot-shim 的库函数而非引导器产物（§3.1，第 44–47 行）。

## 3.2 `KernelInfo`：wire 与字段台账
- C 的 `kinfo` 是全局变量，整条链传地址；Rust 改为显式按值交接，载荷内容三形态一致，必须按值深拷进接收方私有存储，指针不能跨边界存活（§3.2，第 68 行；第 76 行）。
- 现役 `KernelInfo` 共 10 个字段，计数链是 16 → 13 → 14 → 10：13 去掉 `free_upper_idx`/`bootstrap_start`/`bootstrap_len`，14 加入 `authority`，wire v10 再删 `startup_objects`/`user_sp`/`kern_stack_top`/`syscall_entry`（§3.2.1，第 85 行）。
- 22 是 C `kinfo_t` 的退场累计数，不是本结构字段数；字段台账按与 C 的关系分六类：保留 `memmap`，改型 `param_buf`/`module_list→boot_modules`，改名 `vir_kern_start→kern_virt_base`，升为字段 `kern_phys_base`/`kern_size`，删除 22 个 C 字段，新增 `reserved_regions`/`source_records`/`platform_sources`/`authority`（§3.2.1，第 85 行；第 89–96 行）。
- v10 删除四个成员：`user_sp`、`kern_stack_top`、`syscall_entry` 都是两端可算的同一常量关系（`user_sp` 每腿都填 `USER_STACK_TOP`，`kern_stack_top` 改为访问器派生，`syscall_entry` 仓内零读者）；`startup_objects` 的唯一读者是 strict 门的一条覆盖断言，现由内存图两表回答（§3.2.1，第 100 行）。
- v10 的 wire 后果：信封 160→128 B，startup 分区（20×72=1440 B）退场，八页 arena 余量 2144→3584 B，`BOOT_HANDOFF_V1_VERSION` 9→10 且收发两侧精确比较（§3.2.1，第 100 行）。
- `authority`（`RamAuthority::DTB`/`UEFI`，内含 `InputObjectId`）由构造点写入：v1 三腿由接收侧 `decode_envelope` 从信封复制，两个直核面在 `arch_boot` 调用点直接传 `RamAuthority::DTB`（§3.2.1，第 102–104 行）。
- `memmap` 容量口径：Rust 落地区 128 槽，VM 交接消费上限 64 条，`VmBootHandoff.deducted` 另有 47 条；C 的 16 条静默截断不再继承（§3.2.1，第 99 行）。
- 协议有两层版本号：协议身份恒为 v1，信封版本号当前 10；本篇裸写的 v9/v10 一律指信封版本，`VmBootHandoff` 写 `handoff vN`（§3.2.3，第 223 行）。
- 进程内结构不用 `#[repr(C)]`，只有 `PlatformDescSource` 为例外（为钉 16 B 句柄形状，字段顺序仍不是跨镜像 ABI）（§3.2.3，第 219 行）。
- v10 信封固定 128 B、整数小端、偏移相对 arena 基址；分区固定偏移为 `memmap` 256、`reserved_regions` 2304、`boot_modules` 6400、`platform_sources` 6784、`param_buf` 6848、`sources` 7872；`WIRE_END=7872`，`WIRE_SOURCES_END=29184`，`ARENA_CAP=32768`（§3.2.3.1，第 227 行；第 252–261 行）。
- 描述符只记 `byte_len`，地址由 arena 基址加协议偏移推导，wire 上没有指针；运行期字段（根页表物理地址与 bump 三件套）在 shim 建根后原地补进信封，因此三腿都只需传 arena 基址一个数（§3.2.3.1，第 261–263 行）。
- 深拷不变量由真机读数支撑：`res=127 zeroed=127`，以及 15 条 conventional 条目到 VM 交接分类点长度全读成 0，后果是 VM 自由清单塌成零条（§3.2.4，第 269 行）。

## 3.3 两张内存表与 `SourceRecord`
- `memmap` 是“可分配”候选，`reserved_regions` 是“保留、不可分配（但可经 Direct Map 访问）”候选；同一物理字节可在不同阶段换表，但不能同时被两张表拥有（§3.3，第 277 行）。
- 产出方式按来源分三组：两条 UEFI 链在 `ExitBootServices` 配对循环里按固件类型标签分流；U-Boot shim 读 DTB `/memory` 的 `reg` 并用 `KERN_PHYS_BASE` 削出保留段（OpenSBI 占 `[0x8000_0000,0x8020_0000)`）；两个直核面共用同一份 DTB 解析，aarch64 传 `fw_end = 0`（§3.2.1，第 119–121 行）。
- UEFI 腿把内核 LMA 跨度预订成 `LOADER_DATA`，因此内核不在自由表内；`ReservedMapped` 进保留表，无 `WRITE_BACK` 则落 `Side`（§3.2.1，第 114 行）。
- `SourceRecord` 共 11 个字段，按四组读：身份组 `id`/`local_source`/`snapshot_id`，范围组 `range`/`address_domain`/`virtual_start`，分类组 `kind`/`origin`/`input_object`，固件原值组 `attribute`/`raw_type`（§3.3，第 279–286 行）。
- I2 的判据是覆盖审计：free 表每个字节必须能被 `kind=Memory` 的记录解释，reserved 表每个字节必须能被 reservation 类记录解释；strict 门里说不出来源即 fail-closed（§3.3，第 290 行）。
- C 侧没有这个结构：`memmap` 条目只有基址、长度与固定 `AVAILABLE` 类型标签，来源隐含在“引导器给的”这个前提里；Rust 把它显式化，直核腿也保留同一份记录以复用同一审计（§3.3，第 290 行）。

## 3.4 bootstrap 区间与分配器换手
- C 的 `bootstrap_start/len` 指向链接脚本夹出的 unpaged 段：执行地址等于装载地址，`kmain` 后段用 `add_memmap` 归还给通用分配器（§3.4.1，第 300–307 行）。
- Rust 所有生产链接布局都是高半 VMA，不存在“链接上可单独界定、分页后不再需要”的内核段；`bootface` 代码虽只在分页前执行，但没有独立链接边界，不能单独归还（§3.4.1，第 313 行）。
- 因此该字段对在 Rust 侧没有语义内容：先写死 `(0,0)` 加硬断言，再整体删除；wire 7→8 释放 16 B，连同 `free_upper_idx` 的 8 B 共 24 B，信封 184→160（§3.4.1，第 315 行）。
- 误设后果有反事实推演：把 `bootstrap_len` 填成 `kern_phys_base.0` 会把 `[0, kern_phys_base)` 扫进空闲清单，覆盖 OpenSBI、DTB、U-Boot 与 shim；字段删除后“提供可误设回收区间”的接口面整体消失，险情在类型上不可复发（§3.4.1，第 317–328 行）。
- 页表页分配在 C 里是 `alloc_pagetable` 的 6 页静态池、用完 panic；4 级页表下 6 页只够两个 PML4 槽，第三个槽就会耗尽（§3.4.2，第 331–333 行）。
- Rust 把页表页分配抽成无参函数指针槽（`pt_alloc` 的 `register`/`alloc_pt_page`）；换手由一次 bump 池初始化、三次 `PT_ALLOC` 注册（shim 与接收镜像各一份，经 `is_registered()` 守卫；VM 侧 `vm_pt_alloc` 一次）与一次 VM `PT_FREE` 归还钩子注册组成；槽是“写一次”，重写是 bug（§3.4.2，第 335–347 行）。
- 扣除按整段而非已用部分：`build_vm_handoff`/`classify` 的口径是“consumed pages and remainder are both kernel-reserved”；所有启动模块字节（含 VM 自己）都算内核保留，因为 Rust 侧模块 blob 到 VM 启动才被搬走（§3.4.2，第 351 行）。
- `free_upper_idx` 的借槽机制在 64 位退场：内核改用 Direct Map 窗口加软件页表走查，不借当前页表槽位；三架构都实现 `Paging::inherit_supervisor_half` 把高半条目复制进新进程根；字段删除后 `KinfoStruct.freepde_start` 恒填 0，48 字节 GET_KINFO 载荷不变，64 位报告 0 是诚实的，因为“第一个空闲槽位”这个概念本身不存在（§3.4.3，第 360–365 行）。

## 3.5 取件抽象与 crate 依赖方向
- 取件抽象不用单实现 trait：U-Boot 腿入口是自由函数 `prepare_boot`，测试接缝由 `FileLoader`（`MockLoader`）提供；两个 boot-shim 族只各写 `read`，装载逻辑只有一份，两个直核面共用 `bootface_common` 的 `place_modules` 与 `run_self_boot`（§3.5.1，第 387 行；第 408–412 行）。
- crate 依赖必须单向：`minix-kernel` 依赖表里没有 boot-shim 也没有 uefi；`kernel-image` 只在 riscv64/aarch64 target 下反向依赖 boot-shim 的库（只开 `opensbi`）；共享类型住 `minix-boot`（只依赖 `minix-types` 与 `fdt`），避免成环（§3.5.2，第 442–450 行）。

## 3.6 五条生产腿与收敛点
- 入口骨架三行：直核面 `arch_boot → arch_boot_finish → arch_boot_impl → jump_to_kmain`；v1 接收 `arch_boot_resume_v1 → resume_additive → jump_to_kmain`；v1 发送 `prepare_and_enter_kernel_image → enter_kernel_image_v1`（§3.6，第 466–469 行）。
- 三条对外入口是 `arch_boot`、`enter_kernel_image_v1`、`arch_boot_resume_v1`；收敛点分两处：直核家族收在 `arch_boot_finish`，跨镜像三腿的接收侧收在 `arch_boot_resume_v1 → resume_additive`（§3.6，第 479 行）。
- 跨镜像腿多一层：shim 分配八页 arena、写 v1 协议、建表开分页、把运行期字段补进 arena，再绝对跳转到入口；入口寄存器只带 arena 基址，具体寄存器与 x86_64 trampoline 见第 4 章（§3.6，第 485 行）。
- 虚拟入口与物理 arena 基址过去是一对相邻裸 `u64`，交换后仍能编译但首次取指即故障；现在由值对象按字段名承载，`PreparedJump`/`prepare_kernel_image_v1`/`jump_kernel_image_v1` 都是 crate 内私有，唯一公开入口是 `enter_kernel_image_v1`（§3.6，第 487 行）。
- 交接载荷带 `bump_next`：两个镜像各链接一份 `BootAlloc`，接收方若从区间基址重新发页会重发 shim 已用的页表页；UEFI 腿的 arena 不占 bump 池，U-Boot 腿的 arena 起点不低于 `bump_end`（§3.6，第 491 行）。
- 接收侧先把六个分区解码进六个 `.bss` 落地区，`resume_additive` 的 `store_kernel_info` 跳过字节拷贝但仍构造 `KernelInfo` 并写 `KERNEL_INFO` 槽，顶部一次性守卫使第二次调用 panic（§3.6，第 493 行）。
- riscv64 直核面从 DTB `/chosen` 的 `opensbi,boot-file-table` 取表址，先过 `in_memmap_range` 再过魔数，失败即 halt；备用 `a2` 参数通道已删除（§3.6，第 497–499 行）。
- 两个“另一做法”各撞一次：aarch64 退回内联执行会在第一次 `switch_address_space` 后失去内核取指映射；接收侧按“干净启动”重建 bootstrap 根会清零正在使用的根，故障落在下一个冷取指上（§3.6，第 507–509 行）。
- 直核自引导的落位不对称：x86_64 无对应形态，aarch64 以覆盖测试为主，riscv64 测试与真板嵌入式并存；因此它是辅助启动路径而非三架构主线（§3.6，第 515–519 行）。

## 3.7 I3/I4 所有权与门链
- I3 与 I4 是两条相邻检查：载荷先落到自己的存储再发布；接收侧校验在消费（建表/映射/分配）之前完成（§3.7，第 541 行）。
- “消费前”不等于“发布前”，且两族包装调用次序相反：直核面先 `store_boot_report` 再 `boot_validate_and_prepare`；v1 接收面先 `boot_validate_and_prepare` 再 `store_kernel_info`（§3.7，第 543–547 行）。
- 所有权按腿分：U-Boot shim 腿的 `BootStorage` 拥有六类载荷；UEFI 腿只拥有五类（四个 `fill_*` 调用），source 分区由分类器与 DTB claims 两阶段直写 wire，storage 切片为空（§3.7，第 551–553 行）。
- 两个直核腿各拥有一份栈上的 `BootStorage`，六类载荷齐全；`fill_*` 在闭包返回时提交计数，族内半提交不可表示，跨族半提交由接收侧的 `memmap`/模块/来源覆盖检查兜住（§3.7，第 552–554 行）。
- 逐腿门链：直核面 `validate_requiring_sources → validate_before_tables → check_boot_postconditions → store_boot_report → boot_validate_and_prepare → kmain` 复核；v1 接收面经 `resume_boot_pt_alloc` 后 `boot_validate_and_prepare`，不经过 `validate_before_tables`，并在 `store_kernel_info` 后 `establish_boot_dm → jump_to_kmain`（§3.7，第 560–561 行）。
- v10 之后 `check_boot_postconditions` 只剩 `kern_virt_base > u32::MAX` 一条断言；镜像/模块与模块间的半开区间重叠检查在共享校验体 `validate_view` 里三档都跑（§3.7，第 563 行）。
- 直核面在发布前另有一条可信链断言：记录非空时 `authority` 必须与至少一条记录的 `input_object` 相同（§3.7，第 563 行）。
- 五类错误各有落点：缺来源记录 → `FreeSpanWithoutMemorySource`；权威与记录不匹配 → 指名 authority 无记录的报错；重复提交 → 走 `fill_*` 的腿第二次调用 panic；半提交在现行 API 不可表示；跨镜像指针 → 接收侧读到零或 fault（§3.7，第 565 行）。

## 与 C 的关键差异
- 引导协议：C 的内核不做 IO、由引导器代劳；Rust 由 boot-shim 自己读（UEFI）或由 U-Boot 代劳（riscv64），内核只接收交接，不再有“引导器填结构体 + 寄存器传参”的统一形态（§3.1，第 23–33 行）。
- 交接载体：全局 `kinfo` 指针链换成按值深拷的 `KernelInfo`，跨镜像三腿再加一层 `BootHandoffV1` wire（版本 10），进程内结构不承诺布局（§3.2，第 68 行；§3.2.3，第 219 行）。
- 字段面：`kinfo_t` 的 22 个字段退场，`KernelInfo` 收窄到 10 个；`param_buf` 语义规约化后有十条可观察分歧，包括重复键改首条生效、内部键大小写不敏感拒绝、容量耗尽丢当前条及其后全部记录（§3.2.1，第 85 行；§3.2.2.4，第 202–205 行）。
- 外部面：`GET_KINFO` 从整个 `struct kinfo` 收窄为 48 B `KinfoStruct`（五个有读者字段加两个 C 布局位）；模块表走 `GET_IMAGE`、`param_buf` 走 `GET_MONPARAMS`、`kmessages` 走新增 `GET_KMESSAGES`、内存账走固定地址的 `VmBootHandoff`（§3.2.2.2，第 179–185 行）。
- 内存账：C 的定长 `memmap` 数组换成两张切片表加 `SourceRecord` 覆盖审计，C 的 16 条静默截断不继承（§3.3，第 290 行；§3.2.1，第 99 行）。
- 自举资源：没有可回收的 bootstrap 区间，页表页从 6 页静态池改为注册槽加 bump 分配器，`free_upper_idx` 的页目录借槽被 Direct Map 窗口与软件页表走查取代（§3.4，第 294 行；第 365 行）。

## 下游可依赖的边界
- 第 4 章接走关键行与实现走读：入口寄存器约定、九动作表、`land_and_store`、分区解码与 `kmain` 复核（§3.1，第 35 行；§3.2.1，第 123 行；§3.6，第 485 行）。
- 第 5 章接走门与证据：接线状态、I1–I4 宿主证据、各腿门脚本与真机路标；本章只保留概念入口与时序位置（§3.8，第 582 行；§3.1.1，第 55–59 行）。
- 02 篇（高半内核）接走 `AT()` 与两份 `pg_utils.o`、接收壳分派次序，04 篇接走 DTB/RSDP 平台源解析；本章不重复这些机制（§3.4.1，第 306 行；§3.6，第 493 行；第 503 行；§3.2.2.3，第 195 行）。
- 深拷不变量只有真机读数支撑；页表不重放与复用清零两条机制候选都未排除，N-5 探针为 print-only，结论由第 5 章给（§3.2.4，第 269–271 行）。
- 页表写入口 `new_from_page(root_page, channel: PteChannel)` 有三条通道（`Identity`/`KernelDm`/`VmDm`），是设计契约的一部分（§3.4.3，第 495 行）。

VERDICT: READY
