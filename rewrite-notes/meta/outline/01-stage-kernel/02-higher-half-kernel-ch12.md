# 02-higher-half-kernel — Ch1&&Ch2 大纲

## 本质 / 大纲原则

同一份内核镜像在四个时刻以四种身份出现（链接符号、装载段体、运行期地址、跳入 kmain 的入口）；x86-32 与 ARM32 两条真实路径的进入机制各异，链接/装载/映射事实按 x86-32 C 源展开（ARM32 在 §2.7 对照入口），riscv64 只作示意；都必须回答同一问题：这四个时刻靠什么保证不脱节（J1–J4）。

## 构件声明

| Ch | 章首第一句 | 小结 | 术语候选 | 失败对照 |
|---|---|---|---|---|
| Ch1 | 本篇承接 01 篇的交接载荷，回到镜像自身的地址身份：同一份 ELF 在四个时刻如何不脱节。 | 需要 —— 镜像四时刻模型与 J1–J4 是后续实现章不重述的总纲（§1.2 小结回收）。 | PT_LOAD：装载器唯一处理的段类型；VMA（`p_vaddr`）/LMA（`p_paddr`）：链接与装载对账的两端；恒等映射：虚拟地址等于物理地址的映射（开分页后仍可继续从低地址取指的基础）；高半：内核最终运行的地址区间 | 无（失败对照归 Ch3 设计章） |
| Ch2 | Ch2 把 Ch1 的四时刻模型落到 C 源，逐项给出链接、装载、运行期映射与入口事实，为 Ch3 设计对照提供依据。 | 需要 —— 四条不变量在 C 源中的落点，为 Ch3 设计对照提供事实（§2.8 小结回收）。 | PT_LOAD：装载器唯一处理的段类型；VMA（`p_vaddr`）/LMA（`p_paddr`）：链接与装载对账的两端；恒等映射：虚拟地址等于物理地址的映射（开分页后仍可继续从低地址取指的基础）；高半：内核最终运行的地址区间（在 C 源中逐一定位） | 无（失败对照归 Ch3 设计章） |
| Ch3 | 不在本篇，只作失败对照回指。 | 不需要 —— 本篇不写 Ch3，失败对照在 Ch3 设计章单独展开。 | 无 | 失败对照在 Ch3 设计章 |

（构件声明按 Ch1/Ch2/Ch3 逐章列示；Ch1/Ch2 共用同一组术语但在 C 源中分别定位。）

## Ch1 大纲（理论）

### 1.0 问题与范围

- 讲什么：界定问题与 J1–J4 四条对账不变量（四时刻在 §1.1 展开）：J1 平移一致（同一组可加载段 `vaddr − paddr` 相等，其中 `vaddr`/`paddr` 为虚拟地址与装载地址；高半段组与低半 unpaged 段组各自组内一致，分组见 §2.1）、J2 跨距与粒度（镜像跨距按大页向上取整映射；引导栈（`k_initial_stack`）落在被映射的末段，落点见 §2.4）、J3 映射先于进入（进入高半前取指、栈、数据已映射）、J4 换栈与跳转成对且不返回。范围边界：本篇不重复 01 篇的交接载荷机制；Direct Map 归 07 篇，本篇只在接口处给指针。
- 学会什么：能复述 J1–J4，并说出本篇不覆盖的 01/07 范围；四时刻在 §1.1 展开。
- 代码锚点：无（理论章；J1–J4 的 C 落点见 §2.1–§2.4）
- 教学要点：先界定问题与范围，不先列链接脚本细节；四时刻见 §1.1。

### 1.1 镜像的四个时刻

- 讲什么：链接器符号表、装载器 `PT_LOAD` 物理段、开分页后的运行期地址、kmain 入口四态；每态给一条可核对的「身份、地址来源与展开位置」（VMA 指虚拟地址、LMA 指装载地址）：链接符号 VMA（§2.1）、装载器 `p_vaddr`/`p_paddr`（§2.2）、恒等/高半映射（§2.3）、换栈跳转（入口寄存器与换栈见 §2.4）。恒等映射是虚拟等于物理的映射；高半是内核链接后的高地址虚拟区间（展开见 §2.3）。
- 学会什么：能为一枚 ELF 文件标出四个时刻各自的地址来源（VMA/LMA、映射后地址、入口 SP/PC）。
- 代码锚点：`minix3/minix/kernel/arch/i386/kernel.lds:_kern_phys_base`、`minix3/minix/kernel/arch/i386/kernel.lds:_kern_vir_base`、`minix3/sys/lib/libsa/loadfile_elf32.c:loadfile`、`minix3/minix/kernel/arch/i386/pre_init.c:pre_init`、`minix3/minix/kernel/arch/i386/head.S:multiboot_init`、`minix3/minix/kernel/main.c:kmain`
- 教学要点：用“谁看见这份镜像”四问串起来；第三态见 §2.3、第四态见 §2.4。

### 1.2 小结

- 讲什么：回收四时刻与 J1–J4 的总纲，指出 Ch2 将逐项给出 C 落点。
- 学会什么：能复述四时刻、J1–J4 与各态展开位置。
- 代码锚点：`minix3/minix/kernel/arch/i386/kernel.lds:_kern_phys_base`、`minix3/minix/kernel/arch/i386/kernel.lds:_kern_vir_base`、`minix3/sys/lib/libsa/loadfile_elf32.c:loadfile`、`minix3/minix/kernel/arch/i386/pre_init.c:pre_init`、`minix3/minix/kernel/arch/i386/head.S:multiboot_init`、`minix3/minix/kernel/main.c:kmain`
- 教学要点：不新增事实，只回收总纲。

## Ch2 大纲（C 源码分析）

（本章按链接→装载→运行期映射→入口展开（§2.1→§2.2→§2.3→§2.4），§2.7 为 ARM32 对照、§2.8 为小结；§2.7/§2.8 编号沿用上游大纲；各节给出 J1–J4 的 C 落点。）

### 2.1 kernel.lds 双地址与 AT()

- 讲什么：`_kern_phys_base = 0x00400000`、`_kern_vir_base = 0xF0400000`、`_kern_offset` 与 `AT()` 装载地址；以 `.text` 的 `AT(ADDR(.text) - _kern_offset)` 走一遍对账（对应 J1：同一组可加载段 `vaddr − paddr` 平移一致）。分组边界：`. += _kern_offset` 之前的 `.unpaged_*` 段组 `vaddr − paddr = 0`，之后的段（含 `.text`）`vaddr − paddr = _kern_offset`，各自组内一致。
- 学会什么：能核对符号值与物理摆放的对账。
- 代码锚点：`minix3/minix/kernel/arch/i386/kernel.lds:_kern_phys_base`、`minix3/minix/kernel/arch/i386/kernel.lds:_kern_vir_base`、`minix3/minix/kernel/arch/i386/kernel.lds:_kern_offset`、`minix3/minix/kernel/arch/i386/kernel.lds:SECTIONS`
- 教学要点：先讲两个基址含义再讲 `AT()` 偏移；失败形态是漏写 `AT()` 时段被装到虚拟地址；`_kern_size`/`_end` 归 §2.3。

### 2.2 ELF 程序头与段装载

- 讲什么：`loadfile_elf32.c:loadfile` 只处理 `p_type == PT_LOAD` 且 `p_flags` 至少置 `PF_W`/`PF_X` 之一（`(p_flags & (PF_W|PF_X)) != 0`）的段；以 `p_vaddr` 为读入目标，首个数据段（`marks[MARK_DATA] == 0` 时）记 `marks[MARK_DATA] = LOADADDR(phdr[i].p_vaddr)`；`internalize_phdr` 按 32/64 位宽度拷贝 `p_vaddr` 与 `p_paddr`；`READ` 展开为 `LOADADDR(p_vaddr)`＝`(p_vaddr & 0x07ffffff) + offset`（正常路径 `offset=0`），掩码后的值等于 `p_paddr`，这一步正是与 §2.1 的 `AT()` 对账的桥（J1 的装载侧落点）。
- 学会什么：能说出装载器筛选哪些段、用哪个字段做读入目标、`p_paddr` 与 `AT()` 如何对账。
- 代码锚点：`minix3/sys/lib/libsa/loadfile_elf32.c:loadfile`、`minix3/sys/lib/libsa/loadfile_elf32.c:internalize_phdr`、`minix3/sys/arch/x86/include/loadfile_machdep.h:LOADADDR`
- 教学要点：`PT_LOAD` 是唯一装载类型；用 `p_vaddr` 与 `p_paddr` 区分 VMA/LMA；失败形态是装载地址与链接 `AT()` 不一致。

### 2.3 pre_init 与高半

- 讲什么：三步：① `pg_identity` 对整张页目录（1024×4MB）做恒等映射，`mem_high_phys` 以上的项标 PWT/PCD 非缓存；失败形态是恒等映射缺项时 `vm_enable_paging` 开分页后取指即缺页；② `pg_mapkernel` 用 `_kern_size`（`.bss` 段内 `__k_unpaged__kern_size`/`_kern_size`，段末 `_end`）按 4MB 大页向上取整建立高半映射，覆盖到 `.bss` 尾段的初始栈区（J2 跨距与粒度；栈落点见 §2.4）；③ 映射先于 `pg_load`（装 CR3）与 `vm_enable_paging` 开分页（J3 映射先于进入）。Direct Map 只在接口处给指针，完整机制归 07 篇。
- 学会什么：能重建建表与开分页次序并指出映射长度来源。
- 代码锚点：`minix3/minix/kernel/arch/i386/pre_init.c:pre_init`、`minix3/minix/kernel/arch/i386/pg_utils.c:pg_identity`、`minix3/minix/kernel/arch/i386/pg_utils.c:pg_mapkernel`、`minix3/minix/kernel/arch/i386/pg_utils.c:pg_load`、`minix3/minix/kernel/arch/i386/pg_utils.c:vm_enable_paging`、`minix3/minix/kernel/arch/i386/kernel.lds:_kern_size`
- 教学要点：先讲恒等映射，再讲高半映射与开分页次序；失败形态是映射未先于开分页。

### 2.4 head.S 入口寄存器与换栈跳转

- 讲什么：入口 `%eax` 放 `MULTIBOOT_INFO_MAGIC`（`0x2BADB002`）、`%ebx` 指向 `multiboot_info`；`pre_init` 断言魔术值不符即失败，返回时 `%eax`=kinfo。返回后 `head.S` 换到 `k_initial_stktop`：该栈 `k_initial_stack`（锚点 `mpx.S:k_initial_stack`）定义在 `mpx.S` 的 `.bss` 段；随后 `push $0`、`push %eax`（kinfo）后 `call kmain`（J4 换栈与跳转成对且不返回；建表与映射次序见 §2.3）。两种寻址分别为：`mov $k_initial_stktop, %esp` 携带绝对地址，`call kmain` 是链接期算好的相对位移（`S − (P + 5)`，落点 = 当前 PC + 位移）。Direct Map 只在接口处给指针，完整机制归 07 篇。
- 学会什么：能说出入口寄存器约定、换栈与跳转的两种寻址，以及 J4 的 C 源落点。
- 代码锚点：`minix3/minix/kernel/arch/i386/head.S:multiboot_init`、`minix3/minix/kernel/arch/i386/mpx.S:k_initial_stack`、`minix3/minix/kernel/arch/i386/pre_init.c:pre_init`、`minix3/minix/kernel/main.c:kmain`
- 教学要点：寄存器是跨时刻交接的载体；`KernelInfo` 内容归 01 篇，这里只讲指针；先讲入口约定，再讲换栈与 `call` 的两种寻址；失败形态是魔术值不符时 `pre_init` 断言失败。

### 2.7 ARM32 对照

- 讲什么：一对真实对照：x86-32 侧：入口 `%ebx`/`%eax` 压栈 → `pre_init`；返回 `%eax`=kinfo，换栈后 `push $0`/`push %eax` → `call kmain`（详见 §2.4/§2.3）；ARM32 `head.S` 以 `r0`/`r1` 传入 `pre_init`（`int argc, char **argv`）后 `bl pre_init`，返回的 `kinfo` 指针在 `r0`，随后 `ldr sp, =k_initial_stktop`、`mov r1, #0`、`push {r1}`、`ldr r2, =_C_LABEL(kmain)` 与 `bx r2` 进入 `kmain`。
- 学会什么：能并列说出 x86-32 与 ARM32 入口寄存器与换栈跳转的两处差异，并判定二者满足同一语义（实现各异、语义同一）。
- 代码锚点：`minix3/minix/kernel/arch/earm/head.S:multiboot_init`、`minix3/minix/kernel/arch/earm/pre_init.c:pre_init`、`minix3/minix/kernel/arch/i386/head.S:multiboot_init`、`minix3/minix/kernel/arch/i386/pre_init.c:pre_init`
- 教学要点：并列两架构入口，先讲共同语义再讲同一语义下的实现差异；riscv64 只作示意，不展开移植细节。

### 2.8 小结

- 讲什么：回收 §2.1–§2.4 与 §2.7 的 C 事实与 J1–J4 落点，交给 Ch3 设计对照。
- 学会什么：能按四时刻说出各自 C 源位置与不变量落点。
- 代码锚点：`minix3/minix/kernel/arch/i386/kernel.lds:_kern_phys_base`、`minix3/minix/kernel/arch/i386/kernel.lds:_kern_vir_base`、`minix3/sys/lib/libsa/loadfile_elf32.c:loadfile`、`minix3/minix/kernel/arch/i386/pre_init.c:pre_init`、`minix3/minix/kernel/arch/i386/head.S:multiboot_init`、`minix3/minix/kernel/main.c:kmain`
- 教学要点：不引入新事实，只回收。

三架构: §2.7 对照 x86-32 与 ARM32 的入口寄存器与栈（实现各异、语义同一）；链接与装载双基址、恒等映射到高半的控制流为 x86-32 事实（§2.1–§2.4），riscv64 只作示意。

## Ch3（不在本篇）

失败对照在 Ch3 设计章；本大纲只写 Ch1&&Ch2，局部失败形态可作教学反例，失败对照只在 Ch3。
