DOC: 01-boot-shim-bootstrap.md
CHAPTER: 1
INPUT-SHA256: c94a8db88c887901d70a7d996d30872ed2e5116fff8c3be5ee62c993987d88b3
HARD-REJECTIONS: 0
VERDICT: PASS

## 0. 输入与判据

- 切片：`/home/xzhao/github/minix-rs/tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-cade58c7.md`。`sha256sum` 复核为 `c94a8db88c887901d70a7d996d30872ed2e5116fff8c3be5ee62c993987d88b3`，与任务指定值一致；`wc -l` 为 134，`wc -c` 为 18391。
- 前次报告：`/home/xzhao/github/minix-rs/rewrite-notes/meta/coordination/review-eval/runs/01-stage-kernel/01-boot-shim-bootstrap/v312/r5/ch1-theory-fact-r2.md`（HARD-1/2/3，INPUT-SHA256 `b5361b7291804d6be55f6b4427b553083d07f9920939107398653ad8fdf2abfe`，切片 `ch1-65c52a6d.md`）与同目录 `ch1-theory-fact-final.md`（INPUT-SHA256 `2b27fad44351a18bb50c11c55f850db78e501546c87ddb1cb2742021854e97f8`，切片 `ch1-ad3790cd.md`）。本报告是同一线的 v3。
- 本次切片相对 `ch1-ad3790cd.md` 只有 6 个 hunk（`diff -u … | grep '^@@'`：`@@ -15,17 +15,17 @@`、`@@ -38,11 +38,11 @@`、`@@ -72,11 +72,11 @@`、`@@ -101,7 +101,7 @@`、`@@ -112,16 +112,16 @@`、`@@ -130,4 +130,5 @@`）。改动全是去标识化或措辞收紧：`E820`→`固件内存表`，`setup_mbi`→`内核自己造记录`，`boot-shim`→`引导层`，`BootReport`/`wire`→`交接记录`/`记录字段`，`reserved_regions`→`保留表`，`kern_virt_base`/`kern_phys_base`/`kern_size`→`三个链接派生值`/`虚拟基址`，`cut_memmap`→`切除动作`，`腿`→`路径`。没有新增事实断言，唯一的新增正文是术语条「跨镜像」（第 133 行）。
- C 真值：`minix3/minix/kernel/arch/i386/pre_init.c`、`minix3/minix/kernel/arch/earm/pre_init.c`、`minix3/minix/kernel/arch/i386/kernel.lds`、`minix3/minix/kernel/arch/i386/pg_utils.c`、`minix3/sys/arch/i386/include/multiboot.h`、`minix3/sys/arch/i386/stand/lib/exec.c`、`minix3/minix/kernel/main.c`、`minix3/minix/kernel/arch/i386/protect.c`。
- Rust 真值：`os/libs/minix-boot/src/handoff_v1.rs`、`os/libs/minix-boot/src/kernel_info.rs`、`os/libs/minix-boot/src/handoff_v1_write.rs`、`os/boot-shim/src/loader.rs`、`os/boot-shim/src/uefi_helpers.rs`、`os/boot-shim/src/opensbi_helpers.rs`。
- HARD 判据沿用前次：断言与实际交接（C 源，或本章所属文档自己的 Rust 交接）相反，或按字面无法被任何真实交接满足。SOFT 判据：作为设计要求可以成立，但相对 C/Rust 过强、缺少范围限定或需要补一句「Rust 新增」。
- 本报告是本次任务唯一写入的文件；未修改切片、源文档、C 源或 Rust 代码。本报告为同 agent 验证，Replay 一节附实际命令与输出。

## 1. 三个前次 HARD 仍为 FIXED

### HARD-1（I1 把发送侧地址当临时定位符，并区分物理/虚拟失败面）— FIXED

- 切片第 36 行 I1 仍写「接收方最终不能依赖发送侧维护的地址（虚拟或物理）；发送侧地址只能作为临时定位符，所指内容必须在发送侧内存可被复用之前复制到接收方拥有的存储，复制完成后不得再解引用」。可检查问法仍是「复制完成后，接收方还有没有继续解引用发送侧地址」，失败列是「复制完成后仍读发送侧的临时内存或发送侧内存被复用后的旧内容」，与 I1 的时限条件对齐，不再把「含发送侧地址」本身当失败。
- 第 47 行仍区分两类失败面：「物理指针在发送侧内存复用后可能静默读到旧内容；虚拟指针还可能在接收方页表里没有映射而直接页错误」。第 51 行失败条件仍是「没有复制内容，或复制完成后仍继续解引用它」；第 96 行仍是「若只是用指针定位并已复制，I1 成立」；第 107、118、120 行的摘要与术语同步为「可以携带发送侧地址作为临时定位符，复制完成后不得再解引用」。
- C 侧核对：`minix3/minix/kernel/arch/i386/pre_init.c:108` 先整份复制 `mbi`；`:129` 复制 `mi_cmdline`；`:170` 复制模块表；`:177-182` 遍历 `mmap_addr` 并只把区间数值交给 `add_memmap`。复制后 `minix3/minix/kernel/main.c:160-162` 与 `minix3/minix/kernel/arch/i386/protect.c:288` 只读 `kinfo.mbi.mi_mods_count` 这个标量，不再解引用 `mi_cmdline`/`mi_mods_addr`/`mmap_addr`。C ARM 同样在 `minix3/minix/kernel/arch/earm/pre_init.c:253` 把 `mbi->cmdline` 复制进静态缓冲，之后只用副本。C 的实际行为正好落在新 I1 允许的「临时定位符 + 受时限约束的复制」之内。
- 结论：前次 HARD-1 仍为 FIXED。

### HARD-2（角色按路径分记，含 C ARM 自造记录）— FIXED

- 切片第 18 行仍按路径分记，没有用一句无条件通则覆盖三条路径：C x86 是「固件通过固件内存表声明内存，引导器是发送侧、内存图的转交者与记录写入者」；C ARM 是「内核自己造一份记录、用常量写一条可用区间，内核同时是声明者、写入者、发送侧与所有者」；Rust 是「UEFI/DTB 路径上，固件声明原始区间，引导层分类、派生并发布」。去标识化没有改变这三条路径的语义，只删掉了 `E820`、`setup_mbi`、`boot-shim` 等实现名。
- 第 28 行同步：「C x86 的交接结构由引导器写入；C ARM 由内核自己造记录；Rust 由引导层构造交接记录并发布」。第 45 行把角色重合收紧为「C ARM 的内核自造记录就是声明者与所有者重合、没有转交者的例子」，与第 18 行的 ARM 自造描述一致。第 89-90 行仍把示例限定为「本示例按 C x86 的分工设定」「本示例按 x86 的时序设定」，并给出「C ARM 的反例见 §2.7」。
- C 侧核对：`minix3/minix/kernel/arch/earm/pre_init.c:184-185` 定义 `MB_MMAP_START 0x80000000`/`MB_MMAP_SIZE 0x10000000`；`:190-216` 的 `setup_mbi` 先 `memset`，再置 `MODS | MEM_MAP | CMDLINE`，`:207` 把 `bootargs` 接成命令行，`:213-215` 写死唯一一条可用区间；`:232` 在 `get_parameters` 第一件事调用 `setup_mbi`。C x86 的交接结构确实由引导器在 `minix3/sys/arch/i386/stand/lib/exec.c:713-787` 构造 `multiboot_info` 并交给内核。这与第 18、28、45 行的分记一致。
- 结论：前次 HARD-2 仍为 FIXED。去标识化把 `setup_mbi` 换成「内核自己造记录」，但「内核是声明者、写入者、发送侧与所有者」的断言未变，且与 `setup_mbi` 的实际行为一致。

### HARD-3（镜像位置：C 侧链接布局；Rust 跨镜像三个链接派生值）— FIXED

- 切片第 28 行仍给出 C/Rust 分界：「C 侧不把镜像位置放进交接结构；Rust 跨镜像路径把三个链接派生值写进交接记录，接收侧按值校验」，并说明「可重建的数据在 C 侧不必跨边界复制，Rust 跨镜像路径仍复制三个跨度值」。第 45 行同样分界：「C 侧由链接布局重建，只核对物理区间与来源，不作为交接结构载荷参与 I1/I3；Rust 跨镜像路径把三个链接派生值作为记录字段交付，按值参与 I1/I3」。
- 第 25 行表项「C 侧只查模块/内核重叠，Rust 另查镜像落在可用区间内」；第 79 行 Q3「Rust 跨镜像路径把三个跨度值作为记录字段随记录发布」；第 104 行小结「Rust 跨镜像路径作为记录字段交付」；第 116 行术语「Rust 跨镜像路径的记录另含虚拟基址」；第 124 行「链接布局……Rust 跨镜像路径由引导层把三个链接派生值写进交接记录，接收侧按值校验」。这六处与第 28、45 行同一分界。
- C 侧核对：`minix3/minix/kernel/arch/i386/kernel.lds:4-6` 定 `_kern_phys_base = 0x00400000`、`_kern_vir_base = 0xF0400000`、`_kern_offset`；`minix3/minix/kernel/arch/i386/pre_init.c:100-103` 取 `kernbase`/`kernsize`；`minix3/minix/kernel/arch/i386/pg_utils.c:14-16` 取 `kern_vir_start`/`kern_phys_start`/`kern_kernlen`；`pre_init.c:196-197` 把内核登记成第 M+1 个模块；`multiboot_info` 没有镜像位置字段，`exec.c` 的 `multiboot()` 只传 `vtophys(mbi)`。C 侧「由链接布局重建、不靠交接结构」成立。
- Rust 侧核对：`os/libs/minix-boot/src/handoff_v1.rs:289-302` 的 `BootHandoffV1` 有 `version`、`kern_virt_base`、`kern_phys_base`、`kern_size` 四个字段，`:330-332` 有对应偏移常量；`os/boot-shim/src/loader.rs:272-283` 从 ELF PT_LOAD 段计算 `min(paddr)`、`min(vaddr)`、`max(paddr+memsz)-min(paddr)`；`os/boot-shim/src/uefi_helpers.rs:1134`、`:1239` 与 `os/boot-shim/src/opensbi_helpers.rs:426` 以 `storage.report(kern.kern_virt_base, kern.kern_phys_base, kern.kern_size)` 写入；`os/libs/minix-boot/src/kernel_info.rs:309` 校验 `kern_size > 0`，`:573` 校验内核跨度落在 `memmap` 或 `reserved_regions` 内。Rust 侧「三个链接派生值作为记录字段交付、接收侧按值校验」成立。
- 结论：前次 HARD-3 仍为 FIXED。去标识化把三个字段名换成「三个链接派生值」/「虚拟基址」，但字段数量、交付位置与校验面未变。

### 同批去标识化的 editor/g18 硬项

- `python3 tools/chapter-contract-check.py <切片>` 输出 `PASS`、exit 0，说明 editor/g18 指出的禁用项目标识符（`BootReport`、`wire`、`reserved_regions`、`kern_virt_base`/`kern_phys_base`/`kern_size`、`boot-shim`、`setup_mbi`、`E820` 等）已不在切片中。
- 「跨镜像」已收入术语表（第 133 行），不再是无定义的核心名词；「腿」已全部替换为「路径」。
- 第 43 行「I3 不能从记录内容判定；它只能从交接时序核对」已消掉前次「不能判定/可以核对」的紧邻自相矛盾。
- 第 41、121、122、123 行的「发布」「交接时序」「所有者」三条定义已统一：发布含「之后不再修改」，交接时序含「发布、接收方复制与第一次消费的先后关系」，所有者是「负责发布完整数据的一方」。
- 这些是编辑/可读性硬项，不计入本报告的事实 HARD 计数；列出是为了说明同批修复没有把事实断言改坏。

## 2. 新事实矛盾复检 — 无新增 HARD

### 2.1 去标识化 diff 的断言保真

| 前次 `ch1-ad3790cd.md` | 本次 `ch1-cade58c7.md` | 事实断言是否改变 |
|---|---|---|
| 固件通过 `E820` 声明内存 | 固件通过固件内存表声明内存 | 否，同指 x86 固件内存表 |
| 内核的 `setup_mbi` 用常量自造一条可用区间 | 内核自己造一份记录、用常量写一条可用区间 | 否，同指 `setup_mbi` 的常量区间 |
| Rust 的 UEFI/DTB 腿上，`boot-shim` 分类、派生并发布 | Rust 的 UEFI/DTB 路径上，引导层分类、派生并发布 | 否，同指 boot-shim |
| Rust 由 `boot-shim` 构造 `BootReport` 并发布 | Rust 由引导层构造交接记录并发布 | 否，同指 boot-shim 构造交接记录 |
| Rust 跨镜像腿把 `kern_virt_base`、`kern_phys_base`、`kern_size` 三个链接派生值写进 `wire` | Rust 跨镜像路径把三个链接派生值写进交接记录 | 否，同指三个字段写进交接记录 |
| Rust 另留 `reserved_regions` | Rust 另留一张保留表 | 否，同指 `reserved_regions` |
| C 的 `memmap` 只抄数值，Multiboot 没有版本字段，`cut_memmap` 不拒绝界外镜像 | C 的内存记录只抄数值，没有版本字段，C 的切除动作也不拒绝界外镜像 | 否，同指 `add_memmap`/`cut_memmap` 的行为 |
| 本例按 Rust `wire` 的版本设定 | 本例按 Rust 交接记录的版本设定 | 否，同指 `BootHandoffV1.version` |

### 2.2 逐条复核

1. **第 18 行的 C ARM 描述**。「内核自己造一份记录、用常量写一条可用区间」对应 `earm/pre_init.c:190-216`：`setup_mbi` 由内核调用，`mb_memmap` 用 `MB_MMAP_START`/`MB_MMAP_SIZE` 写死一条 `MULTIBOOT_MEMORY_AVAILABLE` 区间。没有新矛盾。
2. **第 18 行的 Rust 描述**。「引导层分类、派生并发布」对应 UEFI 的 `classify_map_bytes_into_test_tables`/`build_memmaps` 与 `loader.rs` 的跨度派生；发布点见 `uefi_helpers.rs:1134`、`:1239`、`opensbi_helpers.rs:426`。没有新矛盾。
3. **第 24 行「C 的内核记录只保留可用项」**。细档确实在 `pre_init.c:181` 以 `mm_type != MULTIBOOT_MEMORY_AVAILABLE` 过滤；但 `:186-187` 的粗档回退用 `mi_mem_lower`/`mi_mem_upper` 直接建区间，可能含保留区。这是前次已记的 SOFT-1，不是本次编辑引入，也不满足 HARD 判据（细档这一真实交接满足该断言）。
4. **第 25 行「Rust 另查镜像落在可用区间内」**。实际检查是 `kernel_info.rs:573` 的「内核跨度落在 `memmap` 或 `reserved_regions` 内」；UEFI 腿的镜像在 `reserved_regions`，不在「可用（空闲）内存」表里。这是前次已记的 SOFT-4，属于范围限定不完整，不是「与实际交接相反」：该断言是实际检查的必要条件，不是充分条件。
5. **第 28 行「Rust 由引导层构造交接记录并发布」**。UEFI 与 U-Boot/DTB 腿成立；`handoff_v1_write.rs:141-143` 注释说明两个 direct-core face 不调用 envelope writer。第 18 行已把 Rust 限定为「UEFI/DTB 路径」，第 28 行可读作同一范围的简写。这是前次已记的 SOFT-2。
6. **第 45 行「C ARM 的内核自造记录……没有转交者」**。内存图常量由内核自己声明、记录由内核写入并拥有，没有第三方转交这条内存图记录；`bootargs` 只进命令行字段，且在 `earm/pre_init.c:253` 复制，不构成该内存图记录的转交者。去标识化把 `setup_mbi` 换成「内核自造记录」，范围略有放宽，但内存图部分仍成立；这是前次已记的措辞 SOFT。
7. **第 45 行「C 的内存记录只抄数值，没有版本字段，C 的切除动作也不拒绝界外镜像」**。`pg_utils.c:86` 的 `add_memmap` 只写 `mm_base_addr`/`mm_length`/`mm_type`，不记来源与版本；`multiboot.h` 没有 `version` 字段（`rg -n "version"` 零命中）；`pg_utils.c:32` 的 `cut_memmap` 把切除范围夹到每条可用区间，`substart >= subend` 时直接 `continue`，没有 `panic`/返回错误。三项均与 C 源一致。
8. **第 75 行「C 的 Multiboot 记录没有版本字段」**。`minix3/sys/arch/i386/include/multiboot.h:105-132` 只有 `mi_flags`、`mi_mem_lower`、`mi_mem_upper`、`mi_cmdline`、`mi_mods_count`、`mi_mods_addr`、`mi_mmap_length`、`mi_mmap_addr` 等字段，没有版本字段。正确。
9. **第 89-91 行示例**。I2 的「固件声明、依据是固件内存图的表项、引导器只转交」对应 x86 的 `exec.c` 构造 `multiboot_info` 与 `pre_init.c:177-182` 的区间读取；I3 的「引导器是唯一所有者」是示例设定的时序，不是对 C 代码的断言；I4 的算术与对齐见 §2.3。没有新矛盾。
10. **第 94 行「镜像位置在 C 侧按来源与物理区间检查通过」**。C 没有来源记录，也没有独立的镜像覆盖检查；第 25、45 行已明确「C 侧只查模块/内核重叠」「C 的切除动作不拒绝界外镜像」。把第 94 行读成「本章按 I2/I4 的问法对 C 侧事实做概念核对」可以成立；若指 C 代码检查，这是前次已记的 SOFT-3，不是本次编辑引入。
11. **第 96 行「I4 的布局检查拒绝」**。这是概念级 I4 检查的结论，不是 C `cut_memmap` 的实现行为；第 45 行已写明 C 的切除动作不拒绝界外镜像。两者不矛盾。
12. **第 133 行新增术语「跨镜像」**。「引导层与内核是两个分别链接的镜像，数据要经过一次显式交接才能到达内核」对应 Rust 的 boot-shim 与 kernel 两个镜像、`BootReport` 显式交接。正确。

### 2.3 示例算术

- 长度：`0x9000−0x1000=0x8000`、`0x200000−0x100000=0x100000`、`0x400000−0x300000=0x100000`、`0x1c0000−0x180000=0x40000`，均大于 0。
- 不重叠：`0x9000 < 0x100000`、`0x200000 < 0x300000`。
- 镜像覆盖：`0x100000 <= 0x180000` 且 `0x1c0000 <= 0x200000`，落在第二段内，可从第二段裁掉。
- 4 KiB 对齐：`0x1000`、`0x9000`、`0x100000`、`0x200000`、`0x300000`、`0x400000`、`0x180000`、`0x1c0000` 对 `0x1000` 取模均为 0。
- 反例：镜像改到 `[0x500000, 0x540000)` 后不在三段可用区间内，概念级 I4 布局检查拒绝，与第 45 行「C 的切除动作不拒绝界外镜像」不冲突（后者是 C 实现事实，前者是 I4 规范检查）。

### 2.4 交叉指针

- `§2.7` 在 `tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch2-ad3790cd.md:340` 为「ARM32 对照：自己造一份 multiboot」，与第 89 行「C ARM 的反例见 §2.7」对得上。
- `§2.8` 在同文件 `:373` 为「本章归纳：C 交付物的形状」，`:397` 明写「Multiboot info 没有版本字段」「`cut_memmap` 对界外区间是空操作，不会报错」「`add_memmap` 只抄过滤后的区间数值」，与第 45、75 行对得上；`:428` 明写「细档已过滤，粗档可能含保留区」，对应 §3 的 SOFT-1。
- `02 篇` 与 `04 篇` 链接目标 `rewrite-notes/01-stage-kernel/02-higher-half-kernel.md`、`rewrite-notes/01-stage-kernel/04-platform-discovery.md` 均存在。

## 3. 仍存 SOFT（非阻断，均非本次编辑引入）

1. **第 24、115 行「C 的内核记录只保留可用项」**。C x86 的 mmap 细档在 `pre_init.c:181` 过滤保留项；`:186-187` 的粗档回退用 `mi_mem_lower`/`mi_mem_upper` 直接建区间，可能含保留区，Ch2 §2.4 的粗档讨论与 §2.8 的「粗档可能含保留区」都支持这一点。建议限定为「C 的 mmap 细档只保留可用项」。前次 SOFT-1 原样保留。
2. **第 25 行「Rust 另查镜像落在可用区间内」**。实际检查是 `kernel_info.rs:573` 的 `memmap` 或 `reserved_regions`；UEFI 腿的镜像在 `reserved_regions`。建议改成「Rust 另查镜像跨度被可用区间或保留表覆盖」。前次 SOFT-4 原样保留。
3. **第 28 行「Rust 由引导层构造交接记录并发布」**。两个 direct-core face 不调用 envelope writer（`handoff_v1_write.rs:141-143`）；第 18 行已把 Rust 限定为「UEFI/DTB 路径」，第 28 行按全称读会过强。建议改成「Rust 的 UEFI/DTB 路径由引导层构造交接记录并发布」。前次 SOFT-2 原样保留。
4. **第 45 行「C ARM 的内核自造记录……没有转交者」**。记录的命令行字段来自 `bootargs`（`earm/pre_init.c:207`、`:253`），内存图字段由内核自己声明。去标识化把 `setup_mbi` 换成「内核自造记录」，范围比原句略宽。建议限定为「C ARM 的内存图记录」。前次已记的措辞 SOFT。
5. **第 18 行「内核始终是接收方」**。C ARM 的内核同时是发送侧与接收方；「始终」若读成「只是接收方」会过强。建议改成「内核在所有路径上都是接收方（C ARM 同时是发送侧）」。前次 SOFT-5 原样保留。
6. **第 94 行「镜像位置在 C 侧按来源与物理区间检查通过」**。C 没有来源记录，也没有独立的镜像覆盖检查；第 25、45 行已明确「C 侧只查模块/内核重叠」「C 的切除动作不拒绝界外镜像」。建议改成「按链接布局来源与模块/内核重叠检查通过」。前次 SOFT-3 原样保留。

以上六项均为范围限定或措辞精度问题，不满足「与实际交接相反」或「按字面无法被任何真实交接满足」的 HARD 判据。非事实性观察（不改变判定）：第 53 行「两个所有者各写一半，接收方读到一份自洽但过时的记录」把「半写」与「陈旧但自洽」两个失败面并在一句，属编辑/逻辑措辞问题；第 45 行「链接布局」与第 126 行「加载记录」作为「声明凭据」的例子不一致，属术语检索问题。二者已由 editor/reference 面板覆盖，不在本报告的 HARD 计数内。

## 4. Replay

以下命令均在 `/home/xzhao/github/minix-rs` 执行；输出为实际结果。

```text
$ sha256sum tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-cade58c7.md
c94a8db88c887901d70a7d996d30872ed2e5116fff8c3be5ee62c993987d88b3  tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-cade58c7.md

$ wc -l -c tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-cade58c7.md
134 18391 tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-cade58c7.md

$ diff -u tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-ad3790cd.md tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-cade58c7.md | grep -E '^@@'
@@ -15,17 +15,17 @@
@@ -38,11 +38,11 @@
@@ -72,11 +72,11 @@
@@ -101,7 +101,7 @@
@@ -112,16 +112,16 @@
@@ -130,4 +130,5 @@

$ python3 tools/chapter-contract-check.py tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-cade58c7.md
chapter-contract-check: PASS（tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-cade58c7.md）
exit=0

$ python3 tools/tutorial-rubric-check.py tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-cade58c7.md
tutorial-rubric-check: 检查 1 章，0 章缺项（tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch1-cade58c7.md）
exit=0

$ rg -n "memcpy\(\(void \*\) mbi|mi_cmdline|mi_mods_addr|mmap_addr|mm_type != MULTIBOOT_MEMORY_AVAILABLE|mi_mem_lower|mi_mem_upper" minix3/minix/kernel/arch/i386/pre_init.c
108:	memcpy((void *) mbi, (void *) ebx, sizeof(*mbi));
129:		memcpy(cmdline, (void *) mbi->mi_cmdline, BUF);
170:	memcpy(&cbi->module_list, (void *) mbi->mi_mods_addr,
177:	        for (mmap = (multiboot_memory_map_t *) mbi->mmap_addr;
178:       	     (unsigned long) mmap < mbi->mmap_addr + mbi->mmap_length;
181:			if(mmap->mm_type != MULTIBOOT_MEMORY_AVAILABLE) continue;
186:		add_memmap(cbi, 0, mbi->mi_mem_lower*1024);
187:		add_memmap(cbi, 0x100000, mbi->mi_mem_upper*1024);

$ rg -n "Sanity check|overlaps\(cbi|cut_memmap\(cbi|module_list\[k\]|mods_with_kernel" minix3/minix/kernel/arch/i386/pre_init.c
190:	/* Sanity check: the kernel nor any of the modules may overlap
196:	cbi->module_list[k].mod_start = kernbase;
197:	cbi->module_list[k].mod_end = kernbase + kernsize;
198:	cbi->mods_with_kernel = mbi->mi_mods_count+1;
201:	for(m = 0; m < cbi->mods_with_kernel; m++) {
206:		if(overlaps(cbi->module_list, cbi->mods_with_kernel, m))
211:		cut_memmap(cbi,

$ rg -n "MB_MMAP_START|MB_MMAP_SIZE|void setup_mbi|mbi->cmdline = |mb_memmap\." minix3/minix/kernel/arch/earm/pre_init.c
184:#define MB_MMAP_START 0x80000000
185:#define MB_MMAP_SIZE  0x10000000 /* 256 MB */
190:void setup_mbi(multiboot_info_t *mbi, char *bootargs)
207:	mbi->cmdline = (u32_t) bootargs;
212:	mb_memmap.size = sizeof(multiboot_memory_map_t);
213:	mb_memmap.mm_base_addr = MB_MMAP_START;
214:	mb_memmap.mm_length  = MB_MMAP_SIZE;
215:	mb_memmap.type = MULTIBOOT_MEMORY_AVAILABLE;

$ rg -n "_kern_phys_base|_kern_vir_base|_kern_offset" minix3/minix/kernel/arch/i386/kernel.lds
4:_kern_phys_base = 0x00400000;	/* phys 4MB aligned for convenient remapping */
5:_kern_vir_base =  0xF0400000;	/* map kernel high for max. user vir space */
6:_kern_offset = (_kern_vir_base - _kern_phys_base);

$ rg -n "version" minix3/sys/arch/i386/include/multiboot.h
exit=1（零命中）

$ rg -n "pub struct BootHandoffV1|pub version|pub kern_virt_base|pub kern_phys_base|pub kern_size" os/libs/minix-boot/src/handoff_v1.rs
289:pub struct BootHandoffV1 {
292:    pub version: u32,
300:    pub kern_virt_base: WireVirtAddr,
301:    pub kern_phys_base: WirePhysAddr,
302:    pub kern_size: u64,

$ rg -n "must lie in a memmap or reserved_regions span|kern_size must be non-zero" os/libs/minix-boot/src/kernel_info.rs
309:            "KernelInfo: kern_size must be non-zero (boot-shim did not load kernel?)"
573:                "KernelInfo: the kernel image span [{kern_lo:#x}, {kern_hi:#x}) must lie in a memmap or reserved_regions span (v10 derives this from the map tables)"

$ rg -n "storage.report\(kern|report: storage.report" os/boot-shim/src/uefi_helpers.rs os/boot-shim/src/opensbi_helpers.rs
os/boot-shim/src/opensbi_helpers.rs:426:        report: storage.report(kern.kern_virt_base, kern.kern_phys_base, kern.kern_size),
os/boot-shim/src/uefi_helpers.rs:1134:    let report = storage.report(kern.kern_virt_base, kern.kern_phys_base, kern.kern_size);
os/boot-shim/src/uefi_helpers.rs:1239:    let mut report = storage.report(kern.kern_virt_base, kern.kern_phys_base, kern.kern_size);

$ rg -n "kern_phys_base = kern_phys_base.min|kern_virt_base = kern_virt_base.min|let kern_size =" os/boot-shim/src/loader.rs
272:        kern_phys_base = kern_phys_base.min(seg.paddr);
273:        kern_virt_base = kern_virt_base.min(seg.vaddr);
282:    let kern_size = kern_end_phys

$ sed -n '141,143p' os/libs/minix-boot/src/handoff_v1_write.rs
    /// Production senders all build a `BootReport`; the two direct-core
    /// faces do not call the envelope writer at all. Other crates' tests
    /// still use this shape, so it stays public but is not a production

$ rg -n "^### 2\.7|^### 2\.8" tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch2-ad3790cd.md
340:### 2.7 ARM32 对照：自己造一份 multiboot
373:### 2.8 本章归纳：C 交付物的形状

$ rg -n -o "Multiboot info 没有版本字段|cut_memmap.{0,12}对界外区间是空操作|add_memmap.{0,12}只抄过滤后的区间数值|粗档可能含保留区" tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch2-ad3790cd.md
397:add_memmap` 只抄过滤后的区间数值
397:Multiboot info 没有版本字段
397:cut_memmap` 对界外区间是空操作
428:粗档可能含保留区

$ printf 'len1=0x%x len2=0x%x len3=0x%x lenimg=0x%x\n' $((0x9000-0x1000)) $((0x200000-0x100000)) $((0x400000-0x300000)) $((0x1c0000-0x180000))
len1=0x8000 len2=0x100000 len3=0x100000 lenimg=0x40000
```

## 5. 结论

三个前次 HARD 仍全部 FIXED：I1 仍接受发送侧地址作为临时定位符并区分物理/虚拟失败面；角色仍按 x86/ARM/Rust 路径分记，C ARM 的自造记录仍是声明者与所有者重合的例子；镜像位置仍分成 C 侧链接布局重建与 Rust 跨镜像三个链接派生值。本次切片的 6 个 hunk 全部是去标识化或措辞收紧，逐条与 C 源及本章所属 Rust 交接核对，未发现新增事实矛盾；剩余六项均为前次已记或同类范围限定/措辞精度 SOFT，不构成 HARD。

HARD-REJECTIONS: 0
VERDICT: PASS
