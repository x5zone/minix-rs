DOC: 01-boot-shim-bootstrap.md
CHAPTER: 4
INPUT-SHA256: 05c92ce54d6785ed2704f84ac0e7a7e57a3d807e6c4b43f3d9b762f3368e4ee2

# 第 4 章 实现详解：下游章节摘要

## 入口与调用链

- 本章回答三件事：九件事按什么顺序做、每件事失败落在哪、交接载荷最后被谁深拷进内核自己的 `.bss`；读后应能说出两条产出路径（直核与跨镜像）、六个落地区与门链在各腿上的实际执行序（§4.0，第 7 行）。
- UEFI 入口只做一行转交：`main` 调 `prepare_and_enter_kernel_image(boot_shim::BOOT_PT_BUMP_PAGES)`；该函数返回 `!`，内部按「准备 → 退出固件服务 → 交接」三段展开（§4.1，第 28 行）。
- 本章有六套易撞编号：Step 0–4（内核建根，时间序）、动作 1–9（UEFI 链九件事，稳定标签）、时间拍 1–10（九动作的真实执行序）、防线 A–D（模块装载四道检查，按对象分类）、Step 2b/2c（Step 2 内两小步，时间序）、D1–D5（第 2 章次序约束名，不是本章动作）（§4.1，第 19 行）。
- 交接段路标：`enter_kernel_image_v1` 跳独立 `kernel.elf` 高半入口 → `arch_boot_resume_v1` 解码六个分区进 `.bss` → `resume_additive` → `kmain` 复核后进 scheduler（§4.1，第 44 行）；直核腿把「跳 kernel.elf」换成「同镜像直接调 `arch_boot`」（§4.1，第 49 行）。
- 收敛点按腿分两个：Step 0–4 在本章立住（Step 0 是校验与分配器注册检查，`boot_alloc_region()` 为 `None` 即停机，没有从内存图切兜底区间的路径），直核家族收敛在 `arch_boot_finish`，跨镜像三腿经 `arch_boot_resume_v1` 汇入 `resume_additive`（§4.1，第 51 行）。
- 页表页预算是上限不是用量：`BOOT_PT_BUMP_PAGES` 常量值 1024 页（4 MiB），两个直核面另用 `PT_BUMP_PAGES = 256`；实际消耗由 `boot_alloc_used_bytes()` 在交接时记为 `kernel_allocated_dynamic`，不靠预算反推（§4.1，第 72 行、:75）。

## 九个动作与时间拍

- 动作 ID 只是稳定标签、不承担顺序语义；真实执行序是 10 个时间拍，动作 2 拆成「读/预订」与「拷贝/模块」两段（§4.2.1，第 95 行）。
- 时间拍 1–10：读 `kernel.elf` 并预订 LMA 跨度 → 分配 root 页表页与 bump 区（`init_boot_pt_alloc`）→ 拷贝 ELF 段并加载 12 个模块 → 定位平台描述符来源并归一化 `param_buf` → 分配八页 arena → 从 `BootStorage` 写信封/模块/平台源/参数 → `GetMemoryMap`、分类、写 source 记录并用同一 MapKey 调 `ExitBootServices` → 提交 `MapCounts` 与两张内存表 → 构造并复核 `BootReport` → 建根、开分页、补运行期字段、跳转（§4.2.1，第 97 行）。
- 分类必须与退出共用一个循环：`ExitBootServices` 要求传入最后一次 `GetMemoryMap` 的 MapKey，不一致时固件以 `EFI_INVALID_PARAMETER` 拒绝，调用方重取内存图、重新分类、再试（§4.2.1，第 124 行）。
- 配对循环按状态码分派：`BUFFER_TOO_SMALL` 只在第一次 EBS 之前允许扩容缓冲，`EFI_INVALID_PARAMETER` 允许重分类一次，其他状态立即失败；总尝试用尽或复用缓冲仍不足即 fail-closed，不沿用旧分类结果，重试前 `reset_map_partitions` 清旧 wire 条目（§4.2.1，第 126 行、:119）。
- 动作 2 的顺序理由：读 ELF 的 `Vec` 早于预订分配，若落进镜像跨度 `AllocateAddress` 拒绝并停机，不会静默重叠；预订之后固件发出的任何页都不可能在镜像跨度内，`alloc_module_pages` 的拒绝与 root/bump/模块复查是第二道防线（§4.2.1，第 130–132 行）。
- 两处省略段的时序边界：配对循环体内的 DTB 头 preflight 与 `authorize_and_copy` 都在最后一次 `GetMemoryMap` 之后、`ExitBootServices` 之前；EBS 之后不写 startup 对象分区（wire 无此分区），动作 6 之后直接进动作 7（§4.2，第 91 行）。
- 失败落点：读文件失败在 shim 的 `read_required` panic；EBS 配对失败在配对循环重试或停机；结构校验失败在发送侧 `boot_validate_and_prepare` 或接收侧 `resume_additive` 的断言；建根与开分页失败在 `build_bootstrap_root_and_enable` 的 halt；`kmain` 的 strict 门失败在进入 scheduler 之前 panic（§4.1，第 49 行）。

## 描述符分类：五步判定与两道内联闸

- `classify` 负责整图，单条描述符走五步判定，中间夹两道内联闸 `checked_shape` 与 `checked_len`（§4.2.2，第 136 行）。
- 先立住几个令牌：`LAST_KNOWN` 是 `UNACCEPTED`（15），类型大于它落 `UnknownType`；`AMBIGUOUS` 是两套官方文本命名冲突的位，任一置位即拒绝；`PROFILE_ONLY` 只存在于某一固件编码；`TYPE_INDEPENDENT` 是 `RUNTIME | NON_VOLATILE | SPECIAL_PURPOSE`，当前只有 `RUNTIME` 能到判定步 4（§4.2.2，第 138 行）。
- 判定步 1 只放类型 ≤ `LAST_KNOWN`、属性只含 `KNOWN` 位、无 ISA 掩码者；判定步 2 拒绝 `UNACCEPTED` 与 `PAL_CODE` 为 `RefuseToBoot`，先于后续一切（§4.2.2，第 142–143 行）。
- `checked_shape` 在步 2 后、步 3 前，所有未被步 2 拒绝者（含 `Excluded`/`DevicePath`）都经过；判定步 3 把 `RESERVED`/`UNUSABLE` 定档 `Excluded`、`MMIO`/`MMIO_PORT_SPACE` 定档 `DevicePath`，先于属性判定返回（§4.2.2，第 144–145 行）。
- `checked_len` 在步 3 后，因此 `Excluded` 与 `DevicePath` 不经过它；判定步 4 属性含 `TYPE_INDEPENDENT` 即 `Side`；判定步 5 按 `WRITE_BACK == 0` 与类型表定档，`CONVENTIONAL` 可分配，`LOADER_*`/`BOOT_SERVICES_*`/`ACPI_RECLAIM` → `ReservedMapped`，其余 `Side`（§4.2.2，第 146–148 行）。
- 整图级拒绝不属于五步：同地址域描述符两两重叠（`OverlapsDescriptor`）与四类容量上限（`WIRE_MEMMAP_CAP`、`WIRE_RESERVED_CAP`、`WIRE_SOURCES_CAP`、`side_cap`）命中即整图 fail-closed（§4.2.2，第 150 行）。
- `Excluded`、`Side`、`DevicePath` 都不进 free list、也不进 `reserved_regions`（§4.2.2，第 160 行）；另有一条与分流正交的界：凡到 `checked_len` 者整段须在页表可表达的物理地址上限 `pa_limit` 内，越界整图作废、不截断，`pa_limit` 是页表地址宽度而不是 RAM 顶（§4.2.2，第 162 行）。
- 分配上界 `bootstrap_alloc_limit()` 取 `boot_dm_admissible_end() - 1`，该界是 `min(BOOT_IDENTITY_MAP_END, VM DM 窗口物理上界)`（`BOOT_IDENTITY_MAP_END = 0x1_0000_0000`）；`MaxAddress(limit)` 的语义是分配出的末字节不超过 limit（§4.2.2，第 162 行）。

## 五条腿的发送与接收视图

- 五条生产腿是两条 UEFI 链、U-Boot shim、两个直核面；发送侧都只构造 `BootReport<'_>`（直核面借用栈上 `BootStorage`，三条 v1 腿把它序列化进 arena 协议），发送侧不构造 `KernelInfo`（§4.4，第 235 行）。
- 接收侧统一 `land_and_store`：直核腿经 `store_boot_report`，v1 腿经 `arch_boot_resume_v1` 解码后由 `store_kernel_info` 包装；两条路径都先把切片深拷进内核 `.bss`，再生成唯一的 `KernelInfo`（§4.4，第 235 行）。
- 发送与接收共用只读视图 `KernelInfoView`：九个访问器覆盖 `memmap`、`reserved_regions`、`boot_modules`、`platform_sources`、`param_buf`、`source_records` 与三个镜像跨度字段，`KernelInfo` 与 `BootReport<'_>` 都实现它，两份形式因此不能漂移（§4.4，第 248 行）。
- 字段来源按腿不同：`memmap` 在 UEFI 取配对循环最后一次成功 `GetMemoryMap` 的 conventional 列表，U-Boot 走 `argv[0]`，riscv64 直核走 `a1`，aarch64 直核读固定 `DTB_PA`（§4.4，第 252 行）；`authority` 直核面传 `RamAuthority::DTB`，UEFI 发送侧传 `InputObjectId::UefiMemoryMap`、解码为 `RamAuthority::UEFI`（§4.4，第 257 行）。
- `kern_stack_top` 有三条语义：它是镜像尾（`.bss` 末尾 `ALIGN(0x200000)` 收口后的地址），与 C 的 `_kern_size` 不可混用；`kernel_boot_stack_top` 是 64 KiB 引导栈数组自身的顶，两者相差 0 到 2 MiB 减 16；清零语义只对跨镜像腿成立，两个直核面的 `_start` 只清到 `__bss_end`（§4.4，第 262 行）。

## 六个落地区与名字池

- 六个定长存储区（溢出即 panic）：`RESERVED_REGION_STORE` 256、`MEMMAP_REGION_STORE` 128（C `MAXMEMMAP=40` 提额）、`BOOT_MODULE_STORE` 12、`PLATFORM_SOURCE_STORE` 4（真实上限 2 × 有意余量）、`PARAM_BUF_STORE` 1024（C `MULTIBOOT_PARAM_BUF_SIZE`，先清零再复制）、`SOURCE_RECORD_STORE` 296 条记录（`WIRE_SOURCES_CAP`，每条 72 B；发送侧 `BootStorage` 的 source 槽只有 40，超过 fail-closed）（§4.5，第 327–332 行）。
- 表末三行不是 store：`KernelInfo.memmap` 是长度等于 `MEMMAP_REGION_STORE` 已提交条数的切片；`VmBootHandoff.free_regions` 容量 64、`VmBootHandoff.deducted` 容量 47（3 条固定扣除 + `MAX_BOOT_REGIONS` 32 + `NR_BOOT_MODULES` 12，编译期断言），二者交接前容量断言 panic、fail-closed（§4.5，第 334–336 行）。
- 名字池 `BOOT_MODULE_NAME_STORE` 每槽 16 字节，是唯一允许截断的存储区：直核腿取 `min(len, 15)` 后用 `from_utf8`，切开多字节序列取 `valid_up_to()` 的最长合法前缀；v1 接收路径 `name_len` 可到 16、不做 `min(15)`，按握手协议要求 ASCII，不合法即 panic（§4.5，第 338 行）。
- `land_slice` 的 `src.as_ptr() != dst.as_ptr()` 不是防御性假设：生产路径有两个 store 调用点，`store_boot_report` 真正拷贝一次，`resume_additive` 的 `store_kernel_info` 同址跳过；`kmain` 不再调用它，只通过 `kernel_info()` 读同一 `.bss` 槽，顶部一次性守卫让第二次调用直接 panic（§4.5，第 340 行）。
- 只做一半深拷的后果：`reserved_regions` 落地而 `memmap`/`boot_modules` 保持原指针时，free list 退化成空记录，故障现场离根因隔着整个分类阶段（§4.5，第 346 行）。

## arena 与 BootAlloc 换手

- 三个名字分工：arena 是三条 v1 腿交接用的八页物理区（属 wire），`BootAlloc` 是接收镜像的页表页游标（属内核分配器），`VmBootAllocator` 是 VM 启动期的取页游标（属 VM 交接）（§4.6，第 350 行）。
- 同一份 `BootAlloc` 两种进入：`init(base, end)` 把游标置回 base，两个直核面经共用 `run_self_boot` 只初始化 bump 区间、注册发生在随后调用的 `boot_validate_and_prepare`，`minix-kernel` 自身不再调用 `init`；`resume(base, next, end)` 从已被消耗的位置续接，跨镜像路径必须用这一种，`arch_boot_resume_v1` 在解码信封后、进入本架构委托壳之前调用它（§4.6，第 363–364 行）。
- 次序反了，Step 0 会看到 `boot_alloc_region()` 为 `None`，没有从内存图切兜底区间的路径，后果是 fail-closed 停机，而不是把游标重置到某段内存图起点（§4.6，第 366 行）。
- 两个 bump 实例不共享游标、只共享纯值核心 `minix_boot::BumpRegion`；U-Boot shim 的固定池按「根页 → 1024 页页表子区间 → 模块页 → arena」发放，内核 `BootAlloc` 只续用页表子区间，游标越过子区间末尾会看到 `next > end` 并在早期路标 panic；编译期断言固定池常量，运行期断言实例区间（§4.6，第 370 行）。
- arena 生命周期合同：`arch_boot_resume_v1` 的解码是最后一次读取，六个载荷全部复制进 `.bss` store、`KernelInfo` 切片指向这些 store、`arena_pa` 不保留；VM 自由页清单在 `kmain → build_vm_handoff` 才发布，严格晚于解码，于是 `LastRead(arena) ≺ Publish(VMFreePages)`，arena 页可按生命周期回收，不做永久扣除（§4.6，第 372 行）。

## 逐腿门链

- 直核面执行序：strict（`validate_requiring_sources`，两个 `bootface` 在调 `arch_boot` 之前显式调用）→ 建表前门 `validate_before_tables` → postconditions → `store_boot_report` → `boot_validate_and_prepare` → `kmain` 的 strict 与 postconditions 复核（§4.4.1，第 287 行）。
- v1 接收面执行序：strict → postconditions → `resume_boot_pt_alloc` → `boot_validate_and_prepare` → `store_kernel_info` → `kmain` 复核，且不经过建表前门（`resume_additive` 体内没有 `validate_before_tables`）；接收面 postconditions 的可见调用点在 `arch_boot_resume_v1` 的 `kinfo.validate_requiring_sources()` 之后、`resume_boot_pt_alloc` 之前（§4.4.1，第 289 行）。
- v1 发送侧不在表内：它在建根前只跑 `boot_validate_and_prepare`，不跑建表前门与 strict（§4.4.1，第 289 行）。
- 各门挡什么：`boot_validate_and_prepare` 挡镜像没装成功、布局常量写错、ABI 栈对齐、分配器未注册、页大小能力缺失；窗口组装后逐窗 `end <= phys_addr_limit` 挡引导窗口越过平台物理上限；建表前门挡空镜像、内存图丢失、参数超 C 固定容量；postconditions 只剩 `kern_virt_base > u32::MAX` 一条 4 GiB 门（§4.4.1，第 304–307 行）。
- 共享校验体在建表前门、`kmain` 入口与生产腿 strict 三处都跑：两表互不相交；内核与模块、模块与模块按半开区间不重叠（相切放行，加法用 `checked_add`）；按 `MODULE_NAMES` 位置核对模块名（§4.4.1，第 309 行）。
- 窗口类型边界：裸 `(u64, u64)` 只允许出现在固件与分配器边界（`boot_alloc_region()` 返回值、U-Boot 主函数拆 bump 那一处），进入内核内部一律 `PhysRange`；`BootWindows::push` 是转换点，拒绝空区间，`PhysRange::new` 拒绝反向区间（§4.4，第 283 行）。

## 装载防线与名字表

- 四道防线 A/B/C/D 守不同对象：A 每段文件字节区间与该段及所有段的目标 LMA 区间不相交；B 各段目标 LMA 区间两两不相交；C 模块区间不落进内核物理跨度；D 在接收侧重查同一对关系并追加模块对模块，落点 `KernelInfo::validate_requiring_sources` 的两段断言（§4.3，第 175–180 行）。
- 名字表 12 项住在 `minix-boot`：`NR_BOOT_MODULES = 12` 等于 C `boot_image` 表的用户态段长度，boot-shim 与内核 strict 门读同一份常量；顺序为 `ds, rs, pm, sched, vfs, memory, tty, mib, vm, pfs, mfs, init`；位置不是进程号，`ds` 在位置 0、进程号 6 来自 `com.h`（§4.3，第 196–198 行）。
- 互换 `tty` 与 `mib` 的反事实：三条 v1 发送腿装载全部成功、strict 门的按位置核名只看到每个位置都有名字，症状推迟到第一次对 `tty`/`mib` 发系统调用；两个直核腿的 `place_modules` 会按 `NAME_POOL` 逐槽核对 basename 并当场停机（§4.3，第 231 行）。
- `BootModule.len` 记的是修剪后的运行期文件长度（最后 PT_LOAD 的文件尾），不是页数；页内余量显式清零；缺件是 panic 而非 `continue`，因为 `validate` 只查 `boot_modules` 非空，静默跳过会把错误推到按位置绑定的内核侧（§4.3，第 213–216 行）。
- U-Boot 路径的 `entry_path_eq` 把「路径必须 NUL 结尾」写进匹配等式，这个 NUL 是 `build_shim_table`（写路径字节加终止 NUL）与查表器之间的契约；`BootFileTable::valid_entries` 把 `entry_count` 夹到容量上限，写坏的计数只会让多余条目被忽略（§4.3，第 229 行）。

## C 函数落点

- 对照表按「函数到落点」排，判定分改型、保留（同一动作或语义）、职责转移、无对应物；三者冲突时一律以源码为准（§4.7，第 378 行）。
- 改型的代表行：`multiboot_init` → boot-shim `main`；`pre_init` → `prepare_and_enter_kernel_image` 与 `opensbi_helpers::prepare_boot`；`get_parameters` → 前者加 `pair_and_classify`；`mb_set_param` → `normalize_param_buf`；`add_memmap` → `pair_and_classify`/`build_memmaps` 加内核侧 `FreeRangeSet`；`cut_memmap` → `FreeRangeSet` 的切割；`overlaps` → 防线 A/B/C/D；`pg_clear` → `new_from_page` 的清零；`pg_identity`/`pg_mapkernel` → 建根函数的 Step 1/Step 2（§4.7，第 382–392 行）。
- 保留与职责转移：`pg_load` 保留（`mov cr3` 同一动作）、`pg_map` 保留语义；`vm_enable_paging` 改型（多了 `EFER.NXE`、少了 `PSE`）；`pg_alloc_page` 职责转移到运行期 VM `phys_mem`；`alloc_pagetable` 改型为注册式分配器 `alloc_pt_page`（§4.7，第 393–397 行）。
- `alloc_lowest` 标「无对应物」：它服务的 16 位启动代码属 AP 启动，64 位侧对应机制是 AP 停车邮箱加启动记录（`smp_init` 与内核镜像 `park` 段）；若将来出现低地址分配需求，应以新机制重写（§4.7，第 399 行）。

## Direct Map 概念入口

- DM（Direct Map）是内核访问物理内存的一种映射方式：为一定物理地址范围建立固定的虚拟地址窗口，使内核能通过该窗口访问对应物理页（§4.8，第 403 行）。
- DM 覆盖建立在启动信息存储之后、进入 `kmain` 之前，但两组腿的链不同：直核面是 `store_boot_report` → `arch_boot_impl`（内含 `build_bootstrap_root_and_enable` 与 `establish_boot_dm`）→ `jump_to_kmain`；v1 接收面在 `resume_additive` 内是 `boot_validate_and_prepare` → `store_kernel_info` → `establish_boot_dm` → `jump_to_kmain`（§4.8，第 405 行）。
- v1 接收面不调用 `arch_boot_impl`，因为活动根只做加法、重建会清零活动根；`establish_boot_dm` 在已活动的 bootstrap 页表根上追加映射，不重新创建也不替换根页表（§4.8，第 405 行）。
- 边界句：能通过 DM 访问不代表该物理页可分配给 VM；未被 DM 覆盖的候选内存不能进 VM 自由表，否则 VM 分配出的页面可能无法被内核正常访问（§4.8，第 407 行）。

## 失败对照与最小示例

- 把 `pt_alloc::register` 挪到第一次 `alloc_pt_page` 之后，Step 1/2 首次 `map_huge` → `alloc_pt_page` 会断言 `pt_alloc::alloc_pt_page called before register`；注册必须先于第一次取页，且不能从内存图推断（§4.9，第 413 行）。
- 最小示例是一条 `grep`：内核侧应命中 16 行 `boot_stage!`（含 Step 1/2、Step 4 与 `kmain` 各 Phase），镜像侧应命中 6 行 `### minix-rs kernel-image`（§4.10，第 419–424 行）。
- 术语表固定六个词：九个动作、落地区、门链、arena、DM、EBS；下游复用这些词时以 §4.12 的定义为准（§4.12，第 434–441 行）。

VERDICT: READY
