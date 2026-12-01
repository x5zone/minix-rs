# 01 · 引导交接：三个接收对象、四条不变量与五条生产路径

> **前置概念**：读者知道固件/引导器会把机器交给操作系统，知道 CPU 上电后先跑一段固件代码，也知道地址空间切换后“地址”不再等于“内容”。不需要预先了解 Minix3 源码。
> **本篇范围**：从引导器交出控制权，到内核用 `kmain` 接收一份可验证的交接记录为止。链接布局、ELF 摆放、换栈进入高半的完整机制归 [02 篇](02-higher-half-kernel.md)；Rust 侧的设计理由归 Ch3，落地实现归 Ch4。
> **第一次读**：§1.0 → §1.1 → §1.2 → §1.3 → §2.0 → §2.1 → §2.2；§1.4/§2.3 是章末自检。其余小节按主题查证，第二遍再读。

## 1. 概述

一次引导交接的成败，往往不取决于跳转指令，而取决于跳转之后内核还能不能拿到正确的数据。引导侧交给 `pre_init` 的原始信息与内存表都只是“当时有效”的输入；内核必须先把它整理成暂存，再复制成自己的最终全局。进程镜像不是 loader 载荷：`image[]` 是内核自带的静态表，由 `kmain` 覆盖进 `boot_procs`（§1.1）。

### 1.0 问题与范围

内核接手时只面对三个问题：**带什么**、**何时带**、**带成什么形状**。带什么，是引导侧已经放在内存里的那组数据；何时带，是内核必须在这些数据还有效时把它复制走；带成什么形状，是复制之后内核能直接消费的结构，而不是继续信任原始指针。

本篇把这三个问题收在“交接”这个词上。交接不是一次跳转，而是一次**责任转移**：跳转之前，原始信息由引导侧提供；`pre_init` 在内核 `.unpaged_bss` 里整理出暂存副本；`kmain` 再把它复制到 `.usermapped` 最终全局。判据不靠口头承诺，而靠四条接收侧不变量（§1.2）和五条生产路径的共同收敛形状（§1.3）。

范围边界要先说清。`cstart` 内部的 `prot_init`、`init_clock`、`env_get` 键展开、`kinfo`/`kuserinfo` 的逐项填充，属于 [03 篇](03-kmain-cstart.md) 的“交接后初始化”；链接布局、ELF 摆放、换栈进入高半属于 [02 篇](02-higher-half-kernel.md)。本篇只在 `kmain` 的接收段停住，把 `cstart` 当作下游边界，不展开其内部。

### 1.1 接收对象：三件套

引导侧交给内核的不是一个地址，而是三个需要分别对待的接收对象。

第一个对象是 `kinfo_t`。`pre_init` 在内核 `.unpaged_bss` 里构建它的暂存副本（四条不变量见 §1.2；`.unpaged_bss`/`.usermapped` 是链接段名，只用于区分 staging/final 副本，链接布局细节归 02 篇），`local_cbi` 指向这份副本；它定义在 [param.h](minix3/minix/include/minix/param.h)，装着引导参数、内存区间清单 `memmap`/`mmap_size`、模块清单 `module_list`、零值 `boot_procs` 字段（`kmain` 随后用 kernel 自带的 `image[]` 覆盖全局 `kinfo.boot_procs`），以及 `pre_init` 写入、`env_get` 读取的键值串 `param_buf`。它是接收侧最完整的结构，也是 `kmain` 第一段要复制到 `.usermapped` 全局的主体；`kmain` 的签名是 `kinfo_t *local_cbi`，§2.0 展开。

第二个对象是 `kmessages`（内核内部别名为 `kmess`，见 [glo.h](minix3/minix/kernel/glo.h)）。`pre_init` 在内核 `.unpaged_bss` 里放一份暂存缓冲承载内核诊断消息；`get_parameters` 的形参 `cbi`（`pre_init` 以 `&kinfo` 传入）的 `cbi->kmess` 字段指向这份缓冲。`kmain` 在入口把它复制到 `.usermapped` 全局 `kmess`，避免后续输出依赖暂存副本。

第三个对象是 kernel 的 `image[]`。它的元素类型是 `boot_image`（进程镜像条目，字段含进程号、名字、endpoint 与装载区间；定义在 [type.h](minix3/minix/include/minix/type.h)）；`image[]` 定义在 [table.c](minix3/minix/kernel/table.c)、声明在 [glo.h](minix3/minix/kernel/glo.h)，`kinfo.boot_procs[]` 与它元素类型相同。`kmain` 不重新构造进程表，而是在同尺寸核对之后用 `image[]` 整段覆盖全局 `kinfo.boot_procs`（复制来的零值；唯一来源是 kernel `image[]`，不是 loader 载荷）。

三个对象的产生者、消费者与可用窗口：`kinfo_t` 与 `kmessages`/`kmess` 由 `pre_init` 产生，副本在 `.unpaged_bss` 暂存里，只有在 `kmain` 把它复制到 `.usermapped` 最终副本之前可用（复制先于使用，见 §1.2 的 I1）；`image[]` 由内核自带，不经过 loader，也没有这个窗口。三个对象各自的字段、生产者/消费者与 I1/I2/I4 的投影见 §2.2 的速查表。

### 1.2 四条不变量

四条不变量不是口号，而是四条可以在 C 代码里逐条指认的接收侧条件。

| 编号 | 名称 | 判据 | 破坏形态 |
|---|---|---|---|
| I1 | 复制先于使用 | `kmain` 入口先把 `local_cbi` 复制进全局 `kinfo`，再使用 | 把 `pre_init` 暂存当最终全局，读到暂存副本 |
| I2 | 形状一致 | `sizeof(kinfo.boot_procs) == sizeof(image)`，随后用 `image[]` 覆盖 `boot_procs` | 两段尺寸不等，`memcpy` 越界或截断 |
| I3 | 下游顺序 | `cstart` 在复制之后、`BKL_LOCK`/`proc_init` 之前运行 | `cstart` 先于复制运行，读到不含引导器数据的 `kinfo` |
| I4 | 缺省有来源 | `board` 键由生产侧 `pre_init` 在交接前写入；`kmain` 只做名字→板号映射 | 缺省没有生产侧来源；未知非空 `board` 名被映射为 0 当板号；键缺失时 `env_get` 返回 NULL 并穿过 `kmain` 进入无守卫的 `strncmp` |

I1 的关键是“先复制、后使用”，不是“复制一份就行”。`kmain` 的 `local_cbi` 指向 `pre_init` 的 `.unpaged_bss` 暂存 `kinfo`；它不是 `.usermapped` 最终全局，只在启动早期可用。复制之后，内核持有的是全局 `kinfo`（`.usermapped` 最终副本），暂存指针只在复制那一小段里出现。

I2 的关键是“形状一致”。`image[]` 与 `kinfo.boot_procs[]` 在声明上就是同元素类型的数组；`assert(sizeof(kinfo.boot_procs) == sizeof(image))` 钉住两段尺寸相等，随后一次整段 `memcpy` 把 `image[]` 覆盖到 `boot_procs`。尺寸不等时，复制不是“少一点”，而是越界或截断，后续进程表会读到错误条目。

I3 的关键是“下游顺序”。`cstart` 是接收之后的第一段 C 初始化；它必须在复制之后运行，否则它读到的 `kinfo` 还没有内容。`cstart` 内部怎么按 `env_get` 键填充，属于 [03 篇](03-kmain-cstart.md)；本篇只保留“它在复制之后”这一条边界。

I4 的关键是“缺省在交接前已有来源”。`board` 键不是 `kmain` 自己补的，而是生产侧 `pre_init` 在交接前写入；`kmain` 只把名字映射成板号。把缺省来源错记到接收侧，就会与 C 代码的调用链不符。具体的 `env_get`/`strncmp` 符号链留给 §2.1。

四条不变量覆盖的是“交接是否成立”，不是“交接之后系统是否跑得起来”。后者是 03 篇的初始化、02 篇的进入高半、以及后续调度/IPC 篇的内容。

### 1.3 三架构对照：三条生产链与两条辅助面

交接的接收侧是同一份 `kinfo_t`/`boot_image` 形状，但发送侧有三类引导面、三个 CPU 架构。这里的“引导面”按交接发生的位置分组：UEFI 固件、U-Boot、以及没有加载器的直核入口。把三个“三”分开数，才不会把“实现各异”误当成“语义不同”。

| 路径 | 角色 | CPU 架构 | 引导面 | C 侧接收形状 |
|---|---|---|---|
| x86_64 UEFI | 生产链 | x86_64 | UEFI | `kmain` 的 `kinfo_t` |
| aarch64 UEFI | 生产链 | aarch64 | UEFI | `kmain` 的 `kinfo_t` |
| riscv64 U-Boot shim | 生产链 | riscv64 | U-Boot | `kmain` 的 `kinfo_t` |
| riscv64 `bootface` | 辅助面 | riscv64 | 直核 | `kmain` 的 `kinfo_t` |
| aarch64 `bootface_a64` | 辅助面 | aarch64 | 直核 | `kmain` 的 `kinfo_t` |

**主计数是三条生产链**（两条 UEFI 链、riscv64 U-Boot shim）；两条直核入口是**辅助面**，用于 QEMU `-kernel` 覆盖测试，不与生产链等量齐观。UEFI/U-Boot/直核是引导面分组，x86_64/aarch64/riscv64 是 CPU 架构，两者都不是生产链计数。名字就地列出，本篇是这五个名字的命名源；设计章 §3 的接线状态表与发送侧（当前 §3.1.1/§3.6）是同路径的接线/发送侧出处，不重新定义。这些是项目设计事实，不是 minix3 C source 的事实；C 侧只证明 `kmain` 的接收形状。表最后一列的 `kinfo_t` 含 `boot_procs`，其元素类型是 `boot_image`；“shim”是 U-Boot 面的引导适配层，具体机制归 Ch3。

三条生产链的差异在发送侧：UEFI 面从固件配置表取件，U-Boot 面从设备树/引导参数取件；两条辅助面无加载器、由自举代码直接布置交接块；具体机制归 Ch3。

三架构对照要说的只有一句：**实现各异、语义同一**。UEFI 的配置表、U-Boot 的设备树、直核的自举参数，形状和取法都不同；它们最终都必须回答 §1.2 的四条不变量，并把同一份 `kinfo_t`/`boot_image` 形状交给 `kmain`。把固件差异写成内核语义差异，是这一节最常见的越界。

### 1.4 章末掌握物

读到这里，应该能独立填完下面这张自检表，不需要翻回前文。五条路径共用 §1.3 的同一接收形状，因此 I1–I4 对每条路径同一适用。

| 组 | 项 | 自检问题 | 答案要点 |
|---|---|---|---|
| 接收对象 | `kinfo_t` | 谁产生、谁消费、在哪个窗口内可用？ | `pre_init` 在内核 `.unpaged_bss` 构建暂存，`kmain` 复制到 `.usermapped`；只在启动早期可用 |
| 接收对象 | `kmessages`/`kmess` | 谁产生、谁消费、在哪个窗口内可用？ | `pre_init` 暂存产生，`kmain` 第二次复制到 `.usermapped`；漏复制则诊断输出失去来源 |
| 接收对象 | `image[]` | 谁产生、谁消费、在哪个窗口内可用？ | kernel 自带，`kmain` 用它覆盖 `boot_procs`；不是 loader 载荷 |
| 不变量 | I1 | 复制先于使用的判据是什么？ | `kmain` 入口先复制 `local_cbi`，再使用 |
| 不变量 | I2 | 形状一致的判据是什么？ | `sizeof(kinfo.boot_procs) == sizeof(image)` 后用 `image[]` 覆盖 |
| 不变量 | I3 | 下游顺序的判据是什么？ | `cstart` 在复制之后、下游初始化之前 |
| 不变量 | I4 | 缺省有来源的判据是什么？ | `board` 键由生产侧 `pre_init` 在交接前写入 |
| 生产链 | x86_64 UEFI | CPU 架构、引导面、接收形状？ | x86_64 / UEFI / `kmain` 的 `kinfo_t` |
| 生产链 | aarch64 UEFI | CPU 架构、引导面、接收形状？ | aarch64 / UEFI / `kmain` 的 `kinfo_t` |
| 生产链 | riscv64 U-Boot shim | CPU 架构、引导面、接收形状？ | riscv64 / U-Boot / `kmain` 的 `kinfo_t` |
| 辅助面 | riscv64 `bootface` | CPU 架构、引导面、接收形状？ | riscv64 / 直核 / `kmain` 的 `kinfo_t` |
| 辅助面 | aarch64 `bootface_a64` | CPU 架构、引导面、接收形状？ | aarch64 / 直核 / `kmain` 的 `kinfo_t` |
| 缺项 | 汇总 | 缺哪一项时交接不成立？ | 任一不变量被破坏；最易写反的是 I4（缺省由 `pre_init` 写） |

三问的回收点：§1.1 回收“带什么”，§1.2 的 I1 回收“何时带”、I2 回收“带成什么形状”。末行“缺项”是元信息，不回指小节。

如果某一行填不出来，回到对应小节；如果整张表都能填出来，Ch2 的代码只是把这十三行落到 `kmain` 的具体语句上。

#### 小结

接收对象有三个，四条不变量判断交接是否成立；发送侧是三条生产链加两条直核辅助面，辅助面不与生产链等量齐观。这三组结论是后续设计章不再重述的总纲；下一章把这四条判据落到 `kmain` 的接收代码。

## 2. C 源码分析

把 Ch1 的四条不变量落到代码，只需要看 `kmain` 的第一段。它没有先解析引导器格式，也没有先初始化设备；它先做两次 `memcpy`。为什么是复制，而不是把 `pre_init` 的暂存当最终全局？

### 2.0 接收点：kmain 的第一段

`kmain` 的签名是 `void kmain(kinfo_t *local_cbi)`。`local_cbi` 是 `pre_init` 返回的 `.unpaged_bss` 暂存 `kinfo`；它不是 `.usermapped` 最终全局，只在启动早期可用。因此 `kmain` 的第一段不是“解析”，而是“复制”；这一段兑现 I1。

```c
void kmain(kinfo_t *local_cbi)
{
  ...
  /* save a global copy of the boot parameters */
  memcpy(&kinfo, local_cbi, sizeof(kinfo));
  memcpy(&kmess, kinfo.kmess, sizeof(kmess));
```

第一次 `memcpy` 把整个 `kinfo_t` 复制到全局 `kinfo`；第二次把 `kinfo.kmess` 指向的消息缓冲复制到全局 `kmess`。两次复制的关系可以逐行拆开：

| 复制 | 源 | 目标 | 长度 |
|---|---|---|---|
| 第一次 | `local_cbi`（`pre_init` 暂存 `kinfo`） | `.usermapped` 全局 `kinfo` | `sizeof(kinfo)` |
| 第二次 | `kinfo.kmess` 指向的 `pre_init` 暂存 `kmessages` | `.usermapped` 全局 `kmess` | `sizeof(kmess)` |

第二次的源地址是从刚复制好的全局 `kinfo` 里读出来的：先有第一次复制，第二次才有正确的 `kinfo.kmess`。两次复制的目标都是 `.usermapped` 最终全局，源都是 `pre_init` 的 `.unpaged_bss` 暂存。复制完成后，后续代码只使用全局 `kinfo`/`kmess`，不再持有 `local_cbi`。

这里的失败形态不是“少复制一个字段”，而是**层次**：如果跳过第一次 `memcpy` 直接使用 `local_cbi`，全局 `kinfo` 不含 `pre_init` 暂存数据；如果把 `local_cbi` 当最终全局，读到的是 `.unpaged_bss` 暂存副本。第二次 `memcpy` 漏掉，全局 `kmess` 缺诊断缓冲。这些失败都不需要“硬件出错”，只要复制层次错一步就会发生。这里只判“缺哪条不变量、坏在哪类数据”；设计取舍对照在 Ch3。

### 2.1 形状、顺序与缺省来源

复制完 `kinfo`/`kmess` 之后，`kmain` 还要用内核自带的 `image[]` 覆盖全局 `kinfo.boot_procs`（复制来的零值）。这一步的判据是 I2：

```c
assert(sizeof(kinfo.boot_procs) == sizeof(image));
memcpy(kinfo.boot_procs, image, sizeof(kinfo.boot_procs));
```

`image[]` 在 [image](minix3/minix/kernel/table.c) 中定义、是内核自带的进程镜像表（不是 loader 载荷），`kinfo.boot_procs[]` 与它元素类型相同；`assert` 先确认两段尺寸一致，`memcpy` 再用 `image[]` 覆盖 `boot_procs`。尺寸不一致时，复制不是“少一点”，而是越界或截断；后续进程表会从错误的偏移读条目。

三步的顺序是「复制 → 断言 → 下游调用」：复制兑现 I1，断言兑现 I2，`cstart`/`BKL_LOCK` 的位置兑现 I3，`env_get` 链兑现 I4。

然后是 I3 的边界：`cstart()` 在复制之后、`BKL_LOCK()`/`proc_init()` 之前运行。`BKL_LOCK`/`proc_init` 仅作下游边界标记，内部归 03/进程管理篇，不在本篇展开。`cstart` 内部怎么初始化保护结构、怎么按 `env_get` 键填充 `kinfo`/`kuserinfo`，属于 [03 篇](03-kmain-cstart.md)；本篇只保留“它在复制之后”这一条。把 `cstart` 的内部顺序搬进本篇，会与 03 篇重复，也会让读者误以为交接的判据是“`cstart` 跑了哪些函数”。

I4 的落点也在这一段。`kmain` 里有一行：

```c
machine.board_id = get_board_id_by_name(env_get(BOARDVARNAME));
```

这条调用链由三段代码组成，逐段看：

```c
/* main.c:get_value 末尾 —— 键缺失时返回 NULL */
  return(NULL);
```

```c
/* board.h:get_board_id_by_name —— 第一个名字读取是无守卫的 strncmp */
	for (x = 0; x < sizeof(board_id2name) / sizeof(board_id2name[0]); x++) {
		if (strncmp(name, board_id2name[x].name, 40) == 0) {
```

```c
/* main.c:kmain —— 返回值直接进 get_board_id_by_name，kmain 不做 NULL 检查 */
   machine.board_id = get_board_id_by_name(env_get(BOARDVARNAME));
```

`env_get(BOARDVARNAME)` 从 `kinfo.param_buf` 取键，键缺失时 `get_value` 返回 NULL；`get_board_id_by_name` 在 `for` 循环里第一次读 `name` 就调用 `strncmp`，没有 NULL 守卫，因此 NULL 会直接穿过 `kmain` 进入 `strncmp`。这就是「缺省必须由生产侧在交接前补齐」的代码理由：接收侧没有兜底。`board` 键之所以存在，是生产侧的 `pre_init` 在交接前写入的；i386/ARM 的具体分支差异不在本篇展开；ARM 短名缺失或查表为 0 时已在进 `kmain` 前停机（仅为 I4 边界，不展开分支）。因此 I4 的判据是“缺省有来源”，不是“`kmain` 处理 NULL”。把这条写成“接收侧容忍缺省”，就把生产侧 `pre_init` 的责任错记到了 `kmain`。

失败形态对应四条：`sizeof` 不等导致 `boot_procs` 越界/截断；`cstart` 先于复制运行读到不含引导器数据的 `kinfo`；缺省没有生产侧来源，或未知非空 `board` 名被映射为 0 当板号；键缺失时 `env_get` 返回 NULL 并穿过 `kmain` 进入无守卫的 `strncmp`。

### 2.2 构造侧与接收侧共同字段

构造侧与接收侧要并着看：`pre_init` 在 `.unpaged_bss` 暂存 `kinfo_t` 时写入的字段，必须经 `kmain` 的 I1 复制进入 `.usermapped` 最终副本，才算进入内核可消费的交接形状。构造侧（[pre_init](minix3/minix/kernel/arch/i386/pre_init.c:pre_init) → [get_parameters](minix3/minix/kernel/arch/i386/pre_init.c:get_parameters)）解析 multiboot 参数与内存信息：`add_memmap`（[add_memmap](minix3/minix/kernel/arch/i386/pg_utils.c:add_memmap)）追加区间，`cut_memmap`（[cut_memmap](minix3/minix/kernel/arch/i386/pg_utils.c:cut_memmap)）裁掉保留区并更新 `memmap`/`mmap_size`；`get_parameters` 同时填 `bootstrap_start`/`bootstrap_len`，并由 `_kern_size` 与 `bootstrap_len` 计算 `kernel_allocated_bytes`；`param_buf` 由 `get_parameters` 经 `mb_set_param` 写入键值串。这些字段是发送侧交给接收侧的内存记账。

发送侧（三条生产链加两条直核辅助面）的差异只在取数与布置，C 侧的接收形状同一：`kmain` 的 `local_cbi`。字段若不按 §1.2 的 I1/I2/I4 投影到达，对应不变量会在字段上断开；I3 是调用顺序判据，不在字段表内。下表只列与 I1–I4 及本篇构造侧记账相关的字段，**不是 `kinfo_t` 全集**：

| 字段 | 构造/接收 | 对应判据 | 缺项后果 |
|---|---|---|---|
| `mbi` | 构造侧由 `get_parameters` 写入；接收侧随 `kinfo` 整体复制 | I1 | loader 引导信息头丢失，后续模块/内存信息无法追溯 |
| `memmap` / `mmap_size` | 构造侧由 `add_memmap`/`cut_memmap` 写入并维护；接收侧随 `kinfo` 整体复制 | I1 | 内存区间为空或错裁，后续分配器无可用页 |
| `module_list` | 构造侧写入；接收侧随 `kinfo` 整体复制，`kmain` 后段消费 | I1 | 模块区间错位，启动模块取错或取空 |
| `bootstrap_start` / `bootstrap_len` / `kernel_allocated_bytes` | 构造侧由 `get_parameters` 记账；随暂存 `kinfo` 整体复制进入最终副本 | 构造侧记账 + I1 | 引导占用记账缺失，08 篇回收/边界判断失去依据 |
| `kmessages`（别名 `kmess`）字段 | `pre_init` 暂存并设 `cbi->kmess`；接收侧随 `kinfo` 整体复制 | I1 | `kmess` 指针字段缺失，诊断缓冲定位失败 |
| `kmessages` 消息缓冲区 | `pre_init` 暂存；`kmain` 入口第二次 `memcpy` 到 `.usermapped` | §2.0 的第二次 `memcpy` / I1 | 缓冲区未复制，诊断输出失去来源 |
| `boot_procs` | 暂存 `kinfo` 中为零值占位（**不是 loader 载荷**）；`kmain` 断言同尺寸后用 kernel `image[]` 覆盖全局 `kinfo.boot_procs`，唯一来源是 `image[]` | I2 | `boot_procs` 越界或截断，进程表读到错误条目 |
| `param_buf` | `get_parameters` 经 `mb_set_param` 写入键值串；接收侧随 `kinfo` 整体复制 | I1 | 键值串为空，`env_get` 读不到键 |
| `BOARDVARNAME`（`param_buf` 中的键） | 生产侧 `pre_init` 写入；`kmain` 通过 `env_get` 读取并映射 | I4，符号链见 §2.1 | 缺省来源缺失或未知非空名映射为 0，板号判据失效 |

`mbi` 是 loader 引导信息头，`module_list` 是 loader 模块表；两者都随 `kinfo_t` 整体复制，因此由 I1 保护。`boot_procs` 的覆盖不走这条：它的值不是 loader 给的，是 `kmain` 用内核自带 `image[]` 覆盖出来的。`cstart` 内部的 `env_get` 键（如 `VERBOSEBOOTVARNAME`）属于 [03 篇](03-kmain-cstart.md)；I4 的 `BOARDVARNAME` 符号链已在 §2.1 讲完，本节不重复。未列字段的消费/展开分四路归属：`bootstrap_*` 的 `kmain` 尾段回收归 08 篇、`image[]` 的 17 项内容与 boot 循环的 12 个动作归 06 篇、链接布局/ELF 摆放/进入高半归 02 篇、`cstart` 内部与 env 键归 03 篇。缺项后果只到“缺哪条不变量、坏在哪类数据”，具体对照在 Ch3。

### 2.3 章末掌握物

Ch2 的代码接收检查清单只有五步，按顺序走：

| 步骤 | 检查点 | 对应不变量 | 出处节 |
|---|---|---|---|
| 1 | `kmain` 入口有 `memcpy(&kinfo, local_cbi, sizeof(kinfo))` | I1 | §2.0 |
| 2 | 紧接着有 `memcpy(&kmess, kinfo.kmess, sizeof(kmess))` | I1 | §2.0 |
| 3 | `assert(sizeof(kinfo.boot_procs) == sizeof(image))` 且随后用 `image[]` 覆盖 `boot_procs` | I2 | §2.1 |
| 4 | `cstart()` 在复制之后、`BKL_LOCK`/`proc_init` 之前 | I3 | §2.1 |
| 5 | `BOARDVARNAME` 的缺省来源是 `pre_init`，`kmain` 只做名字→板号映射 | I4 | §2.1 |

这张表与 §1.4 的概念自检表分工不同：§1.4 问“接收对象/不变量/路径怎么数”，§2.3 问“代码里这五步在不在”。两张表都填得出来，Ch1/Ch2 的契约才算闭合；填不出来时，回到 §2.0–§2.2 的对应段落。

#### 小结

`kmain` 的两次 `memcpy`、`sizeof` 断言和 `cstart` 边界，就是四条不变量的代码形态；发送侧的机制差异归 Ch3，Ch1/Ch2 只证明接收形状。

## 3. Rust 设计决策

前两章说明了“必须复制、必须带来源、必须收敛”，但没回答“用什么结构保证”。Rust 版从一个判断开始：如果交接数据散落在多个全局变量里，任何一条路径都可以绕过校验；如果把它们收进一个只能由构造函数产生的类型，绕过就变成不可能。设计要保住的不是某个字段，而是 I1–I4 这四条问法在类型层面的对应物。

### 3.1 协议换代：固件接口替换 Multiboot

本章只给设计契约与取舍；关键行与实现走读见第 4 章。

本章反复使用六个名字，先各给一句定义，后文不再重复解释：

- `BootReport<'_>`：发送侧统一的借用视图，含六个切片字段与三个镜像跨度字段；它不拥有载荷，`authority` 由调用点另行传入。
- `BootStorage`：发送侧自有的定长存储；`BootReport` 借用它，跨镜像时再把它序列化进 arena。
- wire：跨镜像交接的固定字节布局；v1 的 wire 是 `BootHandoffV1` 信封加六个分区。
- arena：三条 v1 路径交接用的八页物理区；wire 写在这里，接收侧从这里解码。
- `KernelInfo`：接收侧最终唯一的进程内结构；它的切片字段指向内核 `.bss` 里的落地区。
- `land_and_store`：接收侧把视图切片深拷进 `.bss` 的共用函数；`store_boot_report` 与 `store_kernel_info` 都经它。


> `[ARCH: ...]` 是本项目的架构演进标注，表示该处不是逐字重写，而是有意的架构变化；三档术语（Rewrite / Refactor / Architectural Evolution）见 `AGENTS.md`。

C 的实现前提写在 2.1 与 2.2 里（这里的 GRUB 泛指"第三方引导器"这个角色，本仓这条路径上具体是 §2.1 点名的 boot2）：引导器把内核与模块都读进内存，把它们的地址填进一份结构体，再用两个寄存器把结构体地址交给内核的第一段代码。内核自己不做任何 IO——它连"文件"这个概念都不需要。

重写的目标是 x86-64、aarch64、riscv64 三个架构，其中后两个没有 Multiboot 的等价物，而 UEFI 的启动模型只提供一个可以做 IO 的环境（Boot Services）与两个内存分配接口（页分配 `AllocatePages`、池分配 `AllocatePool`），并不替谁加载内核。于是第一步的分工被重新切开：

| 步骤 | C（Multiboot 协议 + MINIX boot2） | Rust（UEFI 路径） | Rust（U-Boot shim 路径；`FW_PAYLOAD`（OpenSBI 把下一级镜像打包进固件本体的模式）直核形态不在本表，见 §3.1.1 的例外条款） |
|---|---|---|---|
| 识别可执行文件 | ELF 头（本仓 boot2）／前 8KB 的识别头（GRUB 一类 Multiboot 引导器）（2.1） | UEFI 的 PE/COFF 头（boot-shim 自身；被装载的 `kernel.elf` 仍是 ELF） | ELF 头 + U-Boot `bootelf` 约定 |
| 读内核与模块到内存 | 引导器代劳：`multiboot` / `load_mods` | boot-shim 自己读：`SimpleFileSystem` 协议 + `loader::KERNEL_PATH` / `MODULE_NAMES` | U-Boot 代劳读文件（`fatload`），boot-shim 按 `BootFileTable` 查地址 |
| 内存布局 | 引导器填 `mbi.mmap_*`；内核遍历 | boot-shim 自己取固件内存图，分成可用表与保留表（交付形状见 §3.2，分流规则见 §4.2） | 读 DTB `/memory` 节点的 `reg`，同样分成两张表 |
| 传递参数 | 寄存器 + `multiboot_info_t` | arena 基址（三条 v1 路径的入口寄存器见 §4.1）——arena 的定义与分区布局见 §3.2；`BootHandoffV1` 已序列化进 v1 arena（`KernelInfo` 的字段按协议分区写入，发送侧不构造进程内 `KernelInfo`），根页表物理地址在信封的运行期字段里 | 同 UEFI 的协议与形状，入口寄存器见 §4.1 |
| 退出固件服务 | 无此步骤（引导器早已离开） | 必须调 `ExitBootServices`：boot-shim 跑在 Boot Services 的**环境之内**，得在某个时刻主动声明"我不再需要你"；声明之后整套服务失效，本篇用到三类——读文件（`SimpleFileSystem`）、分配内存（页分配 `allocate_pages` 与池分配 `allocate_pool`，后者支撑 `Vec`/`Box`）、固件控制台输出（`uefi::println!`） | 无此步骤（U-Boot 已把控制权交出去） |

生产入口的同一约束（文件访问必须在 `ExitBootServices` 之前完成）由 §4.2 的九个动作表承担：读文件在动作 2、ExitBootServices（EBS）在动作 6。


`exit_boot_services`（**测试内核路径的辅助实现，不是生产入口**）的文档把这件事说成契约。生产入口在 §4.2 的配对循环里直接用 raw `ExitBootServices`，把内存图分类进两张表，**不丢弃分类结果**；测试 helper 返回的 `_mmap` 是 best-effort，可以丢弃，因为测试内核要的清单已由 `build_memmap()` 返回。`LOADER_DATA` 是 UEFI 内存类型标签，指“引导程序向固件分配器租下的内存”；该 helper 只在 `qemu-test-kernels` 构建里存在，不与 `build_memmaps` 的 MapKey 配对，生产路径用 `ebs_pair` 保证分类与 EBS 共用同一个 key。

被审视的另一路径与结论（三否一采）：

| 方案 | 结论与理由（可复核） |
|---|---|
| 保留 Multiboot，做 64 位扩展（Multiboot2） | 否决：两个新架构没有等价协议；`head.S` 那套"引导器填结构体 + 寄存器传参"在 aarch64/riscv64 上要各写一份，等于三份引导协议 |
| 各架构独立引导（x86 用 Multiboot、ARM 用 PSCI（ARM 的电源/启动服务接口）、RISC-V 用 SBI） | 否决：分叉的是架构名，不是语义——§2.7 的四步里只有第 1 步（接收引导参数）随引导器变，重写把它收进 §3.5 的固件抽象，其余三步共享同一套语义，不随硬件重新分叉 |
| 内核自带 stub（UEFI 形态：把 boot-shim 链接进内核镜像，内核自己读文件再自举） | 否决，理由是**依赖方向**：boot-shim 与内核并成一个二进制，内核就得认识固件类型、把 `uefi` 拉进自己的依赖表，与 §3.5「内核不依赖引导层」的单向边界冲突——屏蔽固件差异正是 boot-shim 的职责。riscv64 没有 Rust 支持的 UEFI 目标，但只挡住 UEFI 这一种实现；换成 opensbi 形态则改判为采纳（下一行） |
| 内核自带 stub（opensbi 形态：固件直接跳下一级镜像，引导面长在内核镜像里） | **采纳**：它就是 §3.6 的直核自引导形态（riscv64 真板 `FW_PAYLOAD`、QEMU `-kernel`；aarch64 `-kernel` 测试通道）。它不违反依赖方向——`kernel-image` 反向依赖的是 boot-shim 的**库函数**（库 crate 与可执行体 crate 的区分见 §3.5；取件表——`BootFileTable` 这个文件索引结构；memmap 源），不是引导器产物（下文三词分工：**取件表** = `BootFileTable`，**取件库** = boot-shim 导出的装载辅助函数，**取件车道** = 一次取件的来源通道：UEFI `SimpleFileSystem` 或 U-Boot 表），`minix-kernel` 与 `kernel-image` 都不依赖 `uefi`（§3.5 问题二）。定位是辅助启动路径，不作三架构主线 |

#### 3.1.1 接线状态（唯一权威表）

> **现状标注（本篇接线状态的唯一权威表；其余各节再提到接线状态，都指向这里）**：上面第一张表描述架构终态；第二张表是另一路径的裁决记录（三否一采）。当前各固件路径的接线状态如下。
>
> | 路径 | 接线状态 | 覆盖与理由 |
> |---|---|---|
> | x86_64 / aarch64 UEFI 产线 | 已接线：「boot-shim 建根 + v1 arena + 跳独立 `kernel.elf` 高半入口」 | 切换依据见 §3.2 的收口记录与 02 篇的 4.5 节的实现现状 |
> | riscv64 U-Boot shim | 已接线：U-Boot 用 `bootelf` 装载 `riscv64-uboot-shim`，shim 建根后跳进 `kernel-uboot` 的高半入口 | 门脚本 `test-riscv64-uboot-shim.sh` 的六个串口路标（直到 `entering scheduler`）全部出现 |
> | riscv64 UEFI shim | **未接线**，原因是工具链事实而非工程欠账：Rust 编译器至今没有提供 riscv64 的 UEFI 目标（`*-unknown-uefi` 目标列表不含 riscv64） | 等编译器支持后再接 |
> | riscv64 直核自引导 | 辅助/嵌入式形态（非主线）；QEMU 的 `test-kernel-image-riscv64-bootface.sh` 走它 | 它是硬件规范支持的真实形态（理由见下段“例外条款的背景”），但该门只验证 DTB 表址与模块定位失败的错误路径（§5.4）；“启动成功”的主线证据是 riscv64 U-Boot shim 的六路标门（`run_all.sh` / CI 覆盖门），两者不能混读 |
> | aarch64 直核面 | 测试通道，无专用启动门脚本；由 `test-smp-aps-aarch64.sh` 用 `-kernel` 驱动 | 判据是 SMP 交付（`ap-arrived`/`ap-irq-ready`），不是启动路标门，见 §5.4。**形态由构建产物决定（设计裁决）**：该门用 `fw-aarch64-none` 编出的直核产物（入口只编 `bootface_a64` 自引导臂）；UEFI 盘面装的是 `fw-aarch64-uefi-recv` 产物（入口只编 v1 接收臂，`x0` 为零时诚实停机而非转自举） |
>
> 本表按路径列，不是路径计数：第一行覆盖两条 UEFI 路径，`riscv64 UEFI shim` 行是未接线路径。

> **两个 aarch64 产物（设计裁决）**：仓库现在产出两个 aarch64 `kernel-image` 变体——直核 `fw-aarch64-none`（`bootface_a64` 自引导，`-kernel` 门用）与盘面 `fw-aarch64-uefi-recv`（v1 接收臂，`xtask image --arch aarch64` 装盘用）。先前形态是「一个镜像靠 `x0 == 0` 在运行期判别」，设计裁决把它换成编译期分叉：`x0` 零值不是任何固件承诺（QEMU 观察到不设参数，属实测而非规范），一旦某个加载器在 `x0` 放非零/零值就会把形态判反，而症状是 `handoff v1 envelope invalid` panic——指向交接协议而非入口形态。

> **例外条款的背景**：RISC-V 的固件形态规范（OpenSBI 的 `FW_PAYLOAD` 模式）允许把下一级镜像打包进固件本体，boot 时固件直接跳进 S-mode 目标——真板上这类极简装机（省掉 U-Boot 与文件系统）不需要引导器存在，QEMU 的 `-kernel` 模拟的正是这个时序。所以"引导面长在内核镜像里"是硬件规范支持的真实形态。§3.1 分工表的 U-Boot shim 那一列描述的是 U-Boot shim 路径（`opensbi_helpers::prepare_boot`，由 `os/boot-shim/src/uboot_main.rs:fn uboot_main` 调用）；各路径的接线状态与"未接线的 riscv64 UEFI-shim 路径"指哪一条，见上面的现状标注表，这里不重复。
### 3.2 按值交接：`KernelInfo` wire 与字段台账（I1）

C 里 `kinfo` 是一个全局变量。`pre_init.c` 开头就定义 `kinfo_t kinfo;`，`get_parameters(ebx, &kinfo)` 往里填，`pg_utils.c` 里的记账函数通过 `cbi` 形参收到它的地址，`pre_init` 返回 `&kinfo`，`kmain` 再把这个指针传下去。整条链上传递的是**地址**，而地址之所以有效，是因为所有代码都在同一个地址空间里、链接成同一个镜像。

Rust 侧把这份共享状态改为一段**显式交接**，分两个维度说。

先把这条交接的主线用五行说清；每一行后面都有对应小节，第一次读可以只跟这五行：

1. 发送侧只构造 `BootReport<'_>`：它借用 `BootStorage` 或调用方给的切片，不拥有载荷。
2. 三条 v1 路径把 `BootReport` 序列化进 arena 的 `BootHandoffV1` 信封；两个直核路径跳过 wire，直接在同镜像内传递借用视图。
3. 接收侧把切片深拷进内核 `.bss` 的落地区：v1 路径走 `decode_envelope` 加 `store_kernel_info`，直核路径走 `store_boot_report`。
4. 深拷完成后构造唯一 `KernelInfo`；它的切片字段都是 `&'static [T]`，指向 `.bss` 落地区，不指向发送侧内存。
5. 两张内存表（`memmap`、`reserved_regions`）加 `SourceRecord` 记录来源；`authority` 说明这份内存图来自 DTB 还是 UEFI 快照。

下面的字段台账、wire 偏移表、GET_KINFO 收窄与字段退场史都是这条主线的审计材料，第二遍再查。

本节的交付形状与另外三节分工如下：C 侧"清单被截到 16 条"在 §2.5.3；扣减记录与 bump 整段保留在 §4.6；接收方的六个落地区加一个名字池在 §4.5；换手给 VM 的时序在 §4.6。本节只讲"交接的是什么形状"。

**维度一：通道形态**（交接怎么送到接收方）随交接形态变；三种交接形态（同镜像内调用 / 跨镜像跳转 / 直核自引导）的定义见 §3.6 的形态行，这里先用。x86_64 与 aarch64 的 UEFI 链都走跨镜像跳转：boot-shim 建好自举根、开分页，把一块八页 arena（定义与分区见本节后半）的物理地址递给独立 `kernel.elf` 的高半入口（入口寄存器见 §4.1）；接收方从 arena 解码六个分区、落进自己的 `.bss`，再走只增量的高半 resume。riscv64 的 U-Boot shim 走第三条跨镜像 v1 路径（同样只递 arena 基址，入口寄存器见 §4.1）；riscv64 的直核自引导没有独立 shim，引导面在同一镜像内直接调 `arch_boot`；这是硬件形态决定的辅助启动路径（§3.5 问题二），与两条 UEFI 产线不同源。

**维度二：载荷内容**（送出的是什么）三形态一致：必须按值深拷进接收方的私有存储，不能靠指针跨边界存活。理由：跨镜像档里两个分别编译的二进制各有自己的 `.bss`，指针在接收方指向完全无关的内存，连 `&'static KernelInfo` 也只保证生命周期、不保证页在对方页表里被映射；直核面虽然没有跨镜像指针，但同一套落地区把三形态收成一条路径（少一套特例），也让“先写进 store 再消费”成为统一次序（v1 路径是解码后写 store，两个直核路径是借用后写 store）。三形态一致的是“必须深拷进私有存储”这一条要求；按写进 store 的方式分两族：v1 三条路径的切片由固定分区与 `byte_len` 描述符重建，接收方按分区偏移与元素类型解码、不再解释裸 `(ptr, len)`；两个直核面的切片由发送侧 `BootReport<'_>` 借用给出，接收侧落 `.bss` 后再构造 `KernelInfo`，没有 wire 解码步骤（§4.4）。

> **收口记录**：x86_64 与 aarch64 的 UEFI 产线采用独立镜像交接（§3.6），本节与此一致——记录保留是为了给"为什么 §3.2 的通道描述里没有低地址内联窗口"一个可考的出处。riscv64 各路径的接线状态见 §3.1.1 的接线状态表，这里不重复；本段要留的独特信息只有一条：这次切换不改变 §3.2 讲的 KernelInfo 形状与快照口径。

#### 3.2.1 `KernelInfo` 结构与五条路径的发送视图

现役 `KernelInfo` 只有 10 个字段：`memmap`、`reserved_regions`、`boot_modules`、`platform_sources`、`param_buf`、`source_records`、`authority`、`kern_virt_base`、`kern_phys_base`、`kern_size`。第一次读需要记住的就是这十个名字；下面的关系表与 `16 → 13 → 14 → 10` 变迁账是审计材料，第二遍再读。

> [参考] 现役字段速查在 §3.2.1.2；下面这段 `16 → 13 → 14 → 10` 是设计变迁账，明细在 §3.2.2.1，只用于解释字段数。

##### 3.2.1.1 现役字段与变迁账

`kernel_info.rs` 的 [struct KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 共 10 个字段。字段计数的完整链条是 16 → 13（去掉 `free_upper_idx`、`bootstrap_start`、`bootstrap_len` 三个，见 §3.4.1 与 §3.4.3）→ 14（加入 `authority`）；wire v10（设计裁决）再删掉 `startup_objects`（当时既是 `KernelInfo` 字段、也是 wire 分区与 builder 参数）、`user_sp`、`kern_stack_top`、`syscall_entry` 四个，落到 10。读表前先分开两套数字：`删除` 行里的 22 是 C `kinfo_t` 的累计退场数，不是本结构的字段数；本结构的字段数就是上面的 16 → 13 → 14 → 10（现役 10），明细见 §3.2.2.1。按与 C 的关系分成下面几类：

读表前先立三个局部术语：`动作 1+2 组合`（读 ELF/预订 → 分配 root/bump → 拷贝段，完整定义见 §4.2.1）；`ReservedMapped` = 固件声明为保留、但运行期可经 Direct Map 访问的档；`Side` = 既不进 free list 也不进保留表的侧桶（完整判定见 §4.2.2）。

##### 3.2.1.2 字段关系表

| 关系 | 字段 | 说明 |
|---|---|---|
| 保留（同名或近义） | `memmap` | C 的 `multiboot_memory_map_t memmap[MAXMEMMAP]` 变成 `&'static [MemoryRegion]`，长度自带；镜像/模块是否在表内取决于路径（直核与 U-Boot 在表内，UEFI 路径预订为 `LOADER_DATA`，见下）。 |
| 改型（C 有、形状变） | `param_buf`：`char[MULTIBOOT_PARAM_BUF_SIZE]` → `&'static [u8]`，上限仍按 1024 校验<br>`module_list[]` → `boot_modules: &'static [BootModule]` | |
| 改名 | `vir_kern_start` → `kern_virt_base` | （`freepde_start` 曾改名 `free_upper_idx`，字段删除时整体退场，见 §3.4） |
| 升为字段 | `kern_phys_base`<br>`kern_size` | C 里这两个值不是 `kinfo_t` 的字段，而是链接脚本导出的符号 `_kern_phys_base`、`_kern_size`（`_kern_phys_base = 0x00400000`、`_kern_size` 由链接布局算出；完整摘录见 §3.4）。Rust 把它们放进交接结构，三条 v1 路径的来源改为 boot-shim 解析内核 ELF 的 PT_LOAD 段（§4.4 的字段表）；两个直核面用常量（例外见下段）。`kern_size` 用 `u64` 而不是 `usize`——wire 语义（wire = 跨镜像交接协议里按固定字节宽度写进 arena 的那份表示，与进程内结构相对）需要固定宽度，不随目标指针宽度变（32 位目标是 C 侧的，本仓重写目标全为 64 位，这里钉的是交接协议而非当前目标集） |
| 删除 | 22 个字段：<br>`mbi`、`mem_high_phys`、`mods_with_kernel`、`kern_mod`、`kmessages`<br>`do_serial_debug`、`serial_debug_baud`、`minix_panicing`、`user_end`、`boot_procs[]`<br>`nr_procs`、`nr_tasks`、`release[]`、`version[]`、`vm_allocated_bytes`<br>`kernel_allocated_bytes`、`kernel_allocated_bytes_dynamic`、`mmap_size`、`freepde_start`<br>`bootstrap_start`、`bootstrap_len`、`user_sp` | 逐个的去向见 §3.2 的字段去向表（`mmap_size` 由切片长度承载；`freepde_start`/`bootstrap_*` 的删除判据见 §3.4.1 与 §3.4.3） |
| 新增 | `reserved_regions`<br>`source_records`<br>`platform_sources`<br>`authority` | 各自来源见下；`source_records` 是 v1 source 记录，供启动期 `validate_requiring_sources`（strict 门）审计，`KernelInfo::validate`（非 strict）在 `source_records` 非空时也查“来源记录覆盖投影内存图”；v10 起 strict 门改为检查内核物理跨度落在某条 `memmap` 或 `reserved_regions` 区间内（原来靠 `startup_objects` 的一条记录）。`authority` 是这份内存图的输入权威，见下表后的绑定说明 |


`memmap` 的容量口径：Rust 落地区 128 槽（`MEMMAP_REGION_STORE_LEN`），VM 交接消费上限 64 条（`VM_BOOT_HANDOFF_MAX_REGIONS`），`VmBootHandoff.deducted` 另有 47 条；C 的 `MIN(MAXMEMMAP, NR_MEMS)=16` 条静默截断不再继承（`NR_MEMS=16` 见 [minix/const.h](minix3/minix/include/minix/const.h)，§2.5.3 已述）。完整数字与溢出行为见 §4.5 的“落地区与交接容量”表。
> **v10 删掉的四个成员（设计裁决）**：`user_sp`（每路径都填 `USER_STACK_TOP`，接收侧改为直接读该常量）、`kern_stack_top`（每路径都填 `kern_virt_base + kern_size`，改为 `KernelInfo::kern_stack_top()` 访问器在消费点派生）、`syscall_entry`（发送侧填 `kern_virt_base`、仓内零读者，真值来自 `syscall_entry_va()`），以及 `startup_objects` 分区（唯一读者是 strict 门的一条覆盖断言，现由内存图两表回答）。wire 信封 160 → 128 字节（四个成员在信封里各占 8 B：`startup_objects` 只占 `startup_byte_len` 一个槽，加上 `user_sp`/`kern_stack_top`/`syscall_entry` 三个 u64，共 32 B），报文末尾的 startup 分区（20 × 72 = 1440 B）退场，`WIRE_STARTUP_END`（30624）随之消失，八页 arena 的设计余量从 2144 B 变成 3584 B。`BOOT_HANDOFF_V1_VERSION` 9 → 10，收发两侧精确比较，v9 与 v10 互相拒收。

**权威与内存图绑定**。`authority` 记录这份内存图是从哪个输入对象投影出来的：`RamAuthority::DTB`（设备树）或 `RamAuthority::UEFI`（`GetMemoryMap` 快照）；`RamAuthority` 内部包一个 `InputObjectId`；`InputObjectId` 现在只有 `DtbBootInput` 与 `UefiMemoryMap` 两个变体（分别对应 `RamAuthority::DTB`/`UEFI`），`StartupObjects` 与 `startup_record()` 已随 v10 删除，wire 标签 2（输入对象）、6（kind）与 5（origin）只作保留位（这些编号是 wire 分区内的标签位，不是同名的枚举值）。

它由构造点写入：三条 v1 路径的 `ram_authority` 由接收侧 `decode_envelope` 从 [BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs) 信封复制（两条 UEFI 路径发送侧在 `Serializer::new` 里声明 `InputObjectId::UefiMemoryMap`、接收侧解码为 `RamAuthority::UEFI`；riscv64 U-Boot shim 发送侧声明 `InputObjectId::DtbBootInput`、接收侧解码为 `RamAuthority::DTB`，它从 DTB `/memory` 取表，没有 EBS 快照）；两个直核面没有 wire 解码步骤，在 `arch_boot` 调用点直接传 `RamAuthority::DTB`。

`KernelInfo::validate_requiring_sources()` 读结构体字段；`BootReport::validate_requiring_sources(authority)` 由调用者传入权威。如果权威仍是调用方的另一个实参，`KernelInfo` 与权威在类型上可以任意配对；混合记录表里"DTB 记录 + 声明 UEFI 权威"这类错配只会在下一次覆盖审计时才暴露。把权威放进结构体没有让错误的构造变得不可能（构造点仍可传错），但它把"图和它的声明"变成同一个值，解码路径不再有两个可以接反的参数。

##### 3.2.1.3 两张内存表

**先讲清内存图的两个列表字段（`memmap` 与 `reserved_regions`）装的是什么：内存图交付成两张表**。`KernelInfo` 携带内存信息只用两个列表，形状固定，来源不固定：

三个词先定义：`conventional` 是固件声明为可自由分配的普通 RAM；`WRITE_BACK` 是描述符的写回缓存属性，缺它表示这段没有普通可缓存语义；`MapKey` 是 `GetMemoryMap` 的快照标识，分类必须与 `ExitBootServices` 共用同一个 key。

| 列表 | 语义 | 内核侧怎么用 |
|---|---|---|
| `memmap` | 可用内存；物理内存管理器从这里分配帧，但列表**不保证已扣除全部占用区**。内核镜像在**两个直核自引导路径（riscv64 `bootface`、aarch64 `bootface_a64`）**与 U-Boot shim 路径的表内；两条 UEFI 路径在动作 2 的读/预订步（读完 ELF、预订 LMA 跨度，见 §4.2.1）用 `AllocateAddress` 把整段 `[kern_phys_base, +kern_size)` 预订成 `LOADER_DATA`，因此**不在 `memmap`（自由表）内**，而是分类落 `ReservedMapped` 时进入 `reserved_regions`；无 `WRITE_BACK` 时落 `Side`，不进这份表（§4.2.2）。模块同理：**DTB 来源路径**（两个直核面与 U-Boot shim）的 bump 页在表内，UEFI 路径是 `LOADER_DATA` 因而不在。分配前仍须扣掉占用区（§4.6 的扣除记录；`vm_handoff::classify`，UEFI 路径的内核行退化为空操作）。LMA（装载地址，load address）与 VMA（执行地址，virtual address）的完整推演见 §3.4，`LOADER_DATA` 的定义见 §3.1，`conventional` 与 `WRITE_BACK` 的完整判定见 §4.2.2 的令牌表 | 内核不保留可变 memmap 副本（早期引导段已移除）；`vm_handoff::classify` 在交接时对 memmap 做扣除，产出 free list 与 deduction record |
| `reserved_regions` | 固件声明为保留；运行期可经 Direct Map 访问，但不进入空闲分配。 | Direct Map 覆盖的候选之一（[dm_coverage.rs](os/kernel/src/dm_coverage.rs) 的 source 4） |

五条生产路径产出这两张表的方式不同（按来源分三组：UEFI 组两条、U-Boot 组一条、直核组两条；按写进 store 的方式分两族：v1 三路径解码后写 store、直核两路径借用后写 store；§3.6 把“产线”定义为链的别称，这里的“组”不是独立计数），形状相同：

- **两条 UEFI 链**：在 `ExitBootServices` 的配对循环里读 `GetMemoryMap`，按固件的类型标签分流（分流规则见 §4.2）。分类必须与退出共用同一个 MapKey，所以它只能发生在那一个循环里（`MapKey` 的配对理由与重试语义见 §4.2）。
- **riscv64 的 U-Boot shim**：读 DTB `/memory` 的 `reg`（`DtbMemoryMap`，[memmap_source.rs](os/libs/minix-boot/src/memmap_source.rs)），再用固件常驻区上界 `KERN_PHYS_BASE` 削出保留段（OpenSBI 占 `[0x8000_0000, 0x8020_0000)`）。
- **两个直核面**：同一份 DTB 解析实现；aarch64 传 `fw_end = 0`，因为该形态的 DRAM 里没有固件常驻区——`fw_end=0` 只关闭"固件前缀裁剪"，DTB `/reserved-memory` 声明的区间仍进保留表（该形态典型为空，但机制上不保证）。

收敛点是**数据形状加统一的发送视图**（五条路径都构造 `BootReport<'_>`；两个直核路径直接借用，三条 v1 路径把它序列化进 wire），不是行为多态；这里的“统一”是形状收敛，不保证发送侧视图完整——UEFI 路径的 `source_records` 切片为空，source 分区的权威在 wire（§3.7）。两个直核路径把两张表放进 `BootReport` 的同名字段，三条 v1 发送路径（两条 UEFI 链 + U-Boot shim）把同两张表写进各自的 `BootStorage`，报告视图是 `KernelInfo` 去掉 `authority` 的九字段视图（权威由路径在调用点提供）；接收侧统一经 `land_and_store` 落 `.bss` 后构造唯一 `KernelInfo`（其切片字段为 `&'static [T]`；v1 的 `store_kernel_info` 对同址切片跳过拷贝，直核的 `store_boot_report` 真正拷贝一次）。消费者只认区间、不认来源。这里没有一条"内存图来源"的 trait 承担统一，原因不是懒：UEFI 那条路径的分类时机被固件协议绑住——MapKey 与 `ExitBootServices` 一一配对，缓冲区不足与 MapKey 失效还要重试——一个只返回两张表的签名携带不了这些约束。

##### 3.2.1.4 内存图生产的四层责任

**内存图生产的四层责任**：上面三组内存图来源各自产出同一形状的两张表，但"从固件原始字节到两张表"的路径要跨四层，每层有独立的责任边界，不得混谈：

1. **UEFI 固件事务层**：`GetMemoryMap` + `MapKey` + `ExitBootServices` 是一个原子事务——分类必须与退出共用同一个 MapKey，否则固件拒绝退出。这一层决定了"分类只能在配对循环里做"（UEFI 路径），不能用一个独立函数事后补救。
2. **描述符解析层**：固件给的是原始字节，要变成带类型的描述符（类型、物理起点、页数、属性），需要统一的解析器负责字段边界、对齐与溢出校验。UEFI 路径用自建解析器；DTB 路径用设备树 `/memory` 节点解析。这一层的产出是"类型化的原始描述符"，还没做任何政策判断。
3. **OS 内存语义分类层**：政策侧把描述符按类型与属性分成 Available（可分配）、ReservedMapped（保留但可访问）、Excluded（不可触碰）、Special（延迟处理）四档；这是设计专项的分类（详见 [01-design-note-memmap-consolidation.md](01-design-note-memmap-consolidation.md) 的 v12 分类，文件位于 `rewrite-notes/01-stage-kernel/`）。**现行实现把 Special 展开成两档落点**：MMIO 类走 `DevicePath`，其余按属性与类型表走 `Side`（侧桶：既不进 free list 也不进保留表）。因此实现侧的完整落点是五类——可分配 / `ReservedMapped` / `Excluded` / `DevicePath` / `Side`，判定是五步（不是三条规则），逐步判据见 §4.2.2 的表。
4. **内核映射与分配层**：Direct Map 覆盖（`dm_coverage.rs`）与物理帧分配器（VM 的 PMM）是两个独立消费者，它们对"哪些内存可用"的合同与分类层的输出对接——可分配性与可访问性不能脱节（两合同分别见 §3.2 与 §4.6）。

这四层的边界不能混谈：把第 1 层的 MapKey 纪律带入第 3 层的政策讨论（"反正退出前不能改"），或者把第 4 层的 Direct Map（DM）覆盖要求塞进第 3 层的分类判据（"要映射所以得进保留表"），都会让错误的层次为另一个层次的约束背锅。

##### 3.2.1.5 布局数字与直核例外

**"升为字段"行的一个设计细节：为什么三个布局数字由 shim 从 ELF 算出，而不是由调用者传入**。设想把接口改为 `prepare_boot(storage, kern_virt_base, kern_phys_base, kern_size, bump_pages)`。这三个数字必须与内核镜像的链接布局一致，而它们现在的来源是 ELF 的 PT_LOAD 段（`loader.rs:compute_kernel_layout` 取所有 PT_LOAD 的 `min(paddr)`、`min(vaddr)`、`max(paddr+memsz)-min(paddr)`）。改为调用者传参后，写错的地方不会被 `check-layout.sh` 拦住：那个脚本校验的是**镜像自身**（首段 VMA/LMA、段间平移一致、跨距对齐），不校验调用者手里的常量。错值进入 `arch_boot_impl` 之后，"把内核映射到高地址"那一步会按错误的 `kern_virt_base` 建映射，症状是开启分页后取指失败——一个"参数错了"的问题表现为"页表建错了"。让 shim 自己解析镜像，"数字与镜像一致"就不再是调用者的责任，而是唯一数据来源（镜像本身）的自然结果。

`entry_point` 不进 `KernelInfo`/wire：boot-shim 从 ELF `e_entry` 取它并断言等于 `kern_virt_base`，跳转只用发送侧布局值；接收侧从 `kern_virt_base` 进入，不需要单独字段。

**两个直核面是例外**：`bootface`/`bootface_a64` 用自己文件里的 `KERN_VIRT_BASE`/`KERN_PHYS_BASE`/`KERN_SIZE` 常量，不从 ELF 头解析；它们与镜像布局的一致性：两个生产直核面与 x86_64 测试直核入口的跨距都由 `check-layout.sh` 的 L9 对账——x86_64/riscv64 读 `bootface.rs`，aarch64 读 `bootface_a64.rs`，链接期另有双保险：三份 `.ld` 都断言 `__image_end - 首段 VMA <= 0x400000` 且该差值是 2MiB 的整数倍（aarch64/riscv64 减 `KERNEL_VIRT_BASE`，x86_64 减 `KERNEL_HIGH_BASE + KERNEL_PHYS_BASE`）。源码注释记录过这类常量漂移导致高半只映射半个镜像、`kern_stack_top` 落进 `.bss` 的静默损坏。因此“三个数字来自镜像”只对三条 v1 发送路径成立，直核面是“常量 + 部分构建期对账”的另一条来源。

#### 3.2.2 旧字段去向、GET_KINFO 外部面、控制台与 param_buf

本节按四个读者任务分组：字段去向、GET_KINFO 外部面、控制台、`param_buf`；控制台与 GET_KINFO 是字段的消费者/替身，不是字段去向本身，可先跳过。

字段名以 §3.2 的“删除”行为准；本表只给逐个去向，不重复定义。22 个退场字段与 16→13→14→10 两套数字的关系见 §3.2，二者不是同一集合。

22 个字段的退场多数是换载体，少数是随读者消失而退役。多数：C 的 `kinfo` 是全局变量，编译期常量、内核自有状态、记账表都顺手堆在里面；Rust 的 `KernelInfo` 收窄为纯交接结构，只装引导侧必须告知、接收方无法自行导出的内容。于是职责归位成三类：**上浮为常量**——编译期已知的布局与规模事实（`nr_procs`/`nr_tasks`）与构建身份（`release[]`/`version[]`）；`user_end` 不属此类（Rust 未回传、无消费者，见下表）；**移交专门设施或记录结构**——内核自有的诊断与记账状态（`kmessages`、`do_serial_debug`/`serial_debug_baud`、`minix_panicing`、三个以 `_bytes` 结尾的记账字段）；**换表达不换信息**——内容改由 `KernelInfo` 现存字段承载或推导（`mbi` 的内容散布进各字段，`mods_with_kernel`/`kern_mod` 由 `kern_phys_base`/`kern_size` 直接表达，`boot_procs[]` 从 `boot_modules` 现算）。找不到新读者的不只 `mem_high_phys`（恒等映射只短暂存在、帧分配直接遍历 memmap，该标量随之退役）；`bootstrap_start/len` 与 `freepde_start` 也在该次删除中因无真实读者退场（§3.4.1/§3.4.3）。

##### 3.2.2.1 22 个字段的去向

被删的 22 个字段逐个的去向（"接管者"一栏给的是 `KernelInfo` 侧去向；`nr_procs`/`nr_tasks`/`release`/`version` 四个字段在 `KernelInfo` 侧上浮为常量/构建身份，但在 `GET_KINFO` 的 `KinfoStruct` 里仍是活字段，见本节 GET_KINFO 段）：

| C 字段 | 接管者 / 去哪了 | 依据 |
|---|---|---|
| `mbi` | 不进内核：UEFI/SBI 没有 Multiboot 结构体，交接信息由 [struct KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 另行承载 | - |
| `mem_high_phys` | 删除。C 里它是"最高物理地址"标量，有真实读者：恒等映射铺满整个 4 GiB 目录，靠它把 RAM 顶以上没有内存的段标成禁缓存；PCI 驱动另拿它找 RAM 之上的 MMIO 空洞。Rust 的 boot 恒等映射只覆盖最小窗口；启动后只在 `load_elf_into` 的 ELF 段页与 64 MiB VM heap 窗口做 4 KiB 粒度驱逐（撤销这些页的 4 KiB 映射）（不重建根——重建会清零活动根、下一个冷取指页错误（TLB 残留可能先跑几条），见 §3.6 反向推演；C 侧不重建活动根，它用 paged/unpaged 两份 `pagedir` 副本换根，见 02 篇 §2.2 的两份 `pg_utils.o` 与 §2.4 的 `pagedir`；逐页拆解本篇不展开，边界见 §1.4），其余 boot identity 窗口保留在 bootstrap 根上。帧分配器直接遍历 memmap 区域列表——`mem_high_phys` 这个标量在 Rust 里没有读者，维护它只是写后即弃的状态 | C 读者：[pg_identity()](minix3/minix/kernel/arch/i386/pg_utils.c)、[complete_bars()](minix3/minix/drivers/bus/pci/pci.c) |
| `mods_with_kernel` | 删除：C 里它只为一个用途——把内核临时登记成第 M+1 个模块（M = 模块数），让重叠检查与 memmap 扣除一并处理内核自身（[pre_init()](minix3/minix/kernel/arch/i386/pre_init.c) 的登记段）。Rust 里内核布局由 `kern_phys_base`/`kern_size` 单独表达，扣除与检查各自直接用区间，不需要这个计数 | - |
| `kern_mod` | 删除：C 里它是上面那个"临时第 M+1 个模块"的下标，随 `mods_with_kernel` 一起消失 | - |
| `kmessages` | 独立的内核消息/诊断设施 | [kmess.rs](os/kernel/src/kmess.rs)（`KernelConsole`） |
| `do_serial_debug` | 早期控制台初始化自己决定串口 | [early_console.rs](os/plat/src/early_console.rs) |
| `serial_debug_baud` | 同上（平台实现固定串口分频，不保留可调波特率状态） | 同上 |
| `minix_panicing` | 内核侧由 `PANIC_DIAG_ACTIVE` 维护互斥；boot-shim 的 `fn panic` 只是 panic 出口，不承载该状态 | `PANIC_DIAG_ACTIVE`（`os/kernel/src/lib.rs` 的 panic 诊断互斥静态量）、[os/kernel/src/lib.rs:fn register_panic_diagnostic](os/kernel/src/lib.rs) |
| `user_end` | C 侧是 `USR_DATATOP`（i386 上等于 `USR_STACKTOP`）；Rust 未回传该字段，也没有消费者 | [os/libs/minix-types/src/types/boot.rs:const USER_STACK_TOP](os/libs/minix-types/src/types/boot.rs) 是用户栈顶的唯一权威 |
| `user_sp` | v10（设计裁决）删除：每路径都填 `USER_STACK_TOP`，接收侧改为直接读该常量 | 同上一行 |
| `boot_procs[]` | 内核侧从 `boot_modules` 构造 boot image 表 | [os/kernel/src/vm_handoff.rs:fn build_vm_handoff](os/kernel/src/vm_handoff.rs) |
| `nr_procs` / `nr_tasks` | 常量与表长度 | [os/kernel/src/proc_table.rs:const NR_PROCS](os/kernel/src/proc_table.rs)、[os/kernel/src/proc_table.rs:const NR_TASKS](os/kernel/src/proc_table.rs)（12 是启动模块数 `NR_BOOT_MODULES`，不是 `nr_tasks` 的载体） |
| `release[]` / `version[]` | 内核构建身份，来源为 `minix-types` 里与 config.h 对位的固定字符串常量（`OS_RELEASE`/`OS_VERSION`） | [misc.rs](os/kernel/src/misc.rs) 的 GET_KINFO 段、[kerninfo.rs](os/libs/minix-types/src/types/kerninfo.rs) |
| `vm_allocated_bytes` | VM 交接记录的字段 | [os/kernel/src/vm_handoff.rs:fn build_vm_handoff](os/kernel/src/vm_handoff.rs) |
| `kernel_allocated_bytes` | 同上（记录里的 `kernel_allocated_static`） | 同上 |
| `kernel_allocated_bytes_dynamic` | 同上（记录里的 `kernel_allocated_dynamic`，值来自 bump 分配器用量） | [os/kernel/src/boot_alloc.rs:fn boot_alloc_used_bytes](os/kernel/src/boot_alloc.rs) |
| `mmap_size` | 未映射为 Rust 字段：C 的遍历边界（最高占用下标加一）与中间空洞是定长数组布局的产物；Rust 的 `memmap` 是紧凑条目列表，`.len()` 只是条目数，不需要单独的高水位标量 | [os/kernel/src/globals.rs:const MEMMAP_REGION_STORE_LEN](os/kernel/src/globals.rs) 的容量常量与 §2.4 的边界语义 |
| `freepde_start` | 曾改型 `Option` 跨 handoff 携带，字段删除时整体退场（删除论证与报告位填 0 的去向见 §3.4） | [misc.rs](os/kernel/src/misc.rs) 的 `getinfo_kinfo` |
| `bootstrap_start` / `bootstrap_len` | 曾以 `(PhysBytes(0), 0)` + 硬断言携带，字段删除——误设回收区间的接口面随字段一起消失（论证、过度回收风险表与 wire 版本变更见 §3.4） | §3.4 |

C 的两个专用键在 Rust 侧的处置：`cttyline`/`cttybaud` 不再有专用字段，`normalize_param_buf` 把它们当普通 `key=value` 保留（能进 `param_buf`），但早期串口的选择由 `early_console` 的平台/编译配置固定，运行期不可调。


##### 3.2.2.2 GET_KINFO 收窄与外部面

**外部可见面的一条架构演进** `[ARCH: GET_KINFO 载荷收窄为五个 used 字段 + 两个 C 布局占位；其余字段由 GET_IMAGE/GET_MONPARAMS/GET_KMESSAGES 等分开提供]`：C 的 `GET_KINFO` 把整个 `struct kinfo` 拷给调用者（[do_getinfo.c](minix3/minix/kernel/system/do_getinfo.c) 的 `length = sizeof(struct kinfo)`）；Rust 只拷 48 字节的 `KinfoStruct`（布局：`freepde_start`/`user_sp`/`vir_kern_start` 三个 `i64` = 24 B，`nr_procs`/`nr_tasks` 两个 `i32` = 8 B，`release`/`version` 两个 `[u8; 6]` = 12 B，再加 4 B 对齐 padding，合计 48 B）（[kinfo.rs](os/libs/minix-types/src/types/kinfo.rs)），只含七个字段（五个有读者 + 两个 C 布局位；外加 4 字节 `_padding` 把结构补齐到 48 字节）——其中**五个有 Rust userland 读者的语义字段**：`nr_procs`、`nr_tasks`、`release`、`version` 由 IS（信息服务）读；`user_sp` 由 RS（重生服务器）的 exec 路径经 `GET_KINFO` 读 `KinfoStruct.user_sp`（offset 8，`os/servers/rs/src/trap_api.rs:223-230`、`:430`）。

`KernelInfo.user_sp` 与 `KinfoStruct.user_sp` 同名不同物：前者是交接结构的字段，后者是 GET_KINFO 的布局位；v10 删除的是前者。另两个是保留的 C 布局位：`freepde_start` 恒填 0（Rust VM 不借槽，见 §3.4）、`vir_kern_start` 有取值来源但仓内零读者——只在 `os/kernel/src/misc.rs` 的 `KinfoStruct` 构造处出现，没有读取该字段的消费者（复核命令见本节末脚注）。

C 侧至少四个活读取点：`dmp_kernel.c` 读四个字段，`procfs/root.c` 读 `nr_procs`/`nr_tasks`，`pci.c` 的 `complete_bars()` 读 `mem_high_phys`，VM 的 `main.c`/`pagetable.c`/`utility.c`/`region.c` 合计读 ≥11 个字段（`memmap`/`mmap_size`、`module_list`/`mods_with_kernel`/`kern_mod`、`boot_procs`、`user_sp`、`vir_kern_start`、`freepde_start`、三个 `_bytes` 等）。Rust 收窄的是**这条系统调用的载荷**，不是"C 只有这些读者"：Rust 收窄后，这些内容改由 `GET_IMAGE`/`GET_MONPARAMS` 与新增的 `GET_KMESSAGES`/`VmBootHandoff` 承载（新增通道标 `[ARCH]`），`mem_high_phys` 在 Rust 侧已不存在。

受影响的 C 字段——`memmap[]`/`mmap_size`、`module_list[]`/`boot_procs[]`、`param_buf`、`kmessages` 指针、`bootstrap_start/len` 等——不再经这条系统调用出现：模块表走 `GET_IMAGE`、`param_buf` 走 `GET_MONPARAMS`、`kmessages` 走 `GET_KMESSAGES`；内存账不走 GETINFO——它在 VM 启动前由内核写进固定地址的 boot handoff 页（`VmBootHandoff.free_regions` 加扣除记录），VM 在 `os/servers/vm/src/boot.rs` 读它。行为基线定为 Rust userland 的 `KinfoStruct`；按 C 全布局读被删字段的程序在本仓没有消费者。

##### 3.2.2.3 两种控制台与五处字段补充

表中两个"控制台"落点名字相近、层次不同：`EarlyConsole`（[early_console.rs](os/plat/src/early_console.rs)）是硬件输出通道——`minix-plat` 里的跨架构 trait，每架构至少实现 `write_byte`（`init` 可选；x86-64 用它初始化 COM1），启动与诊断输出经它直写串口；`KernelConsole`（[kmess.rs](os/kernel/src/kmess.rs)）是内核诊断收口——对应 C 的 `kputc`，把流经的每个字节先记进 10000 字节环形缓冲（C `struct kmessages` 的重写）再转发给当前架构的 `EarlyConsole` 实现，环内容经 `GET_KMESSAGES` 快照供用户态读取。分工一句话：前者管"字节怎么落到硬件"，后者在其上叠加"内核诊断的记录"。

几处需要展开的字段，各自的来源与理由：

- `reserved_regions`：被分类器标成 `ReservedMapped` 的内存区间（`LOADER_CODE`/`LOADER_DATA`/`BOOT_SERVICES_CODE`/`BOOT_SERVICES_DATA`/`ACPI_RECLAIM`）；`Excluded`/`DevicePath`/`Side` 不进这份表。它曾装两种语义：其一（x86 内联窗口）是内核链进 boot-shim PE、在低物理地址执行时，VM 建进程页表必须逐段恒等复现的代码/GDT/IDT/TSS 窗口；其二（UEFI 链通用）是内核运行期经 Direct Map 访问的固件分配（loader 数据、内核栈一类不在 conventional 列表里的页），建立 DM 覆盖时必须列入候选（依据见 [dm_coverage.rs](os/kernel/src/dm_coverage.rs) 的 source 4）。x86_64 切独立镜像后第一种用途退场：`vm_handoff` 不再携带 identity 字段（`handoff v9` 删除恒空的 `kern_ident`）；第二种用途保留，作为 Direct Map 覆盖的 source 4。各条路径怎么产出这份列表见 §3.2 的“五条生产路径产出这两张表”三条 bullet。
- `kern_stack_top`、`syscall_entry`：C 里这两个值通过链接期符号与 `prot_init()` 内部计算得到。v10（设计裁决）把它们（连同 `user_sp`）从交接面撤掉：三者都是两端可算的同一常量关系，跨镜像传输只是把恒等式抄一遍；现在消费点分别用 `KernelInfo::kern_stack_top()`（`kern_virt_base + kern_size`）、`minix_types::USER_STACK_TOP`（每架构编译期常量）与 `syscall_entry_va()`。
- `platform_sources`：固件描述符来源列表（DTB / RSDP），按 boot-shim 的偏好排序，内核取第一个解析成功的源。每个 `PlatformDescSource` 是 16 B 句柄 `{ kind: PlatformDescKind, len: Option<NonZeroU32>, phys_addr: PhysBytes }`；`len = None` 表示生产者未记录 blob 长度（旧生产者、测试或读头失败）。wire 侧仍写 `u32`：`None` 编码为 0，解码时 0 还原为 `None`。`RSDP` 是 ACPI 根描述符指针，指向 RSDT/XSDT；`DTB` 是设备树 blob。解析归 `04-platform-discovery.md`，本篇只讲它怎么被放进结构体。
- `param_buf`：对应 C 的 `char param_buf[MULTIBOOT_PARAM_BUF_SIZE]`（1024，`MULTIBOOT_PARAM_BUF_SIZE` 定义在 [include/multiboot.h](minix3/sys/arch/i386/include/multiboot.h)）。它是 2.3 那张参数表在 Rust 侧的落点，发送侧由 `minix_boot::normalize_param_buf` 统一规范化：输入按 NUL 或 ASCII 空白分词（UEFI 记录以 NUL 分隔，DTB `bootargs` 以空格分隔），逐条要求可打印 ASCII 的 `key=value`；非 ASCII、无等号、空键与内部键（`ARCH`/`BOARD`）逐条拒绝；`ARCH` 由编译目标生成，`BOARD` 只有真实来源才生成（当前生产调用没有可靠来源，显式传 `None` 省略，不伪造——测试 `generates_arch_and_board_first` 传显式板名验证的正是"有来源才生成"这一支）。

##### 3.2.2.4 param_buf 的十条可观察分歧

与 C 的可观察分歧共十条，按三档术语纪律统一标注 `[ARCH: 参数表语义规约化；十条可观察分歧见下]`：

- 其一，重复键——C 的"已存在先删"只对首条记录生效（§2.3 的源码推演），但结果分两支：若重复键的首个副本是第一条记录，旧条被删、新值追加，**后写胜出、只剩一条**；若首个副本不是第一条，旧条留在原位、新值追加到缓冲末尾，账上两条而读取返回第一条。Rust 统一为首条生效、后者逐条拒绝，因此在"重复键是第一条"这一支上与 C 相反（C 后写胜出），属于新增的可观察分歧，不是"C 缺陷语义的载体重构"。同名键的整条删除只对首条记录成立；非首条记录还可能被中段匹配误删（§2.3 的 `xboard=` 中段命中与空键段 `B=2` 从 `=` 处截断两例），这条不改变上面两支的结论，但"非首条"不等于"完全不受影响"。
- 其二，命令行里的 `ARCH=`/`BOARD=` 词——C 不拒；若外部写的是小写 `arch=`/`board=`，首条时会被内核随后写入的同名键覆写，大写拼写则与 C 的生成键不同名、不会被覆写。Rust 一律拒绝外部输入覆盖内部键，检查大小写不敏感（小写 `arch=`/`board=` 同样被拒，`rejects_internal_key_override` 覆盖）。
- 其三，`BOARD`——C 无条件写一条记录，但读取返回首条匹配、可被外部同名键遮蔽，因此不保证生效（§2.3）；Rust 按来源生成、无来源则省略（上文）。
- 其四，容量耗尽——Rust 一条放不下就丢弃它及其后全部记录，C 只丢当前条，后面的词逐条再试——短的仍能收下，长的仍会被丢（`drops_tail_records_whole_at_capacity` 锁住前者）。
- 其五，内部键拼写——Rust 生成大写 `ARCH=`/`BOARD=`，C 写小写 `arch=`/`board=`。
- 其六，分隔符集合——Rust 按 NUL 与 ASCII 空白（含 tab/CR/LF）分词，C 只按空格，同一 `bootargs` 可得到不同条数（`splits_nul_and_whitespace_records` 锁住前者）。
- 其七，字符集——Rust 拒绝非 ASCII/不可打印记录，C 原样存（`rejects_malformed_and_non_ascii`）。
- 其八，空键——Rust 拒绝 `=value`，C 存成一条 `=value`。C 的删除循环在 `namelen = 0` 时 `strncmp(p, "", 0)` 恒真，`p[0] == '='` 可能命中的是**下一条**记录的等号，于是同名键删除会截断后续记录的值（字节推演见 §2.3 的删除扫描段）；这个副作用只在空键输入下出现，Rust 直接拒绝该输入，因此没有对应路径。
- 其九，`ARCH` 取值——C（i386 路径）写 `arch=i386`，ARM 侧写 `arch=earm` 一类（§2.8）；Rust 写 `ARCH=x86_64`（编译目标）。
- 其十，记录顺序——C 先放命令行记录、后写内核生成键；Rust 生成键在前、外部记录按输入序在后。

这十处都落在 `GET_MONPARAMS` 的 wire 上可观察；仓内消费者核查：Rust 侧 `os/kernel` 与 `minix-boot` 没有把 `BOARD`/`board` 当板卡身份读取的消费者——命中只在 `boot_params.rs` 的 `fn normalize_param_buf` 两处（生成内部 `BOARD=` 与拒绝外部同名键）以及测试字面量；C 内核的 `get_value` 读 `board=` 属 C 侧消费者，不在本审计范围。参数源分两类，按 §3.6 的三类链落到各路径：两条 UEFI 链读当前镜像的 `EFI_LOADED_IMAGE_PROTOCOL.LoadOptions`；U-Boot shim 与两个直核面（按 §3.6 归 U-Boot 一族与直核面两类）读 DTB `/chosen/bootargs`。消费者 `GET_MONPARAMS` 仍按 C 的 1024 字节定长零填充；没有外部输入时缓冲里只有生成的那条 `ARCH=...`——与 C 的 `mb_set_param` 必写行为仅就 ARCH 一项同形。

#### 3.2.3 进程内结构不做 ABI 与 arena wire 协议

> [参考] 版本变迁：现役信封版本是 10；下面 `7→8`、`8→9`、`9→10` 只用于解释 wire 形状为什么变化，不影响现役 10 字段/六分区的读法。

`KernelInfo`、`MemoryRegion`、`BootModule` 都不使用 `#[repr(C)]`：字段顺序与切片内部 `(ptr, len)` 的顺序都不是契约。`PlatformDescSource` 是例外：它用 `#[repr(C)]` 只为钉住 16 B 句柄形状，字段顺序仍不是跨镜像 ABI（wire 用 `WirePlatformDescSource`）。它们只作为接收侧进程内结构使用（内核 `.bss` 副本、QEMU 测试内核；五条路径的发送侧只构造 `BootReport<'_>` 借用视图），不承担跨镜像布局契约。

跨镜像三路径（两条 UEFI 产线 + riscv64 U-Boot shim）改用独立协议 `BootHandoffV1`：标量全部写成固定宽度，载荷放进一个八页 arena（arena：boot-shim 预留的一块定长物理内存，里面摆着 v1 交接协议的信封与各载荷分区，分区布局见本节末）的固定分区，描述符只记 `byte_len`——地址由 arena 基址加协议偏移推导，`(ptr, len)` 不再上线。

协议有两层版本号，必须分开：**协议身份**恒为 v1（`BOOT_HANDOFF_V1_MAGIC`/名字里的 v1，指"第一代交接协议"这个族）；**信封版本号**（`BOOT_HANDOFF_V1_VERSION`，当前 10）随信封或 arena 的 wire 布局变更递增、收发双方精确比对——本篇出现的"7→8"、"8→9"与"9→10"都是后者（"wire 版本"是同一计数器的另一个叫法；7→8 删 `bootstrap_start/len` 与 `free_upper_idx`，8→9 删 arena 的语义工作分区并把 source 分区前移，9→10 删三个标量与 startup 分区）。本篇不带限定词的 `v9`/`v10` 一律指 wire 信封版本；`VmBootHandoff` 的版本写 `handoff vN`。同样，`source` 有两个限定用法：`source_records`/source 分区指出内存图来源记录（provenance），`platform_sources`/平台源指 DTB/RSDP 描述符来源；单说 source 时按上下文取前者，不用裸 source 指平台源。

##### 3.2.3.1 wire 字节布局（v10）

信封 `BootHandoffV1` 固定 128 B，字段偏移由 `handoff_v1.rs` 的 `envelope_offsets` 用 `offset_of!` 派生；下表是当前 v10 的读数。所有整数小端；`u64` 8 字节对齐，`u32` 4 字节对齐；偏移都相对 arena 基址。

| 偏移 | 宽度 | 字段 |
|---|---|---|
| 0 | 4 | `magic` |
| 4 | 4 | `version` |
| 8 | 4 | `size` |
| 12 | 4 | `ram_authority`（0 = DTB，1 = UEFI） |
| 16 | 8 | `arena_len` |
| 24 | 8 | `kern_virt_base` |
| 32 | 8 | `kern_phys_base` |
| 40 | 8 | `kern_size` |
| 48 | 8 | `root_page`（运行期补） |
| 56 | 8 | `bump_base`（运行期补） |
| 64 | 8 | `bump_next`（运行期补） |
| 72 | 8 | `bump_end`（运行期补） |
| 80 | 8 | `memmap_byte_len` |
| 88 | 8 | `reserved_regions_byte_len` |
| 96 | 8 | `boot_modules_byte_len` |
| 104 | 8 | `platform_sources_byte_len` |
| 112 | 8 | `param_buf_byte_len` |
| 120 | 8 | `sources_byte_len` |

信封占 128 B，`ENVELOPE_CAP` 为 256 B；之后是固定分区（偏移/容量/元素）：

| 分区 | 偏移 | 容量 | 元素宽度 |
|---|---|---|---|
| `memmap` | 256 | 128 项 | 16 B |
| `reserved_regions` | 2304 | 256 项 | 16 B |
| `boot_modules` | 6400 | 12 项 | 32 B（16 B 名字槽 + start + len） |
| `platform_sources` | 6784 | 4 项 | 16 B |
| `param_buf` | 6848 | 1024 B | 字节 |
| `sources` | 7872 | 296 项 | 72 B |

`WIRE_END = 7872`，`WIRE_SOURCES_END = 29184`；arena 总容量 `ARENA_CAP = 32768`，尾部设计余量 3584 B。描述符只记 `byte_len`，地址由“arena 基址 + 上表偏移”推导，wire 上没有任何指针。任何字段或分区变化都必须升 `BOOT_HANDOFF_V1_VERSION` 并同步收发两侧；当前信封版本是 10。

arena 的分区是固定偏移：信封住首部，其后依次是内存图、保留区、模块、平台源、参数字节的 wire 形式；v9 之后 arena 里**没有**第二份语义表——发送侧的分类结果同时写进它自己的 `BootStorage`（调用方持有的定长数组）和 wire；UEFI 路径的 source 分区例外，只写 wire，`BootStorage` 的 source 切片为空；U-Boot shim 的 DTB source 记录仍经 `fill_source_records` 写 `BootStorage` 的 40 槽，再序列化进 wire（见 §3.7/§4.5）。接收方再按 `byte_len` 把 wire 复制进自己的 `.bss` 落地区。这样 arena 只有一份权威表示，发送侧构造进程内视图时借用 `BootReport<'a>`（`BootStorage` 的视图），不再用 `'static` 切片指向 arena。平台源 **wire 记录** 是 16 B 的 `kind u32 | len u32 | addr u64`：`len` 复用旧 `reserved` 槽位，旧生产者写 0 表示未知、新读者回退单片；因此该记录仍是 16 B，v10 的版本号变化只来自 §3.2 列出的四个成员。接收方先校验 `magic`、`version`、`size` 与 `arena_len`，再按各 `byte_len` 把六个分区复制进自己的 `.bss` 落地区；越界、不能整除或容量不足都在构造任何引用之前失败。运行期字段（根页表物理地址与 bump 三件套）在 shim 建好根之后原地补进信封，因此三路径都只需传 arena 基址一个数（入口寄存器见 §4.1）。

#### 3.2.4 深拷不变量与真机探针

**不做深拷、把 `KernelInfo` 的切片按原指针存进内核的全局槽会怎样**。两条 UEFI 产线的六个 wire 分区都写在 arena 的固定偏移上；发送侧的语义表在 `BootStorage`，底层字节来自 Boot Services 池或 arena。无论哪一条，接收方都必须在首次进程根切换之前把值搬进自己的 `.bss`——arena 只在恒等窗口存活，池页在历史真机上还出现过零化。

真机记录给了这一现象的两组读数（`[观测]`），零化时点不同：`res=127 zeroed=127`（`res` 是到达分类点的 `reserved_regions` 条目数，`zeroed` 是其中因长度读回零而被拒的条数——127 对 127，也就是全部读成了零），以及"15 条 conventional 条目在建立 Direct Map 覆盖时还完好、到 VM 交接分类点长度全读成 0"。后者的后果不是某个字段错，而是 VM 的自由内存清单塌成零条——VM 在启动参数校验处 panic，而"内存图丢了"这件事在 panic 输出里看不到。两组读数指向同一个设计结论：值必须在入口尽早深拷（`[预防性不变量]`）。

机制上有两条候选。**候选①（页表不重放）**——源码注释给过的一条是“内核自己的页表不重放这些堆页的 1:1 映射”（[os/kernel/src/globals.rs:static RESERVED_REGION_STORE](os/kernel/src/globals.rs) 的容量注释）。**候选②（复用清零）**——“建立 Direct Map 覆盖时还完好”这组读数更像的“被当空闲复用后清零”。两条候选各带可检验的推论——"页表不重放"说与切表时点相关、"复用清零"说与快照/复用的时序相关——`test-kernel-map` 的 N-5 探针是 print-only，不参与 PASS 判据；候选①只按源码注释与人工观察保留、候选②只按读数形态保留，两者都未排除（`[观测]`；结论见 §5.3）。这条不变量与 §2.5.3 的“跳板生命周期”同级，都按 `[观测]`/`[预防性不变量]` 读。



### 3.3 两张内存表与来源记录（I2）

两张表不是同一种数据：`memmap` 是“可分配”的候选，`reserved_regions` 是“保留、不可分配（但可经 Direct Map 访问）”的候选；同一个物理字节可以在不同阶段从一张表转到另一张表，但不能同时被两张表当成自己的。

`SourceRecord` 给每个投影字节记来源，共 11 个字段，按四组读：

| 组 | 字段 | 作用 |
|---|---|---|
| 身份组 | `id` / `local_source` / `snapshot_id` | 记录在输入对象内的编号、输入对象内下标、`GetMemoryMap` 快照号 |
| 范围组 | `range` / `address_domain` / `virtual_start` | 区间、地址域、固件的 `VirtualStart` |
| 分类组 | `kind` / `origin` / `input_object` | `kind` 是 `Memory`（DTB `/memory` 段）、`FirmwarePrefix`、`MrbEntry`、`ReservedOrdinary`/`ReservedReusable`/`ReservedNoMap`、`UefiExcluded` 等角色分类；`origin` 是节点/条目/描述符下标；`input_object` 是输入对象 |
| 固件原值组 | `attribute` / `raw_type` | 描述符 `Attribute`；固件自己的类型值，与 `kind` 的角色分类不是一回事 |

`RamAuthority` 把“这份内存图由哪个输入对象声明”从 `InputObjectId` 里分出来：只有 DTB 与 UEFI 快照两种取值，`StartupObjects` 已随 v10 删除。构造 `KernelInfo` 时 `authority` 与 `source_records` 一起传入；`validate_requiring_sources` 要求 authority 对应的记录覆盖投影。

覆盖审计是 I2 的判据：free 表的每个字节必须能被 `kind = Memory` 的记录解释；reserved 表的每个字节必须能被 reservation 类记录解释。在生产路径的 strict 门里，说不出来源的字节不是“忽略”，是 fail-closed；非 strict 的 `KernelInfo::validate` 只在 `source_records` 非空时复核（§3.2.1）。库函数 `minix_boot::memmap_source::audit_source_coverage`/`audit_source_coverage_for` 是这层检查的两个入口；`KernelInfo::validate_requiring_sources` 在 strict 分支里调用带 authority 过滤的后者，再叠加模块名/位置与内核跨度覆盖。C 侧没有这个结构：C 的 `memmap` 条目只有基址、长度与一个固定为 `AVAILABLE` 的类型标签（`multiboot_memory_map_t.mm_type`），没有“谁声明了这段”的来源记录，来源隐含在“引导器给的”这个前提里；Rust 把它显式化：跨镜像路径的接收侧无法再问引导器，直核路径虽然同镜像，也保留同一份记录以复用同一覆盖审计。

### 3.4 bootstrap 区间、分配器换手与页目录槽位

这一节回答三个彼此相邻但不同的问题：C 的 `bootstrap_start/len` 为什么在 Rust 侧被删、页表页分配器怎样从 shim 换手到接收镜像、`free_upper_idx` 的借槽机制为什么在 64 位退场。三者共同的主题是“进入高半前后，资源和槽位归谁”；阅读顺序先看删除判据，再看换手表，最后看槽位借用链。

#### 3.4.1 `bootstrap_start/len`：从可回收区间到字段删除

> [参考] 设计变迁：本节解释这两个字段为什么被删除；现役 `KernelInfo` 已没有它们（§3.2.1）。判据结论在段末。

C 的这两个字段装的是链接脚本导出的一小段内核镜像内区域的边界（2.3 已看到赋值）。这段区域的设计性质可以压成六条结论（行级细节见第四章与 02 篇）：

- `kernbase`/`kernsize` 来自链接脚本的三个基址赋值；其中两条基址也是 02 篇讲 `AT()` 时用的。
- `_kern_size` 不是字面量而是布局算出的符号：`.bss` 收尾处 `__k_unpaged__kern_size = . - _kern_vir_base`（整幅镜像的虚拟跨度），随后 `_kern_size = __k_unpaged__kern_size` 把它导出成 §2.5 引用的那个名字——它的值随每次构建的段布局而定，没有固定数字。
- 链接脚本让第一段的位置计数器落在物理基址上；`unpaged` 三个段（来自文件名匹配 `unpaged_*.o` 的目标文件）放在这里，它们的**执行地址等于装载地址**（没有 `AT()` 偏移）。
- `__k_unpaged__kern_unpaged_start/end` 把这段夹出边界，交给 `get_parameters` 填进 `bootstrap_start/len`。用一对起止符号而不是单一起点，是因为下游要的是半开区间 `[start, end)` 的长度——回收接口 `add_memmap` 收 `(addr, len)`，只有起点算不出长度。C 代码里的引用名没有双前缀（`_kern_unpaged_start`，§2.3 的 `get_parameters` 引文可核对）；构建期 `objcopy --prefix-symbols=__k_unpaged_` 把它改写成 `__k_unpaged__kern_unpaged_start`，与链接脚本定义相遇——`k_initial_stktop` 的构建期前缀规则是同一机制的另一例，其落点见 02 篇 §2.5。
- 链接脚本在 unpaged 段之后加上 `_kern_offset`，其后的所有段才带偏移（`AT(ADDR(...) - _kern_offset)` 表示"执行地址在高处、装载地址在低处"）。两个地址必须分开的理由：引导器只按装载地址把字节写进物理内存，而分页开启后 CPU 按执行地址取指；`AT()` 就是链接期把同一个段的两个地址钉在一起的方式。
- 于是这段 `unpaged` 区域是"分页开启前执行、分页开启后不再需要"的代码与数据（它的执行地址等于物理地址，靠恒等映射就能访问）：`kinfo` 已在 `kmain` 开头拷进 `.usermapped` 副本，活跃的 `pagedir[]`/静态页表池在高半 paged `pg_utils.o` 副本里，段内留下的是 unpaged 副本。C 在 `kmain` 后段（`system_init` 之后、`bsp_finish_booting` 之前——精确锚点见 §2.6.1 的"还引导段"行）把它 `add_memmap` 归还给通用分配器，且归还发生在 `kernel_may_alloc` 写 0 之前，不撞 §2.4 那组断言。

Rust 侧没有这样一段，这里要分清两件事：**链接布局**上生产内核镜像（两条 UEFI 产线 + U-Boot 接收镜像 + riscv64 直核生产镜像 + aarch64 直核镜像 `fw-aarch64-none`）的所有段都在高半虚拟地址（C 的 `unpaged` 段是唯一"执行地址 = 物理地址"的例外；QEMU 直核测试内核按 VMA=LMA 平铺，见 02 篇的 4.5 节，不在这条陈述内）；

**实际执行地址**上，两条 UEFI 链的 boot-shim 建好根、开分页后跳进独立 `kernel.elf` 的高半入口，内核从第一条指令起就在高半（§3.6）；riscv64 的自引导链则起步于物理视图（medany——RISC-V 默认的 PC 相对寻址代码模型，代码按"装在哪就按哪解释地址"的方式编译——的平移视图，见 02 篇的 4.5 节），高半地址要等开分页之后才被解引用。

**判据结论**：当前所有生产链接布局（两条 UEFI 链、U-Boot 接收镜像、riscv64 与 aarch64 生产直核镜像，均为高半 VMA）与 VMA=LMA 的 QEMU 测试内核都不存在"分页开启前执行、之后可归还"的**内核段**。内联形态已退役，不在本条判据范围。正面写法：没有一段是"在链接布局上可单独界定、且分页后不再需要"的；`bootface` 代码虽然只在分页前执行，但它是内核镜像的一部分、没有独立链接边界，不能单独归还。因此这个字段对在 Rust 侧没有语义内容——它随后的处置（先写死为 `(0, 0)`、最终整个删除）都从这一句来。

这个字段对在 Rust 侧的处置走过两个阶段，最后停在**删除**：先是把 `(0, 0)` 写死并配一条硬断言（"必须为 0"），字段删除后离开 `KernelInfo`，wire 版本 7→8：本字段对释放 16 字节，同版本删除的 `free_upper_idx` 再释放 8 字节，合计 24 字节，envelope 从 184 缩到 160（该字段的删除论证见本节下文的过度回收风险表；`free_upper_idx` 的删除论证见 §3.4.3）。为什么"写死 + 断言"还不够、要连字段一起删：`bootstrap_start/len` 表达的其实是**一个布尔事实**（"存在分页开启前专用、之后可回收的段"——Rust 侧恒为否），却占两个整数、两个 builder 参数和 16 字节 wire；所有生产调用点都传 `(PhysBytes(0), 0)`，唯一的"读者"是那条断言自己。更重要的是保留字段就保留了一个误设的接口面——`validate` 的断言只能把非零值拦在 `kmain` 入口，拦不住"合法类型、错误语义"的值进入类型系统。误设的后果是本篇推演过的真实事故来源：

这不是纯假设：曾有一次把 `bootstrap_len` 填成 `kern_phys_base.0`（`[观测]`，仅留作反事实推演的引子）。先把时刻说准：误设发生在直核交接载荷的构造点，那一步只是把 `[0, kern_phys_base)` **加进空闲清单**，不写任何内存；真正会覆盖这些区间的是之后的取页者（内核的 `boot_alloc`、以及 VM 接手后的分配器）。因此下表是**反事实推演**：它列的是"如果这块区间之后被分配出去，谁会先读到坏数据"，不是同一时刻四行同时发生。下表列的是那次误设会扫进的同一区间 `[0, kern_phys_base)` 里的四类内容（不是互斥分区）：

| 若 `bootstrap_len` 被设成 `kern_phys_base.0`（下表以 riscv64 链为例：`kern_phys_base = 0x80200000`；OpenSBI 行有地址锚点，其余三行是当时部署的观察，具体地址未记录） | 那块内存实际存着什么 | 误回收后先坏在哪（按"取页时谁还活着"读） |
|---|---|---|
| OpenSBI 区间 `[0x8000_0000, 0x8020_0000)` | SBI 运行时服务（console、timer、IPI）的代码与跳板 | 内核接手后仍会调 SBI；下一次 SBI 调用（早期控制台输出、定时器）进入被覆盖的地址。这是四行里唯一"取页时仍然活着"的读者 |
| DTB 所在区间 | 设备树 blob；boot-shim 用它建内存表、读 `/chosen/bootargs`，并把物理地址作为 `PlatformDescSource` 传给内核 | 内核在 kmain 之后解析 DTB 时读到被改写的属性，硬件发现失败（归 04 篇）；若 DTB 在取页前已被解析完，则这一行不构成先坏点 |
| U-Boot 镜像与 `BootFileTable` | 生产链上 `fatload` 预载的文件；表本身是 shim 镜像 `.bss` 的一部分（`build_shim_table` 构建），不是预载物 | **不构成先坏点**：shim 交出控制权后不再从表里取文件；这段区间被覆盖的后果只是"若回跳/重入 shim 会读到垃圾"，正常启动路径不会发生 |
| boot-shim 自身 | shim 的代码与栈（仅在 shim 镜像落在 `[0, kern_phys_base)` 的部署里） | **不构成先坏点**：取页发生在内核接手之后，那时 shim 已不再执行；直接取指失败只在回跳/重入时发生。若某次部署里 shim 仍在执行期间就被取页，才属于这一行的原描述 |

这张表里的每一行都落在"某块仍被使用的固件/引导代码内存被写进空闲清单"，而四者的共同点是：它们都不在 boot-shim 报告的可用内存里，而是被"从 0 开始、长度到内核物理基址"这个区间扫进去的。诚实边界：OpenSBI 行有 `[0x8000_0000, 0x8020_0000)` 这个地址锚点；DTB/U-Boot/shim 三行的具体物理地址当时没有记录，只能按"那次部署把三者放在内核物理基址以下"的观察来读，不要把它们当成可复算的地址证据。表中"不构成先坏点"的两行仍然留在表里，是因为它们说明误回收的**区间范围**；它们不承担"四类内容都会先坏"的结论。

这张表也解释了那次险情的机制：把"上界地址"当"区间长度"，`add_memmap(0, kern_phys_base)` 会把上表所列的全部固件结构扫进"可回收"———早期直核构造点（riscv64 链）曾有一条注释（字段删除时随参数一起删除），原文（源码里分两行，这里合并）把自己的旧取值记为险情来源：`the previous \`PhysBytes(0) + len = kern_phys_base.0\` was a dangerous over-reclaim that swept up OpenSBI firmware, DTB, U-Boot image, and the boot-shim itself`（x86_64 链上同一个误设的区间是 `[0, 0x200000)`，即 [x86_64.ld](os/kernel-image/x86_64.ld) 的 `KERNEL_PHYS_BASE`）；现仓在 `opensbi_helpers.rs` 的测试模块保留一句"结构上不可能"的回归说明；当前 `kmain` 的早期校验段已不再要求 `bootstrap_len == 0`（该字段已不存在），早期实现的取证注释仍提到该字段。那次险情靠人工改值解决；字段删除之后，"提供一个可误设的回收区间"这个接口面整体消失，险情在类型上不可复发。C 侧的归还机制照旧运转（`add_memmap` 对零长请求静默吸收的语义，2.4 已见），本篇不再为它携带任何 Rust 侧对应物。
#### 3.4.2 引导期页表页分配器的换手

§3.6 已定义的五条生产路径与三种交接形态定下来之后，这一节看引导期页表页分配器怎么在这两个镜像之间换手。C 的**页表页**来源是 `alloc_pagetable` 的 6 页静态池，用完 panic（[minix3/minix/kernel/arch/i386/pg_utils.c:alloc_pagetable](minix3/minix/kernel/arch/i386/pg_utils.c)）；`pg_alloc_page` 从可用内存记录的最高下标条目尾部取页，服务的是 4KB 被映射数据页，不是页表页（§2.5.3）。页表分配策略与"页表操作"写在同一份文件里，页表代码直接调用分配函数。

**把 C 的静态页表池原样搬到 64 位会怎样**（保留"6 页，用完 panic"）。`PG_PAGETABLES = 6` 是两级页表的预算：32 位下 `pg_map` 的一个 4 MB 目录项只需要一个页表页，6 页对常见的小范围映射够用；跨 4 MB 边界或分散映射会多占页，这一点在下面的 64 位推演里放大。4 级页表下一次 4KB 映射要穿过 PML4（x86-64 四级页表的顶层，§3.4.3 详述）→ PDPT → PD → PT 四级，其中下面三级都可能需要新建页表页；实际需要的页数随地址分布变化（映射分散时每个 PML4 槽都要一条新链）。固定 6 页按每个 PML4 槽最多 3 页算只够两个槽，第三个槽（第二次跨 PML4 边界）就会耗尽，表现为 `panic("no more pagetables")` 落在启动中途——而"6 页"这个数字在 64 位下没有任何依据。

Rust 侧把**页表页**分配抽出来（`pt_alloc.rs` 的 [os/arch/src/arch/pt_alloc.rs:fn register](os/arch/src/arch/pt_alloc.rs)、[os/arch/src/arch/pt_alloc.rs:fn alloc_pt_page](os/arch/src/arch/pt_alloc.rs)）；4KB 数据页的运行期分配归 VM 物理分配器，不在这个槽里：`Paging`/`HugePages` 的实现只调用一个没有参数的函数指针槽，谁来提供页由"注册"决定。

boot 阶段的实现是一个 bump 分配器（`boot_alloc.rs` 的 [os/kernel/src/boot_alloc.rs:fn alloc](os/kernel/src/boot_alloc.rs)）。它从区间起点向上取页并记 `used_bytes`；换手是下面的事：

换手由一次初始化、三次 `PT_ALLOC` 注册与一次 VM `PT_FREE` 归还钩子注册组成（下表三行：第 1 行是初始化、不注册；第 2 行里两个二进制各注册一次，共两次；第 3 行一次；以下按跨镜像路径计，直核面没有 shim，只有接收镜像的一次注册），各有锚点：

| 时刻 | 谁写这个槽 | 代码 | 依据 |
|---|---|---|---|
| shim 进程内、进入内核镜像之前 | 初始化 bump 池（**不写注册槽**） | `boot_alloc::init_boot_pt_alloc(bump_base, bump_end);`（U-Boot 路径写成 `result.bump.start()`/`result.bump.end()`） | [uefi_helpers.rs](os/boot-shim/src/uefi_helpers.rs)、[uboot_main.rs](os/boot-shim/src/uboot_main.rs) |
| shim 进程内 Step 0 与**接收镜像**的 `resume_additive`（同一 helper `boot_validate_and_prepare`） | 只有"未注册"时才写——每个二进制各有一份 `PT_ALLOC` 静态（`AtomicUsize`，0 表示未注册），接收镜像的这份在它自己的 `.bss` 里首次注册。shim 侧不直接调 `register`，而是在 `boot_validate_and_prepare` 内经 `is_registered()` 守卫间接注册；两次注册不冲突：UEFI 路径写的是 boot-shim 的那份、接收镜像写的是自己的那份，互相独立 | `if !pt_alloc::is_registered() { pt_alloc::register(boot_alloc::boot_pt_alloc); }` | [os/kernel/src/lib.rs:fn boot_validate_and_prepare](os/kernel/src/lib.rs) |
| VM 初始化 | VM 在自己的地址空间里注册（并注册归还钩子） | `if !minix_arch::pt_alloc::is_registered() { minix_arch::pt_alloc::register(crate::alloc_page::vm_pt_alloc); }` 与 `if !minix_arch::pt_alloc::is_free_registered() { minix_arch::pt_alloc::register_free(crate::alloc_page::vm_pt_free); }` | [vm_server.rs](os/servers/vm/src/vm_server.rs) |

内核侧与 VM 侧的写者都用 `is_registered()`（或 `is_free_registered()`）先自检；shim 侧不直接调用 `register`，`init_boot_pt_alloc` 只设定 bump 区间，`boot_validate_and_prepare` 在 shim 进程里经 `is_registered()` 守卫间接注册。这个槽是“写一次”的，重写是 bug，因此没有“后注册者覆盖前者”的语义。VM 侧的分配函数把页表页从 VM 的物理内存分配器取出，归还函数把它还回同一个池。C 这里有两套池，不能混：内核自举页表的 6 页静态池（`i386/pg_utils.c` 的 `alloc_pagetable`，发完 panic、从不归还）与 VM 侧用户页表的池（`servers/vm/pagetable.c` 的 `pt_free` 把页还回 VM 物理分配器所用的同一池，经 `free_mem`）；Rust 的注册槽同时服务内核自举页表（`boot_pt_alloc`，经 `boot_validate_and_prepare` 守卫注册）与 VM 页表（`vm_pt_alloc`）；`register_free` 只对应 VM 侧池。两者成对，未注册归还钩子时销毁路径只清零根、中间页表页泄漏。

扣除那一侧不在 `pt_alloc` 里，而在构造 VM 交接记录时（`VmBootAllocator` 是 VM 侧的启动帧分配器：从每个池区间末端向下消耗，方向与从起点向上的 `BootAlloc` 相反）（`vm_handoff.rs` 的 [os/kernel/src/vm_handoff.rs:fn build_vm_handoff](os/kernel/src/vm_handoff.rs) 调用的 [os/kernel/src/vm_handoff.rs:fn classify](os/kernel/src/vm_handoff.rs)）；引导期建表之后的 Direct Map 覆盖建立则在 [dm_coverage.rs](os/kernel/src/dm_coverage.rs)：

`build_vm_handoff`/`classify` 的文档注释给出口径："consumed pages and remainder are both kernel-reserved"——扣的是**整段**，不是已用部分。理由在本节末的反向推演里。另有一处与 C 的差异需要说明：C 在 VM 模块的字节被复制进地址空间之后把它回收（就是 §2.6.1 表里的"还 VM 镜像"那一行），而**实现**把**所有**启动模块的字节区间都算作内核保留。扣除记录与交接模块清单分开陈述：扣除记录含 VM 自己；交接模块清单（`VmBootHandoff.modules`）排除 VM 是 Rust 侧的选择（C 的 `kinfo.module_list[]` 本身含 VM，VM 条目在回收后被置零，见 §2.6.1）。理由是启动顺序里的一个 Rust 侧前提：**模块字节留在 blob 原地，VM 启动那一刻才被搬进自己的地址空间**——C 侧不同，C 的注释写明回收发生在 "just copied into existence"（复制完成后），所以 C 能在复制后归还而后续装载只伤到无人再读的 blob 原件。Rust 侧复制被推迟到 VM 启动，清单就必须从任何搬运发生之前就把全部模块 blob（含 VM 自己的）划出：内核的 boot-exec——`kmain` 的引导执行阶段，逐个 `exec` 启动镜像里的服务进程——在 VM 服务起来之前只装载 VM 一个服务器（`EntrySpec::loaded`）；其余启动服务是 `EntrySpec::DEFERRED`，由 RS（重生服务器）运行期 EXEC 装载——它们的段帧同样取自这份自由清单。若按 C 的时点归还 VM 的 blob，后续装载与 EXEC 的帧分配可能盖掉尚待搬运的 VM 镜像字节。

**改为按"已用部分"扣除会怎样**（用 `boot_alloc_used_bytes()` 而不是 `boot_alloc_region()`）。设 bump 区间是 `[0x1E00000, 0x2200000)`（1024 页 = `0x400000` 字节，与 `prepare_boot(storage, 1024)` 的预算同量级），boot 阶段用掉前 100 页（`100 × 0x1000 = 0x64000` 字节），于是游标停在 `0x1E00000 + 0x64000 = 0x1E64000`，而 VM 的账上会剩下 `[0x1E64000, 0x2200000)` 可用。下一次 `map_huge` 分配中间页表页时（调用点可以是 `arch_boot_impl` 的 Step 2/2c 设备窗口，或 Step 4 建立 DM 覆盖）`BumpRegion::alloc_pages(1)` 从 `0x1E64000` 切走一页并把它写零（`write_bytes(pa as *mut u64, 0, 512)`）。这些调用点都在 VM 首次发布自由页之前，所以这次写零不会覆盖 VM 已分配的页；真正的问题是**内存账边界**：按已用部分扣除把 bump 区间的剩余部分交给 VM，而 bootstrap 路径仍持有 `boot_alloc_region()`，在 `is_registered()` 为真（`PT_ALLOC != 0`）时仍可能从同一区间取页（例如未来新增的启动期消费者），两者对“这块内存归谁”没有共同的截止点。

整段扣除是一个保守的截止点：bump 池整体不进入 VM 自由清单，代价是**VM 发布前未被接收侧取用的尾部页**（已被接收侧用作页表页的部分仍在使用；整段扣除只是不让 VM 碰这段区间），收益是不需要证明“所有 boot 消费者都在 VM 发布前结束”。
#### 3.4.3 `free_upper_idx` 与页目录槽位：字段、借用链与 64 位做法

> [参考] 本节是 64 位退场的审计细节；第一次读只需知道结论：Rust 不借页目录槽位，改用 Direct Map 加软件页表走查。

页表页由谁发说完，剩下的是页目录槽位的账——C 的 `freepde_start` 是 C 侧借槽链的起点（[minix3/minix/kernel/arch/i386/memory.c:createpde](minix3/minix/kernel/arch/i386/memory.c)、[minix3/minix/kernel/arch/i386/memory.c:virtual_copy_f](minix3/minix/kernel/arch/i386/memory.c)；`freepde_start` 的赋值在 02 篇 §2.4）：`memory_init` 把它自增两次填进 `freepdes[]`，`createpde` 用这两个槽位在当前页表里开临时窗口，`virtual_copy_f` 借窗口做跨地址空间拷贝。

这套机制的 C 侧链条见 [memory.c](minix3/minix/kernel/arch/i386/memory.c) 的 `createpde`/`virtual_copy_f`；Rust 侧三个前提在 64 位侧以三种方式不再必要：① 内核不再借当前页表的槽位，Direct Map 窗口是固定虚拟基址到物理地址的线性映射，不需要“空槽”；② Direct Map 不依赖“当前 CR3/当前 satp 指向哪张根”这个可借用槽位——三架构都实现 `Paging::inherit_supervisor_half`，把源根的高半条目复制进新进程根（四个架构专用名先在这里定义：TTBR0 是 AArch64 承载低半地址翻译的页表基址寄存器；TTBR1 是 AArch64 承载高半地址翻译的页表基址寄存器；Sv39 是 RISC-V 的 39 位三级页表方案；satp 是 RISC-V 的根页表基址寄存器）：aarch64 的 L0 上半 256–511 项就是 TTBR1 区（[os/arch/src/arm64/paging.rs:fn inherit_supervisor_half](os/arch/src/arm64/paging.rs)），x86-64 复制高半 PML4 槽位（[os/arch/src/x86_64/paging.rs:fn inherit_supervisor_half](os/arch/src/x86_64/paging.rs)），riscv64 复制 Sv39 L2 的 256–511 项、satp 切换整根但每张进程根都携带内核半区（[os/arch/src/riscv64/paging.rs:fn inherit_supervisor_half](os/arch/src/riscv64/paging.rs)）；③ 没有借槽动作，就没有归还义务——跨地址空间拷贝由内核用 Direct Map + 软件页表走查完成（`SYS_VIRCOPY`/`cross_space_copy`），不再借当前页表的槽位。
64 位侧跨地址空间访问换了载体：内核有 Direct Map 窗口（一段固定虚拟基址到物理地址的线性映射，由 `arch_boot_impl` 的 Step 4 建立），加上软件页表走查（[pte_walk.rs](os/kernel/src/pte_walk.rs) 一类的实现）就能在**不切页表、不借槽位**的前提下读到任意进程的页表项；用户空间的拷贝则由 VM 服务在自己的地址空间里处理。于是“借用空闲槽位”的三个前提在 64 位侧都不再是必要结构。下文用 `inherit_supervisor_half` 展开的 x86-64 反例是**逐条可对照的一支**；aarch64 与 riscv64 的对应实现已在上一段给出锚点，三支走同一个 trait 方法。

这个值先是被保留成 `Option<usize>` 跨 handoff 携带（`None` = boot-shim 未计算），报告面用 `unwrap_or(0)` 抹平。那一步的教训值得留一句：`Option` 能区分"没有值"（`None`）与"某个值"（`Some(0)`——"0 号槽位空闲"，会被下游当成有效索引），却区分不出"算对的槽号"与"算错一位的槽号"——在没有真实计算者时随便填一个数，只会把后者伪装成前者。

字段删除把权衡推到底：既然所有生产者都写 `None`、唯一消费者把 `Option` 归零，"跨 handoff 携带"就没有携带任何信息——字段从 `KernelInfo` 删除（wire 版本 7→8 的字节数变化见 §3.4；信封字段的完整偏移表见 §3.2.3.1）。报告面保留 C 的布局位：[misc.rs](os/kernel/src/misc.rs) 的 `getinfo_kinfo` 固定填 `0`（`KinfoStruct` 的 `freepde_start` 位不动、48 字节载荷不变；GET_KINFO 载荷的收窄演进见 §3.2 的 `[ARCH]` 标注）。64 位侧报告 0 是诚实的——没有借槽机制，"第一个空闲槽位"这个概念本身不存在；C 侧那套机制里偏移一位的后果（改写内核映射、下一次访问页错误或静默读错）见 [minix3/minix/kernel/arch/i386/memory.c:createpde](minix3/minix/kernel/arch/i386/memory.c)。

对照表：

| 维度 | C 的槽位机制 | Rust 的窗口机制 |
|---|---|---|
| 借用者 | `createpde`（跨地址空间拷贝） | Direct Map 窗口 + 软件页表走查 |
| 借用范围 | 当前页表的 4MB 窗口（一个页目录项） | 内核固定映射窗口（DM 资格过滤后的可达物理区间） |
| 归还时机 | 下一次切换地址空间时自然失效 | 不需要（窗口是常驻映射） |
| 失效条件 | 借来的条目只描述对方的一个 4MB 块 | 窗口覆盖范围由 DM 建立时的资格过滤决定 |

**在 64 位侧照搬"借用空闲 PML4 槽位"会怎样**（PML4：x86-64 四级页表的顶层——页映射表第四级——每进程一个 512 项的顶级目录，上文 C 4MB 单级页目录在它这里对应的是这个角色的放大版）。每进程页表的高半槽位是从 bootstrap 根继承的（`X86_64Paging::inherit_supervisor_half` 把源根的 PML4 的 256 至 511 号槽位（即半开区间 256..512，共 256 项）原样复制过来）。被借用的槽位在 `switch_address_space` 之后属于另一个地址空间：借出去的映射在下一次切换时静默失效，不会报错。症状是跨空间拷贝偶发读到"上一张页表留下的地址"——一个只在特定调度顺序下出现的错误，而不是一次可复现的崩溃。
### 3.5 取件抽象与 crate 依赖方向

这一节把“取件”从引导形态里抽出来：哪些代码属于文件读取、哪些属于 ELF 解析、哪些属于 crate 依赖方向。先给 `FileLoader` 这个测试衔接，再给四份依赖表证明内核不反向依赖 boot-shim 可执行体；引导形态本身不在这里合并。

#### 3.5.1 取件抽象：一条普通函数，差异收在 `FileLoader`

路径、链、形态、交接路径的计数口径见 §3.6（一条路径 = 一个完整启动路径：一个引导面 + 它交付的内核镜像）。

C 里"同一串函数名、两套实现"的机制见 §2.8：两种架构各自写 `head.S` 与 `pre_init.c`，靠命名与语义约定保持一致，编译期不会检查它们是否真的对应。

U-Boot 路径的引导准备入口是普通函数 `prepare_boot`，不使用单实现 trait 做抽象。理由有两条：没有 `dyn` 分派，`prepare_boot` 是自由函数，不参与对象分派；测试衔接实际由 `FileLoader` 提供，不是任何引导 trait。单实现 trait 既不是衔接，也不是已经验证过的扩展点，留着只会让"换固件"的承诺看起来比证据强。

现在 U-Boot 路径的入口是一条普通函数：[os/boot-shim/src/opensbi_helpers.rs:fn prepare_boot](os/boot-shim/src/opensbi_helpers.rs)，由 [os/boot-shim/src/uboot_main.rs:fn uboot_main](os/boot-shim/src/uboot_main.rs) 直接调用，签名是 `prepare_boot<'a>(&'a mut BootStorage, bump_pages) -> BootPrepareResult<'a>`。UEFI 生产入口 `prepare_and_enter_kernel_image` 仍是独立入口（§3.6）；两个直核面复用 opensbi_helpers 的库函数，同样不经过它。未来若真出现第二条固件路径，等第二个实现落地时再按两个真实实现提炼接口，而不是先猜一个。

```rust
// 节选（`report` 字段后的中文旁注为编者加注），os/libs/minix-boot/src/boot_prepare.rs:struct BootPrepareResult。
pub struct BootPrepareResult<'a> {
    pub report: BootReport<'a>, // 〔编注〕借用调用方 storage 的语义视图
    pub root_page: PhysBytes,
    /// Bump region `[start, end)` (physical).
    pub bump: PhysRange,
    /// Handoff arena base (physical), allocated from the same bump pool after
    /// the module landings.
    pub arena_pa: PhysBytes,
}
```

`bump` 是只前进不回收的线性分配器；`bump_pages` 是给页表页预留的页数，`bump` 区间的 `start`/`end` 是该区间的物理边界（展开见 §3.4 与 §4.6）。

差异被压到一个更小的接口上（`loader.rs` 的 [trait FileLoader](os/boot-shim/src/loader.rs)）：两个走 `FileLoader` 的 boot-shim 实现族（UEFI 与 U-Boot；UEFI 族含 x86_64/aarch64 两条链）都要拿到"文件字节"，唯一不同的是字节从哪来。

`read_required` 是**内核 ELF 取件**的致命落点：它把"文件不存在"从 `None` 变成一个带路径的 panic。启动模块走 §4.3 的 `read + unwrap_or_else(panic!)`，是第二个致命落点，错误消息格式与 `read_required` 不同；两者都是 fail-closed，`read` 本身只返回 `Option`，不决定致命性。两个实现各自只提供 `read`：UEFI 走 `SimpleFileSystem`（并把正斜杠转成 UEFI 要求的分隔符），U-Boot 走预先落在 RAM 里的 `BootFileTable`。除此之外的装载逻辑（解析、段拷贝、模块页分配、结构体构造）在两个 boot-shim 实现族之间只有一份；两个直核面共用 `bootface_common` 的 `place_modules` 与 `run_self_boot`，`bootface.rs`/`bootface_a64.rs` 只剩本架构常量、入口横幅与各自的 console（下文展开）。两个实现都在 `read` 里只处理字节来源，错误折成 `Option` 交给各自的调用方。

U-Boot 侧的实现见 §4.3 的 `entry_path_eq` 与 `UbootFileLoader`；两条 `read` 的差别在字节来源，U-Boot 侧的生产者在 `build_shim_table` 里按最后一个 PT_LOAD 的文件尾修剪槽长度（kernel 槽 2 MiB、普通模块槽 1 MiB、`mfs` 专用 16 MiB；超过槽容量时打印 `truncating` 后按槽容量写入长度，即**截断后继续**，不是停机），loader 的二次修剪对已在槽内的输入是 no-op；非 ELF 或畸形输入由 `elf_file_end` 返回 `None`，调用方保留整槽长度，不做修剪；`read_required` 与全部装载逻辑完全共用。范围要说准：这里的“只有一份”指**两个 boot-shim 实现族之间**；两个直核面不走 `FileLoader`，但共用 `bootface_common` 的 `place_modules` 与 `run_self_boot`；入口壳只负责常量、横幅与 console 选择。

`bootface_common` 不是只把函数搬了个家，它把两个直核面共同的模块放置约束集中到一处：`NAME_SLOT = 16`、`NAME_POOL` 是 12 个 16 B 槽，`place_modules` 检查条目数 ≥ 12（一条断言；有效条目不足时 fail-closed 返回 `None`）、每槽 basename 与 `NAME_POOL[i]` 相等、长度非零、源区间整段落在 memmap 的单个区间内、源区间不与 bump 池相交、目标页不落内核跨度；通过后才按槽分配 bump 页、拷贝、清页尾、写入名字池。

另有编译期 `const _` 把 `NAME_POOL[i]` 与 `boot_shim::loader::MODULE_NAMES[i]` 逐字节比较；由于两边由同一列表生成，它只能拦住池内截断/NUL 一类构造错误，顺序互换会同时改变两边。名字顺序的守卫在运行期 `place_modules` 的 basename 核对。`PlacementPool` 存在的理由不是打包参数：五个同型字段（名字池地址、bump 起点、bump 终点、内核起点、内核终点）互换后仍能编译并产生“看似合理”的放置，结构体的命名字段把这类调用点错误挡在编译期。

两条调用路径的差异只落在 `PlacementPool`（名字池地址、bump 起止、内核跨度）与 `alloc_pages`/`say`/`say_hex` 回调上：riscv64 用 `0x8200_0000..0x8400_0000`，aarch64 用 `0x4400_0000..0x4600_0000`，容量同为 32 MiB。模块放置之外的流程（DTB 校验、memmap 收集、表址闸、bump 取页、平台源、参数缓冲、`BootReport` 组装）也在同一份 `run_self_boot` 里；`KernelInfo` 由随后调用的 `arch_boot` 在接收侧落 `.bss` 后构造，两壳不再各存一份顺序相同的代码。

去掉 trait 后，有代码或计数证据的收益有两条：

- **可测试性来自 `FileLoader`**（代码证据，测试形态成立）：`FileLoader` 是 trait——[loader.rs](os/boot-shim/src/loader.rs) 的 tests 里有内存表实现 `MockLoader`（`impl FileLoader for MockLoader`），涉及装载的单元测试都经由它喂文件字节。
- **条件编译的落点收敛**（按构建形态成立）：**固件选择**相关的 `cfg` 只出现在 [lib.rs](os/boot-shim/src/lib.rs) 的模块与再导出声明处（7 处 `#[cfg(feature ...)]` 属性：6 条 `uefi` 加 1 条 `opensbi`）。另有一组 `qemu-test-kernels` gate（10 处）在 `uefi_helpers.rs`，只门控测试内核辅助物（`UefiPoolAllocator`、`TestMapTables`、`build_memmaps`/`build_memmap`、`exit_boot_services`、`classify_map_bytes_into_test_tables`、`exit_boot_services_and_classify`）；生产构建不链接它们。因此准确说法是"固件分支不在业务逻辑里"，不是"整个 crate 只有 7 处 feature 属性"。

另外两条只算单路径事实或设计承诺，不并入上面的收益：

- **入口形状固定**（只在 U-Boot 生产路径成立）：`prepare_boot` 的 `storage`/`bump_pages` 语义与 `BootPrepareResult<'a>` 的返回形状由签名钉住；但"统一"的对象只有这一条路径，UEFI 与直核面各有自己的入口，不能把它说成跨固件统一。
- **换固件不动内核**（设计承诺，观察，尚无自动化反例）：新增一种固件形态，改动是 boot-shim 侧的新入口或共享库调用，不需要预先实现一个 trait；`kernel.elf` 不必重新构建（两者分属 `os/kernel-image` 与 `os/boot-shim` 两个产物，这条分界的后果在 §3.6 与 02 篇的 4.5 节）。边界要说准：boot-shim 屏蔽的是**固件差异**，板级差异仍落到内核侧的平台发现（[minix-platform](os/libs/minix-platform/src/) 的 `PlatformDesc` 与内核侧平台源解析），不能把它说成"新板子只需写 boot-shim"。

这里故意不列"类型安全"与"封装"——这两条常被记在 trait 头上，实际来自 feature 门控：`uefi_helpers` 与 `opensbi_helpers` 各由 [lib.rs](os/boot-shim/src/lib.rs) 的 `#[cfg(feature = ...)]` 门控，开启哪个 feature 就只有哪个固件类型存在，**写错固件名本来就编译不过**。UEFI 生产入口也没有借 trait 做抽象：[os/boot-shim/src/main.rs:fn main](os/boot-shim/src/main.rs) 按具体类型写——`prepare_and_enter_kernel_image(boot_shim::BOOT_PT_BUMP_PAGES)`。这不是把固件写死在产品里：boot-shim 这个可执行文件只在 UEFI 形态下构建（bin 的 `required-features = ["fw-uefi-image"]` 隐含 `uefi`），固件选择发生在"构建哪个二进制"，不是运行期分派；opensbi 形态的生产路径是 riscv64 U-Boot shim（§3.1.1/§3.6）的 `opensbi_helpers::prepare_boot`；`kernel-image` 自引导面是辅助/嵌入式形态，复用同一组库函数但不经这份 main.rs。

**OpenSBI 路径的两种角色要分清**（接线状态与覆盖脚本的权威表在 §3.1.1 接线状态表，这里只讲与引导入口有关的部分；`opensbi_helpers` 这组库函数有两个调用方：U-Boot shim 生产路径与两个直核面；本节讲前者，直核面只复用库函数）：U-Boot 路径复用 boot-shim 库根的 `BootStorage`/`BootReport` 与 opensbi_helpers 的 `BootFileTable`、`bump_alloc_pages`，并调用 `prepare_boot`；`kernel-image` 的直核自举面是另一条机器状态，不经它。角色一：U-Boot shim 的引导入口，调用 `prepare_boot`；角色二：`kernel-image` 的直核自举面，同镜像直接走 `arch_boot`，不使用这个入口。memmap 源统一下沉的裁决不合并引导形态层——独立 shim 与 bootface 自举对应不同机器状态，`prepare_boot` 只承担前者的固件差异。
#### 3.5.2 crate 依赖方向

结论先行：`minix-kernel` 不依赖 boot-shim，也不依赖 `uefi`；`kernel-image` 只在 riscv64/aarch64 target 下反向依赖 boot-shim 的库；共享类型住 `minix-boot`。下面四份 manifest 是核对材料，第一次读可以先记这三句。

C 的引导链同样不止一个二进制：BIOS 场景有 bootblock 与 boot2 两级引导器（[boot2.c](minix3/sys/arch/i386/stand/boot/boot2.c)），GRUB 场景由 multiboot 引导器代劳——引导器与内核不是链接成一个二进制，而是各自链接出独立的可执行文件，运行期只隔一条 multiboot 协议（寄存器递 `mbi` 指针）。内核侧的引导准备 [head.S](minix3/minix/kernel/arch/i386/head.S) 与 [pre_init.c](minix3/minix/kernel/arch/i386/pre_init.c) 则编在内核镜像之内，`pre_init` 填的 `kinfo` 本来就是内核自己的全局变量。所以 C 无需回答"引导层与内核谁依赖谁"：引导器与内核的边界由协议承载，协议两侧没有编译期关系。

Rust 侧的问题形态不同：boot-shim 独立成产物，却要与内核共享类型定义（`KernelInfo` 与交接的返回形状），这份复用由 crate 依赖表达——"谁依赖谁"第一次成为必须显式回答的构建问题，且答案必须单向：

依赖关系如下：`kernel-image` 在 riscv64/aarch64 target 下依赖 `boot-shim`；`kernel-image` 与 `minix-kernel` 依赖 `minix-boot`。这两条是 crate 依赖。调用面另算：`boot-shim` 调内核的 `enter_kernel_image_v1` 与 `boot_alloc::init_boot_pt_alloc`；`arch_boot` 是 `kernel-image` 两个直核面的入口，不由 boot-shim 调用。两个名字看起来相近，但指的不是同一个东西：**boot-shim** 是可执行体 crate，**minix-boot** 是共享库 crate——本节论点里"内核不依赖 boot-shim"说的是不依赖前者这个可执行体；`minix-kernel → minix-boot` 是对库的依赖，二者不矛盾。

依据是四份依赖表（boot-shim / kernel / minix-boot / kernel-image 四个 manifest；`os/kernel` 的依赖表里没有 `boot-shim` 也没有 `uefi`，即证否定；四个 manifest 的依赖表见下方前四行，第五行是设计结论，`os/kernel` 的 `bitflags` 从略；复核命令见本节末脚注）。文中另提到的 `minix-elf` 是 boot-shim 的普通依赖，不单列成表）：

- `os/boot-shim/Cargo.toml` 的 `[dependencies]` 里有 `minix-types`、`minix-boot`、`minix-arch`、`minix-kernel`、`minix-plat`；`minix-elf`（共享的 ELF 解析器）；非可选的 `fdt`（U-Boot 路径解 DTB）；`uefi = "0.33"` 与 `uefi-raw = "0.9"` 挂在可选的 `dep:uefi`/`dep:uefi-raw` 上，由 `uefi` feature 一并打开。
- `os/kernel/Cargo.toml` 的依赖是 `minix-arch`、`minix-plat`、`minix-platform`、`minix-types`、`minix-boot`——**没有 boot-shim，也没有 uefi**。两个名字相近的 crate 分工不同：`minix-plat` 是板级/机器相关的实现层（早期控制台、中断控制器一类与具体硬件打交道的代码，[early_console.rs](os/plat/src/early_console.rs)），`minix-platform` 是平台描述符的解析与分发层（`os/libs/minix-platform/`，面向 ACPI/DTB 这类固件描述）。
- `os/libs/minix-boot/Cargo.toml` 只依赖 `minix-types` 与 `fdt`。
- `os/kernel-image/Cargo.toml` 依赖 `minix-kernel`、`minix-boot`、`minix-arch`、`minix-plat`、`minix-types`。Cargo 的 `[target.'cfg(target_arch = "…")'.dependencies]` 语法允许一条依赖只在指定 target 架构下生效，kernel-image 用它给 riscv64 与 aarch64 各加了两条：`boot-shim`（只开 `opensbi` feature，`uefi` 不开）与 `fdt`（解 DTB 用）——只有以这两个架构为 target 构建时它们才生效。
- 符合本项目设计目标的方式（独立引导器 + 内核本体两个产物）里，"内核不依赖 boot-shim"对 `minix-kernel` 与 `boot-shim` 成立——引导器依赖内核、内核不回头依赖引导器。这一分工的接线状态见 §3.1.1 的接线状态表（两条 UEFI 产线已跳独立镜像；riscv64 的门链里，U-Boot shim 的六路标门 `test-riscv64-uboot-shim.sh` 注册在 `os/qemu-tests/run_all.sh`；kernel-image 的直核自引导门 `test-kernel-image-riscv64-bootface.sh` 是手工门，不在 `run_all.sh` 中——接线归属以该表为准）。
  - `kernel-image` 的情况不同：它是自引导镜像（引导面 `bootface` 长在自己体内，§3.1 例外条款），riscv64/aarch64 目标下按上面那两条 target 表反向依赖 boot-shim 的**库**（取件表、memmap 源等函数）——依赖的是库而不是引导器产物，单向边界不因此破例（道理见问题二）。这张 target 表就是终态：memmap 源下沉到 `minix-boot` 之后，反向依赖的仍是库、不是引导器产物，依赖方向没有变化。

这条单向边界回答的是"共享类型住哪"，与"哪种固件能编译"是两个独立的问题，别混在一起：

**问题一：共享类型为什么住 `minix-boot`**。真正**跨两侧**引用的是 `KernelInfo`（接收侧构造、内核读）与 `BootReport`（`arch_boot`、`enter_kernel_image_v1`/`prepare_kernel_image_v1` 的发送视图）；`BootStorage`/`BootPrepareResult` 是引导侧的接口类型。放在同一库是为了让这些签名不把 boot-shim 可执行体或固件实现拖进内核依赖面，而不是因为“内核完全不引用引导侧类型”。若 `KernelInfo` 定义住在引导层，内核引用它就得依赖 boot-shim——反向依赖、且把固件实现拖进内核依赖面；若住在内核里，共享库 `minix-boot` 就得反向依赖 `minix-kernel`，与已存在的 `minix-kernel → minix-boot` 成环（boot-shim → minix-kernel 本身不是环——依赖图里本来就有，boot-shim 调 `enter_kernel_image_v1`）。所以这层定义下沉到不含 UEFI/SBI 固件实现、但共享参数归一化与 DTB 解析等实现的 `minix-boot`（依赖表是 `minix-types` 与 `fdt`），谁依赖它都不会被拖进固件代码。这条边界不是风格洁癖：`os/kernel/Cargo.toml` 的依赖表里没有 boot-shim、也没有 uefi，用上面那条 `sed` 就能一次验证。

**问题二（完整形态论证归 §3.1 例外条款与 §3.6；此处只给与依赖方向有关的结论）：riscv64/aarch64 上的引导面为什么长成"内核镜像自举"**。背景见 §3.1 表后的引用段：RISC-V 与 ARM 的 `-kernel` 极简装机（QEMU `-kernel` 模拟的是真实硬件的这种装载方式）下，下一级镜像直接进 RAM、固件跳转，固件与内核之间没有"装载与被装载"的分界，独立 boot-shim 没有存在位置。

于是两个架构的引导准备各自由 `kernel-image` 自带的引导面承担——riscv64 是 `bootface`（[bootface.rs](os/kernel-image/src/bootface.rs)），aarch64 是 `bootface_a64`（[bootface_a64.rs](os/kernel-image/src/bootface_a64.rs)），流程由 `bootface_common::run_self_boot` 承载（DTB 解内存 → 取件表 → bump 池（bump 池 = 一段只前进不回收的线性分配器：从区间起点逐页发放，游标只增不减，耗尽即拒绝）→ 模块 → `BootReport<'_>` → 同一个 `arch_boot`；接收侧落 `.bss` 后构造 `KernelInfo`）。两者都复用 boot-shim 的**库函数**，但不是独立引导器产物；这一形态的固件对话走 DTB 与 PSCI/DMB（DMB = 数据内存屏障）一类的裸协议，`kernel-image` 与 `minix-kernel` 两个 crate 都不依赖 `uefi`，单向边界原样成立。

它的定位是**平行的装机面**：与 UEFI 独立 shim 共享同一套取件库；内核引导收敛层按路径分两处（直核 `arch_boot_finish`、跨镜像 `arch_boot_resume_v1`，最终同落 `jump_to_kmain`，见 §3.6/02 篇的 4.5 节）——统一发生在层内（类型、取件库、收敛层），引导形态层不造伪统一（memmap 源统一下沉的裁决，三形态对照见 §3.6）。

**如果让 `minix-kernel` 直接依赖 boot-shim 会怎样**（动机多半是"想复用 `BootPrepareResult` 的定义"）：复用类型走 `minix-boot` 即可，不必依赖引导层（问题一已答）。剩下的否决理由是本节论证的单向依赖原则本身：**内核不该认识固件形态**——屏蔽固件差异正是 boot-shim（或 bootface）存在的意义。"riscv64 编译不过"（UEFI 目标只有 x86_64/aarch64/i686，riscv64 暂不支持）不构成独立论据，换 opensbi feature 就能过；否决理由从头到尾只有依赖方向一条。
### 3.6 五条生产路径与发送侧（衔接定义）

本节用“五条生产路径”一个主计数；其余计法的换算表在节末。

先把四个容易混的入口按调用关系排成三行，后文只在这个骨架上加细节：

```text
直核面：arch_boot → arch_boot_finish → arch_boot_impl → jump_to_kmain
v1 接收：arch_boot_resume_v1 → resume_additive → jump_to_kmain
v1 发送：prepare_and_enter_kernel_image → enter_kernel_image_v1
```

这是骨架，省略了 `resume_after_v1_decode` 等中间层；U-Boot 发送路径从 `prepare_boot` 进入同一组发送接口。

计数对账：本节“四个容易混的入口”指 `arch_boot`、`arch_boot_resume_v1`、`prepare_and_enter_kernel_image`、`enter_kernel_image_v1`；第 4 章的五个入口 = 本节四个再加上 U-Boot 发送入口 `prepare_boot`。“三条对外入口”是 `arch_boot`、`enter_kernel_image_v1`、`arch_boot_resume_v1`。三套计数不是互相否定，区别只在是否把发送侧辅助入口与 `prepare_boot` 算进来。

C 里没有"交接"这个问题：内核是唯一的二进制，`pre_init` 返回的指针就是同一个地址空间里的地址，`head.S` 的 `call kmain` 是同一次调用。

（TTBR0/TTBR1 的定义见 §3.4.3；切换地址空间只换 TTBR0，TTBR1 在上下文切换中不被替换。）

Rust 侧的收敛点分两处：直核家族收敛在 `arch_boot_finish`（`arch_boot_impl` 的调用在其体内；三个 cfg 分支的通用实现锚点见 [os/kernel/src/lib.rs:fn arch_boot_impl](os/kernel/src/lib.rs)），跨镜像三路径的接收侧收敛在 `arch_boot_resume_v1` → `resume_additive`。三条对外入口分别是 `arch_boot`（直核/测试）、`enter_kernel_image_v1`（跨镜像 v1 发送，三条路径：两条 UEFI 链 + riscv64 U-Boot shim；它不在本镜像内收敛，终点是跳独立镜像的入口指令）与 `arch_boot_resume_v1`（接收）：

x86_64 的 `arch_boot` 只做诊断打印并调用 `arch_boot_finish::<X86_64BootArch, X86_64HigherHalf>`；`arch_boot_impl` 的调用在这个 helper 内，不在 `arch_boot` 的函数体里。

`arch_boot_resume_v1` 的签名里的参数就是交接的全部内容：一份借用的启动视图（`&BootReport<'_>`）、它声明的 RAM 权威，以及一个根页表页的物理地址；接收侧入口立即把这些切片落进 `.bss`。返回值是 `!`——它不返回。

跨镜像交接的产线上多一层（x86_64、aarch64 与 riscv64 U-Boot shim 三条 v1 发送路径同走 `lib.rs` 的 [os/kernel/src/lib.rs:fn enter_kernel_image_v1](os/kernel/src/lib.rs)；TTBR0/TTBR1 是 aarch64 侧的细节）：内核以独立 ELF 的形式存在于高半（aarch64 侧经 TTBR1），boot-shim 先分配一块八页 arena 并把 v1 协议写进去，然后建表、开分页、把运行期字段补进 arena，最后**绝对跳转**到入口；内存图来源分两路：两条 UEFI 路径在 `ExitBootServices` 的配对循环里分类最终快照，riscv64 U-Boot shim 没有 EBS，直接从 DTB `/memory` 取表；入口寄存器只带 arena 基址；三条路径各自用哪个寄存器、x86_64 的 trampoline 如何转交，见 §4.1 的入口约定。

「虚拟入口」与「物理 arena 基址」这两个值在跳转那一跳上同处。此前它们是一对相邻的裸 `u64`（`-> (u64, u64)` 与 `jump_kernel_image_v1(entry: u64, arena_pa: u64)`），交换后仍能编译：跳转目标会变成 arena 的物理地址，分页刚开后第一次取指就故障，而 `scause`/`CR2` 指向的地址与真实原因无关。现在改由一个值对象按字段名承载。`PreparedJump`、`prepare_kernel_image_v1`、`jump_kernel_image_v1` 都是 crate 内私有实现，唯一公开入口是 `enter_kernel_image_v1`；它不是 wire 类型，只在本仓两处相邻调用之间传递。

三处具体事实：

- 交接载荷带 `bump_next`。原因在 §4.6 与 `BootAlloc::resume` 的文档里：两个镜像各链接一份 `BootAlloc`，接收方若从区间基址重新发页，会把 boot-shim 已经用作页表页的页再发一次。两条 UEFI 路径的 arena 由 UEFI `AllocatePages` 单独分配、不占 bump 池，因此没有"载荷页"要跳过；U-Boot shim 路径的 arena 由 `bump_alloc_pages` 从 U-Boot 可用内存中模块落点之后的区域另行分配（它与 `BootAlloc` 是两个独立游标，见 §4.2.1 的两个分配器说明）；其起点不低于 `bump_end`，因此在 1024 页 `boot_alloc_region()` 区间**之外**；arena 的 startup-object 身份随 startup 分区退场（§3.2.1），arena 的归属由下面的生命周期合同单独成立；这里的“same pool”指同一片 U-Boot 可用物理内存，不是同一个游标：shim 用 `bump_alloc_pages` 从模块落点之后发 arena，接收镜像的 `BootAlloc` 只续用页表子区间，两者游标独立。扣除记录没有单独排除它，而是按生命周期合同处理：解码是 arena 的最后一次读，VM 自由页在那之后才发布，因此这些帧可以重新发给 VM（§4.6 的 poison 测试钉住这条时序）。
- `in("x0") arena_pa`：arena 基址绑在固定的第一参数寄存器上，而跳转目标放在任意寄存器。代码注释给出了理由——若在 asm 块里写隐式 `mov x0, ...`，寄存器分配器可能把 `entry` 也分配到 `x0`，两条约束顺序不定。
- 接收侧由 `arch_boot_resume_v1` 先把六个分区直接解码进六个 `.bss` 落地区；随后 `resume_additive` 的 `store_kernel_info` 包装跳过字节拷贝（源与目标同址），但仍构造 `KernelInfo` 并写 `KERNEL_INFO` 槽；顶部一次性守卫使第二次调用 panic（§4.5），再只做 additive 阶段（接收壳的分派次序见 02 篇的 4.5 节，这里不重复）：

additive resume 的 Step 4 就是建立 Direct Map（02 篇 §3.6/§4.5 只确认它在跳转前完成；完整机制归独立内存管理主题）；本篇 §4.8 只保留启动期概念入口，这里只保留时序位置。`new_from_page` 的真实签名是 `new_from_page(root_page, channel: PteChannel)`：根的清零与后续 PTE 访问必须走调用方声明的写视图——bootstrap 建根用 `PteChannel::Identity`（Direct Map 尚未建立），运行期进程根用 `KernelDm`，VM 自有根用 `VmDm`。这个参数不是装饰：三个通道只是同一根的不同写入口。

riscv64 上是**直核自引导形态**的出生地：内核镜像自己就是引导体——在没有 U-Boot 与文件系统的 `-kernel` 场景里，入口是 [main.rs](os/kernel-image/src/main.rs) 按架构分道的 `rust_image_main`，riscv64 的实现是 [os/kernel-image/src/bootface.rs:fn bootface](os/kernel-image/src/bootface.rs)（aarch64 的对应面是 `bootface_a64.rs` 的 [os/kernel-image/src/bootface_a64.rs:fn bootface_a64](os/kernel-image/src/bootface_a64.rs)，只在该架构构建时编译），从设备树解析内存、按 `BootFileTable` 取模块——模块来源只有表这一条，表的**地址**只有 DTB `/chosen` 的 `opensbi,boot-file-table` 属性一条通道（仓库内六个脚本——`test-atf-riscv64`、`test-cmd-smoke-riscv64`、`test-kernel-image-riscv64-bootface`、`test-riscv64-boot-full`、`test-smp-aps-aarch64`、`test-smp-aps-riscv64`——都用 `fdtput` 注入表址）。

此前的备用 `a2` 参数通道在启动裁决中删除（仓内从未有生产者：QEMU/OpenSBI 只约定 `a0`/`a1`）；表址先过 `in_memmap_range` 再过魔数，失败即 halt。细节在 `bootface.rs` 的入口段，本篇不展开。

U-Boot shim 路径自建表、不经过此通道——它用自建表取件，把模块描述表（`BootModule`：name/start/len）与 memmap 等载荷序列化进 arena；`BootFileTable` 与模块字节留在物理内存；arena 交给接收镜像的 `arch_boot_resume_v1`；调 `arch_boot` 的是两个直核面。

U-Boot shim 路径落地后也补齐了**跨镜像跳转形态**的完整链：`riscv64-uboot-shim`（物理链接，VMA=LMA，自带 bootstrap 栈）吃下 U-Boot `bootelf -p` 的 `(extra_argc, extra_argv)` 参数通道，把内核 ELF 与 12 个引导模块准备成 `BootHandoffV1` arena，DTB 以 `PlatformDescSource` 指针随信封交付，交给配套特性 `fw-riscv64-uboot` 构建的 `kernel-image` 接收镜像走 `arch_boot_resume_v1`——接收侧与 aarch64 同构，复用同一个加性恢复序列，不重建根表。riscv64 的 `jump_to_kmain` 因此带一个执行位置探针：直核面仍在低地址恒等窗口里执行，medany 代码模型的 PC 相对 `la` 解析出的是装载地址，要加上镜像的链接↔装载偏移；接收侧已被 shim 跳到高半链接地址，`la` 解析的已是真值，偏移不得再加（两节分工：02 篇 §2.2 与 §2.4 讲 C 侧的两份 `pg_utils.o` 与 `pagedir`，本节讲 Rust 侧为何禁止重建活动根；不合并）——同一段 asm 用 `auipc` 读当前 PC 与 `kern_virt_base` 比较后分道。五条内存来源（两条 UEFI 链的分类结果、U-Boot shim、两个直核面）交付的形状统一为两张表，收敛点与各路径的产出方式见 §3.2；引导形态层本身不合并。

**两个另一做法各会撞什么**（两处）：

其一，aarch64 退回内联执行。内联时内核代码住在 PE 镜像的运行物理地址上（低半、`VA = PA`、在 TTBR0 覆盖范围内）。第一次 `switch_address_space` 会换 TTBR0 到进程页表并发 `tlbi vmalle1is`，内核自身的取指映射随之消失——现场证据（`elr`/`vbar` 钉在同一个低地址上）外包给 [rewrite-notes/01-stage-kernel/01-code-design.md](01-code-design.md)；本篇只登记这条指向，不自称独立可核。跨镜像形态把这个问题的根去掉：内核代码链接在高半（TTBR1），而 TTBR1 在上下文切换中不被替换。

其二，接收侧按"干净启动"重建 bootstrap 根（调 `Paging::new_from_page(root_page, channel)`）。该函数的第一件事是把 512 个根条目清零（`write_bytes(ptr, 0, 512)`），而此时这个根**正在被使用**——承载当前函数的那条指令所在的 L0 槽就在其中。清零本身不会立刻作废已缓存的 TLB 项——三个架构都不因改写页表而自动清 TLB——故障落在下一个**冷**取指上（TLB 回填或切换后的 kmain 入口取指）：之前靠 TLB 残留还能跑几条指令，这段"还能跑"的窗口让故障点与根因隔得更远，栈上多半连一条 panic 消息都来不及打印；"resume 面只做 additive 阶段"这条约束就是从这里来的。

**直核自引导在真板上的位置** `[ARCH: FW_PAYLOAD 直核形态（Minix3 无对应）]`。`FW_PAYLOAD` 直核形态的规范背景与真板意义见 §3.1 例外条款段（一句话版：固件打包下一级镜像直接跳 S 模式目标，QEMU `-kernel` 模拟同一时序）。三架构的落位并不对称：

| 架构 | 直核形态的位置 | 原因 |
|---|---|---|
| x86_64 | 无对应形态 | 平台规范强制 BIOS/UEFI 作为唯一引导面，没有"固件直接跳任意 payload"的规范形态 |
| aarch64 | 覆盖测试为主 | QEMU `-kernel` 是主力验证通道；真板启动一般仍经 UEFI/U-Boot |
| riscv64 | 测试与真板嵌入式并存 | `FW_PAYLOAD` 是规范形态，真板极简装机直接使用；`-kernel` 是它在 QEMU 的对应物 |

所以直核自引导是**辅助启动路径**，不是三架构的主线：主线是"独立 boot-shim + 独立内核镜像 + 交接载荷"（§3.1 的分工表；各路径的当前接线状态见 §3.1.1 的接线状态表）。这张矩阵同时解释了 `bootface`/`bootface_a64` 为什么保留而不作主产线——它们服务的是特定嵌入式形态与测试通道。

**启动路径计数的换算基准（本节末表）**。

> **术语对账**：本篇用多个不同维度描述同一组启动路径。**本表是全文启动路径计数的换算基准**；各节可以在服务上下文时复述成员名单，但跨节比较与换算是以本表为准，不另立计数。正文只以“五条生产路径”为主计数；其他计法只在各自引用的节里使用。
>
> **“生产路径”的判据**：当前源码里接线的完整启动路径，不等同于“主线部署形态”。五条生产路径 = 主线 3（两条 UEFI 链 + riscv64 U-Boot shim）+ 辅助/测试 2（riscv64 `bootface`、aarch64 `bootface_a64`）；直载测试链（U-Boot 直接装载 kernel-image、不经 shim 的测试通道，成员见 §5.4）不计入生产路径与“四条有门链的路径”，但在“三类链 6”与“真机门链 5”两类计数里出现。§3.1.1 的“测试通道”指用途，不否定它是一条接线路径。
>
| 计法 | 数量 | 成员 | 用在哪 |
|---|---|---|---|
| 形态 | 3 | 同镜像内调用（已退役的测试形态）/ 跨镜像跳转（三条 v1 路径）/ 直核自引导（两个直核路径）；直核自引导也在同一镜像内，但自带引导面并自己建根，与已退役的内联执行不同 | §3.6 |
| 生产路径（主计数） | 5 | 两条 UEFI 链 + U-Boot shim + riscv64 `bootface` + aarch64 `bootface_a64` | 正文、§3.1.1 |
| 协议段/交接面 | 4 | v1 发送面 / v1 接收面 / riscv64 自引导 / aarch64 direct-core；send/receive 是同三条 v1 路径的两端，不是四条路径 | 02 篇的 4.5 节 |
| 三类链 | 6 | UEFI 一族 2 条 + U-Boot 一族 2 条（shim 生产路径 + 直载测试链）+ 直核面 2 条；其中 5 条是生产路径，直载测试链不是 | §3.6 |
| 来源分组三组 | 3 | UEFI 组两条、U-Boot 组一条、直核组两条；与“五条生产路径”同成员，只是按取件来源切 | §3.2 |
| 架构×链五行 | 5 | 五条生产路径各一行 | 02 篇的 4.5 节 |
| 真机门链五条 | 5 | 按脚本集合，成员以 §5.4 的表格为唯一权威（本节不重复名单）；不含 aarch64 直核面 | §5.4 |
| 有启动门链的四条路径 | 4 | x86_64 UEFI、aarch64 UEFI、riscv64 U-Boot shim、riscv64 `bootface`；是“五条生产路径”去掉 aarch64 直核面，也是“五条真机门链”去掉直载测试链 | §5.1 |
>
> “产线”是链的别称，不单独计数。表里有三个 5：生产路径 5、架构×链五行 5、真机门链五条 5。生产路径 5 与后两个 5 的成员不同；后两个 5 之间也不同：架构×链五行含 aarch64 直核面、不含直载测试链，真机门链五条含直载测试链、不含 aarch64 直核面。§4.1 的阶段总览表只按 UEFI / 非 UEFI 两列讲阶段，不是独立计法。
### 3.7 所有权与校验门链（I3/I4）

I3 与 I4 在实现上是两条相邻的检查：**载荷先落到自己的存储，再发布；接收侧校验在消费（建表/映射/分配）之前完成**。发送侧的建根只依赖装载/分类门已经保证的报告，不在接收侧门链内（§5.1 的 I4 行）。

- “消费前”不等于“发布前”：直核面由 `arch_boot_finish` 先 `store_boot_report`、再进 `arch_boot_impl` 的 `boot_validate_and_prepare`；v1 接收面在 `resume_additive` 里先 `boot_validate_and_prepare`、后 `store_kernel_info`。
- 本节的“发布”指把落地后的 `KernelInfo` 写进 `KERNEL_INFO` 槽（此后 `kernel_info()` 可读）；“消费”指建表/映射/分配。VM 自由页的“发布”是另一件事（§4.6）。这两组路径的包装调用次序相反。
- v1 接收侧有两个容易同名的事件：六个分区在 `arch_boot_resume_v1` 里先解码进 `.bss` 落地区（发生在 `resume_additive` 的 additive 阶段之前）；`store_kernel_info` 是之后对同一组地址的包装调用（源与目标同址，跳过复制）。

因此“载荷先写进 store”对两族都成立；“store 与 boot_validate 次序相反”只指包装调用。

所有权按路径分：

- `BootStorage` 拥有 U-Boot shim 路径上的六类载荷；UEFI 路径只拥有五类（四个 `fill_*` 调用：`fill_map_tables` 一次提交两表；`fill_source_records` 在 U-Boot shim 与两个直核路径使用，UEFI 路径不走它）。
- 两个直核路径各拥有一份栈上的 `BootStorage`，六类载荷齐全（包括经 `fill_source_records` 写入的 source 记录）。
- UEFI 路径的 source 分区由两个阶段直写 wire：分类器先写 UEFI 记录；EBS 配对循环在 `authorize_and_copy` 返回 `OwnedDtb` 后调用 `resv_claims::capture` 生成 DTB `/reserved-memory`/MRB 记录，再经 `push_dtb_sources` 追加并二次 `finish_sources()`。storage 的 source 切片为空；strict 审计按 `authority` 过滤，因此这批 DTB 记录不计入 UEFI 权威的覆盖。
- `fill_modules`/`fill_platform`/`fill_param`/`fill_map_tables`/`fill_source_records` 各自在闭包返回时提交计数，族内半提交状态不可表示；跨族半提交（例如只填了 modules 未填 map）由接收侧的 `memmap`/模块/来源覆盖检查兜住。

`BootReport<'a>` 只是借用视图；跨镜像发送侧把它序列化进 wire，接收侧在自己的 `.bss` 重建切片。接收侧先把切片深拷进自己的 `.bss`，再构造唯一的 `KernelInfo`；`'static` 只由这些 `.bss` 落地区支撑，不从堆上“泄漏”出来。UEFI 路径的 source 记录由分类器与 DTB claims 两阶段直写 wire，不经过 `fill_source_records`；因此“第二次 fill 会 panic”只对实际走 `fill_*` 的路径成立。

校验的逐路径顺序（§4.4.1 的权威表）：

- 直核面：`validate_requiring_sources` → `validate_before_tables` → `check_boot_postconditions` → `store_boot_report` → `boot_validate_and_prepare` → `kmain` 的 strict `validate` 与 `check_boot_postconditions` 复核。
- v1 接收面：`validate_requiring_sources` → `check_boot_postconditions` → `resume_boot_pt_alloc` → `boot_validate_and_prepare`（在 `resume_additive` 内）→ `store_kernel_info` → `establish_boot_dm` → `jump_to_kmain` → `kmain` 的 strict `validate` 与 `check_boot_postconditions` 复核，不经过 `validate_before_tables`。

`check_boot_postconditions` 在 v10 之后只剩 `kern_virt_base > u32::MAX` 一条断言；镜像与模块、模块与模块的半开区间重叠在共享校验体 `validate_view` 里，三档都会跑。直核面的 `arch_boot_finish` 在 `store_boot_report` 之前另有一条可信链断言：记录非空时，`authority` 必须与至少一条记录的 `input_object` 相同；这把“声明”与“记录”在发布前绑在一起（§4.4.1 时间序表第 4 步）。

五类错误各有落点：缺来源记录 → `FreeSpanWithoutMemorySource`；权威与记录不匹配 → “declared RAM authority … has no source records”；重复提交 → 走 `fill_*` 的路径第二次调用 panic；半提交（写而未提交）在现行 API 中不可表示；跨镜像指针 → 接收侧读到零或 fault。

---

### 3.8 章末构件

#### 失败对照

把主线做反，有三种可观察的坏法：

- **发送侧只传指针**：`BootReport` 的切片指向 shim 的栈或 UEFI 池，接收侧跨镜像后读到零或 fault；这违反 I1。正确做法是接收侧先把切片深拷进自己的 `.bss`，再发布 `KernelInfo`。
- **接收侧不看 `authority`**：声明是 UEFI 快照、记录却来自 DTB，覆盖审计无法判断哪份记录该被采信；这违反 I2。正确做法是把 `authority` 放进 `KernelInfo`，让“图和它的声明”成为同一个值。
- **先消费再校验**：坏布局在第一次 `alloc_pt_page` 或第一次遍历内存图时才炸，现场离交接点隔着整个建根流程；这违反 I4。正确做法是门链先跑，失败停在可读的断言处。

另一个被否决的设计是把 boot-shim 与内核并成一个 UEFI 二进制：内核就得认识固件类型、把 `uefi` 拉进自己的依赖表，与“内核不依赖引导层”的单向边界冲突。所以 UEFI 形态被否决，直核形态只允许 `kernel-image` 反向依赖 boot-shim 的库函数，而不是依赖引导器产物。

## 4. 实现详解

实现分布在 `os/kernel/src/lib.rs` 与 `os/arch/src/`。读者不需要记住文件列表，只需知道：通用层只看见 `KernelInfo` 与 `BootReport<'_>`，架构层负责把固件数据变成它们。下面的片段是**示意与节选**，不是逐字源码；准确性以锚点指向的仓库代码为准。


```rust
// 节选，os/libs/minix-boot/src/boot_storage.rs:BootReport。
pub struct BootReport<'a> {
    pub memmap: &'a [MemoryRegion],
    pub reserved_regions: &'a [MemoryRegion],
    pub boot_modules: &'a [BootModule],
    pub platform_sources: &'a [PlatformDescSource],
    pub param_buf: &'a [u8],
    pub source_records: &'a [SourceRecord],
    // 没有 startup-object 片段：这些值都是内核从编译期常量重新推导的。
    pub kern_virt_base: VirBytes,
    pub kern_phys_base: PhysBytes,
    pub kern_size: u64,
}
```

这份真实定义比示意更清楚地展示 I1 的难点：发送视图里的字段全是**借用**，所以它的生命周期参数 `'a` 不能跨过交接。`source_records` 字段把 I2 变成数据而不是注释；`kern_*` 三个值存在，而 `user_sp`/`syscall_entry` 不存在，因为后者是纯重述——凡是能由编译期常量推导的，都不进入交接面。这一点修正了前一版示意的错误：接收侧不是简单地把借用变成拥有型结构，而是把发送视图序列化到 wire，再由接收侧在 arena 支撑下解码出 `'static` 切片。

### 4.1 入口与调用链

本章有六套容易相撞的编号，后文出现数字时先按这张表判断它属于哪一套：

| 编号 | 范围 | 是否时间序 |
|---|---|---|
| Step 0–4 | 内核建根：校验/注册、恒等映射、高半映射（2b/2c）、开分页、Direct Map（DM）覆盖 | 是 |
| 动作 1–9 | UEFI 链的九件事：分配根/bump、读 ELF/预订/拷贝/模块、平台源/参数、arena、写信封、ExitBootServices（EBS）分类、提交计数、报告复核、建根跳转 | 否，稳定标签 |
| 时间拍 1–10 | 九动作按真实执行序展开（动作 2 拆读/预订与拷贝/模块两段） | 是 |
| 防线 A–D | 模块装载的四道检查：A/B 守内核段、C 守模块、D 在接收侧 | 否，按对象分类 |
| Step 2b/2c | 高半设备别名 / 设备窗口页，是 Step 2 内部的两小步 | 是（Step 2 内） |
| D1–D5 | 不是第 2 章的编号族：§2.4 只有 `prot_init → env_get → init_clock → intr_init(0) → arch_init` 的固定顺序；本表保留旧称仅为防止误读 | 否 |

UEFI 入口是固件加载 `.efi` 后调用的那个函数（[os/boot-shim/src/main.rs:fn main](os/boot-shim/src/main.rs)）。它只做一件事：调用 `prepare_and_enter_kernel_image(boot_shim::BOOT_PT_BUMP_PAGES)`，把后续工作交给这个函数。后者返回 `!`，内部再分三段：

- **准备**：读内核 ELF 并预订其 LMA 跨度，分配根页表页与 bump 区，拷贝段与装载模块，定位平台源与参数，分配 arena 并序列化非内存图载荷。
- **退出固件服务**：配对循环里分类最终内存图并调 `ExitBootServices`。
- **交接**：提交分类计数，构造报告并复核，激活自举根，补运行期字段，跳独立镜像。

下面这张图标的是 x86_64 UEFI 一条路径的完整路标；每一步的失败落点在后文各节展开。

```text
// 示意（路标归并；source-symbol: prepare_and_enter_kernel_image），os/boot-shim/src/uefi_helpers.rs:fn prepare_and_enter_kernel_image。
UEFI 固件
  ├─ boot-shim .efi main
  │    └─ prepare_and_enter_kernel_image(BOOT_PT_BUMP_PAGES)
  │         ├─ 准备：读 kernel.elf + 12 模块；分配 root/bump/arena
  │         ├─ 退出固件服务：配对 GetMemoryMap/ExitBootServices
  │         └─ 交接：构造 BootReport；建根；开分页；enter_kernel_image_v1
  ├─ enter_kernel_image_v1：跳独立 kernel.elf 的高半入口
  ├─ arch_boot_resume_v1：解码六个分区进 .bss → strict 校验 → resume_additive
  └─ kmain：strict 与 postconditions 复核 → scheduler
```

失败落点：读文件失败在 shim 的 `read_required` panic；EBS 配对失败在配对循环重试或停机；结构校验失败在发送侧 `boot_validate_and_prepare` 或接收侧 `resume_additive` 的断言；建根与开分页失败在 `build_bootstrap_root_and_enable` 的 halt；`kmain` 的 strict 门失败在进入 scheduler 之前 panic。直核路径把“跳 kernel.elf”换成“同镜像直接调 `arch_boot`”。

Step 0–4 在本章立住：Step 0 是校验与分配器注册检查（`boot_alloc_region()` 为 `None` 即停机，没有从内存图切一段作兜底的路径）；Step 1 恒等映射；Step 2 内核高半映射（2b 高半设备别名、2c 设备窗口页）；Step 3 开分页；Step 4 DM 覆盖（概念入口见 §4.8）。收敛点按路径分两个：直核家族收敛在 `arch_boot_finish`，跨镜像三路径经 `arch_boot_resume_v1` 汇入 `resume_additive`。

两条固件路径只留四行对照——差异在“谁取件、谁建根”，不在载荷形状：

| 阶段 | UEFI 路径 | 非 UEFI 路径 |
|---|---|---|
| 谁在跑引导面 | 固件直接调 boot-shim 的 `.efi` 入口 | 直核面：内核镜像自带的引导面；U-Boot shim：独立可执行体 |
| 读内核与模块 | boot-shim 自己读：`SimpleFileSystem` 加 12 项 `MODULE_NAMES` | 直核：从 DTB 解内存、从表或 DTB 取模块；U-Boot shim 由自己的文件表取件 |
| 内存与参数准备 | 两条 UEFI 产线共用 `prepare_and_enter_kernel_image`：八页 arena、配对循环、分类结果写 wire 与 `BootStorage`（source 分区只写 wire） | 直核共用 DTB 解析实现；U-Boot shim 走 v1 序列化；参数由各路径参数源经同一 normalizer 产出 |
| 退出固件服务与进入内核 | 配对循环里用 raw `ExitBootServices`；建根、补字段、跳独立镜像 | 无此步骤；直核面镜像自身建表并进 `arch_boot`，U-Boot shim 建根后接收镜像进 `arch_boot_resume_v1` |

入口本身只有一行转交：

```rust
// 节选（注释删节），os/boot-shim/src/main.rs:fn main。
#[entry]
fn main() -> Status {
    boot_shim::uefi_helpers::prepare_and_enter_kernel_image(boot_shim::BOOT_PT_BUMP_PAGES)
}
```

`BOOT_PT_BUMP_PAGES` 是**页表页预算**（常量值 1024，即 4 MiB；两个直核面另用 `PT_BUMP_PAGES = 256`）。预算是上限而不是用量：

- 跨镜像路径要建恒等映射、内核高半映射、Direct Map 覆盖、引导身份窗口的逐页拆解（只拆 ELF 段页与 64 MiB VM heap 窗口）以及 arena 之后的页表链，全部从同一个 bump 池取页；两个直核面的覆盖量级更小，1 MiB 够用。两者没有共享常量，因为它们描述的不是同一个上界。
- 实际消耗由 `boot_alloc_used_bytes()` 在交接时记为 `kernel_allocated_dynamic`（[os/kernel/src/vm_handoff.rs:fn build_vm_handoff](os/kernel/src/vm_handoff.rs)），不靠预算反推。
- 未用部分不退回：VM 交接按 `boot_alloc_region()` 把整段扣除。UEFI 路径下 bump 区不在 conventional 列表里，这条扣除对 free list 是空操作；扣整段防的是自引导等路径把 bump 区记进清单的情形。

### 4.2 UEFI 路径：九个动作与产出归属

两条 UEFI 产线（x86_64 与 aarch64）共用同一个入口（[os/boot-shim/src/uefi_helpers.rs:fn prepare_and_enter_kernel_image](os/boot-shim/src/uefi_helpers.rs)）。U-Boot 路径的入口是 `opensbi_helpers::prepare_boot`，两条入口不共享函数；取件共用 `FileLoader` trait（两个实现分别走 `SimpleFileSystem` 与 `BootFileTable`）。端到端路标以 §4.1 的图为准。

```text
// 示意（结构骨架，不是可编译代码；完整函数见锚点），os/boot-shim/src/uefi_helpers.rs:fn prepare_and_enter_kernel_image。
prepare_and_enter_kernel_image
  ├─ 读 kernel.elf → 预订 LMA 跨度
  ├─ 分配 root/bump → 拷贝段与模块 → 平台源/参数 → arena
  ├─ 配对循环：GetMemoryMap → 分类 → ExitBootServices
  └─ 提交计数 → 构造并复核报告 → 建根 → 跳独立镜像
```

两条与省略段有关的时序边界值得交代：配对循环体内另有一处 DTB 头 preflight，发生在首次 `GetMemoryMap` 之后、`ExitBootServices` 之前；`authorize_and_copy` 也在最后一次 `GetMemoryMap` 之后、`ExitBootServices` 之前执行。EBS 之后不写 startup 对象分区——wire 里没有这个分区，唯一会读它的“内核跨度被覆盖”严格门直接由内存表回答——因此动作 6 之后直接进入动作 7。

#### 4.2.1 九个动作与每步的约束

动作 ID 只是稳定标签，不承担顺序语义。下表按时间拍列出真实执行序；动作 2 拆成“读/预订”与“拷贝/模块”两段，所以 10 拍对应 9 个动作。

| 时间拍 | 动作 ID | 做什么 |
|---|---|---|
| 1 | 2（读/预订） | 读 `kernel.elf`，预订 LMA 跨度 |
| 2 | 1 | 分配 root 页表页与 bump 区，`init_boot_pt_alloc` |
| 3 | 2（拷贝/模块） | 拷贝 ELF 段，加载 12 个模块 |
| 4 | 3 | 定位平台描述符来源，归一化 `param_buf` |
| 5 | 4 | 分配八页 arena |
| 6 | 5 | 从 `BootStorage` 写信封、模块、平台源、参数（非内存图载荷） |
| 7 | 6 | `GetMemoryMap`、分类、写 source 记录，再用同一 MapKey 调 `ExitBootServices` |
| 8 | 7 | 提交 `MapCounts` 与两张内存表 |
| 9 | 8 | 构造 `BootReport`，复核 root/bump/arena 不在 conventional 列表 |
| 10 | 9 | 建根、开分页、补运行期字段、跳转 |

按动作 ID 的约束（非时序）：

| 动作 | 时间序 | 约束 |
|---|---|---|
| 1 | 2 | root/bump 必须在 DM 可达上界之下；两个 `BootAlloc` 实例不共享游标；排在 ELF 预订之后，避免自举页落进镜像的拷贝目标 |
| 2 | 1/3 | 读 ELF 与预订在 EBS 之前（依赖 `SimpleFileSystem`）；拷贝段与装模块在动作 1 之后 |
| 3 | 4 | 平台描述符来源必须在 EBS 之前（依赖 Configuration Table 与 `LoadOptions`） |
| 4 | 5 | 八页 arena 整段落在恒等/DM 可达界之下；接收方经恒等窗口读它 |
| 5 | 6 | `Serializer::new` 先零化整个 arena；信封的标量字段此时定稿，载荷切片借用 storage |
| 6 | 7 | 循环内先 `GetMemoryMap`、再分类、再用同一 MapKey 调 raw `ExitBootServices`；重试前 `reset_map_partitions` 清掉旧 wire 条目（`MapKey` 的定义见本节末） |
| 7 | 8 | `fill_map_tables` 闭包返回计数时两表与计数同一步提交 |
| 8 | 9 | 断言消费动作 7 的 storage 视图；失败即裸串口打印后停机；报告生命周期绑定 storage |
| 9 | 10 | 建根返回之后到跳转之前不再从 UEFI 分配；`patch_runtime_fields_in` 不分配、也不零化 arena |

**MapKey 是什么**：UEFI 给每次 `GetMemoryMap` 的结果发一个标识符；此后任何改变内存图的操作都会使旧 key 失效。`ExitBootServices` 要求调用方传入最后一次 `GetMemoryMap` 的 key，固件用它确认调用者看到的内存图与它记录的一致；不一致就以 `EFI_INVALID_PARAMETER` 拒绝，调用方重取内存图、重新分类、再试。这就是分类必须与退出共用一个循环的原因：两者必须读同一份快照。

配对循环的失败面按状态码分派：`BUFFER_TOO_SMALL` 只在第一次 EBS 之前允许扩容缓冲；`EFI_INVALID_PARAMETER` 允许重分类一次；其他状态立即失败。总尝试次数用尽或复用缓冲仍不足时 fail-closed，不沿用旧分类结果。

动作 2 的“读/预订 → 拷贝/模块”顺序展开为三条：

- 读 ELF → `reserve_kernel_span` 用 `AllocateAddress` 把 `[kern_phys_base, +kern_size)` 整段预订为 `LOADER_DATA`（失败即 halt）→ `record_kernel_span` 在拷贝之前记下跨度 → 段拷进已预订的 LMA → 装模块。
- ELF 读入的 `Vec` 是更早的一笔 UEFI 池分配，无法排到预订之前——布局要读完字节才知道；若它落进跨度，`AllocateAddress` 拒绝并停机，不会静默重叠。
- 因此固件此后发出的任何页（模块、arena、池缓冲）都不可能在镜像跨度内，root/bump 也不可能落在镜像的拷贝目标之下；`alloc_module_pages` 的拒绝逻辑与 root/bump/模块的复查保留为第二道防线。

#### 4.2.2 描述符分类：五步判定与两道内联闸

分类不是“类型标签加 RAM 顶两遍扫描”，而是与 [os/boot-shim/src/ebs_map.rs:fn adjudicate](os/boot-shim/src/ebs_map.rs) 源码注释逐行对应的五步加两道内联闸（[os/boot-shim/src/ebs_map.rs:fn classify](os/boot-shim/src/ebs_map.rs) 负责整图）：

判据里有几个令牌要先立住：`LAST_KNOWN` 是 `UNACCEPTED`（15），类型大于它落 `UnknownType`；`AMBIGUOUS` 是两套官方文本对同一位置命名冲突的位（`WRITE_PROTECT`/`READ_PROTECT`/`EXECUTE_PROTECT`/`NON_VOLATILE`/`MORE_RELIABLE`），任一置位即拒绝；`PROFILE_ONLY` 是只存在于某一固件编码的位（`READ_ONLY`/`SPECIAL_PURPOSE`/`CPU_CRYPTO`）；`TYPE_INDEPENDENT` 是 `RUNTIME | NON_VOLATILE | SPECIAL_PURPOSE`。当前只有 `RUNTIME` 能到达判定步 4——另两位在步 1 已被拦下。

| 步 | 判据 | 命中 | 未命中 |
|---|---|---|---|
| 判定步 1 | 类型 ≤ `LAST_KNOWN`、属性只有 `KNOWN` 位、无 ISA 掩码 | 继续 | 报错（`UnknownType`/`AmbiguousAttribute`/`ProfileAttribute`/`UnknownAttribute`/`IsaAttributes`） |
| 判定步 2 | 类型 ∈ {`UNACCEPTED`, `PAL_CODE`} | `RefuseToBoot`（先于后续一切） | 继续 |
| 内联闸 | `checked_shape`：描述符结构可表示 | 继续 | 报错 |
| 判定步 3 | `RESERVED`/`UNUSABLE` → `Excluded`；`MMIO`/`MMIO_PORT_SPACE` → `DevicePath` | 定档返回（先于属性判定） | 继续 |
| 内联闸 | `checked_len`：`start + len ≤ pa_limit` | 继续 | `OutOfPhysRange` |
| 判定步 4 | 属性含 `TYPE_INDEPENDENT` | `Side` | 继续 |
| 判定步 5 | `WRITE_BACK == 0` → `Side`；否则按类型表：`CONVENTIONAL` 可分配，`LOADER_*`/`BOOT_SERVICES_*`/`ACPI_RECLAIM` → `ReservedMapped`，其余 → `Side` | 定档返回 | 类型表兜底 |

两道内联闸的覆盖范围不同：`checked_shape` 在判定步 2 之后、判定步 3 之前，所有未被步 2 拒绝的描述符（含 `Excluded`/`DevicePath`）都经过它；`checked_len` 在判定步 3 之后，而步 3 命中者已经定档返回，所以 `Excluded` 与 `DevicePath` 不经过 `checked_len`。整图级拒绝不属于单条五步：`classify` 还会拒绝同一地址域的描述符两两重叠（`OverlapsDescriptor`）以及四类容量上限（`WIRE_MEMMAP_CAP`、`WIRE_RESERVED_CAP`、`WIRE_SOURCES_CAP`、`side_cap`），命中即整张图 fail-closed。

三个手算例子覆盖三种出口：

| 例 | 输入 | 判定 | 落点 |
|---|---|---|---|
| 1 | `RESERVED` + `WRITE_BACK=0` | 步 2 不中 → 形状过 → 步 3 命中 `Excluded` | `Excluded`；步 5 永远看不到它——类型强制档位先于属性 |
| 2 | `LOADER_DATA` + `WRITE_BACK` + `RUNTIME` | 步 1 过 → 步 2 不中 → 形状过 → 步 3 不中 → 范围过 → 步 4 命中 | `Side`（属性独立档先于类型表） |
| 3 | `CONVENTIONAL`，起址 `pa_limit - 0x1000`，页数 2 | 步 1 过 → 步 2 不中 → 形状过 → 步 3 不中 → `checked_len` 命中 | 整张图作废（`OutOfPhysRange`） |

`Excluded`、`Side` 与 `DevicePath` 都不进 free list，也不进 `reserved_regions`：它们是固件声明“不要分配 / 不是内存 / 带独立语义”的区间，交给内核只会让它在 4 KiB 粒度下错误地恒等映射设备窗口，或把保留段当空闲内存。测试内核调用 [os/boot-shim/src/uefi_helpers.rs:fn build_memmaps](os/boot-shim/src/uefi_helpers.rs) 时的诊断输出是 `boot-shim: memmaps conv=… reserved=… unmapped=…`（空表时打印 `(empty map)`）；其中 `unmapped` 是 `Side` 档的条数，`Excluded` 与 `DevicePath` 不计数。

另有一条与分流正交的界：凡到达 `checked_len` 的描述符（含 `Side`）都必须让整段落在页表可表达的物理地址上限 `pa_limit` 内，越界即整张图作废，不做截断。`pa_limit` 是页表地址宽度，不是 RAM 顶。`AllocateType::MaxAddress(limit)` 的语义是“分配出来的末字节不超过 `limit`”，所以传“最后一个可接受的字节”即 `bound - 1` 就足够。这个界是 `min(BOOT_IDENTITY_MAP_END, VM DM 窗口的物理上界)`（`BOOT_IDENTITY_MAP_END = 0x1_0000_0000`，定义在 `os/arch/src/lib.rs`）：bump 池与 arena 既要能被恒等写通道写到，又要能被 VM 的 Direct Map 窗口表示。

```rust
// 节选（文档注释删节），os/boot-shim/src/uefi_helpers.rs:fn bootstrap_alloc_limit。
fn bootstrap_alloc_limit() -> u64 {
    boot_dm_admissible_end()
        .checked_sub(1)
        .expect("DM-admissible bound must sit above address zero")
}
```

### 4.3 两种文件来源共用的取件函数

本节的 A/B/C/D 是装载防线；第 2 章不存在 D1–D5 编号族，只有 §2.4 的固定初始化顺序（见 §3.1 的标签对照表）。三条 v1 发送路径（两条 UEFI 链加 U-Boot shim）的模块顺序没有编译期检查，只能靠装载顺序、运行期断言与测试兜住；两个直核路径另有运行期 `place_modules` 的 basename 核对；编译期常量只核对池自身（截断/NUL）。四道防线：

- **A**：每个段的文件字节区间与该段及所有段的目标 LMA 区间不相交。
- **B**：各段的目标 LMA 区间两两不相交。
- **C**：模块区间不落进内核物理跨度。两条 UEFI 路径用 `alloc_module_pages` 拷贝前拒绝加 `assert_modules_clear_of_kernel` 装载后复查；U-Boot shim 路径用编译期 `KERNEL_MAX_LMA_END <= MODULE_REGION_BASE` 与 root/bump 复查。
- **D**：接收侧重查同一对关系并追加模块对模块，落点是 `KernelInfo::validate_requiring_sources` 的两段断言。内核跨度那段与 C 故意重复，因为接收侧不能信任发送侧已查。

文件字节区间彼此之间的重叠不查——只读拷贝无害。任一条命中即 halt。

名字表只有一份权威表与两个派生视图：

```rust
// 节选（数组元素与派生视图的重复项省略），os/libs/minix-boot/src/kernel_info.rs:const BOOT_MODULE_IDENTITIES。
pub const BOOT_MODULE_IDENTITIES: [BootModuleIdentity; NR_BOOT_MODULES] = [
    BootModuleIdentity { name: "ds", proc_nr: ProcNr(6) },
    ...
];
pub const MODULE_NAMES: [&str; NR_BOOT_MODULES] = [
pub const BOOT_MODULE_PROC_NRS: [ProcNr; NR_BOOT_MODULES] = [
```

- 名字表有 12 项，`NR_BOOT_MODULES = 12` 与表同住 `minix-boot`；boot-shim 与内核的 strict 门读同一份常量。12 等于 C `boot_image` 表的用户态段长度：少一项会有服务器没有启动名，多一项则没有对应的进程号可绑。
- 顺序按 C 的 boot image 表排列：`ds, rs, pm, sched, vfs, memory, tty, mib, vm, pfs, mfs, init`。
- **位置不是进程号**。内核把第 `i` 个模块绑定到 `BOOT_MODULE_PROC_NRS[i]`，数字来自 `com.h`——例如 `ds` 在位置 0，进程号是 6。这一行注解是顺序契约的一部分。

装载循环的代表行如下（[os/boot-shim/src/loader.rs:fn load_boot_modules_into](os/boot-shim/src/loader.rs)）：

```rust
// 节选（循环与页数计算的代表行），os/boot-shim/src/loader.rs:fn load_boot_modules_into。
for (slot, &name) in out.iter_mut().zip(MODULE_NAMES.iter()) {
    let used = elf_file_end(data).unwrap_or(data.len());
    let num_pages = (data.len() + 4095) / 4096;
    core::ptr::write_bytes(dest.add(data.len()), 0, remaining);
    *slot = BootModule {
```

四处具体事实：

- `num_pages = (data.len() + 4095) / 4096` 是向上取整到页的标准形：`x/4096` 向下取整，先加 `4096-1` 才让任何非零余数进位。写 4096 会在长度恰为整页时多要一页，写小了则只有部分余数能进位；4095 是让“任何非零余数都进位”成立的最小加数。
- 分配出来的页里，`data.len()` 之后的余量被显式清零，保证同一页内的对齐空洞是确定值，而不是上一轮使用留下的内容。
- `BootModule.len` 记录的是修剪后的运行期文件长度（最后 PT_LOAD 的文件尾），不是页数，也不是盘上整份文件字节数。消费者按 `[start, start+len)` 计算占用区间。
- 缺件是 panic 而不是 `continue`。错误消息里带着模块名、路径与总数，落点在 boot-shim 侧；若改为静默跳过，错误会推迟到内核侧：`validate` 只查 `boot_modules` 非空，按位置绑定会静默少初始化几个进程，现场没有缺失的名字。

U-Boot 路径的 `FileLoader` 是查表，匹配条件把“路径必须 NUL 结尾”写进了等式：

```rust
// 节选（长度守卫省略），os/boot-shim/src/opensbi_helpers.rs:fn entry_path_eq。
fn entry_path_eq(entry: &BootFileEntry, path: &str) -> bool {
    let bytes = path.as_bytes();
    ...
    entry.path[..bytes.len()] == *bytes && entry.path[bytes.len()] == 0
}
```

表由 [os/boot-shim/src/uboot_main.rs:fn build_shim_table](os/boot-shim/src/uboot_main.rs) 在 shim 的 `.bss` 内构建：写入路径字节加一个终止 NUL，字段其余字节由零初值保证，路径超界由构建时的两条 assert 当场拦下。因此 `entry_path_eq` 的 NUL 条件是构建器与查表器之间的契约；构建器若写坏路径，`find` 返回 `None`，随后 `read_required` 报“找不到内核”。`BootFileTable::valid_entries` 把 `entry_count` 夹到容量上限，一个写坏的 `entry_count` 只会让多余条目被忽略，不会越界读。

**若把 `MODULE_NAMES` 里 `tty` 与 `mib` 两项互换会怎样**：三条 v1 发送路径的装载会全部成功，数组长度不变，strict 门的按位置核名也只会看到“每个位置都有名字”。两个直核路径不同：`place_modules` 在装载时按 `NAME_POOL` 逐槽核对 `BootFileTable` 条目的 basename，互换会当场打印 “path basename mismatches contract order” 并停机；编译期常量只核对池自身（截断/NUL），拦不住顺序互换。反事实只对三条 v1 路径成立。位置 6 上的 `BootModule` 记的是 `mib` 的镜像与名字，内核按位置把它绑到 `tty` 的进程号上；位置 7 上则是 `tty` 的镜像，被绑到 `mib`。启动仍能走到 `kmain`，症状出现在第一次对 `tty` 或 `mib` 发系统调用时——表现为“服务没有响应”或“收到协议外的回复”，与“装载时顺序错了”之间隔着整个启动流程。

### 4.4 五条路径的 `BootReport<'_>` 发送视图与接收侧 `KernelInfo` 构造

五条生产路径（两条 UEFI 链、U-Boot shim、两个直核面）在数据形状上收敛：发送侧都只构造 `BootReport<'_>`——两个直核面直接借用栈上的 `BootStorage`，三条 v1 路径把它序列化进 arena 协议；接收侧统一走 `land_and_store`：两个直核路径经 `store_boot_report`，三条 v1 路径经 `arch_boot_resume_v1` 解码后由 `store_kernel_info` 包装。两条路径都先把切片深拷进内核 `.bss`，再生成唯一的 `KernelInfo`。发送侧不构造 `KernelInfo`。每条路径仍各自产出自己的两张表，共享的是形状而不是一个构造函数。

直核路径的公共尾巴只有五行（[os/kernel/src/lib.rs:fn arch_boot_finish](os/kernel/src/lib.rs)）：

```rust
// 节选（诊断注册与注释删节），os/kernel/src/lib.rs:fn arch_boot_finish。
report.validate_before_tables();
report.check_boot_postconditions();
let kinfo = store_boot_report(report, authority);
arch_boot_impl::<A>(kinfo, root_page);
unsafe { H::jump_to_kmain(kinfo) }
```

发送视图与接收视图共用同一个只读视图 [os/libs/minix-boot/src/kernel_info.rs:trait KernelInfoView](os/libs/minix-boot/src/kernel_info.rs)，九个访问器覆盖 `memmap`、`reserved_regions`、`boot_modules`、`platform_sources`、`param_buf`、`source_records` 与三个镜像跨度字段；`KernelInfo` 与 `BootReport<'_>` 都实现它，两份形式因此不能漂移。

| 字段 | 谁填 / 值从哪来 |
|---|---|
| `memmap` | 发送侧五条路径都填；UEFI 用配对循环最后一次成功 `GetMemoryMap` 的 conventional 列表，U-Boot 走 `argv[0]`，riscv64 直核走 `a1`，aarch64 直核读固定 `DTB_PA` |
| `reserved_regions` | UEFI 用 `ReservedMapped` 列表（`Excluded`/`DevicePath`/`Side` 不进）；U-Boot 与 riscv64 直核用 DTB 以 `KERN_PHYS_BASE` 裁剪的保留段；aarch64 直核 `fw_end = 0` |
| 三个镜像跨度字段 | 装载函数由各 PT_LOAD 段的 `min(vaddr)`/`min(paddr)`/`max(paddr+memsz)-min(paddr)` 算出；装载器另断言 `e_entry == min(vaddr)` |
| `boot_modules` | 按 `MODULE_NAMES` 顺序的 12 项 |
| `source_records` | U-Boot shim 与两个直核路径填 `BootReport`；两条 UEFI 路径由分类器直写 wire（storage 切片为空）；接收侧按路径落 `.bss` |
| `authority` | 直核面 `store_boot_report` 传 `RamAuthority::DTB`；v1 接收侧从 wire 解码（UEFI 发送侧传 `InputObjectId::UefiMemoryMap`，解码为 `RamAuthority::UEFI`） |
| `platform_sources` | UEFI：Configuration Table 扫描结果（DTB/RSDP，带 `len`）；OpenSBI：`[DTB]` 或空；直核面：DTB |
| `param_buf` | 各路径 normalizer 输出：UEFI 读 `LoadOptions`，OpenSBI 与直核读 DTB `/chosen/bootargs` |
| v10 起不再是字段 | `user_sp` 取 `minix_types::USER_STACK_TOP`；`kern_stack_top` 由 `kern_virt_base + kern_size` 派生；`syscall_entry` 取各架构的 `syscall_entry_va()` |

`kern_stack_top` 有三条语义。**两个对象**：`kern_stack_top` 是镜像尾（Rust 链接脚本 `.bss` 末尾 `ALIGN(0x200000)` 收口后的地址），与 C 的 `_kern_size` 不可混用；`kernel_boot_stack_top` 是 64 KiB 引导栈数组自身的顶，定在收口之前，两者相差 0 到 2 MiB 减 16。**收口填充**：`jump_to_kmain` 把 sp 置到镜像尾，栈向下生长先穿过这段填充；填充属于末段 memsz，已映射可写。**清零语义**：只对跨镜像路径成立——两个直核面的 `_start` 只清到 `__bss_end`，栈是先写后读，安全性不依赖清零。

分配器与布局门在 `boot_validate_and_prepare`（[os/kernel/src/lib.rs:fn boot_validate_and_prepare](os/kernel/src/lib.rs)）；它在各路径上的执行位置不同，完整次序见 §4.4.1：

```rust
// 节选（校验段；诊断宏与窗口检查删节），os/kernel/src/lib.rs:fn boot_validate_and_prepare。
assert!(ks > 0, "arch_boot: kern_size must be > 0");
assert!(
    kp.is_multiple_of(0x1000),
    "arch_boot: kern_phys_base must be page-aligned"
);
require_boot_region::<A>(boot_alloc::boot_alloc_region());
```

校验按防线层次组织，不是所有路径共用一条执行序：

1. `boot_validate_and_prepare`（建表前）：`ks > 0`、两个基址页对齐、`kern_stack_top` 16 字节对齐、boot bump 区间已注册（`boot_alloc_region()` 非 `None`，否则停机）、页大小能力（`detect_boot_page_support`）。`pt_alloc` 由本函数按 `is_registered()` 守卫注册，不是 fail-closed。物理上限不在这里查——窗口表由调用方随后组装，组装完调 `BootWindows::check(phys_addr_limit)` 逐窗比较 `end <= phys_addr_limit`，并把返回的 `CheckedWindows` 交给建根函数。
2. `validate_before_tables`（建表前门）：`kern_size != 0`、`memmap` 非空、`param_buf.len() <= 1024`。它不查 `boot_modules` 非空（QEMU 测试内核合法携带空模块表）。共享校验体还检查 `platform_sources` 的空址、kind、溢出、两表升序与两两不相交等，完整清单以源码为准。
3. `check_boot_postconditions`：v10 之后只剩一条可被剩余字段证伪的关系——`kern_virt_base > u32::MAX`（4 GiB 门，不是各架构的用户/内核分界，而是“内核不能在 4 GiB 以下”的保守下界）。
4. `KernelInfo::validate_requiring_sources`（`kmain` 入口）与生产路径的 strict 变体：复核非地址不变量、检查生产内核的 `boot_modules` 非空、按 `authority` 要求 `source_records` 覆盖投影内存图，并要求内核物理跨度落在某条 `memmap` 或 `reserved_regions` 区间内。

窗口类型的边界规则：裸 `(u64, u64)` 只允许出现在固件与分配器边界——`boot_alloc_region()` 的返回值、U-Boot 主函数把 bump 拆成两个数交给 `init_boot_pt_alloc` 的那一处；进入内核内部一律 `PhysRange`。`BootWindows::push` 是转换点，`PhysRange::new` 拒绝反向区间，`push` 自己拒绝空区间，两条负控都有宿主测试。

#### 4.4.1 门链与逐路径执行序

路径间实际执行序不同。直核面是 strict（`validate_requiring_sources`，两个 `bootface` 在调 `arch_boot` 之前显式调用）→ 建表前门（`validate_before_tables`）→ postconditions → `store_boot_report` → `boot_validate_and_prepare` → `kmain` 的 strict 与 postconditions 复核。

v1 接收面是 strict → postconditions → `resume_boot_pt_alloc` → `boot_validate_and_prepare` → … → `store_kernel_info` → `kmain` 的 strict 与 postconditions 复核，且不经过建表前门（`resume_additive` 体内没有 `validate_before_tables`）。接收面的 postconditions 有可见调用点：`arch_boot_resume_v1` 在 `kinfo.validate_requiring_sources()` 之后、`resume_boot_pt_alloc` 之前调用 `kinfo.check_boot_postconditions()`。v1 发送侧不在表内：它在建根前只跑 `boot_validate_and_prepare`，不跑建表前门与 strict。

| 时间序 | 直核面 | v1 接收面 | 最终入口 |
|---|---|---|---|
| 1 | `run_self_boot` 在 `arch_boot` 前调 strict | `arch_boot_resume_v1` 解码后、`resume_boot_pt_alloc` 前调 strict | — |
| 2 | `arch_boot_finish` 的建表前门 | 不经过 | — |
| 3 | `arch_boot_finish` 的 postconditions | 解码后、建表前的 postconditions | — |
| 4 | `store_boot_report` 完整落一次 | `resume_boot_pt_alloc` | — |
| 5 | `arch_boot_impl` 开头的 boot_validate | `resume_additive` 内的 boot_validate | — |
| 6 | `jump_to_kmain` | `store_kernel_info` 同址跳过字节拷贝 → `jump_to_kmain` | strict 与 postconditions 复核 |

按门列出各校验点挡的 bug 类（同名项在不同门重复挡是故意冗余）：

| 门 | 校验点 | 挡的 bug |
|---|---|---|
| `boot_validate_and_prepare` | `ks > 0`、两基址页对齐、`kern_stack_top` 16 字节对齐、bump 区间已注册、页大小能力 | 镜像没装成功却继续、布局常量写错、ABI 栈对齐、分配器未注册、页大小能力缺失 |
| 窗口组装后 | 每窗 `end <= phys_addr_limit`，建根只收 `CheckedWindows` | 某个引导窗口越过平台物理上限（启动最早、最难归因） |
| `validate_before_tables` | `kern_size != 0`、`memmap` 非空、`param_buf.len() <= 1024` | `kmain` 之前拿到空镜像、内存图丢失、参数超过 C 的固定容量 |
| `check_boot_postconditions` | `kern_virt_base > u32::MAX` | 内核镜像落进 4 GiB 以下 |
| `validate_requiring_sources`（生产路径 strict 与 `kmain` 入口） | 复核非地址不变量、`boot_modules` 非空、`source_records` 按 `authority` 覆盖、内核跨度落在某条记录内 | 生产者漏写 provenance、声明了没有记录的权威、内核跨度无人解释 |
| 共享校验体（建表前门、`kmain` 入口与生产路径 strict 三处都跑） | 两表互不相交；内核与模块、模块与模块按半开区间不重叠（相切放行，加法用 `checked_add`）；按 `MODULE_NAMES` 位置核对模块名 | 保留区被当空闲页发出、跨二进制载荷踩到别人身上、伪造模块名 |
| 规划期（不是门） | `plan_kernel_mapping` 的首选/回退选择 | 镜像跨距不满足回退尺寸对齐时，规划阶段给出可读错误 |

### 4.5 `store_boot_report`/`store_kernel_info` 的六个落地区

`arch_boot_finish` 在前置门之后把发送侧 `BootReport<'_>` 深拷进内核自己的 `.bss`（[os/kernel/src/lib.rs:fn store_boot_report](os/kernel/src/lib.rs) → [os/kernel/src/lib.rs:fn land_and_store](os/kernel/src/lib.rs)），然后只使用这份副本；v1 接收面的 `resume_additive` 仍走 [os/kernel/src/lib.rs:fn store_kernel_info](os/kernel/src/lib.rs) 包装。装载形状只有三行代表：

```rust
// 节选（一次性守卫与其余五个切片省略），os/kernel/src/lib.rs:fn land_and_store。
let store = &mut *crate::globals::RESERVED_REGION_STORE.get();
let src = view.reserved_regions();
land_slice(src, store, "reserved_regions");
```

六个落地区、一个名字存储池、一行 `KernelInfo.memmap` 切片视图与两个 `VmBootHandoff` 交接字段如下。这张表是全文交接容量的唯一权威：

| 落地区 / 交接字段 | 容量常量 | 值 | 溢出行为 |
|---|---|---|---|
| `RESERVED_REGION_STORE` | `RESERVED_REGION_STORE_LEN` | 256 | panic |
| `MEMMAP_REGION_STORE` | `MEMMAP_REGION_STORE_LEN` | 128（C `MAXMEMMAP=40` 提额） | panic |
| `BOOT_MODULE_STORE` | `minix_boot::NR_BOOT_MODULES` | 12 | panic |
| `PLATFORM_SOURCE_STORE` | `PLATFORM_SOURCE_STORE_LEN` | 4（真实上限 2 × 有意余量） | panic |
| `PARAM_BUF_STORE` | `PARAM_BUF_STORE_LEN` | 1024（C 的 `MULTIBOOT_PARAM_BUF_SIZE`） | panic（先清零再复制） |
| `SOURCE_RECORD_STORE` | `SOURCE_RECORD_STORE_LEN` | 296 条记录（`WIRE_SOURCES_CAP`；每条 72 B）。发送侧 `BootStorage` 的 source 槽是 40，超过 fail-closed | panic |
| `BOOT_MODULE_NAME_STORE` | `BOOT_MODULE_NAME_LEN` | 16（每槽） | 截断，不 panic；两条路径的截断点不同 |
| `KernelInfo.memmap` | 无独立容量 | 长度 = `MEMMAP_REGION_STORE` 已提交条数 | 不适用（切片） |
| `VmBootHandoff.free_regions` | `VM_BOOT_HANDOFF_MAX_REGIONS` | 64 | 交接前容量断言 panic（fail-closed） |
| `VmBootHandoff.deducted` | `VM_BOOT_HANDOFF_MAX_DEDUCTED` | 47（3 条固定扣除＝kernel＋root＋bump，加 `MAX_BOOT_REGIONS` 32 与 `NR_BOOT_MODULES` 12；编译期断言见 [vm_handoff.rs](os/kernel/src/vm_handoff.rs)） | 交接前容量断言 panic（fail-closed） |

名字池是唯一允许截断的存储区（`param_buf` 的超长在规范化阶段已按整条记录丢弃，不会超容量落到这里）：直核路径 `store_boot_report` 路径取 `n = bytes.len().min(BOOT_MODULE_NAME_LEN - 1)`（16 减 1，保留一个字节给 NUL 语义上的余量），截断后用 `core::str::from_utf8` 造 `&'static str`，若切开多字节序列则取 `valid_up_to()` 的最长合法前缀；v1 接收路径由 `arch_boot_resume_v1` 直接写池，`name_len` 取到 16，不做 `min(15)`，随后用 `from_utf8(...).expect` 按握手协议要求 ASCII（不合法即 panic）。`store_kernel_info` 对同址的 v1 切片跳过拷贝，不重写名字。

`land_slice` 里的 `if src.as_ptr() != dst.as_ptr()` 不是防御性假设：生产路径有两个 store 调用点——`arch_boot_finish` 的 `store_boot_report` 传发送侧 `BootReport`（真正拷贝一次）；`resume_additive` 的 `store_kernel_info` 源已是前一步解码落进 store 的切片（同址，跳过）。`kmain` 不再调用 `store_kernel_info`：它通过 `kernel_info()` 读同一 `.bss` 槽；`store_kernel_info` 顶部的一次性守卫会让第二次调用直接 panic，不是同址 no-op。守卫是 check-then-write，不是原子 CAS，它依赖启动路径在 BKL/SMP 之前的单线程前提。`ptr::copy` 是为**部分重叠**保留；精确同址由指针相等检查跳过。

三个容量各有独立依据：`RESERVED_REGION_STORE_LEN = 256` 是真机 127 条 reserved 翻倍后向上取整到 2 的幂；`MEMMAP_REGION_STORE_LEN = 128` 直接定义在 [os/kernel/src/globals.rs:const MEMMAP_REGION_STORE_LEN](os/kernel/src/globals.rs)，交接扣减由 [os/kernel/src/vm_handoff.rs:struct FreeRangeSet](os/kernel/src/vm_handoff.rs) 承担，行为契约由“与参考区间减法逐页等价”的对拍测试锁住；`BOOT_MODULE_NAME_LEN = 16` 与 `vm_handoff::copy_name` 的 16 字节 `proc_name` 字段同宽。

`PLATFORM_SOURCE_STORE_LEN = 4` 是“一个 DTB/ACPI 源加一个回退”的真实上限再乘二；`PARAM_BUF_STORE_LEN = 1024` 对齐 C 的定长语义，复制前先清零；`SOURCE_RECORD_STORE_LEN` 取 wire 分区容量，与解码端同一口径。

**只做一半深拷会怎样**：`reserved_regions` 深拷进去，但 `memmap` 与 `boot_modules` 保持原指针。后果是 free list 退化成空记录，第一次物理页分配失败时，现场离“三个切片里有两个没落地”隔着整个分类阶段。

### 4.6 arena 与分配器换手的落地

三个名字先立住：arena 是三条 v1 路径交接用的八页物理区，属于 wire；`BootAlloc` 是接收镜像的页表页游标，属于内核分配器；`VmBootAllocator` 是 VM 启动期的取页游标，属于 VM 交接。

同一份 `BootAlloc` 有两种进入方式：boot-shim 侧的 `init` 与跨镜像接收侧的 `resume`。

```rust
// 节选（一致性断言与游标续接），os/kernel/src/boot_alloc.rs:fn resume。
assert!(
    BumpRegion::resumed(base, next, end).is_consistent(),
    "BootAlloc::resume: inconsistent region base={base:#x} next={next:#x} end={end:#x}"
);
self.next.store(next, Ordering::Release);
```

- `init(base, end)` 把游标置回 `base`：跨镜像路径由 boot-shim 在进入内核之前设定区间；两个直核面经共用的 `run_self_boot` 只初始化 bump 区间，注册发生在随后调用的 `boot_validate_and_prepare`。`minix-kernel` 自身不再调用 `init`：Step 0 看到 `boot_alloc_region()` 为 `None` 时直接停机。
- `resume(base, next, end)` 从“已被消耗到的位置”继续：跨镜像路径必须用这一种，因为接收侧链接的是这份分配器的另一份副本。跨镜像接收侧的 `arch_boot_resume_v1` 在解码信封后、进入本架构委托壳之前调用它。

次序约束：跨镜像路径上必须先 `resume_boot_pt_alloc`、再进委托壳。三架构各有一个同名 cfg 壳经 `resume_after_v1_decode` 分派：aarch64 的壳再转 `arch_boot_resume_high_half`，x86_64 与 riscv64 的壳直接转 [os/kernel/src/lib.rs:fn resume_additive](os/kernel/src/lib.rs)，两条路径最终都落 `resume_additive`。顺序反了，Step 0 会看到 `boot_alloc_region()` 为 `None`——没有从内存图切兜底区间的路径，后果是 fail-closed 停机，而不是把游标重置回某段内存图的起点。

扣除表的读法：`build_vm_handoff` 把“内核保留”与“引导已用”两类区间收进同一份记录，其中 bump 区是**整段**（UEFI 路径这条是空操作，因为 bump 区不在 conventional；自引导与 U-Boot 路径才实际扣）；`VmBootAllocator` 的已用后缀是同段内的另一笔。两份记录随交接页交给 VM，VM 在消费侧校验 `LiveBootstrap ∩ VM-free = ∅`——内核记账对不对不由 kernel 单方面声明，而是在 VM 侧再复核一次。

**两个 bump 实例共享一套算法**。U-Boot shim 的固定池从 `MODULE_REGION_BASE` 起按“根页 → 1024 页页表子区间 → 模块页 → arena”的顺序发放；内核镜像的 `BootAlloc` 只续用其中的页表子区间。两个实例**不共享游标**：若让 shim 的游标跨过子区间末尾（模块与 arena 在子区间之外），`BootAlloc::resume` 会直接看到 `next > end`，在 U-Boot 门的早期路标就 panic。共享的是纯值核心 `minix_boot::BumpRegion`：`alloc_pages` 的边界检查、`used_bytes` 与一致性谓词都只有这一份。编译期断言固定常量（池基址与大小按 4 KiB 对齐、`KERNEL_MAX_LMA_END <= MODULE_REGION_BASE`、根页加页表子区间加 `ARENA_CAP` 不超过池大小、`BUMP_END <= boot_dm_admissible_end()`）；运行期断言实例区间。

**arena 生命周期合同**。`arch_boot_resume_v1` 的解码是 arena 的最后一次读取：六个载荷全部复制进内核 `.bss` store，`KernelInfo` 的切片指向这些 store，`arena_pa` 不保留。VM 自由页清单在 `kmain → build_vm_handoff` 才发布，严格晚于解码，于是 `LastRead(arena) ≺ Publish(VMFreePages)`——arena 页可以按生命周期回收，不做永久扣除。这条合同只对 arena 会落进 conventional 的路径有意义（U-Boot shim 与合成测试）；两条 UEFI 路径的 arena 是 `LOADER_DATA` 转 `ReservedMapped`，从不在 free list 里。宿主测试 `decoded_map_survives_arena_poison_and_reissues_the_arena_frames` 用真实序列化 arena 解码后整块 poison，再跑与 VM 相同的 `classify_regions`：自由清单与解码值一致，落在 conventional 区间里的 arena 页被重新发给 VM，内核镜像仍被扣除。若未来有人在跳转后读 arena，必须同时移动解码边界或把 arena 加进扣除表，否则 VM 可能发到一份活的 wire 镜像。

**去掉内核侧 `is_registered()` 守卫会怎样**：让 `boot_validate_and_prepare` 无条件 `register(boot_alloc::boot_pt_alloc)`。`register` 用比较交换抢唯一写权；失败即 `panic!("pt_alloc::register called twice")`，在两种构建档都生效，不存在“release 下静默保留第一个注册者”的分支。因此第二次注册不会改写函数指针，也不会让 boot 继续：若第一个注册者是某个测试内核（它用了一个避开内核镜像的池），后续注册会在启动现场停机，而不是悄悄沿用测试池。

### 4.7 与 Minix3 C 的函数落点对照

下表按“函数到落点”排；三者冲突时统一按：源码优先于本节；本节与第 2 章的 C 行为叙述冲突时，以源码为准。

| C 函数（第 2 章） | Rust 落点 | 判定 | 差异一句话 |
|---|---|---|---|
| `multiboot_init` | [os/boot-shim/src/main.rs:fn main](os/boot-shim/src/main.rs) | 改型 | 引导器跳内核入口 → 固件跳 boot-shim 入口 |
| `pre_init(magic, ebx)` | `prepare_and_enter_kernel_image` 与 `opensbi_helpers::prepare_boot` | 改型 | 八条语句拆成固件入口与共享 builder |
| `get_parameters(ebx, cbi)` | `prepare_and_enter_kernel_image` 加 `pair_and_classify`，直核面另有 `BootReport` 发送侧 | 改型 | 拷一份引导器结构体 → 调固件接口拿两份内存列表 |
| `mb_set_param` | [os/libs/minix-boot/src/boot_params.rs:fn normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) 加 `param_buf` | 改型 | 统一分词、拒绝与整条丢弃规则；UEFI 与 DTB 两源共用 |
| `add_memmap` | `pair_and_classify` 与 `build_memmaps`；内核侧 `FreeRangeSet` | 改型 | 构建侧改配对循环分类，内核侧按有序不相交区间集合记账 |
| `cut_memmap` | [os/kernel/src/vm_handoff.rs:struct FreeRangeSet](os/kernel/src/vm_handoff.rs) 的切割 | 改型 | C 的结束地址与长度混用被区间类型分开 |
| `alloc_lowest` | 无对应物；低地址拷入端已有 [os/arch/src/x86_64/ap_early_entry.rs:fn install_at](os/arch/src/x86_64/ap_early_entry.rs) | 无对应物 | 唯一消费者是 32 位 AP 启动跳板（SMP 主题） |
| `overlaps` | 防线 A/B/C/D | 改型 | C 的两类检查落到 C/D；A/B 是 ELF 装载新增的两道防线 |
| `pg_clear` | [os/arch/src/x86_64/paging.rs:fn new_from_page](os/arch/src/x86_64/paging.rs) 的清零 | 改型 | 根页由调用者提供 |
| `pg_identity` | [os/kernel/src/lib.rs:fn build_bootstrap_root_and_enable](os/kernel/src/lib.rs) 的 Step 1 | 改型 | 范围由调用方窗口表决定；Step 1 固定 2 MiB piece |
| `pg_mapkernel` | 同函数 Step 2 | 改型 | 返回值不再被使用 |
| `pg_load` | [os/arch/src/x86_64/paging.rs:fn enable](os/arch/src/x86_64/paging.rs) 的 `mov cr3` | 保留（同一动作） | 硬件动作不变 |
| `vm_enable_paging` | 同函数 `enable` 的 `EFER.NXE` 加 `CR0` 与 `CR4` 段 | 改型 | 多了 NXE，少了 `PSE` |
| `pg_alloc_page` | 运行期归 VM `phys_mem`；引导期见 `alloc_pt_page` | 职责转移 | 从记录尾部取页 → 运行期由 VM 物理分配器承担 |
| `alloc_pagetable` | [os/arch/src/arch/pt_alloc.rs:fn alloc_pt_page](os/arch/src/arch/pt_alloc.rs) 加三架构实现 | 改型 | 6 页静态池 → 注册式分配器 |
| `pg_map` | [os/arch/src/x86_64/paging.rs:fn map](os/arch/src/x86_64/paging.rs) | 保留（语义） | 4 KB 细粒度映射的用途不变 |

`alloc_lowest` 一行标“无对应物”，意思是**当前 64 位路径不需要按原样实现**：它服务的对象（把 16 位启动代码放到 1 MiB 以下）属于 AP 启动，而 64 位侧的对应机制（AP 停车邮箱加启动记录）在 [os/kernel/src/smp.rs:fn smp_init](os/kernel/src/smp.rs) 与内核镜像的 `park` 段里，不经过“从记录最低处分配”这条路径。若 SMP 篇的低地址分配需求最终出现，它应以新机制重新实现，而不是把 C 的 `alloc_lowest` 原样搬过来。

### 4.8 交接后的 Direct Map（概念入口）

**Direct Map 是内核访问物理内存的一种映射方式**：内核为一定的物理地址范围建立固定的虚拟地址窗口，使内核能够通过该窗口访问对应的物理页。

Direct Map 覆盖建立发生在启动信息存储之后、进入 `kmain` 之前，但两组路径的链不同：直核面是 `store_boot_report` → `arch_boot_impl`（内含 `build_bootstrap_root_and_enable` 与 `establish_boot_dm`）→ `jump_to_kmain`；v1 接收面在 `resume_additive` 内是 `boot_validate_and_prepare` → `store_kernel_info` → `establish_boot_dm` → `jump_to_kmain`，**不调用** `arch_boot_impl`——活动根只做加法，重建会清零活动根。[os/kernel/src/dm_coverage.rs:fn establish_boot_dm](os/kernel/src/dm_coverage.rs) 在已经活动的 bootstrap 页表根上追加映射，不重新创建或替换根页表。

**能够通过 Direct Map 访问，不代表该物理页可以分配给 VM。** VM 的可分配集合还要考虑固件内存分类、Direct Map 的覆盖范围，以及启动期间已经占用的物理页。未被 Direct Map 覆盖的候选内存不能进入 VM 自由表，否则 VM 分配出的页面可能无法被内核正常访问。完整布局与覆盖策略属于独立的内存管理主题。

---

### 4.9 反例与边界

把 `boot_validate_and_prepare` 内的 `pt_alloc::register` 挪到第一次 `alloc_pt_page` 之后，Step 1/2 第一次 `map_huge` → `alloc_pt_page` 会断言 `pt_alloc::alloc_pt_page called before register`；`init_boot_pt_alloc` 只初始化 bump 区间，不写注册槽。`boot_alloc_region()` 为 `None` 时 `boot_validate_and_prepare` 直接停机。所以注册必须先于第一次 `alloc_pt_page`，且不能从内存图推断；跨镜像发送侧还把它放在进入内核之前，两个直核面则由同一镜像内的 `boot_validate_and_prepare` 按 `is_registered()` 守卫完成。同类的“顺序写错”在 §4.3 还有一例：互换 `tty` 与 `mib` 的模块位置，三条 v1 路径全部装载成功，症状推迟到第一次系统调用才出现。

## 5. 测试：四条不变量各自的证据

本章不列测试流水账，只回答：哪些结论能被测试证明，哪些不能。测试能证明“给定一份引导数据，构造函数接受或拒绝”；它不能证明“真实固件在所有机器上都能给出合法数据”——后者属于真机验证。把边界写清楚，比多列十个测试名更有教学价值。

### 5.1 四条不变量的证据矩阵

证据标签：`[结构保证]` 由类型/常量/编译期断言/代码结构直接保证；`[观测]` 是单片真机或仓内探针读数；`[预防性不变量]` 是为防已知风险而设、机制尚未证实。A2 = aarch64 直核 SMP 交付后进入用户链的 Data Abort，已登记的功能遗留。

四条不变量各有自己的证据层，不能互相借用。门覆盖不等于成功路径覆盖；逐行读“不证明什么”列。

I3 的真机证据按覆盖深度写成三条陈述（第二条限定第一条中的一个成员）：**有启动门链的四条路径**是 x86 UEFI、aarch64 UEFI、riscv64 U-Boot shim 与 riscv64 `bootface`；其中 **aarch64 UEFI 的门链判据只到发送侧分类点**，未证明走到 `kmain`；**aarch64 直核不在 §5.4 表列的五条链内**，只由 `test-smp-aps-aarch64` 驱动到 SMP 交付。另有一条边界：riscv64 `bootface` 的门只验证表址解析与空表的 fail-closed 负控，不证明走到 `kmain`（§5.4 的对应行）。

五条生产路径、§5.4 表列五条链（含一条测试链）与“四条路径”的成员不同，成员对照见 §3.6 节末表。§5.4 的 riscv64 U-Boot 直载测试链是测试链，不是生产路径，也不在四条有门链的路径里；它的 SKIP 是环境不兼容，不是链失败。

| 不变量 | 宿主证据 | 真机证据 | 不证明什么 |
|---|---|---|---|
| I1 值可跨边界 | `[结构保证]` KernelInfo 字段布局（类型约束，非测试函数）；`[观测]` handoff_v1 的 `wire_element_sizes_are_the_protocol_values` 与 `arena_partition_arithmetic_matches_the_design`、`generates_arch_and_board_first` 的落地区用例 | `[观测]` `test-shim-bootmarks-x86.sh`（x86 v1 交接）、`test-riscv64-uboot-shim.sh` 6/6 | 不证明任意畸形 wire 都被拒绝；负控覆盖已知变体；aarch64 UEFI 只到发送侧分类点 |
| I2 来源可追溯 | `[结构保证]` DTB 收集器 40 槽上限；`[观测]` `dtb_gate_covers_contained_and_multi_region` 与 `dtb_gate_rejects_partial_overlap` 正负控 | `[观测]` riscv64/aarch64 直核的 DTB memmap 路径（riscv64 bootface 门只验表址解析与空表的 fail-closed 负控） | UEFI 路径的 source 由分类器直写 wire，宿主只测分类器 |
| I3 所有权唯一 | `[结构保证]` `wire_element_sizes_are_the_protocol_values` 的字段布局检查；`[观测]` `allocations_ascend_by_page_and_report_usage` 与 `zero_page_request_panics_instead_of_returning_a_duplicate_address` | `[观测]` 五条路径都有真机证据；四条路径有启动门链（x86 UEFI、aarch64 UEFI、riscv64 U-Boot shim、riscv64 `bootface`），aarch64 直核只到 SMP 交付 | 五条生产路径的真机证据覆盖深度不同：aarch64 UEFI 只到发送侧分类点，riscv64 `bootface` 只验证表址解析与空表的 fail-closed 负控，aarch64 直核的判据是 SMP 交付而不是 `kmain` 路标；这些证据都不证明覆盖范围外不存在未检查的调用点，也不证明所有调用点遵守 one-shot |
| I4 校验先于消费 | `[结构保证]` 布局/跨度的类型约束；`[观测]` `dtb_gate_reports_out_of_bounds_region` 与 `dtb_truncated_memory_reg_is_rejected` 负控 | `[观测]` QEMU 各路径的启动门（aarch64 UEFI 只到发送侧分类点，未执行接收侧校验；aarch64 直核只到 SMP 交付） | 不证明所有畸形布局；只覆盖接收侧已构造的负例；aarch64 UEFI 未执行接收侧 I4 校验；v1 发送侧的窗口消费（`prepare_kernel_image_v1`）不在 §5.4 的门链内，见 §4.2；接收侧顺序由 §4.4.1 的调用序与代码走查保证 |

### 5.2 宿主测试与真机门的边界

宿主测试的边界：`cargo test -p minix-boot --lib` 190/0、`-p boot-shim --lib` 136/0、`-p minix-kernel --features mock --lib` 866/0/8、`-p minix-elf --lib` 27/0。真机门：`test-shim-bootmarks-x86.sh` 与 `test-riscv64-uboot-shim.sh` 为发送/接收全链；`test-shim-bootmarks-aarch64.sh` 到发送侧分类点；`test-riscv64-uboot.sh` 是直载测试链；`test-kernel-image-riscv64-bootface` 直核；aarch64 直核由 `test-smp-aps-aarch64` 到 boot/SMP 标记（其后的用户链 Data Abort 是已登记的 A2 遗留，不作为本节启动判据的通过证据）。

### 5.3 机制 → 需要证明什么

下表与 §5.1 使用同一批宿主/真机证据，只按机制重排；它不是第二份独立证据，读证据去 §5.1 的对应行。

**证据强度分档（本节一次性声明；§5.1 行内逐项标注，§5.3 的机制表按所引 §5.1 行的标签读）**：`[结构保证]` 指由类型、常量、编译期断言或代码结构直接保证、不依赖运行环境的结论；`[观测]` 指来自真机记录或仓内探针的读数，读数与锚点随主张给出，但不构成对所有环境的保证（print-only 或未归档的探针同样按此档）；`[预防性不变量]` 指为防已知风险而设、机制尚未证实的约束。

| 机制 | 需要证明 | 证据 | 不证明什么 |
|---|---|---|---|
| 深拷不变量（I1/I3） | 接收侧消费前，载荷已在私有存储 | 见 §5.1 的 I1、I3 行（同一批证据） | 不证明任意畸形 wire；负控只覆盖已知变体 |
| 来源覆盖（I2） | 每个投影字节有来源记录 | 见 §5.1 的 I2 行（同一批证据） | UEFI 路径 source 由分类器直写 wire，宿主只测分类器 |
| 校验先于消费（I4） | 建表/分配之前完成校验 | 见 §5.1 的 I4 行（同一批证据） | 不证明所有畸形布局；不证明顺序（顺序由 §4.4.1 的调用序与代码走查保证） |

**零化读数的结论**（读数与两条候选见 §3.2.4）：候选①“页表不重放”与候选②“被当空闲复用清零”都**未排除**；因此“入口尽早深拷”按 `[预防性不变量]` 读，不是已证机制。真机门只证明 §5.4 表列的链各自走到其判据终点（覆盖深度不同）。

### 5.4 真机门链

`DTB_CFGTABLE=1` 指该固件配置把机器 DTB 发布到 UEFI 配置表；AAVMF 的 DTB 页不是 `EfiACPIReclaimMemory`，所以这是“存在但不可用”的拒绝分支，不是“无 DTB 配置”。默认配置没有可用的 DTB，判据看 `memmap source` 行。

五条生产路径 = x86_64 UEFI、aarch64 UEFI、riscv64 U-Boot shim、riscv64 `bootface`、aarch64 `bootface_a64`。本表第 3 行是 riscv64 U-Boot 直载测试链（辅助测试，不是生产路径）；aarch64 直核不在表内。

| 链 | 脚本 | 判据（关键路标） |
|---|---|---|
| x86_64 UEFI | `test-shim-bootmarks-x86.sh` | `kernel loaded (entry staged)`、`12 boot modules loaded`、`[raw] entering kernel image v1`、`resuming high-half boot`、`entering scheduler` |
| aarch64 UEFI | `test-shim-bootmarks-aarch64.sh` | 前两条固定标记 `kernel loaded (entry staged)`、`12 boot modules loaded` + 第三条变体：默认无 DTB 配置看 `memmap source` 行；`DTB_CFGTABLE=1` 的强制 DT 配置看 `DTB preflight failed`（存在但不可用）行。两者互斥，均须前两条固定标记同时出现 |
| riscv64 U-Boot 直载测试链（测试链，不是生产路径） | `test-riscv64-uboot.sh` | `### TEST_RESULT: PASS hello-boot-riscv64 ###`；宿主 U-Boot 不兼容时 SKIP（exit 2） |
| riscv64 U-Boot shim | `test-riscv64-uboot-shim.sh` | 6/6：`uboot leg enter`、`table built`、`kernel + 12 modules loaded`、`[raw] entering kernel image v1`、`resuming high-half … riscv64`、`entering scheduler` |
| riscv64 直核 bootface | `test-kernel-image-riscv64-bootface.sh` | B1 表址行；B2 空表/模块定位失败的 fail-closed 负控（预期 `table holds 0x0 entries` + `module placement failed`）；B3 错误路径的收尾行。表本身是空表，该门只验表址解析与 fail-closed，不证明正常启动 |

aarch64 直核面不在上表：它由 `test-smp-aps-aarch64.sh` 用 `-kernel` 驱动，判据是 SMP 交付（`ap-arrived`/`ap-irq-ready`），不是启动路标门；`test-sysboot` 是 x86 用户态 IPC 交换测试，也不是本表的启动门。

### 5.5 测试缺口与关闭记录

本节列出的范围内，没有已登记但未关闭的测试缺口；覆盖度限制已在 §5.1 的“不证明什么”列明（含 aarch64 直核只到 SMP 交付），按范围声明不计为缺口。

aarch64 直核的用户链 Data Abort 是已登记的 A2 遗留（A2 = aarch64 直核 SMP 交付后进入用户链时的 Data Abort），是功能遗留而不是测试缺口，单列不计入 §5.1 矩阵。五条生产路径各有对应的真机证据；其中 aarch64 直核经 `test-smp-aps-aarch64` 到 SMP 交付，不在 §5.4 表列的五条链内，按 §5.1 的“不证明什么”列读；不把 fail-closed 形态算成走到 `kmain`。

曾列为候选缺口的三项，现有证据已覆盖：C 侧段归属由 `check-layout.sh` 的 L10（`Makefile.inc` 改名名单 ↔ `kernel.lds` 收段）覆盖；riscv64 载体的 PC 高半判据在 `kmain_verify` 的 PASS 条件内；生产 `kmain` 入口的 ABI 栈形由三份 `jump_to_kmain` 的运行期断言覆盖。

§6.1 的“step1+2 之后没有发送侧路标”是已知诊断边界，不为此增加打印，由 QEMU `-d int` 覆盖。§6.3 的窗口断言关闭记录指 `BOOT_IDENTITY_MAP_END` 的 Step 1 断言。

### 5.6 反例与边界

如果把 `KernelInfo::validate` 的负控当成“所有畸形布局都会被拒绝”的证据，就会高估覆盖：§5.1 的“不证明什么”列写明它只覆盖已构造的负例，任意畸形 wire 仍需负控扩展。所以证据矩阵按不变量分行，每行同时列出证明范围与不证明范围。同样的误读也会发生在退出码上：§5.4 第 3 行的 SKIP 是 exit 2（前置不满足），把它当作 PASS（exit 0）会让“宿主没有可用的 U-Boot”看起来像“这条链已经通过”。

## 6. 诊断

启动异常时不要从第一行顺读，按现象定位卡在哪一段：完全没有输出、报来源缺失、报区间非法、或者进入高半后数据不对。每段有对应的检查点，先定位阶段再读细节。

### 6.1 EBS 分界、两种裸串口写法与里程碑清单

在 UEFI 路径上，两条通道按 `ExitBootServices` 分界：EBS 之前是固件控制台（`uefi::println!`，经 ConOut——固件的控制台输出协议）；EBS 之后是裸串口（`raw_serial`/`raw_serial_line`）。U-Boot shim 与两个直核面没有 EBS 这一步，只有裸串口。因此里程碑输出分两段。下文的 `raw_serial` 与 `raw_serial_line` 是同一条裸串口通道内的两种写法，不是两条通道。

```rust
// 节选（只保留 asm 一行），os/boot-shim/src/lib.rs:fn raw_serial。
unsafe {
    core::arch::asm!("out dx, al", in("dx") 0x3f8u16, in("al") byte, options(nomem, nostack));
}
```
被省略的 SAFETY 注释给出这条写入的安全性依据：COM1 数据口是 QEMU/PC 平台的固定 I/O 资源，而引导准备阶段 boot-shim 是唯一写者（固件已经把控制权交出去、内核还没起来，没有并发写者），`out` 指令没有内存副作用。

`raw_serial` 与 `raw_serial_line` 的差别：后者在写之前等发送侧腾空（x86_64 读 LSR bit5，有界轮询）并在 `\n` 前补 `\r`；前者在 x86_64 上不等、也不补——aarch64 上这两个函数共用同一个带节流的发射器（源码注释明写本架构上"等腾空"与"不等"没有区别），差别只剩 `\n` 前补不补 `\r`。前者用于"已经知道自己在写什么、只想尽快留下痕迹"的场合（例如 EBS 之后的第一行），后者用于 panic 路径。

里程碑清单（每条给源码位置与**适用路径**；这些字符串是排查时的定位依据。清单里没有独立的 step3 路标——开分页夹在 `step1+2` 与 `step4` 之间，源码未单独打点）。表中 **DM = Direct Map**（全篇同一含义，定义见 §4.8），"DM coverage" 指把 Direct Map 线性窗口在活动根上加法建立；"device window empty" 指这次没有需要并入的设备窗口：

| 输出 | 阶段 | 适用路径 | 位置 |
|---|---|---|---|
| `boot-shim: prepare_and_enter enter (handoff v1 arena)` | 进入 arena 交接准备 | UEFI 发送路径（x86_64/aarch64） | `uefi_helpers.rs:prepare_and_enter_kernel_image` |
| `boot-shim: kernel loaded (entry staged)` | 内核段已拷贝 | UEFI 发送路径 | `uefi_helpers.rs:prepare_and_enter_kernel_image` |
| `boot-shim: 12 boot modules loaded` | 12 个模块已就位 | UEFI 发送路径 | `uefi_helpers.rs:prepare_and_enter_kernel_image` |
| `boot-shim: param_buf bytes=… rejected=… dropped=…` | 参数源读数 | UEFI 发送路径 + riscv64 U-Boot shim（`prepare_boot` 内同一字符串） | `prepare_and_enter_kernel_image` / `opensbi_helpers::prepare_boot` |
| `boot-shim: [raw] boot services exited (paired)` | 配对循环已退出（裸串口） | UEFI 发送路径 | `prepare_and_enter_kernel_image` |
| `boot-shim: memmap source: …` | 最终内存图来源行（最终快照与分类结果的一致性检查在 EBS 之后跑） | UEFI 发送路径 | 同上 |
| `boot-shim: memory map left N range(s) out of both ordinary tables` | EBS 成功后 `Side` 侧桶去向的唯一说明行 | UEFI 发送路径 | [os/boot-shim/src/ebs_pair.rs:219–221](os/boot-shim/src/ebs_pair.rs) |
| `boot-shim: [raw] arena=… conv=… res=…` | arena 基址与分类条目数 | UEFI 发送路径 | [os/boot-shim/src/uefi_helpers.rs:1251–1256](os/boot-shim/src/uefi_helpers.rs) |
| `boot-shim: [raw] entering kernel image v1` | 跳转前最后一条 shim 路标（裸串口） | 三条 v1 发送路径（x86_64、aarch64、riscv64 U-Boot shim） | `uefi_helpers.rs`（两条 UEFI 路径）/ `uboot_main.rs`（U-Boot shim 路径） |
| `kernel: arch_boot entered` | 内核侧第一个路标 | **仅 x86_64 测试内核（直核入口）**；x86_64 的 UEFI 生产接收侧走 `arch_boot_resume_v1`，不打印 | `os/kernel/src/lib.rs` 的 x86_64 `arch_boot` |
| `kernel: v0 enter` / `kernel: v1 …` / `kernel: v2 …` / `kernel: v3 …` / `kernel: v4 capability facts ok` | `boot_validate_and_prepare` **内部**的五个子步路标，依次打出（v1–v3 是中间阶段，独立定位价值低于首末两点；表中不逐行列出其文案）。v1 路径上，这组打印**两次**——发送侧 `prepare_kernel_image_v1` 跳转前一次、接收侧 arena 解码后（`resume_additive` 内）再一次，出现第二组才是接收端已开始跑；第二组之前必有 `### minix-rs kernel-image: resuming high-half boot…`，日志不完整时用该行作发送/接收分界。直核面在进入 `arch_boot` 之后也走到这里 | 两个直核面 + 三条 v1 发送路径 + v1 接收路径 | [boot_validate_and_prepare](<os/kernel/src/lib.rs:fn boot_validate_and_prepare>) |
| `### minix-rs kernel-image: resuming high-half boot (handoff v1 arena)`（x86_64 带 `, x86_64`；aarch64 无后缀；riscv64 带 `, riscv64`） | 接收端已进入 Rust 面 | v1 接收路径 | `rust_image_main`（`os/kernel-image/src/main.rs`） |
| `kernel-image: step4 DM coverage (additive on active root)` / `kernel-image: DM ok, jumping to kmain (high half)` | 接收端 additive 阶段路标 | 仅 aarch64 v1 接收路径；x86_64/riscv64 的 `resume_after_v1_decode` 给 `resume_additive` 传空串，不打印这两行 | [os/kernel/src/lib.rs:fn arch_boot_resume_high_half](os/kernel/src/lib.rs) |
| `kernel: step0 validate ok` | `boot_validate_and_prepare` 的**完成**标记（内部子步是 `kernel: v0`–`v4` 那一行） | **仅直核面**；v1 发送路径只打子步、不打完成标记，v1 接收路径也不打 | [os/kernel/src/lib.rs](os/kernel/src/lib.rs) 的 `arch_boot_impl` |
| `kernel: step1+2 mappings ok` | Step 1/2 已过（建根后半、**跳转前**） | 两个直核面 + 三条 v1 发送路径（`build_bootstrap_root_and_enable` 内） | [os/kernel/src/lib.rs](os/kernel/src/lib.rs) 的 `boot_stage!` |
| `kernel: step4 DM coverage ok` | 直核建表完成 | **仅直核面**（`arch_boot_impl`）；aarch64 v1 接收路径另打 `kernel-image: step4 …` 那一行（x86_64/riscv64 接收路径传空串，不打印） | [os/kernel/src/lib.rs](os/kernel/src/lib.rs) 的 `boot_stage!` |
| `kernel: step2c device window empty (skip)` | 设备窗口为空时的跳过标记 | 仅 aarch64（直核与 v1 发送侧）；x86/riscv 的 `device_window_regions()` 非空，不打印 | `lib.rs` 的 `boot_stage!` |
| `kernel: step4 DM coverage (preflight + install)` | **直核路径**（`arch_boot_impl`）DM 覆盖的两段（preflight 与 install） | 仅直核面；aarch64 接收侧打印 `kernel-image: step4 DM coverage (additive on active root)`，x86_64/riscv64 接收侧不打印 | 同上 |
| `entering scheduler` | kmain 进入调度器（启动链终点） | 走到 kmain 的路径（x86_64/aarch64 UEFI、riscv64 U-Boot shim、两个直核面） | [os/kernel/src/lib.rs:5238](os/kernel/src/lib.rs) 的 `boot_stage!` |
| `  param_buf bytes=… first=…`（两个前导空格，无 `boot-shim:` 前缀） | 直核面参数源读数；`first` 是第一条记录 | 两个直核面 | 两个 bootface 的 `normalize_param_buf` 调用点 |

**阶段标签对照**：`v0`–`v4` 是 `boot_validate_and_prepare` 内部的子步路标；`step0 validate ok` 是同一个阶段在直核面上的**完成**标记，不是另一个阶段。三条 v1 发送路径只打子步、不打 `step0`；v1 接收路径经 `resume_additive` 调同一个 helper，也只打子步。因此日志里看到 `v4` 不等于看到 `step0`，没看到 `step0` 也不等于没走校验——先确认这条路径是否属于"仅直核面"那一列。同理，`step1+2 mappings ok` 由 `build_bootstrap_root_and_enable` 在**跳转前**打印；如果它之后没有 `###` 或第二组 `v0`，说明接收端没有可读输出，但无法区分尚未跳转与跳转后无声；不能据此判断已经在独立镜像里。

（`build_memmaps` 的诊断打印是 `boot-shim: memmaps conv=… reserved=… unmapped=…`；空表时打印完整串 `boot-shim: memmaps conv=0 reserved=0 unmapped=0 (empty map)`。这些是测试内核调用 `build_memmaps` 时的诊断读数（`build_memmap()` 是只取 conventional 表的单表包装），不进主路径里程碑。）

复算命令（按文件覆盖表内多数来源；`ebs_pair.rs`、`opensbi_helpers.rs`、`uboot_main.rs` 见各行位置列，需单独核对；串前缀扫描覆盖表内多数行，未命中的走别的宏或裸字符串）：`grep -n 'uefi::println!\|raw_serial' os/boot-shim/src/main.rs os/boot-shim/src/uefi_helpers.rs`；`grep -n 'boot_stage!\|### minix-rs kernel-image' os/kernel/src/lib.rs os/kernel-image/src/main.rs os/kernel-image/src/bootface*.rs`。

**删掉 `[raw] entering kernel image v1` 这一行会怎样**：两条 UEFI 发送路径在调用 `enter_kernel_image_v1` 之前打印 `[raw] arena=…` 与这一行；U-Boot shim 发送路径只打印这一行。建根与开分页发生在调用内部。删掉这一行后，串口停点按三档读：`[raw] arena=…` 表示还没进调用（仅两条 UEFI 路径有这一档）；`kernel: v4 capability facts ok` 表示已进调用但 Step 1/2 映射尚未完成（建根前半）；`kernel: step1+2 mappings ok` 表示 Step 1/2 已过（建根后半、**跳转前**）。

**`step1+2` 不是"已经在独立镜像里"的信号**：它由发送侧 shim 进程内的 `build_bootstrap_root_and_enable` 打印（不是 `[raw] entering` 那一行，后者由 `uefi_helpers.rs`/`uboot_main.rs` 在调用 `enter_kernel_image_v1` 之前打印），三条 v1 发送路径共用；要判断接收端是否已起，只能看它之后有没有 `###` 或第二组 `v0`。若串口最后一行是 `step1+2`，可能是“建根完成、还没执行到跳转”，也可能是“已经跳转、接收端没出声”——这一行本身区分不了这两种状态，`step1+2` 之后到 `jump_kernel_image_v1` 之间仍有代码。`kernel:` 前缀同样不代表已经在独立镜像里。

`step1+2` 之后到跳转之间没有专用发送侧路标；这是已知诊断边界：CR3 切换后 shim 侧不可观测属于 PE/CR3 架构特性，这段间隙由 QEMU `-d int` 异常追踪覆盖，门链全过为实证背书（见 §5.5 的已知诊断边界）。

### 6.2 panic 路径：从静默到可读

```rust
// 节选（writer 初始化与缓冲落串口略），os/boot-shim/src/main.rs:fn panic。
let mut buf = [0u8; 256];
let _ = core::fmt::Write::write_fmt(&mut writer, format_args!("{}", info));
raw_serial_line("boot-shim panic: ");
```

四条约束，逐条给理由：

- 用固定栈缓冲而不是 `format!`：堆在 EBS 之后不可用（UEFI 池分配器返回空）。`StackWriter` 只做逐字节搬运。
- 超出 256 字节丢弃尾部而不是截断格式化过程：注释写明"诊断信息截断好于静默"。
- 输出经 `raw_serial_line`（带 `\r` 补全与发送侧等待）：panic 消息只走裸串口，不碰任何可能已失效的固件通道。
- 最后尝试诊断钩子：诊断钩子静态量随 `minix-types` 编进**每个二进制各自的一份**——跨镜像交接意味着 boot-shim 与内核各有自己的 `.bss`，shim 侧的钩子恒未注册（§3.2 的"两个 `.bss`"论证同样适用于静态量）。于是两侧分开说：**shim 侧**（本节引文的 handler），钩子检查必然落空、兜底信息是*无条件*行为，不携带"早于注册"的诊断含义；**内核侧**——直核家族在 `arch_boot` 入口注册钩子（`register_panic_diagnostic`），v1 接收侧在 `resume_additive` 的 `store_kernel_info` 之后调用同一函数；之后内核阶段的 panic 才会把同一条消息按内核格式再打一遍（带 CPU 号与回溯）。钩子未注册在直核路径才是“panic 早于注册”的真实信号；v1 接收侧同样有注册点，不能把“未注册”直接当成该路径的早期 panic 判据。

**在 panic handler 里调用 `format!` 或固件服务会怎样**：第二次故障（分配失败、协议空指针）会在处理第一次故障的过程中发生——串口上得到的是"panic 处理自身的崩溃"或什么都没有，而原始 panic 的消息与位置被彻底覆盖。"panic 路径上不能分配、不能调固件服务、只能纯 CPU 操作加裸串口"这条约束就是从这里来的。

### 6.3 典型失败模式与诊断信号

（复现这些失败的通用命令见 6.4；两条链路的互指：本节给"哪个信号说明什么"，6.4 给三层捕获手段。）

表的前两行是 **C 原作的失败模式**（`boot.cfg` 指令次序、`head.S` 的 `push` 次序）——重写产品没有这两个触发点，列出只为对照 §2.1/§2.2 的断言行为，排查重写链时直接跳过；其余各行是 Rust 链上会遇到的。

| 失败模式 | 触发点 | 现场信号 | 下一步确认 |
|---|---|---|---|
| 引导器指令次序错（`load_mods` 在 `multiboot` 之后） | [get_parameters](minix3/minix/kernel/arch/i386/pre_init.c:get_parameters) 的 `assert(mbi->mi_mods_count > 0)`（为什么不是查 `HAS_MODS` 的那条，见 §2.1） | 未开串口调试（默认）：屏幕刷出 `Minix panic. System diagnostics buffer:` 与 `press any key to reboot`、等一个按键才复位；命令行里写了 `cttyline=`（`do_serial_debug` 为真）时走**互斥**的另一条通路——panic 由串口同步输出后立即复位，不刷屏、也不等按键。这条断言排在命令行解析之后，所以 `cttyline=` 已经生效；对照下一行那条在解析之前，串口一定不出声 | 核对 `boot.cfg.default` 的 `;` 分隔次序 |
| 参数压栈次序错（x86-32） | [pre_init](minix3/minix/kernel/arch/i386/pre_init.c:pre_init) 的 `assert(magic == MULTIBOOT_INFO_MAGIC)` | 同样刷屏等按键，但串口一定不出声——这条断言在命令行解析之前，`do_serial_debug` 还是 `.bss` 的零初值；报出的表达式里带着 `magic` 这个名字，而它当时装的是地址（值本身不打印，见 §2.2 的说明） | 核对 `head.S` 两条 `push` 的次序 |
| 模块缺失 | `loader.rs:load_boot_modules_into` | `boot-shim: required boot module 'X' not found at <路径>` | 核对盘上 12 个模块名（`test-shim-bootmarks-*.sh` 的 `mdir` 前置检查会先报） |
| 内核 ELF 读不到 | `FileLoader::read_required` | `boot-shim: required file not found: /EFI/minix/kernel.elf` | 核对 ESP 的 `/EFI/minix/kernel.elf` 与固件是否挂载了该分区 |
| bump 区间耗尽 | `BootAlloc::alloc` 返回 `AllocationFailed` | 内核侧 `map_huge`/`boot_pt_alloc` 失败 | 页数 = ceil(镜像跨度 / 2 MiB) + 根/设备窗口页数，复算 `prepare_and_enter_kernel_image(N)` 的预算与镜像规模 |
| bump 区间未注册 | `enter_kernel_image_v1` 的 bump 区间前置检查 | `enter_kernel_image_v1: bump region not registered` | 核对注册调用先于 enter，再复算预算与镜像规模 |
| v1 信封/载荷无效 | `arch_boot_resume_v1` 的 `decode_*` | `kernel-image: handoff v1 envelope invalid: <变体>`（或 memmap/reserved/modules/platform/param/source 六个分区中任一段的对应行） | 核对 shim 的序列化顺序与描述符长度；先看 `[raw] arena=… conv=… res=…` 是否已打印 |
| 发送侧走完、接收端未起（无声卡死） | `[raw] entering kernel image v1` 之后、接收侧 `### minix-rs kernel-image: resuming high-half boot…` 之前 | 串口最后一行通常是 `kernel: step1+2 mappings ok`（卡在建根的后半段：Step 1/2 映射已过、Step 2b/2c 也已完成，卡在 Step 3 `enable` 或跳转），更早则是 `kernel: v4 capability facts ok` 或 `[raw] arena=…`——三档读法见 §6.1 末段；接收侧第二组 `v0` 不出现 | 若 `[raw] entering` 行缺失，按 §6.1 末段三档定位；若该行在、其后无输出，属于发送侧已进调用、接收端未起的已知盲区；再按 §6.4 第三层在 `enter_kernel_image_v1` 或接收侧委托链下断点 |
| boot-shim 自身镜像被装载在 4 GiB 之上 | 固件装载器（UEFI 无此保证：规范不约束 loader 镜像的物理落点） | boot identity 窗口的 VA 上限是 `BOOT_IDENTITY_MAP_END`；shim image 取自 `LoadedImage.info()`、stack 取自当前 SP（`shim_stack_window()`）并加入窗口表，Step 1 映射循环断言 `end <= BOOT_IDENTITY_MAP_END`（2 MiB 上取整后）——落在 4 GiB 之上会以可读消息 fail-closed，不再静默落到无映射区 | 已由窗口断言覆盖（见 §5.5 的关闭记录） |
| 快照位置错（自举页被报成可用） | `assert_bootstrap_outside_memmap` | `conventional memmap [a,b) overlaps bootstrap allocation [c,d)` | 核对快照调用点在三次分配（root/bump/arena）之后 |
| 大页阶梯无档可用 | 规划层 `plan_boot_pages`（两个调用点：直核 `arch_boot` 家族与 v1 发送侧 `enter_kernel_image_v1`——后者服务 x86_64、aarch64、riscv64 U-Boot shim 三条路径） | 两条消息前缀对应两族：`arch_boot: page-size policy: …`（直核）/ `enter_kernel_image_v1: page-size policy: …`（v1 发送三路径）；消息体按变体分两种：`NoKernelPageSize` 是 `no kernel page size satisfies the layout`，`FallbackUnsupported` 是 `fallback page size <N> is not supported`（后者表示回退档本身不被硬件支持） | 跑 `bash os/kernel-image/check-layout.sh` 的 L3/L4/L5 |
| 页表切换后取指故障 | `Paging::enable` 之后第一条指令 | QEMU `-d int` 日志里的异常记录；`CR2` 是页错误地址、`EPC` 是异常 PC | 核对恒等映射范围是否覆盖该地址（02 篇的 4.3 节） |
| 固件不设 `WRITE_BACK`，内核跨度被分类成 `Side` | `ebs_map` 的属性分类；随后 `KernelInfo::validate_requiring_sources` 的 strict 门 | `declared RAM authority … has no source records` 或内核跨度不落在两张表的任一区间内，strict 门 fail-closed | 看分类计数 `conv/res` 与内核跨度是否在 `reserved_regions`；确认固件内存描述符的 WB 位（§4.2.2/§4.4） |
| `KernelInfo` 切片读回全零 | `vm_handoff::classify` 或后续消费者 | VM 侧"no free memory regions"类 panic | 核对 `store_kernel_info` 是否落了六块（§4.5） |

**把 `assert_bootstrap_outside_memmap` 降级为 `debug_assert` 会怎样**（release 构建下它就消失了）：它挡的是"活的页表页与 bump 池被当作空闲内存交给 VM"这一类问题，而这类问题的发作要经过"VM 取帧 → 覆盖页表页 → 切换 CR3 → 取指失败"四步。这条断言只在两条 UEFI 路径的 `prepare_and_enter_kernel_image` 里运行：配对循环成功之后、建根之前，检查 root/bump/arena 三段（此时消息仍可经裸串口输出，消息里同时给出 conventional 区间与自举区间两个坐标）。它**不在** `prepare_boot` 路径上，也不在两个直核面里：那三条路径的自举页保护是另一组机制——U-Boot shim 在装载前用 ELF 程序头算出的 LMA 跨度对链接上界与 bump 池做编译期/运行期断言，两个直核面用 `place_modules` 的源区间 × bump 池检查，内核侧再由 `vm_handoff::classify` 按 `for_each_live_bootstrap` 整段扣除。把 UEFI 这条断言降级，等于把一段可读的坐标信息换成一次无坐标的崩溃；其余三路径本来就没有这条消息，排查时不要按它去找。

### 6.4 可复制命令

按“看输出 → 看异常与页表活动 → 看寄存器与内核结构值”三层排列。前两层给出预期输出的关键行；第三层给出 GDB 断点与要查的字段/寄存器。

```bash
# EXPECT: 各脚本输出含 TEST_RESULT/路标行；关键行清单见 §6.4 正文
# 第一层：串口捕获（最常用）。真机门链五条，成员与判据见 §5.4 的表格；
# aarch64 直核面不在五条内（由 test-smp-aps-aarch64.sh 间接驱动，判据是 SMP 交付）。
# 用现成脚本，它会把串口写入日志文件并 grep 标记。
$ bash os/qemu-tests/test-shim-bootmarks-x86.sh         # x86_64 UEFI：shim→独立镜像交接门
$ bash os/qemu-tests/test-shim-bootmarks-aarch64.sh      # aarch64 UEFI：两条固定标记（`kernel loaded (entry staged)`、`12 boot modules loaded`）+ 第三条变体之一（memmap source 行；DTB_CFGTABLE=1 形态则是 DTB preflight 拒绝行）
$ bash os/qemu-tests/test-riscv64-uboot.sh              # riscv64 U-Boot 直载测试链：fatload + bootelf（装 hello-boot 测试内核）
$ bash os/qemu-tests/test-riscv64-uboot-shim.sh         # riscv64 U-Boot shim：六路标门（表、装载、交接、调度器）
$ bash os/qemu-tests/test-kernel-image-riscv64-bootface.sh   # riscv64 直核自引导（bootface 入口路径）
# 关键行：x86 UEFI 至少看 `kernel loaded (entry staged)`、`12 boot modules loaded`、`[raw] entering kernel image v1`、
#        `resuming high-half boot`、`entering scheduler`；aarch64 UEFI 看前两条固定标记 + 第三变体之一（见 §5.4）；
#        riscv64 三条链的判据各不相同，按 §5.4 对应行判定：`test-riscv64-uboot.sh` 看
#        `### TEST_RESULT: PASS hello-boot-riscv64 ###`，`test-riscv64-uboot-shim.sh` 看六路标，
#        `test-kernel-image-riscv64-bootface.sh` 看表址行与失败行序。
# 若关键行缺失：aarch64 脚本会打印"出现在/未出现"两行；U-Boot 脚本在宿主兼容缺口时打印 SKIP 原因与 U-Boot 版本（不再回打尾部 20 行）；bootface 脚本回打尾部 20 行，按各自脚本的实际输出排查。

# 裸 QEMU（需要自己准备固件与磁盘时）。两条 UEFI 路径都按脚本的 pflash 对配置：
# 固件代码只读，VARS 先复制成可写副本；路径按发行版替换：
$ cp <OVMF_VARS.fd> vars-x86.fd
$ qemu-system-x86_64 -machine q35 -m 512M -net none -display none -serial stdio \
      -drive if=pflash,format=raw,unit=0,file=<OVMF_CODE.fd>,readonly=on \
      -drive if=pflash,format=raw,unit=1,file=vars-x86.fd \
      -drive file=disk.img,format=raw,media=disk
$ cp <AAVMF_VARS.fd> vars-a64.fd
$ qemu-system-aarch64 -machine virt,gic-version=3 -cpu max -m 512M -net none -display none -serial stdio \
      -drive if=pflash,format=raw,unit=0,file=<AAVMF_CODE.fd>,readonly=on \
      -drive if=pflash,format=raw,unit=1,file=vars-a64.fd \
      -drive file=disk.img,format=raw,media=disk
$ qemu-system-riscv64 -machine virt -nographic -bios default -kernel bios-or-image.elf

# 第二层：异常与页表走查（-d 追踪项逗号分隔；mmu 会放大日志量，只在定位时开）
$ qemu-system-riscv64 -machine virt -nographic -bios default -kernel image.elf \
      -d int,mmu,cpu_reset -D qemu.log
# 关键行：qemu.log 里的异常记录形如 riscv_cpu_do_interrupt: hart:0, async:0, cause:…, epc:0x…, desc=…
# 若关键行缺失：说明 CPU 没有产生异常，问题在输出通道或更早的停机（例如 halt 驻留）。

# 第三层：GDB 远程调试（-s 开 gdbstub，-S 暂停在第一条指令）
$ qemu-system-riscv64 -machine virt -nographic -bios default -kernel image.elf -s -S
$ gdb-multiarch image.elf
(gdb) target remote :1234
(gdb) break kernel::rust_image_main   # `kernel` 是 kernel-image 这个 bin 的 crate 名（见 os/kernel-image/Cargo.toml）；裸短名匹配不到 mangled 符号
(gdb) break minix_kernel::arch_boot   # 三个 cfg 版本互斥，断点落在当前架构那一份
(gdb) break minix_kernel::arch_boot_resume_high_half   # 仅 aarch64 镜像有；riscv 直核会话改 break minix_kernel::arch_boot（riscv64 U-Boot 接收镜像、x86_64 与 aarch64 三条 v1 接收路径都调用 `resume_additive`，只是各自的委托壳不同：U-Boot 与 x86_64 直接进，aarch64 经 `arch_boot_resume_high_half`）
(gdb) continue
(gdb) info registers
```

预期：各脚本输出含 TEST_RESULT/路标行；关键行清单见本节正文与 §5.4。

三层的分工：

- 第一层回答"哪一步没走到"：里程碑清单（6.1）把 boot-shim 的动作切成十几段，缺哪一段就知道卡在哪个区间。
- 第二层回答"卡的时候 CPU 在做什么"：`int` 给出异常类型与故障地址，`mmu` 给出 MMU/页表活动记录（`page` 是 user-mode 专用项，system 模式不产生页表遍历）。`-d mmu` 的日志量与 `-d int` 不在一个数量级，只用于定位单次页表遍历。
- 第三层回答"值是什么"：在 `arch_boot` 或接收侧委托链（分派见 02 篇的 4.5 节）断下来，检查 `KernelInfo` 的字段与 `root_page` 是否合理（`kern_size`、`memmap` 切片长度、`kern_virt_base + kern_size` 或 `KernelInfo::kern_stack_top()` 是否等于镜像尾）。

**只用第三层（GDB）而不开 `-d int` 会怎样**。页表切换后的故障是"取指即失败"：GDB 断在切换之后的第一条指令上时，故障已经发生，而"故障地址是哪个、是取指还是读"这类信息只有 QEMU 的异常记录才给。缺了第二层，现场只剩"停在了某处"，没有 `epc`/`CR2` 可对照页表范围。

---

### 6.5 反例与边界

**正确路径**：固定栈缓冲 + `raw_serial_line` + 可选诊断钩子。**错误路径**：在 panic handler 里调用 `format!` 或固件服务；第二次故障会在处理第一次故障时发生，串口上只剩 panic 处理自身的崩溃或什么都没有，原始消息与位置被覆盖。差别不在输出格式，而在故障处理本身是否可重入。

## 7. 参见

- C 真值：[minix3/minix/kernel/main.c:cstart](minix3/minix/kernel/main.c)、[minix3/minix/kernel/arch/i386/pre_init.c:get_parameters](minix3/minix/kernel/arch/i386/pre_init.c)、[minix3/minix/kernel/arch/i386/head.S:multiboot_init](minix3/minix/kernel/arch/i386/head.S)
- Rust 落点：`os/kernel/src/lib.rs` 的启动路径、`os/arch/src/`
- 四条不变量及其问法：§1.2（I1 的反例演示亦在该节）
- 后续篇：[02 · 镜像与运行期映射](02-higher-half-kernel.md)、[04 · 平台发现](04-platform-discovery.md)

### 7.1 前置与后续篇

Direct Map 的完整建立机制不在本系列任何已成篇文档中：本篇 §4.8 只给启动期概念入口，02 篇 §3.6/§4.5 只确认它在跳转前完成。完整机制待独立内存管理主题成篇后在此回指；在此之前不要按「已成篇」引用。

- [02-higher-half-kernel.md](02-higher-half-kernel.md)（链接布局、ELF 摆放、运行期映射、成对跳转、`k_initial_stktop`）
- [03-kmain-cstart.md](03-kmain-cstart.md)（保护结构）
- [04-platform-discovery.md](04-platform-discovery.md)（DTB/RSDT 解析与描述符）
- [05-clock-interrupt-init.md](05-clock-interrupt-init.md)（时钟与中断控制器）
- [rewrite-notes/01-stage-kernel/smp_gpt_v3.md](smp_gpt_v3.md)（SMP 设计评审稿：`online_mask` 的误用与 AP 进入/握手语义。`alloc_lowest` 的消费者与 `smp_init` 计划写进 SMP 成篇，该稿尚未覆盖这两项）

### 7.2 关联 C 源码清单

本清单只列主干文件；正文逐段引用的小文件（`glo.h`、`Makefile.inc`、`archconst.h`、`pci.c`、`boot2.c`、`biosmemx.S`、`loadfile*.h`、`ramdisk/rc`、`pm/main.c`、`vm/main.c`/`utility.c`/`region.c`、`dmp_kernel.c`、`procfs/root.c`）不重复列出，路径见各段行内链接与 `file:line` 锚点。

- `minix3/minix/kernel/arch/i386/{head.S,pre_init.c,pg_utils.c,kernel.lds,mpx.S,memory.c,arch_smp.c,arch_system.c,protect.c}`
- `minix3/minix/kernel/arch/earm/{head.S,pre_init.c}`
- `minix3/minix/include/minix/{param.h,const.h}`
- `minix3/minix/kernel/{table.c,main.c,system/do_getinfo.c,system/do_copy.c,system/do_safecopy.c,system/do_memset.c,system/do_safememset.c}`
- `minix3/minix/servers/vm/alloc.c`、`minix3/minix/lib/libsys/assert.c`、`minix3/lib/libc/gen/assert.c`
- `minix3/sys/lib/libsa/loadfile_elf32.c`、`minix3/sys/arch/i386/stand/lib/exec.c`、`minix3/minix/kernel/arch/earm/pg_utils.c`
- `minix3/minix/commands/{sysenv/sysenv.c,update_bootcfg/update_bootcfg.sh}`
- `minix3/minix/servers/{mib/kern.c,vm/pagetable.c}`
- `minix3/minix/include/arch/i386/include/vm.h`
- `minix3/sys/arch/i386/include/multiboot.h`
- `minix3/etc/boot.cfg.default`

### 7.3 关联 Rust 源码清单

本清单只列主干文件；逐文件调用点见正文。

- `os/boot-shim/src/{main,lib,loader,uefi_helpers,opensbi_helpers,uboot_main,ebs_map,ebs_pair,dtb_copy,resv_claims}.rs`
- `os/boot-shim/riscv64-uboot.ld`
- `os/libs/minix-boot/src/{kernel_info,boot_prepare,boot_storage,bump,handoff_v1,handoff_v1_read,handoff_v1_write,platform,boot_params,memmap_source,fdt_layout}.rs`
- `os/kernel/src/{lib,boot_alloc,globals,vm_handoff,misc}.rs`
- `os/arch/src/arch/{pt_alloc,paging,paging_ext}.rs`
- `os/arch/src/x86_64/paging.rs`
- `os/kernel-image/check-layout.sh`、`os/kernel-image/src/{main,bootface,bootface_a64,bootface_common}.rs`
- `os/servers/vm/src/{vm_server,alloc_page}.rs`
- `os/libs/minix-types/src/types/boot.rs`

### 7.4 构建与回归入口

- `os/qemu-tests/README.md`
- `os/qemu-tests/{test-shim-bootmarks-aarch64,test-shim-bootmarks-x86,test-riscv64-uboot,test-riscv64-uboot-shim,test-kernel-image-riscv64-bootface,test-kernel-image-riscv64,test-riscv64-boot-full,test-cmd-smoke,test-atf-riscv64,test-cmd-smoke-riscv64,test-smp-aps-aarch64,test-smp-aps-riscv64}.sh`
- `os/qemu-tests/run_all.sh`
- `os/kernel-image/check-layout.sh`

### 7.5 符号速查（C ↔ Rust ↔ 章节）

按符号查读用（跨篇符号在“相关章节”列标注篇名；这是**速查表**，不保证穷举）。三张 C→Rust 表冲突时的完整优先序是：**源码 > 定义节（§3、§4 正文） > 速查表（§7.5）**；速查表只做索引，不裁决落点；表格自身与源码冲突，以源码为准。

| C 侧符号 | Rust 侧对应 | 相关章节 |
|---|---|---|
| `MINIX` / `multiboot_init`（`head.S`） | `os/boot-shim/src/main.rs:fn main` → `prepare_and_enter_kernel_image` → `enter_kernel_image_v1` → `arch_boot_resume_v1` | §2.2 / §3.6 / §4.1 / §4.7 |
| `load_stack` / `load_stack_start` | **没有同名对应物**：C 侧是 4 KiB 临时栈，真正写进 `%esp` 的是 `load_stack_start`；Rust 的 sp 初值是 `kern_stack_top`（镜像尾，`jump_to_kmain` 写入），不是 `kernel_boot_stack_top`（那只是 64 KiB 引导栈数组自身的顶）。两者只角色相似、不是同一对象 | §2.2 / §4.4 / 02 篇的 5.2 节 |
| `pre_init` | `prepare_and_enter_kernel_image`（UEFI 两条路径）/ `opensbi_helpers::prepare_boot`（U-Boot 路径） | §2.1–§2.3 / §2.5.2 / §3.6 / §4.1–§4.2 / §4.7 |
| `get_parameters` | `prepare_and_enter_kernel_image` + `ebs_pair` / `prepare_boot`（U-Boot）/ `run_self_boot`（直核）的发送侧 `BootReport` | §2.3 / §2.4 / §4.2–§4.4 |
| `add_memmap` / `cut_memmap` | 构建侧：`ebs_pair::pair_and_classify`（UEFI）/ `DtbMemoryMap`（U-Boot 与直核）/ `build_memmaps`（测试辅助）；内核侧：`vm_handoff::FreeRangeSet` 扣减 | §2.4 / §4.7 |
| `alloc_lowest` | 无对应物（AP 启动归 SMP 篇；低地址代码拷入端 `install_at` 已有） | §2.5.3 / §4.7 |
| `overlaps` | 防线 A/B/C/D：A `first_source_destination_overlap`（源 × 目标）、B `first_overlapping_pair`（段间目标 × 目标）、C `alloc_module_pages`/`assert_modules_clear_of_kernel`（模块 × 内核跨度，装载期）、D `KernelInfo::validate_requiring_sources`（模块 × 内核跨度 + 模块 × 模块，接收侧复核；模块 × 内核与 C 故意重复，因为接收侧不能信任发送侧已查） | §2.6 / §4.7 / §4.3 |
| `pg_clear` / `pg_identity` / `pg_mapkernel` / `pg_load` / `vm_enable_paging` | Step 1–3、`new_from_page`、`enable` | §2.2 / §2.5.2 / §3.4.3 / §4.7 / 02 篇的 4.3 节 |
| `freepde_start` | 字段已退场（字段删除）；`GET_KINFO` 报告位固定填 0 | 02 篇的 2.4 节 / §3.4 |
| `alloc_pagetable` | `os/arch/src/arch/pt_alloc.rs:fn alloc_pt_page`（注册式分配器） | [alloc_pagetable](minix3/minix/kernel/arch/i386/pg_utils.c:alloc_pagetable) / §3.4 / §4.6 |
| `pg_alloc_page` | 无同名对应物（运行期 VM 物理分配器；引导期页表页见 `alloc_pt_page`） | §2.5.3 / §3.4 |
| `bootstrap_start` / `bootstrap_len` | 字段已退场（字段删除；C 侧回收机制照旧） | §2.3 / §3.4 |
| `mem_high_phys` | 无对应物（boot identity 窗口） | §2.4 / §2.5.3 / §3.2.2.1 |
| `kinfo`（全局） | `KernelInfo`（按值交接 + `.bss` 深拷） | §2.3 / §3.2 / §4.5 |
| `kmain` | `kmain`（高半执行） | §2.2 / §2.5.2 |
| `k_initial_stktop` | 角色对应（换栈目标），**不是同一对象**：`kern_stack_top` 是镜像尾，`kernel_boot_stack_top` 是栈数组自身的顶（sp 初值不取它，取镜像尾） | §2.2 / §2.5.2 |
| —（Rust 侧符号） | `KernelInfo`：接收侧 `.bss` 副本，10 个字段；`BootReport<'_>`：发送侧九字段借用视图 | §3.2 / §4.4 |
| —（Rust 侧符号） | `BootStorage`：发送侧定长载荷存储；`kern_stack_top()`：由 `kern_virt_base + kern_size` 派生 | §3.2 / §3.3 / §4.5 |
| —（Rust 侧符号） | `arena`：三条 v1 路径的八页交接区；`VmBootAllocator`：VM 启动期的取页游标 | §3.2.3 / §4.6 |
| —（Rust 侧符号） | `KERNEL_INFO`：一次性写入的 `.bss` 槽；`arch_boot_resume_v1`：v1 接收入口 | §3.7 / §4.1 / §4.5 |
