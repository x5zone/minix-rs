DOC: 01-boot-shim-bootstrap.md
CHAPTER: 1
INPUT-SHA256: 11905f6ddb1b06940e9d410e553f489da70e5a5caf06487e56fed01d8cfa47a7
HARD-REJECTIONS: 3
VERDICT: FAIL

## 0. 输入与判据

- 切片：`/home/xzhao/github/minix-rs/tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-5fc84ca3.md`
- SHA256：`11905f6ddb1b06940e9d410e553f489da70e5a5caf06487e56fed01d8cfa47a7`（与指定值一致）
- C 真值：`minix3/minix/kernel/arch/i386/`、`minix3/minix/kernel/arch/earm/`、`minix3/sys/arch/i386/stand/lib/`、`minix3/sys/arch/i386/include/multiboot.h`、`minix3/minix/include/minix/param.h`。
- 方法：只读切片与 C 源；逐条把章节的概念断言和示例与 C 的实际交接路径对账。示例算术用 `python3 -I` 独立复算。Rust 侧只在检查本章“本篇”通则在实现侧是否成立时引用，并明确标注；它不是 C 真值的替代。
- HARD 判据：断言与实际交接（C 源，或本章所属文档自己的 Rust 交接）相反，或按字面无法被任何真实交接满足。SOFT 判据：作为设计要求可以成立，但相对 C 过强、缺少范围限定或需要补一句“Rust 新增”。
- 本报告是本次任务唯一写入的文件；未修改任何代码或文档。

## 1. 三类数据 — PASS（有两处范围注）

锚点：第 20 行（三类总述）、第 22–26 行（表）、第 28 行（三类关系）、第 104 行（小结）。

- C 侧确有这三类。内存图在 `pre_init.c:177-182` 读入 `cbi->memmap`；镜像位置由 `_kern_phys_base`/`_kern_size` 的链接符号给出（`pre_init.c:100-103`）；交接记录是 `kinfo_t` 里的 `mbi`（`param.h:16`）以及内核据此构造的 `memmap`/`module_list`/`param_buf`。
- “内存图与镜像位置是内容，第三类是承载……的交接结构”这一分层在 C 里成立：`kinfo_t` 同时含 `mbi`、`module_list`、`memmap`、`param_buf`（`param.h:14-47`），记录是载体，区间值和镜像跨度是内容。
- 这不是“只有三类内容”的穷举。C 的 `module_list` 是从 `mbi->mi_mods_addr` 单独复制的一份载荷（`pre_init.c:170-171`），不是记录的一个标量字段；Rust 的 `BootHandoffV1` 还分 `memmap`、`reserved_regions`、`boot_modules`、`platform_sources`、`param_buf`、`source_records` 六个分区（`os/libs/minix-boot/src/handoff_v1.rs:308-314`）。第 28 行末尾已写“这三类是本章的归类，不排除后续章节补充”，所以这是教学分层，不是错误断言；但表的第三行把“交接结构”列成与内存图并列的“数据”，容易被读成第三种内容，建议在表中或表后一句点明“第三类是载体，启动模块表与命令行属于其中承载的其余启动参数”。

SOFT-1（表第 24 行“哪些已被固件或引导器占用”）：C 的 `kinfo.memmap` 只保留可用区间。`pre_init` 在 `mm_type != MULTIBOOT_MEMORY_AVAILABLE` 时直接 `continue`（`pre_init.c:181`），`add_memmap` 只写 `mm_base_addr`/`mm_length`/`mm_type`（`pg_utils.c:86-121`）。原始 Multiboot mmap 确实含保留项，但内核带走的记录是空闲表，不含“哪些已被占用”。Rust 用 `reserved_regions` 把保留项留下（`handoff_v1.rs:309-310`）。建议把这句话限定为“原始固件表回答两者；内核记录只保留可用项（C）/两表保留保留项（Rust）”。

SOFT-2（表第 25 行“镜像摆放校验”）：C 只用 `overlaps` 检查内核与启动模块、模块与模块是否相交（`pre_init.c:77-92`、`pre_init.c:201-207`），没有“镜像落在某个可用区间内”的独立校验；`cut_memmap` 对界外区间是空操作（`pg_utils.c:44-62`）。Rust 的 `KernelInfo::validate` 才补了内核跨度覆盖检查（`os/libs/minix-boot/src/kernel_info.rs:556-574`）。建议写成“C 侧只有模块/内核重叠检查；镜像落在可用区间内是 Rust 新增门”。

## 2. I1 定义与物理/虚拟指针风险 — FAIL（HARD-1）

锚点：第 36 行（I1 定义）、第 41 行（I4 复核）、第 47 行（记录里的发送侧地址）、第 51 行（失败对照）、第 96 行（示例“直接拒绝”）、第 107 行（小结）、第 118 行（术语“交接结构”）、第 120 行（术语“按值交付”）。

HARD-1：本章把“记录里出现发送侧维护的地址（虚拟或物理）”直接判为违反 I1（第 47 行），把“记录本身按值交付、不指向发送侧地址空间”写进术语（第 118 行），并在示例里说“记录里放的是引导器内存图的指针，直接拒绝”（第 96 行）。C 的实际 x86 交接恰好相反：

- `struct multiboot_info` 本身含三个发送侧地址字段：`char *mi_cmdline`（`multiboot.h:118`）、`vaddr_t mi_mods_addr`（`:122`）、`vaddr_t mi_mmap_addr`（`:132`）。
- 这三个地址指向引导器自己 `alloc` 出来的缓冲区：`mmap = alloc(...)`、`mbi->mmap_addr = vtophys(mmap)`（`exec.c:694,696`）；`cmdline = alloc(len)`、`mbi->mi_cmdline = vtophys(cmdline)`（`:736,738`）；`mbm = alloc(...)`、`mbi->mi_mods_addr = vtophys(mbm)`（`:745,760`）。
- 内核的 `pre_init` 先 `memcpy((void *) mbi, (void *) ebx, sizeof(*mbi))` 只复制结构体（`pre_init.c:108`），随后仍然解引用发送侧地址：`memcpy(cmdline, (void *) mbi->mi_cmdline, BUF)`（`:129`）、`memcpy(&cbi->module_list, (void *) mbi->mi_mods_addr, ...)`（`:170-171`）、`for (mmap = (multiboot_memory_map_t *) mbi->mmap_addr; ...)`（`:177-182`）。
- 复制完成后，`kinfo.mbi` 里仍留着这些指针（`param.h:16`）；`kmain` 把 `kinfo` 再复制一次（`main.c:128`），VM 又通过 `sys_getkinfo(&kernel_boot_info)` 拿到整份记录（`vm/main.c:442`）。也就是说，记录在交接后仍然“指向发送侧地址空间”，只是接收方不再使用这些指针。

因此，按本章 I1 的字面定义，Minix 的 x86 引导交接在第一步就会被判为非法；它实际能工作，是因为内核在引导器内存被复用之前把三个指针载荷各自复制到了自己的存储。正确的概念不是“记录里不得出现指针”，而是：

> 指针可以作为接收方定位发送侧数据的**临时定位符**；接收方必须在发送侧内存可被复用之前，把指针所指内容复制到接收方拥有的存储；复制完成后不得再解引用该指针。I1 约束的是“复制后的保留依赖”，不是“记录里是否出现地址”。

物理指针和虚拟指针的失败面也不同。第 47 行说“物理指针同样不可跨边界”，但 C 的入口参数本身就是物理地址：`multiboot(marks[MARK_ENTRY], vtophys(mbi), ...)`（`exec.c:787`），内核在开分页前用恒等映射直接解引用。物理指针的风险是“发送侧内存被复用后读到旧内容/无关内容”，通常是静默错误；虚拟指针的风险还多一层“接收方页表里没有这个映射”，才会直接页错误。本章第 51 行把两者并列成“所以必须复制内容，而不是复制指针”，结论方向对，但“物理指针不可跨边界”作为绝对句是过强的，且掩盖了两者不同的故障定位方式。

HARD-1 修法：把第 36、47、51、96、107、118、120 行统一改成“记录可以携带发送侧地址作为定位符；接收方必须在发送侧内存可被复用之前复制出全部所指内容，复制后不得再解引用；物理指针与虚拟指针的失败面分别是静默读到旧内容和页错误”。这样既保留“按值交付”的设计目标，又不把 C 和 Rust 都实际使用的定位符一概判死。

## 3. I2 与来源/所有者/转交者 — FAIL（HARD-2），另有 SOFT

锚点：第 18 行（角色分配）、第 28 行（固件声明、引导器写入）、第 37 行（I2 定义）、第 45 行（三者定义）、第 89 行（示例 I2）、第 90 行（示例 I3）、第 117 行（术语“发送侧/接收方/转交者”）、第 123 行（术语“声明者/所有者”）。

三者定义本身是自洽的：声明者是产生数据并给出依据的一方，转交者只搬运、不改内容，所有者负责一次性发布完整数据；三者可以重合也可以分开，按每个区间或记录分别记（第 45 行）。C 的 x86 路径符合这套定义：固件通过 BIOS `int 15h` E820 声明内存（`biosmemx.S:116` 的 `movl $0xe820, %eax`；`exec.c:684,700` 的 `getmementry`），引导器把表项复制进 Multiboot 记录（`exec.c:699-705,708`），并在 `exec_multiboot` 里一次性写好 `mbi`（`exec.c:724-787`）。

HARD-2：第 18 行把角色分配写成无条件的“引导器是发送侧，也是内存图的转交者，固件是内存图的声明者”，第 28 行写“交接结构由引导器写入”，第 89–90 行的示例也按“三段区间由固件声明、引导器是唯一所有者”设定。这在 C 的 ARM 目标上不成立：

- `earm/pre_init.c:190-216` 的 `setup_mbi` 由内核自己造一份 Multiboot 记录：`memset(mbi, 0, sizeof(*mbi))`、`mbi->flags = MULTIBOOT_INFO_MODS | MULTIBOOT_INFO_MEM_MAP | MULTIBOOT_INFO_CMDLINE`（`:192-194`）、`mbi->mmap_addr = (u32_t)&mb_memmap`（`:209`）。
- 内存表只有一条编译期常量：`#define MB_MMAP_START 0x80000000`、`#define MB_MMAP_SIZE 0x10000000`（`:184-185`），`mb_memmap.mm_base_addr = MB_MMAP_START`、`mb_memmap.mm_length = MB_MMAP_SIZE`、`type = MULTIBOOT_MEMORY_AVAILABLE`（`:213-215`）。
- `get_parameters` 的第一件事就是 `setup_mbi(mbi, bootargs)`（`:232`）；引导器递入的 `bootargs` 只被用作命令行，`setup_mbi` 不从固件表构造内存图，也没有谁写这份记录。内核既是声明者，又是写入者、发送侧和所有者；这里没有“固件声明、引导器转交”的分工。

这不是实现细节，而是角色分配的反例。文档自己的第 2 章第 505 行也写明：“ARM 的 `get_parameters` 第一件事不是读引导器结构体，而是造一个……内存表只有一条硬编码的连续区间。”第 1 章若不限定“x86/DTB/UEFI 腿”，这两句就是假的。

SOFT-3（Rust 侧的派生者角色）：Rust 的 UEFI/DTB 腿不是纯转交者。`SourceOrigin::FirmwarePrefix` 的注释明确写 “Derived by this project from the `/memory` record … so the derivation stays explainable”（`os/libs/minix-boot/src/memmap_source.rs:270-284`）；`SourceKind` 里的 `FirmwarePrefix`/`UefiExcluded` 也是本项目的分类结果（同上 `:240-258`）。引导 shim 既搬运又分类/派生，三役（声明者/转交者/所有者）不够用，至少还要承认“派生者/分类者”。建议在第 45 行后加一句：“派生区间的声明者是派生规则及其输入记录，不是固件原表项；派生者与转交者可以重合，但语义不同。”

HARD-2 修法：把第 18、28、89–90 行的角色分配改成按架构/腿分记的表：x86 E820 是固件声明、引导器转交并写入；ARM 直核是内核 `setup_mbi` 自造一条常量区间（C 侧偏差）；Rust 的 UEFI/DTB 腿是固件声明、shim 分类/派生并发布。不要用一句无条件的话覆盖三条路径。

## 4. I3 — PASS（x86 发送侧），有一处 SOFT

锚点：第 38 行（I3 定义）、第 43 行（I3 的时序判据）、第 90 行（示例 I3）、第 122 行（术语“交接时序”）。

C 的 x86 发送侧符合 I3：`exec_multiboot` 在跳转前一次性写好 `mbi`（`exec.c:724-787`），随后 `multiboot()` 进入内核（`:787`），引导器不再修改。内核侧的 `kinfo` 由 `pre_init` 写、`kmain` 再复制（`main.c:128`），这是接收方自己的副本，不是第二个发送侧所有者；`I3 属于交接时序，不能从记录内容判定`（第 43 行）这个分类判断是合理的。

SOFT-4（“记录只被写入一次”过字面）：第 43 行把可观察判据写成“记录只被写入一次”。Rust 的 `BootHandoffV1` 在 `ExitBootServices` 前写载荷，根切换后原地补 `root_page`/`bump_base`/`bump_next`/`bump_end`（`handoff_v1.rs:280-307`）；C 的 `kinfo` 也在 `pre_init` 与 `kmain` 各写一次（接收方）。发送侧的“一次发布”仍然成立，但“只被写入一次”不成立。建议改成“发布完成后发送侧不再修改；接收方的副本与生产侧的分段填充不算第二次发布”。

## 5. I4 — PASS（作为设计要求），C 侧有多处缺口（SOFT）

锚点：第 39 行（I4 定义）、第 41 行（消费侧复核）、第 80 行（示例四问）、第 91 行（示例四项结论）、第 96 行（示例拒绝）。

I4 的四项定义（长度、布局、版本、来源）作为设计不变量是自洽的；第 41 行对“互不重叠”的限定（只约束交付的可用区间，镜像落在某个区间内是正常的，要确认的是能被该区间裁掉）也排除了常见误读。

C 侧只实现了其中一部分，且没有“先校验后消费”的独立阶段：

- 长度：`add_memmap` 对 `len == 0` 静默返回，未报错（`pg_utils.c:98`）；没有“终点大于起点”的显式检查。
- 布局：`overlaps` 只检查内核/启动模块、模块/模块（`pre_init.c:77-92`），不检查 `memmap` 各段是否互不重叠；`cut_memmap` 对界外区间是空操作（`pg_utils.c:44-62`），不会拒绝“镜像不在任何可用区间内”。
- 版本：Multiboot info 没有版本字段；`pre_init.c:219` 只 `assert(magic == MULTIBOOT_INFO_MAGIC)`，`:124/167/175` 只查 `mi_flags` 的功能位；`btinfo_common` 也只有 `len`/`type`（`minix3/sys/arch/x86/include/bootinfo.h:44-47`）。
- 来源：`add_memmap` 只抄 `mm_base_addr`/`mm_length`/`mm_type`（`pg_utils.c:86-121`），`bi_memmap_entry` 也只有 addr/size/type（`minix3/sys/arch/x86/include/bootinfo.h:106-110`）；C 的 memmap 记录没有声明者/依据。

Rust 侧补上了这些门：`KernelInfo::validate` 检查非空、页对齐、升序、两两不相交（`os/libs/minix-boot/src/kernel_info.rs:437-471`），strict 门检查来源覆盖（`:495-550`）和内核跨度落在 `memmap` 或 `reserved_regions` 内（`:556-574`）；`BOOT_HANDOFF_V1_VERSION` 精确比较（`handoff_v1.rs:263-278`）。所以 I4 本身不是假的，但它是**Rust 新增面**，不是 C 的行为。文档第 2 章第 548 行已经明说“I4 的版本项在 C 侧也没有对应物……镜像落在某个可用区间内这一项也没有独立检查——`cut_memmap` 对界外区间是空操作”。第 1 章应同样加一句“C 侧只由若干断言承载；版本/来源/镜像覆盖是 Rust 新增门”，否则读者会把 I4 当成 C 已实现的契约。

SOFT-5（示例的版本假设）：第 75 行“假设交接结构版本与内核预期一致”、第 91 行“版本与来源……视为通过”。在 C 的 Multiboot 记录里没有版本字段，这个假设只在 Rust 的 `BootHandoffV1` 上成立。作为示例设定可以，但应标明“这是 Rust 侧新增的协议版本，不是 C 的 Multiboot 字段”。

## 6. 镜像位置 — C 侧 PASS；全篇通则不成立（HARD-3）

锚点：第 25 行（表：镜像位置）、第 28 行（由链接布局确定）、第 45 行（“只核对物理区间与来源，不作为交接载荷参与 I1/I3 判定”）、第 89 行（示例 I2）、第 121 行（小结）、第 124 行（术语“链接布局”）。

C 侧成立，且证据充分：`kernel.lds:4-6` 定 `_kern_phys_base = 0x00400000`、`_kern_vir_base = 0xF0400000`、`_kern_offset`；`pre_init.c:100-103` 从 `&_kern_phys_base`/`&_kern_size` 取 `kernbase`/`kernsize`；`pg_utils.c:14-16` 用同一组符号建 `kern_vir_start`/`kern_phys_start`/`kern_kernlen`；`pre_init.c:196-197` 把内核登记成第 M+1 个模块，`:211-213` 用 `cut_memmap` 把内核区间从可用内存图中裁掉。引导器按 ELF 头把镜像放到链接指定的地址（`exec.c:727` 以 `loadaddr=0` 走 ELF，`:787` 跳到入口），内核不需要从 Multiboot 记录里读镜像位置。第 28 行“镜像位置由链接布局重建”在 C 侧是准确的。

HARD-3：第 45 行把“镜像位置由链接布局重建，只核对物理区间与来源，不作为交接载荷参与 I1/I3 判定”写成通则；第 28 行“可重建的数据不必跨边界复制”也没有限定 C。Rust 的实际交接把镜像位置作为 wire 载荷交付：

- `BootHandoffV1` 有 `kern_virt_base`、`kern_phys_base`、`kern_size` 三个字段（`os/libs/minix-boot/src/handoff_v1.rs:300-302`），并有对应的偏移常量（`:330-332`）。
- 生产侧由 shim 解析内核 ELF 的 PT_LOAD 段后写入：`storage.report(kern.kern_virt_base, kern.kern_phys_base, kern.kern_size)`（`os/boot-shim/src/uefi_helpers.rs:1134`、`:1239`）。
- 接收侧 `KernelInfo` 保留这三个字段并校验：`kern_size > 0`（`kernel_info.rs:306-310`）、`kern_phys_base` 与模块跨度（`:405-435`）、内核跨度覆盖（`:556-574`）。
- 文档自己的第 3 章第 681 行写：“Rust 把它们放进交接结构，三条 v1 腿的来源改为 boot-shim 解析内核 ELF 的 PT_LOAD 段”；第 2 章第 279 行则把“C 侧不通过交接结构传它”限定在 C。

因此，第 45 行的“不作为交接载荷参与 I1/I3 判定”对本篇的 Rust 交接是假的：它是交接载荷，参与 I1（它是被复制的值，不是指针）和 I3（由 shim 一次发布）。第 28 行的“不必”单独看是“可以不”，不是“不得”；但第 45 行是明确的“不参与判定”，与 Rust 实现相反。HARD-3 的修法：在第 28/45/121 行加“C 侧”限定，并补一句“Rust 跨镜像腿把同一链接布局派生的三个值作为 wire 字段交付，接收侧按值校验；它们仍是链接布局的派生值，不是从内存图取值”。

## 7. 示例算术 — PASS

锚点：第 75 行（三段区间与镜像）、第 91 行（四问结论）、第 96 行（拒绝例）。

复算结果：

- 长度：`0x9000-0x1000=0x8000`、`0x200000-0x100000=0x100000`、`0x400000-0x300000=0x100000`、`0x1c0000-0x180000=0x40000`，均大于 0。
- 布局：`0x9000 < 0x100000`、`0x200000 < 0x300000`，三段互不重叠。
- 镜像 `[0x180000,0x1c0000)` 落在第二段 `[0x100000,0x200000)` 内，可被裁掉。
- 反例 `[0x500000,0x540000)` 不在任何可用区间内（第三段止于 `0x400000`）。
- 端点均按 4 KiB 对齐，符合第 75 行的简化假设。

算术与区间判断没有错误。示例的 I1/I2/I3 结论依赖“记录里只有物理区间值与版本号、固件声明、引导器唯一所有者”这些设定；这些设定在 x86 的简化模型里可以成立，但不是 C ARM 的实际情况（见 HARD-2），也不是 Rust 的完整 wire 形状（见 HARD-3）。这是示例设定的范围问题，不是算术错误。

## 8. HARD 汇总（3 项）

1. **HARD-1（第 36/47/51/96/118/120 行）**：I1 把“记录里出现发送侧地址”判为非法，并把物理指针绝对地排除；C 的 `multiboot_info` 正含 `mi_cmdline`/`mi_mods_addr`/`mi_mmap_addr`，`pre_init` 先复制结构体、再解引用这些发送侧地址，复制完才不再使用。按字面 I1 会拒绝 Minix 的真实 x86 交接（第 96 行“直接拒绝”）。修法见 §2。
2. **HARD-2（第 18/28/89–90 行）**：把“固件是内存图的声明者、引导器是转交者/写入者/发送侧”写成无条件通则；C ARM 的 `setup_mbi` 由内核用常量 `0x80000000`/`0x10000000` 自造一条可用区间，引导器递入的 `bootargs` 只用作命令行。修法见 §3。
3. **HARD-3（第 28/45/121 行）**：把镜像位置写成“由链接布局重建、不作为交接载荷参与 I1/I3”；Rust 的 `BootHandoffV1` 明确携带 `kern_virt_base`/`kern_phys_base`/`kern_size`，shim 从 ELF 的 PT_LOAD 段算出并写入，接收侧按 wire 值校验。C 侧成立，但章句未限定 C，作为本篇通则为假。修法见 §6。

## 9. SOFT 汇总（不阻断，但建议随 HARD 一起改）

1. **I2/I4 的 C 缺口未标注**：C 的 memmap 无来源记录，Multiboot 无版本字段，`cut_memmap` 不拒绝界外镜像；I2 的来源记录、I4 的版本/来源/镜像覆盖是 Rust 新增面。文档第 2 章第 548 行已说明，第 1 章应加一句或标 `[ARCH: ...]`。见 §5。
2. **三类数据的表把载体列成第三类内容**：`module_list` 在 C 是单独复制的载荷（`pre_init.c:170-171`），Rust 有六个分区；第 28 行的“不排除后续章节补充”保住了它，但表头容易误读。见 §1。
3. **“哪些已被占用”对 C 的 `kinfo.memmap` 不成立**：C 只保留 `MULTIBOOT_MEMORY_AVAILABLE`（`pre_init.c:181`），原始 E820 的保留项被丢弃；Rust 的 `reserved_regions` 才保留。见 §1 SOFT-1。
4. **“镜像摆放校验”在 C 只有模块/内核重叠检查**：`overlaps` 不检查镜像是否落在可用区间；Rust 的 `KernelInfo::validate` 才检查覆盖。见 §1 SOFT-2。
5. **I3“记录只被写入一次”过字面**：Rust 信封在根切换后原地补运行期字段（`handoff_v1.rs:280-307`）；应说“发布后不再修改”。见 §4 SOFT-4。
6. **三角色没有派生者/分类者**：Rust 的 `FirmwarePrefix` 明确是“derived by this project”（`memmap_source.rs:270-284`），shim 不是纯转交者。见 §3 SOFT-3。

## 10. Replay

以下命令均在 `/home/xzhao/github/minix-rs` 执行；输出为实际结果。

```text
$ rg -n "mi_cmdline|mi_mods_addr|mi_mmap_addr" minix3/sys/arch/i386/include/multiboot.h
118:	char *		mi_cmdline;
122:	vaddr_t		mi_mods_addr;
132:	vaddr_t		mi_mmap_addr;
206: * as pointed to by mi_mmap_addr.
221: * to by mi_mods_addr.
249:#define mmap_addr mi_mmap_addr

$ rg -n "mbi->(mi_cmdline|mi_mods_addr|mmap_addr)" minix3/minix/kernel/arch/i386/pre_init.c
129:		memcpy(cmdline, (void *) mbi->mi_cmdline, BUF);
170:	memcpy(&cbi->module_list, (void *) mbi->mi_mods_addr,
177:	        for (mmap = (multiboot_memory_map_t *) mbi->mmap_addr;
178:       	     (unsigned long) mmap < mbi->mmap_addr + mbi->mmap_length;

$ rg -n "MB_MMAP_START|MB_MMAP_SIZE|setup_mbi|mmap_addr" minix3/minix/kernel/arch/earm/pre_init.c
32:static void setup_mbi(multiboot_info_t *mbi, char *bootargs);
184:#define MB_MMAP_START 0x80000000
185:#define MB_MMAP_SIZE  0x10000000 /* 256 MB */
190:void setup_mbi(multiboot_info_t *mbi, char *bootargs)
209:	mbi->mmap_addr =(u32_t)&mb_memmap;
213:	mb_memmap.mm_base_addr = MB_MMAP_START;
214:	mb_memmap.mm_length  = MB_MMAP_SIZE;
232:	setup_mbi(mbi, bootargs);
303:	        for (mmap = (multiboot_memory_map_t *) mbi->mmap_addr;
304:       	     (unsigned long) mmap < mbi->mmap_addr + mbi->mmap_length;

$ rg -n "getmementry|mmap_addr|MULTIBOOT_INFO_HAS_MMAP" minix3/sys/arch/i386/stand/lib/exec.c
684:		if (getmementry(&i, buf))
696:	mbi->mmap_addr = vtophys(mmap);
700:		getmementry(&i, buf);
708:	mbi->mi_flags |= MULTIBOOT_INFO_HAS_MMAP;

$ rg -n "_kern_phys_base|_kern_size|kernbase|kernsize" minix3/minix/kernel/arch/i386/kernel.lds minix3/minix/kernel/arch/i386/pre_init.c minix3/minix/kernel/arch/i386/pg_utils.c
minix3/minix/kernel/arch/i386/pg_utils.c:11:extern char _kern_vir_base, _kern_phys_base, _kern_size;
minix3/minix/kernel/arch/i386/pg_utils.c:15:static phys_bytes kern_phys_start = (phys_bytes) &_kern_phys_base;
minix3/minix/kernel/arch/i386/pg_utils.c:16:static phys_bytes kern_kernlen = (phys_bytes) &_kern_size;
minix3/minix/kernel/arch/i386/pre_init.c:100:	extern char _kern_phys_base, _kern_vir_base, _kern_size,
minix3/minix/kernel/arch/i386/pre_init.c:102:	phys_bytes kernbase = (phys_bytes) &_kern_phys_base,
minix3/minix/kernel/arch/i386/pre_init.c:103:		kernsize = (phys_bytes) &_kern_size;
minix3/minix/kernel/arch/i386/pre_init.c:196:	cbi->module_list[k].mod_start = kernbase;
minix3/minix/kernel/arch/i386/pre_init.c:197:	cbi->module_list[k].mod_end = kernbase + kernsize;
minix3/minix/kernel/arch/i386/kernel.lds:4:_kern_phys_base = 0x00400000;
minix3/minix/kernel/arch/i386/kernel.lds:6:_kern_offset = (_kern_vir_base - _kern_phys_base);
minix3/minix/kernel/arch/i386/kernel.lds:14:	. = _kern_phys_base;
minix3/minix/kernel/arch/i386/kernel.lds:33:		__k_unpaged__kern_size = . - _kern_vir_base;
minix3/minix/kernel/arch/i386/kernel.lds:34:		_kern_size = __k_unpaged__kern_size;

$ rg -n "kern_virt_base|kern_phys_base|kern_size" os/libs/minix-boot/src/handoff_v1.rs | head -10
300:    pub kern_virt_base: WireVirtAddr,
301:    pub kern_phys_base: WirePhysAddr,
302:    pub kern_size: u64,
330:    pub const KERN_VIRT_BASE: usize = offset_of!(BootHandoffV1, kern_virt_base);
331:    pub const KERN_PHYS_BASE: usize = offset_of!(BootHandoffV1, kern_phys_base);
332:    pub const KERN_SIZE: usize = offset_of!(BootHandoffV1, kern_size);

$ rg -n "storage.report\(kern" os/boot-shim/src/uefi_helpers.rs
1134:    let report = storage.report(kern.kern_virt_base, kern.kern_phys_base, kern.kern_size);
1239:    let mut report = storage.report(kern.kern_virt_base, kern.kern_phys_base, kern.kern_size);

$ python3 -I -c "segs=[(0x1000,0x9000),(0x100000,0x200000),(0x300000,0x400000)]; img=(0x180000,0x1c0000); print([b-a for a,b in segs], img[1]-img[0]); print(all(segs[i][1] <= segs[i+1][0] for i in range(len(segs)-1))); print(any(a <= img[0] and img[1] <= b for a,b in segs)); bad=(0x500000,0x540000); print(any(a <= bad[0] and bad[1] <= b for a,b in segs))"
[32768, 1048576, 1048576] 262144
True
True
False
```
