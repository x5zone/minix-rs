# 02-higher-half-kernel — C 源码事实（fact）

> _dims: 准确性优先，不要求文风。锚点路径相对仓库根；行号不手写。

## F1 链接与装载的双基址

- `minix3/minix/kernel/arch/i386/kernel.lds` 的 `_kern_phys_base`/`_kern_vir_base` 双基址与 `AT()` 装载地址给出镜像在链接与装载两个时刻的身份。
- `minix3/minix/kernel/arch/i386/kernel.lds:SECTIONS` 的 `.text`/`.data` 段布局与 `_kern_vir_base` 偏移决定符号值与物理摆放的对账。
- `minix3/minix/kernel/arch/i386/kernel.lds:SECTIONS` 的 `.bss` 段内 `__k_unpaged__kern_size = . - _kern_vir_base`、`_kern_size = __k_unpaged__kern_size`，段末 `_end = .`；`minix3/minix/kernel/arch/i386/pg_utils.c:pg_mapkernel` 以 `&_kern_size` 作为 `kern_kernlen` 的映射长度来源。

覆盖: ML-1, ML-2

## F2 交接寄存器

- x86-32 入口用 `%eax` 放 info 魔术值、`%ebx` 放 multiboot_info 地址：`minix3/minix/kernel/arch/i386/head.S:multiboot_init`。

覆盖: ML-2

## F3 运行期地址与高半控制流

- `minix3/minix/kernel/arch/i386/pre_init.c:pre_init` 的 `pg_identity`/`pg_mapkernel` 与 `minix3/minix/kernel/arch/i386/pg_utils.c:vm_enable_paging` 建立恒等映射与高半；`minix3/minix/kernel/arch/i386/head.S:multiboot_init` 末段换栈跳 `kmain` 完成控制流进入高半。Direct Map 的完整机制归 `07-cross-space-init`，不属本篇。

覆盖: ML-3

## F4 ELF 程序头与段装载

- `minix3/sys/lib/libsa/loadfile_elf32.c:loadfile` 遍历程序头：只处理 `p_type == PT_LOAD` 且带 `PF_W|PF_X` 的段，用 `p_vaddr` 作为读入目标并在首个数据段（`marks[MARK_DATA] == 0` 时）记录 `marks[MARK_DATA] = LOADADDR(phdr[i].p_vaddr)`；`minix3/sys/lib/libsa/loadfile_elf32.c:internalize_phdr` 按 32/64 位 ELF 宽度拷贝 `p_vaddr` 与 `p_paddr`。

覆盖: ML-2
