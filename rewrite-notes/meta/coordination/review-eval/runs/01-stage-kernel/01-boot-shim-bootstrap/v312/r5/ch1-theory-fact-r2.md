DOC: 01-boot-shim-bootstrap.md
CHAPTER: 1
INPUT-SHA256: b5361b7291804d6be55f6b4427b553083d07f9920939107398653ad8fdf2abfe
HARD-REJECTIONS: 0
VERDICT: PASS

## 0. 输入与判据

- 切片：`/home/xzhao/github/minix-rs/tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-65c52a6d.md`。`sha256sum` 复核为 `b5361b7291804d6be55f6b4427b553083d07f9920939107398653ad8fdf2abfe`，与指定值一致。
- 前次报告：`/home/xzhao/github/minix-rs/rewrite-notes/meta/coordination/review-eval/runs/01-stage-kernel/01-boot-shim-bootstrap/v312/chapters/ch1/theory-fact.md`（HARD-1/2/3，INPUT-SHA256 `11905f6d…`）。
- C 真值：`minix3/minix/kernel/arch/i386/pre_init.c`、`minix3/minix/kernel/arch/earm/pre_init.c`、`minix3/minix/kernel/arch/i386/kernel.lds`、`minix3/minix/kernel/arch/i386/pg_utils.c`、`minix3/sys/arch/i386/stand/lib/exec.c`、`minix3/minix/kernel/main.c`、`minix3/minix/kernel/arch/i386/protect.c`。
- Rust 侧只用于核对“本章所属文档自己的 Rust 交接”：`os/libs/minix-boot/src/handoff_v1.rs`、`os/boot-shim/src/uefi_helpers.rs`、`os/boot-shim/src/loader.rs`、`os/boot-shim/src/opensbi_helpers.rs`、`os/libs/minix-boot/src/kernel_info.rs`。
- HARD 判据沿用前次：断言与实际交接（C 源，或本章所属文档自己的 Rust 交接）相反，或按字面无法被任何真实交接满足。SOFT 判据：作为设计要求可以成立，但相对 C 过强、缺少范围限定或需要补一句“Rust 新增”。
- 本报告是本次任务唯一写入的文件；未修改切片、C 源或 Rust 代码。

## 1. HARD-1（I1 把发送侧地址当临时定位符，并区分物理/虚拟失败面）— FIXED

- 第 36 行 I1 已改写为“接收方最终不能依赖发送侧维护的地址（虚拟或物理）；发送侧地址只能作为临时定位符，所指内容必须在发送侧内存可被复用之前复制到接收方拥有的存储，复制完成后不得再解引用”。可检查问法也从“有没有指针”改成“复制完成后，接收方还有没有继续解引用发送侧地址”。
- 第 47 行明确“承载它的记录里可以出现发送侧地址作为定位符”，并给出两类失败面：“物理指针在发送侧内存复用后可能静默读到旧内容；虚拟指针还可能在接收方页表里没有映射而直接页错误”。这正是前次要求补的区分。
- 第 51 行把失败条件写成“没有复制内容，或复制完成后仍继续解引用它”；第 96 行示例改为“若只是用指针定位并已复制，I1 成立”，旧的“记录里放的是指针，直接拒绝”已不存在。
- 第 107 行小结与第 118、120 行术语同步为“可以携带发送侧地址作为临时定位符，复制完成后不得再解引用”。
- C 侧核对：`pre_init.c:108` 先整份复制 `multiboot_info`，随后 `:129` 解引用 `mi_cmdline`、`:170-171` 解引用 `mi_mods_addr`、`:177-182` 遍历 `mmap_addr`；复制完成后，`main.c:160-162` 与 `protect.c:288` 只读 `mi_mods_count` 标量，不再解引用这些发送侧地址。C 的实际行为正好落在新 I1 允许的“临时定位符 + 受时限约束的复制”之内。
- 结论：前次 HARD-1 已修复。

## 2. HARD-2（角色按路径分记，含 C ARM `setup_mbi`）— FIXED

- 第 18 行已改成路径分记：C x86 是“固件 E820 声明、引导器发送/转交/写入记录”；C ARM 是“内核 `setup_mbi` 用常量自造一条可用区间，内核同时是声明者、写入者、发送侧与所有者”；Rust 的 UEFI/DTB 腿是“固件声明原始区间，boot-shim 分类、派生并发布”。不再用一句无条件通则覆盖三条路径。
- 第 28 行同步：“C x86 的交接结构由引导器写入；C ARM 由内核 `setup_mbi` 自造；Rust 由 boot-shim 构造 `BootReport` 并发布”。
- 第 89–90 行示例已限定为“本示例按 C x86 的分工设定”“本示例按 x86 的时序设定”，并给出“C ARM 的反例见 §2.7”的交叉引用；`rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md:491` 确有“2.7 ARM32 对照：自己造一份 multiboot”。
- C 侧核对：`earm/pre_init.c:184-185` 的 `MB_MMAP_START 0x80000000`/`MB_MMAP_SIZE 0x10000000`，`:190-216` 的 `setup_mbi` 先 `memset` 再置 `MODS | MEM_MAP | CMDLINE`，`:207` 只把 `bootargs` 接到命令行，`:232` 在 `get_parameters` 第一件事调用 `setup_mbi`。这与第 18 行的 ARM 描述一致。
- 结论：前次 HARD-2 的核心（无条件的“固件声明、引导器转交”通则）已修复。第 45 行“C ARM 的 `setup_mbi` 就是三者重合的例子”措辞偏紧：若“三者”严格指声明者/转交者/所有者，`setup_mbi` 自造内存图，并不是内存图的单纯转交者；但内核确实把 `bootargs` 原样接成命令行（`:207`），按“同一方在一条记录的不同字段上分别承担三种角色”的读法可以成立。这属于 SOFT 措辞问题，不构成与实际交接相反的 HARD。

## 3. HARD-3（镜像位置：C 侧链接布局；Rust v1 wire 三个跨度）— FIXED

- 第 20 行仍说“镜像位置由链接布局重建”，但第 28 行已给出 C/Rust 分界：“C 侧不把镜像位置放进交接结构；Rust 跨镜像腿把 `kern_virt_base`、`kern_phys_base`、`kern_size` 三个链接派生值写进 wire，接收侧按值校验”，并说明“可重建的数据在 C 侧不必跨边界复制，Rust 跨镜像腿仍复制三个跨度值”。
- 第 45 行同样分界：“镜像位置：C 侧由链接布局重建，只核对物理区间与来源，不作为交接结构载荷参与 I1/I3；Rust 跨镜像腿把三个链接派生值作为 wire 字段交付，按值参与 I1/I3。”
- 第 104 行小结“（C 侧由链接布局重建，Rust 跨镜像腿作为 wire 字段交付）”、第 25 行表项“C 侧只查模块/内核重叠，Rust 另查镜像落在可用区间内”均与上述分界一致。
- C 侧核对：`kernel.lds:4-6` 定 `_kern_phys_base`/`_kern_vir_base`/`_kern_offset`；`pre_init.c:100-103` 与 `pg_utils.c:14-16` 从链接符号取 `kernbase`/`kernsize`；`pre_init.c:196-197` 把内核登记成第 M+1 个模块；`exec.c:787` 的 `multiboot()` 只传 `vtophys(mbi)`，`mbi` 本身没有镜像位置字段。C 侧“由链接布局重建、不靠交接结构”成立。
- Rust 侧核对：`handoff_v1.rs:300-302` 有 `kern_virt_base`/`kern_phys_base`/`kern_size` 三个 wire 字段，`:330-332` 有对应偏移常量；`loader.rs:253-292` 从 ELF PT_LOAD 段计算三个跨度；`uefi_helpers.rs:1134` 与 `:1239` 以 `storage.report(kern.kern_virt_base, kern.kern_phys_base, kern.kern_size)` 写入；`kernel_info.rs:308-309` 校验 `kern_size > 0`，`:556-573` 校验内核跨度落在 `memmap` 或 `reserved_regions` 内。Rust 侧“三个链接派生值作为 wire 字段交付”成立。
- 结论：前次 HARD-3 已修复。

## 4. 新事实矛盾复检 — 无新增 HARD

逐条复核本次改写新增或改写的断言语义，未发现与 C 源或 Rust 交接相反的新 HARD。以下是仍建议收紧的 SOFT，均不阻断：

1. 第 24 行“C 的内核记录只保留可用项”：Multiboot mmap 主路径确实在 `pre_init.c:181` 以 `mm_type != MULTIBOOT_MEMORY_AVAILABLE` 过滤；但 `pre_init.c:184-187` 的粗档回退用 `mem_lower`/`mem_upper` 直接建区间，本文档 §2.8（`rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md:579`）也写“粗档可能含保留区”。建议限定为“C 的 mmap 细档只保留可用项”。
2. 第 28 行“Rust 由 boot-shim 构造 `BootReport` 并发布”：对 UEFI 与 U-Boot/DTB 的 boot-shim 腿成立（`uefi_helpers.rs:1134`、`:1239`，`opensbi_helpers.rs:426`）；但 `handoff_v1_write.rs:141-143` 注释说明两个 direct-core face 根本不调用 envelope writer，direct-core 腿没有 boot-shim 发送侧。第 18 行已把 Rust 限定为“UEFI/DTB 腿”，第 28 行可读作同一范围的简写；若按全称读，建议改成“Rust 的 boot-shim 腿”。
3. 第 94 行“镜像位置在 C 侧按来源与物理区间检查通过”：C 没有来源记录，也没有独立的镜像覆盖检查；第 25、45 行已明确“C 侧只查模块/内核重叠”“I4 的版本/来源/镜像覆盖是 Rust 新增门”。把第 94 行读成“本章按 I2/I4 的问法对 C 侧事实做概念核对”可以成立；若指 C 代码检查，建议改为“按链接布局来源与模块/内核重叠检查通过”。
4. 第 45 行“三者重合”见 §2 的 SOFT 说明。

这四项都属于范围限定或措辞精度问题，不是“断言与实际交接相反”，也没有达到“按字面无法被任何真实交接满足”的程度。

## 5. Replay

以下命令均在 `/home/xzhao/github/minix-rs` 执行；输出为实际结果。

```text
$ sha256sum /home/xzhao/github/minix-rs/tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-65c52a6d.md
b5361b7291804d6be55f6b4427b553083d07f9920939107398653ad8fdf2abfe  /home/xzhao/github/minix-rs/tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-65c52a6d.md

$ rg -n "mbi->(mi_cmdline|mi_mods_addr|mmap_addr)" minix3/minix/kernel/arch/i386/pre_init.c
129:		memcpy(cmdline, (void *) mbi->mi_cmdline, BUF);
170:	memcpy(&cbi->module_list, (void *) mbi->mi_mods_addr,
177:	        for (mmap = (multiboot_memory_map_t *) mbi->mmap_addr;

$ rg -n "MB_MMAP_START|MB_MMAP_SIZE|setup_mbi|mbi->cmdline" minix3/minix/kernel/arch/earm/pre_init.c
184:#define MB_MMAP_START 0x80000000
185:#define MB_MMAP_SIZE  0x10000000 /* 256 MB */
190:void setup_mbi(multiboot_info_t *mbi, char *bootargs)
207:	mbi->cmdline = (u32_t) bootargs;
232:	setup_mbi(mbi, bootargs);

$ rg -n "_kern_phys_base|_kern_size" minix3/minix/kernel/arch/i386/kernel.lds minix3/minix/kernel/arch/i386/pg_utils.c minix3/minix/kernel/arch/i386/pre_init.c
minix3/minix/kernel/arch/i386/pg_utils.c:15:static phys_bytes kern_phys_start = (phys_bytes) &_kern_phys_base;
minix3/minix/kernel/arch/i386/pg_utils.c:16:static phys_bytes kern_kernlen = (phys_bytes) &_kern_size;
minix3/minix/kernel/arch/i386/pre_init.c:102:	phys_bytes kernbase = (phys_bytes) &_kern_phys_base,
minix3/minix/kernel/arch/i386/pre_init.c:103:		kernsize = (phys_bytes) &_kern_size;
minix3/minix/kernel/arch/i386/pre_init.c:196:	cbi->module_list[k].mod_start = kernbase;
minix3/minix/kernel/arch/i386/pre_init.c:197:	cbi->module_list[k].mod_end = kernbase + kernsize;
minix3/minix/kernel/arch/i386/kernel.lds:4:_kern_phys_base = 0x00400000;
minix3/minix/kernel/arch/i386/kernel.lds:6:_kern_offset = (_kern_vir_base - _kern_phys_base);

$ rg -n "kern_virt_base|kern_phys_base|kern_size" os/libs/minix-boot/src/handoff_v1.rs | head -6
300:    pub kern_virt_base: WireVirtAddr,
301:    pub kern_phys_base: WirePhysAddr,
302:    pub kern_size: u64,
330:    pub const KERN_VIRT_BASE: usize = offset_of!(BootHandoffV1, kern_virt_base);
331:    pub const KERN_PHYS_BASE: usize = offset_of!(BootHandoffV1, kern_phys_base);
332:    pub const KERN_SIZE: usize = offset_of!(BootHandoffV1, kern_size);

$ rg -n "storage.report\(kern" os/boot-shim/src/uefi_helpers.rs
1134:    let report = storage.report(kern.kern_virt_base, kern.kern_phys_base, kern.kern_size);
1239:    let mut report = storage.report(kern.kern_virt_base, kern.kern_phys_base, kern.kern_size);

$ rg -n "kern_size must be non-zero|must lie in a memmap" os/libs/minix-boot/src/kernel_info.rs
309:            "KernelInfo: kern_size must be non-zero (boot-shim did not load kernel?)"
573:                "KernelInfo: the kernel image span [{kern_lo:#x}, {kern_hi:#x}) must lie in a memmap or reserved_regions span (v10 derives this from the map tables)"
```

## 6. 结论

前次三个 HARD 均已修复：I1 已接受发送侧地址作为临时定位符并区分物理/虚拟失败面；角色已按 x86/ARM/Rust 路径分记并明确 C ARM 的 `setup_mbi`；镜像位置已分成 C 侧链接布局重建与 Rust v1 wire 三个跨度。未发现新增 HARD；仅剩范围限定与措辞层面的 SOFT。HARD-REJECTIONS: 0；VERDICT: PASS。
