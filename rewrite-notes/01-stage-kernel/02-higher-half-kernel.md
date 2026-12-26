# 02 · 内核镜像：链接布局、装载、运行期映射与进入高半

> 本篇的轴是**镜像这个二进制**：它的符号值从哪来、段体被放到哪里、运行期哪些地址可用、控制流怎样从低地址进入高半。
> 交接载荷（内存账、引导资源、校验与发送侧）归 01 篇；本篇只在衔接处给一句指针。

## 1. 概述

本篇承接 01 篇的交接载荷（内存账、引导资源、校验与发送侧），回到镜像自身的地址身份：同一份内核文件在磁盘上只是一个 ELF，但链接器、装载器、分页单元和入口代码分别看到它的不同侧面。本章先把这四个侧面拆开，让读者带着“它们靠什么保持一致”这个问题进入后续各章；本章只给四时刻模型与 J1–J4（四条不变量定义见 §1.2）。

### 1.0 本章导读

阅读前需要两条基础：

- ELF 程序头给出可加载段清单（§2.2 展开）。
- 分页的最小直觉：虚拟地址经页表才能访问物理页。页目录是页表的上一级表：每一项（页目录项）指向一个页表，或直接指向一个 4MB 大页；页错误是 CPU 访问无映射或权限不符的地址时触发的异常（建表流程见 §2.3）。

本章路线为：§1.1 四时刻 → §1.2 J1–J4 → §1.3 范围 → §1.4 小结（总览）。

### 1.1 镜像的四个时刻

术语约定：恒等映射是虚拟地址等于物理地址的映射；高半是内核链接后的高地址虚拟区间，低半/高半指地址高低两侧；`PT_LOAD` 即“可加载段”；VMA 指虚拟地址、LMA 指装载地址（后文沿用），`p_vaddr`/`p_paddr` 即 VMA/LMA，`p_memsz` 是段的内存大小。

同一份内核镜像要经过四个时刻，才会从“磁盘上的 ELF 文件”变成“高半地址上运行的 `kmain`”（内核 C 入口）：

| 时刻 | 谁决定 | 产物 | 判据（定义见 §1.2） |
|---|---|---|---|
| 链接 | 链接脚本与链接器 | 每个符号的 VMA、每个可加载段的 VMA/LMA | 同一组 `PT_LOAD` 的 `p_vaddr − p_paddr` 相同（`vaddr`/`paddr` 为简写）（J1） |
| 装载 | 外部装载器或树内自引导路径（自行装载镜像的引导器） | 段体字节落在物理内存的 LMA | 首段 LMA = 物理基址；末段 `paddr + p_memsz` 覆盖到镜像尾（J1/J2） |
| 映射 | 建表代码 | 恒等映射（虚拟=物理）、内核高半映射（高地址区间）、设备寄存器或空洞区间（细节见 §2.3） | 进入高半之前，取指、栈、数据均已可访问（J3） |
| 进入 | 换栈与跳转代码 | 栈指针（SP）与程序计数器（PC）成对切换到高半入口 | 成对与不返回（J4） |

展开位置见下：链接→§2.1、装载→§2.2/§2.2A、映射→§2.3/§2.5、进入→§2.4。

这四个时刻不是四个独立话题：前一个时刻的产物是后一个时刻的输入。链接脚本把高半普通段的符号值写成高半 VMA、装载地址写成低半 LMA；低半 unpaged 段（分页开启前执行的低半段，见 §2.2A）的 VMA 与 LMA 同在低半；装载器以 `p_vaddr` 为读入参数经 `LOADADDR(p_vaddr)` 换算为 LMA（x86 上等于 `p_paddr`，见 §2.2），把字节放到 LMA；建表代码用 VMA 与 LMA 的平移量（即 `vaddr − paddr`，定义见 §1.2 的 J1）建立“高半虚拟地址 → 低半物理地址”的映射；最后一段汇编把 SP 切到高半栈、把 PC 跳到 `kmain` 的高半 VMA。任何一处单独正确、另一处错位，症状都出现在后一个时刻。

先看最容易被误读的一对概念：**符号值**与**可访问地址**。符号值在链接期就确定了，不需要页表；可访问性要等页表把它映射到物理内存才成立。分页开启之前，`kmain` 的符号值已经是高半 VMA，但 CPU 还不能从那里取指；分页开启之后，符号值没变，可访问性才成立。本篇文章反复用这条区分来判断“某个地址现在能不能用”。

### 1.2 四条不变量 J1–J4

| ID | 不变量 | 可观测判据 | 破坏后的第一现场 |
|---|---|---|---|
| J1 | 平移一致：同一组可加载段的 `vaddr − paddr` 相等；C 侧分低半组与高半组各自组内一致（分组边界见 §2.1） | 按可加载段分组核对 `vaddr − paddr` | 段体被写到错误的物理地址；符号值与实际字节错位 |
| J2 | 跨距与粒度：镜像跨距（末段 `paddr + memsz` − 首段 `paddr`，推导与对账见 §2.3/§2.5）按大页（如 4MB）向上取整映射；初始栈落在被映射的末段（落点见 §2.5） | 检查镜像跨距与初始栈位置 | 跨距与映射粒度不匹配；栈顶落在映射范围之外 |
| J3 | 映射先于进入：进入高半之前，取指、栈、数据都已映射 | 按恒等映射→内核高半映射→装载页目录（把页目录基址写入 CR3（页目录基址寄存器））→开分页的次序逐项核对（C 源落点见 §2.3） | 开分页后第一条取指或第一次压栈页错误 |
| J4 | 换栈与跳转成对且不返回 | 入口栈指针（SP）与程序计数器（PC）成对切换、不返回（C 源落点见 §2.4 的换栈与跳转） | 返回地址留在旧栈；SP 未切到高半；`ret` 跳到不可预期地址 |

J1、J2 是静态布局的性质，镜像还没运行就能检查；J3 与 J4 是运行期性质，其失败只在真机上显形。本篇 §5.0 开头给出 J1–J4 到测试声明小节的映射；不把“宿主测试通过”当成“真机也通过”。

### 1.3 范围与衔接

本篇覆盖范围是“从镜像文件到高半 `kmain`”这一段。以下内容不在本篇展开：

| 内容 | 归属 |
|---|---|
| 交接载荷（来源记录、内存账、引导资源与发送侧） | [01-boot-shim-bootstrap.md](01-boot-shim-bootstrap.md) |
| `kmain` 之后的保护结构（GDT/TSS/IDT、VBAR、stvec） | [03-kmain-cstart.md](03-kmain-cstart.md) |
| 页表多级结构的完整定义 | [../02-stage-vm/07-pagetable-struct.md](../02-stage-vm/07-pagetable-struct.md) |
| 平台描述符解析、时钟与中断控制器 | [04-platform-discovery.md](04-platform-discovery.md)、[05-clock-interrupt-init.md](05-clock-interrupt-init.md) |
| Direct Map（内核地址空间的物理直映射窗口）的完整机制 | [07-cross-space-init.md](07-cross-space-init.md)（本篇只在接口处给指针，不展开完整机制） |

**衔接**（与 01 篇 §4.9 的边界归属语义一致）：

- 01 管“取到字节、校验、记账、构造载荷、发送”；02 管“把字节解释成镜像、装载语义与布局规则、映射、进入”；装载语义与摆放函数属 02，引导流程中调用它完成物理段拷贝归 01 发送侧。
- C 的 `pre_init` 是衔接函数：取参属 01，建表五步属 02。
- 入口汇编有两次跳转：第一次从低半临时栈进入 `pre_init`（装载与交接归 01；入口约定在本篇 §2.4 作为 C 事实展开），第二次从高半初始栈进入 `kmain`（属 02）。
- 布局检查的权威清单只在本篇 §5.2；各通路的计数以 01 篇 §3.6 为准，本篇不另立计数。
- 栈顶符号分属两篇：临时栈归 01；高半初始栈归 02（C 侧落点见 §2.5）；镜像尾派生的栈顶归 02（Rust 侧决策见 §3.3）。

下一篇 [03-kmain-cstart.md](03-kmain-cstart.md) 从 `kmain` 的第一条指令开始：先校验与收存启动信息，再讲保护结构的建立。


### 1.4 小结

- 同一份镜像经过链接、装载、映射、进入四个时刻，前一时刻的产物是后一时刻的输入。
- J1 管平移一致，J2 管跨距与粒度，J3 管映射先于进入，J4 管换栈与跳转成对。
- 符号值在链接期确定，可访问性在页表建立后才成立。
- Ch2 将逐项给出这些不变量的 C 源码落点。

## 2. C 源码分析

Minix3 的 C 树直接定义这套镜像语义：链接脚本定符号值，装载器按程序头装载段体，汇编入口约定寄存器，建表代码决定何时能从高半取指。本章逐段读这些源码，为 Ch3 把 Rust 侧必须保住的外部行为与可以重新设计的内部实现分开提供 C 事实。

### 2.0 本章导读

本章按链接→装载→映射→进入的四时刻顺序展开 C 源码。§2.1 链接，§2.2 装载、§2.2A 布局与命名，§2.3 建表与运行期映射，§2.4 入口与换栈跳转，§2.5 初始栈落点（属运行期映射），§2.7 ARM32 对照（汇总；§2.2A.3、§2.4、§2.5 与 §2.8 另有 ARM32 说明），小结见 §2.8；编号跳过 §2.6（该号无独立内容）。§1.1 的四时刻语义次序仍为链接→装载→映射→进入；本章先讲建表与开分页（§2.3）再讲入口换栈跳转（§2.4），使“进入前地址已可访问”的前提先落地。

### 2.1 kernel.lds：双地址与 `AT()`

链接脚本的 `SECTIONS` 块从位置计数器（`.`）开始设置地址。x86-32 的做法是：先把位置计数器放到物理基址上，收完一批“分页开启前必须能执行”的段，加上偏移，再开始收普通段（[`i386/kernel.lds`](minix3/minix/kernel/arch/i386/kernel.lds)）：

```ld
/* 节选（先给三个基址常量定义行，再保留位置计数器起点与各段头部，节选到 .text 段头为止），minix3/minix/kernel/arch/i386/kernel.lds。 */
_kern_phys_base = 0x00400000;	/* phys 4MB aligned for convenient remapping */
_kern_vir_base =  0xF0400000;	/* map kernel high for max. user vir space */
_kern_offset = (_kern_vir_base - _kern_phys_base);
	. = _kern_phys_base;
	__k_unpaged__kern_unpaged_start = .;

	.unpaged_text : { unpaged_*.o(.text) }
	...
	__k_unpaged__kern_unpaged_end = .;

	. += _kern_offset;

	. = ALIGN(4096); usermapped_start = .;
	.usermapped_glo : AT(ADDR(.usermapped_glo) - _kern_offset) { *(.usermapped_glo) }
	. = ALIGN(4096); usermapped_nonglo_start = .;
	.usermapped : AT(ADDR(.usermapped) - _kern_offset) { *(.usermapped) }
	. = ALIGN(4096); usermapped_end = .;
	.text             : AT(ADDR(.text) - _kern_offset) { *(.text*) }
```

逐行解码：

- `. = _kern_phys_base;`：位置计数器从 0x00400000 开始。它决定此后每个段的默认虚拟地址。这一段位置计数器落在低地址一侧。
- `.unpaged_text : { unpaged_*.o(.text) }`：这段**没有** `AT()`。不给 `AT()` 的输出段，它的装载地址与虚拟地址相同——两个地址都是位置计数器当前的值，也就是 0x00400000 一段里的某个地址。
- `. += _kern_offset;`：位置计数器加上 0xF0000000。此后创建的段，虚拟地址落在 0xF04xxxxx 一侧。
- `.text : AT(ADDR(.text) - _kern_offset) { *(.text*) }`：这段**有** `AT()`。`ADDR(.text)` 是它的虚拟地址（位置计数器当前值，在高半），表达式把它减去 0xF0000000，得到装载地址。

每个输出段有两个地址，下文按链接器术语沿用 VMA 和 LMA（`p_filesz` 为段文件字节数，`p_memsz` 为段内存字节数，单位为字节）。`AT()` 的参数是一段表达式，它在链接期求值，结果写进 ELF 程序头表的 `p_paddr` 字段。三种写法得到的两套地址分别为：

| 写法 | VMA（符号解析用） | LMA（写进 `p_paddr`） | 本脚本里的例子 / 对照 |
|---|---|---|---|
| 不给 `AT()` | 位置计数器当前值 | 与 VMA 相同 | `.unpaged_text` |
| `AT(ADDR(sec) - _kern_offset)` | 位置计数器当前值 | VMA − 0xF0000000 | `.text`（节选）；`.data`/`.bss`/`.usermapped_glo`/`.usermapped` 同形，详见 `kernel.lds` |
| `AT(_kern_phys_base)` | 位置计数器当前值 | 恒为 0x00400000 | 反例，见本节下两段（LMA 重叠） |

这条默认只适用于脚本显式写出的输出段。链接器自动生成的孤儿段（脚本未显式写出的输入段）不按这张表走：GNU ld 让它们继承相邻段的 LMA 平移，反例（`.lrodata.*`）与判据见 §4.1。

`AT(ADDR(.text) - _kern_offset)` 不是“把装载地址设成物理基址”，而是“把装载地址设成该段虚拟地址减去同一个常量”。

`AT(ADDR(sec) - _kern_offset)` 与 `AT(_kern_phys_base)` 只在某段虚拟地址恰好为 0xF0400000 时相等，而本脚本里没有这样的段：

- 低半 `.unpaged_*` 三段（`.unpaged_text`/`.unpaged_data`/`.unpaged_bss`）长度非零（对象清单与改名机制见 §2.2A 的改名规则），位置计数器加完偏移后已经大于 0xF0400000。
- 接着 `.usermapped_glo` 与 `.usermapped` 两个非空输出段又各占一段、各自对齐到 4KiB，因此 `.usermapped_glo`、`.usermapped` 与 `.text` 三段的虚拟地址都严格大于 0xF0400000，装载地址也都严格大于 0x00400000。

真正成立的是逐段关系（J1 在 C 侧的落点）：每个带 `AT()` 的段，装载地址 = 自己的虚拟地址 − 0xF0000000；五处 `AT()` 减的是同一个常量，于是“虚拟地址 − 装载地址”对**每个带 `AT()` 的段**都相等；低半 `.unpaged_*` 三段不带 `AT()`、平移量为 0——两组各自一致，不是全表一致。这条平移一致是后面一切映射的基础，`kernel.lds` 自己并没有断言它；Rust 侧把这条件写成了可执行检查（§3.1、§5.2）。

改为 `AT(_kern_phys_base)` 会让多个段共用 0x00400000 的装载地址，现行 GNU ld 在链接期报 LMA 重叠并拒绝产出。装载动作由外部装载器按每段的 `p_paddr` 与 `p_filesz` 逐字节写入（树内自引导路径按 `LOADADDR(p_vaddr)`，见 §2.2）；高半普通段（不在 `.unpaged_*` 之列的段）缺少 `AT()` 时 LMA 退化成高半 VMA，外部装载器按 `p_paddr` 向 0xF04xxxxx 一段写段体。

`.usermapped_glo` 与 `.usermapped` 是映射给用户态共享的区间：前者放 IPC 入口函数，后者放内核信息等共享数据（这里的 `kinfo` 是共享数据对象，与 §2.3 `pre_init` 使用的文件级变量 `kinfo_t kinfo`（改名后为 `__k_unpaged_kinfo`，机制见 §2.2A）同名但不同对象）。`.usermapped_glo` 的输入是 [`i386/usermapped_glo_ipc.S`](minix3/minix/kernel/arch/i386/usermapped_glo_ipc.S) 里的 IPC 入口函数；`.usermapped` 的输入是 [`i386/usermapped_data_arch.c`](minix3/minix/kernel/arch/i386/usermapped_data_arch.c) 的三个 `minix_ipcvecs_*` 对象与 [`kernel/usermapped_data.c`](minix3/minix/kernel/usermapped_data.c) 的 8 个共享数据对象（kinfo/machine 等，均带 `__section(".usermapped")`）。

### 2.2 ELF 程序头与段装载

`loadfile_elf32.c` 按 ELF 程序头装载段体。先把程序头字段转成本机字节序，再按筛选、读入目标、对账三步展开。段体筛选与符号改名是两件事；改名名单与库清单的出处见 §2.2A（清单变量名与总数）。

0. 字节序转换：[internalize_phdr](minix3/sys/lib/libsa/loadfile_elf32.c) 按 32/64 位 ELF 宽度把程序头字段从 ELF 字节序转换成本机字节序（函数名 `internalize` 指这一步；`_STANDALONE` 下为空宏），`p_vaddr` 与 `p_paddr` 也在其中。
1. 筛选：[loadfile_elf32](minix3/sys/lib/libsa/loadfile_elf32.c) 只处理 `p_type == PT_LOAD` 且 `p_flags` 至少置 `PF_W`/`PF_X` 之一（`PF_W` 可写、`PF_X` 可执行；`(p_flags & (PF_W|PF_X)) != 0`）的段；`phdr[i]` 是当前程序头项。
2. 读入目标：`READ(fd, p_vaddr, ...)` 以 `p_vaddr` 为参数，宏展开为 `LOADADDR(p_vaddr)` 作为实际读入地址（x86 上等于 `p_paddr`）；`marks` 是装载器记录各区起止地址的数组，首个数据段（`marks[MARK_DATA] == 0` 时）记 `marks[MARK_DATA] = LOADADDR(phdr[i].p_vaddr)`。
3. 对账：
   - x86 的 [LOADADDR](minix3/sys/arch/x86/include/loadfile_machdep.h) 定义为 `((a) & 0x07ffffff) + offset`（`offset` 是装载起点，正常路径为 0）。对高半段 `p_vaddr = 0xF0000000 + p_paddr`：`0xF0000000` 低 28 位为 0，故 `p_vaddr` 与 `p_paddr` 低 28 位相同；又 `p_paddr < 0x08000000`（低 27 位可表示），掩码 `0x07ffffff` 后的值等于 `p_paddr`。对 `.unpaged_*` 段 `p_vaddr = p_paddr`，掩码前后值相同。
   - 例如 `p_vaddr = 0xF0410000` 时 `LOADADDR(p_vaddr) = 0x00410000`，正好是 `p_paddr`；这就是与 §2.1 `AT()` 对账的桥（J1 的装载侧落点）。

失败形态：装载地址与链接 `AT()` 不一致时，段体会落到错误物理位置；分页前取指或运行期数据访问读到的不是镜像字节。

### 2.2A 两段式布局：unpaged 段与高半段

两段式布局把分页开启前就要执行的对象（unpaged 段）与在高半运行的对象（高半段）分到两组输出段：§2.2A.1 给出改名规则与对象落点，§2.2A.2 名单与两套命名机制，§2.2A.3 汇总 ARM32 差异。

#### 2.2A.1 改名规则与对象落点

§2.1 里 `.unpaged_text` 收集 `unpaged_*.o`，`.text` 收的是其余输入文件的 `.text`（`*(.text*)`；`unpaged_*.o` 的 `.text` 已被 `.unpaged_text` 先收走）。同一个函数体落进哪一边，取决于它所在的**对象文件名**。这个名字是构建规则产生的（[`i386/Makefile.inc`](minix3/minix/kernel/arch/i386/Makefile.inc)）：

```make
// 代码引用，minix3/minix/kernel/arch/i386/Makefile.inc（__k_unpaged_ 前缀的说明与其后的 .for unpaged_obj in 块）。
# some object files we give a symbol prefix (or namespace) of __k_unpaged_
# that must live in their own unique namespace.
#
.for unpaged_obj in head.o pre_init.o direct_tty_utils.o \
	pg_utils.o klib.o utility.o arch_reset.o \
	io_inb.o io_outb.o \
	${MINLIB_OBJS_UNPAGED} ${MINC_OBJS_UNPAGED} ${SYS_OBJS_UNPAGED}
```

```make
// 节选（`.for` 循环体的 `.else` 分支；`USE_BITCODE=yes` 分支另有三条命令，先把 LLVM bitcode 转成对象再改名），minix3/minix/kernel/arch/i386/Makefile.inc。
unpaged_${unpaged_obj}: ${unpaged_obj}
	${OBJCOPY} --prefix-symbols=__k_unpaged_ ${.OBJDIR}/${unpaged_obj} $@
```

逐段解码：

- `.for unpaged_obj in A B C …` 是 BSD make 的循环：对名单里每个对象，生成一条改名规则。规则的名字（`unpaged_${unpaged_obj}`）就是**输出文件名**：`head.o` 变成 `unpaged_head.o`。
- 规则体只有一条命令：`objcopy --prefix-symbols=__k_unpaged_`，再写出到目标文件。前缀同时施加于定义与引用：`head.o` 里的 `MINIX`、`pre_init` 变成 `__k_unpaged_MINIX`、`__k_unpaged_pre_init`；`call kmain` 的引用同样变成 `__k_unpaged_kmain`。
- `kmain` 的**定义**在 `main.c` 里由 [`kernel/proto.h`](minix3/minix/kernel/proto.h) 的宏改名：`main.c` 编译时 `UNPAGED` 未定义，宏 `#define kmain __k_unpaged_kmain` 生效，所以 `main.c` 里的定义名是 `__k_unpaged_kmain`。`i386/pre_init.c` 自行定义 `UNPAGED`（源码注释 `for proper kmain() prototype`），使 `proto.h` 中的 `kmain` 保持未加前缀的原型；该文件不调用 `kmain`。`head.S` 的 `call _C_LABEL(kmain)` 经 objcopy 后引用名同为 `__k_unpaged_kmain`（`_C_LABEL` 在 ELF 构建下是恒等宏，见 [`asm.h`](minix3/sys/arch/i386/include/asm.h)），与 `main.c` 的定义名相同。
- 这里只改符号名，不改变 `main.c` 所在输出段：`kmain` 定义仍在高半 `.text`，改名只为匹配 `head.o` 经 objcopy 后的引用名。

#### 2.2A.2 名单与两套命名机制

- 名单里显式列了 9 个对象，并从三个库的未分页清单取数。三个清单定义在 [`i386/Makefile.inc`](minix3/minix/kernel/arch/i386/Makefile.inc) 顶部：`MINLIB_OBJS_UNPAGED`、`SYS_OBJS_UNPAGED`、`MINC_OBJS_UNPAGED`。9 个显式对象加三个库清单合计 27 个对象被改名（逐项名单见该文件）。

名单里的对象（`klib.o`、`io_inb.o`、`assert.o` 等）通常还会以普通对象的形式被链接一次；`unpaged_` 副本只服务分页开启前的调用，普通副本留在高半供运行期使用。并非每个对象都有普通副本：`pre_init.o` 与 `head.o` 只以 `unpaged_*` 副本入链（`pre_init.c` 与 `head.S` 不在 `SRCS` 里）；`pg_utils.o` 等在普通清单里也有对应对象。判断某次调用落到哪一份，看调用点引用的是哪个符号名。名单只决定哪一份进低半，不意味着对象只有一份副本。

`mpx.S` 在这个名单里没有出现。它的对象（`mpx.o`）由另一条规则产出：`mpx.S` 只出现在同一个 `i386/Makefile.inc` 的普通源码清单里（`SRCS+= mpx.S arch_clock.c …` 一行），没有经过 `objcopy`。因此它的输出文件名是 `mpx.o`，链接脚本里 `unpaged_*.o(.text)` 这条通配匹配不到它——通配匹配的是**输入文件名**（`objcopy` 从不改段名，它只给符号加前缀），而 `mpx.o` 的文件名里没有 `unpaged_` 前缀。它落进普通的 `.text`/`.data`/`.bss`，也就是 §2.1 里位置计数器加过偏移之后的段。这一点在 §2.5 会被用到。

把“名字”这件事拆开看，这里有**两套互不相同**的机制，写法相似但作用对象不同：

| 机制 | 作用对象 | 产物 | 谁消费它 |
|---|---|---|---|
| 输出文件名前缀 `unpaged_` | 对象文件本身 | `unpaged_head.o` 等 27 个文件 | 链接脚本的输入文件通配 `unpaged_*.o` |
| 符号前缀 `__k_unpaged_` | 对象里的符号表 | `__k_unpaged_pre_init` 等符号 | `ENTRY(__k_unpaged_MINIX)`（`ENTRY` 指定改名后的入口符号为 `__k_unpaged_MINIX`）、以及被改名对象之间的相互引用 |

下表把几个代表性对象与它们的落点对上（本节与 §2.5 共用）：

| 对象 | 在改名名单里 | 段收在哪 | 执行时地址在哪一侧 |
|---|---|---|---|
| `head.o` | 是 | `.unpaged_text`/`.unpaged_data` | 低半（VMA = LMA） |
| `pre_init.o` | 是 | `.unpaged_text`/`.unpaged_data`/`.unpaged_bss` | 低半 |
| `pg_utils.o` | 是 | 低半副本在 `.unpaged_text`/`.unpaged_data`/`.unpaged_bss`；普通副本在 `.text`/`.data`/`.bss` | 低半副本与高半普通副本（两处都执行） |
| `mpx.o` | **否** | `.text`/`.data`/`.bss` | 高半 |
| `memory.o`、`protect.o` 等 | 否 | `.text`/`.data`/`.bss` | 高半 |
| `usermapped_data_arch.o` 等 | 否 | `.usermapped*` | 高半（同样带 `AT()`） |

这张表里“名单”是判据，段是结果；`mpx.o` 那一行是 §2.5 的入口。

链接脚本还给同样三个常量各写了两份名字：

```ld
/* 代码引用，minix3/minix/kernel/arch/i386/kernel.lds（三个常量的第二份名字）。 */
__k_unpaged__kern_offset = _kern_offset;
__k_unpaged__kern_vir_base = _kern_vir_base;
__k_unpaged__kern_phys_base = _kern_phys_base;
```

两套名字分别供两类引用者：被改名的对象引用的是带前缀的那份（`pre_init.c` 里的 `extern char _kern_vir_base` 经 objcopy 变成 `__k_unpaged__kern_vir_base`），没有改名的对象引用不带前缀的那份（[`i386/protect.c`](minix3/minix/kernel/arch/i386/protect.c) 里 `extern char _kern_vir_base, _kern_phys_base; /* in kernel.lds */`）。两类都取到同一个值。C 代码读这些值的方式是取符号的地址：`static phys_bytes kern_vir_start = (phys_bytes) &_kern_vir_base;`（[`i386/pg_utils.c`](minix3/minix/kernel/arch/i386/pg_utils.c) 顶部的三行静态量），随后 `pg_mapkernel` 用它算出第一个页目录下标。链接脚本定义的是符号的地址而不是变量；`&_kern_vir_base` 取到的数值就是脚本赋的值。

`pg_mapkernel` 的下标 961 与 4MB 向上取整的推导见 §2.3。

#### 2.2A.3 ARM32 差异对照

ARM32 一侧结构相同，对照 `minix3/minix/kernel/arch/earm/kernel.lds`；VMA/LMA 分组原则相同，对齐粒度与基址约束按各架构分别成立（下列三条归纳关键差异）：
- 基址：三个常量的名字与用法相同，取值按架构不同（ARM32 的 `_kern_phys_base = 0x80200000`、`_kern_vir_base = 0xF0400000`、`_kern_offset = 0x70200000`；物理基址不对齐 4MB，ARM 映射粒度为 1MB section（`ARM_SECTION_SIZE`，见 `minix3/minix/include/arch/earm/include/vm.h`），不能直接套用 i386 的判据）。
- 段名：ARM32 侧输出段多收一个 `.startup` 段（`.unpaged_text ALIGN(4096) : { unpaged_*.o(.startup); unpaged_*.o(.text) }`），因为 ARM 的入口标签写在那个段里；`.unpaged_data` 之后、`.unpaged_bss` 之前多一个 `__k_unpaged__kern_unpaged_edata`，`.unpaged_bss` 之后是 `__k_unpaged__kern_unpaged_end`。
- 改名名单：ARM 侧没有 `io_inb.o`/`io_outb.o`，`MINLIB_OBJS_UNPAGED` 只保留 `get_bp.o`（没有 `_cpufeature.o`/`_cpuid.o`），另多 11 个 `compiler_rt`/`aeabi` 除法辅助对象（名单见 [`earm/Makefile.inc`](minix3/minix/kernel/arch/earm/Makefile.inc) 的 `MINC_OBJS_UNPAGED` 追加行），并并入 `${BSP_OBJS_UNPAGED}` 的 `omap_serial.o`、`omap_rtc.o`、`omap_reset.o`。

### 2.3 建表五步与页表/控制位定义

`CR0`/`CR4` 是 x86 控制寄存器，`CR3` 是页目录基址寄存器；`TLB` 是地址翻译缓存；`W^X` 指可写与可执行不共存。`pre_init()` 的函数体共八条语句：一条断言、一次收集、五步建表与开启、一条返回（顺序如下）。本节先给出 `pre_init` 语句序列，再解码三个页表相关函数（`pg_identity`、`pg_mapkernel`、`vm_enable_paging`）。

```c
/* 代码引用，minix3/minix/kernel/arch/i386/pre_init.c:pre_init。 */
kinfo_t *pre_init(u32_t magic, u32_t ebx)
{
	assert(magic == MULTIBOOT_INFO_MAGIC);

	/* Get our own copy boot params pointed to by ebx.
	 * Here we find out whether we should do serial output.
	 */
	get_parameters(ebx, &kinfo);

	/* Make and load a pagetable that will map the kernel
	 * to where it should be; but first a 1:1 mapping so
	 * this code stays where it should be.
	 */
	pg_clear();
	pg_identity(&kinfo);
	kinfo.freepde_start = pg_mapkernel();
	pg_load();
	vm_enable_paging();

	/* Done, return boot info so it can be passed to kmain(). */
	return &kinfo;
}
```

这段注释直接支持 §1.2 的 J3 次序表述：`but first a 1:1 mapping so this code stays where it should be`。五步各自的职能：

| 步 | 函数 | 改的是什么 | 输入 |
|---|---|---|---|
| 1 | [`pg_clear`](minix3/minix/kernel/arch/i386/pg_utils.c) | 静态页目录数组 `pagedir[1024]` 清零 | 无 |
| 2 | [`pg_identity`](minix3/minix/kernel/arch/i386/pg_utils.c) | 把整个 4 GiB 按 4MB 大页恒等映射（VA = PA，全表置 PRESENT） | `kinfo.mem_high_phys` |
| 3 | [`pg_mapkernel`](minix3/minix/kernel/arch/i386/pg_utils.c) | 把内核镜像映射到它的高虚拟基址，返回第一个未被内核镜像映射占用的页目录下标 | 链接期常量 + `pagedir[]` |
| 4 | [`pg_load`](minix3/minix/kernel/arch/i386/pg_utils.c) | 把页目录物理地址写进 `CR3` | 页目录地址 |
| 5 | [`vm_enable_paging`](minix3/minix/kernel/arch/i386/pg_utils.c) | 置 `CR0.PG`、`CR0.WP` 与 `CR4.PSE`、`CR4.PGE`（`PGE` 按 CPU 能力置） | `CR0`/`CR4` 当前值 |

步骤 2 与步骤 3 写同一张数组，这是它们必须有序的机制来源。

```c
/* 代码引用，minix3/minix/kernel/arch/i386/pg_utils.c:pg_identity。 */
void pg_identity(kinfo_t *cbi)
{
	uint32_t i;
	phys_bytes phys;

	/* We map memory that does not correspond to physical memory
	 * as non-cacheable. Make sure we know what it is.
	 */
	assert(cbi->mem_high_phys);

        /* Set up an identity mapping page directory */
        for(i = 0; i < I386_VM_DIR_ENTRIES; i++) {
		u32_t flags = I386_VM_PRESENT | I386_VM_BIGPAGE
			| I386_VM_USER
			| I386_VM_WRITE;
                phys = i * I386_BIG_PAGE_SIZE;
		if((cbi->mem_high_phys & I386_VM_ADDR_MASK_4MB)
			<= (phys & I386_VM_ADDR_MASK_4MB)) {
			flags |= I386_VM_PWT | I386_VM_PCD;
		}
                pagedir[i] =  phys | flags;
        }
}
```

逐条解码：

- 函数开头的 `assert(cbi->mem_high_phys)` 只能证明“至少一次 `add_memmap` 已产生非零上界”，不能证明“内存图条目已收集并切除完毕”。它挡住的是“把这一步排到 `add_memmap` 之前”这种更粗的错序——那时该值还是 `.bss` 的零初值。
- 完整的“内存图收集与切除先于建表”由 `get_parameters` 内的调用序保证（[get_parameters](minix3/minix/kernel/arch/i386/pre_init.c) 的收集与切除次序见 01 篇；本节 `pre_init` 节选只显示它在五步之前）。收集指内存图条目收集完毕，切除指把已分配区间从可用区扣除；两者都不由这条断言保证。
- `I386_VM_DIR_ENTRIES = 1024`、`I386_BIG_PAGE_SIZE = I386_PAGE_SIZE * I386_VM_PT_ENTRIES = 4096 * 1024`（4MB，定义在 [`include/vm.h`](minix3/minix/include/arch/i386/include/vm.h)）。两个数一乘正好是 4 GiB——对 32 位来说就是**整个地址空间**。所以这个循环不是在算“该映射哪些”，而是**一次把 1024 项全部填完**：在 4MB 大页下这是最省事的做法，代价固定（只要一个页目录，不需要任何页表页）。

  不要把“省事”当成“必须”。真正必需的覆盖只有两块——当前正在执行的地址与内核要去的地址，它们由 §1.2 的 J3 与 J2 讲过；全铺是达成它的廉价手段，不是它本身的要求。
- C 行为：每个条目都置 `I386_VM_PRESENT | I386_VM_BIGPAGE | I386_VM_USER | I386_VM_WRITE`——存在、是大页（该条目直接指向 4MB 物理块而不是二级页表）、用户可访问、可写。`I386_VM_USER` 在 Ring 0（x86 最高特权级，即内核运行级）下不参与内核自己的数据访问判定；前提是 `CR4.SMAP = 0` 且 `CR4.SMEP = 0`（SMAP 禁止内核访问用户页数据；SMEP 禁止内核从用户页取指，而 `pg_identity` 把当前低半取指段也标成 USER，开分页后仍从该恒等页取指）。
- 条件比较的是“内存上界截到 4MB 边界”与“本条目起始地址”：`(mem_high_phys & I386_VM_ADDR_MASK_4MB) <= (phys & I386_VM_ADDR_MASK_4MB)`。注意 `I386_VM_ADDR_MASK_4MB` 的值是 `0xFFC00000`，它是**清掉低 22 位、向下取整到 4MB**（不是向上），且右边的 `phys` 本来就是 4MB 的整数倍、那半边掩码是空操作；真正起作用的是把内存上界抹到边界上。成立时额外加 `I386_VM_PWT | I386_VM_PCD`。源码注释给了理由：“We map memory that does not correspond to physical memory as non-cacheable.”
- 向下取整在边界上是**保守（多标一段）**而不是漏标：设内存上界是 `0x2001000`（32MB 加一页），抹到边界得 `0x2000000`，于是 8 号条目（起点正好 `0x2000000`）满足 `<=` 而被标成非缓存——**尽管它开头那一页是真内存**。反方向取整就会漏：那一段里真正不存在的地址会被当成普通可缓存内存，才是真危险。所以这个方向的取舍是“宁可把一段真内存当设备慢一点访问（结果仍正确），也不把设备或空洞当内存去缓存”。
- C 行为：`PWT`/`PCD`（写穿透/禁缓存）用于地址后面不是 DRAM、而是设备寄存器或空洞的区间；设备读写的语义依赖“每次访问都真的到达设备”，若走缓存则读可能命中旧值、写可能停留在写缓冲区。`pg_identity` 对内存上界抹到 4MB 边界之后的条目（含边界条目）置这两位；上界之下的空洞与保留区不在该条件内。
- 这个函数把 4 GiB 全部置为 PRESENT。所以“有没有映射”在这里不构成区分；缓存属性两位只在（4MB 对齐后的）内存上界及以上这一段置位（一律按非缓存处理），上界之下的空洞与真实内存没有位级区分。

```c
/* 代码引用，minix3/minix/kernel/arch/i386/pg_utils.c:pg_mapkernel。 */
int pg_mapkernel(void)
{
	int pde;
	u32_t mapped = 0, kern_phys = kern_phys_start;

        assert(!(kern_vir_start % I386_BIG_PAGE_SIZE));
        assert(!(kern_phys % I386_BIG_PAGE_SIZE));
        pde = kern_vir_start / I386_BIG_PAGE_SIZE; /* start pde */
	while(mapped < kern_kernlen) {
	        pagedir[pde] = kern_phys | I386_VM_PRESENT | 
			I386_VM_BIGPAGE | I386_VM_WRITE;
		mapped += I386_BIG_PAGE_SIZE;
		kern_phys += I386_BIG_PAGE_SIZE;
		pde++;
	}
	return pde;	/* free pde */
}
```

逐条解码：

- `kern_vir_start`/`kern_phys_start`/`kern_kernlen` 是文件顶部的静态量，初值来自链接脚本导出的 `_kern_vir_base`/`_kern_phys_base`/`_kern_size`：`_kern_vir_base = 0xF0400000`、`_kern_phys_base = 0x00400000`。`minix3/minix/kernel/arch/i386/kernel.lds` 的 `.bss` 段内写 `__k_unpaged__kern_size = . - _kern_vir_base`、`_kern_size = __k_unpaged__kern_size`（`_kern_vir_base = _kern_phys_base + _kern_offset`，故 `. - _kern_vir_base = (末段 VMA − _kern_offset) − _kern_phys_base = 末段 LMA − 首段 LMA`，即 J2 的镜像跨距 `末段 paddr + memsz − 首段 paddr`），段末 `_end = .`（源码位置见 [kernel.lds](minix3/minix/kernel/arch/i386/kernel.lds) 的 `.bss` 段：`_kern_size` 与段末 `_end`）。
- `pg_mapkernel` 的循环条件 `mapped < kern_kernlen` 每次步进 4MB，因此镜像跨距按 4MB 大页向上取整映射。`pg_mapkernel(void)` 的签名不带参数，所以内核位置与大小从文件级静态量 `kern_vir_start`/`kern_phys_start`/`kern_kernlen` 读取（`pg_identity` 则收 `kinfo_t *`）。这也说明：**建表所需的布局信息不属于引导器给的数据**。
- 两条断言要求两个基址都按 4MB 对齐。索引从 `kern_vir_start / I386_BIG_PAGE_SIZE` 开始：`_kern_vir_base = 0xF0400000`（`minix3/minix/kernel/arch/i386/kernel.lds`），除以 4MB 得下标 `961`（`0xF0400000 / 0x400000 = 961`）。
- 循环把内核镜像按 4MB 一块地映射进高地址区。条目里**没有** `I386_VM_USER`——内核地址对用户态不可访问，这是与恒等映射故意相反的一处。
- 返回值是循环结束后的 `pde`（存入 `kinfo.freepde_start`），也就是第一个未被内核镜像映射占用的页目录下标（`pg_identity` 已把全部 1024 项填满）。注释写作 `free pde`。C 侧的下游属 VM 页表初始化，本篇不展开。

两个函数都写同一张 `pagedir[]`：`pg_identity` 写 0..1023 全部 1024 个条目（恒等映射），随后 `pg_mapkernel` 从 961 号起把槽值改写为内核物理地址 `0x00400000 | …`（连标志位），把高半基址 `0xF0400000` 映射到内核物理基址 `0x00400000`；若次序相反，恒等项 `0xF0400000 | …` 会留在这些槽里，高半基址 `0xF0400000` 被解释为物理地址 `0xF0400000`（该物理块不含内核）。`pre_init` 的次序因此固定为先 `pg_identity(&kinfo)` 再 `pg_mapkernel()`。

三个被解码的函数里，`vm_enable_paging` 是唯一改 `CR0`/`CR4` 的；`CR3` 已由 `pg_load` 装好：

```c
/* 节选（保留与 CR0/CR4 次序直接相关的行；省略号处为 PAE 能力检查与注释），minix3/minix/kernel/arch/i386/pg_utils.c:vm_enable_paging。 */
void vm_enable_paging(void)
{
        u32_t cr0, cr4;
        int pgeok;

        pgeok = _cpufeature(_CPUF_I386_PGE);

	...
        cr0= read_cr0();
        cr4= read_cr4();

	/* The boot loader should have put us in protected mode. */
	assert(cr0 & I386_CR0_PE);

        /* First clear PG and PGE flag, as PGE must be enabled after PG. */
        write_cr0(cr0 & ~I386_CR0_PG);
        write_cr4(cr4 & ~(I386_CR4_PGE | I386_CR4_PSE));

        cr0= read_cr0();
        cr4= read_cr4();

        /* Our page table contains 4MB entries. */
        cr4 |= I386_CR4_PSE;

        write_cr4(cr4);

        /* First enable paging, then enable global page flag. */
        cr0 |= I386_CR0_PG;
        write_cr0(cr0);
        cr0 |= I386_CR0_WP;
        write_cr0(cr0);

        /* May we enable these features? */
        if(pgeok)
                cr4 |= I386_CR4_PGE;

        write_cr4(cr4);
}
```

逐条解码：

- 入口先读一次 `CR0`/`CR4`（把“当前值”读回来再按位改），断言保护模式位 `PE` 已置（引导器的责任）。
- **先清，再置**，而且清掉的位里有一个要等到最后才回来：先清 `PG`、清 `PGE|PSE`，随后只重设 `PSE`（4MB 大页成立的前提），再开 `PG`，最后才按 CPU 能力置 `PGE`。**这个先后不能倒**：`pg_identity` 与 `pg_mapkernel` 写的每一条表项都带 `I386_VM_BIGPAGE`（bit 7），而 `PSE = 0` 时这一位是保留位——先开 `PG` 就等于让 CPU 拿着一张每一条都带保留位的页目录去取指。
- 注释给的两条理由分别是：“PGE 必须在 PG 之后启用”与“Our page table contains 4MB entries”（PSE 必须为 1，4MB 大页才成立）。
- `WP`（写保护）在开 `PG` 之后单独置一次。它的效果是“内核态也不能写只读页”，是 W^X 的基础。
- `pgeok` 来自 CPU 能力检测（`_cpufeature(_CPUF_I386_PGE)`）。有能力的 CPU 才置 `PGE`：该位为 1 时，带 G 位的页表项在切换 `CR3` 后仍留在 TLB 里。

> 各标志位的位号、含义与一处头文件注释错误见 §2.3.1。


#### 2.3.1 建表位与常量

下表只列本篇论证实际用到的位与常量，值取自 [`include/vm.h`](minix3/minix/include/arch/i386/include/vm.h)。

| 常量 | 值 | 含义 | 本篇哪一步用到 |
|---|---|---|---|
| `I386_VM_PRESENT` | `0x001` | 条目存在 | `pg_identity`、`pg_mapkernel` |
| `I386_VM_WRITE` | `0x002` | 可写 | 同上 |
| `I386_VM_USER` | `0x004` | 用户态可访问 | `pg_identity`（`pg_mapkernel` 不置） |
| `I386_VM_PWT` | `0x008` | 写穿透 | `pg_identity` 对非 DRAM 区间 |
| `I386_VM_PCD` | `0x010` | 禁缓存 | 同上 |
| `I386_VM_BIGPAGE` | `0x080` | 本条目直接指向 4MB 物理块 | `pg_identity`、`pg_mapkernel` |
| `I386_VM_GLOBAL` | `0x100` | 全局页（`CR4.PGE` 置位时切 `CR3` 后仍留在 TLB） | 本篇未在表项中置 G 位；`vm_enable_paging` 只置 `CR4.PGE` 使带 G 位的项生效 |
| `I386_VM_ADDR_MASK_4MB` | `0xFFC00000` | 清低 22 位，向下取整到 4MB 边界 | `pg_identity` 的区间比较 |
| `I386_VM_DIR_ENTRIES` | `1024` | 页目录条目数 | `pg_identity` 的循环上界 |
| `I386_VM_PT_ENTRIES` | `1024` | 页表条目数 | `I386_BIG_PAGE_SIZE` 的乘数 |
| `I386_PAGE_SIZE` | `4096` | 页大小 | 对齐与取整 |
| `I386_BIG_PAGE_SIZE` | `4096 × 1024` = 4MB | 大页大小 | `pg_identity`/`pg_mapkernel` 的步进 |

CR0/CR4 的位（同文件）：

| 常量 | 值 | 位 | 含义 | 谁动它 |
|---|---|---|---|---|
| `I386_CR0_PE` | `0x00000001` | bit 0 | 保护模式 | 引导器置；`vm_enable_paging` 只断言它已置 |
| `I386_CR0_WP` | `0x00010000` | bit 16 | 写保护（内核态也不能写只读页） | `vm_enable_paging` |
| `I386_CR0_PG` | `0x80000000` | bit 31 | 开启分页 | `vm_enable_paging` |
| `I386_CR4_PSE` | `0x00000010` | bit 4 | 大页扩展（4MB 页的前提） | `vm_enable_paging` |
| `I386_CR4_PGE` | `0x00000080` | bit 7 | 全局页（按 CPU 能力置） | `vm_enable_paging` |

`I386_VM_USER` 条目在内核态访问/取指的前提为 `CR4.SMAP = 0` 且 `CR4.SMEP = 0`（SMAP/SMEP 语义见 §2.3 正文）。

`vm.h` 里 `I386_CR0_WP` 那行的注释与 `I386_CR0_PG` 相同（都是 `/* Enable paging */`）；`vm_enable_paging` 在开 `PG` 之后单独置 `WP`。

### 2.4 `head.S`：入口约定、换栈与两种寻址

入口约定（见 `head.S` 的 `multiboot_init`）：先把 `%ebx`（`multiboot_info` 指针，即引导器传入的启动信息结构）压栈、再压 `%eax`（`MULTIBOOT_INFO_MAGIC` = `0x2BADB002`），然后 `call pre_init`；`pre_init` 的 `assert(magic == MULTIBOOT_INFO_MAGIC)` 在魔数不符时断言失败；返回时 `%eax` = `kinfo` 指针（`pre_init` 构造并返回的启动信息结构）。

本节先交代入口控制流（映射与栈落点见 §2.3/§2.5）；`pre_init` 返回之后，`head.S` 的剩余四行完成交接（`i386/head.S` 的 [`multiboot_init`](minix3/minix/kernel/arch/i386/head.S)，注释一并保留）：

```asm
/* 代码引用，minix3/minix/kernel/arch/i386/head.S:multiboot_init（含 pre_init 返回之后的注释段）。 */
	/* Kernel is mapped high now and ready to go, with
	 * the boot info pointer returnd in %eax. Set the
	 * highly mapped stack, initialize it, push the boot
	 * info pointer and jump to the highly mapped kernel.
	 */
	mov	$k_initial_stktop, %esp
	push	$0	/* Terminate stack */
	push	%eax
        call    _C_LABEL(kmain)

	/* not reached */
hang:
	jmp hang
```

逐行解码：

1. `mov $k_initial_stktop, %esp`：把栈指针设到 `k_initial_stktop` 的值。`$符号` 形式的立即数在汇编后就是符号的**值**——链接期填进去的一个 32 位常量。这条指令携带的是绝对值，它与“当前 PC 在哪”无关。
2. `push $0`：往高半新栈里压一个 0，源码注释 `Terminate stack`。这个 0 是栈顶哨兵槽，标记初始栈顶端，与帧指针链无关。函数回溯沿帧指针链（每个函数保存的 `%ebp` 帧指针寄存器）向栈顶走；高半栈的回溯终止条件是 `kmain` 入口的 `%ebp == 0`，由 `head.S` 在调用 `pre_init` 之前的 `mov $0, %ebp` 清零帧指针决定（见 §4.4）。
3. `push %eax`：把 `pre_init` 的返回值（`kinfo` 的地址）压栈。i386 的调用约定从栈上取参数，所以这次压栈就是给即将被调用的 `kmain` 准备第一个参数。
4. `call _C_LABEL(kmain)`：跳转（`_C_LABEL` 是 C 符号名到汇编名的映射宏，ELF 构建下为恒等宏）；跳转之后的 `/* not reached */ hang: jmp hang` 兜底循环表明 `kmain` 不返回（J4 的不返回落点）。`call` 在机器码里是一条相对调用：位移在链接期算好，运行时 CPU 用“当前 PC + 位移”得到目标；位移计算见下。

**`call` 位移计算**（相对调用）：调用点在 `.unpaged_text` 里，目标 `kmain` 在 `.text` 里；`call` 的位移定义为“目标地址 − 下一条指令地址”，即 `S − (P + 5)`（`S` 是目标地址 `kmain` 的 VMA，`P` 是调用点地址；`call` 是 E8 加 4 字节位移，共 5 字节）。

高半的位置计数器在低半三段之后才加 `_kern_offset`（§2.1 的分组偏移）：`kernel.lds` 的 `. += _kern_offset` 排在 `.unpaged_bss` 之后。因此 `kmain` 的虚拟地址是 `0xF0400000 + 低半总长 + usermapped 两段跨度 + kmain 在 .text 内的偏移`（`usermapped 两段跨度` 指 `.usermapped_glo` 与 `.usermapped` 两段）。

调用点地址是 `0x00400000 + 调用点偏移`。两者相减得 `位移 = 0xF0000000 + (低半总长 + usermapped 两段跨度 + kmain 在 .text 内的偏移 − 调用点偏移 − 5)`；括号内是一个小量，所以位移的位模式在 `0xF0000000` 附近。该式忽略 4KiB 对齐填充，不影响结论。

32 位有符号位移的可表示范围是 −2^31..2^31−1；`0xF0000000` 按补码读作 `0xF0000000 − 0x1_0000_0000 = −0x1000_0000`（约 −256 MiB），位模式仍在范围内。CPU 在 32 位模式下把位移加到 EIP（x86 的 32 位指令指针寄存器，即 PC）后按 2^32 取模回绕：负位移加到低地址 `0x0040xxxx` 上会回绕到 `0xF040xxxx`。


于是这两条指令对当前取指地址视图（链接地址还是物理装载地址）的敏感度不同：`mov` 携带绝对值，无论 CPU 在哪个视图中执行，写进 `%esp` 的都是 0xF04xxxxx 一侧的值；`call kmain` 的相对位移要加上运行时的 PC 才成为目标地址，而调用点所在的 `.unpaged_text` 是 VMA = LMA 的段——它在链接时的地址就是装载后的地址，也就是 CPU 此刻真正执行的那个地址。位移加上这个 PC，落到 `kmain` 的链接地址上。`call kmain` 落到高半；`mov` 的立即数落点由 §2.5 判定，两者不依赖同一寻址前提。

这两条指令的成对与不返回就是 §1.2 的 J4 落点。把两个动作拆开看有三处反向推演：只换栈不跳，控制流没有进入高半 `kmain`，后续代码仍按低半视图执行；只跳不换栈，跳到 `kmain` 时 `%esp` 仍指向低半临时栈，函数序言与压栈都写进临时栈，随后会被覆盖；顺序颠倒，先 `call` 再在 `kmain` 内部换栈，参数与返回地址已经压在旧栈上，换栈后返回路径找不到它们。

把两种寻址方式与它们各自的前提列成一张表：

| 指令 | 机器码里携带什么 | 目标/结果由什么决定 | 前提 |
|---|---|---|---|
| `mov $k_initial_stktop, %esp` | 符号值（32 位立即数） | 链接期填值 | 无（与执行地址无关） |
| `call kmain` | 相对位移 | 链接期算位移，运行期加 PC | 调用点的执行地址 = 它的链接地址 |

ARM32 侧 `head.S` 以引导器传入的 `r0`/`r1` 作为 `pre_init` 参数（`int argc, char **argv`）后 `bl pre_init`，返回 `r0` = `kinfo`；随后的换栈跳转见 [`multiboot_init`](minix3/minix/kernel/arch/earm/head.S)：

```asm
/* 代码引用，minix3/minix/kernel/arch/earm/head.S:multiboot_init（pre_init 返回之后的段）。 */
	/* Kernel is mapped high now and ready to go, with
	 * the boot info pointer returned by pre_init in r0.
	 * Set the highly mapped stack and initialize it.
	 *
	 * Afther that call kmain with r0 still pointing to boot info
	 */
	ldr	sp, =k_initial_stktop
	mov	r1, #0
	push	{r1}			/* Terminate stack */
	ldr	r2, =_C_LABEL(kmain)	/* r0 holds kinfo_t ptr */
	bx	r2

	/* not reached */
hang:
	b hang
```

ARM 这里用 `ldr r2, =sym` 加 `bx r2`，不用 `bl kmain`：`bl` 的立即数范围是 ±32MB，而 `kmain` 与调用点相距 `0xF0400000 − 0x80200000 = 0x70200000`（注意这不是 x86-32 的 `0xF0000000`；ARM 的物理基址不同），远超范围。`ldr rX, =sym` 取的是符号的**值**（汇编器把常量放进字面量池，指令从池里读），`bx` 直接跳到这个值上。与 x86 的 `call` 相比，ARM 这条路径携带的是绝对值，不依赖“执行地址等于链接地址”这条前提。

两种架构的两个动作在这里分工相同：先设栈（绝对值），再跳转（x86 靠位移+PC，ARM 靠绝对值）。§1.1 四时刻表“进入”行的前提——栈指针指向的高半地址已经可访问——不是这两条指令建立的；可访问性由 `pre_init` 的五步建表在此之前完成（五步见 §2.3）。

入口汇编先 `mov $k_initial_stktop, %esp` 把栈指针换到高半新栈，再 `push $0`、`push %eax`、`call kmain`；这些压栈与 `call` 压入的返回地址都落在新栈上。`kmain` 是 C 函数，进入后的函数序言与后续 `push`/`pop` 都发生在这个高半栈上，因此换栈只能前置在 `call` 之前的入口汇编里，不能挪进 `kmain` 内部。低半临时栈（01 篇，`head.S` 的 `load_stack_start`）只供 `pre_init` 调用期间使用，返回后不再作为 `kmain` 的栈。

ARM 侧的栈段归属证据见 §2.5，这里不重复。


### 2.5 `k_initial_stktop` 落在哪一段

`head.S` 引用的 `k_initial_stktop` 是初始栈 `k_initial_stack` 的栈顶标签，定义在 `mpx.S` 里（[`i386/mpx.S`](minix3/minix/kernel/arch/i386/mpx.S) 末尾）；同文件另有 `k_boot_stack`（内核启动栈），供 `i386/protect.c` 的 `tss_init` 使用。本节判定前一组（`k_initial_stack`/`k_initial_stktop`）的段归属（下文证据表第 2 行同时给出 `earm/mpx.S` 的 `.data` 对照）：

```asm
/* 节选（保留 .bss 段指示与栈定义，注释有删节；省略号处为同文件此前的代码与 k_boot_stktop 之后的 10 行），minix3/minix/kernel/arch/i386/mpx.S（文件尾部附近的段指示与栈定义）。 */
.bss
k_initial_stack:
.space	K_STACK_SIZE
LABEL(__k_unpaged_k_initial_stktop)

/*
 * the kernel stack
 */
k_boot_stack:
.space	K_STACK_SIZE	/* kernel stack */ /* FIXME use macro here */
LABEL(k_boot_stktop)
...
```

逐段解码：

- `.bss` 伪指令之后是初始栈（仍在 `.bss` 段内）：`k_initial_stack:` 是标签（栈的底），`.space K_STACK_SIZE` 预留一段空间，紧随其后的标签就是栈的顶（栈向低地址增长，标签落在预留区的高端）。`K_STACK_SIZE` 定义在 [`include/arch_proto.h`](minix3/minix/kernel/arch/i386/include/arch_proto.h)（`#define K_STACK_SIZE	I386_PAGE_SIZE`），i386 上是 `I386_PAGE_SIZE`，即 4096 字节（[`include/vm.h`](minix3/minix/include/arch/i386/include/vm.h) 里 `#define I386_PAGE_SIZE 4096`）。
- 后面还有 `k_boot_stack`（同样 4096 字节，注释写作 `kernel stack`）；[`i386/protect.c`](minix3/minix/kernel/arch/i386/protect.c) 里 `tss_init(0, &k_boot_stktop)` 取的是 `k_boot_stack` 的顶。同一个 `mpx.o` 里的这几处栈定义落点相同。
- 定义处的标签写作 `LABEL(__k_unpaged_k_initial_stktop)`：前缀是**手写在汇编里**的。`head.S` 那一边写的是 `k_initial_stktop`——`head.o` 被改名后，这个引用变成 `__k_unpaged_k_initial_stktop`，与定义处的字面量对上。宏的展开路径在 [`include/asm.h`](minix3/sys/arch/i386/include/asm.h) 里：`LABEL(y)` 展开为 `_LABEL(_C_LABEL(y))`；`_C_LABEL(x)` 在 `__ELF__` 下原样返回 `x`（不添下划线），`_LABEL(x)` 展开为 `.globl x; x:`。三跳之后定义处的符号名就是字面量 `__k_unpaged_k_initial_stktop`，与引用侧被 objcopy 改名后的名字同名。

要判的事只有一件：这个符号落在哪个输出段，也就是它的值是低半还是高半。三处证据各排除一种可能：

| 证据 | 位置 | 排除了什么 |
|---|---|---|
| `mpx.o` 不在 `objcopy` 改名名单里 | `minix3/minix/kernel/arch/i386/Makefile.inc` 的 `.for` 块 | 排除被 `unpaged_*.o(.bss)` 通配收走（`mpx.o` 名字无 `unpaged_` 前缀） |
| 栈定义在 `mpx.S` 的 `.bss` 段里（i386）；`earm/mpx.S` 的等价物在 `.data`（段伪指令 `.data`/`.bss` 的切换都发生在 `k_initial_stack` 之前，之后保持在 `.data`） | [`k_initial_stack`](minix3/minix/kernel/arch/i386/mpx.S)（栈底标签所在处） | 排除“定义在 `.text`”——栈定义在 `.bss`；`.bss` 是否被低地址输出段收走，留给第 3 行的 `.unpaged_bss` 收段条件判断 |
| `kernel.lds` 的 `.unpaged_bss` 只收 `unpaged_*.o(.bss COMMON)`，通用 `.bss` 排在 `. += _kern_offset` 之后 | `minix3/minix/kernel/arch/i386/kernel.lds`（三条语句按 `.unpaged_bss` → `. += _kern_offset` → `.bss` 的次序出现） | 落点唯一：`mpx.o` 的 `.bss` 只能进通用 `.bss`，也就是位置计数器加过偏移之后的段 |

i386 侧的结论是落点在高半：`k_initial_stktop` 的值是 0xF04xxxxx 一段的某个地址。`kernel.lds` 的 `.bss` 段在收集 `*(.bss* COMMON)` 之后计算 `__k_unpaged__kern_size = . - _kern_vir_base`（§2.1 的分组平移），`mpx.o` 的 `.bss`（含 `k_initial_stack`）也在这段输入里，因此 `_kern_size` 覆盖到栈及其后的 `_end`。由此 J2 的第二半成立：`k_initial_stack` 在 `.bss` 内、`_end` 之前，`pg_mapkernel` 的镜像跨距映射按 4MB 向上取整并覆盖它，换栈后不触发页错误。

`__k_unpaged_` 前缀字样**不是**判据：这个字样在定义处是手写的，在引用处是 `objcopy` 加的（机制见 §2.2A 的改名规则），两处都不是“它进了 unpaged 段”的证据；把它当线索会得出相反的结论。

`k_initial_stack` 的 VMA 在高半通用 `.bss`（LMA = VMA − `_kern_offset`），`.bss` 位于 `.unpaged_*` 三段 LMA 之后，不在低半引导区间 `bootstrap_start`/`bootstrap_len` 内，不会被交回空闲内存；`bootstrap_start`/`bootstrap_len` 的记录与回收见 01 篇与 08 篇，`pg_mapkernel` 的镜像跨距映射覆盖到 `.bss` 尾段。

### 2.7 ARM32 对照（入口与换栈）

本节对照入口寄存器与换栈/跳转；x86-32 侧细节见 §2.4；`.startup` 段与 `k_initial_stack` 的段归属见 §2.2A/§2.5。两架构语义同一：先设栈、再跳转；实现差异见下表。

| 对照项 | x86-32 | ARM32 |
|---|---|---|
| 入口寄存器 | `%eax`=魔数、`%ebx`=`multiboot_info`（压栈传参） | `r0`/`r1`=`argc`/`argv` |
| 调用 | `call pre_init` | `bl pre_init` |
| 返回 | `%eax`=`kinfo` | `r0`=`kinfo` |
| 换栈 | `mov $k_initial_stktop, %esp` | `ldr sp, =k_initial_stktop` |
| 跳转 | `push $0`、`push %eax`、`call kmain` | `mov r1, #0`、`push {r1}`、`ldr r2, =kmain`、`bx r2` |

表列入口寄存器与换栈指令各异，语义同一，换栈与跳转成对且不返回（J4）；其余差异见 §2.2A（`.startup` 段名）、§2.5（`k_initial_stack` 段归属）与 §2.4（ARM 跳转理由）。


Minix3 C 树只有 i386 与 earm 两条路径；riscv64 只在 Rust 设计章作示意，不在 C 侧展开。

### 2.8 本章小结：C 的“链接、装载、映射、进入”四个时刻

| 四个时刻 | C 里的产物 | 本章结论 |
|---|---|---|
| 链接布局（§2.1） | `kernel.lds` 的三行常量与 `AT()` 表达式 | 带 `AT()` 的普通段：符号值高半、装载地址低半，差是 `_kern_offset`；`unpaged_*` 三段的符号值与装载地址都在低半 |
| 装载 | `Makefile.inc` 的改名规则 + 外部装载器按 `p_paddr` 写段体（树内自引导路径按 `LOADADDR(p_vaddr)` 的低 27 位，见 §2.2） | 段体按 `p_paddr` 落在物理低半；哪些对象进 `.unpaged_*` 低半段由改名名单决定（§2.2A） |
| 运行期映射 | `pg_clear`→`pg_identity`→`pg_mapkernel`→`pg_load`→`vm_enable_paging` 五步（§2.3） | 先恒等后内核高半，最后才开分页：`vm_enable_paging` 必须在建表与 `pg_load` 之后，映射建立前开分页会在取指或压栈时触发页错误；`pg_identity` 必须在 `pg_mapkernel` 之前，高半条目才不会被恒等条目覆盖（§2.3） |
| 成对进入 | x86-32：`head.S` 的四行（设栈、压终止槽、压参数、相对 `call`）；ARM32：`head.S` 的设栈、压终止槽 + `ldr`/`bx` | x86-32 的设栈携带绝对值、跳转携带相对位移；ARM32 两者都是绝对值；i386 侧栈落点按 §2.5 证据落地（J2），J4 见 §2.4 的换栈与跳转段；ARM 对照见 §2.7 |

J1 → §2.1/§2.2（[`_kern_offset`](minix3/minix/kernel/arch/i386/kernel.lds)、[`loadfile_elf32`](minix3/sys/lib/libsa/loadfile_elf32.c)）；J2 → §2.3/§2.5（[`pg_mapkernel`](minix3/minix/kernel/arch/i386/pg_utils.c)、[`k_initial_stktop`](minix3/minix/kernel/arch/i386/mpx.S)）；J3 → §2.3（[`pg_identity`](minix3/minix/kernel/arch/i386/pg_utils.c)）；J4 → §2.4/§2.7（[`multiboot_init`](minix3/minix/kernel/arch/i386/head.S)）（C 源落点索引）。

除 §2.7 表列的入口寄存器、调用、返回与换栈/跳转差异外，“进入”这一时刻另有以下两处架构差异：入口段的段名（ARM 多一个 `.startup`）、`k_initial_stack` 的段归属（i386 在 `.bss`，`earm/mpx.S` 在 `.data`）；另有两处差异不影响结论——物理基址取值与改名名单（§2.2A），它们不改变四个时刻的判据。两边的语义相同：先设栈、再跳转；i386 侧换栈与跳转都指向高半，ARM 侧同样先设高半栈再以 `ldr`/`bx` 的绝对值跳到高半 `kmain`（§2.7）。

以上 C 源事实交给 Ch3 设计对照章。


## 3. Rust 设计决策

重写不是照搬链接布局，而是重新划分链接脚本与运行时代码各自承担的责任：地址怎样写进 ELF、镜像怎样被摆放到装载地址、进入高半之前谁负责建立映射，这些问题在 Rust 侧各有不同的落点。本章说明每项决策保留了什么、替换了什么，以及替换后由谁承担原来的保证。

### 3.0 本章导读

#### 问题入口

Rust 侧不能照搬 C 的单一页目录全铺做法（`pagedir[1024]` 与 4 GiB 恒等映射，§2.3）：镜像仍是同一个 ELF，但建根、开分页、换栈的载体全变了。本章要回答的问题是：在保留 J1–J4 四条不变量的前提下（J1 落 §3.1、J2 落 §3.3/§3.5、J3 落 §3.6、J4 落 §3.7/§3.8），哪些 C 结构必须换、换到什么程度、换掉之后由谁承担原来的保证。

阅读本节前需要以下基础：

- 第 2 章的 C 侧布局与建表五步。
- Rust 的 trait、泛型与 `const` 基本用法；本章不要求读懂所有实现细节。

| 缩写 | 一句含义 | 定义节 |
|---|---|---|
| `wire` / `v1 arena` | 跨镜像交接的内存布局描述与载荷区 | §3.3/§3.8/§4.5 |
| `delta` | riscv64 direct leg 的链接地址与执行地址之差 | §4.4 |
| `kmain_verify` | QEMU 载体的入口 SP/PC/FP 验证函数 | §5.3 |
| `RamAuthority` | 内存图权威来源（DTB 或 UEFI 内存图） | 01 篇 §3.3/本篇 §4.5 |
| `L0–L10` | `check-layout.sh` 的布局断言编号，唯一清单在 §5.2 | §5.2 |
| `LMA` / `VMA` | 装载地址 / 链接地址（`p_paddr` / `p_vaddr`） | §3.1 |
| `DM` | 内核 Direct Map（内核地址空间的物理直映射窗口） | §3.6/§4.5 |
| `BootHandoffV1` | v1 交接信封结构（固定宽度 wire，定义见 01 篇 §4.2） | 01 篇 §4.2/本篇 §4.5 |
| `BootReport` | 发送侧构造的启动信息借用视图 | §4.5 |
| `KernelInfo` | 接收侧收存的唯一启动信息副本 | §3.3/§4.5 |

### 3.1 链接脚本按“谁按装载地址摆放”分三种形态

C 侧的负担：内核镜像有两个地址，而"按装载地址摆放"这件事由内核之外的代码执行——`AT()` 表达式把期望的装载地址写进 ELF 的 `p_paddr` 字段，装载器读它。Rust 侧这个外部角色有两个候选：一个外部装载器（UEFI 路径的 boot-shim 从文件系统读 `kernel.elf`，或 U-Boot 预载后交给 boot-shim），以及**自引导形态的引导器**（RISC-V：U-Boot 的 `bootelf` 或 `-kernel` 直载按 `p_paddr` 摆放镜像——摆放者是引导器；镜像本身是引导体，但不重拷自己的段，§4.5）。谁读 `p_paddr`，谁就需要脚本里有一个低地址的 LMA；没有读者的时候，脚本多写一套地址只会多一处需要维护的不变量。

按“谁按装载地址摆放”只有三种形态：**生产镜像带 `AT()`**（外部装载者按 `p_paddr` 摆放）、**载体单地址脚本**（载体自己按链接地址执行，没有 `p_paddr` 读者）、**载体工具链默认布局**（没有链接脚本，一套地址）。两种 `AT` 表达式写法只是第一种形态内部的语法差异。

`os/kernel-image/*.ld` 三份都有 `AT()`，以 x86_64 为例：

```ld
/* 节选（保留基址常量与四个输出段的头部；省略号处为各段内的节收集语句），os/kernel-image/x86_64.ld（基址常量与 SECTIONS 的四个段头）。 */
KERNEL_HIGH_BASE = 0xFFFF800000000000;
KERNEL_PHYS_BASE = 0x200000;

SECTIONS
{
    . = KERNEL_HIGH_BASE + KERNEL_PHYS_BASE;

    .text ALIGN(4K) : AT(ADDR(.text) - KERNEL_HIGH_BASE)
    ...
    .rodata ALIGN(4K) : AT(ADDR(.rodata) - KERNEL_HIGH_BASE)
    ...
    .data ALIGN(4K) : AT(ADDR(.data) - KERNEL_HIGH_BASE)
    ...
    .bss ALIGN(4K) : AT(ADDR(.bss) - KERNEL_HIGH_BASE)
```

三份脚本的地址写法有两种：x86_64 的位置计数器起点是 `KERNEL_HIGH_BASE + KERNEL_PHYS_BASE`（首段的虚拟地址里直接含有物理基址，`AT` 表达式减去 `KERNEL_HIGH_BASE` 就得到物理地址）；aarch64 与 riscv64 的起点是 `KERNEL_VIRT_BASE`，`AT` 表达式写成 `AT(ADDR(sec) - KERNEL_VIRT_BASE + KERNEL_PHYS_BASE)`（[`aarch64.ld`](os/kernel-image/aarch64.ld)、[`riscv64.ld`](os/kernel-image/riscv64.ld)）。两种写法保证的是同一条不变量：所有段的"虚拟地址 − 装载地址"相等。这条不变量由 `check-layout.sh` 的 L4 断言检查（断言清单见 §5.2；本节只说它与 `AT()` 的因果关系）。

生产布局只由 `os/kernel-image/*.ld` 承载。载体（QEMU 测试内核；其中一部分目录带自己的 `link.ld`，其余沿用工具链默认布局）在带脚本的形态下各自用单地址脚本，以合成的 `BootReport<'_>` 走进同一段引导代码。

第二种形态的实例在载体侧：[`link.ld`](os/qemu-tests/test-kernels/kernel/bootstrap/test-higher-half-riscv64/link.ld) 只有一套地址（`. = 0x80200000`），段没有 `AT()`，收尾一行 `__stack_top = . + 0x10000`。载体被固件放在低地址执行，不需要两套地址。第三种形态（没有链接脚本、沿用工具链默认布局）用于其余测试载体；它与第二种形态的共同点是只有一套地址，区别是脚本是否存在。

三种形态的判据归结为一件事：**有谁按 `p_paddr` 摆放到与符号地址不同的位置，才需要低地址的 LMA；摆放位置与符号地址一致（或没有读者）时，一套地址就够。**

**生产交接形态（v1 handoff）**：UEFI（x86_64/aarch64）与 riscv64 U-Boot 通路走 `prepare_and_enter_kernel_image`/`prepare_boot` → `enter_kernel_image_v1` → 独立镜像 `_start` → `arch_boot_resume_v1`；接收侧先记录活动根、再把六块载荷（memmap/reserved/modules/platform/param/sources）落进 `.bss`、建 DM 后跳 `kmain`，不重建活动根。direct 面（riscv64 自引导、aarch64 direct-core）走 `bootface`/`bootface_a64` → `arch_boot` → `arch_boot_impl`，在物理视图里建根、开分页、建 DM 后跳 `kmain`。测试载体分两类：x86_64/aarch64 走 inline `arch_boot`、留在低地址视图；riscv64 载体直接调 `arch_boot`，其中低装高进的一类（如 `test-higher-half`）按 direct leg 加 `delta`、跳转后 PC 落在高半 VMA（下表第 3 行），VMA=LMA 平铺的载体两基址相等、Step 2 跳过（Step 编号见 §3.6/§4.3）、`delta` 为零，PC 留在同址。两类都不是生产路径；细节见 §3.7/§4.4。

三套分类不是同一件事，后面的表按这张登记表换算：

| 链接脚本形态 | 装载路径 | 进入/执行视图 | 跳转完成时 PC |
|---|---|---|---|
| 生产镜像（带 `AT()`） | v1 send/receive（UEFI x86_64/aarch64、riscv64 U-Boot） | 高半视图 | 高半 VMA |
| 生产镜像（带 `AT()`） | riscv64 自引导（`arch_boot`） | 物理视图 | 高半 VMA（direct leg 加 delta） |
| 载体单地址脚本 | riscv64 低装高进测试载体（如 `test-higher-half`，直接 `arch_boot`） | 物理视图 | 高半 VMA（direct leg 加 delta） |
| 载体单地址脚本 | riscv64 平铺测试载体（VMA=LMA，两基址相等，直接 `arch_boot`） | 物理视图 | 同址（`delta` 为零，Step 2 跳过） |
| 生产镜像（带 `AT()`） | aarch64 direct-core（`bootface_a64` → `arch_boot`） | 低地址进入、物理视图 | 高半 VMA（`ldr` 取绝对值） |
| 载体工具链默认布局 | x86_64/aarch64 测试载体（inline `arch_boot`，UEFI helpers） | 低地址视图 | 低地址 |

“需要 `delta`”只落在 riscv64 的 direct leg（VMA=LMA 平铺载体 `delta` 为零）；v1 receive、aarch64 UEFI 的 v1 跨镜像跳转、x86_64 `call` 都不需要。

取舍表：

| 方案 | 选/否 | 代价 |
|---|---|---|
| 生产镜像：脚本用 `AT()` 给出低地址 LMA，交外部装载器摆放 | 选（`os/kernel-image/*.ld`） | 装载器必须按 `p_paddr` 写（[`fn load_segments_into_phys_memory`](os/boot-shim/src/loader.rs:fn load_segments_into_phys_memory) 就是这么写的）；脚本要维护"段间平移一致"这条不变量，并靠 `check-layout.sh` L4 兜住 |
| 合并三份脚本为一份模板 + `build.rs --defsym` | 否 | 新增生成层，须同步 `check-layout.sh` 的 L0 预期表、链接脚本对齐测试与 riscv64 符号解析；保留三份明文脚本 |
| 载体：脚本只给一套地址，x86_64/aarch64 载体在入口时于低地址执行（riscv64 载体见上表第 3–4 行：低装高进或 VMA=LMA 平铺） | 选（测试载体） | x86_64/aarch64 载体的符号值与运行地址之间没有平移关系，`BootReport<'_>` 的基址必须由载体自己填对；riscv64 低装高进载体按 direct leg 加 `delta`，VMA=LMA 平铺载体 `delta` 为零、PC 同址 |
| 给载体形态的脚本写 `AT()` | 否 | 载体（测试内核）被固件或 `-kernel` 直接放在低地址执行，它自己不用 `p_paddr` 布局；写 `AT()` 只会多一套没有读者的地址。生产镜像（含 riscv64 的自引导形态）则必须有 `AT()`——它的 `p_paddr` 有读者：U-Boot 的 `bootelf` 读 `p_paddr` 摆放段体；`-kernel` 直载由固件/加载器按约定放置；OpenSBI 只负责跳转，不解析 ELF |
| 用常量表达式而不是逐段表达式（`AT(KERNEL_PHYS_BASE)`） | 否 | 段之间在物理上互相覆盖，见 §2.1 的反向推演 |

链接脚本里的量与 `KernelInfo`/`KernelLoadResult` 字段的对应关系：

| `.ld` 里的量 | `KernelInfo` 字段 | 谁读它 | 读者关心的语义 |
|---|---|---|---|
| x86_64：`KERNEL_HIGH_BASE + KERNEL_PHYS_BASE`（首段 VMA） | `kern_virt_base` | 内核建页表（映射的源侧） | 符号值所在的一侧 |
| aarch64/riscv64：`KERNEL_VIRT_BASE` | `kern_virt_base` | 内核建页表（映射的源侧） | 符号值所在的一侧 |
| `KERNEL_PHYS_BASE` | `kern_phys_base` | 内核建页表（映射的目标侧）、装载器写段体 | 字节所在的一侧 |
| 镜像跨距（末段 `paddr + memsz` − 首段 `paddr`；平移一致时等于按 `vaddr` 算的差） | `kern_size` | 映射循环的上界、`kern_stack_top` 的算式 | 要映射多大的范围 |
| `ENTRY(_start)` | `entry_point`（`KernelLoadResult`） | 装载方决定从哪里进入镜像 | 第一条指令的地址 |

x86_64 的 `kern_virt_base` 不是 `KERNEL_HIGH_BASE` 本身：首段 VMA 是 `KERNEL_HIGH_BASE + KERNEL_PHYS_BASE`，`compute_kernel_layout` 取 `min(p_vaddr)` 得到它。aarch64/riscv64 的首段 VMA 就是 `KERNEL_VIRT_BASE`。两种约定不能混用。

四个量里前三个由外部装载器（boot-shim 的两个 helper）从 ELF 的 PT_LOAD 段现算（`loader.rs` 的 [`fn compute_kernel_layout`](os/boot-shim/src/loader.rs:fn compute_kernel_layout)），不是从脚本里读常量；例外是自引导形态——它的三个量是与脚本同源的手写常量：跨距由 L9 读 `bootface_common.rs` 对账，两个基址由宿主测试 `bootface_bases_match_linker_scripts` 与 `.ld` 对账（riscv64 读 `bootface.rs`、aarch64 读 `bootface_a64.rs`，见 §5.2 的 L9 与 §5.4 的 M10）。除这个例外，脚本与读者之间没有代码依赖，只有约定。

**给 [`x86_64.ld`](os/kernel-image/x86_64.ld) 去掉 `AT()` 会怎样**（保留高半基址）：四条 `AT` 都去掉之后，每个 `PT_LOAD` 的 `p_paddr` 退化成虚拟地址，段拷贝会向 `0xFFFF800000200000` 一类物理地址写字节。宿主侧先红的是 `check-layout.sh` 的 L3c（"首段 LMA = 0x200000"），真机侧的表现是内核字节从未被放到可执行位置。

### 3.2 ELF 解析器自建

C 侧的负担：装载器要按 `p_paddr` 摆放、按 `p_memsz - p_filesz` 清零，这些都是 ELF 程序头里的字段；C 侧外部 multiboot 装载器（如 GRUB）读它们，树内自引导路径（boot monitor）走 `LOADADDR(p_vaddr)` 的低 27 位（掩码 `0x07ffffff`，推导见 §2.2 的 `LOADADDR` 展开），内核自己一行解析代码都没有。Rust 侧把 C 内联在引导器里的这段解析搬到独立 boot-shim：boot-shim 与内核镜像分属两个可执行体，装载发生在 shim 内、由 shim 自己按 `p_paddr` 摆放（§3.1 的表把 shim 记为装载方）。因此这些字段由 shim 用本节的共享解析器读，内核侧不解析自己的镜像（用户 ELF 仍用同一份解析器）；与 C 的差别不在“有没有外部装载者”，而在装载者是本仓代码、与内核共用同一份解析器。需要的字段只有几个：`p_paddr`、`p_vaddr`、`p_offset`、`p_filesz`、`p_memsz`、`p_flags`（`p_flags` 在装载内核镜像时用不到，在装载用户 ELF 时要用，见本节末的处置表）。符号表、重定位、section header 都不在适用范围内。

`[ARCH: ELF 段过滤不继承 C 的 PF_W/PF_X 过滤，所有 PT_LOAD 均装载]`：C 的 `loadfile` 跳过 `(p_flags & (PF_W|PF_X)) == 0` 的段；Rust 的 `segment_iter` 对所有 `PT_LOAD` 产出，调用方按 `flags` 自行决定。

解析器放在 `os/libs/minix-elf`，是一个独立 crate，被五个 crate 依赖（复算：`grep -rl 'minix-elf =' os/*/Cargo.toml os/*/*/Cargo.toml` 输出 `os/arch/Cargo.toml`、`os/boot-shim/Cargo.toml`、`os/servers/rs/Cargo.toml`、`os/servers/vfs/Cargo.toml`、`os/servers/vm/Cargo.toml` 五行）。用途按调用点分五类：boot-shim 用它装载**内核镜像**（按 `p_paddr` 逐段摆放），并用 `elf_file_end` 把模块 ELF 修剪到最后一个 `PT_LOAD` 的文件尾后整块拷贝（不重定位、不逐段映射）；`boot.rs` 的 [`fn load_vm_elf`](os/arch/src/arch/boot.rs:fn load_vm_elf) 用它把用户 ELF 逐页映射进进程地址空间；[`trap_api.rs`](os/servers/rs/src/trap_api.rs) 的 exec 路径用它读段与入口点；[`vm_server.rs`](os/servers/vm/src/vm_server.rs) 的 bootstrap 装载用 `entry_point` 与 `segment_iter` 取入口与段表。vfs 的 exec 路径只在常量上借用它（`ET_EXEC`/`PT_LOAD`），表头解析是 [`exec_worker.rs`](os/servers/vfs/src/exec_worker.rs) 自带的 `ElfHead`。同一份"段迭代"语义被多个调用方共用，是它成为共享 crate 而不是某个模块内部实现的理由。

取舍表：

| 方案 | 选/否 | 代价 |
|---|---|---|
| 自建只读解析器，解析器接口零堆分配（返回迭代器）；调用方按需收集段表（boot-shim 收进 `Vec`） | 选 | 自己维护边界检查与错误分类；换来的是"读字节数组"这一种接口 |
| 引入通用 ELF 库 | 否 | 通用库覆盖符号表、section、重定位等本路径不读的部分；两侧环境的分配能力不同（boot-shim 早期只有页粒度的固件分配，内核早期堆未初始化），共用的最小面反而更难对齐 |
| 用 `#[repr(C)]` 结构体加 `transmute` 直接解释字节 | 否 | 输入是文件字节切片，其对齐不可控；逐字段 `from_le_bytes` 与对齐无关，也不需要假设结构体无填充 |

这条取舍只针对**文件字节解析**。进程内的 `KernelInfo`/`MemoryRegion`/`BootModule` 也不再声称 `repr(C)`：它们不跨镜像边界按字节互相解释，没有 C ABI 读者，字段顺序与填充可以交给 Rust 布局决定。

三个结构体各对应 ELF 规范的一层（[`lib.rs`](os/libs/minix-elf/src/lib.rs)）：

```rust
/* 节选（保留字段名；注释有改写——源文件用 `///` 文档注释，此处压缩为行内注释；省略号处为未保留的字段），os/libs/minix-elf/src/lib.rs:struct Elf64Ehdr、struct Elf64Phdr、struct LoadSegment。 */
pub struct Elf64Ehdr {
    pub e_entry: u64,      // 入口点虚拟地址
    pub e_phoff: u64,      // program header 表的文件偏移
    pub e_phentsize: u16,  // 每个 Phdr 的大小
    pub e_phnum: u16,      // Phdr 数量
}
...
struct Elf64Phdr {
    p_type: u32,    // 段类型（PT_LOAD=1 表示可加载段）
    ...
    p_memsz: u64,   // 内存中的字节数（memsz > filesz 时，多出部分为 BSS）
}
...
pub struct LoadSegment {
    pub paddr: u64,    // 目标物理地址
    ...
    pub flags: u32,    // 段权限（PF_R=4, PF_W=2, PF_X=1，用于设置页表项属性）
}
```

字段只保留本仓要读的：`Elf64Ehdr` 不存 `e_type`（`parse_ehdr` 在偏移 16 局部校验 `ET_EXEC`）、不存 `e_machine`（已删除）；它还丢了 `e_ident`、`e_version`、`e_flags`、`e_shoff`、`e_shentsize`、`e_shnum`、`e_shstrndx`、`e_ehsize`（`e_ident` 的前 6 个字节由 `parse_ehdr` 单独检查，不放进结构体）；`Elf64Phdr` 与 `LoadSegment` 也不保留 `p_align`：本仓没有消费者，多存一份只会让读者以为有对齐契约。

这些字段在文件里的字节位置写在解析函数里，`lib.rs` 的 [`fn parse_ehdr`](os/libs/minix-elf/src/lib.rs:fn parse_ehdr) 与 [`fn parse_phdr`](os/libs/minix-elf/src/lib.rs:fn parse_phdr) 逐字段用 `from_le_bytes` 读：

| 字段 | 头部内偏移 | 读它的代码 |
|---|---|---|
| `e_type` | 16 | `parse_ehdr` 局部校验，不入结构体 |
| `e_entry` | 24 | `parse_ehdr` → `SegmentIter::ehdr()` |
| `e_phoff` / `e_phentsize` / `e_phnum` | 32 / 54 / 56 | `SegmentIter::new` 的表范围检查与步进 |
| `p_type` / `p_flags` / `p_offset` / `p_vaddr` / `p_paddr` / `p_filesz` / `p_memsz` | 0 / 4 / 8 / 16 / 24 / 32 / 40 | `parse_phdr` 逐字段读取（`p_align` 在偏移 48，无读者，不读） |

迭代器在 `next()` 里做类型过滤与范围检查：只有非 `PT_LOAD` 类型过滤走 `continue`（正常过滤），其余表项范围与段形失败都以 `Some(Err(..))` 浮出。`SegmentIter::new` 与 `parse_phdr` 的表范围算式用 `checked_mul`/`checked_add` 并以 `PhdrOutOfBounds` 拒绝，`SegmentIter::new` 还做整表边界检查（`lib.rs` 的 [`fn new`](os/libs/minix-elf/src/lib.rs:fn new)）；`fn next` 只做逐项 checked 运算。

```rust
/* 节选（保留 next() 的类型过滤与四类 Err 返回；注释有改写；省略号处为返回值构造；段越界返回按 let-else 等价改写），os/libs/minix-elf/src/lib.rs:fn next。 */
    fn next(&mut self) -> Option<Self::Item> {
        while self.index < self.ehdr.e_phnum {
            let Some(entry_off) = (self.index as usize)
                .checked_mul(self.ehdr.e_phentsize as usize)
            else {
                self.index += 1;
                return Some(Err(ElfError::PhdrOutOfBounds));
            };
            let Some(offset) = (self.ehdr.e_phoff as usize).checked_add(entry_off) else {
                self.index += 1;
                return Some(Err(ElfError::PhdrOutOfBounds));
            };
            self.index += 1;

            // 表项越界/太小是畸形，不是过滤：以 Err 项浮出
            let phdr = match parse_phdr(self.image, offset, self.ehdr.e_phentsize) {
                Ok(p) => p,
                Err(e) => return Some(Err(e)),
            };

            if phdr.p_type != PT_LOAD {
                continue; // 非可加载段是正常过滤
            }

            // 段文件字节必须落在镜像内；越界是畸形，以 Err 项浮出
            let Some(seg_end) = (phdr.p_offset as usize).checked_add(phdr.p_filesz as usize)
            else {
                return Some(Err(ElfError::SegmentOutOfBounds));
            };
            if seg_end > self.image.len() {
                return Some(Err(ElfError::SegmentOutOfBounds));
            }
            if phdr.p_filesz > phdr.p_memsz {
                return Some(Err(ElfError::FileszExceedsMemsz));
            }
            ...
        }
        None
    }
```

迭代器只把**非 `PT_LOAD` 类型**当作正常过滤（`continue`）；其余畸形一律以 `Some(Err(..))` 浮出：表项偏移溢出/越界是 `PhdrOutOfBounds`，`parse_phdr` 失败按具体变体返回，段文件字节越界是 `SegmentOutOfBounds`，`filesz > memsz` 是 `FileszExceedsMemsz`。调用方必须在第一个 `Err` 上短路（否则会继续遍历坏镜像）：`compute_kernel_layout` 以 `seg_result?` 短路并把段表收进 `KernelImage`；`load_segments_into_phys_memory` 只接受 `ValidatedKernelImage`，构造这个类型的 `validate` 已经跑过段形检查。表项偏移与表范围均为 checked 运算（越界以 `PhdrOutOfBounds` 拒绝）。

错误分类是枚举而不是整数（`lib.rs` 的 [`enum ElfError`](os/libs/minix-elf/src/lib.rs:enum ElfError)），共 **12 个变体**，每种失败可单独构造、可穷举 `match`（整数错误码不具有这个性质），按产生层分四组：文件头五道 → `TooShort`、`BadMagic`、`Not64Bit`、`NotLittleEndian`、`NotExecutable`；程序头表两道 → `PhdrOutOfBounds`、`PhdrEntryTooSmall`；迭代器段形两道 → `SegmentOutOfBounds`、`FileszExceedsMemsz`；loader 三道 → `NoLoadSegments`、`InvalidSegment`、`TargetBufferTooSmall { needed_end, buf_len }`。`filesz > memsz` 由迭代器返回 `FileszExceedsMemsz`；`InvalidSegment` 的返回点不止 loader 侧三处：`compute_kernel_layout` 的 `paddr + memsz` 的 `checked_add`、`kern_end_phys - kern_phys_base` 的 `checked_sub`、段间物理重叠三处之外，`segment_spans` 以 checked 运算拒绝 `paddr + memsz` 与源区间溢出，并对 offset/filesz 做 `usize::try_from`，`load_segments_into_buffer` 路径另有边界检查（见 §4.2）；因此不能把 loader 侧的“三道”读成 `InvalidSegment` 的返回点只有三处。源/目标重叠仍走 panic（与段间重叠的 `InvalidSegment` 不对称，是故意选择）。`TargetBufferTooSmall` 由缓冲区装载器的两循环产生（先验后写，不半装载）。`InvalidSegment` 的归一化仍会丢失“哪一段/哪个地址”的现场；解析与装载错误目前共用 `ElfError` 一个枚举。

`LoadSegment` 的字段在两个装载场景下的用法不同，这张表把每个字段的去向列全：

| 字段 | 装载内核镜像：摆放用 [`fn load_segments_into_phys_memory`](os/boot-shim/src/loader.rs:fn load_segments_into_phys_memory)，取基址与跨距用同文件 [`fn compute_kernel_layout`](os/boot-shim/src/loader.rs:fn compute_kernel_layout) | 内核装载用户 ELF（[`fn load_elf_into`](os/arch/src/arch/boot.rs:fn load_elf_into)） |
|---|---|---|
| `paddr` | 拷贝目标；`compute_kernel_layout` 也用它算 `kern_phys_base` 与 `kern_size` | 不使用：物理页由分配器选，PA 与 VA 无固定关系 |
| `vaddr` | 只进 `compute_kernel_layout` 取最小值 | 映射的目标虚拟地址（逐页映射） |
| `offset` 与 `filesz` | 拷贝来源与长度 | 拷贝来源与长度 |
| `memsz` | BSS 清零的上界（`memsz - filesz` 个字节） | 段的页数上界，页内余量也清零 |
| `flags` | 不使用（内核镜像的权限由内核建表时自己定） | 转成页表权限（`elf_flags_to_page_flags`） |
同一份解析结果、五种去向，差异全部来自"这一侧是谁在摆放"。

**把迭代器的步进从 `e_phentsize` 改为结构体大小会怎样**：ELF 规范里 `e_phentsize` 是文件自己声明的表项大小，允许大于结构体的最小尺寸（56 字节）。用 `size_of::<Elf64Phdr>()` 步进，在表项恰好 56 字节的产物上结果相同；一旦某个链接器写出更宽的表项，第 2 项起的读位置全部落在错误偏移上，`p_type` 读到的是上一个表项尾巴的内容，症状是"段数对得上、地址全错"或"某些段被当成非 `PT_LOAD` 跳掉"。依据：`SegmentIter::next` 的 `offset` 计算式是 `e_phoff + index * e_phentsize`，而 `parse_phdr` 的越界检查用的也是 `entsize`。

### 3.3 栈顶从链接符号变成派生值

C 侧的负担：`k_initial_stktop` 是一个链接符号，`head.S` 用一条绝对立即数指令把它的值写进 `%esp`（§2.4）。这个做法把"栈顶是多少"与"链接脚本怎么摆段"绑在一起：换一个布局，符号值跟着变。Rust 侧如果照搬，内核就要在源码里声明一个外部链接符号，而"内核被链接进谁"有三种形态（§3.1）——符号的值在每种形态下由不同的脚本决定，且测试载体根本没有这个符号。

改为按值派生：栈顶派生只需要两个值——`KernelInfo.report.kern_virt_base` 与 `KernelInfo.report.kern_size`（wire 另带 `kern_phys_base` 作为第三个布局标量；它不是栈顶算式的一部分）；栈顶由消费点在需要时现算（`kernel_info.rs` 的 `impl KernelInfo` 的 [`fn kern_stack_top`](<os/libs/minix-boot/src/kernel_info.rs:fn kern_stack_top>)）。若把栈顶作为 wire 字段，每通路都要重复 `kern_virt_base + kern_size`；公式只留在访问器这一份，不再需要发送侧/接收侧锁步：

```rust
/* 节选（保留访问器体），os/libs/minix-boot/src/kernel_info.rs（`impl KernelInfo`）。 */
    pub fn kern_stack_top(&self) -> VirBytes {
        derive_kern_stack_top(self.report.kern_virt_base, self.report.kern_size)
    }
```

访问器只做转发：`kern_stack_top` 委托给 [`fn derive_kern_stack_top`](os/libs/minix-boot/src/kernel_info.rs:fn derive_kern_stack_top)。

式中 `kern_size` 来自 `loader.rs` 的 [`fn compute_kernel_layout`](os/boot-shim/src/loader.rs:fn compute_kernel_layout) 的 `kern_end_phys - kern_phys_base`，`kern_end_phys` 是所有段 `paddr + memsz` 的最大值（取物理侧极值而不是虚拟侧：映射的目标侧就是物理地址——高半映射把 `[kern_virt_base, +kern_size)` 指向 `[kern_phys_base, +kern_size)`；平移一致（§2.1 的逐段关系，L4 是它的可执行检查）时两者数值相等，这里选与映射循环同一口径）。于是栈顶 = 镜像虚拟基址 + 镜像跨距 = 镜像尾的虚拟地址。这个值成立要两个前提：

- 前提一：镜像的最后一个可加载段覆盖到镜像尾（`.bss` 是最后一段，它的 `memsz` 含链接脚本末尾那段对齐填充）。
- 前提二：镜像尾按 16 字节对齐——`lib.rs` 的 [`fn boot_validate_and_prepare`](os/kernel/src/lib.rs:fn boot_validate_and_prepare) 里有一条断言 `kern_stack_top must be 16-byte aligned`，而它由链接脚本的 2MiB 收口顺带满足（§3.5）。

Rust 侧还有第二个栈：链接脚本在 `.bss` 里预留的 64 KiB 引导栈，符号写作 `kernel_boot_stack_bottom` 与 `kernel_boot_stack_top`（三个架构的 `os/kernel-image/*.ld` 同形），入口汇编用它立栈（[`main.rs`](os/kernel-image/src/main.rs) 的 `global_asm!` 里 `lea rsp, [rip + kernel_boot_stack_top]` 等四条序列：x86_64、aarch64、riscv64 direct、riscv64 U-Boot）。两个值不是同一个量：`kernel_boot_stack_top` 是预留区的顶（它与 `__bss_end` 在脚本里相邻赋值，取同一个值），`kern_stack_top` 是收口后的镜像尾，等于前者加上收口填充量（填充为零时两者相等）。分工是"入口汇编用前者、进入 `kmain` 前切到后者"。

取舍表：

| 方案 | 选/否 | 代价 |
|---|---|---|
| 栈顶由接收方从 `kern_virt_base + kern_size` 派生（`KernelInfo::kern_stack_top()`） | 选 | 装载方只需把跨距算对（RISC-V 自引导面把跨距写成了常量，靠 L9 与 ELF 实测对账）；公式只留在访问器一处，三形态通用 |
| 内核自己声明链接符号（照搬 C） | 否 | 符号值随链接形态变化；测试载体没有这个符号，合成 `BootReport<'_>` 的路径无法替换它 |
| 由内核在运行时从自己的段边界符号算 | 否 | 内核早期没有段边界信息（那是装载方读 ELF 才知道的），且这些符号的可见性依赖链接形态 |

换栈这件事与栈的大小无关，与栈**运行期落在哪一侧**有关。C 侧可以直接比：`head.S` 的临时栈 `load_stack` 是 `.space 4096`，`mpx.S` 里给 `kmain` 用的 `k_initial_stack` 也是 `.space K_STACK_SIZE`（4KiB，§2.5）——两次设栈的容量相同，差别只在地址从低一侧换到高一侧。Rust 侧：入口 `_start` 的 64KiB 引导栈的链接符号 `kernel_boot_stack_bottom/top` 在 `.bss`、高半；`kmain` 用的 `kern_stack_top` 不是链接符号，而是消费点按 `kern_virt_base + kern_size` 现算的高半虚拟地址。运行期 `_start` 用 `lea rsp,[rip+...]`（x86_64）/`adrp` 加 `add :lo12:`（aarch64）/`la sp,...`（riscv64）基于当前 PC 取址，在物理视图下取到的是低物理地址，在高半视图下才是高 VMA；换栈的目的，是把 SP 从入口栈（可能仍在物理视图）移到镜像尾的高半栈，而不是笼统的“从低侧换到高侧”。

切换之后栈的容身空间也是可以算的：栈向低地址增长，起点是 `kern_stack_top`（收口后的镜像尾）；从它往下到 `kernel_boot_stack_top` 之间是收口填充（0 到 2MiB 减 1 字节不等），再往下是脚本预留的 64KiB 引导栈区（`kernel_boot_stack_bottom` 到 `kernel_boot_stack_top`）。这两段都在 `.bss` 的 `memsz` 内；装载方按 `[filesz,memsz)` 清零，入口汇编清到 `__bss_end`。收口填充位于 `__bss_end` 之后，自引导面不保证清零；它只作为栈空间使用，不需要预清零。再往下是内核全局数据（`.bss` 的其余内容），不属于栈。若 `kernel_boot_stack_top != __bss_end`（引导栈落 `.bss` 中间），入口汇编立栈会覆盖内核全局数据，并在映射/清零边界造成错位；L7 检查这一等式（实现见 `os/kernel-image/check-layout.sh` 的 L7，§5.2 的 L7 行是摘要）。

**去掉镜像跨距的 2MiB 收口会怎样**（§3.5 的 `. = ALIGN(0x200000)`）：与本节的交接值相关的一面是——填充量变了，`kern_size` 随之改变、`kern_stack_top` 的算式跟着变（栈顶 = 镜像虚拟基址 + 跨距）。收口缺失的完整后果链（粒度选择落空、规划阶段 panic）与宿主复现留在 §3.5；判据在 `loader.rs` 的 [`fn compute_kernel_layout`](os/boot-shim/src/loader.rs:fn compute_kernel_layout)（跨距的定义）与 `bootface_common.rs` 的 [`const KERN_SIZE`](os/kernel-image/src/bootface_common.rs:const KERN_SIZE)（自引导面对同一跨距的常量副本，L9 对账）。

### 3.4 `HUGE_PAGE_SIZE` 与大页能力进扩展 trait

C 的建表两个函数都直接用 4MB 大页：`pg_identity` 给每个页目录项置 `I386_VM_BIGPAGE`，`pg_mapkernel` 也置同一位（§2.3 已贴）。大页在这套架构上不是可选能力，而是"1024 项 × 4MB = 4 GiB"这套单级页目录布局的必要条件（限定语是"只建一张页目录就覆盖 4 GiB"这个布局目标；对自举真正需要覆盖的两段地址，§2.3 已说明全铺只是省事手段、不是必须）：单个页目录项直接指向 4MB 物理块、不需要再挂页表页，一级页目录就能覆盖 4 GiB。

64 位侧情况不同：层数变多，每个架构支持的大页尺寸集合与"怎么表示这是一个大页"都不同。Rust 侧把这部分能力放进一个扩展 trait（`paging_ext.rs` 的 [`trait HugePages`](<os/arch/src/arch/paging_ext.rs:trait HugePages>)）：

```rust
// 代码引用（节选；`supports_huge_page` 的第二段文档注释省略），os/arch/src/arch/paging_ext.rs:trait HugePages。
pub trait HugePages: Paging {
    /// Supported huge page sizes, sorted largest first.
    const HUGE_PAGE_SIZES: &'static [PageSize];

    /// Preferred huge page size for Direct Map.
    const HUGE_PAGE_SIZE: PageSize;

    /// Fallback huge page size when the preferred size is not available.
    const FALLBACK_HUGE_PAGE_SIZE: PageSize;

    fn map_huge(
        &mut self,
        vaddr: VirBytes,
        paddr: PhysBytes,
        size: PageSize,
        flags: PageFlags,
    ) -> Result<(), PageTableError>;

    /// Whether this architecture/CPU supports the given huge page size.
    fn supports_huge_page(size: PageSize) -> bool;

    fn split_huge(&mut self, _vaddr: VirBytes) -> Result<bool, PageTableError> {
        Err(PageTableError::NotSupported)
    }
}
```

`map_huge`/`supports_huge_page` 没有默认实现；`split_huge` 在 trait 内带默认 `Err(NotSupported)`，因此“大页机制只放在 `HugePages`”仍只有一个入口：每个架构必须显式回答自己的页大小能力（x86-64 在 `supports_huge_page` 内查 `CPUID.80000001H:EDX.GBPAGES`，ARM64/RISC-V 按自己的翻译模式回答）。能力事实由 `BootPageSupport` 快照收集，内核镜像的选页由纯规划函数完成，`map_huge` 对这段映射只执行已经验证过的写入。Step 1 的恒等窗口是另一条路：它按文件级常量 `PageSize::MIB_2` 分片，不经 `BootPageSupport` 的策略选择（`map_huge` 内部仍校验 `supports_huge_page`）；当前三架构的 4 KiB 翻译模式都支持 2 MiB 块，所以这条硬编码成立，但尺寸不来自策略快照。

四条理由（1）–（4），逐条对应可检查的事实：

（1）`HugePages: Paging` 是**超集**关系：boot 阶段用 `A: BootArch` 一个 bound 就能取到本架构的页表实现与 Direct Map 窗口常量、安装叶条目的实现（`arch_boot_impl<A: BootArch>` 就是这么写的；大页入口经 `HugePages` 另取）。运行时只用 `P: Paging` 的消费者不必携带大页负担。
（2）标识方式因架构而异，但标识位不进入 trait。x86-64 靠条目的 PS 位（bit 7）区分大页与"指向下一级表"，`map_huge` 在实现内用局部 `huge_flag` 取它；ARM64 与 RISC-V 没有这一位。把标识位提成"三个架构都要提供、其中两个恒为 0"的 trait 常量，等于把架构差异写进共有接口，所以它留在实现里。
（3）大页是**可选能力**而不是基础能力。x86-64 的首选是 1 GiB、回退 2MB；把 `map_huge` 放进 `Paging` 会让所有 `Paging` 实现都必须实现它，包括那些不打算支持大页的实现。
（4）大页能力不塞进 `Paging`：`Paging` 本身已有 19 个成员（`const PAGE_SIZE` 与 18 个方法），职责面并不窄：覆盖页表生命周期与范围操作；这里列出的 `new_from_page`/`from_active_root`/`map`/`unmap`/`query`/`enable` 只是与本节论证直接相关的六项。基础 trait 已经承担页表生命周期与范围操作，不应再把可选的块尺寸策略压进去；`split_huge` 不在 `Paging` 而在 `HugePages`（带默认实现），正是这条边界的正面例证。

被否决的方案：

| 方案 | 否决理由（对应上面哪条） |
|---|---|
| 把 `HugePages` 的常量面（`HUGE_PAGE_SIZES`/`HUGE_PAGE_SIZE`/`FALLBACK_HUGE_PAGE_SIZE`）移入 `Paging` | 违反第 3、4 条：尺寸阶梯是可选能力，放进基础 trait 等于让所有 `Paging` 实现都声明自己支持大页；标识位仍留在实现内（第 2 条）（`map_huge` 方法本身不在这次搬移范围内） |
| 另立一个只服务 boot 的 `PageTableBoot` trait | 与 `Paging::map/query` 重复——同一套硬件操作出现两个 trait，调用方要同时满足两个 bound |
| 不定义 trait，直接把 `map_huge` 写成具体类型的方法 | boot 路径无法用泛型统一三种架构；`arch_boot_impl<A>` 的 `A::Paging` 会退化成三个 `#[cfg]` 分支 |

x86-64 的实现给出这套设计的两个可核对点（`paging.rs` 的 [`fn map_huge`](<os/arch/src/x86_64/paging.rs:fn map_huge>) 的常量与 `fn map_huge`）；标识位不出现在常量里，而是在 `map_huge` 内取局部：

```rust
// 代码引用，os/arch/src/x86_64/paging.rs:fn map_huge 的常量与守卫段。
    const HUGE_PAGE_SIZES: &'static [PageSize] = &[PageSize::GIB_1, PageSize::MIB_2];
    const HUGE_PAGE_SIZE: PageSize = PageSize::GIB_1;
    const FALLBACK_HUGE_PAGE_SIZE: PageSize = PageSize::MIB_2;
...
        let huge_flag = X64PteFlags::PS.bits();
...
        if size_bytes == 1 << 30 {
            if e3 & X64PteFlags::PRESENT.bits() != 0 {
                return Err(PageTableError::AlreadyMapped);
            }
...
        // A 1 GiB leaf blocks the finer install.
        if e3 & X64PteFlags::PRESENT.bits() != 0 && e3 & X64PteFlags::PS.bits() != 0 {
            return Err(PageTableError::AlreadyMapped);
        }
```

- `HUGE_PAGE_SIZES`/`HUGE_PAGE_SIZE`/回退尺寸的阶梯属于内核纯策略层；选页阶梯与错误分支的完整摘录在 §3.5，本节只保留 trait 的尺寸能力声明。
- `AlreadyMapped` 守卫处理的是"目标块已被占用"的两类情形：1 GiB 分支先拒绝任何已存在的 PDPT 条目（页目录指针表，1 GiB 叶所在层；见下文 2 MiB 分支的注释）；2 MiB 分支先拒绝已存在的 1 GiB 叶（"A 1 GiB leaf blocks the finer install."），再拒绝已存在的 2 MiB 叶。这条守卫也回应本节的问题本身：扩展 trait 承担的不只是尺寸查询，还有"不得把已有大页降级、也不得重复安装同一个叶"这条非平凡契约——若把 `map_huge` 收进基础 trait，所有 `Paging` 实现都得背上它，哪怕该架构根本没有 1 GiB 叶。

**去掉 `AlreadyMapped` 守卫会怎样**：直接按 2MB 路径往下走。`e3`（PDPT 条目）原本存的是 `paddr | PRESENT | PS`（因为 1 GiB 大页的 PDPT 条目就是叶条目），代码会把 `e3 & ADDR_MASK` 当成下级 PD 页的物理地址。接下来 `read_pte_dm(pd + i2*8, ...)` 与 `write_pte_dm(pd + i2*8, ...)`（`i2` 是该 2 MiB 块在 PD 内的下标）访问的是 `(e3 & ADDR_MASK) + i2*8`——也就是那个 1 GiB 物理块的基址加上偏移（这里的 `pd` 是 `e3 & ADDR_MASK` 取出的页目录基址，与形参 `paddr` 不同物；`paddr` 只作为写入值参与）：这段内存正被 1 GiB 映射覆盖，可能就是内核自己的数据页。写完之后 1 GiB 映射还在（条目没变），但它的前 4 KiB 已经被当成页表改写。守卫的代价是"这次 2MB 映射失败"，去掉守卫的代价是"被映射的那段物理内存头部被写坏"。

### 3.5 镜像跨距收口：布局要满足映射粒度

C 侧的负担：`pg_mapkernel` 按 4MB 一块映射内核（§2.3 的 961 与循环步进），因此**两个基址**都要按 4MB 对齐——`kernel.lds` 用 `_kern_phys_base = 0x00400000` 与 `_kern_vir_base = 0xF0400000` 提供这件事，`i386/pg_utils.c` 的 [`pg_mapkernel`](minix3/minix/kernel/arch/i386/pg_utils.c:pg_mapkernel) 入口的两行断言把它当硬约束（`assert(!(kern_vir_start % I386_BIG_PAGE_SIZE));` 与 `assert(!(kern_phys % I386_BIG_PAGE_SIZE));`）。镜像大小没有对齐断言：映射循环以 `mapped < kern_kernlen` 为条件、每次步进 4MB，`kern_kernlen` 不是 4MB 整数倍时最后一块会向上取整到 4MB（多映射不足 4MB 的一段），而不是断言失败。

Rust 侧的页尺寸在内核的纯策略层选：`boot_policy.rs` 的 `plan_kernel_mapping` 先校验能力快照与布局，再按“首选支持且三量整除 → 回退支持且三量整除 → 否则错误”的阶梯选择（`boot_validate_and_prepare` 只负责采集能力事实与注册分配器）：

```rust
// 代码引用（保留选择阶梯；前置校验略），os/kernel/src/boot_policy.rs:fn plan_kernel_mapping。
let preferred = support.preferred();
let fallback = support.fallback();
let page_size = if preferred.supported() && layout_satisfies(preferred.size(), layout) {
    preferred.size()
} else if fallback.supported() && layout_satisfies(fallback.size(), layout) {
    fallback.size()
} else if !fallback.supported() {
    return Err(KernelMapError::FallbackUnsupported(fallback.size()));
} else {
    return Err(KernelMapError::NoKernelPageSize);
};
```

`arch_boot_impl` 调用 `plan_boot_pages`（先 `support.validate`，再调 `plan_kernel_mapping` 与 `plan_dm_policy`），`plan_boot_pages` 以 `BootPagePolicyError` 返回失败；`arch_boot_impl` 把该错误 panic 成两层包装的消息：外层 `arch_boot: page-size policy: {e}`（`os/kernel/src/lib.rs`），内层 `Display` 是 `kernel mapping policy: {e}`（`os/kernel/src/boot_policy.rs`），完整形如 `arch_boot: page-size policy: kernel mapping policy: no kernel page size satisfies the layout`，消息只报"无可用粒度"，不含三个量的数值。这一步发生在任何页表写入之前。

各档的判据与后果：

| 情况 | 选中的粒度 | 后果 |
|---|---|---|
| 三个量（`kern_virt_base`、`kern_phys_base`、`kern_size`）都被 1 GiB 整除且首选档受支持 | 架构的大页（三架构的 `HUGE_PAGE_SIZE` 都是 1 GiB） | 内核映射用 1 GiB 块；当前没有任何架构满足这条——三个物理基址（x86_64 `0x200000`、aarch64 `0x40200000`、riscv64 `0x80200000`）都不是 1 GiB 对齐（aarch64/riscv64 的虚拟基址虽然对齐，但 `kern_size` 约 4 MiB 本身不是 1 GiB 的整数倍） |
| 只能被 2 MiB 整除且回退档受支持（三个架构的当前值都落这一档） | 回退档（`FALLBACK_HUGE_PAGE_SIZE` = 2 MiB） | 用 2 MiB 叶子，步进次数等于镜像跨距除以 2 MiB（当前工件跨距 4 MiB，即两次） |
| 两者都不整除且回退档受支持 | 无 | panic（消息只报 `no kernel page size satisfies the layout`，不点名三个量），发生在任何页表写入之前 |
| 两者都不整除且回退档不受支持 | 无 | `FallbackUnsupported`（消息 `fallback page size … is not supported`），不是 `NoKernelPageSize` |

链接脚本为此在 `.bss` 末尾加了一条对齐语句（[`riscv64.ld`](os/kernel-image/riscv64.ld)，x86_64 与 aarch64 同形）。**注意脚本注释与现行实现不符**：选映射粒度的是 `plan_kernel_mapping`（`os/kernel/src/boot_policy.rs`），`boot_validate_and_prepare` 只采集能力事实——下面引文保留原文，按此口径读：

```ld
/* 代码引用，os/kernel-image/riscv64.ld（.bss 末尾的收口语句及其注释）。 */
        /* 镜像跨距 2 MiB 收口（Sv39 的大页阶梯就是 2 MiB 叶子）：
           boot_validate_and_prepare 按 huge-page 阶梯选映射粒度，
           kern_size 非 2 MiB 对齐即 panic；kern_stack_top（镜像尾）同时
           获得对齐。收口属于末段 memsz，boot-shim 的 BSS 清零与
           kern_size 计算都以末段 memsz 端点为准。 */
        . = ALIGN(0x200000);
```

这条语句在 `.bss` 的括号里，所以它加出来的是**末段的 `memsz`**。装载方算 `kern_size` 用的是"末段 `paddr + memsz`"，因此收口的长度直接进 `kern_size`；`kern_stack_top = kern_virt_base + kern_size` 也因此拿到同一个对齐。三个量（`kern_size`、`kern_stack_top`、映射循环的上界）由这一条 `ALIGN` 同时决定。三份脚本在收口之后各记一个 `__image_end`，并在 `SECTIONS` 之外用两条 `ASSERT` 把这件事钉在链接期：一条查 `__image_end` 减首段 VMA 不超过 `KERN_SIZE`（0x400000），另一条查该差值是 2 MiB 的整数倍——后者正是“收口语句还在”的机械证据，删掉 `ALIGN` 会先在链接期失败，轮不到运行期 panic。x86_64 的首段 VMA 是 `KERNEL_HIGH_BASE + KERNEL_PHYS_BASE`，所以它的断言减这个和；aarch64/riscv64 减 `KERNEL_VIRT_BASE`。

两个自引导面（riscv64/aarch64）共用 `bootface_common.rs` 的 [`const KERN_SIZE`](os/kernel-image/src/bootface_common.rs:const KERN_SIZE)（常量 `0x40_0000`，4 MiB），并在 `arch_boot` 之前使用；`check-layout.sh` 的 L9 对三架构同判，拿 `readelf` 实测的跨距与这个常量对账（§5.2）。工件当前跨距以 L9 的实测输出为准，不以常量注释里的说法为准。

取舍表：

| 方案 | 选/否 | 代价 |
|---|---|---|
| 链接脚本收口到 2 MiB，运行时按阶梯选粒度 | 选 | 镜像尾部有最多 2 MiB 的填充；换来粒度选择永不落进 panic 分支 |
| 不收口，运行时按实际 `kern_size` 用 4KiB 细粒度建表 | 否 | 内核镜像映射约 1024 个页表项（4 MiB ÷ 4 KiB = 1024），按 512 项一张表算约 5 张页表页（2 张末级页表页加各级目录页），这些页要从引导期 bump 区里出（`01-boot-shim-bootstrap.md` §3.4 的换手路径）；建表时间与池容量都要重算 |
| 收口到更大粒度（1 GiB） | 否 | 镜像远小于 1 GiB，填充浪费以 GB 计（约 1 GiB）；且当前工件选中的粒度是 2 MiB |

**把收口语句删掉会怎样**：`kern_size` 不再是 2 MiB 的整数倍，粒度选择落进 `else` 分支，panic 发生在任何页表写入之前——现场是"分页还没开就停"，消息只报 `no kernel page size satisfies the layout`，不点名三个量；三个量要用 `readelf -lW` 自己算。根因在链接脚本的段间距上，不在调用方传参上。把 [`riscv64.ld`](os/kernel-image/riscv64.ld) 的 `. = ALIGN(0x200000)` 删掉、其余不动，第一道门是链接期：`SECTIONS` 之外那条 `ASSERT((__image_end - KERNEL_VIRT_BASE) % 0x200000 == 0, …)` 直接失败，根本产不出镜像。要到达运行期 `plan_kernel_mapping` 的 panic，必须连这条 `ASSERT` 一起删；两者都删之后才轮到宿主上的 `check-layout.sh riscv64` 报 L5"跨距非 2 MiB 对齐"、L9 跟着红。

---

### 3.6 自举根与映射建立的设计（J3）

本节只讲建根次序（J3）；接收侧“根已由谁建好、由谁只做 additive”的分工见 §3.8。


J3 的要求只有一句：**在 CPU 从高半取指之前，取指地址、栈地址和即将读取的数据都必须已经有映射**。把这句话拆成建表次序，就是四步（表中 Step 2b/2c 合在一行；§4.3 按 Step 1/2/2b/2c/3 分别编号）：

| 步骤 | 建什么 | 为什么必须在这个位置 |
|---|---|---|
| Step 1 | 低地址恒等窗口（VA = PA），含当前执行代码、栈与设备窗口分片 | 分页刚开启时 PC 仍在低地址；这一段没有映射，下一条取指就 fault |
| Step 2 | 内核高半映射：`[kern_virt_base, +kern_size)` → `[kern_phys_base, +kern_size)` | `kmain` 与内核全局都在高半 VMA；跳转目标必须已可访问 |
| Step 2b/2c | Step 2b：aarch64 设备 MMIO 的高半别名；Step 2c：设备窗口装入自举根 | 设备窗口在换地址空间后仍须可访问：低半恒等映射消失（aarch64 是 TTBR0 切换，x86/riscv 是换 CR3/satp），高半别名与固定高半窗口保证串口/中断控制器继续可用；缺窗口时第一次中断写入就 fault |
| Step 3 | `enable`：写 CR3/satp/TTBR + SCTLR，执行屏障 | 前三步只改内存里的表；这一步才让 CPU 开始用新根 |

次序不是实现偏好，而是“当前指令在哪、下一步要访问哪”的直接结果。C 侧的建表次序见 §2.3（`pg_identity` 全铺 4 GiB，因此 C 不存在“低半无条目”这一场景）。Rust 侧反序的直接后果在这里就说清：先映射高半再开分页，开分页的瞬间 PC 还在低半，取指 fault。另一个例子（恒等映射只覆盖可用内存、不映射 loader 代码与栈，切换后的第一条指令或第一次压栈同样 fault）见 §4.3。

设计上还要回答“谁来建根”。生产路径有两类：

- **v1 发送/接收通路**：boot-shim 在 `ExitBootServices` 之后、跳转之前建自举根（bootstrap 根）并开启分页（U-Boot shim 通路没有 EBS，在建表并开启分页时做同一件事），然后把独立镜像跳到高半 `_start`；接收侧只做 additive 阶段（记录活动根、落 `.bss`、建 Direct Map、跳 `kmain`），**不重建根**。重建会 `new_from_page` 清零正在使用的活动根，下一次取指立即 fault。
- **直核自引导通路**：镜像自己就是引导体，`arch_boot` → `arch_boot_impl` 在物理视图里建根、开分页、建 DM，再跳 `kmain`。此时 Step 1 的恒等窗口必须覆盖镜像正在执行的物理地址与入口栈。

设计上还有两条交接约束：分配器换手用单一 `resume(base, next, end)`，跨镜像续游标、不重发页；Step 1 只铺最小恒等窗口 [ARCH: boot 最小恒等窗口；跨镜像通路不再铺低 4 GiB] [ARCH: Step 1 supervisor-only、仅设备窗口 DEVICE；不继承 C 的 USER/PWT/PCD]（C 的 4 GiB 全铺 + USER/PWT/PCD 为否决备选）。实现见 [`fn build_bootstrap_root_and_enable`](os/kernel/src/lib.rs:fn build_bootstrap_root_and_enable) 与 [`fn resume_boot_pt_alloc`](os/kernel/src/boot_alloc.rs:fn resume_boot_pt_alloc)。

`AlreadyMapped` 是这条设计里的安全阀：建表接口在目标槽已有映射时拒绝覆盖，而不是静默改写。它挡住两类错误：同一虚拟地址被两个来源映射到不同物理页；以及 1 GiB 叶与已有 2 MiB 子项冲突时把整槽顶掉。冲突要在建表时停下，不能等到取指。



### 3.7 成对的换栈与跳转收进一个 trait 契约

C 侧的负担：换栈与跳转必须成对、且有固定次序（§2.4 的三处反向推演），而这两个动作在 C 里只是相邻的四行汇编（设栈、压终止槽、压参数、跳转），没有任何类型或接口约束它们。调用者（`pre_init` 返回后的那几行）与实现（同一个文件）在一起，所以约束靠位置相邻来维持。

Rust 侧把它写成一个 trait，前置条件写进文档与 `unsafe` 契约，返回类型写成 `!`（`higher_half.rs` 的 [`trait HigherHalf`](os/kernel/src/boot/higher_half.rs:trait HigherHalf)）：

```rust
/* 节选（仅保留 trait 与方法签名；模块与条目说明段未摘录），os/kernel/src/boot/higher_half.rs:trait HigherHalf。 */
pub trait HigherHalf {
    unsafe fn jump_to_kmain(kinfo: &KernelInfo) -> !;
}
```

方法上方的 Safety 段列了三条前置条件：①分页已启用且恒等映射与内核高映射都已建立；②`kinfo` 在跳转这一刻的活动视图里可读（v1 接收面是高地址引用，直核面在分页开启前传物理视图引用；生产 `kmain` 只比较指针、不解引用，消费的是 `.bss` 副本）；③只从引导 CPU 调用一次。栈顶只从 `kinfo.kern_stack_top()` 派生，与 `kmain` 收到的启动信息同源。下表按顺序对上这三条（第 1、2、5 行），第 4 行是 ③ 附带的栈对齐预检（不是独立前置条件），第 3 行记的是**返回类型**（`-> !`）——它与三条并列，但**不是前置条件**：

| 前置条件 | 谁保证 | 违反时的落点 |
|---|---|---|
| 分页已启用、两套映射已建立 | 调用者（direct 面是 `arch_boot_finish` 里 `arch_boot_impl` 的返回点；v1 面是 `resume_after_v1_decode`（三架构同名壳，公共体 `resume_additive`）；两条接收路径见 §3.8） | 取指或压栈落在无映射地址 |
| 跳转传入的指针与 `kmain` 消费的副本 | 调用者保证传入地址可读；生产 `kmain` 先取 `.bss` 副本并断言形参与之同址（高半或物理视图别名），再把形参遮蔽为该副本，形参只做交接、不解引用；测试载体若直接解引用则需自行保证 | 生产路径解引用副本时页错误；载体解引用形参时页错误 |
| 不返回 | 类型：`-> !` 让"返回"在编译期不成立 | 无法表达（不返回是签名的一部分） |
| 栈顶 16 字节对齐 | `boot_validate_and_prepare` 断言来源值；实现不再本地断言，QEMU 载体由 `kmain_verify` 检查入口 SP | 未对齐时 `call`/`ret` 的 psABI/AAPCS64/RISC-V psABI 前提破坏 |
| 只调用一次 | 调用者（Safety 段的第三条写明；类型系统不区分调用次数） | 第二次调用会在已经切换的栈上再切一次，落点不可预期 |

16 字节对齐由 `boot_validate_and_prepare` 预检（见上表第 4 行）。

三架构的实现各自放在自己的模块里（`higher_half.rs` 的 [`struct X86_64HigherHalf`](os/kernel/src/arch/x86_64/higher_half.rs:struct X86_64HigherHalf)、`higher_half.rs` 的 [`struct AArch64HigherHalf`](os/kernel/src/arch/aarch64/higher_half.rs:struct AArch64HigherHalf)、`higher_half.rs` 的 [`struct Riscv64HigherHalf`](os/kernel/src/arch/riscv64/higher_half.rs:struct Riscv64HigherHalf)）：两个生产调用点（`arch_boot_finish`、`resume_additive`）各自按所在通路选中本架构实现：走 `arch_boot` 的家族（含内联测试载体）经三份 `#[cfg]` 分支，v1 接收家族经三份同名的 `resume_after_v1_decode` 壳转调泛型体 `resume_additive`（aarch64 那份壳带两行路标）；所以“两个调用点”与“三份实现分支”不是同一个计数；§4.4 逐条对照。

取舍表：

| 方案 | 选/否 | 代价 |
|---|---|---|
| trait 加三份内联汇编实现 | 选 | 差异封在实现里；契约（前置条件与不返回）有单一落点 |
| `#[cfg(target_arch)]` 在同一函数里分支 | 否 | 三份 asm 混在一个函数里，前置条件只能写成注释 |
| 三个独立的 `.S` 文件（照搬 C 的 `head.S` 分工） | 否 | 汇编文件无法表达"前置条件已满足"这件事；`core::arch::asm!` 已能精确控制寄存器与栈指针，独立文件多出一层边界 |
| 返回 `()` 并在内部"跳到 `kmain` 再返回" | 否 | 换栈后返回地址已不在当前栈上；任何 `ret` 都会从新栈取一个不可预期的地址，而不是回到调用者（§2.4） |

**把跳转函数写成返回 `()` 会怎样**：编译器要为它保留返回路径；但换栈之后，返回地址已经不在新栈上，`ret` 从新栈顶取到的是一条未定义的"返回地址"，控制流会跳到不可预期的地方。`-> !` 把这条约束写进类型，编译器也不再生成返回路径。

表里三条是调用者要保证的；还有一条是链接布局的前提：“调用点的执行地址 = 链接地址”。x86_64 的 `call` 要求它，代码不做运行时检查，靠链接布局保证；aarch64 的 `ldr` 取链接期绝对值，但 literal 读取是 PC 相对的，同一镜像内 literal 与代码一起被摆放，所以不需要调用点 = 链接地址；riscv64 的 `la` 是 PC 相对，direct leg 不满足它，所以实现用 `auipc/bltu` 读当前 PC，在低于 `kern_virt_base` 时补 `delta`。这不是“实现内部处理”的三合一：x86_64 侧没有检查，riscv64 侧才有显式补偿；把它写成调用者前置条件会把 riscv64 的实现细节推给调用者，所以留在实现里，但 x86_64 的链接期前提必须单独说清。

再算一次对齐这笔账（x86_64）：`mov rsp, stack_top` 之后 RSP = stack_top；`and rsp, -16` 对已经 16 字节对齐的值是空操作；`push 0` 减 8，`sub rsp, 8` 再减 8，使 `call` 前的 RSP 回到 16 字节边界；`call` 压返回地址再减 8，进入 `kmain` 时 RSP = stack_top − 24，即 8 mod 16——这正是 System V 在函数入口要求的 `(RSP + 8)` 为 16 的倍数。生产 `kmain` 是普通 Rust 函数（`naked_asm!` 只用于 `qemu_test` 载体），所以这条 psABI 对齐是必须的；`sp_aligned` 断言相应检查 `sp & 0xF == 8`。
三种情形会破坏它：
- ①三者都去掉、且 `stack_top` 不是 16 字节对齐时，错位一路传到 `kmain`；对齐的 `stack_top` 去掉三条后，`call` 压栈仍给出 `stack_top − 8 ≡ 8 (mod 16)`，恰好合法。
- ②只去掉 `sub rsp, 8`：`push 0` 之后 `and` 不再有作用，`call` 前 RSP 是 8 mod 16；`call` 压返回地址后入口 RSP 变成 0 mod 16，违反 System V 的 `(RSP+8) % 16 == 0`。`and` 只修正上游 `stack_top`，`sub` 才是补 `call` 那 8 字节的一步。
- ③只去掉 `push 0`：终止槽缺失，`call` 前 RSP 由 `and` 后的 16 边界直接减 8，入口 RSP 变成 0 mod 16，同样违反 System V，`sp_aligned` 会在真机上当场红。

### 3.8 接收侧两条路径（J4）

本节只讲接收侧两条路径的分工（J4）；建表次序与窗口清单见 §3.6 与 §4.3。


发送侧把控制权交出去以后，接收侧只有两种进入方式，分别对应“根是谁建的”：

| 路径 | 根的状态 | 接收侧动作 | 代码落点 |
|---|---|---|---|
| v1 接收（两条 UEFI + U-Boot shim） | boot-shim 已建好并开启 | `arch_boot_resume_v1` 解码 arena，记录活动根，落 `.bss`，建 DM 覆盖，跳 `kmain`；不重建根 | `os/kernel/src/lib.rs:fn arch_boot_resume_v1`、`os/kernel/src/lib.rs:fn resume_additive` |
| 直核（riscv64 `-kernel`、aarch64 direct-core） | 尚无根 | `arch_boot` → `arch_boot_impl` 建根、开分页、建 DM，再跳 `kmain` | `os/kernel/src/lib.rs:fn arch_boot_impl`、`os/kernel/src/lib.rs:fn arch_boot_finish` |

两条路径在 `kmain` 处合流，但不在 `arch_boot_impl`：v1 接收不走 `arch_boot_impl`，它走 `resume_after_v1_decode` 的公共体 `resume_additive`；直核才走 `arch_boot_impl`。把它们写成一条路径会诱导接收侧重建根，而重建根会清零活动根——这是 J3/J4 交界处最贵的错误。

映射先于进入由 J3 约束，换栈与跳转成对由 J4 约束：**先完成映射与 `.bss` 落地，再换栈跳转**。`resume_additive` 在跳转前记录活动根、把 wire 载荷落进 `.bss`、建立 DM 覆盖；`arch_boot_finish` 在直核路径上完成建表后调用 `HigherHalf::jump_to_kmain`。两条路径都不返回：返回类型是 `!`，asm 的 `options(noreturn)` 让编译器不生成返回路径。

三架构的跳转差异留在实现里：x86_64 用相对 `call`（要求调用点执行地址 = 链接地址），aarch64 用字面量池取绝对值再 `br`，riscv64 用 PC 相对 `la` 并在 direct leg 补 `delta`。这些差异不改变 J4 的契约，只改变“怎样把 PC 放到高半 VMA”。§3.7 讲这个契约本身。



---

### 失败现场：

如果把生产镜像的 `AT()` 脚本直接套到测试载体上，载体的链接地址与装载地址会同时被改写，而载体没有外部装载器去读 `p_paddr`；结果是“脚本看起来更统一，运行时却按错误地址取指”。三种形态必须按“谁摆放”选择，不能按“看起来是否整齐”选择。

可用以下命令复算：

```bash
# 生产镜像脚本的基址常量；三种形态的第一种（§3.1）
$ grep -n 'KERNEL_HIGH_BASE\|KERNEL_PHYS_BASE' os/kernel-image/x86_64.ld
# 自建解析器的入口；宿主测试与五个调用方共用（§3.2）
$ grep -n 'pub fn segment_iter' os/libs/minix-elf/src/lib.rs
```

第一条确认生产镜像带 `AT()` 与低半 LMA，第二条确认解析器是仓内单一实现；后续的栈顶、跨距与跳转都建立在这两处之上。

### 小结

- 三种链接形态分别对应外部装载、载体自执行与工具链默认布局；选择依据是“谁读 `p_paddr`”。
- 自建 ELF 解析器把装载语义收进一个 crate，宿主测试与五个调用方共用同一套错误集。
- 栈顶是派生值，镜像跨距要满足映射粒度，接收侧在活动根（自举根）上追加 Direct Map、不替换根，跳转与换栈成对收进 trait。
- 映射与跳转契约：riscv64 仅在 direct leg 加条件 `delta`；分配器换手用单一 `resume` 续游标、不重发页；Step 1 只铺登记窗口且 supervisor-only、仅设备窗口置 `DEVICE`。
- 大页是可选能力，收进 `HugePages` 扩展 trait，`split_huge` 带默认实现；基础 `Paging` 不背块尺寸策略。

### 术语

- **三种形态**：生产镜像带 `AT()`、载体单地址脚本、载体工具链默认布局。
- **`SegmentIter`**：自建 ELF 解析器对 `PT_LOAD` 的迭代器；错误以 `Err` 出现，不静默跳过。
- **`kern_stack_top`**：由 `kern_virt_base + kern_size` 派生的栈顶，不再作为 wire 标量传递。
- **自举根**：分页开启时使用的第一张根页表；后续 Direct Map 在它上面追加映射。
- **跨距收口**：用 2 MiB 对齐收住镜像跨距，使大页阶梯与栈顶对齐同时成立。
- **成对跳转**：换栈与跳 PC 必须一起完成，且不返回。
## 4. 实现详解

设计落到代码后，关键是“哪份文件承担哪一步、按什么顺序执行”。本章按两条入口的真实控制流分节展开实现落点与阶段分工（阶段顺序总表见 §4.6）。

### 4.0 本章导读

#### 问题入口

设计章给出的是判断，实现章要回答“代码到底怎么走”。本章沿两条真实入口——UEFI x86_64/aarch64 与 riscv64 U-Boot 的跨镜像接收链、riscv64/aarch64 的直核自引导链——把装载、建根、映射、换栈、跳转串成可逐步跟读的路径，并标出每一步的代码落点；失败形态回指第 3 章，不在本章重演。

阅读本节前需要以下基础：

- 第 3 章的三种链接形态、自建解析器与成对跳转契约。
- §3.4–§3.6：大页能力、跨距收口与建根次序。
- 能读 Rust 的 `unsafe` 块与内联汇编的地址操作数；不要求会写汇编。

### 4.1 链接脚本的落地

三份生产脚本由 [`build.rs`](os/kernel-image/build.rs) 按 `--target` 选择：

```rust
/* 节选（保留选脚本与追加链接参数的主体），os/kernel-image/build.rs。 */
    let script = match target.as_str() {
        "x86_64-unknown-none" => Some("x86_64.ld"),
        "aarch64-unknown-none" => Some("aarch64.ld"),
        "riscv64gc-unknown-none-elf" => Some("riscv64.ld"),
        _ => None,
    };
    if let Some(script) = script {
        println!("cargo:rustc-link-arg-bins=-T{manifest}/{script}");
    }
```

一个 bin、三份脚本，宿主目标不追加链接参数（`None` 分支）。这里的"独立 ELF"不是形式选择：内核要控制入口点、段布局与符号地址三件事，而这三件事都写在自己的链接脚本里——`os/kernel-image/Cargo.toml` 把内核声明成 `[[bin]] name = "kernel"`（同包另有供宿主测试用的 `[lib] name = "kernel_image_gates"`，内核镜像由 `[[bin]]` 产出），`build.rs` 把脚本按 `--target` 追加成链接参数，`ENTRY(_start)` 与四个输出段决定地址。编成 rlib 被别的程序链接时，这三件事由那个程序的链接脚本决定（载体形态正是如此，见 §3.1），内核对自己的布局就没有发言权。装载面也只接受这一种形态：`check-layout.sh` 的 L1 要求 ELF 类型是 `EXEC`，理由是装载路径没有重定位处理器（`os/.cargo/config.toml` 对 `x86_64-unknown-none` 显式设了 `relocation-model=static`）。

下面按 [`x86_64.ld`](os/kernel-image/x86_64.ld) 的顺序读一遍，逐段对上 §3.1 的四个量。

起点与首段：

```ld
/* 节选（保留 .text 与 .rodata 的段体；注释有删节；段头与 AT() 表达式见 §3.1），os/kernel-image/x86_64.ld。 */
    .text ALIGN(4K) : AT(ADDR(.text) - KERNEL_HIGH_BASE)
    {
        KEEP(*(.text.boot))
        *(.text .text.*)
        *(.ap_early_entry)
        *(.ltext .ltext.*)
        PROVIDE(__text_end = .);
    }

    .rodata ALIGN(4K) : AT(ADDR(.rodata) - KERNEL_HIGH_BASE)
    {
        /* 内核启动图锚点（src/main.rs KERNEL_ENTRY_ANCHOR）：KEEP 防
           --gc-sections 把无引用静态连同整个内核启动图一起裁掉。 */
        KEEP(*(.rodata.kernel_anchor))
        *(.rodata .rodata.* .lrodata .lrodata.*)
    }
```

- `KEEP(*(.text.boot))` 排在 `.text` 的第一位，而 `_start` 就在 `.text.boot` 里（[`main.rs`](os/kernel-image/src/main.rs) 的 `global_asm!`）。于是入口地址等于镜像首字节。这条等式在宿主上由两条断言合起来检查：L3b 比"按脚本基址常量算出的预期首段 VMA"与实测首段 VMA，L6a 比 `e_entry` 与同一个预期值。
- `KEEP(*(.rodata.kernel_anchor))` 与 `static KERNEL_ENTRY_ANCHOR: fn(&BootReport<'_>, RamAuthority, PhysBytes) -> ! = minix_kernel::arch_boot;`（`main.rs` 的 [`static KERNEL_ENTRY_ANCHOR`](os/kernel-image/src/main.rs:static KERNEL_ENTRY_ANCHOR)）是一对：一个持有内核启动面的函数指针，一个把该节钉住，防止 `--gc-sections` 或归档成员粒度裁剪把整个内核启动图裁出镜像。L8 断言 `minix_kernel::arch_boot` 的符号在镜像里，是这件事的可观测证据。

`.data` 与 `.bss`：

```ld
/* 节选（注释有删节），os/kernel-image/x86_64.ld（.data 与 .bss 两段）。 */
    .data ALIGN(4K) : AT(ADDR(.data) - KERNEL_HIGH_BASE)
    {
        *(.data .data.* .ldata .ldata.*)
        *(.got .got.*)
    }

    .bss ALIGN(4K) : AT(ADDR(.bss) - KERNEL_HIGH_BASE)
    {
        __bss_start = .;
        *(.bss .bss.* .lbss .lbss.*)
        *(COMMON)

        . = ALIGN(16);
        kernel_boot_stack_bottom = .;
        . += 0x10000;    /* 64 KiB 引导栈（_start 立栈用） */
        kernel_boot_stack_top = .;

        __bss_end = .;

        . = ALIGN(0x200000);
    }
```

- 三处通配各多收了一个族：`.rodata` 收 `.lrodata`、`.data` 收 `.ldata`、`.bss` 收 `.lbss`（rustc 对大块数据的只读/可写/BSS 拆分节）。三者都容易被漏掉；漏收族的后果取决于孤儿节落在收口前还是收口后：落在收口前不破坏 L5，落在收口后会把跨距推成非 2MiB 整数倍，L5 才红。GNU ld 对无 `AT()` 的孤儿段按相邻段继承 LMA 平移，不套用 §2.1 的“无 `AT()` 即 VMA=LMA”默认规则。当前 x86_64 的 `PT_LOAD` 为 4 个。
- `.bss` 里的三个符号各有用处：`__bss_start`/`__bss_end` 是入口汇编清零循环的边界（[`main.rs`](os/kernel-image/src/main.rs) 的 x86_64 序列用 `lea rdi, [rip + __bss_start]` 到 `lea rcx, [rip + __bss_end]`）；`kernel_boot_stack_bottom`/`kernel_boot_stack_top` 是 §3.3 说的 64 KiB 入口栈。
- 末尾 `. = ALIGN(0x200000)` 落在 `.bss` 的括号里，加的是末段 `memsz`（§3.5）。
- 上面这四个符号（`__bss_start`、`__bss_end`、`kernel_boot_stack_bottom`、`kernel_boot_stack_top`）都是普通符号，不是 `PROVIDE`：引用它们的程序若符号不存在，链接期就失败（[`main.rs`](os/kernel-image/src/main.rs) 的注释把这条写作 fail-fast）。

`/DISCARD/` 与三份脚本的差异：

```ld
/* 代码引用，os/kernel-image/x86_64.ld（/DISCARD/ 段）。 */
    /DISCARD/ :
    {
        *(.eh_frame .eh_frame.*)
        *(.comment)
        *(.note .note.*)
    }
```

`.eh_frame_hdr` 是链接器合成的节，不是 `*(.eh_frame .eh_frame.*)` 输入通配能匹配的对象；它随 `.rodata` 落段（§6.2 的读法），与 `/DISCARD/` 不矛盾。

另两份脚本的 `AT()` 是同一平移的另一种写法：aarch64 与 riscv64 的每个输出段写 `AT(ADDR(sec) - KERNEL_VIRT_BASE + KERNEL_PHYS_BASE)`（首段 VMA 从 `KERNEL_VIRT_BASE` 起、不含物理基址），于是 `VMA − LMA == KERNEL_VIRT_BASE − KERNEL_PHYS_BASE`；x86_64 写 `AT(ADDR(sec) - KERNEL_HIGH_BASE)`（首段 VMA 已含 `KERNEL_HIGH_BASE + KERNEL_PHYS_BASE`），于是 `VMA − LMA == KERNEL_HIGH_BASE`。三式都让所有段的平移量相等，只是各架构的常量写法不同。

三份脚本的差异集中在五处：基址常量与 `AT` 表达式；`.sdata`/`.srodata`/`.sdata2`/`.sbss` 这几个 RISC-V 小数据优化产生的拆分节（[`riscv64.ld`](os/kernel-image/riscv64.ld) 把 `.srodata`/`.sdata2` 归入 `.rodata`、`.sdata` 归入 `.data`、`.sbss` 归入 `.bss`，注释写明落到 `.bss` 会丢掉文件内容）；riscv64 的 `/DISCARD/` 多一条 `.riscv.attributes`；x86_64 的 `.text` 额外收 `.ap_early_entry` 与 `.ltext`，且没有 `OUTPUT_ARCH`；链接期跨距断言（三份脚本各两条：上界 `__image_end - 首段 VMA <= 0x400000` 与收口对齐 `(... % 0x200000 == 0)`；x86_64 的首段 VMA 写作 `KERNEL_HIGH_BASE + KERNEL_PHYS_BASE`，aarch64/riscv64 写作 `KERNEL_VIRT_BASE`）。aarch64 与 x86_64 的段序与其余收段相同，差异只在基址、`AT` 表达式与 x86_64 专属的 `.ap_early_entry`/`.ltext` 收集及无 `OUTPUT_ARCH` 两项。

riscv64 的基址常量不是自由选择。Sv39 的虚拟地址是 39 位再按 bit 38 符号扩展到 64 位，规范要求 bits[63:39] 全为 0 或全为 1；把地址右移 30 位再取低 9 位得到顶层页表下标 VPN[2]：

```text
VPN[2] = (vaddr >> 30) & 0x1FF
```

复算：`printf '0x%x\n' $(( (0xFFFFFFC000000000 >> 30) & 0x1FF ))` 输出 `0x100`（256）；把基址换成 `0xFFFFFC0000000000` 或 `0xFFFFC00000000000`，同一条命令输出 `0x0`。后两个地址看起来像高地址，但 bit 38 是 0，符号扩展后落在低半——它们的 VPN[2] 与恒等映射所在的低 4 GiB 地址范围（VPN[2] = 0..3）共用同一个顶层槽位。[`riscv64.ld`](os/kernel-image/riscv64.ld) 的头注释把这两个地址列为"不是合法的 Sv39 canonical high"的实例；[`direct_map.rs`](os/arch/src/arch/direct_map.rs) 把内核 direct map 放在 VPN[2] = 257 也是同一个理由（不与镜像自己占的 256 号槽共用）。

这类"把下级页表指针写到已有叶子条目上"的动作，映射接口本身会拦一次：各架构的 `map_huge` 命中叶子就返回 `PageTableError::AlreadyMapped`，而不是把叶子降级成表指针。页表多级结构与叶子判定的完整定义在 [`rewrite-notes/02-stage-vm/07-pagetable-struct.md`](../02-stage-vm/07-pagetable-struct.md)（该文已存在）；本节只用到基址选择的结论：riscv64 基址取 `0xFFFFFFC000000000`（VPN[2]=256），`0xFFFFFC…`/`0xFFFFC…` 因 VPN[2]=0 会与恒等映射共用槽位。

基址常量的取值以高半映射槽位不与恒等窗口冲突为前提；`AlreadyMapped` 在建表点拦住，守卫的语义见 §3.4/§3.6。

跨距由链接期两条 `ASSERT` 守住（上界与 2 MiB 对齐，见 §3.5）；`_start` 在首段开头由 `.text.boot` 的排序与宿主 L3b/L6a 检查。

### 4.2 ELF 解析与按装载地址摆放

这段链上有三个函数与一个可测的缓冲区版孪生（`load_segments_into_buffer`）。先看解析入口的五道校验（`lib.rs` 的 [`fn parse_ehdr`](os/libs/minix-elf/src/lib.rs:fn parse_ehdr)）：

```rust
/* 代码引用，os/libs/minix-elf/src/lib.rs:fn parse_ehdr 的校验段。 */
    if image.len() < ELF64_EHDR_SIZE {
        return Err(ElfError::TooShort);
    }

    // Validate magic
    if image[0..4] != ELFMAG {
        return Err(ElfError::BadMagic);
    }

    // e_ident[4] = EI_CLASS
    if image[4] != ELFCLASS64 {
        return Err(ElfError::Not64Bit);
    }

    // e_ident[5] = EI_DATA
    if image[5] != ELFDATA2LSB {
        return Err(ElfError::NotLittleEndian);
    }

    // e_type at offset 16 (2 bytes, little-endian)
    let e_type = u16::from_le_bytes([image[16], image[17]]);
    if e_type != ET_EXEC {
        return Err(ElfError::NotExecutable);
    }
```

五道校验的次序有实际影响：长度检查排在第一位，因为其余四道都要读数组下标；魔术、类、字节序三道读的是 `e_ident` 的固定位置；类型检查读偏移 16 的两个字节。**`ET_EXEC` 这道检查把"可重定位"挡在门外**：本仓 x86_64 的 freestanding 镜像以 `-C relocation-model=static` 构建（`os/.cargo/config.toml` 的 `[target.x86_64-unknown-none]` 一节），装载面没有重定位处理器，遇到 `ET_DYN`（`static-pie`）就直接拒绝，而不是带着错位的地址继续。

接着是算布局（`loader.rs` 的 [`fn compute_kernel_layout`](os/boot-shim/src/loader.rs:fn compute_kernel_layout)）：

```rust
/* 节选（保留函数体；循环体内注释压缩/改写），os/boot-shim/src/loader.rs:fn compute_kernel_layout。 */
pub fn compute_kernel_layout(elf_data: &[u8]) -> Result<KernelImage<'_>, minix_elf::ElfError> {
    let iter = minix_elf::segment_iter(elf_data)?;
    let entry_point = iter.ehdr().e_entry;

    let mut kern_phys_base = u64::MAX;
    let mut kern_virt_base = u64::MAX;
    let mut kern_end_phys = 0u64;
    let mut found_load = false;
    let mut segments = Vec::new();

    for seg_result in iter {
        let seg = seg_result?;
        found_load = true;
        let seg_end = seg
            .paddr
            .checked_add(seg.memsz)
            .ok_or(minix_elf::ElfError::InvalidSegment)?;
        kern_phys_base = kern_phys_base.min(seg.paddr);
        kern_virt_base = kern_virt_base.min(seg.vaddr);
        kern_end_phys = kern_end_phys.max(seg_end);
        segments.push(seg);
    }

    if !found_load {
        return Err(minix_elf::ElfError::NoLoadSegments);
    }

    let kern_size = kern_end_phys
        .checked_sub(kern_phys_base)
        .ok_or(minix_elf::ElfError::InvalidSegment)?;

    Ok(KernelImage {
        elf_data,
        segments,
        layout: KernelLoadResult {
            kern_phys_base: PhysBytes(kern_phys_base),
            kern_virt_base: VirBytes(kern_virt_base),
            kern_size,
            entry_point,
        },
    })
}
```

逐段解码：两个初值是遍历取极值的写法（`u64::MAX` 与 0）；循环体内先取 `seg_result?`（畸形程序头由迭代器以 `Err` 项浮出，`filesz > memsz` 的守卫也已收进迭代器），再用 `checked_add`/`checked_sub` 把地址溢出与长度下溢变成 `InvalidSegment`，而不是在 release 下静默回绕；`vaddr` 与 `paddr` 各取一次最小值——它们不是同一个数算两遍，而是两份独立的数据（§3.1 的字段对应表）；`kern_size` 用物理侧的最大端点减物理侧的最小起点，虚拟侧只用最小值。跨距与基址都在这个函数里定下，之后不再重算。`found_load` 的用途是把"一个可加载段都没有"变成 `NoLoadSegments`，而不是返回一组极值初值（`u64::MAX` 做基址的后果会推迟到建表时）。`KernelImage<'a>` 同时持有原始字节的切片与这一次解析出的段表，调用者无法拿 A 镜像算出的布局去装载 B 镜像的字节；布局可按值取出（`layout()`）。`ValidatedKernelImage` 的私有构造器使两道检查前置不可忘。

最后是摆放（`loader.rs` 的 [`fn load_segments_into_phys_memory`](os/boot-shim/src/loader.rs:fn load_segments_into_phys_memory)）：

```rust
/* 节选（保留函数体），os/boot-shim/src/loader.rs:fn load_segments_into_phys_memory。 */
pub unsafe fn load_segments_into_phys_memory(
    image: &ValidatedKernelImage<'_>,
) -> Result<(), minix_elf::ElfError> {
    for seg in &image.0.segments {
        let spans = segment_spans(seg)?;
        let file_len = usize::try_from(spans.file_end - spans.dst_start)
            .map_err(|_| minix_elf::ElfError::InvalidSegment)?;
        let bss_len = usize::try_from(spans.mem_end - spans.file_end)
            .map_err(|_| minix_elf::ElfError::InvalidSegment)?;
        let dest = spans.dst_start as *mut u8;
        let src = &image.0.elf_data[spans.src_start..spans.src_end];
        unsafe {
            dest.copy_from_nonoverlapping(src.as_ptr(), file_len);
            if bss_len > 0 {
                let bss_start = dest.add(file_len);
                core::ptr::write_bytes(bss_start, 0, bss_len);
            }
        }
    }
    Ok(())
}
```

装载前的校验分成值对象的两步。`compute_kernel_layout` 只做纯解析：循环里逐项 `seg_result?`，遇到第一个 `Err` 就返回（畸形程序头以 `Err` 项浮出，不能先把整批 `Result` 收进 `Vec` 再当成“段比预期少”），合法段收进 `Vec` 并同时算基址与跨距，产出 `KernelImage`。`KernelImage::validate` 再跑两道目标侧检查：段间重叠（`loader.rs` 的 [`fn first_overlapping_pair`](os/boot-shim/src/loader.rs:fn first_overlapping_pair) 用半开区间判交叠：`a.paddr < b_end && b.paddr < a_end`，相邻不算重叠）与源/目标重叠（[`fn first_source_destination_overlap`](os/boot-shim/src/loader.rs:fn first_source_destination_overlap)，命中即 panic——段目标跨度覆盖任何段的 ELF 文件字节都会在装载中破坏源；这是 panic 而不是返回值，与段间重叠的 `InvalidSegment` 不对称）。校验通过才得到 `ValidatedKernelImage`，它的构造器私有，所以摆放入口拿到这个类型就等于拿到了“两道检查已经跑过”的证据。最后逐段按 `paddr` 拷贝 `filesz` 字节并清零 `[filesz, memsz)`。注意"清零"的条件是 `memsz > filesz`——`filesz == memsz` 的段（例如 `.text`）不会被额外写零，`filesz == 0` 的段（`.bss`）只清零。

可测的孪生是 `loader.rs` 的 [`fn load_segments_into_buffer`](os/boot-shim/src/loader.rs:fn load_segments_into_buffer)：同构的遍历与同样的两条动作，但目标是内存缓冲区、偏移按 `seg.paddr - buf_base_paddr` 折算。三件事分开记：

- 两版各是什么与谁调用：UEFI（x86-64/aarch64）与 OpenSBI U-Boot shim（riscv64）两条生产路径调用物理地址版（"OpenSBI" 指 boot-shim 的 `opensbi_helpers.rs` 通路，不是 §4.5 路径 B 的直核 bootface——后者不重拷自己的段）；宿主测试以缓冲区版为主，另有单测经物理地址版写宿主缓冲区。
- 两版差异与缺口：缓冲区版有目标长度上界（`mem_end <= buf.len()`），物理地址版有重叠检测而缓冲区版没有；这段差异是本篇承认的可测试性缺口，见 §5.1 的装载器测试族与末段的覆盖边界。缓冲区版是两循环（先验后写，超界返回 `TargetBufferTooSmall`），物理地址版是“解析成 `KernelImage`、`validate` 后只接受 `ValidatedKernelImage`、再写”；两者共享段形校验、区间推导与 BSS 清零，不共享目标边界策略。
- 溢出、共享校验与调用者义务：`filesz > memsz` 已由迭代器拒绝；`paddr + filesz`、`paddr + memsz` 与源区间 `offset + filesz` 的溢出由两版共用的 `segment_spans` 拒绝，不再只靠调用者先跑 `compute_kernel_layout`。宿主测试 `test_buffer_and_phys_loaders_share_segment_spans` 用同一份 ELF 分别走两版，逐字节比对拷贝区与清零区；直接调用这个 `pub unsafe fn` 的读者仍必须先校验布局（覆盖边界见 §5.1 末段）。

BSS 清零的两个环节各自都能单独成立，叠起来才保证三架构一致：装载方按 `filesz`/`memsz` 写段体，入口汇编再清一遍；分工见 §3.3。

段间重叠以 `ElfError::InvalidSegment` 拒绝，源/目标重叠另由 `first_source_destination_overlap` panic 拦住；两条守卫的取舍见 §3.2。

### 4.3 自举根的建立与开启

沿用 01 篇 4.1 节所立的 Step 编号（本节展开 Step 1–3；Step 4 的 DM 覆盖本篇不展开，边界见本篇 §1.3 与 01 篇的 4.8/4.9 节；01 篇 6.1 节用它排路标）。这套编号与 §2.3 描述的 C 页目录建表流程（`pg_clear`/`pg_identity`/`pg_mapkernel`/`pg_load`/`vm_enable_paging` 五步）**不是同一个体系**：C 的五步是 32 位单级 4MB 页目录的建表顺序，Rust 的 Step 1–4 是 64 位多级页表的启动阶段编号（x86_64/aarch64 四级、riscv64 Sv39 三级；多出校验与 DM 两段、没有独立的 `pg_load`）。五步在 Rust 侧的落点：`pg_clear` 并入根页清零（`new_from_page`）、`pg_identity` 并入 Step 1、`pg_mapkernel` 并入 Step 2、`pg_load` 并入 `enable` 的 `mov cr3`、`vm_enable_paging` 即 Step 3。

Step 1 与 Step 2 是两段映射循环；aarch64 另有 Step 2b（设备 MMIO 窗口的高半别名）；Step 2c 是三架构共用的一段附属步骤（编号 2c 不占主步序号；x86/riscv 的 `device_window_regions()` 非空，aarch64 的这张表为空故为 no-op）。Step 1 的范围判据是**调用方给出的 boot identity 窗口表**，Step 2 是内核镜像的 LMA 跨度。下面的代码是直核面的 `build_bootstrap_root_and_enable`；v1 接收面不走这个函数，只做 `resume_additive` 的追加。

```rust
// 节选（保留 Step 1/2 的循环体；注释、#[allow] 与运行期断言有删节），
// os/kernel/src/lib.rs:fn build_bootstrap_root_and_enable。
// （DEV_PIECE 是文件级常量 `const DEV_PIECE: u64 = PageSize::MIB_2.bytes();`——2 MiB 分片尺寸，
//   此处随调用序一并展示，非函数体局部定义。）
    let id_flags = PageFlags::kernel_read_write() | PageFlags::EXECUTABLE;
    for range in windows.windows() {
        let raw_start = range.start().0;
        let raw_end = range.end().0;
        let start = raw_start & !(DEV_PIECE - 1);
        let end = raw_end
            .checked_add(DEV_PIECE - 1)
            .expect("boot identity window end overflows u64")
            & !(DEV_PIECE - 1);
        let mut addr = start;
        while addr < end {
            let piece_flags = if identity_piece_is_device(addr, device_windows) {
                PageFlags::kernel_read_write() | PageFlags::DEVICE
            } else {
                id_flags
            };
            match paging.map_huge(VirBytes(addr), PhysBytes(addr),
                                  PageSize::MIB_2, piece_flags) {
                Ok(()) | Err(PageTableError::AlreadyMapped) => {}
                Err(error) => panic!("boot identity map: map_huge failed: {error:?}"),
            }
            addr += DEV_PIECE;
        }
    }

    // Step 2: Kernel high-address mapping. C: pg_mapkernel()
    let kern_virt = layout.virtual_base;
    let kern_phys = layout.physical_base;
    if kern_virt != kern_phys {
        let kern_flags = PageFlags::kernel_read_write() | PageFlags::EXECUTABLE;
        let mut offset = 0u64;
        while offset < layout.size {
            paging.map_huge(VirBytes(kern_virt + offset), PhysBytes(kern_phys + offset),
                            kern_huge, kern_flags)
                .expect("kernel map: map_huge failed — kernel image mismatch");
            offset += kern_huge.bytes();
        }
    }
```

代码里的 `layout` 是 `boot_policy.rs` 的 `KernelLayout`：`virtual_base`/`physical_base`/`size` 分别对应 §4.2 `KernelLoadResult` 的 `kern_virt_base`/`kern_phys_base`/`kern_size`；两者是不同层的值对象，不要按同名读。`kern_huge` 是 `plan_boot_pages` 选出的页尺寸（`policy.page_size()`）。

Step 1 的注释与循环行为按六条交代：前两条是判据，其后四条是配套说明（第六条的分片规则 aarch64 与 riscv64 都适用）：

- 范围是**调用方给出的 boot identity 窗口表**，不是固定的低 4 GiB。窗口来源按通路不同，不能统一措辞：
  - 两条 UEFI 跨镜像通路：shim 自己的 PE image（`LoadedImage.info()`，取不到即 fail-closed 停止）、shim 栈（从当前 SP 向上取整到页、再向下留 4 MiB，最后按 2 MiB 对齐的保守窗口，不是真实栈范围）、可选的 `dumpdtb` 临时缓冲、内核 LMA、root/bump/arena、12 个模块、固件描述符表与设备窗口。
  - U-Boot shim 通路：shim 自身只加一个窗口 `[SHIM_LINK_BASE, UBOOT_SHIM_STACK_TOP)`；它是 ELF 物理链接产物，没有 UEFI `LoadedImage`，栈在 `.stack` 段（`__bss_end` 之后），窗口终点 `UBOOT_SHIM_STACK_TOP` 覆盖到栈顶。内核 LMA、root/bump/arena、模块、平台源与设备窗口仍由 `push_common_boot_windows` 另加，不在这个窗口里。
  - 两个直核通路：内核 LMA、root/bump、模块、平台源、设备窗口，以及**调用者栈窗口**（从当前 SP 向上取整、向下留 4 MiB、按 2 MiB 对齐）。最后一项不能省：直核通路的调用者栈是固件栈或固件给出的栈，不在内核 LMA 窗口内；缺它时 `enable()` 之后第一条栈访问就会在无 IDT/VBAR/stvec 的情况下静默停机。
  - x86_64 的跨镜像路径与测试内核的直核入口调用（`arch_boot_impl`）在各自窗口表末尾额外压入 `(0, 2 MiB)`，供 AP（应用处理器）实模式跳板使用（`AP_STARTUP_PA = 0x5000`；AP 从实模式经该跳板进入内核，跳板页必须在 Step 1 恒等映射）；aarch64/riscv64 走 PSCI/SBI，没有这个窗口。
  每个窗口按 2 MiB 取整，窗口内的设备 piece 置 `DEVICE`。
- 平台描述符窗口按 `PlatformDescSource.len` 扩到 blob 全长：DTB 生产者读 `totalsize`、ACPI 生产者读 RSDP 的 `length`，`push_platform_windows` 用这个跨度建窗口；RSDP source 还会在分页前由 `table_chain_windows` 把根表与到 MADT 为止的表追加为独立窗口。`len == 0`（旧生产者、测试，或新生产者读 blob 头失败）才回到“地址所在的那一个 2 MiB 片”。
- `BootWindows` 的容量是 180 个窗口，编译期 `BOOT_WINDOW_FLOOR` 保证至少容纳 shim/内核/root/bump/arena/模块/平台源（含 ACPI 链）/设备窗口/直核调用者栈/x86 低 2 MiB；`push` 对 `start >= end` 直接 panic，`push_2m` 用 `checked_add`，窗口表写错在组装点就停机。
- 公共窗口类别（内核 LMA、root、可选 bump、模块、平台表、设备窗口）由 `push_common_boot_windows` 一处定义，v1 发送侧只额外加 shim/arena，直核侧不加。
- `BOOT_IDENTITY_MAP_END`（唯一权威在 [`BOOT_IDENTITY_MAP_END`](os/arch/src/lib.rs)）是**VA 上限**（窗口不得越过），不是“铺满 `[0, END)`”的覆盖承诺。
- `[ARCH: boot 最小恒等窗口；跨镜像通路不再铺低 4 GiB]`：4 GiB 全铺是 C 32-bit `pg_identity` 的继承；Rust 只覆盖 boot 期间真正访问的窗口，Direct Map 仍由内核在 Step 4 建立。
- `[ARCH: Step 1 supervisor-only、仅设备窗口 DEVICE；不继承 C 的 USER/PWT/PCD]`：Step 1 的页表项使用 supervisor-only 标志，只对登记设备窗口置 `DEVICE`，不继承 C `pg_identity` 的 `USER` 与 `PWT/PCD` 划法。
- 标志是 `kernel_read_write() | EXECUTABLE`（supervisor-only + 可执行），不是"用户可访问"。三个架构都选 supervisor-only；在 RISC-V Sv39 上这是强制条件：S 模式取指一条 `U=1` 的页被禁止，`sstatus.SUM` 只放宽 supervisor 对用户页的 load/store，取指不受它影响（ISA 语义按 RISC-V 特权规范陈述，不引用源码注释）。x86_64 与 aarch64 不置 USER 是同一设计选择（内核页不给用户态使用），不是取指硬约束：x86_64 的取指限制来自 SMEP，而 C 侧连 SMEP/SMAP 都依赖固件未置位（§2.3）；aarch64 的取指权限由 UXN/PXN 位控制，U/S 位本身不是取指禁令。C 侧口径见 §2.3（`pg_identity` 置 USER 位，`pg_mapkernel` 不置）；Rust 侧的差异是直接不置它。

- 缓存属性是另一处与 C 的差异，两侧的划法不同：C 的 4 MB 上界规则与 `pg_identity` 逐项置 PRESENT 的细节见 §2.3；64 位侧按“登记窗口”划分——登记过的 MMIO 窗口在 Step 1 内按 2MiB 分片置 `DEVICE`（机制见下文“设备窗口分片”一条），未登记的空洞统一可缓存 `id_flags`。这个差异连同它的代价要交代清楚：其一，**前提：未登记空洞在运行期没有访问者**——物理访问只从账本分配的 DRAM 来，会真访问的 MMIO 全部进了登记窗口；这条前提当前没有运行期断言，靠代码审查与平台源登记维持（现行注释按 `map_huge` 的错误集陈述，见后面 `map_huge` 的两类结果）；其二，缓存兜底的削弱被接受——C 的 `PWT|PCD` 也不提供页错误，被不采用的只是“空洞访问不污染缓存”这一层；窗口**外**的地址现在直接未映射，访问会触发页错误，比 C 更早暴露，而窗口**内**未登记的空洞仍是可缓存映射。防线从映射属性换成账本纪律：分配只来自账本、MMIO 只来自登记窗口。

- Step 1 的**设备窗口**清单是 `identity_device_windows()`（aarch64 = 平台 MMIO 基窗；riscv64 直接返回 `minix_arch::kernel_identity_mmio_regions()` 整表，不做筛选，表内只有 PLIC（平台级中断控制器）+ UART（串口）两项；x86 上 `identity_device_windows()` 返回空）。x86 的 LAPIC（本地 APIC）/IO-APIC（I/O APIC）不在 Step 1 置属性；它们由 Step 2c 的高半设备窗口安装，`device_window_flags()` 当前返回 `kernel_read_write() | DEVICE`，`x86_64::paging` 的 `flags_to_pte` 把 `PageFlags::DEVICE` 编码成 `PWT|PCD`（uncached write-through），因此不再依赖固件 MTRR 的正确性（编码即上句 `flags_to_pte` 的 `PWT|PCD`）。这条属性不是只改了编码函数：`device_window_flags()` 返回 `kernel_read_write() | DEVICE` 是 Step 2c 正确性的必要条件；少了 `DEVICE`，Step 2c 安装的就是普通可缓存映射，MMIO 访问在真机上不可靠。当前实现把 `DEVICE` 接进窗口标志并补了断言测试。反向不可恢复：x86 的 `pte_to_flags` 从 `PWT|PCD` 只能还原成 `WRITE_THROUGH|NO_CACHE`，不能还原 `DEVICE`（硬件没有独立 device 位）；要判断一个页是不是设备页，必须查 `device_window_regions()`，不能查 `query()` 的标志。

- Step 1 的 `map_huge(...)` 用 `match` 区分两类结果：`AlreadyMapped` 的完整语义（两类分支各在什么条件下返回）见 §3.4，这里只讲 Step 1 下的可达性。Step 1 的重叠窗口会命中同一 2 MiB 叶：同一片被两个窗口各写一次时，第二次安装看到 `e2` 已 present，三份实现都返回 `AlreadyMapped`（不比较物理地址与标志）；调用方的 `Ok(()) | Err(PageTableError::AlreadyMapped) => {}` 把它当成功吸收，所以这条臂是重叠窗口的常态路径，不是防御性例外。`AlreadyMapped` 也覆盖 1 GiB 叶挡住 2 MiB 安装的情况。**宿主 mock 的判断粒度更细**：`MockPaging::map_huge` 把 2 MiB 展开成 4 KiB 的 `map_range`，目标块内任一页已映射就返回 `AlreadyMapped`；生产实现只判断块叶本身。两者在“目标叶已存在”上同向，差异只在部分覆盖的粒度。其余错误（如 `AllocationFailed`——某块需要新配一级中层页表、而引导 bump 分配器发不出页）立即 `panic!("boot identity map: map_huge failed: …")`。把失败留在建表点而不是拖到 `enable()` 后第一次取指，是为了让现场带 `map_huge failed` 的错误变体与 panic 位置；aarch64 若恰好是 UART 窗口本身没建上，panic 输出可能仍不可见，这是唯一保留的例外。引导期页表分配预算在 UEFI/U-Boot 通路是 `BOOT_PT_BUMP_PAGES = 1024` 页（两个直核面是 `PT_BUMP_PAGES = 256` 页），实际只需几张中层表，正常不会触发。
  **语义补充**：`AlreadyMapped` 指目标槽已有叶（任意尺寸），不是“重复映射”。
- 设备窗口分片对 aarch64 与 riscv64 都适用。Step 1 的**每个 piece 都是 2 MiB**，`identity_piece_is_device(addr, ...)` 决定该 piece 是否置 `DEVICE`；同一窗口表里不存在 1 GiB 叶与 2 MiB 分片混排，因此"先写 1 GiB 后写 2 MiB 覆盖"的互斥问题不成立。Step 2c 是另一条通路（把会从高半访问的固定 MMIO 页装进自举根的窗口集合 `device_window_regions()`），与 Step 1 的窗口表不共享槽位判定。Step 1 的恒等设备窗口清单见上文「设备窗口」条；MMIO 寄存器要求强序访问（不投机、不合并、不重排），普通可缓存映射在 QEMU 上能过、真机上不行；注释同时要求 Step 1 的恒等别名与 Step 2b 的高半别名对同一物理页使用同一套属性（ARM 手册：同一物理页用两种属性映射，结果不可预测）。

Step 2 的守卫 `if kern_virt != kern_phys` 记录在注释里：两基址相等时，Step 1 的窗口已经覆盖内核 LMA 段（Step 2 是它的子集），跳过 Step 2 可以避免同一段地址被二次映射（`map_huge` 返回 `AlreadyMapped`，`expect` 会停住）。为什么 `kern_virt == kern_phys` 时不能照做 Step 2，因果见本节“两处实现约束”；这里只记录守卫形式。

aarch64 上还有一段 Step 2b：把设备 MMIO 窗口按 2 MiB 映射到内核高半（[`MMIO_VA_BASE`](os/libs/minix-platform/src/arch/aarch64.rs:const MMIO_VA_BASE)）。低半那份恒等映射会随第一次 [`switch_address_space`](os/kernel/src/lib.rs:fn switch_address_space) 换掉 TTBR0 而消失，而 TTBR1 钉在自举根上、不参与切换——串口与 GIC（ARM 的通用中断控制器）需要一个高半别名才能在切换之后继续可用（Step 3 末尾的 [`use_high_mmio_window`](os/plat/src/arm64/early_console.rs:fn use_high_mmio_window) 配套它；属性与 Step 1 的恒等别名一致，理由同上一条）。

之后还有一段 Step 2c：把 `device_window_regions()` 里 `bootstrap = true` 的设备窗口装进自举根（x86 的 LAPIC/IO-APIC、riscv 的 PLIC/UART；另有 ACLINT SSWI（软件中断设备）运行期窗口，`bootstrap = false`，DTB 门控，不在 Step 2c 安装）。这些窗口的槽位按 2 MiB 对齐，逐段用 `map_huge` 装成 2 MiB 叶；aarch64 的设备表为空，Step 2c 直接跳过（它不是错误，控制器走系统寄存器、设备走高半别名）。注意 Step 1 用的是上文「设备窗口」条的 `identity_device_windows()`，而 Step 2c 用的 `device_window_regions()` 是另一张表，riscv64 上另含 ACLINT SSWI（`bootstrap = false`），`kernel_identity_mmio_regions()` 不含它，所以不能把两张表当成同一张的两个切片。x86_64 的 `kernel_identity_mmio_regions()` 返回空表（函数文档写明低 VA 表没有生产读者）；LAPIC/IO-APIC 只在 `device_window_regions()` 里，由 Step 2c 安装。

Step 3 的 `enable()` 在 x86-64 上做五件事：

```rust
// 节选（保留与硬件状态顺序相关的行；注释有删节，`asm!` 块按等价的单行写法重排；source-symbol: X86_64Paging::enable），os/arch/src/x86_64/paging.rs:fn enable。
            const MSR_IA32_PAT: u32 = 0x277;
            const PAT0_WB: u64 = 0x6;
            let mut lo: u32;
            let mut hi: u32;
            asm!("rdmsr", in("ecx") MSR_IA32_PAT, out("rax") lo, out("rdx") hi, options(nomem, nostack));
            let pat0: u64 = ((hi as u64) << 32 | lo as u64) & 0xFF;
            assert!(pat0 == PAT0_WB, "IA32_PAT PA0 is not Write-Back (0x6)");
            const MSR_EFER: u32 = 0xC000_0080;
            const EFER_NXE: u64 = 1 << 11;
            let mut efer: u64;
            asm!("rdmsr", in("ecx") MSR_EFER, out("rax") efer, out("rdx") _, options(nostack));
            asm!("wrmsr", in("ecx") MSR_EFER, in("rax") efer | EFER_NXE, in("rdx") 0u64, options(nostack));
            // Switch CR3 to our own root page table.
            asm!("mov cr3, {}", in(reg) self.root_paddr);
            // Ensure WP (Write Protect, CR0 bit 16) is set so the kernel
            // cannot write read-only pages (W^X enforcement). UEFI firmware
            // does not guarantee WP is enabled.
            let mut cr0: u64;
            asm!("mov {}, cr0", out(reg) cr0);
            cr0 |= 1 << 31;
            cr0 |= 1 << 16;
            asm!("mov cr0, {}", in(reg) cr0);
            if cpu_supports_pge() {
                let mut cr4: u64;
                asm!("mov {}, cr4", out(reg) cr4);
                cr4 |= 1 << 7;
                asm!("mov cr4, {}", in(reg) cr4);
            }
```

顺序是：先断言 `IA32_PAT` 的 PA0=0x6（Write-Back）→ 置 `EFER.NXE` → 写 `CR3` → 置 `CR0.PG` 与 `CR0.WP` → 按能力置 `CR4.PGE`。（注意 x86_64 的 UEFI 链进来时固件分页已在运行：这一步实际生效的动作是"换 `CR3` 根"；`CR0.PG` 的置位沿 C 的写法，本仓生产链不会遇到固件未开分页的情形；`NXE` 必须先于任何带 NX 的条目被使用，理由见下一条。）

- `IA32_PAT` 的 PA0 必须在 `enable` 时断言为 Write-Back（`0x6`）：内核不编程 PAT，所有 RAM 叶依赖默认 PA0 编码；固件改写 PAT0 会让普通 WB 映射静默降级。MTRR 变体不在这里检查（QEMU virt 无 MTRR 变体条目，真实硬件按三架构 WB 契约另行核对）。

- `EFER.NXE` 必须最先：`NX` 是页表条目里的最高位（bit 63），它的使能开关在 `EFER` 这个 MSR 的 `NXE` 位（bit 11）上；`EFER.NXE = 0` 时任何带 NX 的页表条目在走表时被视为保留位，触发页错误且错误码 bit3（保留位）为 1。内核的 Direct Map 叶与用户数据/栈叶都带 NX，所以准确的要求是"第一条带 NX 的条目被使用之前必须先置 NXE"（放进 `enable` 即可满足）。注释指出 UEFI 交接时恰好置了它，但这条不变量被当作"我们自己的"，不依赖固件。
- `CR3` 写的是内核自己的根：`build_bootstrap_root_and_enable` 返回前会把根页表物理地址记进内核全局（`set_current_root_phys(root_page)`），后续阶段（如装载 VM 的 ELF 时给同一张表加映射）通过 `Paging::from_active_root` 取回一个句柄。`from_active_root` 与 `new_from_page` 的区别是后者会清零根（`write_bytes(ptr, 0, 512)`），前者不会；两者都带 [`PteChannel`](os/arch/src/arch/paging.rs:enum PteChannel) 参数，声明这次 PTE 访问走哪个写视图（`Identity` 建表早期、`KernelDm`/`VmDm` 分别用于内核与 VM 上下文）。
- `PGE` 与 C 的 `vm_enable_paging` 对应（§2.3 的 `pgeok`）：只在 CPU 支持时置，且必须在 `PG` 之后。

五步与 C 的一一对应及差异，见 01 篇 §4.7 的函数落点对照表（`pg_clear`/`pg_identity`/`pg_mapkernel`/`pg_load`/`vm_enable_paging` 五行），这里不重复。表外还有 Step 2b（aarch64 设备 MMIO 窗口的高半别名）与 Step 2c（x86/riscv 设备窗口装入自举根）——C 没有对应物：x86 的串口是端口 I/O，ARM 侧是纯 MMIO、必须走内存映射；LAPIC/IO-APIC 与 PLIC/UART 在启动期就要经固定高半 VA 访问。

**两处实现约束**：恒等窗口覆盖 loader 代码与栈所在页；`kern_virt == kern_phys` 时 Step 2 的守卫 `if kern_virt != kern_phys` 直接跳过（Step 1 已覆盖同一范围，Step 2 会命中 `AlreadyMapped` 并在 `expect` 处停住）。



**入口栈对齐与 SSE**：i386 的入口栈只保证 4 字节对齐，且入口不保存 SSE 状态；Rust 侧不继承它：三个内核镜像的引导栈顶由链接脚本的 `. = ALIGN(16)` 保证 16 字节对齐；x86_64 的入口 asm 另显式 `and rsp, -16`；`jump_to_kmain` 的 asm 内，x86_64 与 aarch64 再对齐一次（x86_64 另按 psABI 做 `sub rsp, 8` 调整），riscv64 没有对齐指令、依赖 `kern_stack_top` 已由 `boot_validate_and_prepare` 预检保证对齐。x86_64 内核镜像以 `x86_64-unknown-none` 构建，该目标默认不启用 SSE/SSE2（`rustc --print cfg` 只给出 `fxsr`）；boot-shim 的 `x86_64-unknown-uefi` 目标另在 `os/.cargo/config.toml` 显式加了 `-C target-feature=-sse,-sse2,-mmx`，两条通路的取舍分开记。

### 4.4 三架构的成对跳转

trait 的三份实现做同一件事，指令不同。x86_64 全文（`higher_half.rs` 的 [`struct X86_64HigherHalf`](os/kernel/src/arch/x86_64/higher_half.rs:struct X86_64HigherHalf)）：

```rust
/* 节选（保留签名与 asm 块；论证见 §3.7；注释有删节），os/kernel/src/arch/x86_64/higher_half.rs。 */
impl HigherHalf for X86_64HigherHalf {
    unsafe fn jump_to_kmain(kinfo: &KernelInfo) -> ! {
        let stack_top = kinfo.kern_stack_top();
        unsafe {
            core::arch::asm!(
                "mov rsp, {stktop}",
                "and rsp, -16",
                "xor rbp, rbp",
                "push 0",
                "sub rsp, 8",
                "call {kmain}",
                stktop = in(reg) stack_top.0,
                kmain = sym kmain,
                in("rdi") kinfo,
                options(noreturn)
            );
        }
    }
}
```

六条对四行（§2.4 摘录的 C 版本是四行，这里六条），逐条对应：`mov rsp` ↔ `mov %esp`；`push 0` ↔ `push $0`；`call {kmain}` ↔ `call kmain`；C 的 `push %eax` 由 `in("rdi") kinfo` 的寄存器绑定承担（不在 asm 指令里）；多出来的三条各有理由。`and rsp, -16` 把栈对齐到 16 字节——C 的 `head.S` 里没有对应（x86-32 的 4 字节栈不需要 16 字节对齐）。`xor rbp, rbp` 对应 `head.S` 入口段的 `mov $0, %ebp`（不在 §2.4 摘录的四行里）——差别只在位置与保存槽：C 在换栈前清零，`pre_init` 返回时把 callee-saved 的 EBP 恢复成 0，`kmain` 的保存槽因此也是 0；Rust 在换栈后清零，且生产 `kmain` 不保存 `%rbp`，回溯链从 `kmain` 内直接读到 0。两侧都在 0 处终止。`sub rsp, 8` 是 x86-64 的 psABI 垫片，推导见 §3.7。`push 0` 仍是初始栈的终止槽（C 注释 `Terminate stack`），不在帧指针链上。`kmain = sym kmain` 让汇编器把 `{kmain}` 换成符号名，`call` 的位移由链接期决定；`in("rdi") kinfo` 把启动信息指针绑到 System V 的第一个参数寄存器上。

aarch64 的对齐与跳转（`higher_half.rs` 的 [`struct AArch64HigherHalf`](os/kernel/src/arch/aarch64/higher_half.rs:struct AArch64HigherHalf)）：

```rust
/* 节选（仅保留 asm 块；注释未摘录），os/kernel/src/arch/aarch64/higher_half.rs。 */
            core::arch::asm!(
                "mov sp, {stktop}",
                "mov x1, #-16",
                "mov x2, sp",
                "and x2, x2, x1",
                "mov sp, x2",
                "mov x29, #0",
                "isb",                      // defensive barrier; enable() already synchronized TTBR/SCTLR
                "ldr x1, ={kmain}",
                "br x1",
                stktop = in(reg) stack_top.0,
                kmain = sym kmain,
                in("x0") kinfo,
                options(noreturn)
            );
```

- 对齐用了四条指令：aarch64 不允许 SP 作为 `and` 的目的寄存器，所以经 `x2` 中转。这是"同一个语义在不同指令集里的指令条数不同"的一个实例。
- `isb` 的位置在 `br` 之前，作为防御性屏障；`enable()` 内部已经对 TTBR/SCTLR 的写入执行过 `dsb sy; isb`，所以它不是这些写入可见性的唯一来源；它在跳转序列里是防御性保留（见本节末三条实现约束的第二条）。
- `ldr x1, ={kmain}` 加 `br x1`：相对分支不能改变执行视图，低地址执行时 `b`/`bl` 会落到镜像的低地址副本，所以必须从字面量池取链接期绝对值再寄存器跳转；`ldr` 读出的值绝对、literal 的读取位置 PC 相对，这在低地址视图里仍然给出正确的高半目标（逐项对照见下表“取入口地址”行，与 §2.4 的 ARM32 `ldr`+`bx` 同一手法）。

riscv64 多一件事（`higher_half.rs` 的 [`struct Riscv64HigherHalf`](os/kernel/src/arch/riscv64/higher_half.rs:struct Riscv64HigherHalf)）：

```rust
/* 节选（仅保留 delta 计算与 asm 块；注释段未摘录），os/kernel/src/arch/riscv64/higher_half.rs。 */
        let delta = kinfo
            .report.kern_virt_base
            .0
            .checked_sub(kinfo.report.kern_phys_base.0)
            .expect("higher_half: kern_virt_base must be >= kern_phys_base");
        let kvirt = kinfo.report.kern_virt_base.0;
        unsafe {
            core::arch::asm!(
                "mv sp, {stktop}",
                "li s0, 0",
                "fence.i",
                "auipc t3, 0",
                "la t1, {kmain}",
                "bltu t3, t4, 3f",
                "jalr x0, t1, 0",
                "3:",
                "add t1, t1, t2",
                "jalr x0, t1, 0",
                stktop = in(reg) stack_top.0,
                in("t2") delta,
                in("t4") kvirt,
                kmain = sym kmain,
                in("a0") kinfo,
                options(noreturn)
            );
        }
```

- `delta = kern_virt_base - kern_phys_base` 与 `kvirt = kern_virt_base` 在跳转前算出来，分别用 `in("t2")`/`in("t4")` 传进 asm。
- `auipc t3, 0` 把当前 PC 读进 `t3`；`bltu t3, t4, 3f` 比较当前 PC 与 `kern_virt_base`：低于它（direct leg，物理视图）跳到标号 `3`，执行 `add t1, t1, t2` 再加 `delta`；不低于它（resume leg，shim 已跳到高半）直接 `jalr`，不再加 `delta`。标号 `3` 之后是第二条 `jalr`。这就是“同一段 asm 服务两条通路”的实现。
- `la t1, {kmain}` 在 `-mcmodel=medany` 下展开为 `auipc` 加 `addi`，是一个 PC 相对取址：它算出的值是“链接期位移 + 当前 PC”。direct leg 的当前 PC 在物理视图，所以取到低物理地址；resume leg 的当前 PC 已在高半，取到的就是真值。
- `fence.i` 同步指令缓存与此前的存储；`jalr x0, t1, 0` 的 `rd=x0` 显式丢弃返回地址（x86 的 `call` 会压返回地址；x86 的 `push 0` 是终止槽，不是返回地址；aarch64 的 `br` 不写返回地址）。asm 块不改动 a0（`in("a0")` 载着 `kinfo`，须保留到 `kmain`），也不使用 a6/a7（SBI 调用约定占用的寄存器）——源码注释用 "Do NOT use a0/a7/a6 inside this asm block!" 写明这条约束。

`delta` 要存在的原因，是"链接地址"与"执行地址"之间可能有一个固定的差。§2.4 给出的判据是：PC 相对取址要求调用点的执行地址等于它的链接地址。当前 riscv64 有两条通路（下表前两行；第三行是 aarch64 对照），正好一条满足、一条不满足：

| 形态 | 镜像被装到 | CPU 从哪个地址执行 | PC 相对取址的目标落在 |
|---|---|---|---|
| direct leg（RISC-V 自引导） | PA = VMA − delta | 低地址（PA） | 符号的低物理地址，需要加上 `delta` 才是高半地址 |
| resume leg（v1 接收，shim 已建根并跳到高半） | PA = VMA − delta | 高地址（VMA） | 符号的高半地址，不能再加 `delta` |
| aarch64 跨镜像/高半视图 | PA = VMA − delta | 高地址（VMA） | 符号的高半地址（`ldr` 的 literal 值） |

若直接 `jalr` 到 `la` 取到的地址，PC 会留在低半；direct leg 在标号 3 先加 `delta` 再 `jalr`，所以 PC 落在高半。resume leg 里 shim 已经跳到高半，`la` 取到的就是真值，不能再加 `delta`。`checked_sub` 与 `expect` 是给这条算式加的前提检查：`kern_virt_base >= kern_phys_base` 不成立时在启动期报错，而不是在 release 构建下静默回绕成一个错的 `delta`。

| 步骤 | x86_64 | aarch64 | riscv64 |
|---|---|---|---|
| 切栈 | `mov rsp, {stktop}` | `mov sp, {stktop}` | `mv sp, {stktop}` |
| 栈对齐 16 字节 | `and rsp, -16` | `mov x1,#-16` / `mov x2,sp` / `and x2,x2,x1` / `mov sp,x2` | —（依赖 `kern_stack_top` 已对齐） |
| 终止槽 / psABI 垫片 | `push 0`；`sub rsp, 8` | —（`br` 不压返回地址） | —（`jalr x0` 不写返回地址） |
| 清帧指针 | `xor rbp, rbp` | `mov x29, #0` | `li s0, 0` |
| 取入口地址 | `call` 的相对位移 | `ldr x1, ={kmain}`（字面量池） | `la t1, {kmain}`（PC 相对）；`auipc/bltu` 决定是否加 `delta` |
| 屏障 | 无 | `isb` | `fence.i` |
| 跳转 | `call {kmain}` | `br x1` | `jalr x0, t1, 0`（两条：直接跳 / 加 delta 后跳） |
| 参数寄存器 | `rdi` | `x0` | `a0` |

表注：三者不是一句“绝对 vs 相对”能概括的——`call` 要求调用点的执行地址等于链接地址；`ldr` 的 literal 读取是 PC 相对的，但同一镜像内 literal 与代码一起摆放、读出的是链接期绝对值；`la` 也是 PC 相对，direct leg 不满足前提，才需要 `auipc/bltu` 显式补 `delta`。

除上面两条通路外，还有一种执行形态：x86_64/aarch64 的内联测试载体——内核代码与 boot-shim 一起在低地址执行，符号值与执行地址之间没有平移差，相对取址与绝对取值都落在同一个视图里；"PC 在高半"不是这条形态的判据。riscv64 测试载体不是这种：它们直接调 `arch_boot`，其中低装高进的一类仍按 direct leg 加 `delta`，VMA=LMA 平铺的一类 `delta` 为零、PC 同址（§5.3、§3.1）。

**三条实现约束**：riscv64 direct leg 在标号 3 先 `add delta` 再 `jalr`；aarch64 的 `isb` 是防御性屏障；三架构都清零帧指针以给回溯一个确定的终点。

### 4.5 从装载到 `kmain` 的完整路径

把 §4.2 的装载与 §4.4 的跳转接起来，按四种入口/执行形态展开（v1 send/receive、riscv64 自引导、测试载体、aarch64 direct-core），分岔点在"谁执行装载、谁建根"。这四种形态分属两条入口：A 属跨镜像接收链，B/C 属直核自引导链，测试载体不是生产入口（x86_64/aarch64 为 inline，riscv64 直接调 `arch_boot`）。归类换算：01 篇 §3.6 的五条生产通路是三条 v1 发送通路（x86_64 UEFI、aarch64 UEFI、riscv64 U-Boot shim）与 riscv64 自引导、aarch64 direct-core 各一条，测试载体不计入生产通路：

```text
生产路径 A（v1 send/receive：UEFI x86_64/aarch64、riscv64 U-Boot）
  固件 → boot-shim main → prepare_and_enter_kernel_image / prepare_boot
        → minix_elf 解析 → 按 p_paddr 写段体、清零 BSS
        → 读 12 个模块 → 组 BootReport<'_>（v1 交接载荷）→ 写 v1 arena 的信封与 modules/platform/param 分区
        → ExitBootServices 配对循环（同时写 memmap/reserved/sources；U-Boot 通路无 EBS，六分区在 `prepare_boot` 后一次写完）→ enter_kernel_image_v1（建 bootstrap 根、补运行期字段）
        → 独立镜像 _start（清 .bss、立栈）→ rust_image_main
        → arch_boot_resume_v1 → resume_additive（记录活动根、落 .bss、建 DM）
        → HigherHalf::jump_to_kmain

生产路径 B（riscv64 自引导）
  OpenSBI → 镜像 _start（清 .bss、立栈）→ rust_image_main
        → bootface：读 a1 的 DTB → 解 memmap → 读模块表 → 模块字节搬进 bump 页
        → 组 BootReport<'_> → minix_kernel::arch_boot
        → arch_boot_finish（校验 → arch_boot_impl（策略/Step 1 恒等 → Step 2 高半 → 设备窗口（Step 2c；aarch64 另有 Step 2b）→ Step 3 开分页 → Step 4 DM）→ HigherHalf::jump_to_kmain）

测试路径（载体）
  x86_64/aarch64 测试载体（inline）→ UEFI helpers → arch_boot（进程内）→ arch_boot_finish → arch_boot_impl → HigherHalf::jump_to_kmain
  riscv64 测试载体（直调）→ 直接 arch_boot（同一 arch_boot_impl；低装高进按 direct leg 加 delta，VMA=LMA 平铺 delta 为零、PC 同址）

生产路径 C（aarch64 direct-core）
  bootface_a64 → arch_boot（内部走 arch_boot_finish → arch_boot_impl）→ HigherHalf::jump_to_kmain
```

交接形态的分岔（v1 send/receive、aarch64 跨镜像跳转、riscv64 自引导、测试/直核）在 `01-boot-shim-bootstrap.md` §3.6 已逐条给出，本节只把装载、建根、跳转三步接起来。注意“aarch64 跨镜像”是 v1 内部的一次绝对跳转，不是独立的装载路径；aarch64 UEFI 的装载路径仍是 v1 send/receive。

§3.1 的登记表是权威，本节只把装载、建根、跳转三步接起来，不重复按形态列表。

> aarch64 direct-core 的“低地址进入”来自固件按装载地址平移入口地址的装载行为，不在本仓链接脚本里；可用 QEMU `-d in_asm` 的第一条记录核对 `_start` 的入口 PC。

自引导路径的正文在 `bootface_common.rs` 的 [`fn run_self_boot`](os/kernel-image/src/bootface_common.rs:fn run_self_boot)：从 DTB 解出 memmap、按模块表装载 12 个模块、构造发送侧 `BootReport` 这三步都在它里面，之后才调用内核的启动入口（`bootface.rs`/`bootface_a64.rs` 只传本架构常量与入口参数）：

```rust
/* 节选（保留 BootReport 构造、发送侧 strict 与 arch_boot 调用；省略号处为 DTB 解析、模块表、模块装载），os/kernel-image/src/bootface_common.rs:fn run_self_boot。 */
    let report = storage.report(
        VirBytes(params.kern_virt_base),
        PhysBytes(params.kern_phys_base),
        KERN_SIZE,
    );
    report.validate_requiring_sources(minix_boot::RamAuthority::DTB);
    ...
    say("  calling arch_boot (validate gate)\n");
    minix_kernel::arch_boot(&report, minix_boot::RamAuthority::DTB, root_page)
```

两个基址与跨距是常量（`KERN_VIRT_BASE`、`KERN_PHYS_BASE`、`KERN_SIZE`；riscv64 基址对 `riscv64.ld`、aarch64 基址对 `aarch64.ld`，跨距共用 `bootface_common::KERN_SIZE`，L9 对账），发送侧只构造 `BootReport<'_>` 借用视图（[`fn report`](os/libs/minix-boot/src/boot_storage.rs:fn report)），接收侧在 `arch_boot_finish` 里落 `.bss` 后构造唯一 `KernelInfo`；`reserved` 是 `DtbMemoryMap::new(&fdt, fw_end)` 裁剪出的非传统内存（riscv64 传 `KERN_PHYS_BASE`，aarch64 传 0），`param_buf` 是 `/chosen/bootargs` 经 `normalize_param_buf` 规范化后的字节。两个自引导面收成薄壳：`bootface.rs` 与 `bootface_a64.rs` 只保留本架构常量、入口横幅与各自的 console 实现，DTB 校验、memmap 收集、表地址校验、bump 取页、模块摆放、平台源、参数缓冲、`BootReport` 组装与 `arch_boot` 调用全部走 `bootface_common` 的 [`fn run_self_boot`](os/kernel-image/src/bootface_common.rs:fn run_self_boot)。自引导镜像的早期代码在物理视图下靠 PC 相对寻址自洽（`la` 算出的值与当前 PC 同侧），只有最后跳 `kmain` 需要按 direct leg 加视图差值 `delta`（§4.4）。

模块字节仍由 [`fn place_modules`](os/kernel-image/src/bootface_common.rs:fn place_modules) 搬运：源字节直接拷进 bump 页；不做整页清零，只把文件字节之后的尾部余量清零，名字槽从定长字节池拷进一页物理名字池——模块名以胖指针（`&str` 是"指针 + 长度"两个机器字，与单个地址不同）形式交给内核，指针必须指向物理视图可达的字节（这段的视图约束写在 `bootface.rs` 的模块文档里）。

自引导路径与 v1 路径的分界写在 `bootface.rs` 的模块文档里：自引导镜像**不重拷自己的段**。v1 的 boot-shim 会把 `kernel.elf` 的段拷进物理内存并清 NOBITS；自引导镜像已经在运行，同样的动作会覆盖正在执行的代码与栈。它只搬**模块**，自己的段不动，`.bss` 清理由入口汇编完成（BSS 清零的分工见 §4.2；三形态登记见 §3.1）。

两条生产路径在 `kmain` 处合流，但不在 `arch_boot_impl`：v1 接收走 `arch_boot_resume_v1` → `resume_after_v1_decode` → `resume_additive`（记录活动根、落 `.bss`、建 DM），direct 走 `arch_boot_impl`（Step 1 恒等 → Step 2 高半 → Step 2b/2c 设备窗口 → Step 3 开分页 → Step 4 DM）。两条路径在跳转前都把 `KernelInfo` 落进 `.bss` 副本，跳转时消费的是副本地址。副本落地的原因有两条：**载荷存活**——发送侧存储不保证在交接后继续有效（直接面是启动栈上的 `BootStorage`，v1 面是 boot-shim 侧存储；`arch_boot_resume_v1` 已把六块载荷解码进本镜像 `.bss`），落进 `.bss` 才获得全运行期生命周期（落地区与一次性守卫见 [`fn store_kernel_info`](os/kernel/src/lib.rs:fn store_kernel_info)）；**交接路径**——接收侧先落 `.bss`、再由 `resume_additive`（直核面是 `arch_boot_finish`）把同一副本地址交给 `jump_to_kmain`；生产 `kmain` 用地址别名断言（接受 `.bss` 副本的高半或物理视图别名），字段读取走全局副本（01 篇 §4.5）。

跳转完成时系统处在什么状态、下一件必须做的事是什么，可以用一张状态表收束（下表描述的是当前 Rust 实现的状态，C 时代的对照见 §4.6）：

| 项 | 跳转完成时的值 | 依据 |
|---|---|---|
| 程序计数器 | v1 send/receive 与 aarch64 跨镜像：`kmain` 的高半 VMA；aarch64 direct-core：高半 VMA（`ldr` 取绝对值跳）；riscv64 自引导 direct leg：加 `delta` 后的高半 VMA；测试载体：x86_64/aarch64 低地址；riscv64 低装高进载体为高半 VMA，VMA=LMA 平铺载体 PC 同址（`delta` 为零）（§4.4/§4.5） | [`trait HigherHalf`](os/kernel/src/boot/higher_half.rs:trait HigherHalf) 的三份实现 |
| 栈指针 | x86_64：入口 RSP = stack_top − 24（8 mod 16，System V）；aarch64/riscv64：入口 SP = stack_top（16 字节对齐，AAPCS64/RISC-V ABI）；帧指针为 0 | 载体侧行为判据的唯一权威是 [`kmain_verify`](os/kernel/src/lib.rs:fn kmain_verify) 的入口 SP/PC/FP 检查（见 §5.3）；生产路径由 `boot_validate_and_prepare` 预检 |
| 分页 | 已启用；恒等映射与内核高半映射并存；Direct Map 覆盖已建立；设备窗口（Step 2b aarch64 高半别名、Step 2c 设备窗口）已建立 | v1：shim 的 `build_bootstrap_root_and_enable` + 接收侧 [`fn establish_boot_dm`](os/kernel/src/dm_coverage.rs:fn establish_boot_dm)（在活动根上建 Direct Map 覆盖）；direct：`arch_boot_impl` 的 Step 1–4 与 2b/2c |
| 保护结构 | **未建立**：`kmain` 的早期阶段（即 03 篇阶段 A／校验与信息收存段）只做校验与信息收存，不安装保护结构；保护结构 `init_protection`（GDT/TSS 或 VBAR_EL1/stvec）是保护结构安装段的第一条动作——在那之前任何异常都无法处理 | [`fn init_protection`](os/kernel/src/lib.rs:fn init_protection) 的文档注释（`without valid GDT/TSS … any exception will cause an unrecoverable triple fault`；同一注释里的 `very first` 指安装动作的次序，不是 `kmain` 的第一条语句） |
| 中断 | 未接管；时钟与中断控制器在保护结构之后初始化（`kmain` 的 03 篇阶段 B／cstart 里 `init_protection` 在前、`init_clock_and_interrupts` 在后） | [`fn init_protection`](os/kernel/src/lib.rs:fn init_protection)、[`fn init_clock_and_interrupts`](os/kernel/src/lib.rs:fn init_clock_and_interrupts)；`init_protection` 细节属 `03-kmain-cstart.md`，`init_clock_and_interrupts` 细节属 `05-clock-interrupt-init.md` |

也就是说，这一篇结束时 CPU 已经站在内核自己的地址空间与自己的栈上，但还没有任何"出事能被接住"的设施。状态表到此收束主线；§4.5.1 补入口寄存器与构建产物，验证与诊断见 §5、§6（下一篇从 `kmain` 的第一条指令开始：先校验与收存启动信息，再由 `init_protection` 装上保护结构；范围归属见 §1.3）。

#### 4.5.1 跨镜像交接与直核自引导

三架构按“架构 × 链”五行并列。分道代码在 `os/kernel-image/src/main.rs` 的 `rust_image_main`——注意不是 boot-shim 的 `main.rs`（那个文件的入口骨架在 01 篇的 4.1 节引过，分道臂不在其中）——本节给出 aarch64 与 riscv64 的分道代码；x86_64 的入口臂见末段与 01 篇。先从 aarch64 的接收面看起：

```rust
// 代码引用（保留两个 cfg 臂的完整分道；注释节选），os/kernel-image/src/main.rs:fn rust_image_main（aarch64，按交付形态分特性）。
// 磁盘镜像产物（fw-aarch64-uefi-recv）：boot-shim 建表、开分页，然后把 v1 arena 的
// 物理地址留在 x0 上绝对跳进本镜像的高半 `_start`。
#[cfg(all(target_arch = "aarch64", feature = "fw-aarch64-uefi-recv"))]
fn rust_image_main(arena_pa: usize) -> ! {
    let _kernel_entry: usize = black_box(KERNEL_ENTRY_ANCHOR as usize);
    if arena_pa == 0 {
        early_console::write_str(
            "### minix-rs kernel-image: no handoff arena (x0 == 0), halting\n",
        );
        return halt();
    }
    early_console::use_high_mmio_window();
    early_console::write_str(
        "### minix-rs kernel-image: resuming high-half boot (handoff v1 arena)\n",
    );
    minix_kernel::arch_boot_resume_v1(arena_pa as u64)
}

// 直核产物（fw-aarch64-none）：QEMU `-kernel` 不给交接 arena，本镜像自己自举。
#[cfg(all(target_arch = "aarch64", not(feature = "fw-aarch64-uefi-recv")))]
fn rust_image_main(_arena_pa: usize) -> ! {
    let _kernel_entry: usize = black_box(KERNEL_ENTRY_ANCHOR as usize);
    bootface_a64::bootface_a64()
}
```

（`bootface_a64()` 的返回类型是 `!`——自引导面正常不会返回。接收臂里的 `arena_pa == 0` 只作诚实停机；直核形态是另一个构建产物，判据在编译期就定了。）

riscv64 的 U-Boot 接收镜像由 `enter_kernel_image_v1` 跳入，`a0` 递来 v1 arena 的物理地址；接收臂做同一套 v1 解码与加性恢复，不重建 shim 已激活的根表。

```rust
// 代码引用（保留两个 cfg 臂的完整分道；注释节选），os/kernel-image/src/main.rs:fn rust_image_main（riscv64，按交付形态分特性）。
#[cfg(all(target_arch = "riscv64", not(feature = "fw-riscv64-uboot")))]
fn rust_image_main(boot_hart: u64, dtb_phys: u64) -> ! {
    bootface::bootface(boot_hart, dtb_phys)
}

#[cfg(all(target_arch = "riscv64", feature = "fw-riscv64-uboot"))]
fn rust_image_main(arena_pa: usize) -> ! {
    if arena_pa == 0 {
        early_console::write_str(
            "### minix-rs kernel-image: no handoff arena (a0 == 0), halting\n",
        );
        halt();
    }
    let _kernel_entry: usize = core::hint::black_box(KERNEL_ENTRY_ANCHOR as usize);
    early_console::write_str(
        "### minix-rs kernel-image: resuming high-half boot (handoff v1 arena, riscv64)\n",
    );
    minix_kernel::arch_boot_resume_v1(arena_pa as u64)
}
```

| 架构 | 谁建根表 | 谁开分页 | 交接值 | 内核入口 |
|---|---|---|---|---|
| x86_64 | boot-shim | boot-shim（`enter_kernel_image_v1` 内的 `enable`） | v1 交接结构（`BootHandoffV1`）arena 物理地址（入口寄存器见 01 篇的 4.1 节） | 独立镜像高半 `_start` |
| aarch64（UEFI 链） | boot-shim | boot-shim（`enter_kernel_image_v1` 内的 `enable`） | v1 交接结构（`BootHandoffV1`）arena 物理地址 | 独立镜像高半 `_start` |
| aarch64（直核） | 内核镜像自身（[`bootface_a64`](<os/kernel-image/src/bootface_a64.rs:fn bootface_a64>)） | 内核镜像自身（`arch_boot` → `enable`） | 无入参；UEFI 接收产物的 `x0 == 0` 只作诚实停机；DTB 从 RAM 基址固定位置读 | 独立镜像 `_start` |
| riscv64（`-kernel` 直核） | 内核镜像自身（`bootface`） | 内核镜像自身（`arch_boot` → `enable`） | `a0`=hartid、`a1`=DTB；表址只从 DTB `/chosen` 的 `opensbi,boot-file-table` 属性取 | 独立镜像 `_start` |
| riscv64（U-Boot 一族 / shim 生产通路） | `riscv64-uboot-shim` | shim（`enter_kernel_image_v1` 内的 `enable`） | v1 交接结构（`BootHandoffV1`）arena 物理地址 | 独立镜像高半 `_start` |

（表的行按架构 × 链列；每条通路的计数与协议段换算以 01 篇的 3.6 节为唯一权威，本节不另立计数。）

aarch64 直核面的模块来源是 `BootFileTable`（引导文件表，即 `opensbi,boot-file-table` 属性指向的那张表），表址只有 DTB `/chosen` 的 `opensbi,boot-file-table` 属性一条通道（由 `run_self_boot` 的 DTB 解析给出，与 riscv64 直核面同名属性；读取模块表复用 `opensbi_helpers`——01 篇的 §3.2 断言落点）。

"四种协议段/交接面"是 01 篇的 3.6 节对账按**协议两段 + 直核两类**的切分（v1 send / v1 receive / riscv64 自引导 / aarch64 direct-core）；通路的计数与换算以 01 篇 §3.6 为唯一权威，本节不另立计数。这些通路有两个收敛点，按通路各归其一：走 `arch_boot` 的家族（三个 cfg 分支，含 x86_64/aarch64 内联测试载体）收敛在 [`arch_boot_finish`](<os/kernel/src/lib.rs:fn arch_boot_finish>)——`arch_boot_impl` 建表后经它跳 `kmain`；跨镜像三通路收敛在 `arch_boot_resume_v1`——三架构都先经各自 `#[cfg]` 的 `resume_after_v1_decode` 壳（aarch64 那份带两行路标，把 `Some((…))` 直接传给 `resume_additive`），三者在调用序合并后都委托到泛型体 `resume_additive`（validate/落 KernelInfo/记录根/establish DM 的同一组加性阶段在其体内），最后落到同一个 `jump_to_kmain`。发送侧没有"收敛到 arch_boot"——它的终点是跳独立镜像的入口指令：aarch64 用 `br {entry}`、riscv64 用 `jr {entry}`、x86_64 用一段 global-asm stub：它的两个 SysV 实参是 `(entry, arena_pa)`——`rdi` 收 entry、`rsi` 收 arena——stub 内 `mov rbx, rsi; mov rax, rdi; cli; cld; jmp rax`，所以接收侧看到的仍是 `rbx` = arena。x86 的完整 stub 就是上面这一段；入口寄存器表见 01 篇的 4.1 节。`arch_boot_resume_v1` 里的 `resume_boot_pt_alloc` 只是 `BootAlloc::resume` 的转发（01 篇的 4.6 节的两种进入方式之一），注册不发生在它里面。

`enter_kernel_image_v1` 里跳转前的准备（建根、读游标、补运行期字段）与跳转写法（见本节上段）——01 篇的 4.1 节给出入口寄存器表。这里补一条与"谁建根"有关的约束：跨镜像路径下，`build_bootstrap_root_and_enable` 被 boot-shim 调用一次、生成的表**已经激活**；接收侧必须避免二次建表（§3.6/§3.8 已给后果），而 `bootface` 路径下建表发生在内核镜像自身，`arch_boot` 走的是常规 Step 1–4。

两处实现现状：

- x86_64 的独立镜像入口已实现（接线状态见 01 篇的 3.1.1 节）：`rust_image_main(arena_pa)` 的 arena 基址来自 `_start` trampoline 转进 `rdi` 的 `rbx`，随后调用 `arch_boot_resume_v1`；`_start` trampoline 按源码次序执行 `cli`、`cld`、清 `.bss`（只碰 rdi/rcx）、设栈、把入口寄存器转进 SysV 第一参数 `rdi`、再 `call rust_image_main`。内核镜像的产出与布局校验仍由 `check-layout.sh` 的 L0–L10 守住。
- riscv64 在 QEMU `-kernel` 直核场景下镜像按物理基址视图执行；代码按 `-mcmodel=medany` 编译，取址是 PC 相对的（§4.4）。"两基址相等"发生在哪类产物，按下表分清；生产链（`bootface` + 文件系统 + 高半链接）与 U-Boot 链接布局是另一套。

  | 产物 | 链接形态 | 两基址关系 | Step 2 守卫走向 |
  |---|---|---|---|
  | 部分 QEMU 直核测试内核（如 `test-paging-enable-riscv64`） | 单地址脚本 VMA=LMA 平铺 | 相等 | 相等即跳过 Step 2 |
  | riscv64 `test-higher-half` 载体 | 单地址脚本低装高进（§5.3） | 不等，`delta` 非零 | 不走相等守卫 |
  | 生产 riscv64 直核镜像 | `riscv64.ld` 高半 VMA | 不等 | 走正常分支 |
  | U-Boot 接收镜像（`fw-riscv64-uboot`） | `riscv64.ld` 高半 VMA | 不等 | shim 为它建根时走正常分支（镜像自身不执行 Step 2） |
  | riscv64 U-Boot shim | `os/boot-shim/riscv64-uboot.ld` 的 VMA=LMA | 相等 | shim 建根，不属于内核 Step 2 守卫 |

  U-Boot 链的接收镜像与直核镜像共用同一份 `riscv64.ld`，差别只在入口分道特性与交给它的第一个参数。

  复算命令：`grep -n 'KERNEL_VIRT_BASE\|KERNEL_PHYS_BASE\|ENTRY' os/kernel-image/*.ld`（三份脚本各命中若干行；这里只摘 riscv64 的三个值：`KERNEL_VIRT_BASE = 0xFFFFFFC000000000`、`KERNEL_PHYS_BASE = 0x80200000`、`ENTRY(_start)`）。

三个架构按**交付形态分构建产物**：aarch64 的磁盘镜像产物（`fw-aarch64-uefi-recv`）只编 v1 接收臂、直核产物（`fw-aarch64-none`）只编自引导臂，磁盘镜像产物里的 `arena_pa == 0` 只作诚实停机；riscv64 的 `fw-riscv64-uboot` 接收镜像同理（`a0` 为零只作诚实停机），直核产物只编 `bootface`。x86_64 没有直核面，接收臂的 `arena_pa` 为零只作诚实停机。riscv64 的直核入口（`rust_image_main(boot_hart, dtb_phys)`）没有"交接指针"入参：直核场景只给 hartid 与 DTB，表址从 DTB `/chosen` 取。构建形态的落点见本节「架构 × 链」表；aarch64 退回内联的对照在 01 篇的 3.6 节。

### 4.6 与 Minix3 C 的对照

C 侧启动顺序为 [`multiboot_init`](minix3/minix/kernel/arch/i386/head.S) → [`pre_init`](minix3/minix/kernel/arch/i386/pre_init.c) → `kmain`；`pre_init` 里映射先于开分页。

按阶段对照（装载→建根→开分页→换栈跳转→kmain）：

| 阶段 | x86_64 | aarch64 | riscv64 | C 侧 | 不变量 |
|---|---|---|---|---|---|
| 装载 | boot-shim 按 `p_paddr` 写段体 | boot-shim 按 `p_paddr` 写段体 | 引导器或 boot-shim 按 `p_paddr` 写段体 | `loadfile` 按 `p_paddr` 写 | J1 |
| 建根 | shim 建 bootstrap 根；直核无 | shim 或直核建根 | shim 或直核建根 | `pg_identity` + `pg_mapkernel` | J2/J3 |
| 开分页 | `enable` | `enable` | `enable` | `pg_load` + `vm_enable_paging` | J3 |
| 换栈跳转 | `HigherHalf` 实现 | `HigherHalf` 实现 | `HigherHalf` 实现 | `head.S` 换栈并 `call kmain` | J4 |
| kmain | 高半 VMA | 高半 VMA | 高半 VMA（direct leg 加 delta） | `kmain` | J4（生产路径；测试载体见 §4.5） |

| C 侧的机制 | Rust 侧落点 | 处置 | 差异原因 |
|---|---|---|---|
| `AT()` 表达式给出 LMA，装载器按 `p_paddr` 写段体（§2.1） | `os/kernel-image/*.ld` 的 `AT()` + [`fn load_segments_into_phys_memory`](os/boot-shim/src/loader.rs:fn load_segments_into_phys_memory) | 保留（形态） | 装载者从 GRUB 换成 boot-shim 或引导器（U-Boot；OpenSBI 只提供 SBI，不摆放镜像），表达式与读法不变 |
| `objcopy --prefix-symbols` + `unpaged_*.o` 两段式布局（§2.2A） | 无对应物：内核镜像只有高半一段，引导侧代码在 boot-shim 或入口汇编里 | 淘汰 | 分页开启前的主体在 boot-shim（v1 建根）或镜像自身的入口链 bootface/arch_boot（direct 面，在物理视图执行）；入口汇编只负责清 `.bss`、立栈、转调 `rust_image_main`；内核镜像没有 C 那种由同一装载器放到低物理地址再执行的 unpaged 段（`01-boot-shim-bootstrap.md` §3.6 的交接形态） |
| `k_initial_stktop` 链接符号（§2.5） | `KernelInfo::kern_stack_top()`（`kern_virt_base + kern_size` 的派生访问器） | 改型 | 值由接收方现算，内核不声明外部符号，也不在交接载荷里多传一份 |
| `head.S` 的成对动作：设栈 + 跳转（C 侧四行，§2.4） | [`trait HigherHalf`](os/kernel/src/boot/higher_half.rs:trait HigherHalf) 与三份内联汇编实现 | 改型 | 收进 trait 契约；栈对齐、屏障、执行视图差值三件事各自显式 |
| —— | `check-layout.sh` 的 L0–L10 宿主断言 | 新增 | C 侧由 Makefile 与链接脚本的常量约束，没有独立断言脚本 |

三行"改型/新增"的共同点：把 C 里靠"位置相邻、文档说明、读者经验"维持的约束，换成一种可以被工具或类型系统检查的形式——脚本不变量进断言脚本，栈顶值进派生访问器，跳转前提进 `unsafe` 契约。

Rust 侧没有 C 那种两段式形态：v1 由 boot-shim 建根并把镜像按 `p_paddr` 摆放，进入镜像是高半 VMA；direct 面由镜像自身的入口链 bootface/arch_boot 在物理视图执行并自己建根（入口汇编只清 `.bss`、立栈、转调 `rust_image_main`）。C 的两段式与 Rust 的拆法见 §3.1/§3.7 与 01 篇的 3.6 节。

### 小结

- 构建期选脚本，装载期按 `p_paddr` 摆放，运行期按 VMA 取指；三者必须使用同一套基址约定（VMA 与 LMA 的平移一致）。
- 自举根由建根者建立并开启分页（v1 是 boot-shim，直核是内核镜像）；接收侧只在活动根上追加 Direct Map，不替换根。
- 三架构的换栈与跳转差异被收进 `HigherHalf` 实现，调用方只看见一个不返回的入口。

### 术语

- **建根**：为当前地址空间建立第一张根页表，并把恒等窗口与高半映射写进去。
- **`enable`**：把根页表地址写入架构寄存器并打开分页的动作。
- **additive 阶段**：在已经活动的根上追加映射，不重新创建根。
- **`kmain`**：内核的 C 入口对应物；进入它之前的最后一步是换栈与跳转。
## 5. 测试

镜像语义的保证分散在宿主测试、布局契约 L0–L10 与真机串口路标三层里。本章说明每层能证明什么、不能证明什么，并把各条不变量映射到具体的可执行证据，避免把“跑过”误当成“语义正确”。

### 5.0 本章导读

#### 证据地图

四条不变量的证据分布如下（小节号是本章的入口，不代表一一对应；L 编号见 §5.2，M 编号见 §5.4）：

| 不变量 | 机制 | 测试 | 主要证据 |
|---|---|---|---|
| J1 平移一致 | 链接脚本双基址与 `_kern_offset` 平移量 | §5.2 的 L3c/L4（布局断言）；§5.1 的解析测试 | C 侧分组静态阅读见 §2.1 |
| J2 跨距与粒度 | 页表粒度选择、区间映射与初始栈落末段 | §5.2 的 L5/L7/L9/L10；§5.4 的 M2/M4/M10/M12 | 见测试列；M4/M10/M12 |
| J3 映射先于进入 | 建根、开分页，再建 DM，然后跳高半 | §4.3 Step 1→2→3 次序；§5.3 启动链到达 `kmain`；§5.4 的 M14/M9 | 映射步骤有宿主断言（`test_boot_flow_identity_and_kernel_map`）；进入次序无独立断言 |
| J4 换栈与跳转 | 接收侧换栈到镜像尾、按架构入口跳 `kmain` | §5.3 的 SP/PC/FP；§5.4 的 M3/M8/M11/M13 | 真机门链分架构覆盖 |

阅读本节前需要以下基础：

- 第 4 章的完整启动路径。
- 会读 `cargo test` 的通过计数与 shell 脚本的退出码；不要求会写 QEMU 测试。

### 5.1 宿主：解析器与装载器

§4.2 那条链里，解析与缓冲区装载语义有宿主测试，分属两个 crate；按 `p_paddr` 写真实物理内存那一步不在宿主测试内（宿主只把目标指向内存缓冲区），留给真机链。

`os/libs/minix-elf` 的 23 个测试（复算：`grep -c '    fn test_' os/libs/minix-elf/src/lib.rs` 输出 23；运行：`cd os && cargo test -p minix-elf`）按对象分三族：

| 族 | 测试名 | 证明什么 |
|---|---|---|
| 文件头五道校验 | `test_parse_ehdr_valid`、`test_parse_ehdr_bad_magic`、`test_parse_ehdr_too_short`、`test_parse_ehdr_not_64bit`、`test_parse_ehdr_not_le`、`test_parse_ehdr_not_executable` | 每种畸形输入各返回对应的 `ElfError` 变体 |
| 迭代器行为 | `test_segment_iter_valid`、`test_segment_iter_no_pt_load`、`test_segment_iter_two_segments`、`test_segment_iter_truncated_mid_segment_is_err`、`test_segment_iter_filesz_exceeds_memsz_is_err`、`test_segment_iter_non_load_filter_stays_silent`、`test_segment_iter_phdr_out_of_bounds`、`test_segment_offset_add_overflow_is_rejected`、`test_segment_iter_phdr_offset_overflow_is_rejected`、`test_segment_iter_phdr_entry_too_small`、`test_segment_iter_reports_segment_data_out_of_bounds`、`test_segment_iter_empty_image`、`test_segment_iter_header_only` | 表范围检查、非 `PT_LOAD` 过滤、四类畸形以 `Err` 返回（`PhdrOutOfBounds`、`PhdrEntryTooSmall`、`SegmentOutOfBounds`、`FileszExceedsMemsz`）与 offset 溢出拒绝 |
| 段字段 | `test_segment_with_zero_filesz`、`test_mixed_pt_load_and_other`、`test_segment_flags`、`test_entry_point` | 字段取值的忠实性（含 `filesz == 0` 与混合段序） |

`os/boot-shim` 的 `loader.rs` 部分有 47 个测试（复算：`grep -c '#\[test\]' os/boot-shim/src/loader.rs` 输出 47；运行：`cd os && cargo test -p boot-shim --lib` 在默认特性下共 151 个测试，其中 47 个属于 `loader::tests`）。代表项按对象分组：

| 对象 | 代表测试 | 证明什么 |
|---|---|---|
| 布局与解析 | `test_compute_kernel_layout_from_mock_elf`、`test_compute_kernel_layout_rejects_image_without_load_segments`、`test_compute_kernel_layout_rejects_filesz_greater_than_memsz`、`test_compute_kernel_layout_rejects_paddr_memsz_overflow`、`test_compute_kernel_layout_zero_size_segment_yields_zero_kern_size` | 布局四个量（`kern_phys_base`、`kern_virt_base`、`kern_size`、`entry_point`）、空段、畸形段与零长边界 |
| 缓冲区与清零 | `test_bss_region_is_zeroed_after_load`、`test_buffer_and_phys_loaders_share_segment_spans`、`test_load_segments_into_buffer_propagates_truncated_mid_segment`、`test_load_segments_into_buffer_too_small_writes_nothing`、`test_load_segments_into_buffer_skips_segments_below_the_base`、`test_load_segments_into_buffer_fitting_load_counts_all` | BSS 清零、两版逐字节一致、截断/越界/基线跳过/完整装载 |
| 物理装载与重叠 | `test_validate_rejects_overlapping_mid_segment_before_load`、`test_overlapping_elf_is_rejected_by_validate`、`source_destination_overlap_is_rejected_by_validate`、`test_first_overlapping_pair_disjoint`、`test_first_overlapping_pair_overlap`、`test_first_overlapping_pair_abutting`、`test_first_overlapping_pair_ignores_zero_length`、`test_first_overlapping_pair_returns_first`、`test_first_overlapping_pair_empty` | 段间重叠拒绝、源/目标重叠拒绝、区间判交叠边界 |
| 模块与文件尾 | `test_load_boot_modules_into_trims_elf_to_file_end`、`test_load_boot_modules_loads_all_in_contract_order`、`test_elf_file_end_returns_last_load_file_end`、`test_elf_file_end_non_elf_is_none` | 模块裁剪、装载顺序与文件尾边界 |

上述测试覆盖若干对象，各自走的路径不同：`test_bss_region_is_zeroed_after_load` 直接调用对应的内存缓冲区装载函数 `load_segments_into_buffer`，逐字节核对 `[0, filesz)` 保留文件字节、`[filesz, memsz)` 清零、`memsz` 之后哨兵不被触碰（两种预填充值 0xAB 与 0xCC）；`test_compute_kernel_layout_from_mock_elf` 直接调用 `compute_kernel_layout`，测试文件里写明不能在单元测试里做物理内存拷贝；六个 `first_overlapping_pair_*` 直接调纯函数（不相交、真重叠、相邻不算、零长度被忽略、首个命中、空表）。模块那一侧的测试走 `load_boot_modules_into` 加一个模拟分配器，它的地址指向测试期间不释放的静态 `Mutex<Vec<Vec<u8>>>` 缓冲区——注释写明"绝不在单元测试里写真实物理内存"。

因此宿主测试证明的是"解析出的字段、拷贝与清零的语义、区间判交叠"，不证明"按 `p_paddr` 写真实物理内存"这一步：唯一执行者是 `load_segments_into_phys_memory`，宿主测试把 `p_paddr` 指向已分配的宿主缓冲区，不覆盖真实物理内存，真机链才验证真实目标地址。这条分界也解释了为什么内存缓冲区版函数存在——把可测的语义从不可测的那一步里剥出来。

**砍掉缓冲区与清零测试会怎样**：解析结果对，但"拷贝时把 `filesz` 写到哪、BSS 从哪开始、清零多长"这些语义没有断言；这三处任一处的偏移错误（例如用 `memsz` 当拷贝长度、或 BSS 起点用 `paddr + memsz`）都只在真机上以随机崩溃的形式出现——而真机测试的现场只有串口日志，定位要重新走一遍宿主就能做完的排查。

### 5.2 布局契约 L0–L10（唯一权威清单；L10 仅 x86_64/all 输出）

`check-layout.sh` 把生产镜像的布局不变量在宿主上判定完。可复制命令与退出码：

```bash
$ bash os/kernel-image/check-layout.sh all      # 或 x86_64 / aarch64 / riscv64
$ echo $?
0     # 全部断言通过；1 = 任一断言失败；2 = 用法/环境错误
```

断言清单（脚本头部注释列出 L0–L10；L9 由内联实现按 `bootface_common.rs` 的 `KERN_SIZE` 对账，L10 仅 x86_64/all 输出；L3、L6 的子断言见下）：

| 断言 | 检查什么 | 防哪种漂移 |
|---|---|---|
| L0 | 脚本预期表里的两个基址 = 链接脚本里声明的两个基址 | 两处手写常量漂移（断言对象是"工具与真源的关系"） |
| L1 | ELF 类型 = `EXEC` | 内核装载面没有重定位处理器，`static-pie` 不可用 |
| L2 | `e_machine` 与预期三元组相符 | 拿错架构工件（用 x86 工件当 aarch64 用） |
| L3（子断言见下） | 段数 ≥ 1；首段 VMA/LMA = 预期基址（子断言 L3a/b/c 见下） | 布局常量与链接脚本不符 |
| L4 | 所有 `PT_LOAD` 的 `(vaddr - paddr)` 是同一个平移量 | "一个 `kern_virt_base ↔ kern_phys_base` 平移"的前提 |
| L5 | 镜像跨距 2 MiB 对齐 | `plan_kernel_mapping` 的页尺寸选择至少能落进回退档 |
| L6（子断言见下） | 入口等于首段 VMA，且 `_start` 符号等于入口、落在首段内 | 入口符号与段布局脱节 |
| L7 | 引导栈符号存在、跨度 64 KiB、栈顶 = `__bss_end`、落在末段内（不检查自顶向下方向）——这是宿主侧的弱检查；sp 初值与数组顶的真实关系（含收口填充余量）由 ld 脚本的排布保证，见本篇 §3.3 的栈顶派生 | 栈符号与镜像范围脱节 |
| L8 | `minix_kernel::arch_boot` 符号在镜像里 | `--gc-sections`/归档粒度把内核启动图裁出镜像 |
| L9（全架构） | ELF 实测跨距 = `bootface_common.rs` 的共享 `KERN_SIZE`（三架构同判）；各自引导面的常量副本另由宿主测试 `bootface_layout_constants_are_pinned` 与 `bootface_bases_match_linker_scripts` 钉住 | 镜像布局常量与自引导面的期望值漂移 |
| L10（C 侧，x86_64/all 时输出） | `Makefile.inc` 的 `.for unpaged_obj` 名单含 `head.o`/`pre_init.o`/`pg_utils.o`/`klib.o` 且不含 `mpx.o`；`kernel.lds` 有 `.unpaged_text`/`.unpaged_data`/`.unpaged_bss` 三个收段；`mpx.S` 定义 `k_initial_stktop`、`head.S` 引用它 | 改名名单与收段规则脱节，`k_initial_stktop` 被误收进低地址 unpaged 段 |

L3 的子断言：L3a = `PT_LOAD` 段数 ≥ 1；L3b = 首段 VMA 等于按脚本基址常量算出的预期值；L3c = 首段 LMA 等于预期装载基址（x86_64 为 `0x200000`）。L6 的子断言：L6a = 入口等于预期入口；L6b = `_start` 符号等于入口；L6c = 入口落在首段 `[VMA, VMA+memsz)` 内。

L4 与 L5 分别对应本篇 §2.1 的段平移结论与 §3.5 的大页阶梯：L4 保证"两套地址之间只有一个偏移量"这件事对每个段都成立，L5 保证"选出的页尺寸"有一个可用的档位。L8 是"链接保留"的可观测证据——`KERNEL_ENTRY_ANCHOR` 持有 `arch_boot` 的函数指针，链接脚本 `KEEP` 该节，两者一起挡住裁剪。

L0–L10 由 CI 的 `kernel-layout-assertions` 作业执行（`.github/workflows/kernel-tests.yml` 跑 `check-layout.sh all`），本地 `run_all.sh` 不调用；引用这些断言时以该作业为证据口径。

**去掉 L5（跨距对齐断言）会怎样**：跨距为 `2MiB + 4KiB` 的镜像在规划层 `plan_boot_pages`/`plan_kernel_mapping` 里既进不了 1 GiB 档也进不了 2 MiB 档，落到 `KernelMapError::NoKernelPageSize`（启动入口把它转成可读 panic）；没有 L5，根因只能靠真机二分定位。链接脚本的收口缺失会先在链接期 `ASSERT` 失败；连 `ASSERT` 一起删才轮到 L5 红。

L5 检查的是 **VMA 跨距**（末段 `VMA + memsz` 减首段 VMA），粒度阶梯检查的是 `kern_size`（**LMA 跨度**：同一组段 `min(paddr)` 与 `max(paddr+memsz)` 之差）。L4 保证前后两段共用同一平移量时二者相等，当前三个链接脚本满足这个前提；若将来在段间插入只改 VMA 的填充，这个等式会断，需要把填充也落进 LMA，或把阶梯改为按 VMA 跨距判断。

L9 的两种情形：跨距大于 `KERN_SIZE` 时链接期 `ASSERT` 先红；跨距小于 `KERN_SIZE` 且 2 MiB 对齐时只有 L9 红。

### 5.3 真机：`test-higher-half` 与入口面

真机侧验证 §4.4 的产物是 `test-higher-half` 测试内核（三架构载体总称，含 `test-higher-half` / `-aarch64` / `-riscv64`）：它走完整的 `arch_boot` 路径，最后停在 `kmain`。本节把 `kmain` 入口处由裸函数抓取 SP、PC、FP 三个寄存器并交给 [`kmain_verify`](os/kernel/src/lib.rs:fn kmain_verify) 的验证点称为**入口面**。

启动阶段的路标按顺序出现，缺哪条即卡在对应阶段：进入 `arch_boot` 时打印 `kernel: v0 enter`，校验通过后打印 `kernel: step0 validate ok`，恒等/高半映射建立后打印 `kernel: step1+2 mappings ok`。

五项判据共同进入 PASS 条件（语义同一、表达式因架构而异；表里 `kern_high` 即 `kern_virt_base`）：

| 判据 | 共同语义 | 架构表达式 | 失败输出 |
|---|---|---|---|
| `sp_ok` | 栈指针落在高半地址空间 | 三架构同式 `sp >= kern_high` | `FAIL: SP not at high address` |
| `sp_aligned` | 入口栈 ABI 对齐 | x86_64 `sp & 0xF == 8`（`RSP ≡ 8 (mod 16)`）；aarch64/riscv64 `sp & 0xF == 0` | `FAIL: SP not at the architecture's entry alignment` |
| `sp_exact` | 入口 SP 落在派生栈顶按 ABI 规定的位置 | x86_64 `sp + 24 == kern_stack_top`；aarch64/riscv64 `sp == kern_stack_top` | `FAIL: SP not at the derived kernel stack top` |
| `fp_zero` | 帧指针清零 | 三架构同式 `fp == 0` | `FAIL: FP not zero` |
| `pc_ok` | PC 落在合法位置 | x86_64/aarch64 `pc_in_image`；riscv64 `pc_at_high` | x86_64/aarch64 `FAIL: PC outside the loaded kernel image`；riscv64 `FAIL: PC not at high address (riscv64 delta path broken)` |

x86_64 的 24 字节 = `push 0`（8） + `sub rsp, 8`（8） + `call` 压入返回地址（8）。

**PC 判据按架构分开，但都参与成败判定**：x86_64 与 aarch64 的载体用镜像自己的（低）链接地址进入，PC 停在低半是预期值，因此 `pc_in_image` 要求它仍落在已装载内核镜像内（跳飞仍失败）；riscv64 的载体走"低装高进"（`la` 加上 `delta` 位移，见 [`higher_half.rs`](os/kernel/src/arch/riscv64/higher_half.rs) 的说明段），`pc_at_high` 要求 PC 在高半，失败即 `delta` 路径坏。源码只在失败时打印对应 FAIL 行，没有其他信息输出，上述两类失败都会使 PASS 不成立。

三架构的捕获语义相同：在函数序言改动栈指针前抓下 FP、PC、SP 交给 `kmain_verify`，差别只在各架构的传参指令——FP 用 x86_64 `mov r9, rbp` / aarch64 `mov x3, x29` / riscv64 `mv a3, s0`；PC 用 `lea r8, [rip]` / `adr x2, .` / `auipc a2, 0`；SP 用 `mov rdx, rsp` / `mov x1, sp` / `mv a1, sp`。

测试载体的 `BootReport<'_>` 是合成的（各载体同形、取值按架构）。以 x86_64 载体为例：[`main.rs`](os/qemu-tests/test-kernels/kernel/bootstrap/test-higher-half/src/main.rs) 里 `kern_virt_base: VirBytes(0xFFFF_8000_0000_0000)`、`kern_phys_base: PhysBytes(image_base)`、`kern_size: image_end - image_base`（镜像窗口按 2 MiB 取整后的跨度）。栈顶由 `kern_stack_top()` 现算，也就是 §3.3 的算式在测试形态下的取值。

运行方式与判定标记：`os/qemu-tests/run_qemu.sh` 用 `-serial file:` 收串口、用 `strings | grep '### TEST_RESULT: PASS'` 判定（`os/qemu-tests/run_qemu.sh` 的判定段），退出码里 `SKIP` 与 `FAIL` 分开（0 表示 PASS 或 SKIP，1 表示失败）。测试本身的输出形如 `### TEST_RESULT: PASS test-higher-half ###`。单条复跑：`os/qemu-tests/run_qemu.sh x86_64 <test_efi_path>`（路径见 `os/qemu-tests/README.md`）。

**把 PC 判据统一成只看高半会怎样**：x86_64 与 aarch64 的载体按低地址进入、PC 常驻低半，这个断言在这两个架构上恒红；红色成为常态之后，`sp_ok`/`sp_aligned`/`sp_exact`/`fp_zero` 四条真正的失败会淹没在同一条常红里。因此判据按架构分开：x86_64/aarch64 查 PC 是否落在已装载镜像内，riscv64 查 PC 是否在高半——在 riscv64 上它不会恒红，因为 `delta` 路径正常时 PC 就该落在高半；它一旦恒红，说明 `delta` 补偿坏了，这正是要抓的故障。

### 5.4 机制 → 需要证明什么（反向核对表）

本节从**机制**出发列出"要证明它成立需要什么断言"，再标注覆盖状态——不是从现有测试出发（那份视角在 §5.1–§5.3；本节是它的反向面）。本节用 M1–M14 给机制行编号；J1–J4 入口映射见 §5.0。

| 不变量 | 对应机制行 | 覆盖状态 |
|---|---|---|
| J1 平移一致 | M1、M5、M6、M7 | 部分可证（C 侧 `AT()` 静态阅读） |
| J2 跨距与粒度 | M2、M4、M10、M12 | 可证/部分可证（C 常量人工同步；L10 仅 x86_64） |
| J3 映射先于进入 | M14、M9（映射步骤有宿主断言，进入次序无独立断言） | 部分可证 |
| J4 换栈与跳转 | M3、M8、M11、M13 | 部分可证（三架构 SP/PC/FP 与栈形可证；`-> !` 时序与 Mock 签名见边界） |

| # | 机制（正文位置） | 需要证明什么（可观测断言） | 覆盖状态 | 现有证据 |
|---|---|---|---|---|
| M1 | `kernel.lds` 的双地址与 `AT()`（§2.1） | 每个带 `AT()` 段的 `vaddr − paddr` = 同一常量 | 部分覆盖 | Rust 生产脚本的 L4 机器断言（三架构工件）；**C `kernel.lds` 的 `AT()` 是静态阅读，无机器断言** |
| M2 | 两段式布局的段归属（§2.2A） | `.unpaged_*` 段 VMA=LMA；改名名单决定归属 | 已覆盖 | L10 机械对账 `Makefile.inc` 的 `.for unpaged_obj` 名单与 `kernel.lds` 的三个 `.unpaged_*` 输出段（收 `unpaged_*.o`） |
| M3 | `head.S` 的成对换栈跳转（§2.4） | 设栈+跳转的次序、位移与绝对值各自的前提 | 部分覆盖 | **C 侧次序本身无自动断言**；§5.3 的五项判据是 Rust 侧 `HigherHalf` 的覆盖，不能反证 C 的 `head.S` 次序 |
| M4 | `k_initial_stktop` 落段（§2.5） | 栈符号落在高半段、栈区不与其他内容重叠 | 部分覆盖 | L10 断言 `mpx.o` 不在 unpaged 名单（因而 `k_initial_stktop` 落在高半 `.bss`）且 `head.S` 引用该标签；栈区与其他内容不重叠仍靠静态阅读 |
| M5 | Rust 生产脚本的判据（§3.1） | 生产脚本有 `AT()` 且常量与预期表一致 | 已覆盖 | L0/L3c/L4 |
| M6 | ELF 解析器的五道校验与 12 个变体（§3.2） | 每种畸形输入返回对应变体 | 已覆盖 | minix-elf 23 测试（五道校验/迭代器/字段）；`NoLoadSegments`、`InvalidSegment`、`TargetBufferTooSmall` 由 boot-shim loader 测试覆盖，不在 minix-elf 的 23 个里 |
| M7 | 按 `p_paddr` 摆放与 BSS 清零（§4.2） | 段体写到 `paddr`；NOBITS 区清零；重叠拒绝 | 部分覆盖 | loader 的 47 个测试（代表项见 §5.1）覆盖 BSS 清零、重叠拒绝与缓冲区拷贝，其中 `test_buffer_and_phys_loaders_share_segment_spans` 在宿主缓冲区上调用物理装载器并逐字节比对两版；**真实物理目标地址**由真机链验证 |
| M8 | 三架构成对跳转的指令序列（§4.4） | 切栈+跳转按序、对齐、清帧指针、`delta` 处理 | 已覆盖 | 真机载体三架构（`sp_ok`/`sp_aligned`/`sp_exact`/`fp_zero`）；PC 判据三架构都进 PASS：x86_64/aarch64 用 `pc_in_image`（低 PC 属预期），riscv64 用 `pc_at_high`（低 PC 即报 `delta path broken`） |
| M9 | 从装载到 `kmain` 的合流（§4.5） | 两条生产入口（v1 接收与直核）各自到达 `kmain` 并完成跳转 | 部分覆盖 | 路径与代码落点已给出；**“到达 `kmain`”本身没有独立断言**，`test-higher-half` 只证明载体走到 `kmain`，不区分入口路径 |
| M10 | 镜像跨距的 2 MiB 收口（§3.5） | 跨距 2 MiB 对齐、与 `bootface` 常量一致 | 已覆盖 | L5/L9（L9 三架构同读 `bootface_common.rs` 的 `KERN_SIZE`）；各自引导面常量由 `bootface_layout_constants_are_pinned` 钉住 |
| M11 | 交接的寄存器约定（§4.4、§4.5） | `kinfo` 经 `.bss` 副本交接（形参按 ABI 传入 RDI/X0/A0；生产 `kmain` 先取 `.bss` 副本并断言形参与之同址（高半或物理别名），再把形参遮蔽为该副本） | 部分覆盖 | 行为性交接约定，注释记录寄存器约定；**无自动断言** |
| M12 | 布局断言的持续成立（§5.2） | L0–L10 全过 | 已覆盖（CI 作业 `kernel-layout-assertions` 常驻） | `check-layout.sh all` 三架构；本地 `run_all.sh` 不调用；另有一次手工复跑三架构全 PASS |
| M13 | 生产 `kmain` 入口的 ABI 栈形（§3.7、§4.4） | x86_64 `call` 前 RSP 16 对齐、入口 `RSP ≡ 8 (mod 16)`；aarch64/riscv64 入口 SP 16 字节对齐 | 已覆盖 | `boot_validate_and_prepare` 的 `kern_stack_top` 16 字节对齐预检（宿主负例 `test_boot_rejects_unaligned_kern_stack_top`）；三份 `jump_to_kmain` 的 asm 动作（x86_64 `and rsp,-16` + `push 0` + `sub rsp,8`，aarch64/riscv64 入口 SP 对齐）；载体侧 `kmain_verify` 复核 `sp_aligned`/`sp_exact` |
| M14 | 建根、开分页与建 DM 的次序（§4.3、§4.5） | Step 1 恒等窗口、Step 2 高半、Step 2b/2c 设备窗口、Step 3 `enable` 按序执行且 DM 在跳转前建立 | 部分覆盖 | 宿主断言 `test_boot_flow_identity_and_kernel_map`、`bootstrap_root_installs_step2c_device_windows_as_device`；**进入次序无独立断言**（只有代码审查与 §5.3 的链尾载体） |

不可证项与只能人工同步的边界：32 位 `PageSize::None` 臂宿主不可达；坏 FDT 由 QEMU 在递入前拒绝；Mock 只验签名（`test_higher_half_trait_is_implementable` 不能证明运行时时序）；`-> !` 的时序不可观察；C 侧 `kernel.lds` 的 `_kern_size` 与 Rust 的 `bootface_common::KERN_SIZE`（`0x40_0000`）之间没有跨语言自动断言，只能人工同步。

本节列出的机制都有对应证据或明确的证据边界；M1/M3/M4/M7/M9/M11/M14 的“部分覆盖”是已登记边界，不是未登记缺口。

---

#### 失败现场

以 J3 为例，失败现场如下：

如果只看 `test-higher-half` 打印了“到达 `kmain`”，就宣称 J3“映射先于进入”已被证明，会把链尾证据当成整条链的证据：该测试证明的是“这条载体能走到 `kmain`”，不是“任何映射次序都正确”。J3 的映射步骤有宿主断言（`test_boot_flow_identity_and_kernel_map`、`bootstrap_root_installs_step2c_device_windows_as_device`），进入次序只有代码审查与链尾证据；缺口要在结论里写明，不能用一条绿门掩盖。

#### 复算命令

可用以下命令复算：

```bash
# 解析器与装载器的宿主测试（§5.1）
$ (cd os && cargo test -p minix-elf)
$ (cd os && cargo test -p boot-shim --lib loader::tests)
# 生产镜像的静态布局断言 L0–L10（§5.2）
$ bash os/kernel-image/check-layout.sh all
# 三架构 test-higher-half 真机门（§5.3）
$ os/qemu-tests/run_all.sh   # 含 test-higher-half / -aarch64 / -riscv64 三条
```

前两条验证 ELF 语义、缓冲区契约与装载红线，第三条验证链接布局，第四条（含三条 QEMU 调用）验证三架构入口面；前三条不依赖 QEMU，适合在改代码后先跑。

### 小结

- J1/J2 有宿主测试或布局断言，J4 有真机门链；J3 的映射步骤有宿主断言、进入次序只有代码审查与链尾证据；其余部分覆盖项（M1/M3/M4/M7/M9/M11/M14）见 §5.4。
- `check-layout.sh` 是生产镜像的静态契约，由 CI 的 `kernel-layout-assertions` 作业执行；`test-higher-half` 是载体行为门，两者回答不同的问题，不能互相顶替。
- 测试计数要按当前源码复算，不沿用历史读数。

### 术语

- **L0–L10**：`check-layout.sh` 的布局断言编号；L10 只对 x86_64/all 输出；L3 与 L6 的子断言分别以 L3a/b/c 与 L6a/b/c 编号。
- **J1–J4**：四条不变量编号（平移一致、跨距与粒度、映射先于进入、换栈与跳转）。
- **M1–M14**：§5.4 的机制行编号。
- **宿主测试**：在开发机上运行的 `cargo test`，不启动 QEMU。
- **入口面**：`kmain` 入口处由裸函数抓取 SP/PC/FP 交给 `kmain_verify` 的验证点。
- **`test-higher-half`**：三架构入口面测试载体的总称（`test-higher-half`、`test-higher-half-aarch64`、`test-higher-half-riscv64`），验证换栈、PC 与帧指针在进入 `kmain` 后的状态。
- **链尾证据**：只证明启动链最终到达某一点，不证明中间每一步的次序。
## 6. 诊断

启动失败的现场往往只剩几行串口输出，诊断的目标是从有限路标反推是哪一步的契约被破坏。本章按现象分诊，把每条症状对应到建表、装载或换栈阶段的可疑落点，给出可复核的排查顺序。

### 6.0 本章导读

#### 问题入口

启动失败时，串口上通常只剩几行输出；如果不知道每条输出属于哪个阶段、下一个路标应该是什么，就很难把“没走到”与“走到了但报错”分开。本章只有两层：§6.1 按症状列出怀疑对象与确认命令，§6.2 给出可复制的复核命令——让读者能从一行输出反推它所在的位置。启动链上下文见 §3.6–§3.8 与 §4.5。

阅读本节前需要以下基础：

- 第 1–5 章的四个时刻、J1–J4 与测试证据边界。
- 会读 QEMU 异常日志里的故障地址与出错类型。

### 6.1 症状 → 怀疑对象 → 确认命令

| 症状（可观察到的现象） | 怀疑对象 | 确认动作 |
|---|---|---|
| 取指失败、故障地址是低地址（出现时刻三选一：分页开启后立刻／恒等映射被移除时／首次切地址空间后——三个时刻的区分：分页开启后立刻见 §4.3；恒等映射被移除见 §4.4 的 riscv64 `delta` 反例；C 侧对照见 §2.4/§2.3） | 恒等映射被移除而 PC 仍在低半（§4.4 的 riscv64 `delta` 缺失）；或恒等映射从未建立 | 读 QEMU 异常日志里的故障地址与出错类型；核对该架构的 [jump_to_kmain](os/kernel/src/arch/x86_64/higher_half.rs)（aarch64 见 [jump_to_kmain](os/kernel/src/arch/aarch64/higher_half.rs)、riscv64 见 [jump_to_kmain](os/kernel/src/arch/riscv64/higher_half.rs)）跳转目标算式 |
| 分页开启后立刻取指失败，故障地址是高地址 | 高半映射未建立或范围不足（`kern_virt_base`/`kern_size` 与 `map_huge` 的范围；不是 `AT()`——`AT()` 只改 `p_paddr`） | `readelf -lW` 看 `p_vaddr`/`memsz`；`check-layout.sh` 的 L3b/L5；核对直核面的 [arch_boot_impl](os/kernel/src/lib.rs) 的 Step 2（v1 接收链查 shim 的 [build_bootstrap_root_and_enable](os/kernel/src/lib.rs) 的 Step 2） |
| 内核镜像里某段的内容像另一段 | `AT()` 用了常量表达式，且链接器未拒绝 LMA 重叠（旧工具链产出的镜像） | `readelf -lW` 看多个 `LOAD` 行的 `p_paddr` 是否相同（§2.1 反向推演）；现行 GNU ld 会在链接期先报 LMA 重叠，当前工件根本产不出来 |
| 进入 `kmain` 后初期无异常、随后数据静默损坏 | 栈指针未切换（§2.4 的“只跳不切”），栈仍在低侧别名上 | 按 §6.2 第五组的 GDB 流程断在 `kmain` 读 `$sp`（x86_64 用 `$rsp`），与该架构 `kern_virt_base` 及 `kern_stack_top()` 对照；SP 落在低半即命中 |
| 进入 `kmain` 后第一次压栈/中断即低地址页错误 | 栈顶值算错（§3.3），SP 落进未映射洞 | 读 QEMU 异常日志的故障地址；核对 `kern_stack_top` 派生 |
| 分页还没开启就 panic，消息是 `no kernel page size satisfies the layout` | 镜像跨距不是大页粒度的整数倍（§3.5；[plan_kernel_mapping](os/kernel/src/boot_policy.rs) 返回 `NoKernelPageSize`） | `readelf -lW` 算跨距；`check-layout.sh` 的 L5/L9；三个量（`kern_virt_base`/`kern_phys_base`/`kern_size`）自己比对 |
| 栈回溯出现与调用关系无关的地址 | 帧指针链的终止点缺失（§4.4 的清帧指针：`xor rbp` / `mov x29,#0` / `li s0,0`；`push 0` 的终止槽不在链上） | 检查 `higher_half.rs` 的 asm 块是否保留了清帧指针动作（§5.3 的 [kmain_verify](os/kernel/src/lib.rs) `fp_zero` 断言覆盖它） |
| 模块字节或模块名错位、内核报数量不符 | 装载顺序或名字契约被破坏（模块装载一侧，01 篇的 4.4 节） | 比对 boot-shim 的 [MODULE_NAMES](os/libs/minix-boot/src/kernel_info.rs) 与内核的 [BOOT_MODULE_PROC_NRS](os/libs/minix-boot/src/kernel_info.rs) |

三个故障时刻按「故障地址 + 日志位置」区分：分页开启后立刻（异常紧跟分页开启、日志尚未到 `kmain`）；恒等映射被移除时（故障地址在低半而 PC 仍停在低半，§4.4 的 riscv64 `delta` 反例即漏加补偿）；首次切地址空间后（日志已过 `kmain` 入口或发生任务切换后取指失败，C 侧对照 §2.4/§2.3）。

**诊断注记**：x86_64 内联 `arch_boot` 入口（测试载体）在 `arch_boot_finish` 之前打印 `kernel: arch_boot entered`，它是入口标记，不属于 §5.3 的三条阶段路标；现行源码没有自标 `temporary` 的启动打印。复现串口日志时按 §5.3 的三条阶段路标读进度（`kernel: step0 validate ok` 仅直核面 `arch_boot_impl` 打印；`v0 enter` 在 v1 发送/接收路径也会出现，`step1+2 mappings ok` 在 v1 发送与直核面出现，完整适用表见 01 篇 §6.1）。

### 6.2 可复制命令

```bash
# 第一组：镜像自身的布局（不需要运行，任何架构的工件都能查）
readelf -hW  os/target/x86_64-unknown-none/release/kernel     # Type: EXEC；Entry point address
readelf -lW  os/target/x86_64-unknown-none/release/kernel     # LOAD 行的 VMA/LMA/Filesz/Memsz
# 关键行：所有 LOAD 行的第三列（VirtAddr）与第四列（PhysAddr）之差一致（L4 断言的这一条）。
#         当前工件的 LOAD 行数：三架构各 4 行（x86_64 的 .lrodata.* 已被现行链接脚本收进 .rodata，见 §4.1；
#         复算：readelf -lW <工件> | grep -c '^  LOAD'）。
#         4 行依次是 .text（RX）、.rodata（R，含 .lrodata 与 .eh_frame_hdr）、.data（RW）、.bss（RW、NOBITS）；
#         逐段对名：readelf -lW <工件> | sed -n '/Section to Segment/,$p'。
#         首段 PhysAddr 应当是链接脚本里的 KERNEL_PHYS_BASE。

# 第二组：脚本里的常量与表达式
grep -c ': AT(' os/kernel-image/*.ld
# 口径：只匹配段头里的 ": AT(" 表达式，不匹配注释里出现的 "AT()" 字样。
# 关键行：三份生产脚本各 4 条（.text/.rodata/.data/.bss）。
# 对照：若把模式放宽成 'AT('，x86_64 与 riscv64 仍 4 条、aarch64 为 5 条（多出的一条来自头注释里的说明）。

printf '%d\n' $((0xF0400000 / 0x400000))        # 961：内核高半基址占第几个 4MB 页目录项
printf '0x%x\n' $((0xF0400000 - 0x00400000))    # 0xf0000000：C 侧的 _kern_offset

# 第三组：整批布局断言（会在目标目录里重新构建，需要对应 toolchain）
bash os/kernel-image/check-layout.sh x86_64     # 或 aarch64 / riscv64 / all
echo $?                                         # 0 = 全过；1 = 任一断言失败；2 = 用法/环境错误
# 关键行：每个断言行形如 "  [L4] PASS  all PT_LOAD vaddr-paddr translations equal (0xffff800000000000, 0 violations)"（PASS 后两个空格，与脚本输出一致）。
#         L4 的判据三架构语义同一（所有 PT_LOAD 的 vaddr-paddr 平移量一致），只是平移量常量按架构不同：x86_64 是 0xffff800000000000，aarch64 是 0xffff7fffbfe00000，riscv64 是 0xffffffbf7fe00000；不要拿 x86 的读数套另外两个架构。

# 第四组：真机链的异常追踪
os/qemu-tests/run_qemu.sh x86_64 os/target/x86_64-unknown-uefi/release/test-higher-half.efi   # 脚本内部用 -d int,cpu_reset -D /tmp/qemu_int.log
# 关键行：qemu_int.log 里的 check_exception 行给向量（出错类型）；故障地址在紧随其后的异常明细行（x86 看 CR2，arm/riscv 看对应字段）；
#         串口日志里的 ### TEST_RESULT: PASS test-higher-half ###。

# 第五组：GDB 远程调试（确认跳转后 PC 与 SP 各落在哪一侧；下面的 $rip/$rsp 是 x86_64 寄存器名，aarch64/riscv64 用 $pc/$sp）
# 调试对象是带符号的 ELF。riscv64 用 test-higher-half-riscv64 载体（直接调 arch_boot，能到 kmain）：
$ qemu-system-riscv64 -machine virt -smp 1 -m 256M -nographic -bios default \
    -kernel os/target/riscv64gc-unknown-none-elf/release/test-higher-half-riscv64 -s -S
# x86_64/aarch64 的生产 ELF 用各自固件/盘面参数启动后追加 -s -S，见 `01-boot-shim-bootstrap.md` §6.4。
# 工件必须是带符号的 ELF；UEFI 测试载体的 .efi 是 stripped PE，nm/gdb 都读不到 kmain，不要用它调载体。
# 跨架构宿主用 gdb-multiarch；x86_64 工件用 gdb 即可。
$ gdb-multiarch os/target/riscv64gc-unknown-none-elf/release/test-higher-half-riscv64
(gdb) target remote :1234
# x86_64 生产 ELF：break minix_kernel::kmain
# riscv64 测试载体链接在低地址：nm 给出 kmain = 0x80200144（低地址），
# 直核通路的 la 取低地址后加 delta = kern_virt_base - kern_phys_base，
# 跳转后的高半 VMA 为 0x80200144 + delta = 0xffffffc000200144。
(gdb) break *0xffffffc000200144
(gdb) continue
(gdb) print/x $pc   # x86_64 用 $rip
(gdb) print/x $sp   # x86_64 用 $rsp
# 预期输出：v1 send/receive、aarch64 直核与生产 riscv64 直核通路的 $pc 等于 `nm <工件> | grep kmain` 的高半 VMA；
#           x86_64/aarch64 测试载体内联形态下是boot-shim 镜像里的低地址；
#           riscv64 低装高进类测试载体（如 test-higher-half-riscv64）链接在低地址，$pc = 低地址 nm 值 + delta（高半 VMA）；VMA=LMA 平铺类 delta 为零、PC 同址，见下一条汇总与 §4.4；
#           $sp（x86_64 用 $rsp）落在该架构的 kern_virt_base 之上（x86_64 是 0xffff8000… 一段；aarch64 是 0xffff8000… 一段（`aarch64.ld` 的 `KERNEL_VIRT_BASE = 0xFFFF800000000000`；`0xffff7fffbfe00000` 是 L4 平移量，不是栈地址）；riscv64 是 0xffffffc0… 一段），即 §4.4 的"切栈已生效"。
```
预期：readelf 显示 Type: EXEC、4 条 LOAD 行且各段 VirtAddr−PhysAddr 平移量一致；grep -c 三份各得 4；printf 分别得 961 与 0xf0000000；check-layout 末行 CHECK-LAYOUT=PASS (x86_64)、退出码 0；串口出现 ### TEST_RESULT: PASS test-higher-half ###；GDB 断在 kmain 后 $pc 为对应入口值且 $sp 落在 kern_virt_base 之上。

五组命令的预期输出：

- 第一组：`readelf -hW` 的 `Type:` 行应为 `EXEC`（不是 `DYN`），`Entry point address:` 应等于首段虚拟地址；`readelf -lW` 的所有 `LOAD` 行两列地址之差一致（= 高半平移量），首段 `PhysAddr` 等于脚本里的物理基址。
- 第二组：`grep -c ': AT('` 对三份生产脚本各输出 4。这条读数必须带口径：把模式放宽成 `AT(` 会把注释里的字样算进来（x86_64 与 riscv64 仍 4、aarch64 为 5）。两条 `printf` 分别输出 `961` 与 `0xf0000000`。
- 第三组：全绿时最后一行是 `CHECK-LAYOUT=PASS (x86_64)`、退出码 0；任一断言失败时对应行是 `  [Ln] FAIL …` 且最后一行 `CHECK-LAYOUT=FAIL (…)`。L4 的判据三架构语义同一（所有 `PT_LOAD` 的 `vaddr − paddr` 平移量一致），只是读数里的平移量常量因架构而异。
- 第四组：PASS 时串口日志里出现 `### TEST_RESULT: PASS test-higher-half ###`（判定标记见 `os/qemu-tests/run_qemu.sh` 的判定段）；失败时同一位置是 `### TEST_RESULT: FAIL test-higher-half ###`，它之前的若干行里，失败项以 `FAIL:` 开头：三架构共有 `SP not at high address`、`SP not at the derived kernel stack top`、`SP not at the architecture's entry alignment`、`FP not zero`，x86_64/aarch64 另有 `PC outside the loaded kernel image`，riscv64 另有 `PC not at high address (riscv64 delta path broken)`；源码只在失败分支打印对应 FAIL 行，没有 `INFO` 输出行。`qemu_int.log` 里另有 `check_exception` 行给出故障类型与地址。
- 第五组：断在 `kmain` 后 `$pc`（x86_64 用 `$rip`）应等于该通路的入口值——v1 send/receive、aarch64 直核与生产 riscv64 直核通路下等于 `nm <工件> | grep kmain` 的符号值（高半）；x86_64/aarch64 测试载体内联形态下是boot-shim 镜像里的低地址；**riscv64 低装高进类测试载体（如 `test-higher-half-riscv64`）链接在低地址**，通用算式是 `$pc = 低地址 nm 值 + delta`（`delta = kern_virt_base − kern_phys_base`），直核通路的 `la` 取得同一低地址后加 `delta`，生产镜像的 `nm` 值本身就是高半 VMA、不另加 `delta`，恒等窗口内的低半读数满足 `低半值 + delta = 高半 VMA`；**VMA=LMA 平铺类**两基址相等、`delta` 为零，PC 同址。以 `test-higher-half-riscv64` 为例：`nm` 给出 `0x80200144`（低地址），载体 `BootReport` 的 `kern_phys_base = 0x80000000`（`DRAM_BASE`）、`kern_virt_base = 0xffffffc000000000`、`delta = 0xffffffbf80000000`，所以跳转后 `$pc = 0x80200144 + delta = 0xffffffc000200144`（高半 VMA）；这里 `delta` 的 `0xffffffbf80000000` 与第三组 L4 读数 `0xffffffbf7fe00000` 相差 `0x200000`，原因是生产脚本的 `KERNEL_PHYS_BASE = 0x80200000`，而测试载体的 `BootReport` 用 `DRAM_BASE = 0x80000000`，两个物理基址差 `0x200000`。`$sp`（x86_64 用 `$rsp`）落在该架构的 `kern_virt_base` 之上（riscv64 取 `kern_stack_top()` 派生值 `0xffffffc000400000`；x86_64 `0xffff8000…`、aarch64 `0xffff8000…`）——两条读数合起来即"跳转与切栈都已生效"的现场证据。

---

复核顺序（先静态、后动态）：

`AT()` 只改 `p_paddr`，不影响高半映射是否建立。排查“分页开启后立刻取指失败、故障地址是高地址”时，先看 `readelf -lW` 的 VMA/LMA 是否一致，再看建根方的 Step 2 是否覆盖了故障地址：直核面是 `arch_boot_impl`，v1 接收链是 shim 的 `build_bootstrap_root_and_enable`；两层都排除后，才怀疑换栈或跳转。

可用以下命令复核：

```bash
# 静态布局：先排除 LMA/VMA 与跨距问题（§6.2）
$ bash os/kernel-image/check-layout.sh all
# 单个工件的段头：对照 p_vaddr / p_paddr / memsz（§6.2）
$ readelf -lW os/target/x86_64-unknown-none/release/kernel
```
预期：check-layout 退出码 0 且末行 CHECK-LAYOUT=PASS；readelf 的 LOAD 平移量与首段 PhysAddr 和 §6.2 第一组一致。

第一条给出布局级结论，第二条给出单段读数；先静态、后动态，能避免把映射问题误判成链接问题。

### 小结

现象 → 小节路由表：

| 现象 | 先去哪里 |
|---|---|
| 取指失败、故障地址在低半或高半 | §6.1 第 1/2 行 → §6.2 第四组（异常日志）、第五组（GDB） |
| 段内容错位、疑似 LMA 重叠 | §6.1 第 3 行 → §6.2 第一组、第二组 |
| 进入 `kmain` 后数据损坏或首次压栈缺页 | §6.1 第 4/5 行 → §6.2 第五组（SP 对照 `kern_stack_top()`） |
| 分页未开就 panic `no kernel page size satisfies the layout` | §6.1 第 6 行 → §6.2 第一组、第三组（L5/L9） |
| 栈回溯异常、模块字节或名称错位 | §6.1 第 7/8 行 → 对照 §5.3 的 `kmain_verify` 与 01 篇 4.4 节 |

x86_64 的 `kernel: arch_boot entered` 是入口标记，不属于 §5.3 的阶段路标；复现串口日志时按阶段路标读进度（`step0 validate ok` 仅直核面打印，v1 路径没有这条不等于未过校验）。

### 术语

- **故障地址**：QEMU 异常日志里的 `CR2`/`stval`/`FAR`；它回答“哪个地址不可访问”。
- **恒等映射移除**：切地址空间后低半映射消失，仍在低半取指的代码会立刻失败。
- **LMA 重叠**：多个 `PT_LOAD` 的 `p_paddr` 相同；现行 GNU ld 会在链接期拒绝。
- **阶段路标**：按顺序出现的 `kernel: v0 enter` → `kernel: step0 validate ok` → `kernel: step1+2 mappings ok`；`step0 validate ok` 仅直核面（`arch_boot_impl`）打印（v1 路径没有这条不等于未过校验），缺路标时按所在链路判断停在哪一步。
## 7. 参见

- C 真值：`minix3/minix/kernel/arch/i386/kernel.lds`、`minix3/minix/kernel/arch/i386/head.S`、`minix3/minix/kernel/arch/i386/pre_init.c`、`minix3/minix/kernel/arch/i386/pg_utils.c`、`minix3/sys/lib/libsa/loadfile_elf32.c`
- Rust 落点：`os/kernel-image/`（三份链接脚本与布局门）、`os/libs/minix-elf/`（ELF 解析）、`os/boot-shim/src/loader.rs`（按装载地址摆放）、`os/kernel/src/lib.rs`（建根、开分页、跳高半）
- 四条不变量 J1–J4 与其问法：§1.2（四个时刻见 §1.1）
- 前篇与后续篇：[01 · 引导器契约](01-boot-shim-bootstrap.md)、[03 · kmain 入口](03-kmain-cstart.md)、[04 · 平台发现](04-platform-discovery.md)

### 7.1 前置与后续篇

Direct Map 的完整建立机制不在本篇：[01 篇](01-boot-shim-bootstrap.md) §4.8 只给启动期概念入口，本篇 §3.6/§4.5 只确认它在跳转前完成；完整机制见 [07 篇](07-cross-space-init.md) §4.4（`establish_boot_dm` 的安装次序、验证与调用点）。

- [01-boot-shim-bootstrap.md](01-boot-shim-bootstrap.md) — 引导器契约、内存记账、`KernelInfo` 字段与来源记录、五条生产通路的发送侧
- [03-kmain-cstart.md](03-kmain-cstart.md) — `kmain` 入口与保护结构初始化
- [04-platform-discovery.md](04-platform-discovery.md) — 平台描述符的解析
- [05-clock-interrupt-init.md](05-clock-interrupt-init.md) — 时钟与中断控制器初始化
- [07-cross-space-init.md](07-cross-space-init.md) — Direct Map 建立与跨地址空间初始化
- [../02-stage-vm/07-pagetable-struct.md](../02-stage-vm/07-pagetable-struct.md) — 页表多级结构与页表接口

### 7.2 关联 C 源码清单

本清单只列主干文件；正文逐段引用的小文件不重复列出，路径见各段行内链接与锚点。

- `minix3/minix/kernel/arch/i386/{kernel.lds,head.S,mpx.S,Makefile.inc,pre_init.c,pg_utils.c,protect.c}`
- `minix3/minix/kernel/main.c`
- `minix3/minix/kernel/{const.h,proto.h}`、`minix3/share/mk/sys.mk`、`minix3/sys/arch/i386/include/asm.h`
- `minix3/minix/kernel/arch/i386/{include/arch_proto.h,exception.c,usermapped_data_arch.c,usermapped_glo_ipc.S}`、`minix3/minix/kernel/usermapped_data.c`
- `minix3/minix/lib/libsys/stacktrace.c`
- `minix3/minix/kernel/arch/earm/{kernel.lds,head.S,mpx.S}`
- `minix3/sys/lib/libsa/loadfile_elf32.c`、`minix3/sys/arch/x86/include/loadfile_machdep.h`
- `minix3/minix/servers/vm/pagetable.c`（[07 篇页表结构](../02-stage-vm/07-pagetable-struct.md)的背景阅读，不在本篇论证链上）
- `minix3/minix/include/arch/i386/include/vm.h`

### 7.3 关联 Rust 源码清单

本清单只列主干文件；逐文件调用点见正文与 §7.5。共 36 个 `.rs` 文件（复算：`bash tools/doc-code-map.sh rewrite-notes/01-stage-kernel/02-higher-half-kernel.md --check`）。

- **链接脚本与镜像组装**：`os/kernel-image/{x86_64,aarch64,riscv64}.ld`、`os/kernel-image/build.rs`、`os/kernel-image/check-layout.sh`
- **自引导面**：`os/kernel-image/src/{main,bootface,bootface_a64,bootface_common}.rs`
- **内核建根与跳转**：`os/kernel/src/boot/higher_half.rs`、`os/kernel/src/arch/{x86_64,aarch64,riscv64}/higher_half.rs`、`os/kernel/src/{lib,boot_policy,boot_alloc,dm_coverage}.rs`
- **ELF 解析与装入**：`os/libs/minix-elf/src/lib.rs`、`os/boot-shim/src/{loader,main,uefi_helpers,opensbi_helpers,uboot_main}.rs`
- **交接与启动信息**：`os/libs/minix-boot/src/{kernel_info,boot_storage,handoff_v1_read}.rs`
- **分页与平台**：`os/arch/src/arch/{boot,direct_map,paging,paging_ext,stacktrace}.rs`、`os/arch/src/lib.rs`、`os/libs/minix-platform/src/arch/aarch64.rs`、`os/plat/src/arm64/early_console.rs`
- **消费者与测试**：`os/servers/rs/src/trap_api.rs`、`os/servers/vfs/src/exec_worker.rs`、`os/servers/vm/src/vm_server.rs`、`os/qemu-tests/test-kernels/kernel/bootstrap/test-higher-half/src/main.rs`、`os/qemu-tests/test-kernels/kernel/bootstrap/test-higher-half-aarch64/src/main.rs`、`os/qemu-tests/test-kernels/kernel/bootstrap/test-higher-half-riscv64/src/main.rs`

### 7.4 构建与回归入口

- 宿主单测：`cd os && cargo test -p minix-elf`；`cargo test -p boot-shim --lib`；`cargo test -p minix-kernel --features mock`
- 布局断言：`bash os/kernel-image/check-layout.sh all`（参数取 `[x86_64|aarch64|riscv64|all]` 之一；L0–L10，CI 的 `kernel-layout-assertions` 作业执行）；CI 定义见 `.github/workflows/kernel-tests.yml`
- 真机门：`os/qemu-tests/run_qemu.sh x86_64 os/target/x86_64-unknown-uefi/release/test-higher-half.efi`、`os/qemu-tests/run_qemu.sh aarch64 <test-higher-half-aarch64.efi>`、`os/qemu-tests/run_qemu.sh riscv64 os/target/riscv64gc-unknown-none-elf/release/test-higher-half-riscv64`；整批入口 `os/qemu-tests/run_all.sh`；说明见 `os/qemu-tests/README.md`
- 诊断复算与 GDB 入口：§6.2 五组命令（`readelf -hW`/`readelf -lW`、`grep -c ': AT('`、`printf`、`check-layout.sh`、`run_qemu.sh`、`gdb-multiarch`）

### 7.5 符号速查（C ↔ Rust ↔ 章节）

按符号查读用（跨篇符号在“相关章节”列标注篇名；本表以正文可解析符号为下限）。本表与正文定义节或其他对照表（§3.1、§4.6）冲突时的完整优先序是：**源码 > 定义节（§3、§4 正文） > 速查表（§7.5）**；速查表只做索引，不裁决落点；表格自身与源码冲突，以源码为准。

| C 侧符号 | Rust 侧对应 | 相关章节 |
|---|---|---|
| `_kern_phys_base` / `_kern_vir_base`（`kernel.lds`） | 三份 `.ld` 的 `KERNEL_HIGH_BASE`/`KERNEL_VIRT_BASE`/`KERNEL_PHYS_BASE`；`loader.rs` 的 `compute_kernel_layout` 现算四量 | §2.1 / §3.1 / §4.1 / §4.2 / §5.2 / §6.2 |
| `_kern_offset`（`kernel.lds`） | 三份 `.ld` 的 `AT()` 算式（x86_64 用 `KERNEL_HIGH_BASE`，aarch64/riscv64 用 `KERNEL_VIRT_BASE`/`KERNEL_PHYS_BASE`） | §2.1 / §3.1 / §4.1 / §6.2 |
| `AT()`（`kernel.lds`） | 三份 `.ld` 输出段的 `AT(...)`；`check-layout.sh` 的 L3c/L4 | §2.1 / §3.1 / §4.1 / §5.2 / §6.1 / §6.2 |
| `SECTIONS` 的 `.text`/`.data`/`.bss` | 三份 `.ld` 输出段、`. = ALIGN(0x200000)` 收口与 `ASSERT`（`__image_end`） | §2.1 / §3.5 / §4.1 / §5.2 |
| `__k_unpaged_` 前缀与 `MINC_OBJS_UNPAGED` | 无同名机制：Rust 按 `p_paddr` 摆放、不分两套命名；C 侧改名规则见 §2.2A 与 §4.6 对照表 | §2.2A / §4.6 |
| `minix3/sys/lib/libsa/loadfile_elf32.c` 的 `loadfile_elf32`/`loadfile`/`internalize_phdr`、`LOADADDR` | 解析器 `os/libs/minix-elf` 的 `parse_ehdr`/`parse_phdr`/`segment_iter`/`ElfError`；`loader.rs` 的 `load_segments_into_phys_memory`/`load_segments_into_buffer` | §2.2 / §3.2 / §4.2 / §5.1 |
| `PT_LOAD`、`p_vaddr`/`p_paddr`/`p_filesz`/`p_memsz` | `SegmentIter` 的输出字段；装载器按 `p_paddr` 写入并清零 `[p_filesz, p_memsz)` | §2.2 / §3.2 / §4.2 / §5.1 / §6.1 |
| `minix3/minix/kernel/arch/i386/head.S` 的 `multiboot_init`/`load_stack` 与 `minix3/minix/kernel/arch/i386/pre_init.c` 的 `pre_init` | `arch_boot` → `arch_boot_impl` → `HigherHalf::jump_to_kmain`；`kmain` 入口交接（`.bss` 副本） | §2.4 / §3.6–§3.8 / §4.3–§4.6 |
| `get_parameters`（`pre_init.c`） | `run_self_boot` 与发送侧 `BootReport`（v1 发送侧归 01 篇） | §2.3 / §4.5 / 01 篇 §4.7 |
| `k_initial_stktop` / `k_initial_stack` | `kern_stack_top`（`derive_kern_stack_top` 派生）与 `kernel_boot_stack_top`（64 KiB 引导栈符号，L7） | §2.5 / §3.3 / §4.3 / §4.6 / §5.2 |
| `minix3/minix/kernel/arch/i386/pg_utils.c` 的 `pg_clear`/`pg_identity`/`pg_mapkernel`/`pg_load`/`vm_enable_paging` | `new_from_page`（`pg_clear` 并入根页清零）+ `plan_kernel_mapping` + `build_bootstrap_root_and_enable` 的 Step 1–3 + `Paging::enable` | §2.3 / §3.6 / §4.3 / §6.1 |
| `pg_identity` 的全 4 GiB 恒等铺法 | Step 1 的最小恒等窗口（`BOOT_IDENTITY_MAP_END` 为 VA 上限；`BootWindows`/窗口表） | §2.3 / §3.6 / §4.3 / §4.6 |
| `CR3`/`CR0.PG`/`CR0.WP`/`CR4.PGE`/`EFER.NXE`（C 的 `CR4.PSE` 在长模式下无对应） | 各架构 `Paging::enable` 与 `build_bootstrap_root_and_enable`（x86_64 置 `EFER.NXE`、`CR0.WP`、`CR4.PGE`，不置 `CR4.PSE`） | §2.3 / §3.6 / §4.3 |
| `I386_BIG_PAGE_SIZE` / `I386_VM_BIGPAGE`（C 的 4 MB 页目录项） | `HugePages` trait（`HUGE_PAGE_SIZE`/`supports_huge_page`/`map_huge`/`split_huge`）；`plan_kernel_mapping`/`KernelMapError::NoKernelPageSize` | §2.3 / §3.4 / §3.5 / §5.2 / §6.1 |
| `__k_unpaged__kern_size` / `_kern_size` | `bootface_common::KERN_SIZE`、三份 `.ld` 的 `__image_end` 与 `ASSERT`（L9 对账） | §2.3 / §2.5 / §3.3 / §3.5 / §4.5 / §5.2 / §5.4 |
| `stacktrace.o`（C 构建对象） | `os/arch/src/arch/stacktrace.rs` 与三架构 `jump_to_kmain` 的清帧指针 | §2.2A / §4.4 / §5.3 / §6.1 |
| `minix3/minix/servers/vm/pagetable.c`（背景） | 页表结构与接口见 07 篇 | §2.3 / §7.1 |
| `minix3/minix/kernel/arch/earm/{kernel.lds,head.S,mpx.S}`（ARM32 对照） | 三架构统一 `HigherHalf` 契约；ARM32 差异在 §2.7 | §2.2A / §2.7 / §3.7 / §4.4 |
| —（Rust 侧符号） | `compute_kernel_layout`：从 ELF 现算 `kern_phys_base`/`kern_virt_base`/`kern_size`/`entry_point`，产出 `KernelImage`/`KernelLoadResult` | §3.1 / §3.2 / §3.3 / §4.2 / §5.1 |
| —（Rust 侧符号） | `parse_ehdr` / `parse_phdr` / `SegmentIter::new` / `SegmentIter::next` / `Elf64Ehdr` / `Elf64Phdr` / `LoadSegment` / `ElfError`：自建解析器（12 个错误变体） | §3.2 / §4.2 / §5.1 |
| —（Rust 侧符号） | `rust_image_main`：独立镜像分道入口（aarch64/riscv64 按特性分臂；x86_64 走 `arch_boot_resume_v1`） | §4.5 / §4.5.1 |
| —（Rust 侧符号） | `load_segments_into_phys_memory` / `load_segments_into_buffer`：物理内存与缓冲区孪生装载器；`first_overlapping_pair`/`first_source_destination_overlap` 两道校验 | §3.1 / §3.2 / §4.2 / §4.6 / §5.1 |
| —（Rust 侧符号） | `KernelImage` / `ValidatedKernelImage` / `KernelLoadResult` / `KernelLayout`：装载结果、校验凭据与策略布局输入 | §3.1 / §3.2 / §4.2 / §4.3 |
| —（Rust 侧符号） | `load_vm_elf` / `load_elf_into`：解析器在内核侧装载用户 ELF 的调用点 | §3.2 |
| —（Rust 侧符号） | `KERNEL_ENTRY_ANCHOR`：`minix_kernel::arch_boot` 的函数指针锚点（`KEEP(*(.rodata.kernel_anchor))` 与 L8） | §4.1 / §4.5 / §5.2 |
| —（Rust 侧符号） | `derive_kern_stack_top` / `KernelInfo::kern_stack_top`：栈顶派生与 16 字节对齐前提 | §3.3 / §4.3 / §4.4 / §5.2 / §6.2 |
| —（Rust 侧符号） | `boot_validate_and_prepare`：建根前校验与子步路标 | §3.3 / §3.5 / §3.7 / §4.3 / §4.5 / §5.4 |
| —（Rust 侧符号） | `BootAlloc` / `resume_boot_pt_alloc`：引导页表分配游标与 `resume` 换手转发 | §3.6 / §4.5 / §4.5.1 |
| —（Rust 侧符号） | `build_bootstrap_root_and_enable`：Step 1 恒等窗口、Step 2 高半、Step 2b/2c 设备窗口、Step 3 `enable` | §3.6 / §4.3 / §4.5 |
| —（Rust 侧符号） | `BOOT_IDENTITY_MAP_END` / `MMIO_VA_BASE` / `switch_address_space` / `use_high_mmio_window` / `PteChannel`：建根与地址空间切换的边界点 | §4.3 / §4.5 |
| —（Rust 侧符号） | `arch_boot` / `arch_boot_impl` / `arch_boot_finish`：直核自引导入口链 | §3.6 / §3.7 / §3.8 / §4.3 / §4.5 / §4.6 / §6.1 |
| —（Rust 侧符号） | `arch_boot_resume_v1` / `resume_after_v1_decode` / `resume_additive`：v1 接收面，只在活动根上追加、不重建根 | §3.8 / §4.5 |
| —（Rust 侧符号） | `HigherHalf` trait / `X86_64HigherHalf` / `AArch64HigherHalf` / `Riscv64HigherHalf`：成对换栈与跳 `kmain` | §3.7 / §4.4 / §4.5 / §4.6 |
| —（Rust 侧符号） | `jump_to_kmain`：三架构跳转实现（x86_64 `call`、aarch64 `br`、riscv64 `delta` 路径） | §3.7 / §4.3 / §4.4 / §4.5 / §5.4 / §6.1 |
| —（Rust 侧符号） | `kmain_verify`：测试载体入口 SP/PC/FP 验证（五项判据） | §3.7 / §4.5 / §5.3 / §5.4 / §6.1 |
| —（Rust 侧符号） | `run_self_boot` / `bootface_a64` / `bootface_common::KERN_SIZE`：riscv64 与 aarch64 自引导共用壳 | §4.5 |
| —（Rust 侧符号） | `place_modules`：模块按名搬运进 bump 页与物理名字池 | §4.5 |
| —（Rust 侧符号） | `establish_boot_dm`：Direct Map 覆盖建立（完整机制见 07 篇） | §4.5 / §7.1 |
| —（Rust 侧符号） | `KernelInfo` / `BootReport` / `report`：接收侧 `.bss` 副本、发送侧借用视图与 `store_kernel_info` 落盘 | §3.3 / §4.5 / §5.3 / §6.2 |
| —（Rust 侧符号） | `init_protection` / `init_clock_and_interrupts`：`kmain` 后续阶段入口（`init_protection` 细节属 03 篇，`init_clock_and_interrupts` 细节属 05 篇） | §4.5 / 03 篇 / 05 篇 |
| —（Rust 侧符号） | `MODULE_NAMES` / `BOOT_MODULE_PROC_NRS`：模块名与进程号顺序契约（跨 01 篇） | §6.1 / 01 篇 §4.4 |
| —（Rust 侧符号） | `_start`：三份 `.ld` 的 `ENTRY(_start)` 与 `main.rs` 的入口 `global_asm!` 序列 | §3.1 / §4.1 / §4.5 / §5.2 |
| —（Rust 侧符号） | `__bss_start` / `__bss_end` / `kernel_boot_stack_bottom` / `kernel_boot_stack_top` / `__image_end`：链接期边界、64 KiB 引导栈符号与收口上界（三份 `.ld` 与 `main.rs`） | §3.1 / §3.3 / §3.5 / §4.1 / §4.5 / §5.2 |
| —（Rust 侧符号） | `kmain`：各启动通路的共同终点，入口校验 `.bss` 副本 | §4.4 / §4.5 / §6.1 |
| —（Rust 侧符号） | `map_huge`：大页安装实现（各架构 `HugePages` 实现） | §3.4 / §4.1 / §4.3 / §6.1 |
| —（Rust 侧符号） | `PageTableError::AlreadyMapped`：重复安装同一叶时的返回（建表/映射的直接语义） | §3.4 / §3.6 / §4.1 / §4.3 |
| —（Rust 侧符号） | `BootHandoffV1` / `enter_kernel_image_v1`：固定宽度 wire 信封与跨镜像入口跳转 | §3.0 / §3.1 / §4.5 / §4.5.1 |
| —（Rust 侧符号） | `plan_boot_pages` / `BootPageSupport`：页尺寸规划与能力快照 | §3.4 / §3.5 / §4.3 |
| —（Rust 侧符号） | `identity_device_windows` / `device_window_regions`：Step 1/2c 设备窗口边界 | §4.3 |
| —（Rust 侧符号） | 布局断言 L0–L10：`check-layout.sh`（L0/L1/L2、L3a/b/c、L4、L5、L6a/b/c、L7、L8、L9、L10） | §5.2 / §5.4 / §6.2 |
| —（Rust 侧符号） | 真机载体 `test-higher-half` / `-aarch64` / `-riscv64`：入口面与 `kmain_verify` | §5.3 / §5.4 / §6.2 |
