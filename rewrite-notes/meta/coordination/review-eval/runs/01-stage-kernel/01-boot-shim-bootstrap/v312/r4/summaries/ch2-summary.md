DOC: 01-boot-shim-bootstrap.md
CHAPTER: 2
INPUT-SHA256: c4b854082803eee4fdf6446e64138fde246d0cc29b91068cfa12cb6827fcef9d
ANCHORS: 每条锚点的行号均指 ch2-5fc84ca3.md 切片（共 436 行）

## 本章定位

- 问题入口：C 侧没有「交接协议」这个类型，却要在引导器退出前把可用内存图、内核镜像位置与交接结构变成内核能读的记录；坏法是内核按引导器给的地址读到自己地址空间里一段无关内容，不报错，只有错的数据（§2.0，第 7 行）。
- 一句话判断：C 的交接面是结构体整份拷贝、三类载荷各自写进内核记录，再加一条区间检查；后续章节的类型与协议就是把这句话写进类型系统（§2.0，第 13 行）。
- 三类数据各有一个 C 落点：可用内存图 → `kinfo.memmap[]`；镜像位置 → `_kern_phys_base`/`_kern_size` 链接布局（`kinfo.bootstrap_*` 只是其中的 unpaged 段）；交接结构 → `kinfo.mbi`（§2.0，第 17–19 行）。
- 命令行子链只有一条：`boot.cfg` → boot2 → `head.S` → `pre_init` → `get_parameters` → `mb_set_param`；完整调用链（含 `add_memmap`/`cut_memmap`/`overlaps`）见 §2.8；地址空间的建立不在这条链上，属于 02 篇（镜像篇）（§2.0，第 9 行、21）。

## C 交接契约

- 引导器与内核靠三样东西对接：镜像里的识别头、跳转时的寄存器约定、一份由引导器填好的 `multiboot_info`（§2.1，第 27 行）。
- 识别头须落在镜像前 8KB 内，因为引导器扫到它才认这个内核；magic/flags/checksum 满足 `magic + flags + checksum == 0` 的加法恒等式，那不是校验和算法（§2.1，第 29–30 行）。
- flags 只置 `WANT_MEMORY` 与 `MODS_ALIGNED`，没置视频位；五个地址字段同受 `HAS_ADDR` 管而该位未置，装入位置仍由 ELF 头承载的链接布局决定；本仓这条路径跑 MINIX 自带 boot2，按 ELF 头装载、不读识别头，识别头是给 GRUB 一类合规引导器准备的（§2.1，第 31–33 行）。
- 跳转时 `%eax` 放 info 魔术值、`%ebx` 放 `multiboot_info` 地址；两个魔术值只差最高半字节、方向相反：`0x1BADB002` 内核→引导器，`0x2BADB002` 引导器→内核，后者是 `pre_init()` 第一条断言（§2.1，第 35–40 行）。
- `boot.cfg` 一条 `menu=` 行里 `load_mods` 在前、`multiboot` 在后，顺序就是契约本身；两条指令加一个参数的不对称在于只有 `rootdevname=` 的内容内核能直接看见，另两条的产物是一个地址或一段内存（§2.1，第 48 行、56）。
- `rootdevname` 走命令行是因为 Multiboot 结构体里没有对应字段，只能作通用 `key=value` 搭乘；内核自己不解释它（`grep -rn rootdevname minix3/minix/kernel/` 无命中），只搬进 `param_buf`，语义留给 RAMDS 启动脚本与 mib 服务，这是微内核分层的直接体现（§2.1，第 58–60 行）。
- `MULTIBOOT_MAX_MODS` 为 20，`assert(mbi->mi_mods_count < MULTIBOOT_MAX_MODS)` 使它成为硬约束：实际模块数最多 19，到 20 是当场停住不是截断（§2.1，第 62 行）。
- `load_mods` 必须先于 `multiboot`：链表被看见的时刻就是 `multiboot` 执行的时刻；反序时表照样建、标志照样置，真正停住内核的是 `assert(mbi->mi_mods_count > 0)` 而非查 `HAS_MODS` 那条；模块表分配失败则停在前一条查标志的断言（§2.1，第 64–68 行）。
- 停机不是静默挂死，走的是 libsys 的 `__assert13`（打印后 panic），不是 libc 那份（打印后 `abort()`）；契约的实质是「三样东西、一处交接面」——内核不猜引导器的内存，凡是它要用的，都必须在 C 侧有一处按值收下的代码（§2.1，第 70–72 行）。

## `head.S` 入口

- `MINIX` 是入口符号，后面一条 `jmp multiboot_init` 先跳过识别头；`multiboot_init` 只做三件事：设栈、清帧指针与标志、按 C 调用约定把两个寄存器值变成两个参数（§2.2，第 76 行）。
- 设栈取 `load_stack_start` 高端，因为栈向低地址生长；它是文件末尾 `.data` 的 4096 字节静态空间，这是「能进 C」的全部原因（§2.2，第 93 行）。
- 4096 对齐是构建保证而非链接顺序的巧合：`head.o` 固定在 unpaged 对象列表首位，其 `.data` 又是 `.unpaged_data ALIGN(4096)` 的第一个输入节，ARM32 入口用同一个符号（§2.2，第 94 行）。
- `mov $0,%ebp` 终止栈回溯链；`push $0`/`popf` 把 EFLAGS 装成全零、栈深不变，`DF=0` 让随后的 `memcpy` 按地址递增方向走（§2.2，第 95 行）。
- i386 的 C 调用约定第一个参数落在最低地址，所以第二个参数（`%ebx`）先压、第一个参数（`%eax`）后压；`_C_LABEL` 是汇编宏，ELF 上直接展开为 C 符号名；两条 `push` 对调时 `pre_init` 收到的是看起来完全合法的物理地址，断言只打印表达式不打印值，容易往「数据结构坏了」的方向查（§2.2，第 96–102 行）。
- 入口只能用汇编：设栈之前不能 `push`，而任何 C 函数第一条指令就可能用栈；`load_stack` 放 `.data` 而非 `.bss`，省下的是对外部装载器的依赖，代价是镜像多 4KB 零字节（§2.2，第 98 行）。
- 栈对齐不满足 SysV：这段只压 16 字节，`call` 后入口 `%esp ≡ 0 (mod 16)`，ABI 要求 `%esp + 4` 是 16 的倍数（≡12）；这是原作留下的 ABI 缺口，属风险提示而非设计选择（§2.2，第 100 行）。

## `get_parameters`：整份拷贝与三类载荷

- 第一件事是整份拷贝：`memcpy` 把整个 `multiboot_info` 复制进全局 `kinfo`，不长期持有引导器给的指针，拷贝后 `ebx` 指向的那份不再被引用；同名陷阱是 `cbi` 为 `&kinfo` 形参名、`mbi` 为局部指针、`kinfo` 第一个字段也叫 `mbi`，把 `memcpy` 里光秃秃的 `mbi` 当全局变量是常见误读（§2.3，第 108–116 行）。
- 只拷结构体仍在解引用发送侧内存：`mi_cmdline`、`mmap_addr`、`mods_addr` 仍指向引导器内存；三类载荷都落完 I1（按值交付）才成立，否则命令行与模块表随时可能被引导器或后续装载覆盖；三类落点分别是命令行拷进 `param_buf`、模块表按 `mi_mods_count` 拷进 `kinfo.module_list[]`、内存图逐条 `add_memmap` 成内核自己的条目（§2.3，第 120–122 行）。
- 同一段里五个字段分两类来源：`mem_high_phys = 0` 是待累计初值；`user_sp`、`vir_kern_start`、`bootstrap_start`、`bootstrap_len` 全部取自链接期常量 `_kern_vir_base`、`_kern_unpaged_start`、`_kern_unpaged_end`——道理是内核装在哪儿、哪段是分页前用的在链接那一刻就定下，镜像位置不通过交接结构传而由链接常量重建，这不是 I1 的例外，而是可重建的数据不必跨边界复制（§2.3，第 126–128 行）。
- `bootstrap_len` 是两个符号地址相减得到的 unpaged 段：链接在低地址、虚拟地址等于物理地址，建页表与开分页必须由它完成（§2.3，第 131 行）。
- 命令行解析只在 `MULTIBOOT_INFO_HAS_CMDLINE` 置位时进行，是手写逐词扫描状态机而非 `strtok`；缓冲按 `MULTIBOOT_PARAM_BUF_SIZE`（1024）开，不关心的键名也一律按 `key=value` 进 `param_buf`（§2.3，第 133 行）。
- 每个键值对过 `mb_set_param`，随后无条件再写 `arch=` 与 `board=`（编译期板卡身份，i386 固定查 `BOARD_ID_INTEL`）；`arch=` 内核侧只有写点、由 RAMDS 的 `rc` 经 `sysenv arch` 读，`board=` 有读点且外部同名键非首条时可遮蔽内核值（§2.3，第 135 行）。
- `mb_set_param` 同时做三件事：识别仅有的两个专用键 `cttyline`/`cttybaud`（命中时同时设 `do_serial_debug`/`serial_debug_baud`）、维护「键不重复」、维护可追加格式；键唯一的唯一目的是「读参数的人返回第一条匹配」（§2.3，第 137–141 行）。
- 「已存在先删」有真实的 off-by-one：`while (*p++)` 越过本条 NUL 后 `p` 已在下一条首字节，紧接着的独立 `p++` 又多走一步，从第二条记录起匹配从第二个字符开始，同名键再也匹配不上；中段命中（空键，或 `xboard=` 这类含子串的非首条）只按前缀匹配、不要求落在记录起点，会留下伪记录（§2.3，第 143–163 行）。
- 后果与意义可用 `board=` 说清：外部 `board=bar` 非首条时两条都保留、读取返回第一条即外部值遮蔽内核值；外部值是首条时循环删掉再补回内核值，内核值胜出——「键不重复」只在待删键恰好是缓冲区第一条记录时可靠成立（§2.3，第 165–174 行）。
- `param_buf` 是一串以 NUL 分隔的 `key=value` 加一个额外 NUL 收尾；容量检查用 `p + namelen + valuelen + 3 > bufend` 提前拒绝并返回 `-1`，但命令行解析与固定键三处调用点全部忽略返回值，装不下是静默丢弃而非启动失败（§2.3，第 176 行）。
- `rootdevname` 完整落链：`boot.cfg` → multiboot 命令行 → `mbi->mi_cmdline` → `get_parameters` 逐词拆出 → `mb_set_param` 写进 `kinfo.param_buf` → PM 用 `GET_MONPARAMS` 整块取成缓存（`do_getinfo.c`）→ 用户态 `sysenv` 的 `PMGETPARAM` 从缓存回答（§2.3，第 178 行）。

## 内存账：两档来源、追加与切除

- 两档来源：细档（`HAS_MMAP`，bit 6）逐条遍历 E820 表、只把 `MULTIBOOT_MEMORY_AVAILABLE`（值 1）交给 `add_memmap`，保留区与 ACPI 数据区在这一步就被丢掉；粗档（`HAS_MEMORY`，bit 0）把两个 KB 数硬造成 `[0, mem_lower*1024)` 与 `[0x100000, 0x100000 + mem_upper*1024)` 两段；遍历步长是 `mm_size + sizeof(mm_size)`（§2.4.1，第 193–195 行）。
- 粗档藏一个假设：`mem_upper` 的语义是「从 1MB 往上连续可用多少」而 `add_memmap` 收到的是长度；`else` 分支先 `assert(HAS_MEMORY)`，两档都没有时当场停住而不是建一份空账；只给粗档会静默变坏——保留区被记成可用，`pg_alloc_page` 从最高条目尾部向下发放迟早会消耗到那里，症状是写入静默丢失或机器随机挂死，报错位置离真正原因很远（§2.4.1，第 195–198 行）。
- 账是定长数组 `kinfo.memmap[MAXMEMMAP]`（`MAXMEMMAP` 为 40），用定长数组是因为引导期没有可用分配器；`add_memmap`/`cut_memmap` 是仅有的两个操作，写进去的条目类型恒为 `MULTIBOOT_MEMORY_AVAILABLE`（§2.4.2，第 204 行、213）。
- `mmap_size` 是遍历边界而非条目数：切除不回缩，可能高于实际最高占用下标、中间可有零长空洞；消费者必须自己跳过零长项，`pg_alloc_page` 第一件事就是 `if(!mmap->mm_length) continue;`，所以「零长度区间根本不会被写进来」这句话过强（§2.4.2，第 204 行、217-218）。
- `LIMIT` 把账截在 4 GiB 以下（0xFFFFF000 保证低 12 位为零）；先判 `addr` 整条丢弃界外描述符、再判跨界并按需截短长度，这个次序有实际意义；满槽断言是粗检、空洞不豁免它（§2.4.2，第 213–216 行）。
- 找空位靠「第一个 `mm_length == 0` 的格子」，没有单独的已占用标志；`0 < len < 4096` 的退化调用经 `rounddown` 后变成 0 并写成零长度条目、把 `mmap_size` 推高一格；`roundup(addr)/rounddown(len)` 只保证条目自身页对齐、不保证落在原描述符内（§2.4.2，第 217–219 行）。
- `mem_high_phys` 只增不减，是历史最大值而非「当前最高条目的终点」；切除不回缩它，所以它是恒等映射的上界而非当前可用上界，`pg_identity` 依赖它（§2.4.2，第 220 行）。
- `kernel_may_alloc` 分的是「这份账归谁」：`kmain` 开头写 1，`bsp_finish_booting` 在 `switch_to_user()` 前写 0；跨过这条线再改账撞上 `assert(kernel_may_alloc)`，改账当场失败而不是悄悄改写一份已交给 VM 的账；该开关有 unpaged 与 paged 两份同名定义（§2.4.2，第 224 行）。
- 切割方向相反：`start` 向下、`end` 向上取整，宁可多切一页；命中时先把自己清零，再用 `add_memmap` 把左右余量按「最早空槽」补回，长度守恒，一次切除可能把一条记录拆成两段（§2.4.2，第 226 行）。
- 取址有两个消费者、方向相反：`alloc_lowest` 从最低处扫、唯一调用点是 SMP 的 `copy_trampoline`（跳板必须在 1MB 以下，辅助处理器从实模式起步）；`pg_alloc_page` 从下标最高的条目取最后一页，账耗尽时 `panic("can't find free memory")`（§2.4.3，第 232 行、257）。
- `alloc_lowest` 里 `cut_memmap(cbi, lowest, len)` 的第三参数是结束地址而这里传的是长度，是真实的参数语义错位；真实调用序落在 `len ≤ lowest` 一行取决于四前提：`kmain` 先调 `cstart`（含 `arch_init`）、`arch_init` 切掉含 0 的低段使最低基址至少 `0x1000`、`roundup(tramp_size)` 为 4096（跳板约 2212 B）、`alloc_lowest` 无第二调用点（§2.4.3，第 234–249 行）。
- 四前提成立时切除一次都不发生、跳板页仍挂在空闲账上，这是「第三行常态」，是核对过的布局而非代码正确；`copy_trampoline` 只校验 `trampoline_base + tramp_size < (1 << 20)`，查的是地址足够低而非账已改，查不出「分配了但账没改」；常态也不等于不会被踩，后者还需两条不在四前提内的条件（§2.4.3，第 249–255 行）。
- 移交 VM 时有 16 条截断：VM 只读前 `MIN(MAXMEMMAP, NR_MEMS) = 16` 条，下标 16–39 的 24 条被静默忽略、对 VM 不存在；截断在 VM 读内核交接信息时发生，内核侧 40 条账身不受影响（§2.4.3，第 266 行）。

## 模块与内核：`overlaps` 与第 M+1 个模块

- 账建好后要切掉模块与内核自己占用的区间，每条记录切除前先检查它与其余记录是否重叠——`overlaps` 就是源码注释里那道 sanity check，检查与切除按记录交错、没有全局预检（§2.5，第 272 行）。
- 区间语义是半开 `[start, end)`：`OVERLAP` 判对方起点与最后字节 `mod_end - 1`、两个方向各查一次；`mod_end` 是最后一个字节之后的地址，这个语义只能从引导器填它的那行读出来，因为 `multiboot.h` 对它一句注释都没有（§2.5，第 283–284 行）。
- 去掉 `-1` 会误报相切：`[0x100000,0x200000)` 与 `[0x200000,0x300000)` 本不重叠，不带 `-1` 时合法布局直接 panic，而误报只需一个方向成立；反过来把 `overlaps` 整个去掉内存账不会坏，坏的是两份镜像互相覆盖——它守的是模块字节不被踩，不是账不被记错（§2.5，第 293–295 行）。
- 内核自己不带模块描述符，要参与核查只能自报地址范围：`k = mbi->mi_mods_count`（`k` 就是 `kern_mod`）、`assert(k < MULTIBOOT_MAX_MODS)`、`module_list[k] = [kernbase, kernbase + kernsize)`、`mods_with_kernel = k + 1`；写入发生在模块表整份拷贝之后，`k` 正好是第一个空槽（§2.5，第 287–289 行）。
- 「内核把自己算成第 M+1 个模块」的动机：走特例分支则重叠检查与切除要各写两遍，塞进同一数组后一段循环同时覆盖模块与内核；`kernbase`/`kernsize` 不来自引导器，是链接脚本导出的常量（`_kern_phys_base = 0x00400000`、`_kern_vir_base = 0xF0400000`）（§2.5，第 289–291 行）。
- 三处改账动作对象各不相同：切占用（`cut_memmap`，内核与全部模块字节）、还 VM 镜像（`arch_boot_proc`，只有 VM 模块字节，`add_memmap` 加回并把 `mod_start`/`mod_end` 置 0 当「已回收」标记）、还引导段（`kmain` 后段，unpaged 段）；`add_memmap` 第三参数是长度、与 `cut_memmap` 的结束地址不同名不同义，调用点分布在 `pre_init.c`、`main.c`、`protect.c`、`pg_utils.c`，只能逐个核对签名（§2.5.1，第 301–307 行）。
- 12 个引导模块里只有 VM 的字节被加回账（`NR_BOOT_MODULES = INIT_PROC_NR + 1 = 12`，`kmain` 有 `if (NR_BOOT_MODULES != kinfo.mbi.mi_mods_count) panic(...)` 的计数核对），另 11 个只切不还；但 VM 接手后先 `mem_add_total_pages`、`exec_bootproc` 装完再 `free_mem` 放回空闲位图，代价只发生在 VM 接手之前（§2.5.1，第 310–311 行）。

## 三层模块检查

- 三层问的不是同一件事：次序问「模块表建的时候链表里有没有东西」、条数问「内核之外还有几个槽可用」、区间问「两段字节有没有互相覆盖」（§2.6，第 322–334 行）。
- 失败现场与诊断入口不同：次序失败停在 `assert(mi_mods_count > 0)`（`HAS_MODS` 已置且条数为 0 才查次序，未置先查 `module_init`）；条数失败在 `assert(k < MULTIBOOT_MAX_MODS)` 或装载器越界；区间失败在 `panic("overlapping boot modules/kernel")`（§2.6，第 322–326 行）。
- 条数上限 20 是数组容量、实际引导模块数是 12（`NR_BOOT_MODULES`），两者不是一回事；「参数缓冲装不下」不在三层里，因为它静默丢弃、没有失败现场（§2.6，第 328 行、336）。

## ARM32 对照

- 相同：入口标签同名 `MINIX`、之后都跳到 `multiboot_init`；临时栈的放置与写法一致，`load_stack` 在文件末尾 `.data`、取高端符号；「清帧指针→换高半栈→调 `kmain`」的次序也一致（§2.7，第 344–346 行）。
- 不同：x86 用栈传魔术值与 `multiboot_info` 地址，ARM 用寄存器传 `argc`/`argv`、没有 `magic` 也没有 `ebx`；`kinfo` 指针 x86 经 `%eax` 压栈交给 `kmain`、ARM 留在 `r0` 里一路带到 `kmain`（§2.7，第 350–352 行）。
- 真正体现「引导协议不属于内核」在 `pre_init` 内部：ARM 的 `setup_mbi` 先 `memset` 再自置 `MODS | MEM_MAP | CMDLINE` 三位，模块表是编译期常量 `MB_MODS_BASE + i * MB_MODS_ALIGN`，内存表只有一条硬编码连续区间，命令行取寄存器传入的 `bootargs`；因此 `get_parameters`、`overlaps`、`cut_memmap`、`mb_set_param` 整串主体逻辑不需要第二份实现（§2.7，第 354–356 行）。
- ARM 的 `overlaps` 用闭区间判定（上界 `<=`、`OVERLAP` 第二项无 `- 1`，且上界取外层循环变量 `thismod`），正是 x86 侧被论证为错误的那版；它在 ARM 上无害因为模块槽距 8 MiB 且各留一页，但内核项作为第 M+1 个模块追加时没有减页，与 0 号模块的 30 MiB 间隔只是「当前镜像远小于 30 MiB」的构建事实（`[观测]`）（§2.7，第 358–360 行）。
- 与硬件无关的部分是四步：接收引导参数（各架构不同）→ 建立地址映射（同名函数）→ 开启分页/MMU（同名函数）→ 把启动信息交下去（调用约定）；只有第 1 步的入口与参数来源必须按架构另写，因为「参数从哪来」由引导器决定（§2.7，第 364–371 行）。

## 交付形状与 D1–D5

- 交付面落成 `kinfo` 五组记录：`mbi` 副本（拷贝后不再解引用其中指针）、`param_buf`（NUL 分隔，含固定键 `arch`/`board`）、`memmap[]`/`mmap_size`/`mem_high_phys`、`module_list[]`/`mods_with_kernel`/`kern_mod`、`bootstrap_start`/`bootstrap_len` 与 `freepde_start`（最后一项是建表结果而非交接数据）；交付物里没有单独的「可用内存总量」字段，总量要由 `memmap[]` 前 `mmap_size` 条累加（§2.8，第 377–385 行）。
- 五条次序约束 D1–D5，编号是约束名不是执行序；D1/D2/D4 的证据在本章，D3/D5 在 02 篇（镜像篇）的建表节（§2.8，第 387 行）。
- D1 内存清单先于建表：清单在 `get_parameters()` 里建好并切完（`cut_memmap` 循环是该函数末段）；`pg_identity()` 用 `mem_high_phys` 且函数开头 `assert(cbi->mem_high_phys)`，反排时该值还是 `.bss` 的零初值、断言当场失败（§2.8，第 389 行）。
- D2 内核位置先于清单裁剪：清单要排除的区间里包含内核镜像自己，其物理区间来自链接期常量 `_kern_phys_base`/`_kern_size` 而非引导器的数据结构（§2.8，第 390 行）。
- D3 页表先于开启分页、D5 恒等映射先于内核映射：推演在 02 篇（镜像篇）的建表节，本章只保留 `pg_*` 的调用位置与约束名（§2.8，第 391–393 行）。
- D4 结构先于 `kmain`：`pre_init` 的返回值是 `&kinfo`，`head.S` 在 `call kmain` 前把它压栈作为第一个参数；引文里的 `push %eax` 是给 `pre_init` 传参，与这里不是同一条指令（§2.8，第 392 行）。
- 对回第 1 章的 I1–I4：I1 由整份拷贝与三类载荷承载；I2 在 memmap 记录上没有承载者（`add_memmap` 只抄过滤后的区间数值，不记声明者与依据），这正是第 3 章要补的来源记录缺口；I3 分两步（引导器一次填好后不再改，内核整份拷贝后独占副本）；I4 由 `overlaps` 与各条断言承载，版本项与「镜像落在某可用区间内」这一项在 C 侧都没有对应物；断言改不了事实，只改故障出现的位置——把「不合法」从后置的沉默故障提前成现场的立即停止（§2.8，第 397 行）。

VERDICT: READY
