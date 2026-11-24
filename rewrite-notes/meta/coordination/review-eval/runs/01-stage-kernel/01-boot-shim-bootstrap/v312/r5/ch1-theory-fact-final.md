DOC: 01-boot-shim-bootstrap.md
CHAPTER: 1
INPUT-SHA256: 2b27fad44351a18bb50c11c55f850db78e501546c87ddb1cb2742021854e97f8
HARD-REJECTIONS: 0
VERDICT: PASS

## 0. 输入与判据

- 切片：`/home/xzhao/github/minix-rs/tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-ad3790cd.md`。`sha256sum` 复核为 `2b27fad44351a18bb50c11c55f850db78e501546c87ddb1cb2742021854e97f8`，与指定值一致。
- 前次复核：`/home/xzhao/github/minix-rs/rewrite-notes/meta/coordination/review-eval/runs/01-stage-kernel/01-boot-shim-bootstrap/v312/r5/ch1-theory-fact-r2.md`（HARD-REJECTIONS: 0，INPUT-SHA256 `b5361b72…`，切片 `ch1-65c52a6d.md`）。本次切片与其 diff 只有 5 个 hunk、每侧 6 行改动（`diff … | grep -E '^@@'` 得 `@@ -33,7 +33,7 @@`、`@@ -42,7 +42,7 @@`、`@@ -74,9 +74,9 @@`、`@@ -113,7 +113,7 @@`、`@@ -121,7 +121,7 @@`），改动面与任务点名的三处（角色重合措辞、指针失败面措辞、镜像位置术语）完全吻合，另含 §1.5 的 Q1/Q3 两行同步。
- C 真值：`minix3/minix/kernel/arch/i386/pre_init.c`、`minix3/minix/kernel/arch/earm/pre_init.c`、`minix3/minix/kernel/arch/i386/kernel.lds`、`minix3/minix/kernel/arch/i386/pg_utils.c`、`minix3/sys/arch/i386/include/multiboot.h`、`minix3/sys/arch/i386/stand/lib/exec.c`、`minix3/sys/lib/libsa/loadfile_elf32.c`、`minix3/sys/arch/x86/include/loadfile_machdep.h`、`minix3/minix/kernel/main.c`、`minix3/minix/kernel/arch/i386/protect.c`。
- Rust 真值：`os/libs/minix-boot/src/handoff_v1.rs`、`os/libs/minix-boot/src/kernel_info.rs`、`os/libs/minix-boot/src/handoff_v1_write.rs`、`os/boot-shim/src/loader.rs`、`os/boot-shim/src/uefi_helpers.rs`、`os/boot-shim/src/opensbi_helpers.rs`。
- HARD 判据沿用前次：断言与实际交接（C 源，或本章所属文档自己的 Rust 交接）相反，或按字面无法被任何真实交接满足。SOFT 判据：作为设计要求可以成立，但相对 C 过强、缺少范围限定或需要补一句“Rust 新增”。
- 本报告是本次任务唯一写入的文件；未修改切片、源文档、C 源或 Rust 代码。本报告为同 agent 验证，Replay 一节附实际命令与输出（已重放）。

## 1. 三个前次 HARD 仍为 FIXED

### HARD-1（I1 把发送侧地址当临时定位符，并区分物理/虚拟失败面）— FIXED

- 切片第 36 行仍写“发送侧地址只能作为临时定位符，所指内容必须在发送侧内存可被复用之前复制到接收方拥有的存储，复制完成后不得再解引用”；失败列本次改为“复制完成后仍读发送侧的临时内存或发送侧内存被复用后的旧内容”，与 I1 的“复制完成后不得再解引用”对齐，不再把“含发送侧地址”本身当失败。
- 切片第 47 行仍区分“物理指针在发送侧内存复用后可能静默读到旧内容；虚拟指针还可能在接收方页表里没有映射而直接页错误”。
- 切片第 51 行失败条件仍是“没有复制内容，或复制完成后仍继续解引用它”；切片第 96 行仍是“若只是用指针定位并已复制，I1 成立”；切片第 107、118、120 行的摘要与术语同步。
- C 侧复核：`minix3/minix/kernel/arch/i386/pre_init.c:108` 整份复制 `mbi`，`:129` 复制 `mi_cmdline`，`:170-171` 复制模块表，`:177-182` 遍历 `mmap_addr` 并只把数值交给 `add_memmap`。复制后 `main.c:160-162` 与 `protect.c:288` 只读 `kinfo.mbi.mi_mods_count` 这个标量；没有对 `mi_cmdline`/`mi_mods_addr`/`mmap_addr` 的再次解引用。C ARM 同样在 `earm/pre_init.c:253` 把 `mbi->cmdline` 复制进静态缓冲，之后只用副本。
- 结论：前次 HARD-1 仍为 FIXED。

### HARD-2（角色按路径分记，含 C ARM `setup_mbi`）— FIXED

- 切片第 18 行仍按路径分记：C x86 为“固件通过 E820 声明内存，引导器是发送侧、内存图的转交者与记录写入者”；C ARM 为“内核的 `setup_mbi` 用常量自造一条可用区间，内核同时是声明者、写入者、发送侧与所有者”；Rust 为“UEFI/DTB 腿上，固件声明原始区间，boot-shim 分类、派生并发布”。没有用一句无条件通则覆盖三条路径。
- 切片第 28 行同步：“C x86 的交接结构由引导器写入；C ARM 由内核 `setup_mbi` 自造；Rust 由 boot-shim 构造 `BootReport` 并发布”。
- 切片第 45 行本次把“三者重合”改成“C ARM 的 `setup_mbi` 就是声明者与所有者重合、没有转交者的例子”，与第 18 行的 ARM 自造描述一致：内存图常量由内核声明、记录由内核写入并拥有，没有第三方转交这条内存图记录。
- 切片第 89–90 行仍把示例限定为“本示例按 C x86 的分工设定”“本示例按 x86 的时序设定”，并给出“C ARM 的反例见 §2.7”；源文档 `rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md:491` 确有 `### 2.7 ARM32 对照：自己造一份 multiboot`。
- C 侧复核：`earm/pre_init.c:184-185` 的 `MB_MMAP_START 0x80000000`/`MB_MMAP_SIZE 0x10000000`，`:190-216` 的 `setup_mbi` 先 `memset` 再置 `MODS | MEM_MAP | CMDLINE`，`:207` 只把 `bootargs` 接成命令行，`:213-214` 写死唯一一条可用区间，`:232` 在 `get_parameters` 第一件事调用 `setup_mbi`；`:253` 再复制命令行。这与第 18、45 行的 ARM 描述一致。
- 结论：前次 HARD-2 仍为 FIXED；本次第 45 行的收紧反而消除了前次报告列为 SOFT 的“三者重合”措辞过紧问题。

### HARD-3（镜像位置：C 侧链接布局；Rust v1 wire 三个跨度）— FIXED

- 切片第 20 行仍说“镜像位置由链接布局重建”，切片第 28 行给出 C/Rust 分界：“C 侧不把镜像位置放进交接结构；Rust 跨镜像腿把 `kern_virt_base`、`kern_phys_base`、`kern_size` 三个链接派生值写进 wire，接收侧按值校验”，并说明“可重建的数据在 C 侧不必跨边界复制，Rust 跨镜像腿仍复制三个跨度值”。
- 切片第 45 行仍分界：“C 侧由链接布局重建，只核对物理区间与来源，不作为交接结构载荷参与 I1/I3；Rust 跨镜像腿把三个链接派生值作为 wire 字段交付，按值参与 I1/I3。”
- 切片第 104 行小结、第 116 行“内核镜像的位置”术语、第 124 行“链接布局”术语本次均补上同一分界：C 侧由链接布局重建；Rust 跨镜像腿由 boot-shim 把三个派生值写进 wire，接收侧按值校验。
- C 侧复核：`kernel.lds:4-6` 定 `_kern_phys_base = 0x00400000`、`_kern_vir_base = 0xF0400000`、`_kern_offset`；`pre_init.c:102-103` 与 `pg_utils.c:15-16` 从链接符号取 `kernbase`/`kernsize`；`pre_init.c:196-197` 把内核登记成第 M+1 个模块；`exec.c` 的 `multiboot()` 只传 `vtophys(mbi)`，`multiboot_info_t` 没有镜像位置字段。C 侧“由链接布局重建、不靠交接结构”成立。
- Rust 侧复核：`handoff_v1.rs:300-302` 有 `kern_virt_base`/`kern_phys_base`/`kern_size` 三个 wire 字段，`:330-332` 有对应偏移常量；`loader.rs:272-282` 从 ELF PT_LOAD 段计算 `min(paddr)`、`min(vaddr)`、`max(paddr+memsz)-min(paddr)`；`uefi_helpers.rs:1134`、`:1239` 与 `opensbi_helpers.rs:426` 以 `storage.report(kern.kern_virt_base, kern.kern_phys_base, kern.kern_size)` 写入；`kernel_info.rs:309` 校验 `kern_size > 0`，`:559-573` 校验内核跨度落在 `memmap` 或 `reserved_regions` 内，`:631-633` 校验 `kern_virt_base > u32::MAX`。Rust 侧“三个链接派生值作为 wire 字段交付、接收侧按值校验”成立。
- 结论：前次 HARD-3 仍为 FIXED。

## 2. 上次编辑五处逐条复核 — 无新增 HARD

1. **角色重合措辞（切片第 45 行）**。新句“声明者与所有者重合、没有转交者”只陈述两个角色重合与转交者缺席，与第 18 行“内核同时是声明者、写入者、发送侧与所有者”不冲突（发送侧不等于转交者）；`setup_mbi` 的内存图常量由内核自己声明、记录由内核写入并拥有，`bootargs` 只进命令行字段且在 `:253` 复制，不构成该内存图记录的转交者。无新矛盾。
2. **指针失败面措辞（切片第 36 行）**。失败列从“读到发送侧的临时内存”改成“复制完成后仍读发送侧的临时内存或发送侧内存被复用后的旧内容”，与第 47 行“复制完成后不得再解引用”、第 51 行“复制完成后仍继续解引用它”一致；C 侧复制后只读标量的行为正好落在允许侧。无新矛盾。
3. **§1.5 Q1/Q3（切片第 77、79 行）**。Q1 改成“记录里的发送侧地址是否只用作临时定位符？接收方有没有在发送侧内存可被复用前复制内容，复制完成后是否还解引用？”，与 I1 的检查问法一致；Q3 补上“C 侧镜像位置由链接布局确定，其发布属于链接过程，不是交接时序的一部分；Rust 跨镜像腿把三个跨度值作为 wire 字段随记录发布”，与第 28、45 行的 C/Rust 分界一致，且 `handoff_v1.rs:300-302` 证明三个值确在 wire。无新矛盾。
4. **镜像位置术语（切片第 116、124 行）**。第 116 行把“内核镜像的位置”限定为物理区间（起点与长度），并指出 Rust 跨镜像 wire 另含 `kern_virt_base`；第 124 行把“链接布局”分为 C 侧引导器装载/内核重建与 Rust 跨镜像 boot-shim 写 wire、接收侧按值校验。C 侧 `kernel.lds:4-6` + `loadfile_elf32.c:268`（`offset = marks[MARK_START]`，内核装载 `loadaddr=0`）+ `loadfile_machdep.h:40`（`LOADADDR(a) = ((a) & 0x07ffffff) + offset`）表明引导器按链接物理基址装载；Rust 侧三个 wire 字段与校验见上。无新矛盾。
5. **diff 面控制**。本次切片相对 `ch1-65c52a6d.md` 只有 5 个 hunk、每侧 6 行，未触碰第 18、20、24、25、28、47、51、94、96 等前次已复核的断言；不存在“改一处带出新矛盾”的连锁改动。

## 3. 仍存 SOFT（非阻断，均非本次编辑引入）

1. **切片第 24 行“C 的内核记录只保留可用项”**。C x86 的 mmap 细档确实在 `pre_init.c:181` 以 `mm_type != MULTIBOOT_MEMORY_AVAILABLE` 过滤；但 `:186-187` 的粗档回退用 `mem_lower`/`mem_upper` 直接建区间，可能含保留区，源文档 §2.8 也写“粗档可能含保留区”。建议限定为“C 的 mmap 细档只保留可用项”。前次 SOFT-1 原样保留。
2. **切片第 28 行“Rust 由 boot-shim 构造 `BootReport` 并发布”**。UEFI 与 U-Boot shim 腿成立（`uefi_helpers.rs:1134/1239`、`opensbi_helpers.rs:426`）；`handoff_v1_write.rs:141-143` 说明两个 direct-core 面根本不调用 envelope writer。第 18 行已把 Rust 限定为“UEFI/DTB 腿”，第 28 行可读作同一范围的简写；若按全称读，建议改成“Rust 的 boot-shim 腿”。前次 SOFT-2 原样保留。
3. **切片第 94 行“镜像位置在 C 侧按来源与物理区间检查通过”**。C 没有 memmap 来源记录，也没有独立的镜像覆盖检查；第 25、45 行已明确“C 侧只查模块/内核重叠”“`cut_memmap` 不拒绝界外镜像”，源文档 §2.8 也写“镜像落在某个可用区间内这一项也没有独立检查”。把第 94 行读成“本章按 I2/I4 的问法对 C 侧事实做概念核对”可以成立；若指 C 代码检查，建议改为“按链接布局来源与模块/内核重叠检查通过”。前次 SOFT-3 原样保留。
4. **切片第 25 行“Rust 另查镜像落在可用区间内”**（本次复核新记的精度 SOFT）。实际检查是 `kernel_info.rs:559-573` 的“内核跨度落在 `memmap` 或 `reserved_regions` 内”；UEFI 腿的镜像在 `reserved_regions`，不在“可用（空闲）区间”表里。作为对比 C 的简写可以读通，但建议写成“Rust 另查镜像跨度被 `memmap` 或 `reserved_regions` 覆盖”。
5. **切片第 18 行“内核始终是接收方”**。C ARM 的 `setup_mbi` 同时是发送侧与接收方（自交），第 125 行术语已限定“C ARM 的内核会自造内存图，不能套用 x86 的分工”。属角色自指的措辞松散，不是事实矛盾。

以上均为范围限定或措辞精度问题，不满足“与实际交接相反”或“按字面无法被任何真实交接满足”的 HARD 判据。

## 4. Replay

以下命令均在 `/home/xzhao/github/minix-rs` 执行；输出为实际结果。

```text
$ sha256sum tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-ad3790cd.md
2b27fad44351a18bb50c11c55f850db78e501546c87ddb1cb2742021854e97f8  tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-ad3790cd.md

$ diff -u tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-65c52a6d.md tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-ad3790cd.md | grep -E '^@@'
@@ -33,7 +33,7 @@
@@ -42,7 +42,7 @@
@@ -74,9 +74,9 @@
@@ -113,7 +113,7 @@
@@ -121,7 +121,7 @@

$ diff -u tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-65c52a6d.md tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-ad3790cd.md | grep -E '^(\+|-)' | grep -vE '^(\+\+\+|---)' | wc -l
12

$ rg -n "MB_MMAP_START|MB_MMAP_SIZE|void setup_mbi|mbi->cmdline = |setup_mbi\(mbi" minix3/minix/kernel/arch/earm/pre_init.c
32:static void setup_mbi(multiboot_info_t *mbi, char *bootargs);
184:#define MB_MMAP_START 0x80000000
185:#define MB_MMAP_SIZE  0x10000000 /* 256 MB */
190:void setup_mbi(multiboot_info_t *mbi, char *bootargs)
207:	mbi->cmdline = (u32_t) bootargs;
232:	setup_mbi(mbi, bootargs);

$ rg -n "memcpy\(\(void \*\) mbi|mi_cmdline|mi_mods_addr|mmap_addr|mm_type != MULTIBOOT_MEMORY_AVAILABLE|mi_mem_lower|mi_mem_upper|cut_memmap\(" minix3/minix/kernel/arch/i386/pre_init.c
108:	memcpy((void *) mbi, (void *) ebx, sizeof(*mbi));
129:		memcpy(cmdline, (void *) mbi->mi_cmdline, BUF);
170:	memcpy(&cbi->module_list, (void *) mbi->mi_mods_addr,
177:	        for (mmap = (multiboot_memory_map_t *) mbi->mmap_addr;
178:       	     (unsigned long) mmap < mbi->mmap_addr + mbi->mmap_length;
181:			if(mmap->mm_type != MULTIBOOT_MEMORY_AVAILABLE) continue;
186:		add_memmap(cbi, 0, mbi->mi_mem_lower*1024);
187:		add_memmap(cbi, 0x100000, mbi->mi_mem_upper*1024);
211:		cut_memmap(cbi,

$ rg -n "kern_virt_base|kern_phys_base|kern_size" os/libs/minix-boot/src/handoff_v1.rs | head -6
300:    pub kern_virt_base: WireVirtAddr,
301:    pub kern_phys_base: WirePhysAddr,
302:    pub kern_size: u64,
330:    pub const KERN_VIRT_BASE: usize = offset_of!(BootHandoffV1, kern_virt_base);
331:    pub const KERN_PHYS_BASE: usize = offset_of!(BootHandoffV1, kern_phys_base);
332:    pub const KERN_SIZE: usize = offset_of!(BootHandoffV1, kern_size);

$ rg -n "kern_size must be non-zero|must lie in a memmap or reserved_regions|kern_virt_base \(0x" os/libs/minix-boot/src/kernel_info.rs
309:            "KernelInfo: kern_size must be non-zero (boot-shim did not load kernel?)"
573:                "KernelInfo: the kernel image span [{kern_lo:#x}, {kern_hi:#x}) must lie in a memmap or reserved_regions span (v10 derives this from the map tables)"
632:        "KernelInfo postcond: kern_virt_base (0x{:x}) 不大于 u32::MAX（4 GiB 下限）",

$ rg -n "storage.report\(kern" os/boot-shim/src/uefi_helpers.rs os/boot-shim/src/opensbi_helpers.rs
os/boot-shim/src/opensbi_helpers.rs:426:        report: storage.report(kern.kern_virt_base, kern.kern_phys_base, kern.kern_size),
os/boot-shim/src/uefi_helpers.rs:1134:    let report = storage.report(kern.kern_virt_base, kern.kern_phys_base, kern.kern_size);
os/boot-shim/src/uefi_helpers.rs:1239:    let mut report = storage.report(kern.kern_virt_base, kern.kern_phys_base, kern.kern_size);

$ rg -n "_kern_phys_base|_kern_size" minix3/minix/kernel/arch/i386/kernel.lds minix3/minix/kernel/arch/i386/pg_utils.c minix3/minix/kernel/arch/i386/pre_init.c
minix3/minix/kernel/arch/i386/pg_utils.c:15:static phys_bytes kern_phys_start = (phys_bytes) &_kern_phys_base;
minix3/minix/kernel/arch/i386/pg_utils.c:16:static phys_bytes kern_kernlen = (phys_bytes) &_kern_size;
minix3/minix/kernel/arch/i386/pre_init.c:102:	phys_bytes kernbase = (phys_bytes) &_kern_phys_base,
minix3/minix/kernel/arch/i386/pre_init.c:103:		kernsize = (phys_bytes) &_kern_size;
minix3/minix/kernel/arch/i386/pre_init.c:196:	cbi->module_list[k].mod_start = kernbase;
minix3/minix/kernel/arch/i386/pre_init.c:197:	cbi->module_list[k].mod_end = kernbase + kernsize;
minix3/minix/kernel/arch/i386/kernel.lds:4:_kern_phys_base = 0x00400000;	/* phys 4MB aligned for convenient remapping */

$ sed -n '264,272p' minix3/sys/lib/libsa/loadfile_elf32.c
	ssize_t sz;
	int first;
	Elf_Addr shpp;
	Elf_Addr minp = ~0, maxp = 0, pos = 0, elfp = 0;
	u_long offset = marks[MARK_START];
	ssize_t nr;

$ rg -n "define[[:space:]]+LOADADDR" minix3/sys/arch/x86/include/loadfile_machdep.h
40:#define LOADADDR(a)		((((u_long)(a)) & 0x07ffffff) + offset)

$ rg -n "mi_mods_count" minix3/minix/kernel/main.c minix3/minix/kernel/arch/i386/protect.c
minix3/minix/kernel/main.c:160:   if(NR_BOOT_MODULES != kinfo.mbi.mi_mods_count)
minix3/minix/kernel/main.c:162:		NR_BOOT_MODULES, kinfo.mbi.mi_mods_count);
minix3/minix/kernel/arch/i386/protect.c:288:			assert(p < kinfo.mbi.mi_mods_count);

$ sed -n '141,143p' os/libs/minix-boot/src/handoff_v1_write.rs
    /// Production senders all build a `BootReport`; the two direct-core
    /// faces do not call the envelope writer at all. Other crates' tests
    /// still use this shape, so it stays public but is not a production
```

## 5. 结论

三个前次 HARD 仍全部 FIXED：I1 仍接受发送侧地址作为临时定位符并区分物理/虚拟失败面；角色仍按 x86/ARM/Rust 路径分记，且第 45 行的收紧消除了前次“三者重合”的 SOFT；镜像位置仍分成 C 侧链接布局重建与 Rust 跨镜像 v1 wire 三个字段。本次 5 个 hunk 的改动（角色重合、指针失败列、Q1/Q3、镜像位置与链接布局术语）逐条与 C 源及本章所属 Rust 交接核对，未发现新增事实矛盾；剩余问题均为前次已记或本次新记的范围限定/措辞精度 SOFT，不构成 HARD。

HARD-REJECTIONS: 0
VERDICT: PASS
