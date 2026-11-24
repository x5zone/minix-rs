DOC: 01-boot-shim-bootstrap.md
CHAPTER: 2
INPUT-SHA256: c4b854082803eee4fdf6446e64138fde246d0cc29b91068cfa12cb6827fcef9d
HARD-REJECTIONS: 0
VERDICT: PASS

核对基线：输入切片 `tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch2-5fc84ca3.md`（436 行），
实测 sha256 = `c4b854082803eee4fdf6446e64138fde246d0cc29b91068cfa12cb6827fcef9d`，与 INPUT-SHA256 一致。
本文所有 `第 N 行` 均指该切片的行号；C 侧行号指 `minix3/` 下的源文件行号。只读核对，除本报告外未改任何仓库文件。
本章核心 C 断言全部可回放到源码；7 处精度问题均判 MINOR 并写明降级理由（见 §三），未计 HARD。

## 一、结论

- C 事实核对：PASS。识别头/flags、head.S 压栈次序与栈对齐算术、`get_parameters` 整份拷贝与三类载荷、
  `mb_set_param` off-by-one、`add_memmap`/`cut_memmap`、内核当第 M+1 个模块、`overlaps` 半开区间与相切、
  ARM 对照、D1–D5 均与 C 源码一致；off-by-one 的五种行为经原样复刻函数实跑确认。
- HARD-REJECTIONS: 0（无 MAJOR；7 项 MINOR 见 §三）。

## 二、逐项核对

### 1. Multiboot 识别头与 flags —— 第 27–33 行

- `第 30 行` 的加法恒等式成立：`head.S:52` 写的是 `-(MULTIBOOT_HEADER_MAGIC + MULTIBOOT_FLAGS)`，
  故 magic+flags+checksum == 0；这是恒等式，不是校验和算法。✓
- `第 31 行` “只置 WANT_MEMORY 与 MODS_ALIGNED”：`head.S:45` 正是
  `MULTIBOOT_HEADER_WANT_MEMORY | MULTIBOOT_HEADER_MODS_ALIGNED`（0x2|0x1=0x3）；
  未置 `MULTIBOOT_HEADER_HAS_VBE`(0x4)，`multiboot.h:64` 注释为 “Valid if mh_flags sets
  MULTIBOOT_HEADER_HAS_VBE”，所以四个视频字段应被忽略。✓（`head.S:59–66` 填了 EGA/80/25/0，但无标志位。）
- `第 32 行` “五个 `.long 0` 是 header_addr…entry_addr，同受 HAS_ADDR 管”：`head.S:53–57` 五个 0；
  `multiboot.h:57–62` 一处注释统管五个字段。✓
- `第 33 行` “boot2 按 ELF 头装载、不读识别头”：`sys/lib/libsa/loadfile.c:159–169` 按 ELF magic 分派；
  `grep -rn "1BADB002\|MULTIBOOT_HEADER_MAGIC" sys/arch/i386/stand/ sys/lib/` 无命中。✓
- `第 62 行` “`MULTIBOOT_MAX_MODS` 是 20…实际模块数最多 19”：`multiboot.h:244` 为 20；
  `pre_init.c:168` 与 `:195` 均为 `assert(k < MULTIBOOT_MAX_MODS)`，故模块数 ≤ 19，内核占下标 `k=count`。✓
- `第 70 行` “内核链接系统服务库的 assert（`__assert13`，打印后 panic），不是用户态那份（打印后 abort）”：
  `minix/lib/libsys/assert.c:13–22` 为 `printf(...)` + `panic("assert failed")`；
  `lib/libc/gen/assert.c:49–62` 为 `fprintf(stderr,...)` + `abort()`。✓
- `第 39–40 行` 两个魔术值：`multiboot.h:40,86` 为 `0x1BADB002`/`0x2BADB002`（最高半字节 1/2）；
  `pre_init.c:219` 是 `pre_init` 第一条语句。✓

### 2. `head.S` 入口：设栈、清状态、压栈次序 —— 第 74–102 行

- `第 78–89 行` 引文与 `head.S:68–77` 逐行一致（仅注释截短），`第 91 行` 的“止于 `call pre_init`、
  行序一致”成立。✓
- `第 93 行` “`load_stack` 是文件末尾 `.data` 的 4096 字节静态空间，`load_stack_start` 是高端地址”：
  `head.S:93–96`，`load_stack` 在前、`load_stack_start` 在后。✓
- `第 94 行` “`load_stack_start` 4096 对齐是构建保证”：`Makefile.inc:51` 的 unpaged 列表以 `head.o` 开头；
  `kernel.lds:18` 为 `.unpaged_data ALIGN(4096) : { unpaged_*.o(.data .rodata*) }`，head.o 的 `.data`
  （含 `load_stack`）是首个输入节，故 `load_stack_start = .unpaged_data + 4096`，页对齐。✓
  ARM 同构：`earm/head.S:52–55` 同写法，`earm/Makefile.inc:61` 同以 `head.o` 开头。✓
- `第 95 行` “`mov $0,%ebp` 断链；`push $0/popf` 净零、关中断/清 NT/清 DF”：`head.S:70–72`；效果描述正确。
  但“全零”字面不成立（EFLAGS bit 1 恒为 1），见 §三 MINOR-7。
- `第 96 行` “第二参数先压、第一参数后压”：`head.S:75–76` 先 `push %ebx` 再 `push %eax`；i386 SysV
  第一参数在最低地址，故 `eax` 为第一参数。`_C_LABEL` 在 `sys/arch/i386/include/asm.h:64–72`：
  `__ELF__` 下展开为 `x`，否则 `_ ## x`。✓
- `第 98 行` “`.data` 自带 4KB 零字节；`.bss` 清零靠装载器，且只在给了 `LOAD_BSS` 时清”：
  `loadfile_elf32.c:360–365` 为 `if (IS_BSS(phdr[i]) && (flags & LOAD_BSS)) BZERO(...)`；
  `loadfile.h:49` 定义 `LOAD_BSS 0x0008`，`loadfile_machdep.h:35` 的 `LOAD_KERNEL` 经 `LOAD_ALL`(0x7f) 含该位。✓
- `第 100 行` 栈对齐算术：栈顶 top ≡ 0 (mod 16)；`push $0; popf` 净 0，`push $0` 后 top−4，
  两参数到 top−12，`call` 压返回地址后入口 top−16 ≡ 0；SysV 要求入口 `%esp ≡ 12`（即 `%esp+4 ≡ 0`），
  故差 4 字节，补一次 push（共 20 字节）才合规。算术与结论正确。✓
- `第 102 行` 两条 push 对调：`pre_init(magic, ebx)` 收 `magic=ebx`，`assert(magic == MULTIBOOT_INFO_MAGIC)`
  失败；`libsys/assert.c:17` 只打印 file/line/expr，不打印值。✓

### 3. `get_parameters`：整份拷贝与三类载荷 —— 第 106–131 行

- `第 108–114 行` 引文与 `pre_init.c:97,108` 逐字一致；`pre_init.c:224` 的调用是
  `get_parameters(ebx, &kinfo)`。`struct kinfo` 第一字段确为 `multiboot_info_t mbi`（`param.h:14–16`），
  故 `第 116 行` 的“同名陷阱”描述正确。✓
- `第 116 行` “拷贝后 `ebx` 指向的结构体不再被引用”：`get_parameters` 之后只用局部 `mbi`（副本）；
  全仓 `kinfo.mbi` 的后续使用只有 `mi_mods_count` 标量（`main.c:160,162`、`protect.c:288`），无指针解引用。✓
- `第 120–122 行` 三类载荷：命令行 `pre_init.c:124–146`；模块表 `:170–171`；内存图 `:175–188`。✓
- `第 126–129 行` 五个字段：`mem_high_phys=0`、`user_sp/_kern_vir_base`、`vir_kern_start/_kern_vir_base`、
  `bootstrap_start/_kern_unpaged_start`、`bootstrap_len = _kern_unpaged_end − start`，全部见 `pre_init.c:111–116`；
  `user_sp` 后段被 `USR_STACKTOP` 覆盖（`:156`）。✓
- `第 131 行` “unpaged 低地址、虚拟=物理”：`kernel.lds:14` 起于 `_kern_phys_base`，`:22` 才 `. += _kern_offset`；
  `kmain` 不在 unpaged 列表（`Makefile.inc:51–54` 无 main.c），落在高半。✓

### 4. 命令行解析与 `arch=`/`board=` —— 第 133–141 行

- `第 133 行` 解析器与 `pre_init.c:124–146` 一致：`HAS_CMDLINE` 门、手写逐词、`if (*p++ != '=') continue;`
  不会死循环（每轮至少前进一字节）。✓
  唯一精度问题：“命令行缓冲按 `MULTIBOOT_PARAM_BUF_SIZE`（1024）开”指代不清——
  `cmdline` 是 `#define BUF 1024; static char cmdline[BUF]`（`pre_init.c:104–105`），
  `MULTIBOOT_PARAM_BUF_SIZE` 只用于 `kinfo.param_buf`（`param.h:28`、`multiboot.h:259`）。见 MINOR-1。
- `第 135 行` 两条固定键无条件写入：`pre_init.c:149–150`；`BOARD_ID_INTEL` 固定；`ARCHVARNAME` 在
  `minix/kernel/` 只有这两处写点、无读点，`BOARDVARNAME` 在 `main.c:133` 经 `get_value` 读。✓
  `get_value`（`main.c:481–503`）从头扫、返回第一条匹配，故“非首条外部 board 可遮蔽内核值”成立。✓
- `第 139–141 行` `mb_set_param` 三件事：`pre_init.c:44–45` 仅两个专用键 `strcmp`，`const.h:137–140`
  为 `"cttyline"`/`"cttybaud"`；删除段 `:48–55` 整段左移；找尾 `:61–63` 走到双 NUL，空缓冲不前进。✓

### 5. `mb_set_param` off-by-one —— 第 143–174 行

`第 147–151 行` 的示意与 `pre_init.c:48–59` 一致：`while (*p++)` 停在 NUL 后已把 `p` 推到下一条首字节，
随后的独立 `p++` 又多走一字节。用原样函数体（`/tmp/factchk-ch2/sim/mb.c`）实跑，五种情形：

| 情形 | 实测缓冲 | 章节表 |
|---|---|---|
| `A=1`、`B=2` 后写 `B=3` | `[A=1][B=2][B=3]` | `第 159 行` 两条 `B` ✓ |
| 外部 `board=bar` 为首条，再写 `arch`/`board` | `[arch=intel][board=intel]` | `第 161/171 行` 内核值胜出 ✓ |
| 外部 `board=bar` 非首条 | `[foo=x][board=bar][arch=intel][board=intel]` | `第 160/170 行` 两条、外部遮蔽 ✓ |
| `A=1`、`xboard=qq` 后写 `board=intel` | `[A=1][x][board=intel]` | `第 160 行` 中段删、留伪记录 ✓ |
| 空键写 `""="v"` 于 `[A=1][B=2]` | `[A=1][B][=v]` | `第 163 行` 从 `=` 起删、后续截断 ✓ |

结论：`第 154 行` 的机理与 `第 158–163 行` 的表全部成立。✓

### 6. `param_buf` 格式、容量与 rootdevname 链 —— 第 176–183 行

- `第 176 行` “NUL 分隔 + 额外 NUL”、容量检查 `p+namelen+valuelen+3 > bufend` 返回 −1：
  `pre_init.c:61–74`；三处调用（`:144,:149,:150`）全部忽略返回值。✓
- `第 178 行` 链：`do_getinfo.c:143–145` 以 `kinfo.param_buf` 为 `GET_MONPARAMS` 拷出点；
  `pm/main.c:169` 在启动期缓存进 `monitor_params[MULTIBOOT_PARAM_BUF_SIZE]`（`pm/glo.h:10`）；
  `sysenv.c:59` 用 `svrctl(PMGETPARAM,...)`。✓
- `第 182 行` RAMDS `rc:56–60` 拼 `/dev/`、未设打印 “rootdevname not set”。✓
  第 183 行 mib：`mib/kern.c:103` 以键 `rootdevname` 走 `PMGETPARAM`，导出 `kern.root_device`。✓

### 7. 两档内存来源 —— 第 191–198 行

- `第 193 行` 细档：`pre_init.c:175–183` 只看 `HAS_MMAP`(0x40)、只收 `mm_type == 1`
  （`multiboot.h:243`），其余类型在此丢弃。✓
- `第 194 行` 步长 `mm_size + sizeof(mm_size)`：`pre_init.c:179–180`；`multiboot.h:89–91` 注释原文
  “mm_size specifies the size of all other fields *except* for mm_size… count mm_size + 4 bytes”。
  E820 查询在 `biosmemx.S:90`（`getmementry`，`:116` 为 `0xe820`）。✓
  “从 E820 返回缓冲区继承”一句无源码支撑（E820 缓冲区无自描述长度字段），见 MINOR-3。
- `第 195 行` 粗档：`pre_init.c:184–188` 的 `[0, mem_lower*1024)` 与 `[0x100000, 0x100000+mem_upper*1024)`；
  `:185` 先 `assert(HAS_MEMORY)`；`exec.c:725` 恒置 `HAS_MEMORY`。✓
- `第 198 行` `pg_alloc_page` 从最高条目尾部向下发：`pg_utils.c:145–157`（`m = mmap_size-1` 向下、
  `mm_length -= PAGE`、返回 `base+new_length`）。✓

### 8. `add_memmap` / `cut_memmap` —— 第 204–226 行

- `第 204 行` `MAXMEMMAP` 40：`param.h:13`；`mmap_size` 是遍历边界、切除不回缩：`cut_memmap`
  不清 `mmap_size`（`pg_utils.c:32–63`）。✓
- `第 208–211 行` 引文与 `pg_utils.c:93–98` 一致；`第 213 行` `LIMIT 0xFFFFF000` 与注释原文
  “Truncate available memory at 4GB as the rest of minix currently can't deal with any bigger.”
  （`:89–92`）一致；条目类型恒为 `MULTIBOOT_MEMORY_AVAILABLE`（`:109`）。✓
- `第 215 行` 次序：容量断言（`:97`）在 `if (len == 0) return`（`:98`）之前；`kernel_may_alloc` 断言在
  取整之后（`:102`）。✓
- `第 216 行` 满槽断言先于找空位：`:97` 与 `:104`；`panic("no available memmap slot")`（`:120`）
  只在 assert 被编掉时可达。✓
- `第 217 行` 空位判据是 `mm_length == 0`（`:106`）；`0 < len < 4096` 经 `rounddown`（`:100`）变 0 仍被写入，
  且 `mmap_size` 会被推高（`:110–111`）。✓
- `第 218 行` `if (m >= mmap_size) mmap_size = m+1`（`:110–111`）；`pg_alloc_page` 先
  `if (!mmap->mm_length) continue`（`:147`）；`cut_memmap` 只走到 `mmap_size`（`:44`）。✓
- `第 219 行` 取整示例：`roundup(0x1001)=0x2000`、`rounddown(0x2000)=0x2000`，得 `[0x2000,0x4000)`，
  原终点 `0x3001`，外移 < 一页。✓ “已核对调用点起点页对齐、缺口不可达”依赖固件 E820 起点页对齐，
  见 MINOR-6。
- `第 220 行` `mem_high_phys` 只增不减：`:112–115`；`pg_identity` 用它（`:170,178–181`）。✓
- `第 222 行` 分支不对称：if 分支 `mmap_size = 0`（`pre_init.c:176`），else 分支不写（`:184–188`）；
  `memset(cbi->memmap,...)`（`:173`）不含 `mmap_size`（`param.h:18–20` 是分离字段），故靠 `.bss` 零初值。✓
- `第 224 行` `kernel_may_alloc`：`pre_init.c:33` 的 unpaged 副本 + `glo.h:76` 的 `EXTERN` 经
  `table.c:30` 的 `_TABLE` 生成 paged 副本；`main.c:142` 写 1、`:105` 写 0；`pg_utils.c:42,102` 断言。
  pre_init.o/pg_utils.o 经 `objcopy --prefix-symbols=__k_unpaged_`（`Makefile.inc:67`）与 paged 副本分名，
  故“两个同名定义”成立。✓
- `第 226 行` `cut_memmap` 起点向下、终点向上（`:37–40`），`substart>=subend` 跳过（`:52`），
  命中先清零再补左右余量（`:57–61`）；示例 `[0x400123,0x401F00)` 于 `[0x100000,0x1000000)` 得
  `[0x100000,0x400000)`/`[0x402000,0x1000000)`，长度守恒。✓

### 9. `alloc_lowest` 参数错位与“第三行常态” —— 第 232–262 行

- `第 232 行` 唯一调用点：`arch_smp.c:76`（`copy_trampoline`）；`arch_smp.c:81` 断言 `< (1<<20)`；
  跳板是 `.code16`（`trampoline.S:5–8`）。✓
- `第 234 行` `cut_memmap(cbi, lowest, len)`（`pg_utils.c:81`）第三参数是结束地址，传的是长度。✓
- `第 236–240 行` 三行表：`lowest==0` → `[0,len)`；`0<lowest<len` → 尾部少 `lowest`；`len<=lowest` → 不切。
  均为 `cut_memmap` 的夹取语义（`:44–52`）直接后果。✓
- `第 244–247 行` 四前提：① `main.c:147` `cstart()`→`:474` `arch_init()`，`:311` 才 `smp_init()`；
  ② `arch_system.c:277–278` 切 `[0,0x4FF]→[0,0x1000)` 与 `[0x90000,0xFFFFF]→[0x90000,0x100000)`，
  `add_memmap` 起点 `roundup`（`pg_utils.c:99`）→ 最低基址 ≥ 0x1000；③ 跳板实测 0x8A4 = 2212 B
  （`trampoline` 0x0、`__trampoline_end` 0x8A4，按 `CONFIG_MAX_CPUS=1` 汇编），`roundup`=4096；
  ④ `grep -rn alloc_lowest minix/kernel` 只有 `arch_smp.c:76`。四前提成立 → `len == lowest`（4096==0x1000 时取等），
  落在第三行。✓
- `第 251–255 行` “不说明不会当场被踩”、`copy_trampoline` 只校验地址足够低：`arch_smp.c:81`。✓
- `第 257 行` `pg_alloc_page` 细节：`:145–159`；三条断言（`:143,:149,:150`）；`alloc_lowest` 断言
  `len>0`（`:71`）、`lowest != EMPTY`（`:80`）、记账（`:82`）；`panic("can't find free memory")`（`:159`）。✓
- `第 261 行` “两个消费点”与源码不符：`pg_alloc_page` 唯一调用点是 `pg_map`（`pg_utils.c:289`），
  `pg_map` 唯一调用点是 `protect.c:381`（`PG_ALLOCATEME`）；第 312 行自己也写“唯一…那条链”。见 MINOR-5。
- `第 266 行` VM 16 条：`vm/utility.c:59` `for(i=0;i<MIN(MAXMEMMAP,NR_MEMS);i++)`，`:58` 注释原文
  “Any memory chunk in excess of NR_MEMS is silently ignored”；`const.h:98` `NR_MEMS 16`，`param.h:13` 40 → 24 条被忽略。✓

### 10. `overlaps` 与内核当第 M+1 个模块 —— 第 272–295 行

- `第 276–281 行` 宏与 `pre_init.c:82–84` 逐字一致（含续行）。✓
- `第 283 行` 半开区间：`mod_end` 在 `multiboot.h` 的模块结构里无任何注释（`:105–110`）；
  `exec.c:752–753` 填 `mmo_start = bim->base`、`mmo_end = bim->base + bim->len`，`bim->len` 为
  `pread` 读到的文件字节数（`exec.c:584–618`），即最后一个字节之后。✓
- `第 284 行` `OVERLAP` 探两点（对方起点、对方最后字节），双向各查一次；`overlaps` 对每个
  `m != cmp_mod` 调用（`pre_init.c:85–91`），调用点 `:201–207` 对每条记录各调一次。✓
- `第 287–289 行` `k = mi_mods_count`、`assert(k < MAX)`、`module_list[k] = [kernbase, kernbase+kernsize)`、
  `mods_with_kernel = k+1`：`pre_init.c:194–199`；`kernbase/kernsize` 为 `&_kern_phys_base`/`&_kern_size`
  （`:100–103`），`kernel.lds:4–5,33–34` 给出 `0x00400000`/`0xF0400000` 与 `.bss` 末尾算出的 `_kern_size`。✓
- `第 291 行` panic 串 `"overlapping boot modules/kernel"`（`:207`）。✓
- `第 293 行` 去掉 `-1` 的相切误报：`OVERLAP(B,A)` 中 `INRANGE(B, A->mod_end=0x200000)` 为真，
  合法布局 panic。✓
- `第 295 行` 去掉 `overlaps` 时第二次 `cut_memmap` 落在已排除区间 → `substart>=subend` 空操作
  （`pg_utils.c:52`），账不坏、只坏内容。✓

### 11. 三处改账与 12 个模块 —— 第 299–316 行

- `第 302 行` `protect.c:411–412` 以 `mod_start` 为源、`mod_end-mod_start` 为长度装 VM；
  `:450` `add_memmap(&kinfo, mod->mod_start, mod->mod_end-mod->mod_start)`；
  `:451` `mod->mod_end = mod->mod_start = 0`；`:454` `vm_allocated_bytes = alloc_for_vm`。✓
- `第 303 行` `main.c:301` `add_memmap(&kinfo, kinfo.bootstrap_start, kinfo.bootstrap_len)`；
  此时 `kernel_may_alloc` 仍为 1（`:142` 置 1，`:105` 才置 0）；`kinfo` 定义在
  `usermapped_data.c:7` 的 `.usermapped` 段。✓
- `第 307 行` add 第三参数是长度、cut 第三参数是结束地址：`pg_utils.c:86`/`:32`。✓
  但调用点清单漏了 `arch_system.c:277–278` 两处 `cut_memmap`，见 MINOR-4。
- `第 310 行` `NR_BOOT_MODULES = INIT_PROC_NR + 1`：`com.h:70,72,74`，`LAST_SPECIAL_PROC_NR=11`
  → 12；`main.c:160–162` 的计数核对成立。✓
- `第 311 行` VM 接手后补总量与放回：`vm/main.c:485–490` 对 `module_list`（除内核项）逐个
  `mem_add_total_pages`；`:514–519` `exec_bootproc` 后 `free_mem(ip->start_addr, ip->len)`。✓
- `第 312 行` 唯一 `pg_alloc_page` 路径：`protect.c:379–386` `libexec_pg_alloc` → `pg_map(PG_ALLOCATEME,...)`
  → `pg_utils.c:288–289`。✓

### 12. 三层检查 —— 第 320–338 行

- 次序层 `assert(mi_mods_count > 0)`（`pre_init.c:169`）在 `HAS_MODS`（`:167`）之后；反序时
  `exec.c:742–762` 仍置 `HAS_MODS`（`btinfo_modulelist` 非空）而 `num=0`；分配失败时
  `exec.c:564–568` 提前 `return`、标志不置。分支判据与表一致。✓
- 条数层 20/12：见 §1、§11。✓
- 区间层：见 §10。✓

### 13. ARM32 对照 —— 第 342–371 行

- `第 344–346 行`：`earm/head.S:25–28` `MINIX: b multiboot_init`；`:52–55` `load_stack` 在 `.data` 末尾；
  `:31–46` `mov fp,#0` → `bl pre_init` → `ldr sp,=k_initial_stktop` → `bx kmain`。✓
- `第 351–352 行`：`earm/pre_init.c:374` 签名为 `pre_init(int argc, char **argv)`，`bootargs=argv[1]`（`:392`）；
  x86 经 `%eax` 压栈（`head.S:86–87`），ARM 留在 `r0`（`head.S:45` 注释 + `bx r2`）。✓
- `第 354 行`：`earm/pre_init.c:190–226` `setup_mbi` 先 `memset`，再置 `MODS|MEM_MAP|CMDLINE`
  （`:193–195`）；`mb_modlist[i].mod_start = MB_MODS_BASE + i*MB_MODS_ALIGN`（`:200–203`，8 MiB）；
  内存表一条 `0x80000000 + 0x10000000`（`:184–186,213–216`）；`mbi->cmdline = bootargs`（`:207`，
  注释 “morph the bootargs into multiboot”）。✓
- `第 358 行`：`earm/pre_init.c:167–169` `INRANGE` 上界为 `<= thismod->mod_end`（捕获外层 `thismod`），
  `OVERLAP` 第二项 `mod2->mod_end`、无 `-1`，确为闭区间。✓
- `第 360 行`：模块槽距 8 MiB、`mod_end = start + MB_MODS_ALIGN - ARM_PAGE_SIZE`（`:202–203`），
  故合成模块间留一页、不相切；内核项无减页（`:322–323`）；`MB_MODS_BASE 0x82000000` −
  `_kern_phys_base 0x80200000`（`earm/kernel.lds:4`）= 0x1E00000（30 MiB），恰在此长度相切被误报。✓
  内存表仅一条 → 16 条截断无风险。✓

### 14. D1–D5 与交付形状 —— 第 375–397 行

- 五组记录（`第 377–385 行`）：`mbi`、`param_buf`、`memmap/mmap_size/mem_high_phys`、
  `module_list/mods_with_kernel/kern_mod`、`bootstrap_start/len` + `freepde_start`（`param.h:14–47`）；
  `struct kinfo` 无“可用总量”字段（只能累加 `memmap` 前 `mmap_size` 条）。✓
- D1 `第 389 行`：`cut_memmap` 循环是 `get_parameters` 末段（`pre_init.c:201–215`），`pre_init` 之后才
  `pg_clear/pg_identity/pg_mapkernel/pg_load/vm_enable_paging`（`:228–236`）；`pg_identity` 开头
  `assert(cbi->mem_high_phys)`（`pg_utils.c:170`）；`pg_mapkernel` 只用链接常量与 `pagedir`
  （`:186–202`，`pagedir` 由 `pg_clear` 清零 `:254–257`）。✓
- D2 `第 390 行`：内核区间来自 `_kern_phys_base`/`_kern_size`（`pre_init.c:196–197`）。✓
- D4 `第 392 行`：`pre_init.c:238` `return &kinfo`；`head.S:86–87` `push %eax; call kmain`；
  与 `:76` 给 `pre_init` 的 `push %eax` 是两条指令。✓
- D5 `第 393 行` 与换栈 `第 395 行`：`head.S:84` `mov $k_initial_stktop,%esp`；
  `k_initial_stktop` 定义在 `mpx.S:634`（mpx.o 不在 unpaged 列表，落高半 `.bss`）。✓
- `第 397 行`：`cut_memmap` 对界外区间是空操作（`pg_utils.c:44–52`），镜像落区无独立检查；
  `struct multiboot_info` 无版本字段（`multiboot.h:104–182`）。✓

## 三、MINOR 清单（7 项，均降级为 MINOR，不计 HARD）

降级总理由：以下 7 项都不改变任何 C 行为结论，也不影响读者按章节复现；核心断言与源码逐条吻合。

1. `第 133 行`：“命令行缓冲按 `MULTIBOOT_PARAM_BUF_SIZE`（1024）开”指代不清。若“命令行缓冲”指
   `cmdline`，它实际是 `#define BUF 1024`（`pre_init.c:104–105`）；若指解析结果所在的
   `kinfo.param_buf`，则该缓冲由 `MULTIBOOT_PARAM_BUF_SIZE` 定（`param.h:28`），但说法应改。
   数值同为 1024，行为无差。建议写成“`cmdline` 按 `BUF`（1024）开，`param_buf` 按
   `MULTIBOOT_PARAM_BUF_SIZE`（1024）开”。
2. `第 58 行`：“再以 `rootdevname=` 写进 `boot.cfg.default`”。`update_bootcfg.sh:96` 剥前缀、
   `:22` 的 `eval` 替换模板变量、`:123` 追加菜单行，产物是 `/boot.cfg`（`:137` `mv $TMP /boot.cfg`）；
   `boot.cfg.default` 是输入模板。建议改成“写进生成的 `/boot.cfg`”。
3. `第 194 行`：“‘长度字段不算自己’的约定也是从 E820 的返回缓冲区继承来的”。E820 返回缓冲区
   （`biosmemx.S:84–120`，5 个 int）没有自描述长度字段，长度由 ECX 给出；`mm_size` 是 Multiboot 的
   字段。此句无源码支撑，建议删去“继承”因果，只保留“与 E820 条目计数方式类似”。
4. `第 307 行`：调用点清单“pre_init.c、main.c、protect.c 与 pg_utils.c”漏了 `arch_system.c:277–278`
   的两处 `cut_memmap`（`arch_init` 末尾保留 BIOS 区）。列表不完整，但第 245 行已正确描述这两次切除。
5. `第 261 行`：“`pg_alloc_page` 服务…两个消费点”。`pg_alloc_page` 的唯一调用点是 `pg_map`
   （`pg_utils.c:289`），`pg_map` 的唯一调用点是 `protect.c:381`；第 312 行也写“唯一…那条链”。
   建议改为“一个消费路径的两个称呼”或直接写一条链。
6. `第 219 行`：“已核对过的调用点起点都页对齐，因此这条缺口不可达”。x86 细档的起点是固件 E820
   的 `mm_base_addr`（`pre_init.c:182`），代码不校验其页对齐；结论依赖“固件给的 base 页对齐”
   这一未写明的假设。建议把“不可达”降为“在已观测的 E820 布局下不可达”。
7. `第 95 行`：“`push $0`/`popf` 把 EFLAGS 装成全零”。EFLAGS bit 1 恒读为 1，字面“全零”不可达；
   列出的效果（IF=0、NT=0、DF=0）正确。建议改“清成已知状态（IF/NT/DF 归零）”。

## 四、Replay（在 `minix3/` 下执行）

```
$ grep -n "MULTIBOOT_FLAGS\|MULTIBOOT_HEADER_MAGIC" minix/kernel/arch/i386/head.S
45:#define MULTIBOOT_FLAGS (MULTIBOOT_HEADER_WANT_MEMORY | MULTIBOOT_HEADER_MODS_ALIGNED)
48:	.long MULTIBOOT_HEADER_MAGIC
52:	.long -(MULTIBOOT_HEADER_MAGIC + MULTIBOOT_FLAGS)

$ grep -n "multiboot_init:" -A 10 minix/kernel/arch/i386/head.S
68:multiboot_init:
69-	mov	$load_stack_start, %esp	/* make usable stack */
70-	mov	$0, %ebp
71-	push	$0	/* set flags to known good state */
72-	popf	/* esp, clear nested task and int enable */
73-	push	$0
75-        push    %ebx	/* multiboot information struct */
76-	push	%eax	/* multiboot magic number */
77-        call    _C_LABEL(pre_init)

$ grep -n -A 2 "while (\*p++)" minix/kernel/arch/i386/pre_init.c
56:		while (*p++)
57-			;
58-		p++;

$ grep -n "cut_memmap(cbi, lowest, len)" minix/kernel/arch/i386/pg_utils.c
81:	cut_memmap(cbi, lowest, len);

$ grep -n "INRANGE\|OVERLAP" minix/kernel/arch/i386/pre_init.c minix/kernel/arch/earm/pre_init.c
minix/kernel/arch/i386/pre_init.c:82:#define INRANGE(mod, v) ((v) >= mod->mod_start && (v) < mod->mod_end)
minix/kernel/arch/i386/pre_init.c:83:#define OVERLAP(mod1, mod2) (INRANGE(mod1, mod2->mod_start) || \
minix/kernel/arch/i386/pre_init.c:84:			INRANGE(mod1, mod2->mod_end-1))
minix/kernel/arch/earm/pre_init.c:167:#define INRANGE(mod, v) ((v) >= mod->mod_start && (v) <= thismod->mod_end)
minix/kernel/arch/earm/pre_init.c:168:#define OVERLAP(mod1, mod2) (INRANGE(mod1, mod2->mod_start) || \
minix/kernel/arch/earm/pre_init.c:169:	    INRANGE(mod1, mod2->mod_end))

$ grep -n "MAXMEMMAP 40\|NR_MEMS            16" minix/include/minix/param.h minix/include/minix/const.h
minix/include/minix/param.h:13:#define MAXMEMMAP 40
minix/include/minix/const.h:98:#define NR_MEMS            16

$ grep -n "MB_MODS_BASE\|MB_MODS_ALIGN" minix/kernel/arch/earm/pre_init.c
182:#define MB_MODS_BASE  0x82000000
183:#define MB_MODS_ALIGN 0x00800000 /* 8 MB */
```

补充 replay（跳板尺寸，用临时 stub 头汇编 `trampoline.S`，未改仓库）：
`__trampoline_end = 0x8A4`（`nm -n tr1.o`，`CONFIG_MAX_CPUS=1`），即 2212 B，`roundup`=4096。

补充 replay（off-by-one 行为）：`/tmp/factchk-ch2/sim/mb.c` 逐字复刻 `pre_init.c:35–75` 后实跑，
输出 `[A=1][B=2][B=3]`、`[arch=intel][board=intel]`、`[foo=x][board=bar][arch=intel][board=intel]`、
`[A=1][x][board=intel]`、`[A=1][B][=v]`，与第 158–163 行表逐行吻合。

## 五、阴性声明（扫了什么、发现数、N=0 不覆盖什么）

| 检查 | 扫了什么 | 发现数 | N=0 时不覆盖 |
|---|---|---|---|
| 识别头/flags | `head.S` 全文、`multiboot.h:40–259`、stand 下 `1BADB002` 全 grep | 0 | Multiboot 规范外部条文只按通行定义核对 |
| head.S 入口/栈 | `head.S` 全文、`Makefile.inc`、`kernel.lds`、`asm.h`、`loadfile_elf32.c`/`loadfile.h`/`loadfile_machdep.h` | 1 MINOR（EFLAGS 全零） | 未反汇编实际 `pre_init` 目标码确认无 SSE 对齐依赖 |
| `get_parameters` | `pre_init.c:94–215`、`param.h`、`main.c`、`protect.c` 的 `kinfo.mbi` 使用点 | 0 | 未核 ARM 侧 `mb_set_param` 与 x86 的逐字差异（只按同构说法抽查） |
| `mb_set_param` | 函数逐字复刻实跑 5 种输入 | 1 MINOR（缓冲宏归属） | 未测 `bufend` 边界（1024 字节刚好打满）的返回值路径 |
| 内存账 | `pg_utils.c` 全文、`pre_init.c:159–215`、`main.c:301`、`protect.c:450`、`arch_system.c:277–278` | 2 MINOR（调用点清单、页对齐可达性） | 未在真机 E820 dump 上验证“起点全部页对齐” |
| 跳板 | `arch_smp.c:60–96`、`trampoline.S` 汇编测尺寸、四前提逐个 grep | 1 MINOR（消费点计数） | 未验证“AP 生命周期在 VM 启动前结束”的运行时序 |
| overlaps/M+1 | `pre_init.c:77–215`、`exec.c:495–635,713–761`、`kernel.lds` | 0 | 未穷举所有 `mods_with_kernel` 取值的 O(n²) 行为 |
| ARM | `earm/head.S`、`earm/pre_init.c:162–412`、`earm/kernel.lds`、`earm/Makefile.inc` | 0 | 未核 ARM 启动器如何填 `argc/argv`（只看内核侧） |
| D1–D5 | `pre_init.c:217–238`、`pg_utils.c:162–257`、`main.c:115–311`、`usermapped_data.c` | 0 | D3/D5 的建表次序属 02 篇，本章只核调用位置 |

## 六、最终判定

VERDICT: PASS。HARD-REJECTIONS: 0。7 项 MINOR 均为精度/表述问题，不改变任何 C 行为结论。
