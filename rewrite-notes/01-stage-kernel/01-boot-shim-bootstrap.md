# 01 · 引导交接：三个接收对象、四条不变量与多条构造路径

> **前置概念**：读者知道固件/引导器会把机器交给操作系统，知道 CPU 上电后先跑一段固件代码，也知道地址空间切换后“地址”不再等于“内容”。不需要预先了解 Minix3 源码。
> **本篇范围**：从引导器交出控制权，到内核用 `kmain` 接收一份可验证的交接记录为止。链接布局、ELF 摆放、换栈进入高半的完整机制归 [02 篇](02-higher-half-kernel.md)；Rust 侧的设计理由归 Ch3，落地实现归 Ch4。
> **第一次读**：§1.0 → §1.1 → §1.2 → §1.3 → §2.0 → §2.1 → §2.2；§1.4/§2.3 是章末自检。其余小节按主题查证，第二遍再读。

## 1. 概述

一次引导交接的成败，往往不取决于跳转指令本身，而取决于跳转之后内核还能不能拿到正确的数据。引导侧交给 `pre_init` 的原始信息与内存表都只是“当时有效”的输入；内核必须先把它整理成暂存，再复制成自己的最终全局。

### 1.0 问题与范围

内核接手时只面对三个问题：**带什么**、**何时带**、**带成什么形状**。带什么，是引导侧已经放在内存里的那组数据；何时带，是内核必须在这些数据还有效时把它复制走；带成什么形状，是复制之后内核能直接消费的结构，而不是继续信任原始指针。

本篇把这三个问题收在“交接”这个词上。交接不是一次跳转，而是一次**责任转移**：跳转之前，原始信息由引导侧提供；`pre_init` 在内核文件作用域里整理出一份暂存副本；`kmain` 再把它复制到 `.usermapped` 节里的全局 `kinfo`（节名布局归 [02 篇](02-higher-half-kernel.md)）；boot 进程镜像表字段 `kinfo.boot_procs` 则由内核自带的 `image[]` 覆盖。判据不靠口头承诺，而靠四条接收侧不变量（§1.2）和多条构造路径的共同接收形状（§1.3）。三个接收对象与四条接收侧不变量分别在 §1.1、§1.2 展开。

范围边界要先说清。`cstart` 内部初始化归 [03 篇](03-kmain-cstart.md)；链接布局、ELF 摆放、进入高半归 [02 篇](02-higher-half-kernel.md)。本篇的下游边界是 `cstart`（只核对复制之后的顺序）；构造侧（产生引导数据的一侧，§1.2 展开）只追到字段来源所需，不展开 `cstart` 内部。

### 1.1 接收对象：三件套

内核在交接时要分别对待的是三个接收对象，不只是跳转地址。

下面以 x86-32 参考路径为例。第一个对象是暂存 `kinfo`（类型 `kinfo_t`）。`pre_init` 在内核文件作用域里构建一份暂存 `kinfo`，返回暂存地址，再由启动汇编中的 [multiboot_init](minix3/minix/kernel/arch/i386/head.S) 将返回值交给 `kmain`（接收侧形参名为 `local_cbi`，签名见 §2.0）；`kmain` 在入口把它复制到 `.usermapped` 全局 [kinfo](minix3/minix/kernel/usermapped_data.c:kinfo)。为什么它不能当最终全局？因为后续代码只认 `.usermapped` 的最终全局；暂存副本只在 `pre_init` 到 `kmain` 之间被当作依据（§1.2 的 I1）。节名归 [02 篇](02-higher-half-kernel.md)。

`kinfo_t` 的类型定义在 [param.h](minix3/minix/include/minix/param.h)。它装着三类载荷：引导参数（multiboot 信息头 `mbi`）、内存与模块清单（`memmap`/`mmap_size`、`module_list`）、键值串（`get_parameters` 经 `mb_set_param` 写入、`env_get` 读取的 `param_buf`）。另有一个零值的 `boot_procs` 字段（即 boot 进程镜像表；`kmain` 随后用内核自带的 `image[]` 覆盖全局 `kinfo.boot_procs`）；逐字段细节见 §2.2。它是接收侧最完整的结构，也是 `kmain` 第一段要复制的主体；这里只列接收相关字段，全集见 [param.h](minix3/minix/include/minix/param.h)。

第二个对象是 `kmessages`。它有两处实体：[pre_init.c](minix3/minix/kernel/arch/i386/pre_init.c) 的文件作用域暂存缓冲、[usermapped_data.c](minix3/minix/kernel/usermapped_data.c) 的最终全局；另有一个 `kinfo_t` 里指向暂存缓冲的 `kmessages` 字段（源码宏别名 `kmess`）；[glo.h](minix3/minix/kernel/glo.h) 的 `#define kmess kmessages` 只是源码别名。[pre_init](minix3/minix/kernel/arch/i386/pre_init.c:pre_init) 在内核文件作用域里放这份 BSS 缓冲（未初始化数据段）承载内核消息，[get_parameters](minix3/minix/kernel/arch/i386/pre_init.c:get_parameters) 的形参 `cbi`（`pre_init` 以 `&kinfo` 传入）的 `kmess` 字段指向它。[kmain](minix3/minix/kernel/main.c:kmain) 在入口把它复制到 `.usermapped` 全局 [kmessages](minix3/minix/kernel/usermapped_data.c:kmessages)。为什么暂存 `kmessages` 不能当最终全局？后续诊断输出只认 `.usermapped` 全局 `kmessages`，暂存缓冲里是 `pre_init` 阶段已写下的消息；不复制就会丢失。内核代码中 `kmess` 是别名，最终全局对象名是 `kmessages`；后文写「全局 `kmess`」时指同一个最终全局，只是用源码别名指称（§1.2 的 I1）。

第三个对象是内核的 `image[]`。为什么内核自带表不是引导器载荷？它的元素类型是 [boot_image](minix3/minix/include/minix/type.h)（进程镜像条目，字段含进程号、名字与装载区间）。`image[]` 定义在 [table.c](minix3/minix/kernel/table.c:image)、声明在 [glo.h](minix3/minix/kernel/glo.h)，`kinfo.boot_procs[]` 与它元素类型相同。`kmain` 不重新构造进程镜像表 `image[]`，而是用 `image[]` 整段覆盖全局 `kinfo.boot_procs`。暂存 `kinfo` 未写 `boot_procs`，复制过来是零值；唯一来源是内核 `image[]`。它随内核镜像常驻，不存在暂存/最终窗口；同尺寸核对留 §1.2。

### 1.2 四条不变量

四条不变量不是口号，而是四条可以在 C 代码里逐条指认的接收侧条件。下文「构造侧」指产生引导数据的 C 路径；「发送侧」在 Ch3 指 Rust 重写中产生并交出引导数据的一侧，二者不是同一角色。

| 编号 | 名称 | 判据 | 破坏形态 |
|---|---|---|---|
| I1 | 复制先于使用 | [`kmain`](minix3/minix/kernel/main.c:kmain) 在 BSS 自检之后、使用引导数据之前先把 `local_cbi` 复制进全局 `kinfo`，再把 `kinfo.kmess` 指向的暂存 `kmessages` 复制进全局 `kmess`，然后才使用 | 把 `pre_init` 文件作用域暂存当最终全局，读到 `kinfo`/`kmess` 暂存副本 |
| I2 | 形状一致 | `sizeof(kinfo.boot_procs) == sizeof(image)`，随后用 [`image[]`](minix3/minix/kernel/table.c:image) 覆盖 `boot_procs` | 两段尺寸不等，`memcpy` 越界或截断 |
| I3 | 下游顺序 | [`cstart`](minix3/minix/kernel/main.c:cstart) 在复制之后、下游进程初始化之前运行（符号落点见 §2.1） | `cstart` 先于复制运行，读到不含引导器数据的 `kinfo` |
| I4 | 缺省有来源 | `board` 键（[`BOARDVARNAME`](minix3/minix/include/minix/const.h)）由构造侧（产生者，`pre_init`）在交接前写入；`kmain` 只经 [`env_get`](minix3/minix/kernel/main.c:env_get) 取键并交给 [`get_board_id_by_name`](minix3/minix/include/minix/board.h:get_board_id_by_name) 做名字→板号映射 | 缺省没有构造侧来源；未知非空 `board` 名被当成板号 0；键缺失时 `env_get` 返回 NULL 并穿过 `kmain` 进入无守卫的 `strncmp` |

判据的代码路由：I1→§2.0，I2/I3/I4→§2.1。

两条 `memcpy` 把 `pre_init` 的文件作用域暂存收进 `.usermapped` 全局：第一次复制 `kinfo`，第二次复制它指向的 `kmessages`；先复制后使用构成 I1。`assert(sizeof(kinfo.boot_procs) == sizeof(image))` 与整段 `memcpy` 的判据是“尺寸相等时整段覆盖、不等时断言失败”（I2）：若断言被绕过才越界或截断。`cstart` 必须在复制之后、下游进程初始化之前运行（下游边界 `BKL_LOCK`/`proc_init` 见 §2.1；I3），其内部归 [03 篇](03-kmain-cstart.md)；`board` 键由构造侧 `pre_init` 写入，`kmain` 只做映射（I4），完整的 `env_get`→NULL→`strncmp` 链在 §2.1。

四条不变量覆盖的是“交接是否成立”，不是“交接之后系统是否跑得起来”。进入高半是交接前的前置（[02 篇](02-higher-half-kernel.md)）；而后者（系统能否跑起来）还包括 [03 篇](03-kmain-cstart.md)的初始化与 [11 篇](11-scheduling-primitives.md)/[12 篇](12-ipc-core.md)（调度与 IPC）的内容。

### 1.3 三架构对照：实现各异，语义同一

交接的接收侧是同一种 `kinfo_t` 形状；差异全在构造侧——谁把引导数据（`kinfo` 与 `kmessages` 暂存）准备好、以什么方式交给 `kmain`。本篇对照的 C 侧路径有两条（x86-32、earm），分属两个 CPU 架构；riscv64 在 Minix3 的 C 源里没有实现——但它是本书 Rust 侧的真实目标之一，所以本节按同一契约给一条**示意**路径，用来说明契约如何适用到第三个目标。全书的构造路径全集见 Ch3 §3.6；数据获取（取件）抽象见 Ch3 §3.5，落地实现见 Ch4。

| 构造路径 | CPU | 引导器交给内核的 | C 侧构造落点 | 接收形状 |
|---|---|---|---|---|
| x86-32 | i386 | Multiboot：引导器备好的 `multiboot_info_t`（`ebx` 指向） | [pre_init](minix3/minix/kernel/arch/i386/pre_init.c:pre_init)(`u32_t magic, u32_t ebx`) → [get_parameters](minix3/minix/kernel/arch/i386/pre_init.c:get_parameters) 整体抄入 `mbi`（multiboot 信息头） | `kmain` 的 `kinfo_t` |
| earm | ARM 32 位 | bootargs 键值串（`argv[1]`，其中一键是 `board_name=`） | [pre_init](minix3/minix/kernel/arch/earm/pre_init.c:pre_init)(`int, char **`) → [set_machine_id](minix3/minix/kernel/arch/earm/pre_init.c:set_machine_id) 解析板名；随后 `pre_init` 调 [get_parameters](minix3/minix/kernel/arch/earm/pre_init.c:get_parameters)（首句 `setup_mbi`）把 bootargs 整理为 multiboot 形状 | `kmain` 的 `kinfo_t` |
| riscv64（示意） | riscv64 | 引导器/固件按约定传入（本教程不展开） | （示意）同一形状的 `pre_init` 填同一个 `kinfo_t` | `kmain` 的 `kinfo_t` |

**实现各异**：x86-32 拿到的是引导器已经整理好的 Multiboot 结构，[get_parameters](minix3/minix/kernel/arch/i386/pre_init.c:get_parameters) 开头一条 `memcpy((void *) mbi, (void *) ebx, sizeof(*mbi))` 整体抄入；earm 拿到的只是一串引导器键值对（其中一键是 `board_name=`），[set_machine_id](minix3/minix/kernel/arch/earm/pre_init.c:set_machine_id) 先据它定板号，[get_parameters](minix3/minix/kernel/arch/earm/pre_init.c:get_parameters) 首句调 `setup_mbi` 把 bootargs 整理成 multiboot 结构（`mbi->cmdline = (u32_t) bootargs`），好让后面的代码与 x86-32 共用同一套写法。取件方式完全不同，填出的字段却一一对应：内存区间、模块、键值串（板名以 `BOARDVARNAME` 为键写入 `param_buf`）。

**语义同一**：无论哪条路径，`kmain` 收到的都是同一种 `kinfo_t` 形状，§1.2 的四条不变量对每条路径同一适用。

**示意（Minix3 C 源中不存在的构造路径；riscv64 是本书 Rust 侧的真实目标之一）**：这段按 earm 的流程演示契约，不表示 riscv64 从 bootargs 启动。按契约层的顺序是：先确定板名，再整理引导参数，随后写 `board` 键并填暂存 `kinfo`，最后 `pre_init` 返回 `&kinfo`；其中“解析板名”“整形 bootargs”两步借自 earm。三个接收对象最终要呈现的形状与两条真实路径相同，因此 §1.2 的 I1–I4 原样适用；这里不再展开函数体。

发送侧的路径分类与命名是 Rust 重写的设计（Ch3 §3.6），本节只对照两条真实路径与一条示意行。

### 1.4 章末掌握物

读到这里，先遮住下表的“答案要点”列自答，再逐行核对整张表。本篇对照的构造路径（x86-32、earm 两条已证实的 C 侧路径 + riscv64 一条示意）共用 §1.3 的同一接收形状，因此 I1–I4 对每条路径同一适用。

| 组 | 项 | 自检问题 | 答案要点 | 回指小节 |
|---|---|---|---|---|
| 接收对象 | 暂存 `kinfo`（`kinfo_t`） | 谁产生、谁消费、在哪个窗口内可用？ | `pre_init` 在内核文件作用域暂存中构建，`kmain` 复制到 `.usermapped`；暂存只在 `pre_init` 到 `kmain` 之间可用，最终全局是 `.usermapped` 副本 | §1.1 |
| 接收对象 | 暂存 `kmessages`（别名 `kmess`） | 谁产生、谁消费、在哪个窗口内可用？ | `pre_init` 暂存产生，与暂存 `kinfo` 同窗口；`kmain` 入口复制到 `.usermapped`；漏复制则诊断输出失去来源 | §1.1 |
| 接收对象 | `image[]` | 谁产生、谁消费、在哪个窗口内可用？ | 内核自带，`kmain` 用它覆盖 `boot_procs`；`image[]` 随内核镜像常驻，不存在暂存/最终窗口；不是引导器载荷 | §1.1 |
| 不变量 | I1 | 复制先于使用的判据是什么？ | `kmain` 在 BSS 自检后先复制 `local_cbi`，再复制 `kinfo.kmess` 指向的 `kmessages`，然后才使用 | §1.2 |
| 不变量 | I2 | 形状一致的判据是什么？ | `sizeof(kinfo.boot_procs) == sizeof(image)` 后用 `image[]` 覆盖 | §1.2 |
| 不变量 | I3 | 下游顺序的判据是什么？ | `cstart` 在复制之后、下游初始化之前 | §1.2 |
| 不变量 | I4 | 缺省有来源的判据是什么？ | `board` 键由构造侧 `pre_init` 在交接前写入 | §1.2 |
| 构造路径 | x86-32 | CPU 架构、引导器传入、接收形状？ | i386 / Multiboot / `kmain` 的 `kinfo_t` | §1.3 |
| 构造路径 | earm | CPU 架构、引导器传入、接收形状？ | ARM 32 位 / bootargs / `kmain` 的 `kinfo_t` | §1.3 |
| 构造路径（示意） | riscv64 | CPU 架构、引导器传入、接收形状？ | riscv64 / 引导器约定传入（示意）/ `kmain` 的 `kinfo_t` | §1.3 |
| 缺项 | 汇总 | 本表是否缺行？ | 缺项：无（三件套、四条不变量、两条真实路径行与一条示意行均齐） | — |

三问的回收点：§1.1 回收“带什么”，§1.2 的 I1 回收“何时带”、I2 回收“带成什么形状”；I3 把“何时带”延伸到下游边界，I4 补齐“带什么/带成什么形状”的来源完整性（缺省从何而来）。三问只做开场，I1–I4 是完整判据。

如果某一行答不出来，回到对应小节。整张表都能答出来，说明 Ch1 的概念契约成立；Ch2 只挑其中与 `kmain` 接收段直接相关的语句核对，不逐行兑现这十一行。

#### 小结

接收对象有三个，四条不变量判断交接是否成立；构造路径实现各异（x86-32 与 earm 两条真实，riscv64 示意）、语义同一；全书路径全集见 Ch3 §3.6。这一结论是后续设计章不再重述的总纲；下一章把这四条判据落到 `kmain` 的接收代码。

## 2. C 源码分析

把 Ch1 的四条不变量落到代码，核心在 `kmain` 的接收段。它没有先解析引导器格式，也没有先初始化设备；它在 BSS 自检之后先做两次 `memcpy`。为什么是复制，而不是把 `pre_init` 的暂存当最终全局？

### 2.0 接收点：kmain 的第一段

[`kmain`](minix3/minix/kernel/main.c:kmain) 的签名是 `void kmain(kinfo_t *local_cbi)`。`local_cbi` 是 `pre_init` 返回的文件作用域暂存 `kinfo`；它不是 `.usermapped`（02 篇定义的共享映射节）最终全局（§1.2 的 I1）。入口先完成 BSS 自检（细节归 [03 篇](03-kmain-cstart.md)），随后直接复制而不是解析；这一段要防的失败是复制先后与源选择，不是字段多少；这一段兑现 I1。

```c
/* 代码引用，minix3/minix/kernel/main.c:kmain */
void kmain(kinfo_t *local_cbi)
{
  ...
  /* save a global copy of the boot parameters */
  memcpy(&kinfo, local_cbi, sizeof(kinfo));
  memcpy(&kmess, kinfo.kmess, sizeof(kmess));
```

第一次 [`memcpy`](minix3/minix/kernel/main.c:kmain) 把整个 `kinfo_t` 复制到全局 `kinfo`；第二次 [`memcpy`](minix3/minix/kernel/main.c:kmain) 把 `kinfo.kmess` 指向的消息缓冲复制到全局 `kmess`。两次复制的关系可以逐行拆开：

| 复制 | 源 | 目标 | 长度 |
|---|---|---|---|
| 第一次 | `local_cbi`（`pre_init` 暂存 `kinfo`） | `.usermapped` 全局 `kinfo` | `sizeof(kinfo)` |
| 第二次 | `kinfo.kmess` 指向的 `pre_init` 暂存 `kmessages` | `.usermapped` 全局 `kmess` | `sizeof(kmess)`（目标缓冲 `struct kmessages` 的大小，不是指针大小） |

第二次的源地址是从刚复制好的全局 `kinfo` 里读出来的：先有第一次复制，第二次才有正确的 `kinfo.kmess`。两次复制的目标都是 `.usermapped` 最终全局，源都是 `pre_init` 的文件作用域暂存。复制完成后，后续代码只使用全局 `kinfo`/`kmess`，不再使用 `local_cbi`。

这里的失败形态不是“少复制一个字段”，而是复制链断在哪一步：如果跳过第一次 `memcpy`，全局 `kinfo` 不含 `pre_init` 暂存数据；如果把 `local_cbi` 当最终全局，读到的是文件作用域暂存副本。第二次 `memcpy` 漏掉，全局 `kmess` 缺该 BSS 缓冲副本。这些失败都不需要“硬件出错”，只要复制链错一步就会发生。这里只判“缺哪条不变量、坏在哪类数据”；设计取舍对照在 Ch3。

### 2.1 缺省来源、形状与顺序

承接 §2.0 已完成的两次复制后，本节只处理 I4/I2/I3，按 `kmain` 代码出现顺序（I4→I2→I3）展开，与 §1.2 的定义序不同：先确认板号缺省的构造侧来源，再确认 `image[]` 形状与覆盖，最后确认 `cstart` 作为下游边界的顺序。

**I4（缺省来源）**。`kmain` 在两次复制之后做板号映射（[machine](minix3/minix/kernel/usermapped_data.c:machine) 是 `.usermapped` 的机器信息全局）：

```c
/* 代码引用，minix3/minix/kernel/main.c:kmain */
machine.board_id = get_board_id_by_name(env_get(BOARDVARNAME));
```

这条调用链的关键是键缺失时的 NULL 穿透，逐段看：

```c
/* 代码引用，minix3/minix/kernel/main.c:get_value */
/* get_value 末尾 —— 键缺失时返回 NULL */
  return(NULL);
```

```c
/* 代码引用，minix3/minix/include/minix/board.h:get_board_id_by_name */
/* get_board_id_by_name —— 第一个名字读取是无守卫的 strncmp */
	for (x = 0; x < sizeof(board_id2name) / sizeof(board_id2name[0]); x++) {
		if (strncmp(name, board_id2name[x].name, 40) == 0) {
			return board_id2name[x].id;
		}
	}
	return 0;
```

[`env_get`](minix3/minix/kernel/main.c:env_get)(`BOARDVARNAME`) 取键（内部经 [`get_value`](minix3/minix/kernel/main.c:get_value) 查 `kinfo.param_buf`），键缺失时 [`get_value`](minix3/minix/kernel/main.c:get_value) 返回 NULL；[`get_board_id_by_name`](minix3/minix/include/minix/board.h:get_board_id_by_name) 在 `for` 循环里第一次读 `name` 就调用 `strncmp`，没有 NULL 守卫，因此 `env_get` 返回的 NULL 未经检查，作为实参传给 `get_board_id_by_name`，再进入其中无守卫的 `strncmp`。`strncmp` 的第三个实参 `40` 是 `board_id2name[].name` 的 `char[40]` 字段长度上限。循环走完仍未命中时函数 `return 0`，未知非空板名因此成为板号 0（§1.2 的 I4 破坏形态）。

`board` 键之所以存在，是构造侧 `pre_init` 在交接前写入的。i386 的构造侧用固定的 [BOARD_ID_INTEL](minix3/minix/include/minix/board.h:BOARD_ID_INTEL)，不涉及按板名查表的分支；`kmain` 仍统一调用 `get_board_id_by_name`；构造侧写入的是板名，`kmain` 读回后映射为同一板号（i386 上恒等往返）。ARM 这里只记一条不进入正常交接的边界：板名（即 `board_name=` 键的值）缺失或查表为 0 时，[set_machine_id](minix3/minix/kernel/arch/earm/pre_init.c:set_machine_id) 发 `svc #00`（ARM 的软中断，借引导器调试输出报告失败）；该通知来自 `POORMANS_FAILURE_NOTIFICATION`，此处没有安全退出路径，不进入正常交接。因此 I4 的判据是“缺省有来源”，不是“`kmain` 处理 NULL”。

**I2（形状一致）**。随后 `kmain` 用内核自带的 `image[]` 覆盖全局 `kinfo.boot_procs`（I1 复制过来时为零值；暂存 `kinfo` 未写 `boot_procs`）：

```c
/* 代码引用，minix3/minix/kernel/main.c:kmain */
assert(sizeof(kinfo.boot_procs) == sizeof(image));
memcpy(kinfo.boot_procs, image, sizeof(kinfo.boot_procs));
```

`image[]` 在 [table.c](minix3/minix/kernel/table.c:image) 中定义，是内核自带的进程镜像表（不是引导器载荷），`kinfo.boot_procs[]` 与它元素类型相同；`assert` 先确认两段尺寸一致，`memcpy` 再整段覆盖。尺寸不一致的后果见 §1.2 的 I2。

**I3（下游顺序）**。[cstart](minix3/minix/kernel/main.c:cstart) 在复制之后、[`BKL_LOCK()`](minix3/minix/kernel/spinlock.h)/[`proc_init()`](minix3/minix/kernel/proc.c:proc_init) 之前运行。`BKL_LOCK` 是大内核锁的加锁入口，`proc_init` 是进程表初始化；两者仅作下游边界标记；`BKL_LOCK` 的宏定义在 `spinlock.h`，`proc_init` 归 [06 篇](06-proc-init-boot-proc.md)，不在本篇展开。若 `cstart()` 先于复制运行，它读到的是尚未填入引导数据的 `kinfo`（§1.2 的 I3 破坏形态）。

三步顺序收成一张表：

| 步骤 | 动作 | 兑现 |
|---|---|---|
| 1 | `get_board_id_by_name(env_get(BOARDVARNAME))` 映射板号（缺省来源已由 `pre_init` 写入） | I4 |
| 2 | `assert(sizeof(kinfo.boot_procs) == sizeof(image))` 后 `memcpy` 覆盖 `boot_procs` | I2 |
| 3 | [cstart](minix3/minix/kernel/main.c:cstart)，之后才是 [`BKL_LOCK()`](minix3/minix/kernel/spinlock.h)/[`proc_init()`](minix3/minix/kernel/proc.c:proc_init) | I3 |

### 2.2 构造侧与接收侧共同字段

§2.0–§2.1 已给出 I1/I2/I4 的代码落点，但哪些 `kinfo_t` 字段承载这些判据与记账、缺一项会让哪条不变量失真？本节分两段：先看构造侧如何写入暂存，再给逐字段映射表。

构造侧以 **Minix3 的 i386 C 侧参考路径**为代表例：[pre_init](minix3/minix/kernel/arch/i386/pre_init.c:pre_init) → [get_parameters](minix3/minix/kernel/arch/i386/pre_init.c:get_parameters)。它解析 multiboot 参数与内存信息，把结果写入暂存 `kinfo_t`。下文节选里的 `cbi` 即 `pre_init` 传入的 `&kinfo`；`bootstrap_start`/`bootstrap_len` 的赋值在 [get_parameters](minix3/minix/kernel/arch/i386/pre_init.c:get_parameters) 前段，[add_memmap](minix3/minix/kernel/arch/i386/pg_utils.c:add_memmap)/[cut_memmap](minix3/minix/kernel/arch/i386/pg_utils.c:cut_memmap) 调用在函数后段，这里只展开扣减与页对齐时序。

earm 由其 `pre_init`/`get_parameters` 走另一套参数来源写入暂存 `kinfo`，riscv64 无 C 实现；本节不展开逐路径 memmap 构造差异，共同点仅为“写入暂存 `kinfo` 后由 I1 复制进入最终全局”。

先看 `get_parameters` 里记账写入的原文（[get_parameters](minix3/minix/kernel/arch/i386/pre_init.c:get_parameters)，省略与本节无关的行）。这里的 `kinfo` 是 `pre_init.c` 的文件作用域暂存变量，与 `cbi` 指向同一对象：

```c
/* 代码引用，minix3/minix/kernel/arch/i386/pre_init.c:get_parameters */
kinfo.kernel_allocated_bytes = (phys_bytes) &_kern_size;
kinfo.kernel_allocated_bytes -= cbi->bootstrap_len;

assert(!(cbi->bootstrap_start % I386_PAGE_SIZE));
cbi->bootstrap_len = rounddown(cbi->bootstrap_len, I386_PAGE_SIZE);
```

断言先确认 `bootstrap_start` 页对齐，再把 `bootstrap_len` 向下取整。结论：构造侧记账（含上述先扣减后页对齐时序）写入暂存 `kinfo`，随后由 I1 整体复制进入最终全局。反过来，构造侧把 `memmap`/记账字段写错，错误值也会随 I1 原样复制，接收侧据此得到结构完整但语义错误的内存视图。

[add_memmap](minix3/minix/kernel/arch/i386/pg_utils.c:add_memmap) 追加区间，[cut_memmap](minix3/minix/kernel/arch/i386/pg_utils.c:cut_memmap) 裁掉内核与引导模块占用的区间并更新 `memmap`/`mmap_size`。`get_parameters` 同时填 `bootstrap_start`/`bootstrap_len`：bootstrap 指 [02 篇](02-higher-half-kernel.md)定义的低地址、尚未分页的引导段，由 `_kern_unpaged_start`/`_kern_unpaged_end` 夹出，引导结束后按 [08 篇](08-system-init-boot-finish.md) 回收；本篇只核对其范围被写入并随 I1 复制。

记账字段 `kernel_allocated_bytes` 另起一步：先按 rounddown 前的 `bootstrap_len` 从 `_kern_size`（链接器导出的内核镜像大小；这类链接器符号由链接脚本按地址导出，取地址即取值）扣减。

`param_buf` 由 `get_parameters` 经 [mb_set_param](minix3/minix/kernel/arch/i386/pre_init.c:mb_set_param) 写入键值串。这些字段中，`memmap`/`bootstrap_*`/`kernel_allocated_bytes` 是构造侧交给接收侧的内存记账；`param_buf` 是键值串，不属于内存记账。

术语沿用 §1.2；发送侧的命名与分类见 Ch3 §3.6。下表 `I1` 为复制先于使用，`I2` 为形状一致，`I4` 为缺省有来源；`I3` 是顺序判据，不在字段表内。

接收侧形状同一：`kmain` 的 `kinfo_t`（形参名 `local_cbi`）。`mbi` 是 multiboot 形状的引导信息头（i386 由引导器提供，earm 由 [setup_mbi](minix3/minix/kernel/arch/earm/pre_init.c:setup_mbi) 整形），`module_list` 是模块表；两者都随 `kinfo_t` 整体复制，因此由 I1 保护。

字段若没有按 I1/I2/I4 的要求到达接收侧，对应不变量就会在字段层面失效。下表只列与 I1/I2/I4 及本篇构造侧记账相关的字段，**不是 `kinfo_t` 全集**（全集字段见 [param.h](minix3/minix/include/minix/param.h)）：

| 字段 | 构造/接收 | 对应判据 | 缺项后果 |
|---|---|---|---|
| `mbi` | 构造侧由 `get_parameters` 写入；接收侧随 `kinfo` 整体复制 | I1 | multiboot 形状的引导信息头丢失，后续模块/内存信息无法追溯 |
| `memmap` / `mmap_size` | 构造侧由 `add_memmap`/`cut_memmap` 写入并维护；接收侧随 `kinfo` 整体复制 | I1 | 内存区间为空或错裁，后续分配器无可用页 |
| `module_list` | 构造侧写入；接收侧随 `kinfo` 整体复制 | I1 | 模块区间错位，启动模块取错或取空 |
| `bootstrap_start` / `bootstrap_len` | 构造侧由 `get_parameters` 记账；随暂存 `kinfo` 整体复制进入最终全局 | 构造侧记账 + I1 | 引导段回收/边界判断失去依据，后续归 [08 篇](08-system-init-boot-finish.md) |
| `kernel_allocated_bytes` | 构造侧由 `get_parameters` 记账；随暂存 `kinfo` 整体复制进入最终全局 | 构造侧记账 + I1 | 内核静态占用字节缺失，后续内存管理少一项静态占用记账输入 |
| `kmessages`（别名 `kmess`）字段 | `pre_init` 传入 `&kinfo`，`get_parameters` 设 `cbi->kmess = &kmess`；接收侧随 `kinfo` 整体复制 | I1 | `kmess` 指针字段缺失，BSS 缓冲定位失败 |
| `kmessages` 消息缓冲区 | `pre_init` 文件作用域暂存；`kmain` 入口第二次 `memcpy` 到 `.usermapped` | §2.0 的第二次 `memcpy` / I1 | 缓冲区未复制，输出失去来源 |
| `boot_procs` | 暂存 `kinfo` 中为零值占位（**不是引导器载荷**）；`kmain` 断言同尺寸后用内核 `image[]` 覆盖全局 `kinfo.boot_procs`，唯一来源是 `image[]` | I2 | `boot_procs` 越界或截断，boot 进程镜像表读到错误条目 |
| `param_buf` | `get_parameters` 经 `mb_set_param` 写入键值串；接收侧随 `kinfo` 整体复制 | I1 | 键值串为空，`env_get` 读不到键 |
| `BOARDVARNAME`（`param_buf` 中的键） | 构造侧 `pre_init` 写入；`kmain` 通过 `env_get` 读取并映射 | I4，符号链见 §2.1 | 缺省来源缺失或未知非空名映射为 0，板号判据失效 |

表末行的 `BOARDVARNAME` 只写到「谁写入、谁读取、对应哪条不变量」，完整的 `env_get`→NULL→`strncmp` 符号链留在 §2.1。未列字段按篇章归属处理：链接布局/ELF/高半归 [02 篇](02-higher-half-kernel.md)，`cstart` 内部与 env 键填充归 [03 篇](03-kmain-cstart.md)，boot 循环归 [06 篇](06-proc-init-boot-proc.md)，bootstrap 回收归 [08 篇](08-system-init-boot-finish.md)。不在本篇主线上的字段（如 `minix_panicing`）和 `cstart` 内部 `env_get` 键（如 `VERBOSEBOOTVARNAME`）不进入本表。

### 2.3 代码接收清单（章末掌握物）

I1–I4 的判据回看 §1.2。Ch2 的代码接收检查清单只有五步，行序说明如下：前两步是 §2.0 的复制，其后三步按 `minix3/minix/kernel/main.c:kmain` 的代码出现顺序排列（I4 → I2 → I3），与 §2.1 的展开序一致。

| 步骤 | 检查点 | 对应不变量 | 出处节 |
|---|---|---|---|
| 1 | `kmain` 入口有 `memcpy(&kinfo, local_cbi, sizeof(kinfo))` | I1 | §2.0 |
| 2 | 紧接着有 `memcpy(&kmess, kinfo.kmess, sizeof(kmess))` | I1 | §2.0 |
| 3 | `BOARDVARNAME` 的缺省来源是 `pre_init`，`kmain` 只做名字→板号映射 | I4 | §2.1 |
| 4 | `assert(sizeof(kinfo.boot_procs) == sizeof(image))` 且随后用 `image[]` 覆盖 `boot_procs` | I2 | §2.1 |
| 5 | [cstart](minix3/minix/kernel/main.c:cstart) 在两次复制之后、[`BKL_LOCK`](minix3/minix/kernel/spinlock.h)/[`proc_init`](minix3/minix/kernel/proc.c:proc_init) 之前 | I3 | §2.1 |

这张表与 §1.4 的概念自检表分工不同：§1.4 问“接收对象/不变量/对照行齐不齐”，§2.3 问“代码里这五步在不在”。两张表都填得出来，Ch1/Ch2 的契约才算闭合；填不出来时，回到 §2.0–§2.2 的对应段落。

#### 小结

`kmain` 的两次 `memcpy`、`sizeof` 断言、`boot_procs` 覆盖、`cstart` 边界与 `env_get(BOARDVARNAME)` 的缺省来源，就是四条不变量的代码形态；发送侧的机制差异归 Ch3，Ch1/Ch2 只证明接收形状。三个对象的窗口是：`kinfo`/`kmessages` 从暂存到 `.usermapped`，`image[]` 随内核镜像常驻。

## 3. Rust 设计决策

前两章说明了交接必须复制、必须带来源、必须收敛，但没有回答用什么结构保证。本章回答四个问题：为什么是这四个类型、为什么所有权落在 `BootStorage`、为什么校验必须排成一条链、为什么两张内存表要分开且每字节有来源。它不是第 4 章接收代码的复述，而是把四条设计侧不变量变成可检查的类型与门。

标题里的「三个接收对象」就是这三份数据：内存表（`memmap`/`reserved_regions` 与来源记录）、内核位置记录（`kern_virt_base`/`kern_phys_base`/`kern_size` 三个标量）、接收构造（`KernelInfo`；`BootReport`/`BootHandoffV1` 是发送侧视图与 wire，不算接收对象）；本章的四个类型是承载这三个对象的 Rust 载体，不是第四个对象。标题里的「多条构造路径」指三条生产链加两条直核辅助面，与后文的两条接收构造路径不是同一层分类。

编号契约：本章 I1–I4 是**设计侧交接不变量**，与 §1.2 接收侧 I1–I4 同号不同义；正文用「设计侧 I1」或 `D-I1` 限定，定义见 §3.2.1。

### 3.1 协议换代：项目侧替换 Multiboot，C 事实不动

01 只回答两问：从固件或引导器手里接过来的是什么？接过来之后交给谁？接过来的是**一次性的字节与标量**——内核 ELF、模块、内存图、平台描述符、参数；交给 02 的是 **wire 或 `BootReport`**。01 的语义边界到此为止：把字节解释成镜像、建立映射、进入高半，都是 02 的事。arena 是三条 v1 路径交接用的八页物理区（定义见 §3.2.3/§4.6）。三条 v1 路径 = 两条 UEFI 生产链 + riscv64 U-Boot shim；两个直核面 = riscv64/aarch64 的 bootface。

i386 C 路径仍是 Multiboot；earm 端口走 bootargs：`minix3` 的 i386 `head.S` 与 `pre_init.c` 取参方式没有变，earm 的 `pre_init.c` 从 bootargs 整形。本篇只讲项目侧启动链的换代，不把 UEFI/U-Boot 写成 C 事实。

换代把第一步的分工重新切开：

| 步骤 | C（Multiboot + MINIX boot2） | Rust（UEFI 路径） | Rust（U-Boot shim 路径；`FW_PAYLOAD` 直核形态不在本表，见接线状态小节末的例外条款） |
|---|---|---|---|
| 识别可执行文件 | ELF 头（本仓 boot2）或前 8KB 的识别头（GRUB 一类 Multiboot 引导器） | UEFI 的 PE/COFF 头（boot-shim 自身；被装载的 `kernel.elf` 仍是 ELF） | ELF 头 + U-Boot `bootelf` 约定 |
| 读内核与模块到内存 | 引导器代劳：`multiboot` / `load_mods` | boot-shim 自己读：`SimpleFileSystem` 协议 + `loader::KERNEL_PATH` / `MODULE_NAMES` | U-Boot 代劳读文件（`fatload`），boot-shim 按 `BootFileTable` 查地址 |
| 内存布局 | 引导器填 `mbi.mmap_*`；内核遍历 | boot-shim 自己取固件内存图，分成可用表与保留表（交付形状见 §3.2，分流规则见 §4.2） | 读 DTB `/memory` 节点的 `reg`，同样分成两张表 |
| 传递参数 | 寄存器 + `multiboot_info_t` | arena 基址（入口寄存器约定见 §4.1）；`BootHandoffV1` 已序列化进 arena，根页表物理地址在信封的运行期字段里 | 同 UEFI 的协议与形状，入口寄存器见 §4.1 |
| 退出固件服务 | 无此步骤（引导器早已离开） | 必须调 `ExitBootServices`：boot-shim 跑在 Boot Services 的环境之内，得在某个时刻主动声明不再需要它；声明之后读文件、分配内存、固件控制台输出三类服务全部失效 | 无此步骤（U-Boot 已把控制权交出去） |

分工的落点是两层：**架构层**负责与固件对话——UEFI 服务（文件、页/池分配、内存图与 `ExitBootServices`）、U-Boot 文件表与 DTB、OpenSBI 的启动约定；**通用层**住在 `minix-boot`——`BootStorage`、wire 编解码、校验与来源审计。固件机制留在架构实现，通用层只表达 OS 语义，这就是“为什么固件机制不能进入通用层”的答案。

被审视的另一路径与结论（三否一采）：

| 方案 | 结论与理由 |
|---|---|
| 改用 Multiboot2（新一代规范，不是位宽扩展） | 否决：两个新架构没有等价协议；`head.S` 那套“引导器填结构体 + 寄存器传参”在 aarch64/riscv64 上要各写一份，等于三份引导协议 |
| 各架构独立引导（x86 沿用 Multiboot、ARM 与 RISC-V 各自沿用固件与引导器接口） | 否决：分叉的是架构名，不是语义——这五步里只有“接收引导参数”随引导器变，退出固件服务的差异由引导面形态吸收；重写把取数收进 §3.5 的取件抽象，其余步骤共享同一套语义 |
| 内核自带 stub（UEFI 形态：把 boot-shim 链接进内核镜像） | 否决，理由是依赖方向：boot-shim 与内核并成一个二进制，内核就得认识固件类型、把 `uefi` 拉进自己的依赖表，与 §3.5“内核不依赖引导层”的单向边界冲突 |
| 内核自带 stub（opensbi 形态：固件直接跳下一级镜像） | **采纳**：它就是 §3.6 的直核自引导形态（riscv64 真板 `FW_PAYLOAD`、QEMU `-kernel`；aarch64 `-kernel` 测试通道）。它不违反依赖方向——`kernel-image` 反向依赖的是 boot-shim 的库函数（取件表、memmap 源），不是引导器产物 |

直核形态涉及两个容易混的词，先各给一句定义：**取件表** = `BootFileTable` 这个文件索引结构；**取件库** = boot-shim 导出的装载辅助函数。两种取件来源是 UEFI `SimpleFileSystem` 与 U-Boot 表，这是来源分类，不是一条新的启动路径。

#### 3.1.1 接线状态

> **现状标注（本篇接线状态的权威表；其余各节再提到接线状态，都指向这里）**：上面第一张表描述架构终态；第二张表是另一路径的裁决记录。当前各固件路径的接线状态如下。
>
> | 路径 | 接线状态 | 覆盖与理由 |
> |---|---|---|
> | x86_64 / aarch64 UEFI 生产链 | 已接线：boot-shim 建根 + v1 arena + 跳独立 `kernel.elf` 高半入口 | 载荷形状见 §3.2 开头 C 全局 `kinfo` → Rust 显式交接一段；接线状态以本表为准，机制见 [02 篇](02-higher-half-kernel.md) 的 4.5 节 |
> | riscv64 U-Boot shim | 已接线：U-Boot 用 `bootelf` 装载 `riscv64-uboot-shim`，shim 建根后跳进 `kernel-uboot` 的高半入口 | 门脚本 [test-riscv64-uboot-shim.sh](os/qemu-tests/test-riscv64-uboot-shim.sh) 的六个串口路标全部出现（路标清单见该脚本） |
> | riscv64 UEFI shim | **未接线**，原因是工具链事实而非工程欠账：Rust 编译器至今没有提供 riscv64 的 UEFI 目标 | 该路径当前未接线；原因只有工具链事实 |
> | riscv64 直核自引导 | 辅助/嵌入式形态（非主线）；QEMU 的 [test-kernel-image-riscv64-bootface.sh](os/qemu-tests/test-kernel-image-riscv64-bootface.sh) 走它 | 它是硬件规范支持的真实形态，但该门只验证 DTB 表址与模块定位失败的错误路径；“启动成功”的主线证据是 riscv64 U-Boot shim 的六路标门 |
> | aarch64 直核面 | 测试通道，无专用启动门脚本；由 [test-smp-aps-aarch64.sh](os/qemu-tests/test-smp-aps-aarch64.sh) 用 `-kernel` 驱动 | 判据是 SMP 交付，不是启动路标门。**形态由构建产物决定**：该门用 `fw-aarch64-none` 编出的直核产物；UEFI 盘面装的是 `fw-aarch64-uefi-recv` 产物 |
>
> 本表按路径列，不是路径计数：第一行覆盖两条 UEFI 路径，`riscv64 UEFI shim` 行是未接线路径。

> **两个 aarch64 产物（设计裁决）**：仓库产出两个 aarch64 `kernel-image` 变体——直核 `fw-aarch64-none`（`bootface_a64` 自引导，`-kernel` 门用）与盘面 `fw-aarch64-uefi-recv`（v1 接收臂，`xtask image --arch aarch64` 装盘用）。形态由编译期分叉，不在运行期靠 `x0` 判别：`x0` 零值不是任何固件承诺，一旦某个加载器在 `x0` 放非零或零值就会把形态判反。

> **例外条款的背景**：RISC-V 的固件形态规范（OpenSBI 的 `FW_PAYLOAD` 模式）允许把下一级镜像打包进固件本体，boot 时固件直接跳进 S-mode 目标——真板上这类极简装机（省掉 U-Boot 与文件系统）不需要引导器存在，QEMU 的 `-kernel` 模拟的正是这个时序。所以“引导面长在内核镜像里”是硬件规范支持的真实形态。§3.1 分工表的 U-Boot shim 那一列描述的是 U-Boot shim 路径（`opensbi_helpers::prepare_boot`，由 `uboot_main` 调用）；各路径的接线状态见上面的现状表。

### 3.2 按值交接与字段台账

C 里 `kinfo` 是内核文件作用域的暂存全局对象。`pre_init.c` 开头就定义 `kinfo_t kinfo;`，`get_parameters(ebx, &kinfo)` 往里填，`pg_utils.c` 里的记账函数通过 `cbi` 形参收到它的地址，`pre_init` 返回 `&kinfo`，`kmain` 先把指针内容复制到全局副本，之后用全局副本。整条链上传递的是**地址**，而地址之所以有效，是因为所有代码都在同一个地址空间里、链接成同一个镜像。

Rust 侧把这份共享状态改为一段**显式交接**。先把四个类型的角色边界摆在一起：

| 类型 | 形态与可见性 | 谁构造 | 提交与生命周期规则 |
|---|---|---|---|
| `BootReport<'_>` | 发送侧借用视图；字段是 `&'a [T]` 切片加三个标量 | 发送侧从 `BootStorage` 或调用方切片构造 | 不拥有载荷，`'a` 不得跨过交接；跨镜像前必须序列化 |
| `BootHandoffV1` | `#[repr(C)]` 固定宽度 wire；只含标量与 `byte_len` 描述符 | 发送侧序列化进 arena；运行期字段在根切换后原地补写 | 住 arena，一次性；接收侧按固定偏移解码，wire 上没有任何指针 |
| `BootStorage` | **字段私有**的定长存储；五个 `fill_*` 族覆盖六类载荷 | 发送侧在栈上或静态区构造 | 每族 `fill_*` 只接受一次调用；写与提交是一步；`report()` 只暴露已提交前缀 |
| `KernelInfo` | **字段全 `pub`** 的进程内快照；切片为 `&'static [T]` | 接收侧从已落盘的 `.bss` 落地区构造，随后跑校验 | 没有唯一构造函数，也没有隐藏入口；内核 `.bss` 里唯一的 `KERNEL_INFO` 槽（存放 `KernelInfo` 的全局槽）只写一次，之后的读者共享同一份 `'static` 快照 |

四个类型不合并：`BootReport` 尚未宣称 RAM 权威，`KernelInfo` 在构造时绑定 `authority`；合并会让 `authority_has_source_record` 退化成自洽检查。

这条主线用五行说清；这五行对应 §3.2.1、§3.2.3–§3.2.4 与 §3.3；参数表分歧见 §3.2.2，第一次读可以只跟这五行：

1. 发送侧只构造 `BootReport<'_>`：它借用 `BootStorage` 或调用方给的切片，不拥有载荷。
2. 三条 v1 路径把 `BootReport` 序列化进 arena 的 `BootHandoffV1` 信封；两个直核路径跳过 wire，直接在同镜像内传递借用视图。
3. 接收侧把切片深拷进内核 `.bss` 的落地区：v1 路径走 `decode_envelope` 加 `store_kernel_info`，直核路径走 `store_boot_report`。
4. 深拷完成后，接收侧构造 `KernelInfo` 的**唯一实例**（不是唯一构造入口）；它的切片字段都是 `&'static [T]`，指向 `.bss` 落地区，不指向发送侧内存。
5. 两张内存表（`memmap`、`reserved_regions`）加 `SourceRecord` 记录来源；`authority` 说明这份内存图来自 DTB 还是 UEFI 快照。

**维度一：通道形态**随引导形态变：三条 v1 路径走跨镜像跳转，两个直核面走同镜像内调用。x86_64 与 aarch64 的 UEFI 链都走跨镜像跳转：boot-shim 建好自举根、开分页，把一块八页 arena 的物理地址递给独立 `kernel.elf` 的高半入口（入口寄存器见 §4.1）；接收方从 arena 解码六个分区、落进自己的 `.bss`，再走只增量的高半 resume。riscv64 的 U-Boot shim 走第三条跨镜像 v1 路径（同样只递 arena 基址，入口寄存器见 §4.1）；riscv64 的直核自引导没有独立 shim，引导面在同一镜像内直接调 `arch_boot`。

**维度二：载荷内容**（送出的是什么）不随通道形态变：必须按值深拷进接收方的私有存储，不能靠指针跨边界存活。理由：跨镜像时两个分别编译的二进制各有自己的 `.bss`，指针在接收方指向完全无关的内存，连 `&'static KernelInfo` 也只保证生命周期、不保证页在对方页表里被映射；直核面虽然没有跨镜像指针，但同一套落地区把两种形态收成一条路径，也让“先写进 store 再消费”成为统一次序。按写进 store 的方式分两族：v1 三条路径的切片由固定分区与 `byte_len` 描述符重建，接收方按分区偏移与元素类型解码、不再解释裸 `(ptr, len)`；两个直核面的切片由发送侧 `BootReport<'_>` 借用给出，接收侧落 `.bss` 后再构造 `KernelInfo`，没有 wire 解码步骤（§4.4）。

> **交接形状（现状口径）**：x86_64 与 aarch64 的 UEFI 生产链采用独立镜像交接（§3.6），形状与快照口径见 [kernel_info.rs](os/libs/minix-boot/src/kernel_info.rs)；riscv64 各路径的接线状态见 §3.1.1。

#### 3.2.1 字段台账：每个字段进哪个载体

四条设计侧不变量先在这里定名：D-I1 值可跨镜像（指针/句柄不可，wire 只写固定宽度标量与字节分区）；D-I2 来源可追溯（每个投影字节由 `SourceRecord` 解释，`authority` 独立）；D-I3 所有权明确（`BootStorage` 单所有者，每族 `fill_*` 只接受一次）；D-I4 校验先于消费（接收侧在建表/映射/分配之前完成门链）。后文按此名引用。

拿到一个新字段，先问三件事：它跨不跨镜像？跨镜像时进 wire 的标量还是分区？接收侧能不能自己推导？下表按 wire / `BootStorage` / 接收侧三个载体给出现役字段的判断：

| C 来源 / 概念 | 载体 | 判断理由 |
|---|---|---|
| `memmap`、`reserved_regions` | wire 分区 + `fill_map_tables`；接收侧 `.bss` | 两个列表都要跨镜像按值交付；`fill_map_tables` 一次提交两张表，避免两表来自不同一轮分类 |
| `module_list`（Rust `boot_modules`） | wire 分区 + `fill_modules`；接收侧 `.bss` 与名字池 | 模块起点/长度是标量（长度裁到最后一个 PT_LOAD 文件尾，细节见 §4.3），名字是定长字节；接收侧要用 `'static` 名字构造 `BootModule` |
| `platform_sources` | wire 分区 + `fill_platform`；接收侧 `.bss` | 16 B 句柄（kind/len/phys_addr）可固定宽度写入；解析归 04 篇 |
| `param_buf` | wire 分区 + `fill_param`；接收侧 `.bss` | 字节缓冲，容量固定 1024；发送侧先规范化再提交 |
| `source_records` | DTB 与直核面走 `fill_source_records`；UEFI 面由分类器直写 wire；接收侧 `.bss`。记录字段见 §3.3 的 `SourceRecord` 11 字段表 | UEFI 的分类结果在 EBS（`ExitBootServices`）配对循环里已经写到 wire，再复制进 storage 只会多一道半提交面 |
| `authority` | wire 信封的 `ram_authority` 标量；直核面作为 `arch_boot` 实参；接收侧 `KernelInfo.authority` | 权威是枚举标签，不是指针；放进结构体后“图和它的声明”成为同一个值 |
| `kern_virt_base`、`kern_phys_base`、`kern_size` | wire 信封的三个标量；直核面的 `BootReport` 字段；接收侧 `KernelInfo` 字段 | 固定宽度标量；文件路径发送侧从 ELF 的 PT_LOAD 算出，两个直核面取链接期常量；接收侧不再解析 ELF |
| `entry_point` | 不进交接 | 发送侧只用来断言 `e_entry == kern_virt_base`；接收侧从 `kern_virt_base` 进入 |
| `user_sp`、`kern_stack_top`、`syscall_entry` | 不进 wire | 三者都能由接收侧的常量或访问器派生：`USER_STACK_TOP`、`kern_virt_base + kern_size`、`syscall_entry_va()` |
| 其余 C 字段（`mbi`、`mem_high_phys`、`mmap_size` 等） | 不进交接 | 退场或换载体，逐个去向见本节 23 字段表 |

被删的 23 个字段逐个的去向（20 行含 `mbi` 行，合并行按字段计）：

| C 字段 | 接管者 / 去哪了 | 依据 |
|---|---|---|
| `mbi` | 不进内核：UEFI/SBI 没有 Multiboot 结构体，交接信息由 [KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 另行承载 | — |
| `mem_high_phys` | 删除。C 里它是“最高物理地址”标量，有真实读者：恒等映射铺满整个 4 GiB 目录，靠它把 RAM 顶以上没有内存的段标成禁缓存；PCI 驱动另拿它找 RAM 之上的 MMIO 空洞。Rust 的 boot 恒等映射只覆盖最小窗口，帧分配器直接遍历 memmap 区域列表——这个标量在 Rust 里没有读者 | C 读者：[pg_identity()](minix3/minix/kernel/arch/i386/pg_utils.c)、[complete_bars()](minix3/minix/drivers/bus/pci/pci.c) |
| `mods_with_kernel` | 删除：Rust 不再把内核临时登记成第 M+1 个模块；C 侧 VM 仍用它给 boot 模块记账，内核布局由 `kern_phys_base`/`kern_size` 单独表达 | — |
| `kern_mod` | 删除：C 的 VM `pt_init` 用它定位内核物理段；Rust 由 `kern_phys_base`/`kern_size` 表达，不再保留该下标 | — |
| `kmessages` | 独立的内核消息/诊断设施 | [kmess.rs](os/kernel/src/kmess.rs) |
| `do_serial_debug` | 早期控制台初始化自己决定串口 | [early_console.rs](os/plat/src/early_console.rs) |
| `serial_debug_baud` | 同上（平台实现固定串口分频，不保留可调波特率状态） | 同上 |
| `minix_panicing` | 内核侧由 `PANIC_DIAG_ACTIVE` 维护互斥；boot-shim 的 panic 出口不承载该状态 | [register_panic_diagnostic](os/kernel/src/lib.rs) |
| `user_end` | C 侧是 `USR_DATATOP`；Rust 未回传该字段，也没有消费者 | [USER_STACK_TOP](os/libs/minix-types/src/types/boot.rs) 是用户栈顶的唯一权威 |
| `user_sp` | v10（设计裁决）删除：每路径都填 `USER_STACK_TOP`，接收侧改为直接读该常量 | 同上一行 |
| `boot_procs[]` | 内核侧从 `boot_modules` 构造 boot image 表 | [build_vm_handoff](os/kernel/src/vm_handoff.rs) |
| `nr_procs` / `nr_tasks` | 常量与表长度 | [NR_PROCS](os/kernel/src/proc_table.rs)、[NR_TASKS](os/kernel/src/proc_table.rs) |
| `release[]` / `version[]` | 内核构建身份，来源为 `minix-types` 里与 config.h 对位的固定字符串常量 | [misc.rs](os/kernel/src/misc.rs) 的 GET_KINFO 段、[kerninfo.rs](os/libs/minix-types/src/types/kerninfo.rs) |
| `vm_allocated_bytes` | VM 交接记录的字段 | [build_vm_handoff](os/kernel/src/vm_handoff.rs) |
| `kernel_allocated_bytes` | 同上（记录里的 `kernel_allocated_static`） | 同上 |
| `kernel_allocated_bytes_dynamic` | 同上（记录里的 `kernel_allocated_dynamic`，值来自 bump 分配器用量） | [boot_alloc_used_bytes](os/kernel/src/boot_alloc.rs) |
| `mmap_size` | 未映射为 Rust 字段：C 的遍历边界与中间空洞是定长数组布局的产物；Rust 的 `memmap` 是紧凑条目列表，`.len()` 只是条目数 | [MEMMAP_REGION_STORE_LEN](os/kernel/src/globals.rs) |
| `freepde_start` | 字段已从 handoff 与 `GET_KINFO` 载荷退场（删除论证见 §3.4.3） | [misc.rs](os/kernel/src/misc.rs) 的 `getinfo_kinfo` |
| `vir_kern_start` | 已随 GET_KINFO 载荷收窄删除；内核位置改由 `kern_virt_base` 承载 | [kern_info.rs](os/libs/minix-boot/src/kernel_info.rs) |
| `bootstrap_start` / `bootstrap_len` | 曾以 `(PhysBytes(0), 0)` + 硬断言携带，字段删除——误设回收区间的接口面随字段一起消失（论证见 §3.4.1） | §3.4.1 |

`nr_procs`/`nr_tasks`/`release`/`version` 的接管者是接收侧的常量/构建身份，不是 `KernelInfo` 结构字段；其余行的“接管者”可能是独立设施或内核内部结构；这四个字段虽不在 `KernelInfo` 结构里，但在 `GET_KINFO` 的 `KinfoStruct` 里仍是活字段。

`KernelInfo` 的语义载荷共 10 个字段（`report` 内 9 个 + `authority`），结构本身只有 `report` 与 `authority` 两个字段；这 10 个语义字段是：`memmap`、`reserved_regions`、`boot_modules`、`platform_sources`、`param_buf`、`source_records`、`authority`、`kern_virt_base`、`kern_phys_base`、`kern_size`。已删字段的去向见本节上方的 23 字段表。外部面还包括两种控制台（`EarlyConsole`/`KernelConsole`，见下文「两种控制台」段）。

上表列 23 个退场字段的去向，不是现役字段数；读表时只按现役 10 个语义字段核对。

**外部可见面的一条架构演进** `[ARCH: GET_KINFO 载荷收窄为五个有 Rust 读者的字段（user_sp/nr_procs/nr_tasks/release/version）+ 显式 4 B _padding 尾部对齐填充并保证零值，共 32 B；user_sp 固定为编译期 USER_STACK_TOP，C 在 ac_layout 下由 cstart 改写运行期值的分支未移植；其余字段由 GET_IMAGE/GET_MONPARAMS/GET_KMESSAGES 等分开提供]`：C 的 `GET_KINFO` 把整个 `struct kinfo` 拷给调用者（[do_getinfo.c](minix3/minix/kernel/system/do_getinfo.c) 的 `length = sizeof(struct kinfo)`）；Rust 只拷 32 字节的 [KinfoStruct](os/libs/minix-types/src/types/kinfo.rs)（一个 `i64`、两个 `i32`、两个 `[u8; 6]`，再加对齐 padding）。`KinfoStruct` 是 32 B 的 GET_KINFO 载荷，88 B 共享页 ABI 是 `MinixKerninfo`（[kerninfo.rs](os/libs/minix-types/src/types/kerninfo.rs)），两者不可混称。五个字段都有 Rust userland 读者：`nr_procs`、`nr_tasks`、`release`、`version` 由 IS（信息服务）读；`user_sp` 由 RS（重生服务器）的 exec 路径经 `GET_KINFO` 读（[user_sp](os/servers/rs/src/trap_api.rs)）。`vir_kern_start` 与 `freepde_start` 没有仓内读者，已随载荷收窄删除。

当前活着的 `user_sp` 只有 `KinfoStruct.user_sp`（GET_KINFO 载荷位）；`KernelInfo.user_sp` 是已删除的交接字段，两者同名不同物：前者是 GET_KINFO 的布局位，后者曾是交接结构字段。

C 侧至少有 dmp_kernel、procfs、pci 与 VM 四组（七个文件）活读取点：[dmp_kernel.c](minix3/minix/servers/is/dmp_kernel.c) 读四个字段，[procfs/root.c](minix3/minix/fs/procfs/root.c) 读 `nr_procs`/`nr_tasks`，[pci.c](minix3/minix/drivers/bus/pci/pci.c) 的 `complete_bars()` 读 `mem_high_phys`，VM 的 [main.c](minix3/minix/servers/vm/main.c)/[pagetable.c](minix3/minix/servers/vm/pagetable.c)/[utility.c](minix3/minix/servers/vm/utility.c)/[region.c](minix3/minix/servers/vm/region.c) 合计读 ≥11 个字段。Rust 收窄的是**这条系统调用的载荷**，不是“C 只有这些读者”：收窄后这些内容改由 `GET_IMAGE`/`GET_MONPARAMS` 与 `GET_KMESSAGES`/`VmBootHandoff` 承载，`mem_high_phys` 在 Rust 侧已不存在。

**两种控制台**：`EarlyConsole`（[early_console.rs](os/plat/src/early_console.rs)）是硬件输出通道——`minix-plat` 里的跨架构 trait，每架构至少实现 `write_byte`，启动与诊断输出经它直写串口；`KernelConsole`（[kmess.rs](os/kernel/src/kmess.rs)）是内核诊断收口——对应 C 的 `kputc`，把流经的每个字节先记进 10000 字节环形缓冲，再转发给当前架构的 `EarlyConsole` 实现，环内容经 `GET_KMESSAGES` 快照供用户态读取。前者管“字节怎么落到硬件”，后者在其上叠加“内核诊断的记录”。

几处需要展开的字段：

- `reserved_regions`：被分类器标成 `ReservedMapped` 的内存区间（`LOADER_CODE`/`LOADER_DATA`/`BOOT_SERVICES_CODE`/`BOOT_SERVICES_DATA`/`ACPI_RECLAIM`）；`Excluded`/`DevicePath`/`Side` 不进这份表。它的现行用途是 Direct Map 覆盖的候选（[dm_coverage.rs](os/kernel/src/dm_coverage.rs) 的 source 4）；建立 Direct Map（DM，见 §4.8）覆盖时必须列入。各条路径怎么产出这份列表见 §3.3。
- `platform_sources`：固件描述符来源列表（DTB / RSDP），按 boot-shim 的偏好排序，内核取第一个解析成功的源。每个 `PlatformDescSource` 是 16 B 句柄 `{ kind: PlatformDescKind, len: Option<NonZeroU32>, phys_addr: PhysBytes }`；`len = None` 表示生产者未记录 blob 长度。wire 侧仍写 `u32`：`None` 编码为 0，解码时 0 还原为 `None`，窗口构建回退到该地址所在的 2 MiB 片。解析归 `04-platform-discovery.md`，本篇只讲它怎么被放进结构体。
- `param_buf`：对应 C 的 `char param_buf[MULTIBOOT_PARAM_BUF_SIZE]`（1024）。它是 §2.2 字段表（`param_buf`/`BOARDVARNAME` 两行）在 Rust 侧的落点，发送侧由 `minix_boot::normalize_param_buf` 统一规范化：输入按 NUL 或 ASCII 空白分词，逐条要求可打印 ASCII 的 `key=value`；非 ASCII、无等号、空键与内部键（`ARCH`/`BOARD`）逐条拒绝；`ARCH` 由编译目标生成；`BOARD` 是保留键，没有生成者，任何来源都不伪造。

#### 3.2.2 参数表语义规约化：十条主表 + 两处单列

规约规则：按 NUL 或 ASCII 空白分词，逐条要求可打印 ASCII 的 `key=value`，拒绝非 ASCII/无等号/空键/内部键，整条丢弃；规则细节见 §3.2.1 的 `param_buf` 条。主表十处 + 表外两处（前导空白一处；`cttyline`/`cttybaud` 合为一处），合计十二处；用 `[ARCH: 参数表语义规约化；主表十条可观察分歧见本节]` 标出架构差异。两侧实现：C 的 [mb_set_param](minix3/minix/kernel/arch/i386/pre_init.c)，Rust 的 [normalize_param_buf](os/libs/minix-boot/src/boot_params.rs)。

| # | 分歧 | C 行为 | Rust 行为 | `GET_MONPARAMS` 可观察 |
|---|---|---|---|---|
| 1 | 重复键 | 删除任意位置的首条同名记录，再把新值追加到末尾；后写胜出且新记录移到末尾 | 首条生效、后者逐条拒绝 | C 返回后写值；Rust 保留首条并拒绝重复 |
| 2 | 外部 `ARCH=`/`BOARD=` 词 | `get_value` 大小写敏感，外部大写键与生成的小写键并存，不互相遮蔽 | 拒绝外部输入中与内部键大小写不敏感匹配的记录 | C 同时保留外部大写键与生成的小写键；Rust 只保留生成键 |
| 3 | `BOARD` | 无条件追加小写 `board=`；`get_value` 大小写敏感，外部大写 `BOARD=` 不会遮蔽它 | 不生成，任何来源都不出现 | C 同时可见 `board=` 与外部大写 `BOARD=`；Rust 无 `BOARD`/`board` 生成记录 |
| 4 | 容量耗尽 | 先删同名旧条，再因容量丢当前条；旧值也可能缺失，后面的词仍逐条再试 | 丢弃该条及其后全部记录 | Rust 中该条及其后的键都不出现；C 旧值与当前条都可能缺失，后续键仍在 |
| 5 | 内部键拼写 | 写小写 `arch=`/`board=` | 只生成大写 `ARCH=`；`BOARD` 不生成 | Rust 键名为大写；C 为小写 |
| 6 | 分隔符集合 | 只按空格分词 | 按 NUL 与 ASCII 空白（含 tab/CR/LF）分词 | tab/CR/LF 分隔的键在 Rust 成为独立记录；C 并入前一条的值 |
| 7 | 字符集 | 原样存 | 拒绝非 ASCII/不可打印记录 | 非 ASCII/不可打印记录在 Rust 不出现；C 原样保留 |
| 8 | 空键 | 存成一条 `=value`，并可能截断后续记录的值 | 拒绝 `=value` | `=value` 在 Rust 不出现；C 存成一条空键记录 |
| 9 | `ARCH` 取值 | i386 路径写 `arch=i386`，ARM 侧写 `arch=earm` 一类 | 写 `ARCH=<编译目标>`（例如 x86_64 上为 `ARCH=x86_64`） | Rust 随编译目标变化；C 为 `arch=i386`/`arch=earm` 一类 |
| 10 | 记录顺序 | 命令行的记录在前、内核生成键在后 | 生成键在前、外部记录按输入序在后 | Rust 生成键排在外部记录之前；C 命令行的记录在前 |

单独点名的另两处是：**前导空白**一处，在 C 的值里保留，Rust 分词时丢弃；**`cttyline`/`cttybaud`** 合为一处，C 另写 `kinfo` 专用字段并把记录照常追加进 `param_buf`，Rust 只保留普通 `key=value` 记录，早期串口选择改由 `early_console` 的平台/编译配置固定。

主表十处都落在 `GET_MONPARAMS` 返回的参数字节上可观察；表外两处中，前导空白在 C 与 Rust 的字节不同，`cttyline`/`cttybaud` 合为一处，两边都作为普通记录写进 `param_buf`。仓内消费者核查：Rust 侧 `os/kernel` 与 `minix-boot` 没有把 `BOARD`/`board` 当板卡身份读取的消费者——命中只在 `boot_params.rs` 的内部键检查以及测试字面量。参数源分两类：两条 UEFI 链读当前镜像的 `EFI_LOADED_IMAGE_PROTOCOL.LoadOptions`；U-Boot shim 与两个直核面读 DTB `/chosen/bootargs`。消费者 `GET_MONPARAMS` 仍按 C 的 1024 字节定长零填充；没有外部输入时缓冲里只有生成的那条 `ARCH=...`。

#### 3.2.3 进程内结构不做 ABI；arena wire 协议另述

`KernelInfo`、`MemoryRegion`、`BootModule` 都不使用 `#[repr(C)]`：字段顺序与切片内部 `(ptr, len)` 的顺序都不是契约。`PlatformDescSource` 是例外：它用 `#[repr(C)]` 只为钉住 16 B 句柄形状，字段顺序仍不是跨镜像 ABI（wire 用 `WirePlatformDescSource`）。它们只作为进程内结构使用（发送侧 `BootStorage`/`BootReport`、接收侧 `KernelInfo`、QEMU 测试内核），不承担跨镜像布局契约。

跨镜像三路径（两条 UEFI 生产链 + riscv64 U-Boot shim）改用独立协议 `BootHandoffV1`（wire 指跨镜像的固定宽度字节表示）：标量全部写成固定宽度，载荷放进一个八页 arena 的固定分区，描述符只记 `byte_len`——地址由 arena 基址加协议偏移推导，`(ptr, len)` 不再上线。

协议有两层版本号，必须分开：**协议身份**恒为 v1（`BOOT_HANDOFF_V1_MAGIC`/名字里的 v1，指“第一代交接协议”这个族）；**信封版本号**（`BOOT_HANDOFF_V1_VERSION`，当前 10）随信封或 arena 的 wire 布局变更递增、收发双方精确比对。本篇不带限定词的 `v9`/`v10` 一律指 wire 信封版本；`VmBootHandoff` 的版本写 `handoff vN`。同样，`source` 有两个限定用法：`source_records`/source 分区指内存图来源记录，`platform_sources`/平台源指 DTB/RSDP 描述符来源；单说 source 时按上下文取前者，不用裸 source 指平台源。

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
| 56 | 8 | `bump_base`（运行期补；`bump` 是从物理区间起点向上取页、只前进不回收的线性游标，见 §3.4.2） |
| 64 | 8 | `bump_next`（运行期补） |
| 72 | 8 | `bump_end`（运行期补） |
| 80 | 8 | `memmap_byte_len` |
| 88 | 8 | `reserved_regions_byte_len` |
| 96 | 8 | `boot_modules_byte_len` |
| 104 | 8 | `platform_sources_byte_len` |
| 112 | 8 | `param_buf_byte_len` |
| 120 | 8 | `sources_byte_len` |

信封占 128 B（`size` 是信封字节数）；`ENVELOPE_CAP` 为 256 B，是信封上限，固定分区从 256 B 起：

| 分区 | 偏移 | 容量 | 元素宽度 |
|---|---|---|---|
| `memmap` | 256 | 128 项 | 16 B |
| `reserved_regions` | 2304 | 256 项 | 16 B |
| `boot_modules` | 6400 | 12 项 | 32 B（16 B 名字槽 + start + len） |
| `platform_sources` | 6784 | 4 项 | 16 B |
| `param_buf` | 6848 | 1024 B | 字节 |
| `sources` | 7872 | 296 项 | 72 B |

`WIRE_END = 7872`，`WIRE_SOURCES_END = 29184`；arena 总容量 `ARENA_CAP = 32768`，尾部设计余量 3584 B。描述符只记 `byte_len`，地址由“arena 基址 + 上表偏移”推导，wire 上没有任何指针。任何字段或分区变化都必须升 `BOOT_HANDOFF_V1_VERSION` 并同步收发两侧；当前信封版本是 10。

arena 的分区是固定偏移：信封住首部，其后依次是内存图、保留区、模块、平台源、参数与来源记录的 wire 形式。发送侧的分类结果同时写进它自己的 `BootStorage`（调用方持有的定长数组）和 wire；UEFI 路径的 source 分区例外，只写 wire，`BootStorage` 的 source 切片为空；U-Boot shim 的 DTB source 记录仍经 `fill_source_records` 写 `BootStorage` 的 40 槽（`DTB_SOURCE_CAP` = `DTB_MEMMAP_MAX` × 3 + `DTB_MRB_MAX` = 8 × 3 + 16 = 40；MRB 指设备树 memory reservation block，内存预留块），再序列化进 wire（见 §3.7/§4.5）。接收方再按 `byte_len` 把 wire 复制进自己的 `.bss` 落地区。这样 arena 只有一份权威表示，发送侧构造进程内视图时借用 `BootReport<'a>`（`BootStorage` 的视图），不再用 `'static` 切片指向 arena。

运行期字段（根页表物理地址与 bump 三件套）在 shim 建好根之后原地补进信封，因此三条 v1 路径都只需传 arena 基址一个数（入口寄存器见 §4.1）。接收方先校验 `magic`、`version`、`size` 与 `arena_len`，再按各 `byte_len` 把六个分区复制进自己的 `.bss` 落地区；越界、不能整除或容量不足都在构造任何引用之前失败。

#### 3.2.4 深拷不变量

**不做深拷、把 `KernelInfo` 的切片按原指针存进内核的全局槽会怎样**。两条 UEFI 生产链的六个 wire 分区都写在 arena 的固定偏移上；发送侧的语义表在 `BootStorage`，底层字节来自 Boot Services 池或 arena。无论哪一条，接收方都必须在首次进程根切换之前把值搬进自己的 `.bss`——arena 只在恒等窗口存活，池页在真机上出现过零化。

真机记录给了这一现象的两组读数（`[观测]` 指真机读数；`[预防性不变量]` 指由读数推出的设计约束），零化时点不同：`res=127 zeroed=127`（`res` 是到达分类点的 `reserved_regions` 条目数，`zeroed` 是其中因长度读回零而被拒的条数），以及“15 条 conventional 条目在建立 Direct Map 覆盖时还完好、到 VM 交接分类点长度全读成 0”。后者的后果不是某个字段错，而是 VM 的自由内存清单塌成零条——VM 在启动参数校验处 panic，而“内存图丢了”这件事在 panic 输出里看不到。两组读数指向同一个设计结论：值必须在入口尽早深拷（`[预防性不变量]`）。

机制上有两条候选。**候选①（页表不重放）**——内核自己的页表不重放这些堆页的 1:1 映射。**候选②（复用清零）**——“建立 Direct Map 覆盖时还完好”更像“被当空闲复用后清零”。两条候选各带可检验的推论：候选①说与切表时点相关，候选②说与快照/复用的时序相关；`test-kernel-map` 的 print-only 探针只用于观测，不参与 PASS 判据。两者都未排除（`[观测]`）。

### 3.3 两张内存表与来源记录（设计侧 I2）

两张表不是同一种数据：`memmap` 是“可分配”的候选，`reserved_regions` 是“保留、不可分配（但可经 Direct Map 访问）”的候选；同一个物理字节可以在不同阶段从一张表转到另一张表，但不能同时被两张表当成自己的。

先把 `memmap` 的“未预过滤”说准：它指**发送侧不提前合并、不提前裁剪**，把固件声明的 conventional 区间按原样投影出来；它不是“不做来源审计”。消费者各自扣除自己不能碰的区间——内核镜像、模块、bump 池分别由 VM 交接或 DM 覆盖扣除；arena 按 §4.6 的生命周期合同在解码后回收，不做永久扣除。这样同一份投影可以服务多个消费者，而每个消费者的扣除规则留在自己的层。

| 列表 | 语义 | 内核侧怎么用 |
|---|---|---|
| `memmap` | 可用内存；物理内存管理器从这里分配帧，但列表**不保证已扣除全部占用区**。内核镜像在两个直核自引导路径与 U-Boot shim 路径的表内；两条 UEFI 路径在读/预订步用 `AllocateAddress` 把整段 `[kern_phys_base, +kern_size)` 预订成 `LOADER_DATA`，因此不在自由表内，而是分类落 `ReservedMapped` 时进入 `reserved_regions`。模块同理：DTB 来源路径的 bump 页在表内，UEFI 路径是 `LOADER_DATA` 因而不在 | 内核不保留可变 memmap 副本；`vm_handoff::classify` 在交接时对 memmap 做扣除，产出 free list 与 deduction record |
| `reserved_regions` | 固件声明为保留；运行期可经 Direct Map 访问，但不进入空闲分配 | Direct Map 覆盖的候选之一（[dm_coverage.rs](os/kernel/src/dm_coverage.rs) 的 source 4） |

五条路径产出这两张表的方式不同，形状相同：

- **两条 UEFI 链**：在 `ExitBootServices` 的配对循环里读 `GetMemoryMap`，按固件的类型标签分流（分流规则见 §4.2）。分类必须与退出共用同一个 MapKey，所以它只能发生在那一个循环里。
- **riscv64 的 U-Boot shim**：读 DTB `/memory` 的 `reg`（`DtbMemoryMap`），再用固件常驻区上界 `KERN_PHYS_BASE` 削出保留段（OpenSBI 占 `[0x8000_0000, 0x8020_0000)`）。
- **两个直核面**：同一份 DTB 解析实现；aarch64 传 `fw_end = 0`，因为该形态的 DRAM 里没有固件常驻区——`fw_end=0` 只关闭“固件前缀裁剪”，DTB `/reserved-memory` 声明的区间仍进保留表。

收敛点是**数据形状加统一的发送视图**（五条路径都构造 `BootReport<'_>`；两个直核路径直接借用，三条 v1 路径把它序列化进 wire），不是行为多态。这里的“统一”是形状收敛，不保证发送侧视图完整——UEFI 路径的 `source_records` 切片为空，source 分区的权威在 wire（§3.7）。接收侧统一经 `land_and_store` 落 `.bss` 后构造 `KernelInfo`；v1 的 `store_kernel_info` 对同址切片跳过拷贝，直核的 `store_boot_report` 真正拷贝一次。消费者只认区间、不认来源。

投影与来源审计有三条判据。`reg` 字节长度不是地址/长度单元宽度的整数倍时，`DtbMemoryMap` 在投影前拒绝（`UnsupportedMemoryReg`）；`AddressDomain::Virtual` 作为 wire tag 1 保留，普通记录在来源审计被拒；`UefiExcluded` 可解码为非物理来源身份，是来源审计的例外。另有两条 [ARCH] 架构差异：`[ARCH: /memory 的页对齐与 C add_memmap 不同：C 对起点 roundup、对长度独立 rounddown；Rust 取 rounddown(addr+len) 作末端，未声明页不交给分配器]`，Rust 三架构共用一份实现，来源审计与权威过滤的语义同一。地址上限是另一条 [ARCH] 差异：C 的 i386/earm 两个 32 位端口用 `LIMIT 0xFFFFF000` 截在 4 GiB，Rust 三架构保留 4 GiB 以上；两边实现各异，语义同一。

这里没有一条“内存图来源”的 trait 承担统一，原因不是懒：UEFI 那条路径的分类时机被固件协议绑住——MapKey 与 `ExitBootServices` 一一配对，缓冲区不足与 MapKey 失效还要重试——一个只返回两张表的签名携带不了这些约束。

**内存图生产的四层责任**：从固件原始字节到两张表要跨四层，每层有独立的责任边界，不得混谈：

1. **UEFI 固件事务层**：`GetMemoryMap` + `MapKey` + `ExitBootServices` 是一个原子事务——分类必须与退出共用同一个 MapKey，否则固件拒绝退出。这一层决定了“分类只能在配对循环里做”，不能用一个独立函数事后补救。
2. **描述符解析层**：固件给的是原始字节，要变成带类型的描述符（类型、物理起点、页数、属性），需要统一的解析器负责字段边界、对齐与溢出校验。UEFI 路径用自建解析器；DTB 路径用设备树 `/memory` 节点解析。这一层的产出是“类型化的原始描述符”，还没做任何政策判断。
3. **OS 内存语义分类层**：政策侧把描述符按类型与属性分成 Available（可分配）、ReservedMapped（保留但可访问）、Excluded（不可触碰）、Special（延迟处理）四档；现行实现把 Special 展开成两档落点：MMIO 类走 `DevicePath`，其余按属性与类型表走 `Side`。因此实现侧的完整落点是五类——可分配 / `ReservedMapped` / `Excluded` / `DevicePath` / `Side`，判定是五步，逐步判据见 §4.2。
4. **内核映射与分配层**：Direct Map 覆盖（`dm_coverage.rs`）与物理帧分配器（VM 的 PMM）是两个独立消费者，它们对“哪些内存可用”的合同与分类层的输出对接——可分配性与可访问性不能脱节。

这四层的边界不能混谈：把第 1 层的 MapKey 纪律带入第 3 层的政策讨论，或者把第 4 层的 Direct Map 覆盖要求塞进第 3 层的分类判据，都会让错误的层次为另一个层次的约束背锅。

`SourceRecord` 给每个投影字节记来源，共 11 个字段，按四组读（下文只用字段名 `input_object`/`kind`/`origin` 引用，不用数值标签）：

| 组 | 字段 | 作用 |
|---|---|---|
| 身份组 | `id` / `local_source` / `snapshot_id` | `id` 是 `local_source` 的 72 B wire 布局别名，wire 解码拒绝 `id != local_source`；语义身份只用 `(input_object, local_source)`；`snapshot_id` 是 `GetMemoryMap` 快照号 |
| 范围组 | `range` / `address_domain` / `virtual_start` | 区间、地址域、固件的 `VirtualStart` |
| 分类组 | `kind` / `origin` / `input_object` | `kind` 是 `Memory`、`FirmwarePrefix`、`MrbEntry`、`ReservedOrdinary`/`ReservedReusable`/`ReservedNoMap`、`UefiExcluded` 等角色分类；`origin` 是节点/条目/描述符下标；`input_object` 是输入对象 |
| 固件原值组 | `attribute` / `raw_type` | 描述符 `Attribute`；固件自己的类型值，与 `kind` 的角色分类不是一回事 |

`RamAuthority` 把“这份内存图由哪个输入对象声明”从 `InputObjectId` 里分出来：只有 DTB 与 UEFI 快照两种取值。wire 侧 `ram_authority` 只接受 0/1，其他值在解码时即 `BadRamAuthority` 拒绝，整包 fail-closed，不落到 `KernelInfo`。构造 `KernelInfo` 时 `authority` 与 `source_records` 一起传入；`validate_requiring_sources` 要求 authority 对应的记录覆盖投影。

覆盖审计是设计侧 I2 的判据，且审计与投影同一取整：声明保留向外取整到整页，固件前缀保留 `push_span` 的内向取整，再逐段链接。free 表的每个字节必须能被 `kind = Memory` 的记录解释；reserved 表的每个字节必须能被 reservation 类记录解释。在生产路径的 strict 门里，说不出来源的字节不是“忽略”，是 fail-closed；非 strict 入口 `BootReport::validate_before_tables`（内部 `validate_view(None)`）只在 `source_records` 非空时复核。库函数 `minix_boot::memmap_source::audit_source_coverage`/`audit_source_coverage_for` 是这层检查的两个入口；`validate_requiring_sources` 在 strict 分支里调用带 authority 过滤的后者，再叠加模块名/位置与内核跨度覆盖。C 侧没有这个结构：C 的 `memmap` 条目只有基址、长度与一个固定为 `AVAILABLE` 的类型标签，没有“谁声明了这段”的来源记录，来源隐含在“引导器给的”这个前提里；Rust 把它显式化。

### 3.4 bootstrap 区间、分配器换手与页目录槽位

这一节回答三个彼此相邻但不同的问题：C 的 `bootstrap_start/len` 为什么在 Rust 侧被删、页表页分配器怎样从 shim 换手到接收镜像、`freepde_start`的借槽机制为什么在 64 位退场。三者共同的主题是“进入高半前后，资源和槽位归谁”。

先给三条结论，后文按它们展开：

- 页表对象本身不跨镜像，wire 携带的是 `root_page`、`bump_base`、`bump_next`、`bump_end` 四个标量——**机制对象不进 wire，机制标量进 wire**；`bump` 是从物理区间起点向上取页、只前进不回收的线性游标，页表页与模块页都从这段区间取。
- `init_boot_pt_alloc` 建立 bump 游标，`resume_boot_pt_alloc`（`BootAlloc::resume` 的全局实例包装）跨镜像续上游标而不重发页；这是分配器换手（续游标不重发页），不是设计侧 I3（所有权）的主体；D-I3 只管交接数据表，bump 续接是机制标量的续接。
- 设计侧 I3 的主体仍是 `BootStorage` 的存储所有权：每族 `fill_*` 一次、`report()` 只读已提交前缀；bump 区间按 01 的交接约定续接，不归设计侧 I3。

#### 3.4.1 `bootstrap_start/len`：从可回收区间到字段删除

C 的这两个字段装的是链接脚本导出的一小段内核镜像内区域的边界。链接脚本让第一段的位置计数器落在物理基址上；`unpaged` 三个段（来自文件名匹配 `unpaged_*.o` 的目标文件）放在这里，它们的**执行地址等于装载地址**（没有 `AT()` 偏移）。[pre_init.c](minix3/minix/kernel/arch/i386/pre_init.c) 里的 `_kern_unpaged_start` / `_kern_unpaged_end` 把这段夹出边界（链接脚本中经 objcopy 前缀后写作 `__k_unpaged__…`），交给 `get_parameters` 填进 `bootstrap_start/len`。这里用一对起止符号而不是单一起点，是因为下游要的是半开区间 `[start, end)` 的长度——回收接口 `add_memmap` 收 `(addr, len)`，只有起点算不出长度。

`_kern_size` 不是字面量而是布局算出的符号：`.bss` 收尾处 `__k_unpaged__kern_size = . - _kern_vir_base`（整幅镜像的虚拟跨度），随后 `_kern_size = __k_unpaged__kern_size` 把它导出。链接脚本在 unpaged 段之后加上 `_kern_offset`，其后的所有段才带偏移（`AT(ADDR(...) - _kern_offset)` 表示“执行地址在高处、装载地址在低处”）。两个地址必须分开的理由：引导器只按装载地址把字节写进物理内存，而分页开启后 CPU 按执行地址取指。

Rust 侧没有这样一段。链接布局上，五个已接线内核镜像（三条生产链 + 两个直核辅助面）的所有段都在高半虚拟地址；实际执行地址上，两条 UEFI 链的 boot-shim 建好根、开分页后跳进独立 `kernel.elf` 的高半入口，内核从第一条指令起就在高半（§4.1），riscv64 的自引导链则起步于物理视图（`medany` 是 RISC-V 的 PC 相对代码模型，这里表现为平移视图；高半地址要等开分页之后才被解引用）。

**判据结论**：当前所有已接线内核镜像的链接布局如此；VMA=LMA（VMA = 虚拟地址，LMA = 装载地址）的 QEMU 测试内核同样如此：两者都不存在“分页开启前执行、之后可归还”的**内核段**。正面写法：没有一段是“在链接布局上可单独界定、且分页后不再需要”的；`bootface` 代码虽然只在分页前执行，但它是内核镜像的一部分、没有独立链接边界，不能单独归还。因此这个字段对在 Rust 侧没有语义内容，删除的理由都从这一句来。

这两个字段最终被删除，wire 版本 7→8：它们释放 16 字节，同版本删除的 `freepde_start` 再释放 8 字节，合计 24 字节，信封从 184 缩到 160（当前 v10 为 128 B；早期版本大小不在代码冻结断言内，版本语义见 §3.2.3）。为什么“写死 + 断言”还不够、要连字段一起删：`bootstrap_start/len` 表达的其实是一个布尔事实（“存在分页开启前专用、之后可回收的段”——Rust 侧恒为否），却占两个整数、两个 builder 参数和 16 字节 wire；所有生产调用点都传 `(PhysBytes(0), 0)`，唯一的“读者”是那条断言自己。保留字段就保留了一个误设的接口面——`validate` 的断言只能把非零值拦在 `kmain` 入口，拦不住“合法类型、错误语义”的值进入类型系统。

误设的后果不是纯假设：把上界地址当区间长度，`add_memmap(0, kern_phys_base)` 会把固件结构扫进“可回收”。以 riscv64 链为例，`add_memmap(0, kern_phys_base)` 会把 `[0, 0x8020_0000)` 扫进“可回收”；其中 `[0x8000_0000, 0x8020_0000)` 是 OpenSBI 运行时服务的代码与跳板。DTB（0x8c000000）与 boot-shim（0x84500000）都在这个上界之上，不会被这条误设覆盖。OpenSBI 是这些区间里唯一“取页时仍然活着”的读者——下一次 SBI 调用会进入被覆盖的地址。这个险情靠人工改值解决；字段删除之后，“提供一个可误设的回收区间”这个接口面整体消失，险情在类型上不可复发。C 侧的归还机制照旧运转（`add_memmap` 对零长请求静默吸收），本篇不再为它携带任何 Rust 侧对应物。

#### 3.4.2 引导期页表页分配器的换手

C 的 i386 端口**页表页**来源是 `alloc_pagetable` 的 6 页静态池，用完 panic；earm 同函数为 24 页 × 1 KiB。`pg_alloc_page` 从可用内存记录的最高下标条目尾部取页，服务的是 4KB 被映射数据页，不是页表页。页表分配策略与“页表操作”写在同一份文件里，页表代码直接调用分配函数。

把 C 的静态页表池原样搬到 64 位会出问题：i386 的 `PG_PAGETABLES = 6` 是两级页表的预算，4 级页表下一次 4KB 映射要穿过 PML4 → PDPT → PD → PT 四级，下面三级都可能需要新建页表页；固定 6 页按每个 PML4 槽最多 3 页算只够两个槽，第三个槽就会耗尽，表现为 `panic("no more pagetables")` 落在启动中途。

Rust 侧把**页表页**分配抽出来（`pt_alloc.rs` 的 [os/arch/src/arch/pt_alloc.rs:fn register](os/arch/src/arch/pt_alloc.rs)、[os/arch/src/arch/pt_alloc.rs:fn alloc_pt_page](os/arch/src/arch/pt_alloc.rs)）；4KB 数据页的运行期分配归 VM 物理分配器，不在这个槽里：`Paging`/`HugePages` 的实现只调用一个没有参数的函数指针槽，谁来提供页由“注册”决定。

boot 阶段的实现是一个 bump 分配器（`boot_alloc.rs` 的 [os/kernel/src/boot_alloc.rs:fn alloc](os/kernel/src/boot_alloc.rs)）。它从区间起点向上取页并记 `used_bytes`；换手由一次初始化、两次引导侧 `PT_ALLOC` 注册、VM 侧一次注册与一次 VM `PT_FREE` 归还钩子注册组成：

| 时刻 | 谁写这个槽 | 代码 | 依据 |
|---|---|---|---|
| shim 进程内、进入内核镜像之前 | 初始化 bump 池（**不写注册槽**） | `boot_alloc::init_boot_pt_alloc(bump_base, bump_end);` | [uefi_helpers.rs](os/boot-shim/src/uefi_helpers.rs)、[uboot_main.rs](os/boot-shim/src/uboot_main.rs) |
| shim 进程内 Step 0 与接收镜像的 `resume_additive`（§4.1 的加性恢复入口，同一 helper `boot_validate_and_prepare`） | 只有“未注册”时才写——每个二进制各有一份 `PT_ALLOC` 静态，接收镜像的这份在它自己的 `.bss` 里首次注册；两次注册不冲突 | `if !pt_alloc::is_registered() { pt_alloc::register(boot_alloc::boot_pt_alloc); }` | [os/kernel/src/lib.rs:fn boot_validate_and_prepare](os/kernel/src/lib.rs) |
| VM 初始化 | VM 在自己的地址空间里注册（并注册归还钩子） | `register(crate::alloc_page::vm_pt_alloc)` 与 `register_free(crate::alloc_page::vm_pt_free)` | [vm_server.rs](os/servers/vm/src/vm_server.rs) |

内核侧与 VM 侧的写者都用 `is_registered()`（或 `is_free_registered()`）先自检；shim 侧不直接调用 `register`，`init_boot_pt_alloc` 只设定 bump 区间。这个槽是“写一次”的，重写是 bug，因此没有“后注册者覆盖前者”的语义。VM 侧的分配函数把页表页从 VM 的物理内存分配器取出，归还函数把它还回同一个池。C 这里有两套池，不能混：内核自举页表的 6 页静态池与 VM 侧用户页表的池；同一形态的槽在两个二进制里各注册各的：内核镜像注册 `boot_pt_alloc`，VM 注册 `vm_pt_alloc`；`register_free` 只在 VM 侧。两者成对，未注册归还钩子时销毁路径只清零根、中间页表页泄漏。

**跨镜像续上游标**：接收镜像链接的是这份分配器的另一份副本。`init(base, end)` 把游标置回 `base`；`resume(base, next, end)` 从“已被消耗到的位置”继续。跨镜像接收侧的 `arch_boot_resume_v1` 在解码信封后调用 `resume_boot_pt_alloc(scalars.bump_base, scalars.bump_next, scalars.bump_end)`，`bump_next` 来自 wire 信封的固定偏移（§3.2.3.1），不是从 `bump_base` 重发。顺序反了，Step 0（建根第一步，§4.1）会看到 `boot_alloc_region()` 为 `None`——没有从内存图切兜底区间的路径，后果是 fail-closed 停机。

扣除那一侧不在 `pt_alloc` 里，而在构造 VM 交接记录时（`build_vm_handoff`/`classify`）：扣的是**整段** bump 区间，不是已用部分。整段扣除是一个保守的截止点：bump 池整体不进入 VM 自由清单，代价是 VM 发布前未被接收侧取用的尾部页，收益是不需要证明“所有 boot 消费者都在 VM 发布前结束”。

#### 3.4.3 `freepde_start` 与页目录槽位：字段、借用链与 64 位做法

C 的 `freepde_start`（即 wire/`KernelInfo` 侧的 `freepde_start`）是 C 侧借槽链的起点：`memory_init` 把它自增两次填进 `freepdes[]`，`createpde` 用这两个槽位在当前页表里开临时窗口，`virtual_copy_f` 借窗口做跨地址空间拷贝。

这套机制在 64 位侧以三种方式不再必要：① 内核不再借当前页表的槽位，Direct Map 窗口是固定虚拟基址到物理地址的线性映射，不需要“空槽”；② Direct Map 不依赖“当前 CR3/当前 satp 指向哪张根”这个可借用槽位——三架构都实现 `Paging::inherit_supervisor_half`，把源根的高半条目复制进新进程根；③ 没有借槽动作，就没有归还义务——跨地址空间拷贝由内核用 Direct Map + 软件页表走查完成。

三架构的架构专用名先对齐：

| 架构 | 根/半区寄存器或方案 | `inherit_supervisor_half` 复制的范围 |
|---|---|---|
| aarch64 | TTBR0 承载低半、TTBR1 承载高半 | L0 上半 256–511 项（TTBR1 区） |
| x86-64 | CR3 指向 PML4 | 高半 PML4 槽位 256–511 |
| riscv64 | satp 指向 Sv39 根 | Sv39 L2 的 256–511 项 |

三支走同一个 trait 方法（[inherit_supervisor_half](os/arch/src/arm64/paging.rs)、[inherit_supervisor_half](os/arch/src/x86_64/paging.rs)、[inherit_supervisor_half](os/arch/src/riscv64/paging.rs)）。

`freepde_start` 不在 Rust 侧携带。为什么不用 `Option<usize>` 保留：两侧都不再需要该值：接收侧没有借槽动作，PATCH 载荷也不带槽号；保留 `Option` 只会多一个可误设的字段。

字段删除把权衡推到底：既然所有生产者都写 `None`、唯一消费者把 `Option` 归零，“跨 handoff 携带”就没有携带任何信息——该字段先从 `KernelInfo` 删除（wire 版本 7→8 的字节数变化见 §3.4.1；信封字段的完整偏移表见 §3.2.3.1），之后从 `KinfoStruct` 删除（`GET_KINFO` 载荷缩到 32 B）。64 位侧不报告它不是省略，而是没有借槽机制，“第一个空闲槽位”这个概念本身不存在。

**在 64 位侧照搬“借用空闲 PML4 槽位”会怎样**：每进程页表的高半槽位是从 bootstrap 根继承的。被借用的槽位在 `switch_address_space` 之后属于另一个地址空间：借出去的映射在下一次切换时静默失效，不会报错。症状是跨空间拷贝偶发读到“上一张页表留下的地址”——一个只在特定调度顺序下出现的错误，而不是一次可复现的崩溃。

### 3.5 取件抽象与依赖方向

这一节把“取件”从引导形态里抽出来：哪些代码属于文件读取、哪些属于 ELF 解析、哪些属于 crate 依赖方向。先给 `FileLoader` 这个测试衔接，再给四份依赖表证明内核不反向依赖 boot-shim 可执行体。

#### 3.5.1 取件抽象：一条普通函数，差异收在 `FileLoader`

C 里“同一串函数名、两套实现”的机制：两种架构各自写 `head.S` 与 `pre_init.c`，靠命名与语义约定保持一致，编译期不会检查它们是否真的对应。

U-Boot 路径的引导准备入口是普通函数 `prepare_boot`，不使用单实现 trait 做抽象。理由有两条：没有 `dyn` 分派，`prepare_boot` 是自由函数，不参与对象分派；测试衔接实际由 `FileLoader` 提供，不是任何引导 trait。单实现 trait 既不是衔接，也不是已经验证过的扩展点，留着只会让“换固件”的承诺看起来比证据强。

现在 U-Boot 路径的入口是一条普通函数：[prepare_boot](os/boot-shim/src/opensbi_helpers.rs)，由 [uboot_main](os/boot-shim/src/uboot_main.rs) 直接调用，签名是 `prepare_boot<'a>(&'a mut BootStorage, bump_pages) -> BootPrepareResult<'a>`。UEFI 生产入口 `prepare_and_enter_kernel_image` 仍是独立入口（§4.1/§4.2）；两个直核面复用 opensbi_helpers 的库函数，同样不经过它。

```rust
// 节选，os/libs/minix-boot/src/boot_prepare.rs:struct BootPrepareResult。
pub struct BootPrepareResult<'a> {
    pub report: BootReport<'a>,
    pub root_page: PhysBytes,
    /// Bump region `[start, end)` (physical).
    pub bump: PhysRange,
    /// Handoff arena base (physical), allocated from the same bump pool after
    /// the module landings.
    pub arena_pa: PhysBytes,
}
```

`bump` 区间由 `PhysRange` 表示，线性游标只前进不回收；`bump_pages` 是给页表页预留的页数（展开见 §3.4 与 §4.6）。

差异被压到一个更小的接口上（`loader.rs` 的 [FileLoader](os/boot-shim/src/loader.rs)）：两个走 `FileLoader` 的 boot-shim 实现族（UEFI 与 U-Boot；UEFI 族含 x86_64/aarch64 两条链）都要拿到“文件字节”，唯一不同的是字节从哪来。

`FileLoader` 只承诺“给一段字节”，字节的所有权由实现的返回类型说清：

| 变体 | 谁拥有字节 | 哪条路径 | 生命周期约束 |
|---|---|---|---|
| `FileBytes::Borrowed(&'a [u8])` | 引导器/固件暂存区 | U-Boot shim：`UbootFileLoader` 查 `BootFileTable`，文件已由 `fatload` 预载 | 借用存活期间调用方不得覆写表所在内存；该表由 `build_shim_table` 在 `uboot_main` 运行时构建并安装，此后不再改 |
| `FileBytes::Owned(Vec<u8>)` | 本次读取新分配的缓冲 | UEFI：`UefiFileLoader` 走 `SimpleFileSystem`，读进 `Vec` | 随 `FileBytes` 一起 drop；调用方拿走所有权，不存在悬垂 |

**为什么不用 `Cow`**：`Cow` 的 `to_mut`/`make_mut`/`From` 会在调用点把 U-Boot 借用通路静默变成堆拷贝；`FileBytes` 没有变异 API，“借用期 backing 不得覆盖”与“UEFI 必读进堆”两条合同只在构造点可见。

`read_required` 是**内核 ELF 取件**的致命落点：它把“文件不存在”从 `None` 变成一个带路径的 panic。启动模块走 `read + unwrap_or_else(panic!)`，是第二个致命落点，错误消息格式与 `read_required` 不同；两者都是 fail-closed，`read` 本身只返回 `Option`，不决定致命性。两个实现各自只提供 `read`：UEFI 走 `SimpleFileSystem`（并把正斜杠转成 UEFI 要求的分隔符），U-Boot 走预先落在 RAM 里的 `BootFileTable`。除此之外的装载逻辑（解析、段拷贝、模块页分配、结构体构造）在两个 boot-shim 实现族之间只有一份；两个直核面共用 `bootface_common` 的 `place_modules` 与 `run_self_boot`。

**U-Boot 侧的实现**：`UbootFileLoader` 在 [UbootFileLoader](os/boot-shim/src/opensbi_helpers.rs)；`read` 的匹配条件把“路径必须 NUL 结尾”写进等式（`entry_path_eq`）。表由 [build_shim_table](os/boot-shim/src/uboot_main.rs) 在 shim 的 `.bss` 内构建：写入路径字节加一个终止 NUL，字段其余字节由零初值保证，路径超界由构建时的两条 assert 当场拦下。`BootFileTable::valid_entries` 把 `entry_count` 夹到容量上限，一个写坏的 `entry_count` 只会让多余条目被忽略，不会越界读。这里是 U-Boot 表构建的唯一展开处；§4.3 只回指本节。

`bootface_common` 把两个直核面共同的模块放置约束集中到一处：`NAME_SLOT = 16`、`NAME_POOL` 是 12 个 16 B 槽，`place_modules` 检查模块表槽位 ≥ 12（不足即 halt，不截断）、每槽 basename 与 `NAME_POOL[i]` 相等、长度非零、源区间整段落在 memmap 的单个区间内、源区间不与 bump 池相交、目标页不落内核跨度；通过后才按槽分配 bump 页、拷贝、清页尾、写入名字池。`PlacementPool` 是 `place_modules` 的输入结构；它存在的理由不是打包参数：五个同型字段互换后仍能编译并产生“看似合理”的放置，结构体的命名字段把这类调用点错误挡在编译期。

去掉单实现引导 trait 后，有代码或计数证据的收益有两条：

- **可测试性来自 `FileLoader`**：`FileLoader` 是 trait，[loader.rs](os/boot-shim/src/loader.rs) 的 tests 里有内存表实现 `MockLoader`，涉及装载的单元测试都经由它喂文件字节。
- **条件编译的落点收敛**：**固件选择**相关的 `cfg` 只出现在 [lib.rs](os/boot-shim/src/lib.rs) 的模块与再导出声明处（7 处 `#[cfg(feature ...)]` 属性：6 条 `uefi` 加 1 条 `opensbi`）。另有一组 `qemu-test-kernels` gate（10 处）在 `uefi_helpers.rs`，只门控测试内核辅助物；生产构建不链接它们。因此准确说法是“固件分支不在业务逻辑里”，不是“整个 crate 只有 7 处 feature 属性”。

另外两条只算单路径事实或设计承诺，不并入上面的收益：入口形状固定只在 U-Boot 生产路径成立；换固件不动内核是设计承诺，新增一种固件形态的改动是 boot-shim 侧的新入口或共享库调用，不需要预先实现一个 trait。边界要说准：boot-shim 屏蔽的是**固件差异**，板级差异仍落到内核侧的平台发现，不能把它说成“新板子只需写 boot-shim”。

这里故意不列“类型安全”与“封装”——这两条常被记在 trait 头上，实际来自 feature 门控：`uefi_helpers` 与 `opensbi_helpers` 各由 [lib.rs](os/boot-shim/src/lib.rs) 的 `#[cfg(feature = ...)]` 门控，开启哪个 feature 就只有哪个固件类型存在，**写错固件名本来就编译不过**。UEFI 生产入口也没有借 trait 做抽象：[main](os/boot-shim/src/main.rs) 按具体类型写——`prepare_and_enter_kernel_image(boot_shim::BOOT_PT_BUMP_PAGES)`。固件选择发生在“构建哪个二进制”，不是运行期分派。

#### 3.5.2 crate 依赖方向

结论先行：`minix-kernel` 不依赖 boot-shim，也不依赖 `uefi`；`kernel-image` 只在 riscv64/aarch64 target 下反向依赖 boot-shim 的库；共享类型住 `minix-boot`。

C 的引导链同样不止一个二进制：BIOS 场景有 bootblock 与 boot2 两级引导器，GRUB 场景由 multiboot 引导器代劳——引导器与内核不是链接成一个二进制，而是各自链接出独立的可执行文件，运行期只隔一条 multiboot 协议。内核侧的引导准备 `head.S` 与 `pre_init.c` 则编在内核镜像之内，`pre_init` 填的 `kinfo` 本来就是内核自己的全局变量。所以 C 无需回答“引导层与内核谁依赖谁”：引导器与内核的边界由协议承载，协议两侧没有编译期关系。

Rust 侧的问题形态不同：boot-shim 独立成产物，却要与内核共享类型定义，这份复用由 crate 依赖表达——“谁依赖谁”第一次成为必须显式回答的构建问题，且答案必须单向。

依赖关系如下：`kernel-image` 在 riscv64/aarch64 target 下依赖 `boot-shim`；`kernel-image` 与 `minix-kernel` 依赖 `minix-boot`。这两条是 crate 依赖。调用面另算：`boot-shim` 调内核的 `enter_kernel_image_v1` 与 `boot_alloc::init_boot_pt_alloc`；`arch_boot` 是 `kernel-image` 两个直核面的入口，不由 boot-shim 调用。两个名字看起来相近，但指的不是同一个东西：**boot-shim** 是可执行体 crate，**minix-boot** 是共享库 crate——“内核不依赖 boot-shim”说的是不依赖前者这个可执行体；`minix-kernel → minix-boot` 是对库的依赖，二者不矛盾。

依据是四份依赖表：

- `os/boot-shim/Cargo.toml` 的 `[dependencies]` 里有 `minix-types`、`minix-boot`、`minix-arch`、`minix-kernel`、`minix-plat`；`minix-elf`；非可选的 `fdt`；`uefi` 与 `uefi-raw` 挂在可选的 `dep:uefi`/`dep:uefi-raw` 上，由 `uefi` feature 一并打开。
- `os/kernel/Cargo.toml` 的依赖是 `minix-arch`、`minix-plat`、`minix-platform`、`minix-types`、`minix-boot`、`bitflags`——**没有 boot-shim，也没有 uefi**。两个名字相近的 crate 分工不同：`minix-plat` 是板级/机器相关的实现层，`minix-platform` 是平台描述符的解析与分发层。
- `os/libs/minix-boot/Cargo.toml` 只依赖 `minix-types` 与 `fdt`。
- `os/kernel-image/Cargo.toml` 依赖 `minix-kernel`、`minix-boot`、`minix-arch`、`minix-plat`、`minix-types`。Cargo 的 target 条件依赖给 riscv64 与 aarch64 各加了两条：`boot-shim`（只开 `opensbi` feature）与 `fdt`——只有以这两个架构为 target 构建时它们才生效。

复核否定项：`os/kernel/Cargo.toml` 的依赖表里没有 `boot-shim` 与 `uefi`。

这条单向边界回答的是“共享类型住哪”，与“哪种固件能编译”是两个独立的问题：

**问题一：共享类型为什么住 `minix-boot`**。真正**跨两侧**引用的是 `KernelInfo`（接收侧构造、内核读）与 `BootReport`（发送视图）；`BootStorage`/`BootPrepareResult` 是引导侧的接口类型。放在同一库是为了让这些签名不把 boot-shim 可执行体或固件实现拖进内核依赖面。若 `KernelInfo` 定义住在引导层，内核引用它就得依赖 boot-shim——反向依赖、且把固件实现拖进内核依赖面；若住在内核里，共享库 `minix-boot` 就得反向依赖 `minix-kernel`，与已存在的 `minix-kernel → minix-boot` 成环。所以这层定义下沉到不含 UEFI/SBI 固件实现、但共享参数归一化与 DTB 解析等实现的 `minix-boot`，谁依赖它都不会被拖进固件代码。

**问题二：riscv64/aarch64 上的引导面为什么长成“内核镜像自举”**。RISC-V 与 ARM 的 `-kernel` 极简装机下，下一级镜像直接进 RAM、固件跳转，固件与内核之间没有“装载与被装载”的分界，独立 boot-shim 没有存在位置。于是两个架构的引导准备各自由 `kernel-image` 自带的引导面承担——riscv64 是 `bootface`（[bootface.rs](os/kernel-image/src/bootface.rs)），aarch64 是 `bootface_a64`（[bootface_a64.rs](os/kernel-image/src/bootface_a64.rs)），流程由 `bootface_common::run_self_boot` 承载（DTB 解内存 → 取件表 → bump 池 → 模块 → `BootReport<'_>` → 同一个 `arch_boot`；接收侧落 `.bss` 后构造 `KernelInfo`）。两者都复用 boot-shim 的**库函数**，但不是独立引导器产物；`kernel-image` 与 `minix-kernel` 两个 crate 都不依赖 `uefi`，单向边界原样成立。

它的定位是**平行的装机面**：与 UEFI 独立 shim 共享同一套取件库；内核引导收敛层按路径分两处（直核 `arch_boot_finish`、跨镜像 `arch_boot_resume_v1`，最终同落 `jump_to_kmain`，见 §4.1/[02 篇](02-higher-half-kernel.md)的 4.5 节）——统一发生在层内（类型、取件库、收敛层），引导形态层不造伪统一。

**如果让 `minix-kernel` 直接依赖 boot-shim 会怎样**（动机多半是“想复用 `BootPrepareResult` 的定义”）：复用类型走 `minix-boot` 即可，不必依赖引导层。剩下的否决理由是本节论证的单向依赖原则本身：**内核不该认识固件形态**——屏蔽固件差异正是 boot-shim（或 bootface）存在的意义。“riscv64 编译不过”不构成独立论据，换 opensbi feature 就能过；否决理由从头到尾只有依赖方向一条。

### 3.6 三条生产链与两条直核辅助面

本章的五条路径与 Ch1 §1.3 的三架构对照是同一结论的两层：Ch1 讲 C 侧构造（x86-32 与 earm 两条真实 + riscv64 一条示意，接收侧同一），本章讲 Rust 侧的发送分类与统一——两条真实 C 构造路径在这里对应五条发送路径中的取件来源差异，riscv64 由示意变为真实接线。

三架构对照：三条生产链（x86_64 UEFI、aarch64 UEFI、riscv64 U-Boot shim）与两条直核辅助面（riscv64/aarch64 `bootface`）跨三种 CPU 架构，共用同一交接语义（实现各异、语义同一）。

先把五条路径按名字列全，再讲它们如何收敛：

| 路径 | CPU 架构 | 引导面 | 分组 |
|---|---|---|---|
| x86_64 UEFI | x86_64 | UEFI Boot Services（boot-shim `.efi`） | 生产链 |
| aarch64 UEFI | aarch64 | UEFI Boot Services（同一入口的 aarch64 分支） | 生产链 |
| riscv64 U-Boot shim | riscv64 | U-Boot `bootelf` + `BootFileTable` | 生产链 |
| riscv64 直核 | riscv64 | `FW_PAYLOAD` / QEMU `-kernel` `[ARCH: FW_PAYLOAD 直核形态（Minix3 无对应）]` | 直核辅助面 |
| aarch64 直核 | aarch64 | QEMU `-kernel` 测试通道 `[ARCH: FW_PAYLOAD 直核形态（Minix3 无对应）]` | 直核辅助面 |

“三条生产链 + 两条直核辅助面”的分组依据是**发送语义**，不是路径是否接线：三条生产链各自有独立的取件来源与部署形态；两条直核辅助面共用 `run_self_boot`，是硬件规范支持但以测试/嵌入式为主的形态。五条生产/辅助路径都已接线；riscv64 UEFI shim 是五条之外的未接线路径（§3.1.1 的现状表）。

五条路径的收敛点按发送面分两族：三条 v1 路径把 `BootReport` 序列化进 arena 的 `BootHandoffV1` 信封；两个直核面跳过 wire，直接在同镜像内把 `BootReport` 交给 `arch_boot`。两条 UEFI 生产链在 `ExitBootServices` 的配对循环里分类最终快照；riscv64 U-Boot shim 没有 EBS，按 U-Boot 交接序列交付，并在把投影交给 wire/内核之前跑 `audit_source_coverage`；两个直核面在 `run_self_boot` 内用同一份 DTB 解析，并用 `validate_requiring_sources(RamAuthority::DTB)` 走严格审计（内部 `audit_source_coverage_for`）；`kernel-image` 没有直接调用 `audit_source_coverage`。

直核形态在三架构的落位并不对称：

| 架构 | 直核形态的位置 | 原因 |
|---|---|---|
| x86_64 | 无对应形态 | 平台规范强制 BIOS/UEFI 作为唯一引导面，没有“固件直接跳任意 payload”的规范形态 |
| aarch64 | 覆盖测试为主 | QEMU `-kernel` 是主力验证通道；真板启动一般仍经 UEFI/U-Boot |
| riscv64 | 测试与真板嵌入式并存 | `FW_PAYLOAD` 是规范形态，真板极简装机直接使用；`-kernel` 是它在 QEMU 的对应物 |

所以直核自引导是**辅助启动路径**，不是三架构的主线：主线是“独立 boot-shim + 独立内核镜像 + 交接载荷”。这张矩阵同时解释了 `bootface`/`bootface_a64` 为什么保留而不作主生产链——它们服务的是特定嵌入式形态与测试通道。

三条 v1 路径的发送侧复用同一个公开入口 `enter_kernel_image_v1`；入口见 §4.1，U-Boot 自建表见 §3.5.1，直核准备见 §4.3A，`medany` 见 §4.6，本节不重列。

### 3.7 所有权与校验门链（设计侧 I3/I4）

设计侧 I3 与 I4 在实现上是两条相邻的检查：**载荷先落到自己的存储，再发布；接收侧校验在消费（建表/映射/分配）之前完成**。发送侧的建根只依赖装载/分类门已经保证的报告，不在接收侧门链内。

门链按失败形态分层，互不替代。跨镜像接收面的第一道门是**头部门** `check_header`：只校验 `magic`、`version`、信封 `size`，以及 `arena_len` 与实际 arena 长度相符；它在任何载荷切片构造之前失败，拦的是“wire 本身不是本协议的合法映像”。直核面没有 wire，因此没有头部门。

其后按路径分两条：

- **直核面**：发送侧在调 `arch_boot` 之前跑 `validate_requiring_sources`；接收侧 `arch_boot_finish` 在建表前跑 `validate_before_tables` + `check_boot_postconditions`，来源记录非空时再跑 `authority_has_source_record` 可信链断言；然后 `store_boot_report`、`boot_validate_and_prepare`、建根开分页；`kmain` 对全局副本再跑 `validate_requiring_sources` + `check_boot_postconditions`（defense-in-depth）。
- **跨镜像接收面**：解码时先 `check_header`，再按六个 `byte_len` 解码进 `.bss`；构造 `KernelInfo` 后跑 `validate_requiring_sources` + `check_boot_postconditions`；`validate_view` 是严格/宽松两级共用的分级辅助，不单独成环；是否声明 RAM 权威决定 `Some` 严格、`None` 宽松，`authority_has_source_record` 只比对 `input_object`；`resume_boot_pt_alloc`；`resume_additive` 内的 `boot_validate_and_prepare`；`store_kernel_info`；建 DM；`jump_to_kmain`；`kmain` 再复核。v1 接收面不经过 `validate_before_tables`。

“顺序”不是“互斥”：

| 门 | 拦的失败类 |
|---|---|
| `check_header` | 错 magic/version、信封 size 不符、arena 长度不符；wire 不是本协议的合法映像 |
| `validate_before_tables` | `kern_size == 0`、`memmap` 为空、`param_buf` 超 1024、平台源空址/溢出；共享校验体还查两表升序/两两不相交、内核与模块不重叠 |
| `check_boot_postconditions` | `kern_virt_base <= u32::MAX`，内核镜像落进 4 GiB 以下 |
| `authority_has_source_record` | 直核面声明的 RAM 权威与实际来源记录脱钩（store 之前的可信链断言） |
| `validate_requiring_sources` | 声明了没有记录的权威、来源记录不覆盖投影、生产内核 `boot_modules` 为空、内核物理跨度无人解释；strict 分支还按位置核模块名 |
| `boot_validate_and_prepare` | 布局常量错、基址未页对齐、栈顶未 16 字节对齐、bump 区间未注册、页大小能力缺失 |

表列六项：五道校验门 + 一道准备门 `boot_validate_and_prepare`；五道指校验门。每一道门拒的失败类不同，跑过一道不能代替另一道；`check_boot_postconditions` 是**建表前的成对门**，不是建表后的后置门。设计侧 I4 之所以不能由 I1–I3 代替：值可跨镜像、来源可追溯、所有权明确，都只保证“数据是对的”，不保证“坏数据在消费之前已经被拒”。

所有权按路径分：

- `BootStorage` 拥有 U-Boot shim 路径上的六类载荷；UEFI 路径只拥有五类（四个 `fill_*` 调用：`fill_map_tables` 一次提交两表；`fill_source_records` 在 U-Boot shim 与两个直核路径使用，UEFI 路径不走它）。
- 两个直核路径各拥有一份栈上的 `BootStorage`，六类载荷齐全（包括经 `fill_source_records` 写入的 source 记录）。
- UEFI 路径的 source 分区由两个阶段直写 wire：分类器先写 UEFI 记录；EBS 配对循环在 `authorize_and_copy`（把配置表拷成自有的 `OwnedDtb`）返回后调用 `resv_claims::capture`（从 DTB 提取 `/reserved-memory`/MRB 保留区）生成记录，再经 `push_dtb_sources` 追加并由 `finish_sources()` 封口。storage 的 source 切片为空；strict 审计按 `authority` 过滤。
- `fill_modules`/`fill_platform`/`fill_param`/`fill_map_tables`/`fill_source_records` 各自在闭包返回时提交计数，族内半提交状态不可表示；跨族半提交由接收侧的 `memmap`/模块/来源覆盖检查兜住。

`BootReport<'a>` 只是借用视图；跨镜像发送侧把它序列化进 wire，接收侧在自己的 `.bss` 重建切片。接收侧先把切片深拷进自己的 `.bss`，再构造 `KernelInfo`；`'static` 只由这些 `.bss` 落地区支撑，不从堆上“泄漏”出来。UEFI 路径的 source 记录由分类器与 DTB claims 两阶段直写 wire，不经过 `fill_source_records`；因此“第二次 fill 会 panic”只对实际走 `fill_*` 的路径成立。

五类错误各有落点：缺来源记录 → `FreeSpanWithoutMemorySource`（free 表）或 `ReservedSpanWithoutSource`（reserved 表）；权威与记录不匹配 → “declared RAM authority … has no source records”；重复提交 → 走 `fill_*` 的路径第二次调用 panic；半提交（写而未提交）在现行 API 中不可表示；跨镜像指针 → 接收侧读到零或 fault。

### 3.8 失败对照与本章小结

把主线做反，有四类有学习价值的坏法；每条给“违反哪条设计侧不变量 + 正确做法 + 代码落点”：

- **发送侧只传指针**：`BootReport` 的切片指向 shim 的栈或 UEFI 池，接收侧跨镜像后读到零或 fault；这违反设计侧 I1。正确做法是接收侧先把切片深拷进自己的 `.bss`，再发布 `KernelInfo`。代码落点是 wire 的形状：[WireBootModule](os/libs/minix-boot/src/handoff_v1.rs) 只有定长标量与数组，[BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs) 的信封没有指针字段。
- **接收侧不看 `authority`**：声明是 UEFI 快照、记录却来自 DTB，覆盖审计无法判断哪份记录该被采信；这违反设计侧 I2。正确做法是把 `authority` 放进 `KernelInfo`，让“图和它的声明”成为同一个值。代码落点是 [audit_source_coverage_for](os/libs/minix-boot/src/memmap_source.rs) 与 [validate_requiring_sources](os/libs/minix-boot/src/kernel_info.rs)。
- **重复提交或借用逃逸**：对同一族 `fill_*` 调第二次会 panic；把 `BootReport` 的切片存成比 `BootStorage` 活得更久的引用，则切片活过 backing；这违反设计侧 I3。正确做法是每族只提交一次、接收侧只保留 `.bss` 支撑的 `'static` 切片。代码落点是 [fill_source_records](os/libs/minix-boot/src/boot_storage.rs)（第二次调用断言失败）与 [BootStorage](os/libs/minix-boot/src/boot_storage.rs) 的私有字段。
- **先消费再校验**：坏布局在第一次 `alloc_pt_page` 或第一次遍历内存图时才炸，现场离交接点隔着整个建根流程；这违反设计侧 I4。正确做法是门链先跑，失败停在可读的断言处。代码落点是 [arch_boot_finish](os/kernel/src/lib.rs)（直核面建表前门）与 [validate_before_tables](os/libs/minix-boot/src/kernel_info.rs)。

**本章小结**：四个设计决策是——按值交接（wire 或借用视图，接收侧深拷）、两张表与来源记录（未预过滤投影 + 逐字节可解释）、所有权与分配器换手（`BootStorage` 每族 `fill_*` 一次、`report()` 只读已提交前缀；续游标不重发页、机制标量进 wire）、门链（按失败类分层、先校验后消费）。这四个决策与四类失败对照是第 4 章实现与后续章审查的输入；第 4 章不再重述理由。

---

## 4. 实现详解

第 3 章给了四个类型、这套所有权与这条校验链；本章把它们落到三条生产链加两条直核辅助面（五条路径）、六个 `.bss` 落地区与两条接收路径上。发送侧在 `os/boot-shim` 与 `os/kernel-image`，共享类型与校验在 `os/libs/minix-boot`，接收侧在 `os/kernel`。下面的片段是示意与节选，不是逐字源码；准确性以锚点指向的仓库代码为准。表中列数对齐，便于按行核对。阅读顺序：入口链 → UEFI 九动作 → 取件 → 直核准备 → 发送视图与接收构造 → 落地区 → 换手 → C 对照 → Direct Map → 边界。

五条路径的主干如下：

| 路径 | 入口 | 接收/交接 | 结束 |
|---|---|---|---|
| x86_64 UEFI | `prepare_and_enter_kernel_image` | `enter_kernel_image_v1` → `arch_boot_resume_v1` | `kmain` |
| aarch64 UEFI | `prepare_and_enter_kernel_image` | `enter_kernel_image_v1` → `arch_boot_resume_v1` | `kmain` |
| riscv64 U-Boot shim | `uboot_main` → `prepare_boot` | `enter_kernel_image_v1` → `arch_boot_resume_v1` | `kmain` |
| riscv64 直核 bootface | `bootface` → `run_self_boot` | `arch_boot` → `arch_boot_finish` | `kmain` |
| aarch64 直核 bootface | `bootface_a64` → `run_self_boot` | `arch_boot` → `arch_boot_finish` | `kmain` |

三个实现助手名先在这里给出一句释义：`land_slice` 是 `land_and_store` 的单切片助手，`resume_boot_pt_alloc` 是 `BootAlloc::resume` 的全局实例包装，[pair_and_classify](os/boot-shim/src/ebs_pair.rs) 是 §4.2 的配对循环。

### 4.1 入口与调用链

三条发送入口与两条接收面的入口、下游与 store 入口放在一张表里；本表按入口列，不是按五条路径逐行对应。读这张表先看“store 入口”一列：直核路径落 `store_boot_report`，跨镜像路径落 `store_kernel_info`，两条链在 `kmain` 消费前汇合。

| 入口 | 所属路径 | 下游 | store 入口 |
|---|---|---|---|
| `prepare_and_enter_kernel_image` | x86_64 / aarch64 UEFI | `enter_kernel_image_v1` → 独立镜像 `_start` → `arch_boot_resume_v1` | `store_kernel_info` |
| `uboot_main` → `prepare_boot` | riscv64 U-Boot shim | `enter_kernel_image_v1` → `arch_boot_resume_v1` | `store_kernel_info` |
| `run_self_boot`（`bootface` / `bootface_a64`） | 两个直核面 | `arch_boot` → `arch_boot_finish` | `store_boot_report` |
| `arch_boot_finish` | 直核接收面 | `store_boot_report` → `arch_boot_impl` → `jump_to_kmain` | `store_boot_report` |
| `arch_boot_resume_v1` | 跨镜像接收面 | `decode_envelope` → `resume_additive` → `jump_to_kmain` | `store_kernel_info` |

分类只有一套：文件路径（UEFI 与 U-Boot shim）与直核路径（`run_self_boot`）按“谁取件”分，不再另立第三套“UEFI/DTB 路径”。

U-Boot shim 的准备段在 [uboot_main](os/boot-shim/src/uboot_main.rs) 中按顺序执行：`parse_hex_arg` 解析 argv，`install_dtb_ptr` 装 DTB 指针，`build_shim_table` 自建 `BootFileTable`（魔数名 `MNXBOOT1`），`install_boot_file_table` 装表地址；argv 缺失与表项路径越界在读取前 fail-closed；文件超出 staged 槽位时由 `staged_elf_used_len` 截断并串口告警。随后 `prepare_boot` 接管内核/模块装载与语义表构造。shim 自建表的原因：U-Boot 只 stage 文件，预置表的 `phys_addr` 可能读到陈旧值。

跨镜像跳转的入口寄存器约定也放在本节。三条 v1 路径都只传 arena 基址一个数；`arch_boot_resume_v1` 的签名就是 `pub fn arch_boot_resume_v1(arena_pa: u64) -> !`，RAM 权威与根页表物理地址都从信封解码（`scalars.ram_authority` 写进 `KernelInfo.authority`，`scalars.root_page` 交给加性恢复）：

| 路径 | 发送侧约定 | 镜像入口如何接收 | 接收函数 |
|---|---|---|---|
| x86_64 UEFI | `rbx` = arena 物理基址 | `_start` 清 `.bss` 时保留 `rbx`，随后 `mov rdi, rbx`；Rust 面按第一个参数收到 | `arch_boot_resume_v1(arena_pa)` |
| aarch64 UEFI | `x0` = arena 物理基址 | `_start` 的 `bl` 不动 `x0`，Rust 面按第一个参数收到 | 同上 |
| riscv64 U-Boot shim | `a0` = arena 物理基址 | `fence.i; jr` 后 `a0` 原样到达 | 同上 |

直核面的入口参数由 RISC-V 启动约定给出：riscv64 的 `a0` 是 boot hart id（启动 hart 的编号）、`a1` 是 DTB 物理地址；aarch64 用链接期常量 `DTB_PA`。

x86_64 的 `rbx` 不是随便挑的：内联汇编不能用 `rbx`（LLVM 保留它），所以搬运动作放在一个小全局汇编函数里；SysV 把 `entry` 放 `rdi`、`arena_pa` 放 `rsi`，stub 再把它们移到 `rax`/`rbx`，清中断与方向标志后跳转。镜像 `_start` 清完 `.bss` 再把 `rbx` 移到 `rdi`，Rust 面因此像普通函数一样收到 arena 基址。

`arch_boot_resume_v1` 之后是只增量的高半恢复：先把六个分区解码进 `.bss`，构造 `KernelInfo`，跑 strict 与 postconditions，续上 bump 游标，再进 `resume_additive`。`resume_additive` 的内部顺序是 `boot_validate_and_prepare` → DM 规划 → `set_current_root_phys` → `store_kernel_info` → `establish_boot_dm` → `jump_to_kmain`。它**不重建活动根**——`new_from_page` 会把承载当前函数的根清零。直核面的接收尾巴不同：`arch_boot_finish` 在建表前跑两道门，落 `store_boot_report`，再由 `arch_boot_impl` 建根、开分页、建 DM，最后 `jump_to_kmain`。

建根的五步（Step 0–4）这套编号在本章只在这里总列一次，后文只按编号回指：Step 0 校验与分配器注册检查（`boot_alloc_region()` 为 `None` 即停机）；Step 1 恒等映射；Step 2 内核高半映射（高半设备别名、设备窗口页）；Step 3 开分页；Step 4 DM 覆盖（概念入口见 §4.8）。跨节引用的稳定编号只有三套：Step 0–4、UEFI 发送动作 1–9、模块装载防线 A–D；判定步 1–5 与主表十条加表外两处参数分歧是节内局部编号。

x86_64 UEFI 一条路径的完整路标如下（失败落点在后文各节展开）：

```text
// 示意（路标归并），os/boot-shim/src/uefi_helpers.rs:fn prepare_and_enter_kernel_image。
UEFI 固件
  ├─ boot-shim .efi main
  │    └─ prepare_and_enter_kernel_image(BOOT_PT_BUMP_PAGES)
  │         ├─ 准备：读 kernel.elf + 12 模块；分配 root/bump/arena；构造 BootReport 并序列化进 arena（EBS 前）
  │         ├─ 退出固件服务：配对 GetMemoryMap/ExitBootServices
  │         └─ 交接：建根；开分页；enter_kernel_image_v1
  ├─ enter_kernel_image_v1：跳独立 kernel.elf 的高半入口
  ├─ arch_boot_resume_v1：解码六个分区进 .bss → strict 校验 → resume_additive
  └─ kmain：strict 与 postconditions 复核 → scheduler
```

`BOOT_PT_BUMP_PAGES` 是**页表页预算**（[BOOT_PT_BUMP_PAGES](os/boot-shim/src/lib.rs)，常量值 1024，即 4 MiB；两个直核面另用 [PT_BUMP_PAGES](os/kernel-image/src/bootface_common.rs) = 256）。预算是上限而不是用量：

- 跨镜像路径要建恒等映射、内核高半映射、Direct Map 覆盖、引导身份窗口的逐页拆解以及 arena 之后的页表链，全部从同一个 bump 池取页；两个直核面的覆盖量级更小，1 MiB 够用。两者没有共享常量，因为它们描述的不是同一个上界。
- 实际消耗由 `boot_alloc_used_bytes()` 在交接时记为 `kernel_allocated_dynamic`，不靠预算反推。
- 未用部分不退回：VM 交接按 `boot_alloc_region()` 把整段扣除。UEFI 路径下 bump 区不在 conventional 列表里，这条扣除对 free list 是空操作；扣整段防的是自引导等路径把 bump 区记进清单的情形。

### 4.2 UEFI 路径：九个动作与产出归属

两条 UEFI 生产链（x86_64 与 aarch64）共用同一个入口（[os/boot-shim/src/uefi_helpers.rs:fn prepare_and_enter_kernel_image](os/boot-shim/src/uefi_helpers.rs)）。U-Boot 路径的入口是 `opensbi_helpers::prepare_boot`，两条入口不共享函数；取件共用 `FileLoader` trait（两个实现分别走 `SimpleFileSystem` 与 `BootFileTable`）。端到端路标以 §4.1 的图为准。

九个动作按当前实现的实际顺序列出；动作 ID 只是稳定标签：

| # | 动作 | 产出 | 归属 | 失败出口（`halt` 停机 / `panic` 带诊断退出；非致命结果单列） |
|---|---|---|---|---|
| 1 | 读 kernel ELF 并验证布局（`UefiFileLoader` + `compute_kernel_layout` + `validate`），断言 `e_entry == kern_virt_base`（`entry_point` 不进交接载荷） | 已验证的段表与布局 | 01 发送 | 文件缺失、段重叠或 ELF 畸形 → panic |
| 2 | `reserve_kernel_span` 预订 LMA 跨度，`record_kernel_span` 记跨度 | `[kern_phys_base, +kern_size)` 的 `LOADER_DATA` 区间 | 01 发送 | `AllocateAddress` 拒绝 → halt |
| 3 | 分配 root 页与 bump 区，`init_boot_pt_alloc` | root/bump 区间与游标 | 01 发送 | 分配失败 → halt |
| 4 | 把 ELF 段拷入 LMA（`load_segments_into_phys_memory`） | 段字节落在预订跨度内 | 01 发送 | 拷贝失败 → panic |
| 5 | `load_boot_modules_into` 取数，`fill_modules` 提交 12 个 boot modules | `BootModule` 表与名字 | 01 发送 | 缺件、容量或越界 → panic |
| 6 | `find_platform_sources_into` 取数 → `fill_platform` 提交；`collect_param_buf_into` 归一化 → `fill_param` 提交 | `PlatformDescSource` 列表与 `param_buf` | 01 发送 | 源缺失 → 空表；参数逐条拒绝/整条丢弃 |
| 7 | 分配 arena 并序列化信封、模块、平台源、参数 | `BootHandoffV1` 信封与三个非内存图分区（模块/平台源/参数） | 01 发送 | 容量不足 → panic |
| 8 | `fill_map_tables` 内先 `preflight_dtb`（`NeedBiggerBuffer` 时扩大 buffer 重试），再 `pair_and_classify`（配对循环）分类并 `ExitBootServices`（同一 MapKey） | 两张内存表、source 记录、退出固件 | 01 发送 | MapKey 失效/缓冲不足 → 重试或 halt |
| 9 | EBS 后 `cross_validate_config_dtb`、`assert_bootstrap_outside_memmap`、`report_memmap_source`，再建根、补运行期字段、跳转 | 复核结果与 `enter_kernel_image_v1` 调用 | 01 发送 → 02 接收 | 边界/配置不一致 → halt |

顺序上有三条硬边界：序列化在 EBS 之前（动作 7 早于动作 8），分类与 EBS 是同一个步骤（动作 8），EBS 之后的复核与跳转是动作 9。分类不是开场动作，也不能挪到 ELF 加载之前。

动作 9 的 `assert_bootstrap_outside_memmap` 里的 bootstrap 指 root 页、bump 区与 arena 三笔引导期分配，不是 §3.4.1 已删除的 `bootstrap_start`/`bootstrap_len` 字段；下文的 `bootstrap_alloc_limit()` 也指这三笔分配的上限。

#### 4.2.1 描述符分类：五步判定与两道内联闸

分类与 [os/boot-shim/src/ebs_map.rs:fn adjudicate](os/boot-shim/src/ebs_map.rs) 源码注释逐行对应，是五步加两道内联闸（[os/boot-shim/src/ebs_map.rs:fn classify](os/boot-shim/src/ebs_map.rs) 负责整图）：

判据里的七个令牌先立住：

- `LAST_KNOWN`：`UNACCEPTED`（15），类型大于它落 `UnknownType`。
- `KNOWN`：全部已识别属性位的并集。
- `AMBIGUOUS`：UEFI 2.10 与 2.11 两套官方文本对同一位置命名冲突的位（`WRITE_PROTECT`/`READ_PROTECT`/`EXECUTE_PROTECT`/`NON_VOLATILE`/`MORE_RELIABLE`），任一置位即拒绝。
- `PROFILE_ONLY`：只存在于某一固件编码的位（`READ_ONLY`/`SPECIAL_PURPOSE`/`CPU_CRYPTO`），任一置位即拒绝。
- `TYPE_INDEPENDENT`：`RUNTIME | NON_VOLATILE | SPECIAL_PURPOSE`。
- `WRITE_BACK`：write-back 缓存属性位。
- ISA 属性：`ISA_VALID`（有效性位）与 `ISA_MASK`（架构专用属性位），任一置位即拒。

当前只有 `RUNTIME` 能到达判定步 4——另两位（`NON_VOLATILE`/`SPECIAL_PURPOSE`）在步 1 已被拦下。

| 步 | 判据 | 命中 | 未命中 |
|---|---|---|---|
| 判定步 1 | 类型 ≤ `LAST_KNOWN`、属性只有 `KNOWN` 位、无 `AMBIGUOUS`/`PROFILE_ONLY` 位、无 ISA 属性（`ISA_VALID` 或 `ISA_MASK` 任一置位即拒） | 继续 | 报错（`UnknownType`/`AmbiguousAttribute`/`ProfileAttribute`/`UnknownAttribute`/`IsaAttributes`） |
| 判定步 2 | 类型 ∈ {`UNACCEPTED`, `PAL_CODE`} | `RefuseToBoot`（先于后续一切） | 继续 |
| 内联闸 | `checked_shape`：描述符结构可表示 | 继续 | 报错 |
| 判定步 3 | `RESERVED`/`UNUSABLE` → `Excluded`；`MMIO`/`MMIO_PORT_SPACE` → `DevicePath` | 定档返回（先于属性判定） | 继续 |
| 内联闸 | `checked_len`：`start + len ≤ pa_limit` | 继续 | `OutOfPhysRange` |
| 判定步 4 | 属性含 `TYPE_INDEPENDENT` | `Side` | 继续 |
| 判定步 5 | `WRITE_BACK == 0` → `Side`；否则按类型表：`CONVENTIONAL` 可分配，`LOADER_*`/`BOOT_SERVICES_*`/`ACPI_RECLAIM` → `ReservedMapped`，其余 → `Side` | 定档返回 | 类型表兜底 |

两道内联闸的覆盖范围不同：`checked_shape` 在判定步 2 之后、判定步 3 之前，所有未被步 2 拒绝的描述符（含 `Excluded`/`DevicePath`）都经过它；`checked_len` 在判定步 3 之后，而步 3 命中者已经定档返回，所以 `Excluded` 与 `DevicePath` 不经过 `checked_len`。整图级拒绝不属于单条五步：`classify` 还会拒绝同一地址域的描述符两两重叠（`OverlapsDescriptor`）以及四类容量上限（`WIRE_MEMMAP_CAP`、`WIRE_RESERVED_CAP`、`WIRE_SOURCES_CAP`、`SIDE_CAP`），命中即整张图 fail-closed。

`Excluded`、`Side` 与 `DevicePath` 都不进 free list，也不进 `reserved_regions`：它们是固件声明“不要分配 / 不是内存 / 带独立语义”的区间，交给内核只会让它在 4 KiB 粒度下错误地恒等映射设备窗口，或把保留段当空闲内存。

`bootstrap_alloc_limit()` 是引导期分配的物理上限，取 `boot_dm_admissible_end() - 1`：`AllocateType::MaxAddress(limit)` 的语义是“分配出来的末字节不超过 `limit`”，所以传“最后一个可接受的字节”即 `bound - 1` 就足够。`boot_dm_admissible_end()` 是 `min(BOOT_IDENTITY_MAP_END, VM DM 窗口的物理上界)`（`BOOT_IDENTITY_MAP_END = 0x1_0000_0000`，定义在 `os/arch/src/lib.rs`）：bump 池与 arena 既要能被恒等写通道写到，又要能被 VM 的 Direct Map 窗口表示。分类器的 `pa_limit()` 是另一个界——x86_64 为 `1 << 52`、aarch64 为 `1 << 48`，只用于 `pair_and_classify` 的 `checked_len`；两者不可互指。

```rust
// 节选（文档注释删节），os/boot-shim/src/uefi_helpers.rs:fn bootstrap_alloc_limit。
fn bootstrap_alloc_limit() -> u64 {
    boot_dm_admissible_end()
        .checked_sub(1)
        .expect("DM-admissible bound must sit above address zero")
}
```

### 4.3 取件函数与两种来源

取件的共用部分在 [loader.rs](os/boot-shim/src/loader.rs) 的 `load_kernel_with_loader_gated`：它只依赖 `FileLoader`，流程是“读内核 ELF → 算布局 → 断言 `e_entry == kern_virt_base` → 验证段表 → 拷贝前布局闸 → 把段拷进 LMA”。布局闸检查 U-Boot shim 的 bump 池固定分区：内核 LMA 跨度一旦与池相交，必须在写入第一个段字节之前拒绝——拷完再查只会报告已经造成的破坏。

两种 `FileLoader` 实现与 `FileBytes` 的差异、U-Boot 表构建的细节在 §3.5.1 已给出；本节只保留共用 loader 的装载行为与生产/测试入口。

模块装载走同一份 `load_boot_modules_into`：按 `MODULE_NAMES` 顺序逐个 `read`，缺件即 panic；用 `elf_file_end` 把长度修剪到最后一段 PT_LOAD 的文件尾，零字节或裁剪后为空的模块在取页前 fail-fast、不构造 `len = 0` 的 `BootModule`；`num_pages = (data.len() + 4095) / 4096` 向上取整；页内余量显式清零；`BootModule.len` 记修剪后的运行期文件长度 [ARCH: module length is trimmed to the last PT_LOAD file end; C reports the whole module file span]。模块长度的裁剪由带 `#[test]` 的集成测试 `test_load_boot_modules_into_trims_elf_to_file_end` 钉住，缺件与空模块的 panic 文案由 `should_panic(expected = ...)` 钉住。名字表只有一份权威表 `BOOT_MODULE_IDENTITIES`，两个派生视图（名字数组与进程号数组）从它生成；位置不是进程号——`ds` 在位置 0、进程号是 6。

直核面的失败覆盖见 §4.3A；本节装载防线 A–D 的失败形态见本段后文。装载防线 A–D 仍然生效，但它们是**发送侧/接收侧的分工**，不是本节的主线：A 查每个段的文件字节区间与该段及所有段的目标 LMA 不相交；B 查各段目标 LMA 两两不相交；C 查模块区间不落进内核物理跨度；D 由接收侧 `validate_requiring_sources` 重查同一对关系并追加模块对模块。文件字节区间彼此之间的重叠不查——只读拷贝无害。任一条命中即 halt。

生产/测试段装载分界：`load_segments_into_buffer` 只在测试里编译，生产走 `load_segments_into_phys_memory`；越界段与低于 `buf_base` 的段分别由 `test_load_segments_into_buffer_too_small_writes_nothing` 与 `test_load_segments_into_buffer_skips_segments_below_the_base` 覆盖。

### 4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖

两个直核面共用 `run_self_boot`。模块来源只有 `BootFileTable`，表址只有 DTB `/chosen` 的 `opensbi,boot-file-table` 一条实际通道（`a2` 备用通道仓内无生产者，不实际使用）。准备段按四步复述：

1. **几何校验**：`dtb_blob_aligned` / `dtb_bounded` / `dtb_magic_ok` / `dtb_len_ok` / `fdt_layout::validate` → `Fdt::new` / `DtbMemoryMap`。
2. **取表**：`fdt_table_pa` / `select_boot_table` / `table_magic_ok`。
3. **bump 与模块摆放**：`bump_alloc_pages` × 3 → `init_boot_pt_alloc` → `place_modules`。
4. **填表与发布**：`fill_platform` / `fill_param` / `fill_map_tables` / `fill_source_records` → `storage.report` → `validate_requiring_sources` → `arch_boot`。

本节“失败覆盖”是验证覆盖：列出各 halt/放行臂由谁验证，不是 §3.8 的不变量失败对照；失败形态仍回指 §3.8。

覆盖表把每条失败臂与验证手段对上：

| 条件 | 放行或 halt | 覆盖手段 |
|---|---|---|
| DTB 对齐 / header 越界 / blob 越界 / bump 耗尽 | 放行侧：QEMU 固定放置稳定执行；halt 侧：fail-closed 分支 + 代码审阅 | [test-kernel-image-riscv64-bootface.sh](os/qemu-tests/test-kernel-image-riscv64-bootface.sh)、宿主谓词与代码审阅 |
| container invalid / DTB parse failed / 无可用 `/memory` | halt | fail-closed 分支 + 代码审阅 |
| BootFileTable magic bad / no BootFileTable / module placement failed | halt | QEMU 可合成负例（同上脚本） |
| 坏表址（unaligned / outside，归入 no BootFileTable） | halt | QEMU `neg_case`（同上脚本） |
| DTB magic bad | halt | 宿主 `dtb_magic_is_pinned` 钉住谓词；QEMU 先拒绝，内核臂不可达 |
| bump 池重叠（两条 halt 分支） | halt | 代码审阅；宿主与 QEMU 不构造冲突常量 |

### 4.4 发送视图与接收构造

五条路径在数据形状上收敛：发送侧都只构造 `BootReport<'_>`——两个直核面直接借用栈上的 `BootStorage`，三条 v1 路径把它序列化进 arena 协议；接收侧统一走 `land_and_store`：两个直核面经 `store_boot_report`，三条 v1 路径经 `arch_boot_resume_v1` 解码后由 `store_kernel_info` 包装。直核入口真正拷贝；v1 的切片已在解码时落进 store，入口处同址跳过。这些 store 就绪后再生成 `KernelInfo`。发送侧不构造 `KernelInfo`。每条路径仍各自产出自己的两张表，共享的是形状而不是一个构造函数。

```rust
// 节选（字段顺序与省略的派生访问器见源码），os/libs/minix-boot/src/boot_storage.rs:struct BootReport。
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

这份定义展示设计侧 I1 的难点：发送视图里除三个跨度标量外，字段全是**借用**，所以它的生命周期参数 `'a` 不能跨过交接。`source_records` 字段把设计侧 I2 变成数据而不是注释；`kern_*` 三个值存在，而 `user_sp`/`syscall_entry` 不存在，因为后者是纯重述——凡是能由编译期常量推导的，都不进入交接面。

两条构造路径的 backing 不同：

- **跨镜像路径**：`arch_boot_resume_v1` 先 `decode_envelope` 校验头与信封，再把六个分区分别解码进落地区（内存图、保留区、模块与名字伴生池、平台源、参数、来源记录；容量与写入者见 §4.5）；随后用这些 `.bss` 指针构造 `KernelInfo`。`'static` 切片由内核 `.bss` 支撑，不指向 arena。
- **直核路径**：`arch_boot_finish` 把发送侧 `BootReport<'_>` 交给 `store_boot_report`，经 `land_and_store` 深拷进同一组 `.bss` 落地区，再构造 `KernelInfo`。来源是调用方栈上的 `BootStorage`，拷贝完成后发送侧可以消失。

各字段的来源（`BootReport` 字段与接收侧 `KernelInfo` 字段）：

| 字段 | 谁填 / 值从哪来 |
|---|---|
| `memmap` | 五条路径都填；UEFI 用配对循环最后一次成功 `GetMemoryMap` 的 conventional 列表，U-Boot shim 用 DTB `/memory`，riscv64 直核用 DTB `a1`（入口寄存器携带的 DTB 物理地址），aarch64 直核读固定 `DTB_PA`（链接期常量） |
| `reserved_regions` | UEFI 用 `ReservedMapped` 列表；U-Boot 与 riscv64 直核用 DTB 以 `KERN_PHYS_BASE` 裁剪的保留段；aarch64 直核 `fw_end = 0` |
| 三个镜像跨度字段 | 文件路径的装载函数由各 PT_LOAD 段的 `min(vaddr)`/`min(paddr)`/`max(paddr+memsz)-min(paddr)` 算出，并断言 `e_entry == min(vaddr)`；两个直核面使用 `run_self_boot` 的链接期常量 |
| `boot_modules` | 按 `MODULE_NAMES` 顺序的 12 项 |
| `source_records` | U-Boot shim 与两个直核路径填 `BootReport`；两条 UEFI 路径由分类器直写 wire（storage 切片为空）；接收侧按路径落 `.bss` |
| `authority` | 不在 `BootReport` 中，由 `store_boot_report` 第二实参传入；直核面传 `RamAuthority::DTB`；U-Boot shim 发送侧传 `InputObjectId::DtbBootInput`，wire tag 0 解码为 `RamAuthority::DTB`；v1 接收侧从 wire 解码（UEFI 发送侧传 `InputObjectId::UefiMemoryMap`，解码为 `RamAuthority::UEFI`） |
| `platform_sources` | UEFI：Configuration Table 扫描结果（DTB/RSDP，带 `len`）；U-Boot shim：`[DTB]` 或空；直核面：DTB |
| `param_buf` | 各路径 normalizer 输出：UEFI 读 `LoadOptions`，U-Boot shim 与直核读 DTB `/chosen/bootargs` |
| v10 起不再是字段 | `startup_objects` 随 v10 删除、无接收侧替代字段；`user_sp` 取 `minix_types::USER_STACK_TOP`；`kern_stack_top` 由 `kern_virt_base + kern_size` 派生；`syscall_entry` 取各架构的 `syscall_entry_va()` |

`kern_stack_top` 有三条语义：

- **两个 Rust 侧对象**：`kern_stack_top` 是镜像尾（Rust 链接脚本 `.bss` 末尾 `ALIGN(0x200000)` 收口后的地址）；`kernel_boot_stack_top` 是 64 KiB 引导栈数组自身的顶，定在收口之前，两者相差 0 到 (2 MiB − 16) 字节（栈顶按 16 字节对齐）。C 的 `_kern_size` 是跨度而不是栈顶，C 侧对应量是 `vir_kern_start + _kern_size`。
- **收口填充**：`jump_to_kmain` 把 sp 置到镜像尾，栈向下生长先穿过这段填充；填充属于末段 memsz，已映射可写。
- **清零语义**：只对跨镜像路径成立——两个直核面的 `_start` 只清到 `__bss_end`，栈是先写后读，安全性不依赖清零。

`arch_boot_finish` 的公共尾巴只有五行（[arch_boot_finish](os/kernel/src/lib.rs)）：

```rust
// 节选（诊断注册、可信链断言与注释删节），os/kernel/src/lib.rs:fn arch_boot_finish。
report.validate_before_tables();
report.check_boot_postconditions();
let kinfo = store_boot_report(report, authority);
arch_boot_impl::<A>(kinfo, root_page);
unsafe { H::jump_to_kmain(kinfo) }
```

发送视图与接收视图共用同一份校验体：它收 `&BootReport<'_>`，覆盖 `memmap`、`reserved_regions`、`boot_modules`、`platform_sources`、`param_buf`、`source_records` 与 `kern_virt_base`/`kern_size`/`kern_phys_base` 三个跨度字段；`kern_virt_base > u32::MAX` 的下界另由 `check_boot_postconditions` 检查。`KernelInfo` 把这九个字段存成一份 `BootReport`；接收侧以 `&kernel_info.report` 显式传入校验体，两份形式因此不能漂移。

分配器与布局门在 `boot_validate_and_prepare`（[boot_validate_and_prepare](os/kernel/src/lib.rs)）；它在各路径上的执行位置见 §3.7 的门链，这里只列它检查什么：

```rust
// 节选（校验段；其余断言、分配器注册与能力探测删节），os/kernel/src/lib.rs:fn boot_validate_and_prepare。
assert!(ks > 0, "arch_boot: kern_size must be > 0");
assert!(
    kp.is_multiple_of(0x1000),
    "arch_boot: kern_phys_base must be page-aligned"
);
require_boot_region::<A>(boot_alloc::boot_alloc_region());
```

校验按防线层次组织，不是所有路径共用一条执行序：

1. `boot_validate_and_prepare`（建根前准备）：`ks > 0`、两个基址页对齐、`kern_stack_top` 16 字节对齐、boot bump 区间已注册（`boot_alloc_region()` 非 `None`，否则停机）、页大小能力（`detect_boot_page_support`）。`pt_alloc` 由本函数按 `is_registered()` 守卫注册，不是 fail-closed。物理上限不在这里查——窗口表由调用方随后组装，组装完调 `BootWindows::check(phys_addr_limit)` 逐窗比较 `end <= phys_addr_limit`，并把返回的 `CheckedWindows` 交给建根函数。
2. `validate_before_tables`（建表前门）：`kern_size != 0`、`memmap` 非空、`param_buf.len() <= 1024`。它不查 `boot_modules` 非空（QEMU 测试内核合法携带空模块表）。共享校验体还检查 `platform_sources` 的空址、kind、溢出、两表升序与两两不相交等。
3. `check_boot_postconditions`：v10 之后只剩一条可被剩余字段证伪的关系——`kern_virt_base > u32::MAX`（4 GiB 门）。
4. `KernelInfo::validate_requiring_sources`（`kmain` 入口）与生产路径的 strict 变体：复核非地址不变量、检查生产内核的 `boot_modules` 非空、按 `authority` 要求 `source_records` 覆盖投影内存图，并要求内核物理跨度落在某条 `memmap` 或 `reserved_regions` 区间内。

窗口类型的边界规则：裸 `(u64, u64)` 只允许出现在固件与分配器边界；进入内核内部一律 `PhysRange`。`BootWindows::push` 是转换点，`PhysRange::new` 拒绝反向区间，`push` 自己拒绝空区间，两条负控都有宿主测试。

#### 4.4.1 门与失败类

路径间实际执行序见 §3.7；同名六道门（`check_header`、`boot_validate_and_prepare`、`validate_before_tables`、`check_boot_postconditions`、`validate_requiring_sources`、`authority_has_source_record`（独立调用只在直核面；v1 严格路径在 `validate_requiring_sources` 内已含同一断言））不在本表重复，挡的 bug 见 §3.7 的表。这里只补 §3.7 未展开的窗口上限、共享校验体细节、strict 变体的模块名核对与规划期说明：

| 门 | 校验点 | 挡的 bug |
|---|---|---|
| 窗口组装后 | 每窗 `end <= phys_addr_limit`，建根只收 `CheckedWindows` | 某个引导窗口越过平台物理上限 |
| 共享校验体（建表前门、`kmain` 入口与生产路径 strict 三处都跑） | 两表升序/互不相交；`platform_sources` 空址/kind/溢出；内核与模块、模块与模块按半开区间不重叠 | 保留区被当空闲页发出、跨二进制载荷踩到别人身上 |
| strict 变体（生产路径与 `kmain` 入口） | 按 `MODULE_NAMES` 位置核对模块名 | 伪造模块名 |
| 规划期（不是门） | `plan_kernel_mapping` 的首选/回退选择 | 镜像跨距不满足回退尺寸对齐时，规划阶段给出可读错误 |

### 4.5 六个落地区

这些 store 是设计侧 I1 深拷的落点：发送侧内存不得作为 `KernelInfo` 的 backing。六个落地区、一个名字存储池、一行 `KernelInfo.report.memmap` 切片视图与两个 `VmBootHandoff` 交接字段如下。这张表是进程内落地区容量的权威，wire 分区容量见 §3.2.3.1：

| 落地区 / 交接字段 | 容量 | 写入者 | 消费字段 | 溢出行为 |
|---|---|---|---|---|
| `RESERVED_REGION_STORE` | 256（`RESERVED_REGION_STORE_LEN`） | 直核 `store_boot_report` / 跨镜像 `decode_reserved_regions` | `establish_boot_dm` 的 source 4（Direct Map 的保留区候选来源，见 §3.3）、`build_vm_handoff` | panic |
| `MEMMAP_REGION_STORE` | 128（`MEMMAP_REGION_STORE_LEN`；C 有效 16 条，`MIN(MAXMEMMAP=40, NR_MEMS=16)`） | 直核 `store_boot_report` / 跨镜像 `decode_memmap` | `vm_handoff::classify`、VM 物理分配器 | panic |
| `BOOT_MODULE_STORE` | 12（`NR_BOOT_MODULES`） | 直核 `store_boot_report` / 跨镜像 `decode_modules` | 启动执行阶段的模块表、`build_vm_handoff` | panic |
| `PLATFORM_SOURCE_STORE` | 4（`PLATFORM_SOURCE_STORE_LEN`，真实上限 2 × 有意余量） | 直核 `store_boot_report` / 跨镜像 `decode_platform_sources` | 04 篇的平台描述符解析 | panic |
| `PARAM_BUF_STORE` | 1024（C 的 `MULTIBOOT_PARAM_BUF_SIZE`） | 直核 `store_boot_report` / 跨镜像 `decode_param_buf` | `GET_MONPARAMS` | panic（先清零再复制） |
| `SOURCE_RECORD_STORE` | 296 条（`WIRE_SOURCES_CAP`，每条 72 B） | 直核 `store_boot_report` / 跨镜像 `decode_sources` | `validate_requiring_sources` 与 `BootReport::validate_before_tables` | panic |
| `BOOT_MODULE_NAME_STORE` | 12 × 16 B（每槽 16 B） | 直核 `store_boot_report` / 跨镜像解码后写池 | `BootModule.name` 的 backing | 直核 15 字节截断，不 panic；v1 至多 16 字节，非 UTF-8 panic |
| `KernelInfo.report.memmap` | 无独立容量 | 接收侧构造 `KernelInfo` 时取 store 已提交前缀 | 切片视图 | 不适用（切片） |
| `VmBootHandoff.free_regions` | 64（`VM_BOOT_HANDOFF_MAX_REGIONS`） | `build_vm_handoff` | VM 自由页清单 | 交接前容量断言 panic（fail-closed） |
| `VmBootHandoff.deducted` | 47（`VM_BOOT_HANDOFF_MAX_DEDUCTED`） | `build_vm_handoff` | VM 扣除记录 | 交接前容量断言 panic（fail-closed） |

上表六类 store 与 `BOOT_MODULE_NAME_STORE` 都定义在 [globals.rs](os/kernel/src/globals.rs)。名字池是唯一允许截断的存储区：直核路径 `store_boot_report` 取 `n = bytes.len().min(BOOT_MODULE_NAME_LEN - 1)`，截断后用 `core::str::from_utf8` 造 `&'static str`，若切开多字节序列则取 `valid_up_to()` 的最长合法前缀；v1 接收路径由 `arch_boot_resume_v1` 直接写池，`name_len` 取到 16，不做 `min(15)`，随后用 `from_utf8(...).expect`；这一层只拒非 UTF-8，ASCII 约束由 strict 门的模块名位置核对兜底，因此合法 UTF-8 的非 ASCII 名会过 `from_utf8`、在 strict 门被拒。`store_kernel_info` 的首次调用对同址 v1 切片跳过拷贝，不重写名字；再次调用会先命中一次性守卫而 panic。

`land_and_store` 的单切片助手 `land_slice` 里的 `if src.as_ptr() != dst.as_ptr()` 不是防御性假设：生产路径有两个 store 调用点——`arch_boot_finish` 的 `store_boot_report` 传发送侧 `BootReport`（真正拷贝一次）；`resume_additive` 的 `store_kernel_info` 源已是前一步解码落进 store 的切片（同址，跳过）。`kmain` 不调用 `store_kernel_info`：它通过 `kernel_info()` 读同一 `.bss` 槽；`store_kernel_info` 顶部的一次性守卫会让第二次调用直接 panic，不是同址 no-op。守卫是 check-then-write，不是原子 CAS，它依赖启动路径在 BKL/SMP 之前的单线程前提。`ptr::copy` 是为**部分重叠**保留；精确同址由指针相等检查跳过。

六个落地区容量与名字池容量各有独立依据：`RESERVED_REGION_STORE_LEN = 256` 是真机 127 条 reserved（读数见 §3.2.4 深拷段的 `res=127 zeroed=127`）翻倍后向上取整到 2 的幂；`MEMMAP_REGION_STORE_LEN = 128` 直接定义在 [MEMMAP_REGION_STORE_LEN](os/kernel/src/globals.rs)，交接扣减由 [FreeRangeSet](os/kernel/src/vm_handoff.rs) 承担，行为契约由“与参考区间减法逐页等价”的对拍测试锁住；`BOOT_MODULE_STORE_LEN = 12` 取 `NR_BOOT_MODULES`；`BOOT_MODULE_NAME_LEN = 16` 是名字池的伴生容量，与 `vm_handoff::copy_name` 的 16 字节 `proc_name` 字段同宽。`PLATFORM_SOURCE_STORE_LEN = 4` 是“一个 DTB/ACPI 源加一个回退”的真实上限再乘二；`PARAM_BUF_STORE_LEN = 1024` 对齐 C 的定长语义，复制前先清零；`SOURCE_RECORD_STORE_LEN` 取 wire 分区容量，与解码端同一口径。

### 4.6 arena 与分配器换手的落地

四个名字先立住：arena 是三条 v1 路径交接用的八页物理区，属于 wire；`BootAlloc` 是页表页游标（每个镜像各链接一份副本）；`VmBootAllocator` 是 VM 启动期的取页游标，属于 VM 交接；`LiveBootstrap` 是 VM 消费侧用来复核的“内核仍活着的引导区间”集合。VM 在 `os/servers/vm/src/boot.rs` 读交接页时校验 `LiveBootstrap ∩ VM-free = ∅`（两集合不相交）。

`BootAlloc` 这个类型有两种进入方式：boot-shim 侧的 `init` 与跨镜像接收侧的 `resume`；每个镜像各链接一份副本，游标不共享。

```rust
// 节选（一致性断言与游标续接），os/kernel/src/boot_alloc.rs:fn resume。
assert!(
    BumpRegion::resumed(base, next, end).is_consistent(),
    "BootAlloc::resume: inconsistent region base={base:#x} next={next:#x} end={end:#x}"
);
self.next.store(next, Ordering::Release);
```

- `init(base, end)` 把游标置回 `base`：跨镜像路径由 boot-shim 在进入内核之前设定区间；两个直核面经共用的 `run_self_boot` 只初始化 bump 区间，注册发生在随后调用的 `boot_validate_and_prepare`。`minix-kernel` 自身不调用 `init`：Step 0 看到 `boot_alloc_region()` 为 `None` 时直接停机。
- `resume(base, next, end)` 从“已被消耗到的位置”继续：跨镜像路径必须用这一种，因为接收侧链接的是这份分配器的另一份副本。跨镜像接收侧的 `arch_boot_resume_v1` 在解码信封后、进入本架构分发函数 [resume_after_v1_decode](os/kernel/src/lib.rs)（按架构分派的恢复入口）之前调用它；续上游标后进入 `resume_additive`（§4.1）。

接收侧读的是信封里的 `bump_next`（`scalars` 指 `decode_envelope` 返回的标量组），不是从 `bump_base` 重发：

| 信封字段 | 偏移 | 写入时机 | 接收侧用途 |
|---|---|---|---|
| `root_page` | 48 | 建根之后、跳转之前原地补写 | 记录活动根；不重建 |
| `bump_base` | 56 | 同上 | `BootAlloc` 区间起点 |
| `bump_next` | 64 | 同上 | `resume` 的续接游标 |
| `bump_end` | 72 | 同上 | `BootAlloc` 区间终点 |

偏移常量由 [BUMP_NEXT](os/libs/minix-boot/src/handoff_v1.rs) 所在的 `envelope_offsets` 模块用 `offset_of!` 派生；接收侧调用 `resume_boot_pt_alloc`，实参为 `(scalars.bump_base, scalars.bump_next, scalars.bump_end)`（该函数是 §3.4 的 `BootAlloc::resume` 全局实例包装，参数同 `resume`），`bump_next` 的合法性（`base < end`、`base ≤ next ≤ end`）由 `decode_envelope` 在构造任何引用之前检查；信封的运行期字段由 `patch_runtime_fields_in` 在 `enter_kernel_image_v1` 内补写；Step 0 的 fail-closed 理由见 §3.4.2。

扣除表的读法：`build_vm_handoff` 把“内核保留”与“引导已用”两类区间收进同一份记录，其中 bump 区是**整段**（UEFI 路径这条是空操作，因为 bump 区不在 conventional；自引导与 U-Boot 路径才实际扣）；`VmBootAllocator` 的已用后缀是同段内的另一笔。两份记录随交接页交给 VM，VM 在消费侧校验 `LiveBootstrap ∩ VM-free = ∅`——内核记账对不对不由 kernel 单方面声明，而是在 VM 侧再复核一次。

**U-Boot shim 的 bump 池与内核镜像的 `BootAlloc` 实例共享取值核心与边界算法**。U-Boot shim 的固定池从 `MODULE_REGION_BASE` 起按“根页 → 1024 页页表子区间 → 模块页 → arena”的顺序发放；内核镜像的 `BootAlloc` 只续用其中的页表子区间。两个实例**不共享游标**：若让 shim 的游标跨过子区间末尾（模块与 arena 在子区间之外），`BootAlloc::resume` 会直接看到 `next > end`，在 U-Boot 门的早期路标就 panic。共享的是纯值核心 `minix_boot::BumpRegion`：`alloc_pages` 的边界检查、`used_bytes` 与一致性谓词都只有这一份。编译期断言固定常量（池基址与大小按 4 KiB 对齐、`KERNEL_MAX_LMA_END <= MODULE_REGION_BASE`、根页加页表子区间加 `ARENA_CAP` 不超过池大小、`BUMP_END <= boot_dm_admissible_end()`）；运行期断言实例区间。

**arena 生命周期合同**。`arch_boot_resume_v1` 的解码是 arena 的最后一次读取：六个载荷全部复制进内核 `.bss` store，`KernelInfo` 的切片指向这些 store，`arena_pa` 不保留。VM 自由页清单在 `kmain → build_vm_handoff` 才发布，严格晚于解码，于是 `LastRead(arena) ≺ Publish(VMFreePages)`（≺ 读作“先于”）——arena 页可以按生命周期回收，不做永久扣除。这条合同只对 arena 会落进 conventional 的路径有意义（U-Boot shim 与合成测试）；两条 UEFI 路径的 arena 是 `LOADER_DATA` 转 `ReservedMapped`，从不在 free list 里。宿主测试 `decoded_map_survives_arena_poison_and_reissues_the_arena_frames` 用真实序列化 arena 解码后整块 poison，再跑与 VM 相同的 `classify_regions`：自由清单与解码值一致，落在 conventional 区间里的 arena 页被重新发给 VM，内核镜像仍被扣除。若未来有人在跳转后读 arena，必须同时移动解码边界或把 arena 加进扣除表，否则 VM 可能发到一份活的 wire 镜像。

`pt_alloc` 的注册槽是“写一次”的：`register` 用比较交换抢唯一写权，失败即 `panic!("pt_alloc::register called twice")`，在两种构建档都生效。因此第二次注册不会改写函数指针，也不会让 boot 继续；`boot_validate_and_prepare` 用 `is_registered()` 守卫，正是为了在“已注册”的路径上跳过这次调用。

换手的最后一个可观察点是跳转处的执行位置：riscv64 的 `jump_to_kmain` 带执行位置探针，同一段 asm 按执行位置分道。`medany` 是 RISC-V 的 PC 相对代码模型，`la` 用它解析符号地址，`auipc` 读当前 PC；直核面仍在低地址恒等窗口里执行，`la` 解析出装载地址，要加上镜像的链接↔装载偏移；接收侧已被 shim 跳到高半链接地址，`la` 解析的已是真值，偏移不得再加。

### 4.7 与 Minix3 C 的函数落点对照

C 侧的接收点是 `kmain`（`kinfo_t *local_cbi`）：`minix3/minix/kernel/main.c:kmain` 先把暂存 `kinfo` 复制到全局 `.usermapped` 副本，再调 `cstart`；`cstart` 内部的初始化归 [03 篇](03-kmain-cstart.md)，不在本篇对照范围。`pre_init.get_parameters` 属 01 侧取参；`pre_init` 的 `pg_clear`/`pg_identity`/`pg_mapkernel`/`pg_load`/`vm_enable_paging` 属 02 侧建表与开分页；`head.S` 的 `load_stack_start → pre_init` 属 01，`k_initial_stktop → kmain` 属 02。

语义对照分两组。接收侧 I1–I4：I1 复制先于使用，C 在 `kmain` 开头 `memcpy`，Rust 在接收入口落 `.bss`；I2 形状一致，C 用 `sizeof(kinfo.boot_procs) == sizeof(image)` 后整段覆盖；I3 下游顺序，C 的 `cstart` 在复制之后、下游初始化之前；I4 缺省有来源，C 的 `board` 键由 `pre_init` 写入。设计侧 I1–I4（D-I1–D-I4）：D-I1 值可跨镜像（wire 形状）没有 C 对应，单列；D-I2 来源对应 C 的 `get_parameters` 填 memmap；D-I3 所有权对应 `kmain` 把 `local_cbi` 复制进全局；D-I4 校验顺序对应 C 在覆盖 `boot_procs` 与 `cstart` 之前的 `sizeof` 断言，与 I1 的复制先于使用分工不同。机制差异不是语义差异：C 的 `cstart` 不在本篇对照范围，`kmain` 才是 01 的 C 接收落点。

判定列图例：`改型` 是机制形态变化但语义对位；`保留（同一动作）` 是硬件动作不变；`保留（语义）` 是用途与语义不变；`职责转移` 是同一需求换到另一层承担；`无对应物` 是当前 64 位路径不需要原样实现。

| C 函数（第 2 章） | Rust 落点 | 归属 | 判定 | 差异一句话 |
|---|---|---|---|---|
| [head.S](minix3/minix/kernel/arch/i386/head.S) 的 `multiboot_init` | [main](os/boot-shim/src/main.rs) | 01 | 改型 | 引导器跳内核入口 → 固件跳 boot-shim 入口 |
| [pre_init](minix3/minix/kernel/arch/i386/pre_init.c)（`magic, ebx`） | `prepare_and_enter_kernel_image` 与 `opensbi_helpers::prepare_boot` | 01 | 改型 | 八条语句拆成固件入口与共享 builder |
| [get_parameters](minix3/minix/kernel/arch/i386/pre_init.c)（`ebx, cbi`） | `prepare_and_enter_kernel_image` 加 `pair_and_classify`（§4.2 的配对循环），直核面另有 `BootReport` 发送侧 | 01 | 改型 | 拷一份引导器结构体 → 调固件接口拿两份内存列表 |
| [mb_set_param](minix3/minix/kernel/arch/i386/pre_init.c) | [normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) 加 `param_buf` | 01 | 改型 | 统一分词、拒绝与整条丢弃规则；UEFI 与 DTB 两源共用 |
| [add_memmap](minix3/minix/kernel/arch/i386/pg_utils.c) | `pair_and_classify` 与 `build_memmaps`（仅 QEMU 测试路径）；内核侧 `FreeRangeSet` | 01/02 | 改型 | 构建侧改配对循环分类，内核侧按有序不相交区间集合记账 |
| [cut_memmap](minix3/minix/kernel/arch/i386/pg_utils.c) | [FreeRangeSet](os/kernel/src/vm_handoff.rs) 的切割 | 02 | 改型 | C 的结束地址与长度混用被区间类型分开 |
| [alloc_lowest](minix3/minix/kernel/arch/i386/pg_utils.c) | 无对应物；低地址拷入端已有 [install_at](os/arch/src/x86_64/ap_early_entry.rs) | 03 | 无对应物 | 唯一消费者是 32 位 AP 启动跳板（SMP 主题） |
| [overlaps](minix3/minix/kernel/arch/i386/pre_init.c) | 防线 A/B/C/D | 01/02 | 改型 | C 的两类检查落到 C/D；A/B 是 ELF 装载新增的两道防线 |
| [pg_clear](minix3/minix/kernel/arch/i386/pg_utils.c) | [new_from_page](os/arch/src/x86_64/paging.rs) 的清零 | 02 | 改型 | 根页由调用者提供 |
| [pg_identity](minix3/minix/kernel/arch/i386/pg_utils.c) | [build_bootstrap_root_and_enable](os/kernel/src/lib.rs) 的 Step 1 | 02 | 改型 | 范围由调用方窗口表决定；Step 1 固定 2 MiB piece |
| [pg_mapkernel](minix3/minix/kernel/arch/i386/pg_utils.c) | 同函数 Step 2 | 02 | 改型 | 返回值不再被使用 |
| [pg_load](minix3/minix/kernel/arch/i386/pg_utils.c) | [enable](os/arch/src/x86_64/paging.rs) 的 `mov cr3` | 02 | 保留（同一动作） | 硬件动作不变 |
| [vm_enable_paging](minix3/minix/kernel/arch/i386/pg_utils.c) | 同函数 `enable` 的 `EFER.NXE` 加 `CR0` 与 `CR4` 段 | 02 | 改型 | 多了 NXE，少了 `PSE` |
| `pg_alloc_page` | 运行期归 VM `phys_mem`；引导期 VM 镜像帧由 `VmBootAllocator` 发放，页表页另见 `alloc_pt_page` | 02 | 职责转移 | 从记录尾部取页 → 引导期与运行期两套分配器 |
| `alloc_pagetable` | [alloc_pt_page](os/arch/src/arch/pt_alloc.rs) 加三架构实现 | 01/02 | 改型 | 6 页静态池 → 注册式分配器 |
| `pg_map` | [map](os/arch/src/x86_64/paging.rs) | 02 | 保留（语义） | 4 KB 细粒度映射的用途不变 |
| [kmain](minix3/minix/kernel/main.c)（`kinfo_t *local_cbi`） | `arch_boot_finish` / `arch_boot_resume_v1` 之后进入的 Rust `kmain` | 01 接收点 / 03 内部 | 改型 | 全局 `kinfo` 指针 → `.bss` 里的 `KernelInfo` 快照 |

`alloc_lowest` 一行标“无对应物”，意思是**当前 64 位路径不使用 `alloc_lowest` 的低地址分配方式**：它服务的对象（把 16 位启动代码放到 1 MiB 以下）属于 AP（应用处理器）启动，而 64 位侧 AP 启动由非当选核本地 `wfi` 等待，不使用停车邮箱；低地址拷入端仍提供 `install_at`，启动记录在 [smp_init](os/kernel/src/smp.rs) 与内核镜像的 `park` 段里，不经过“从记录最低处分配”这条路径。若 SMP 篇的低地址分配需求最终出现，它应以新机制重新实现，而不是把 C 的 `alloc_lowest` 原样搬过来。

### 4.8 交接后的 Direct Map（概念入口）

**Direct Map 是内核访问物理内存的一种映射方式**：内核为一定的物理地址范围建立固定的虚拟地址窗口，使内核能够通过该窗口访问对应的物理页。

本篇的保证边界可以概括为：01 只保证 `root_page` 与 arena 在交接时可被接收侧使用；Direct Map 的建立、映射粒度与页表内容归 02。Direct Map 覆盖建立发生在启动信息存储之后、进入 `kmain` 之前，但两组路径的链不同：直核面是 `store_boot_report` → `arch_boot_impl`（内含 `build_bootstrap_root_and_enable` 与 `establish_boot_dm`）→ `jump_to_kmain`；v1 接收面在 `resume_additive` 内是 `boot_validate_and_prepare` → `plan_dm_policy`（DM 布局/策略计算）→ `set_current_root_phys` → `store_kernel_info` → `establish_boot_dm` → `jump_to_kmain`，**不调用** `arch_boot_impl`——活动根只做加法，重建会清零活动根。[establish_boot_dm](os/kernel/src/dm_coverage.rs) 在已经活动的 bootstrap 页表根上追加映射，不重新创建或替换根页表。

**能够通过 Direct Map 访问，不代表该物理页可以分配给 VM。** VM 的可分配集合还要考虑固件内存分类、Direct Map 的覆盖范围，以及启动期间已经占用的物理页。未被 Direct Map 覆盖的候选内存不能进入 VM 自由表，否则 VM 分配出的页面可能无法被内核正常访问。完整布局与覆盖策略属于独立的内存管理主题。

### 4.9 边界与归属

为什么需要这张清单：01 的载荷形状在发送侧冻结，02/03 的机制若提前进入，会打乱 §4.7 的衔接与接收侧的成对门；因此本节先给归章判据：改动 01 的载荷形状、来源覆盖或接收侧成对门归 01；纯映射与页表归 02；`cstart`/`kmain` 之后的内部初始化归 03。归章按上述判据落到四组：

- **失败形态归 §3.8**：设计侧 I1–I4（I1 只传指针、I2 来源/权威错配、I3 重复提交/借用逃逸、I4 先消费再校验）。第 4 章不重复这些反例；需要复述时回指 §3.8。
- **02 的机制**：页表建立、映射、虚拟地址布置、VM 交接之后的物理内存管理。LMA 段拷贝（§4.2 动作 4）属 01 的发送准备，不是布置。本篇只交 `root_page`、arena 与 `KernelInfo`，不写这些机制的实现。
- **03 的启动步骤**：`cstart` 内部的 `prot_init`/`init_clock`/`intr_init`/`arch_init` 顺序与 env 键处理。本篇止于 `kmain` 接收。
- **01 内部的三条边界**：wire 固定宽度（任何字段变化升版本号）、arena 一次性（解码是最后一次读）、`.bss` landing 一次性（`KERNEL_INFO` 槽只写一次）。

#### 本章小结

五条路径的发送侧收敛在同一组类型上——三条 v1 路径把 `BootReport` 写进 `BootHandoffV1`，两个直核面直接借用；六个 `.bss` 落地区承接所有跨边界载荷；两条接收路径分别经 `store_boot_report` 与 `store_kernel_info` 构造 `KernelInfo`，在 `kmain` 消费前汇合，Ch5 的测试证据与 Ch6 的诊断都按这条链组织。

## 5. 测试：四条不变量各自的证据

第 4 章把机制落到了三条生产链与两条直核辅助面上；这一章问的是：每条不变量凭什么算被验证，哪些结论仍然没有证据。测试能证明“给定一份引导数据，校验函数接受或拒绝、每族填充只成功一次、源码顺序把校验排在消费之前”；它不能证明“真实固件在所有机器上都能给出合法数据”。证据边界本身是本章的结论，不是测试清单的副产品。

### 5.1 四条不变量的证据矩阵

本节 I1–I4 指设计侧交接不变量，与 §1.2 接收侧同名编号语义不同。每条先给判据与它要排除的失败，再给支撑证据：

- **I1 值可跨镜像、指针/句柄不可**，判据是 wire 只写固定宽度标量与字节分区；要排除的失败是把 `&'static` 指针写进 wire。证据是编译期布局守卫（表后一段）与两个无指针扫描测试。
- **I2 来源可追溯**，判据是每个投影字节都有 `SourceRecord` 且覆盖审计通过；要排除的失败是覆盖审计报出无来源的空跨度。证据是两个校验测试。
- **I3 所有权明确**，判据是每族 `fill_*` 只接受一次调用、`report()` 只暴露已提交前缀；要排除的失败是第二次填充与切片活过 backing。证据是前缀测试与五个单次填充测试。
- **I4 校验先于消费**，判据是解码后先 `validate_requiring_sources` 再 store 与建表；要排除的失败是非法布局进入建表。证据是拒绝用例与源码顺序 pin。

四条各有自己的证据，不能互相借用；每行的“不证明什么”列与正向证据同等重要。“证据”在本章指单件测试、单一 pin 或单道门，与 §5.2 按执行位置分的三层证据不是同一个划分。

| 不变量（机制） | 测试函数 | 断言 | 行为 | 文件 | 不证明什么 |
|---|---|---|---|---|---|
| I1 值可跨镜像 | `envelope_contains_no_sender_pointers` | !ptrs.contains(&word) | 序列化信封的每个 8 字节字都不等于发送侧地址 | [handoff_v1_write.rs](os/libs/minix-boot/src/handoff_v1_write.rs) | 只覆盖已知发送侧地址，不证明任意畸形 wire |
| I1 值可跨镜像 | `envelope_contains_no_static_slice_pointers` | assert_ne! | 信封中不出现静态切片的地址 | [handoff_v1_write.rs](os/libs/minix-boot/src/handoff_v1_write.rs) | 只覆盖静态切片地址，不证明运行期构造的指针 |
| I2 来源可追溯 | `test_validate_rejects_span_without_source_record` | source records do not cover | 去掉覆盖记录后校验拒绝 | [kernel_info.rs](os/libs/minix-boot/src/kernel_info.rs) | 只覆盖缺失记录，不证明分类器真实运行 |
| I2 来源可追溯 | `authority_binding_requires_a_record_from_the_declared_input` | authority_has_source_record | 错配 authority 返回 false | [kernel_info.rs](os/libs/minix-boot/src/kernel_info.rs) | 只测 helper，不测端到端混合覆盖 |
| I3 所有权明确 | `report_exposes_only_the_committed_prefixes` | report.memmap.len() | report 的 memmap/reserved/modules/platform 四个长度与 param 字节都只含已提交前缀 | [boot_storage.rs](os/libs/minix-boot/src/boot_storage.rs) | 不证明所有调用点只 fill 一次 |
| I3 所有权明确 | `fill_source_records_exposes_the_committed_prefix` | source_records.len() | source records 族同样只暴露已提交前缀 | [boot_storage.rs](os/libs/minix-boot/src/boot_storage.rs) | 只证明该族前缀，不证明所有调用点只 fill 一次 |
| I3 所有权明确 | `fill_modules_twice_is_refused` | should_panic | 第二次 fill_modules 被拒绝 | [boot_storage.rs](os/libs/minix-boot/src/boot_storage.rs) | 只证明该族第二次填充被拒绝 |
| I3 所有权明确 | `fill_platform_twice_is_refused` | should_panic | 第二次 fill_platform 被拒绝 | [boot_storage.rs](os/libs/minix-boot/src/boot_storage.rs) | 只证明该族第二次填充被拒绝 |
| I3 所有权明确 | `fill_param_twice_is_refused` | should_panic | 第二次 fill_param 被拒绝 | [boot_storage.rs](os/libs/minix-boot/src/boot_storage.rs) | 只证明该族第二次填充被拒绝 |
| I3 所有权明确 | `fill_map_tables_twice_is_refused` | should_panic | 第二次 fill_map_tables 被拒绝 | [boot_storage.rs](os/libs/minix-boot/src/boot_storage.rs) | 只证明该族第二次填充被拒绝 |
| I3 所有权明确 | `fill_source_records_twice_is_refused` | should_panic | 第二次 fill_source_records 被拒绝 | [boot_storage.rs](os/libs/minix-boot/src/boot_storage.rs) | 只证明该族第二次填充被拒绝 |
| I3 UEFI 发送侧例外 | `source_records_cover_the_classified_map_per_descriptor` | per-descriptor records must explain both projections | 分类器直写 wire 的 per-descriptor 记录可解码 | [ebs_pair.rs](os/boot-shim/src/ebs_pair.rs) | 只有宿主单测，不证明真机分类器运行 |
| I4 校验先于消费 | `kernel_entries_store_before_any_page_allocation` | deep copy must precede | 源码顺序 validate < store < alloc | [store_before_alloc_pin.rs](os/kernel/tests/store_before_alloc_pin.rs) | 源码顺序，不是运行期所有分支 |
| I4 校验先于消费 | `test_validate_requiring_sources_rejects_an_empty_partition` | carries no memory-map source records | 空来源校验拒绝 | [kernel_info.rs](os/libs/minix-boot/src/kernel_info.rs) | 只覆盖空来源 |
| I4 校验先于消费 | `test_boot_postconditions_reject_low_virtual_base` | not above u32::MAX | 低虚拟基址校验拒绝 | [kernel_info.rs](os/libs/minix-boot/src/kernel_info.rs) | 只覆盖低虚拟基址 |

**I1 的另一层证据：** 编译期布局断言不是测试函数。[WireBootModule](os/libs/minix-boot/src/handoff_v1.rs) 等 wire 类型在每个目标构建时断言宽度、对齐与偏移。它证明尺寸与偏移，不证明字段语义。

### 5.2 三层证据的分工：宿主测试、编译期断言与真机门

证据分三层，不是“宿主 / 真机”两层：宿主测试、编译期跨目标断言、真机门。三层按执行位置划分，合起来才覆盖一条不变量的全部证据；单看任何一层都会漏结论。

| 证据类 | 能证明什么 | 不能证明什么 |
|---|---|---|
| 宿主测试 | 给定输入下的接受与拒绝、每族单次填充、已提交前缀、源码顺序 pin | 真实分页切换、真实固件交接、三架构启动、UEFI 分类器的真实运行 |
| 编译期跨目标断言 | wire 类型宽度、对齐与偏移在每个目标一致 | 运行时取值合法、字段语义正确 |
| 真机门 | QEMU 固件下各链走到该门的通过判据 | 真实硬件、覆盖范围外路径、wire 内容本身 |

宿主测试对 I1 只能证明已知发送侧地址与静态切片地址不出现，不证明任意畸形 wire（同 §5.1 该行“不证明什么”列）；对 I3 只能证明各族的提交语义，不证明生产调用点真的只填一次。

宿主对不可执行路径只能做 source-order pin（[protection_store_refresh_load_entry_base_order](os/kernel/tests/init_protection_order_pin.rs) 固定保护结构的写入次序，[kernel_entries_store_before_any_page_allocation](os/kernel/tests/store_before_alloc_pin.rs) 固定 boot 存储次序），不能替代真机执行；真机门只证明链走到该门的通过判据，不能反推宿主结构约束。

### 5.3 机制 → 需要证明什么

§5.1 列的是已有证据；本节只列矩阵尚未覆盖、值得补的证明问题，不重复已有测试。方法是从机制段落反推“断言对象 + 失败条件”。

**示范：非物理域守卫在保留区路径上的直接用例（I2）。** authority 过滤已由 [uefi_projection_cannot_be_covered_by_a_dtb_memory_record](os/libs/minix-boot/src/memmap_source.rs) 与 [reserved_projection_is_also_authority_filtered](os/libs/minix-boot/src/memmap_source.rs) 直接覆盖自由区与保留区，非物理域拒绝已由 [the_source_audit_ignores_non_physical_records](os/libs/minix-boot/src/memmap_source.rs) 覆盖自由区的 `records_cover`；保留区走 `records_cover_mixed`（按种类按页外扩），现有用例没有把一条保留记录改成非物理域再断言 `ReservedSpanWithoutSource`。新测试的断言对象是“kind 为保留、范围（含未对齐）与 authority 都匹配、只有地址域不是 `Physical`”的记录：外扩后本来覆盖保留区，审计仍须拒绝；改回 `Physical` 后通过。失败条件是把非物理域记录算进保留区覆盖。

其余三条各给断言对象与失败条件：

- **I1 跨镜像指针扫描**：现有 [envelope_contains_no_sender_pointers](os/libs/minix-boot/src/handoff_v1_write.rs) 与 [envelope_contains_no_static_slice_pointers](os/libs/minix-boot/src/handoff_v1_write.rs) 都以 DTB 报告为样本；未覆盖的是 UEFI 分类器直写后的同一 arena。新断言对象是 `pair` 产物序列化后的信封与记录区每个 8 字节字；失败条件是分类器直写路径把发送侧地址或静态切片地址写进 arena。
- **I3 单次填充**：五个 `fill_*_twice_is_refused` 只断言第二次调用 panic；未覆盖的是拒绝发生在写入之前。新断言对象是先提交非空第一次填充、再用 `catch_unwind` 包住第二次填充（闭包故意写哨兵）后的 `report()`：五个切片与 param 字节仍只含第一次前缀；失败条件是第二次调用在 panic 前改写了槽位或提交计数。
- **I4 接收侧解码到校验**：新断言对象是“`decode_sources` 产出的记录集交给 `validate_requiring_sources` 时被拒绝”这一端到端用例（现有拒绝用例都直接构造 `KernelInfo`）；失败条件是解码出的缺覆盖记录集通过校验。

### 5.4 真机门链

真机门按三类覆盖组织；它们指向同一组交接语义，覆盖深度不同，实现与固件路径各异。三类门覆盖不同环节，缺哪一类都由不得另一类代答：

| 门类 | 成员与判据 | 回答什么 |
|---|---|---|
| ① 测试内核矩阵 | [run_all.sh](os/qemu-tests/run_all.sh) 跑 x86/aarch64/riscv 的 hello-boot、test-memmap、test-paging-enable、test-kernel-map | 内存布局、分页切换与高半映射是否成立 |
| ② shim 加载与 bootmarks | x86 [test-shim-bootmarks-x86.sh](os/qemu-tests/test-shim-bootmarks-x86.sh) 判 bootmarks 全序；aarch64 [test-shim-bootmarks-aarch64.sh](os/qemu-tests/test-shim-bootmarks-aarch64.sh) 只判 shim 加载段 | shim 是否加载成功、x86 上 shim 到独立镜像的顺序是否完整 |
| ③ riscv64 U-Boot | [test-riscv64-uboot-shim.sh](os/qemu-tests/test-riscv64-uboot-shim.sh) 判六个标记全到（uboot leg enter、table built、kernel + 12 modules、entering image、接收端启动、entering scheduler）；[test-riscv64-uboot.sh](os/qemu-tests/test-riscv64-uboot.sh) 单列 U-Boot 直载 hello 链 | U-Boot 到 kernel 全链是否打通；固件交接是否透明 |

门链依赖是归因关系，不是执行顺序：① 是 ②③ 的归因基线（① 通过之前，②③ 的失败不能归因于 shim；各门脚本仍独立运行）；② 补 x86 的全序与 aarch64 的加载段；③ 独立验证 riscv 链路。缺 ① 时，②③ 的失败无法区分是 shim 还是内核布局；缺 ② 时，x86 的 shim→独立镜像顺序与 aarch64 的 shim 加载段只剩 ① 的启动结论，无法定位卡在加载还是跳转；缺 ③ 时，riscv 的 U-Boot 路径只剩宿主与测试内核证据。

三类门各自断言自己的判据；它们共同止步于 QEMU/测试内核，不证明真实硬件、不证明覆盖范围外路径，也不检查 wire 内容；这些边界回到 §5.2 的三层证据分工。

### 5.5 测试缺口与关闭记录

缺口登记四态，状态迁移必须有证据：

| 状态 | 含义 | 关闭证据 | 本文实例 |
|---|---|---|---|
| 未测 | 可在宿主或测试内核补断言 | 新增断言通过 | x86 hello-boot 不检查 memmap 覆盖 → 由 test-memmap 门关闭 |
| 已证明不可测 | 受架构或固件限制宿主无法执行 | 只能是真机门；通过后转“已关闭” | 切页表入口不能在宿主执行 → `test-paging-enable` 门关闭 |
| 仅静态可证 | 运行时测试与真机门都无法稳定触达 | fail-closed 分支加代码审阅，或跨目标编译期布局断言 | `run_self_boot` 的 halt 侧与两处 bump 池重叠臂靠代码审阅（设计 Ch4）；I1 的 wire 布局靠跨目标编译断言 |
| 已关闭 | 关闭证据已通过 | — | 上两例关闭后的状态 |

“未测”是待办，“已证明不可测”是结论：后者不再要求补宿主测试，只要求真机门覆盖。切页表入口一例中，宿主 [kernel_entries_store_before_any_page_allocation](os/kernel/tests/store_before_alloc_pin.rs) 只是辅助的写入次序证据，不能单独关闭该缺口。“仅静态可证”是另一类结论：不要求编造不可稳定合成的负例，关闭证据是 fail-closed 分支与代码审阅，或编译期布局断言，且不冒充真机门；设计 Ch4 已登记 `run_self_boot` 的 halt 侧与两处 bump 池重叠臂只靠代码审阅兜底，I1 的 wire 布局断言见 §5.2。

关闭一个缺口时在 §5.1 对应行补一条同层证据：把该门的判据写进“行为”列、门脚本写进“文件”列，并注明它只覆盖该行声明的范围。§5.1 现列的十五行全部是宿主或 pin 证据，没有一行由真机门关闭；上表两例是本章记录到的缺口迁移，不是矩阵里已有的行。因此 §5.1 的“不证明什么”列本身不是“已关闭”的标记，而是待登记条目的线索：每个未关闭项都要先归入“未测”“已证明不可测”或“仅静态可证”之一并登记关闭证据，不能默认按“未测”处理，也不能一句“没有未关闭缺口”带过。

### 5.6 反例与边界

三类无效测试反例，各给一个可观察的错误结论：

1. **恒真测试**：只断言 `size_of::<u64>() == 8` 或 `assert!(true)`，与 wire 类型无关；绿灯被读成“wire 布局已验证”。正确做法是把断言挂在 [WireBootModule](os/libs/minix-boot/src/handoff_v1.rs) 的真实类型上，并用 [envelope_contains_no_sender_pointers](os/libs/minix-boot/src/handoff_v1_write.rs) 扫描内容。
2. **只调用不断言**：构造一个合法 `KernelInfo`，调用 `validate_requiring_sources()` 后不检查任何拒绝分支；函数被改成空实现也绿；被读成“校验存在”。正确做法是像 [test_validate_requiring_sources_rejects_an_empty_partition](os/libs/minix-boot/src/kernel_info.rs) 那样给失败条件。
3. **错把宿主当真机**：用宿主 `cargo test` 全绿证明真实固件启动；宿主没有 UEFI/OpenSBI，`paging.enable()` 不执行；被读成“真机启动已验证”。正确做法是把结论交给 §5.4 的真机门，宿主只保留结构约束与 source-order pin。
正例对照：[pairing_audit_detects_an_injected_violation](os/boot-shim/tests/ebs_boundary_audit.rs) 注入一个可观察的违规，再断言审计捕获它；这类测试的绿灯才有信息量。

**小结。** I1 的证据是 wire 布局与无指针扫描，I2 是来源覆盖与 authority 绑定，I3 是每族单次填充与已提交前缀，I4 是拒绝用例与源码顺序。宿主测试、编译期断言、真机门各占一层，任何一层都不能替代另一层；证据边界是本章的独立结论，Ch6 的诊断按这条边界定位失败点。

## 6. 诊断

前面各章都是顺读的讲解；这一章反过来，启动异常时从你看到的现象出发定位阶段：完全没有输出、报来源缺失、报区间非法、或者进入高半后数据不对。每段有对应的检查点，先定位阶段再读细节。

### 6.1 EBS 分界、两种裸串口写法与里程碑清单

在 UEFI 路径上，两条通道按 `ExitBootServices` 分界（在 [pair_and_classify](os/boot-shim/src/ebs_pair.rs) 内完成）：EBS 之前是固件控制台（`uefi::println!`，经 ConOut——固件的控制台输出协议）；EBS 之后是裸串口（`raw_serial`/`raw_serial_line`）。U-Boot shim 与两个直核面没有 EBS 这一步，只有裸串口。因此里程碑输出分两段。下文的 `raw_serial` 与 `raw_serial_line` 是同一条裸串口通道内的两种写法，不是两条通道。

判读摘要（路径与更完整的逐行清单以下方的里程碑表为唯一清单）：

| 阶段 | 关键路标 | 能证明 | 不能证明 |
|---|---|---|---|
| EBS 前（UEFI 发送侧） | `boot-shim: prepare_and_enter enter`、`kernel loaded (entry staged)`、`12 boot modules loaded` | 固件控制台或 EBS 前准备已走到该行 | EBS 已成功、分类与来源覆盖成立 |
| EBS 后发送侧（UEFI） | `[raw] boot services exited (paired)`、`memmap source: …`、`[raw] arena=… conv=… res=…`、`[raw] entering kernel image v1` | 配对循环退出、分类与 arena 已就位、即将跳转 | 建根/开分页成功、接收端已开始执行 |
| U-Boot shim 发送侧（无 EBS） | `boot-shim: uboot leg enter`、`table built (MNXBOOT1`、`boot-shim: kernel + 12 modules loaded`、`[raw] entering kernel image v1` | U-Boot shim 已建表、装载并走到跳转前 | 建根/开分页成功、接收端已开始执行 |
| 发送侧建根与跳转前 | `kernel: v0`–`v4`、`kernel: step1+2 mappings ok` | Step 1/2 映射已过（跳转前） | 已进入独立镜像（可能是跳转前，也可能接收端无声） |
| 接收端启动与调度器 | `### minix-rs kernel-image: resuming high-half boot…`、第二组 `kernel: v0`、`entering scheduler` | 接收端已进入 Rust 面并走到接收侧或调度器路标 | 真实硬件或覆盖范围外路径成立 |

```rust
// 节选（只保留 asm 一行），os/boot-shim/src/lib.rs:fn raw_serial。
unsafe {
    core::arch::asm!("out dx, al", in("dx") 0x3f8u16, in("al") byte, options(nomem, nostack));
}
```
被省略的 SAFETY 注释给出这条写入的安全性依据：COM1 数据口是 QEMU/PC 平台的固定 I/O 资源，而引导准备阶段 boot-shim 是唯一写者（固件已经把控制权交出去、内核还没起来，没有并发写者），`out` 指令没有内存副作用。

`raw_serial` 与 `raw_serial_line` 的差别按架构：后者在写之前等发送侧腾空（x86_64 读 LSR bit5，有界轮询）并在 `\n` 前补 `\r`；前者在 x86_64 上不等、也不补——aarch64 上这两个函数共用同一个带节流的发射器（源码注释明写本架构上"等腾空"与"不等"没有区别），差别只剩 `\n` 前补不补 `\r`；riscv64 上 `raw_serial` 走 [minix_plat::riscv64::early_console::write_str](os/plat/src/riscv64/early_console.rs)（在 `\n` 前自动补 `\r`，等待与否由 SBI 控制台决定），`raw_serial_line` 走同一发射器并在 `\n` 前补 `\r`。`[raw]` 行与 panic 行在各路径上的实际写法因此按架构不同。前者用于"已经知道自己在写什么、只想尽快留下痕迹"的场合（例如 EBS 之后的第一行），后者用于 panic 路径。

里程碑清单（每条给源码位置与**适用路径**；这些字符串是排查时的定位依据。清单里没有独立的 step3 路标——开分页夹在 `step1+2` 与 `step4` 之间，源码未单独打点）。表中 **DM = Direct Map**（全篇同一含义，定义见 §4.8），"DM coverage" 指把 Direct Map 线性窗口在活动根上加法建立；"device window empty" 指这次没有需要并入的设备窗口：

| 输出 | 阶段 | 适用路径 | 位置 |
|---|---|---|---|
| `boot-shim: prepare_and_enter enter (handoff v1 arena)` | 进入 arena 交接准备 | UEFI 发送路径（x86_64/aarch64） | [prepare_and_enter_kernel_image](os/boot-shim/src/uefi_helpers.rs) |
| `boot-shim: kernel loaded (entry staged)` | 内核段已拷贝 | UEFI 发送路径 | [prepare_and_enter_kernel_image](os/boot-shim/src/uefi_helpers.rs) |
| `boot-shim: 12 boot modules loaded` | 12 个模块已就位 | UEFI 发送路径 | [prepare_and_enter_kernel_image](os/boot-shim/src/uefi_helpers.rs) |
| `boot-shim: param_buf bytes=… rejected=… dropped=…` | 参数源读数 | UEFI 发送路径 + riscv64 U-Boot shim（`prepare_boot` 内同一字符串） | [prepare_and_enter_kernel_image](os/boot-shim/src/uefi_helpers.rs) / [prepare_boot](os/boot-shim/src/opensbi_helpers.rs) |
| `boot-shim: [raw] boot services exited (paired)` | 配对循环已退出（裸串口） | UEFI 发送路径 | [prepare_and_enter_kernel_image](os/boot-shim/src/uefi_helpers.rs) |
| `boot-shim: memmap source: …` | 最终内存图来源行（最终快照与分类结果的一致性检查在 EBS 之后跑） | UEFI 发送路径 | [prepare_and_enter_kernel_image](os/boot-shim/src/uefi_helpers.rs) |
| `boot-shim: memory map left N range(s) out of both ordinary tables` | EBS 成功后 `Side` 侧桶去向的唯一说明行 | UEFI 发送路径 | [pair_and_classify](os/boot-shim/src/ebs_pair.rs) |
| `boot-shim: [raw] arena=… conv=… res=…` | arena 基址与分类条目数 | UEFI 发送路径 | [prepare_and_enter_kernel_image](os/boot-shim/src/uefi_helpers.rs) |
| `boot-shim: [raw] entering kernel image v1` | 跳转前最后一条 shim 路标（裸串口） | 三条交接 v1 发送路径（x86_64、aarch64、riscv64 U-Boot shim） | [prepare_and_enter_kernel_image](os/boot-shim/src/uefi_helpers.rs) / [uboot_main](os/boot-shim/src/uboot_main.rs) |
| `boot-shim: uboot leg enter` | U-Boot shim 进入 | riscv64 U-Boot shim 发送路径 | [uboot_main](os/boot-shim/src/uboot_main.rs) |
| `boot-shim: table built (MNXBOOT1` | U-Boot shim 表已建 | riscv64 U-Boot shim 发送路径 | [uboot_main](os/boot-shim/src/uboot_main.rs) |
| `boot-shim: kernel + 12 modules loaded` | U-Boot shim 内核与模块已装载 | riscv64 U-Boot shim 发送路径 | [uboot_main](os/boot-shim/src/uboot_main.rs) |
| `kernel: arch_boot entered` | 内核侧第一个路标 | **仅 x86_64 测试内核（直核入口）**；x86_64 的 UEFI 生产接收侧走 `arch_boot_resume_v1`，不打印 | [arch_boot](os/kernel/src/lib.rs) |
| `kernel: v0 enter` / `kernel: v1 …` / `kernel: v2 …` / `kernel: v3 …` / `kernel: v4 capability facts ok` | `boot_validate_and_prepare` **内部**的五个子步路标，依次打出（`kernel: v1`–`v3` 是中间阶段，独立定位价值低于首末两点；表中不逐行列出其文案）。交接 v1 路径上，这组打印**两次**——发送侧 `prepare_kernel_image_v1` 跳转前一次、接收侧 arena 解码后（`resume_additive` 内）再一次，出现第二组才是接收端已开始跑；第二组之前必有 `### minix-rs kernel-image: resuming high-half boot…`，日志不完整时用该行作发送/接收分界。直核面在进入 `arch_boot` 之后也走到这里 | 两个直核面 + 三条交接 v1 发送路径 + 交接 v1 接收路径 | [boot_validate_and_prepare](os/kernel/src/lib.rs) |
| `### minix-rs kernel-image: resuming high-half boot (handoff v1 arena)`（x86_64 带 `, x86_64`；aarch64 无后缀；riscv64 带 `, riscv64`） | 接收端已进入 Rust 面 | 交接 v1 接收路径 | [rust_image_main](os/kernel-image/src/main.rs) |
| `kernel-image: step4 DM coverage (additive on active root)` / `kernel-image: DM ok, jumping to kmain (high half)` | 接收端 additive 阶段路标 | 仅 aarch64 交接 v1 接收路径；x86_64/riscv64 的 `resume_after_v1_decode` 给 `resume_additive` 传空串，不打印这两行 | [arch_boot_resume_high_half](os/kernel/src/lib.rs) |
| `kernel: step0 validate ok` | `boot_validate_and_prepare` 的**完成**标记（内部子步是 `kernel: v0`–`v4` 那一行） | **仅直核面**；交接 v1 发送路径只打子步、不打完成标记，交接 v1 接收路径也不打 | [arch_boot_impl](os/kernel/src/lib.rs) |
| `kernel: step1+2 mappings ok` | Step 1/2 已过（建根后半、**跳转前**） | 两个直核面 + 三条交接 v1 发送路径（[build_bootstrap_root_and_enable](os/kernel/src/lib.rs) 内） | [boot_stage](os/kernel/src/lib.rs) |
| `kernel: step4 DM coverage ok` | 直核建表完成 | **仅直核面**（`arch_boot_impl`）；aarch64 交接 v1 接收路径另打 `kernel-image: step4 …` 那一行（x86_64/riscv64 接收路径传空串，不打印） | [boot_stage](os/kernel/src/lib.rs) |
| `kernel: step2c device window empty (skip)` | 设备窗口为空时的跳过标记 | 仅 aarch64（直核与交接 v1 发送侧）；x86/riscv 的 `device_window_regions()` 非空，不打印 | [boot_stage](os/kernel/src/lib.rs) |
| `kernel: step4 DM coverage (preflight + install)` | **直核路径**（`arch_boot_impl`）DM 覆盖的两段（preflight 与 install） | 仅直核面；aarch64 接收侧打印 `kernel-image: step4 DM coverage (additive on active root)`，x86_64/riscv64 接收侧不打印 | [boot_stage](os/kernel/src/lib.rs) |
| `entering scheduler` | kmain 进入调度器（启动链终点） | 走到 kmain 的路径（x86_64/aarch64 UEFI、riscv64 U-Boot shim、两个直核面） | [switch_to_user](os/kernel/src/lib.rs) |
| `  param_buf bytes=… first=…`（两个前导空格，无 `boot-shim:` 前缀） | 直核面参数源读数；`first` 是第一条记录 | 两个直核面 | [normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) |

**阶段标签对照**：`kernel: v0`–`v4` 是 `boot_validate_and_prepare` 内部的子步路标；`step0 validate ok` 是同一个阶段在直核面上的**完成**标记，不是另一个阶段。三条交接 v1 发送路径只打子步、不打 `step0`；交接 v1 接收路径经 `resume_additive` 调同一个 helper，也只打子步。因此日志里看到 `kernel: v4` 不等于看到 `step0`，没看到 `step0` 也不等于没走校验——先确认这条路径是否属于"仅直核面"那一列。同理，`step1+2 mappings ok` 由 `build_bootstrap_root_and_enable` 在**跳转前**打印；如果它之后没有 `###` 或第二组 `kernel: v0`，说明接收端没有可读输出，但无法区分尚未跳转与跳转后无声；不能据此判断已经在独立镜像里。

（`build_memmaps` 的诊断打印是 `boot-shim: memmaps conv=… reserved=… unmapped=…`；空表时打印完整串 `boot-shim: memmaps conv=0 reserved=0 unmapped=0 (empty map)`。这些是测试内核调用 `build_memmaps` 时的诊断读数（`build_memmap()` 是只取 conventional 表的单表包装），不进主路径里程碑。）

复算命令（按文件覆盖表内多数来源；`ebs_pair.rs`、`opensbi_helpers.rs`、`uboot_main.rs` 见各行位置列，需单独核对；串前缀扫描覆盖表内多数行，未命中的走别的宏或裸字符串）：`grep -n 'uefi::println!\|raw_serial' os/boot-shim/src/main.rs os/boot-shim/src/uefi_helpers.rs`；`grep -n 'boot_stage!\|### minix-rs kernel-image' os/kernel/src/lib.rs os/kernel-image/src/main.rs os/kernel-image/src/bootface*.rs`。

**删掉 `[raw] entering kernel image v1` 这一行会怎样**：两条 UEFI 发送路径在调用 `enter_kernel_image_v1` 之前打印 `[raw] arena=…` 与这一行；U-Boot shim 发送路径只打印这一行。建根与开分页发生在调用内部。删掉这一行后，串口停点按三档读：`[raw] arena=…` 表示还没进调用（仅两条 UEFI 路径有这一档）；`kernel: v4 capability facts ok` 表示已进调用但 Step 1/2 映射尚未完成（建根前半）；`kernel: step1+2 mappings ok` 表示 Step 1/2 已过（建根后半、**跳转前**）。

**`step1+2` 不是"已经在独立镜像里"的信号**：它由发送侧 shim 进程内的 `build_bootstrap_root_and_enable` 打印（不是 `[raw] entering` 那一行，后者由 [prepare_and_enter_kernel_image](os/boot-shim/src/uefi_helpers.rs)/[uboot_main](os/boot-shim/src/uboot_main.rs) 在调用 `enter_kernel_image_v1` 之前打印），三条交接 v1 发送路径共用；要判断接收端是否已起，只能看它之后有没有 `###` 或第二组 `kernel: v0`。若串口最后一行是 `step1+2`，可能是“建根完成、还没执行到跳转”，也可能是“已经跳转、接收端没出声”——这一行本身区分不了这两种状态，`step1+2` 之后到 `jump_kernel_image_v1` 之间仍有代码。`kernel:` 前缀同样不代表已经在独立镜像里。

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
- 最后尝试诊断钩子：诊断钩子静态量随 `minix-types` 编进**每个二进制各自的一份**——跨镜像交接意味着 boot-shim 与内核各有自己的 `.bss`（§3.2 的"两个 `.bss`"论证同样适用于静态量）。两侧分开看：
  - **shim 侧**（本节引文的 handler）：钩子检查必然落空，兜底信息是*无条件*行为，不携带"早于注册"的诊断含义。
  - **内核侧**：直核家族在 `arch_boot` 入口注册钩子（`register_panic_diagnostic`），交接 v1 接收侧在 `resume_additive` 的 `store_kernel_info` 之后调用同一函数；之后内核阶段的 panic 才会把同一条消息按内核格式再打一遍（带 CPU 号与回溯）。钩子未注册在直核路径才是“panic 早于注册”的真实信号；交接 v1 接收侧同样有注册点，不能把“未注册”直接当成该路径的早期 panic 判据。

**其余三条 panic 入口**：① U-Boot shim 发送侧 [panic](os/boot-shim/src/uboot_main.rs) 输出 `boot-shim(uboot) panic: <消息>`，固定 200 字节栈缓冲，经 `raw_serial`/`raw_serial_line` 输出后停机；发生在交接前、无 EBS，触发点由消息与位置自述（不变量随触发点）。② 接收侧 [panic](os/kernel-image/src/main.rs) 输出 `### minix-rs kernel image: PANIC — <消息> — halting`，经 early console 输出；发生在交接后接收端已开始执行。③ 校验入口 [validate_view](os/libs/minix-boot/src/kernel_info.rs) 在接收侧解码后、建表前 panic：来源缺失报 `declared RAM authority … has no source records` / `does not cover the projected map`（D-I2 来源可追溯），区间非法报 `is not ascending` / `has overlapping ranges` / `is not page-aligned`（D-I4 校验先于消费）。判据是消息是否带阶段前缀或字段/authority 名、是否给出期望与实际，以及它出现在交接前还是交接后。

**在 panic handler 里调用 `format!` 或固件服务会怎样**：第二次故障（分配失败、协议空指针）会在处理第一次故障的过程中发生——串口上得到的是"panic 处理自身的崩溃"或什么都没有，而原始 panic 的消息与位置被彻底覆盖。"panic 路径上不能分配、不能调固件服务、只能纯 CPU 操作加裸串口"这条约束就是从这里来的。

### 6.3 典型失败模式与诊断信号

（复现这些失败的通用命令见 6.4；两条链路的互指：本节给"哪个信号说明什么"，6.4 给三层捕获手段。）

本章现象统一映射到设计侧 D-I1–D-I4（与 §1.2 接收侧 I1–I4 编号独立）：来源缺失 → D-I2（[validate_view](os/libs/minix-boot/src/kernel_info.rs) 的 `declared RAM authority … has no source records` / `does not cover the projected map`，或覆盖审计拒绝）；区间非法 → D-I4（解码后、建表前的 `is not ascending` / `has overlapping ranges` / `is not page-aligned` 拒绝）；交接后数据错 → D-I3（`report()` 只暴露已提交前缀、`store_kernel_info` 落盘六块完整，`KernelInfo` 切片读回全零属此类）；若现场是 wire 值截断或字段错位，则回到 D-I1。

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
| 页表切换后取指故障 | `Paging::enable` 之后第一条指令 | QEMU `-d int` 日志里的异常记录；`CR2` 是页错误地址、`EPC` 是异常 PC | 核对恒等映射范围是否覆盖该地址（[02 篇](02-higher-half-kernel.md)的 4.3 节） |
| 固件不设 `WRITE_BACK`，内核跨度被分类成 `Side` | `ebs_map` 的属性分类；随后 `KernelInfo::validate_requiring_sources` 的 strict 门 | `declared RAM authority … has no source records` 或内核跨度不落在两张表的任一区间内，strict 门 fail-closed | 看分类计数 `conv/res` 与内核跨度是否在 `reserved_regions`；确认固件内存描述符的 WB 位（§4.2.1/§4.4） |
| `KernelInfo` 切片读回全零 | `vm_handoff::classify` 或后续消费者 | VM 侧"no free memory regions"类 panic | 核对 `store_kernel_info` 是否落了六块（§4.5） |

**把 `assert_bootstrap_outside_memmap` 降级为 `debug_assert` 会怎样**（release 构建下它就消失了）：它挡的是"活的页表页与 bump 池被当作空闲内存交给 VM"这一类问题，而这类问题的发作要经过"VM 取帧 → 覆盖页表页 → 切换 CR3 → 取指失败"四步。这条断言只在两条 UEFI 路径的 `prepare_and_enter_kernel_image` 里运行：配对循环成功之后、建根之前，检查 root/bump/arena 三段（此时消息仍可经裸串口输出，消息里同时给出 conventional 区间与自举区间两个坐标）。它**不在** `prepare_boot` 路径上，也不在两个直核面里：那三条路径的自举页保护是另一组机制——U-Boot shim 在装载前用 ELF 程序头算出的 LMA 跨度对链接上界与 bump 池做编译期/运行期断言，两个直核面用 `place_modules` 的源区间 × bump 池检查，内核侧再由 `vm_handoff::classify` 按 `for_each_live_bootstrap` 整段扣除。把 UEFI 这条断言降级，等于把一段可读的坐标信息换成一次无坐标的崩溃；其余三路径本来就没有这条消息，排查时不要按它去找。

### 6.4 可复制命令

按“看输出 → 看异常与页表活动 → 看寄存器与内核结构值”三层排列。前两层给出预期输出的关键行；第三层给出 GDB 断点与要查的字段/寄存器。

**运行环境前提**（三层命令共用）：宿主 Linux、在仓库根执行；QEMU 三架构可用；UEFI 路径的 pflash 固件为 OVMF/AAVMF（VARS 复制为可写副本）；riscv 直核走 OpenSBI `-bios default -kernel`，U-Boot 脚本用宿主 U-Boot。工件与构建入口见 §7.4（已构建的 `kernel.elf`、`disk.img`、测试内核与模块镜像）。退出码 0=PASS、1=FAIL、2=SKIP 只适用于第一层脚本；裸 QEMU 与 GDB 的预期与退出状态见各段注释。

```bash
# EXPECT: 各脚本输出含 TEST_RESULT/路标行；关键行清单见 §6.4 正文
# 第一层：串口捕获（最常用）。常用五条脚本（成员与判据按 §5.4 的三类门表核对；
# `run_all.sh` 的测试内核矩阵不在五条内，`test-kernel-image-riscv64-bootface.sh` 是直核辅助面的常用脚本）；
# aarch64 直核面不在五条内（由 test-smp-aps-aarch64.sh 间接驱动，判据是 SMP 交付）。
# 用现成脚本，它会把串口写入日志文件并 grep 标记。
$ bash os/qemu-tests/test-shim-bootmarks-x86.sh         # exit 0=PASS/1=FAIL/2=SKIP; x86_64 UEFI：shim→独立镜像交接门
$ bash os/qemu-tests/test-shim-bootmarks-aarch64.sh      # exit 0=PASS/1=FAIL/2=SKIP; aarch64 UEFI：两条固定标记（`kernel loaded (entry staged)`、`12 boot modules loaded`）+ 第三条变体之一（memmap source 行；DTB_CFGTABLE=1 形态则是 DTB preflight 拒绝行）
$ bash os/qemu-tests/test-riscv64-uboot.sh              # exit 0=PASS/1=FAIL/2=SKIP; riscv64 U-Boot 直载测试链：fatload + bootelf（装 hello-boot 测试内核）
$ bash os/qemu-tests/test-riscv64-uboot-shim.sh         # exit 0=PASS/1=FAIL/2=SKIP; riscv64 U-Boot shim：六路标门（表、装载、交接、调度器）
$ bash os/qemu-tests/test-kernel-image-riscv64-bootface.sh   # exit 0=PASS/1=FAIL/2=SKIP; riscv64 直核自引导（bootface 入口路径）
# 关键行：x86 UEFI 至少看 `kernel loaded (entry staged)`、`12 boot modules loaded`、`[raw] entering kernel image v1`、
#        `resuming high-half boot`、`entering scheduler`；aarch64 UEFI 看前两条固定标记 + 第三变体之一（见 §5.4）；
#        riscv64 三条链的判据各不相同，按 §5.4 对应行判定：`test-riscv64-uboot.sh` 看
#        `### TEST_RESULT: PASS hello-boot-riscv64 ###`，[test-riscv64-uboot-shim.sh](os/qemu-tests/test-riscv64-uboot-shim.sh) 看六路标，
#        [test-kernel-image-riscv64-bootface.sh](os/qemu-tests/test-kernel-image-riscv64-bootface.sh) 看表址行与失败行序。
# 若关键行缺失：aarch64 脚本会打印"出现在/未出现"两行；U-Boot 脚本在宿主兼容缺口时打印 SKIP 原因与 U-Boot 版本（不再回打尾部 20 行）；bootface 脚本回打尾部 20 行，按各自脚本的实际输出排查。

# 裸 QEMU（需要自己准备固件与磁盘时）。两条 UEFI 路径都按脚本的 pflash 对配置：
# 固件代码只读，VARS 先复制成可写副本；路径按发行版替换：
# 预期：cp 成功无输出、exit 0；QEMU 串口 stdio 打印里程碑（`prepare_and_enter enter…` 等）或 panic，
#       QEMU exit 0=正常结束，非 0=启动或参数失败（交互运行需手动停止）。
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
# 预期：qemu.log 出现上述异常/页表记录，QEMU exit 0=正常结束，非 0=启动或参数失败。

# 第三层：GDB 远程调试（-s 开 gdbstub，-S 暂停在第一条指令）
# 预期：`target remote :1234` 显示 `Remote debugging using :1234`，断点命中时停在对应符号；
#       QEMU 保持暂停（手动停止），gdb exit 0=正常退出、非 0=连接或符号加载失败。
$ qemu-system-riscv64 -machine virt -nographic -bios default -kernel image.elf -s -S
$ gdb-multiarch image.elf
(gdb) target remote :1234
(gdb) break kernel::rust_image_main   # `kernel` 是 kernel-image 这个 bin 的 crate 名（见 os/kernel-image/Cargo.toml）；裸短名匹配不到 mangled 符号
(gdb) break minix_kernel::arch_boot   # 三个 cfg 版本互斥，断点落在当前架构那一份
(gdb) break minix_kernel::arch_boot_resume_high_half   # 仅 aarch64 镜像有；riscv 直核会话改 break minix_kernel::arch_boot（riscv64 U-Boot 接收镜像、x86_64 与 aarch64 三条 v1 接收路径都调用 `resume_additive`，只是各自的委托壳不同：U-Boot 与 x86_64 直接进，aarch64 经 `arch_boot_resume_high_half`）
(gdb) continue
(gdb) info registers
```

预期：各脚本输出含判定标签或路标行（标签名按脚本不同，见下）；关键行清单见本节正文与 §5.4。

**常用五条脚本的前置件、判定标签与退出状态**（不等同于 §5.4 三类门表的全部成员：门①的 `run_all.sh` 矩阵另见 §7.4；退出码统一 0=PASS、1=FAIL、2=SKIP；SKIP 是前置件缺失或宿主兼容缺口，看原因，不当失败）：

| 脚本 | 前置件 | 判定标签 | 退出状态 |
|---|---|---|---|
| `test-shim-bootmarks-x86.sh` | `qemu-system-x86_64`、`mdir`（mtools）、OVMF pflash | `### TEST_RESULT: PASS test-shim-bootmarks-x86 ###` / `### TEST_RESULT: FAIL … ###` | 0=PASS、1=FAIL、2=SKIP |
| `test-shim-bootmarks-aarch64.sh` | `qemu-system-aarch64`、`mdir`（`D1_DUMPDTB=1` 还需 `mcopy`）、AAVMF pflash | `### TEST_RESULT: PASS test-shim-bootmarks-aarch64 ###` / `FAIL` | 0=PASS、1=FAIL、2=SKIP |
| `test-riscv64-uboot.sh` | `qemu-system-riscv64`、`mkimage`、`mkfs.vfat`、`mdir`、U-Boot | `RESULT: PASS (riscv64 U-Boot chain: …)` 或 `FAIL:`；串口判据 `### TEST_RESULT: PASS hello-boot-riscv64 ###` | 0=PASS、1=FAIL、2=SKIP |
| `test-riscv64-uboot-shim.sh` | `qemu-system-riscv64`、`mkimage`、`mkfs.vfat`、`mdir`/`mcopy`、smode `uboot.elf` | `RESULT: PASS (D-73 … 6/6 markers …)` 或 `FAIL: progress stalled…`；六标记：`boot-shim: uboot leg enter`、`boot-shim: table built (MNXBOOT1`、`boot-shim: kernel + 12 modules loaded`、`boot-shim: [raw] entering kernel image v1`、`### minix-rs kernel-image: resuming high-half boot (handoff v1 arena, riscv64)`、`entering scheduler` | 0=PASS、1=FAIL、2=SKIP |
| `test-kernel-image-riscv64-bootface.sh` | OpenSBI `-bios default -kernel`；`qemu-system-riscv64`、`dtc`、`fdtput`、kernel ELF；不依赖 U-Boot | `### TEST_RESULT: PASS test-kernel-image-riscv64-bootface ###` / `FAIL`（表址行与失败行序） | 0=PASS、1=FAIL、2=SKIP |

三层的分工：

- 第一层回答"哪一步没走到"：里程碑清单（6.1）把 boot-shim 的动作切成十几段，缺哪一段就知道卡在哪个区间。
- 第二层回答"卡的时候 CPU 在做什么"：`int` 给出异常类型与故障地址，`mmu` 给出 MMU/页表活动记录（`page` 是 user-mode 专用项，system 模式不产生页表遍历）。`-d mmu` 的日志量与 `-d int` 不在一个数量级，只用于定位单次页表遍历。
- 第三层回答"值是什么"：在 `arch_boot` 或接收侧委托链（分派见 [02 篇](02-higher-half-kernel.md)的 4.5 节）断下来，检查 `KernelInfo` 的字段与 `root_page` 是否合理（`kern_size`、`memmap` 切片长度、`kern_virt_base + kern_size` 或 `KernelInfo::kern_stack_top()` 是否等于镜像尾）。

**只用第三层（GDB）而不开 `-d int` 会怎样**。页表切换后的故障是"取指即失败"：GDB 断在切换之后的第一条指令上时，故障已经发生，而"故障地址是哪个、是取指还是读"这类信息只有 QEMU 的异常记录才给。缺了第二层，现场只剩"停在了某处"，没有 `epc`/`CR2` 可对照页表范围。

---

### 6.5 反例与边界

**误读路标的反例**：只看路标不看分界，把 `kernel: step1+2 mappings ok` 或 `kernel:` 前缀当成已进入独立镜像；把 SKIP 当失败（SKIP 是宿主兼容缺口或前置件缺失，须看版本与原因）；只看 panic 文本不看阶段与期望值。

**panic 路径重入的反例**：**正确路径**是固定栈缓冲 + `raw_serial_line` + 可选诊断钩子。**错误路径**是在 panic handler 里调用 `format!` 或固件服务；第二次故障会在处理第一次故障时发生，串口上只剩 panic 处理自身的崩溃或什么都没有，原始消息与位置被覆盖。差别不在输出格式，而在故障处理本身是否可重入。边界：panic 只走裸串口，不碰可能已失效的固件通道。

**小结（现象 → 小节路由表）**：

| 现象 | 去哪个小节 |
|---|---|
| 完全无输出，或路标停在某一阶段 | §6.1 |
| 出现 panic 文本 | §6.2 |
| 报来源缺失、区间非法或交接后数据错 | §6.3 |
| 要选命令与预期输出 | §6.4 |
| 怀疑误读判据或 panic 路径重入 | §6.5 |

## 7. 参见

- C 真值：[minix3/minix/kernel/main.c:cstart](minix3/minix/kernel/main.c)、[minix3/minix/kernel/arch/i386/pre_init.c:get_parameters](minix3/minix/kernel/arch/i386/pre_init.c)、[minix3/minix/kernel/arch/i386/head.S:multiboot_init](minix3/minix/kernel/arch/i386/head.S)
- Rust 落点：`os/kernel/src/lib.rs` 的启动路径、`os/arch/src/`
- 四条不变量及其问法：§1.2（I1 的反例演示亦在该节）
- 后续篇：[02 · 镜像与运行期映射](02-higher-half-kernel.md)、[04 · 平台发现](04-platform-discovery.md)

### 7.1 前置与后续篇

Direct Map 的完整建立机制不在本篇：本篇 §4.8 只给启动期概念入口，[02 篇](02-higher-half-kernel.md) §3.6/§4.5 只确认它在跳转前完成；完整机制见 [07 篇](07-cross-space-init.md) §4.4（`establish_boot_dm` 的安装次序、验证与调用点）。

- [02-higher-half-kernel.md](02-higher-half-kernel.md)（链接布局、ELF 摆放、运行期映射、成对跳转、`k_initial_stktop`）
- [03-kmain-cstart.md](03-kmain-cstart.md)（保护结构）
- [04-platform-discovery.md](04-platform-discovery.md)（DTB/RSDT 解析与描述符）
- [05-clock-interrupt-init.md](05-clock-interrupt-init.md)（时钟与中断控制器）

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
- `os/kernel/src/{lib,boot_alloc,globals,vm_handoff,misc,dm_coverage,kmess,proc_table,smp}.rs`
- `os/arch/src/arch/{pt_alloc,paging,paging_ext}.rs`
- `os/arch/src/lib.rs`
- `os/arch/src/{x86_64,arm64,riscv64}/paging.rs`
- `os/arch/src/x86_64/ap_early_entry.rs`
- `os/kernel-image/check-layout.sh`、`os/kernel-image/src/{main,bootface,bootface_a64,bootface_common}.rs`
- `os/servers/vm/src/{vm_server,alloc_page,boot}.rs`
- `os/servers/rs/src/trap_api.rs`
- `os/libs/minix-types/src/types/{boot,kinfo,kerninfo}.rs`
- `os/plat/src/early_console.rs`、`os/plat/src/riscv64/early_console.rs`
- 测试源文件：`os/boot-shim/tests/ebs_boundary_audit.rs`、`os/kernel/tests/init_protection_order_pin.rs`、`os/kernel/tests/store_before_alloc_pin.rs`

### 7.4 构建与回归入口

- `os/qemu-tests/README.md`
- `os/qemu-tests/{test-shim-bootmarks-aarch64,test-shim-bootmarks-x86,test-riscv64-uboot,test-riscv64-uboot-shim,test-kernel-image-riscv64-bootface,test-kernel-image-riscv64,test-riscv64-boot-full,test-cmd-smoke,test-atf-riscv64,test-cmd-smoke-riscv64,test-smp-aps-aarch64,test-smp-aps-riscv64}.sh`
- `os/qemu-tests/run_all.sh`
- `os/kernel-image/check-layout.sh`
- `os/xtask`（`cargo run -p xtask image` 组装 boot-shim + kernel + 12 modules 的可启动镜像，产出 `kernel.elf`/`disk.img`；`cargo run -p xtask qemu` 用该镜像启动 QEMU）

### 7.5 符号速查（C ↔ Rust ↔ 章节）

按符号查读用（跨篇符号在“相关章节”列标注篇名；本表以正文可解析符号为下限）。三张 C→Rust 表冲突时的完整优先序是：**源码 > 定义节（§3、§4 正文） > 速查表（§7.5）**；速查表只做索引，不裁决落点；表格自身与源码冲突，以源码为准。

| C 侧符号 | Rust 侧对应 | 相关章节 |
|---|---|---|
| `MINIX` / `multiboot_init`（`head.S`） | `os/boot-shim/src/main.rs:fn main` → `prepare_and_enter_kernel_image` → `enter_kernel_image_v1` → `arch_boot_resume_v1` | §1.1 / §3.1 / §4.7 |
| `load_stack_start` | C 侧 `head.S` 的 `load_stack_start → pre_init` 属 01；Rust 侧无同名对应物：`kern_stack_top` 是镜像尾（`jump_to_kmain` 把 sp 置到镜像尾），`kernel_boot_stack_top` 是 64 KiB 引导栈数组自身的顶（定在收口之前），两者不是同一对象 | §4.4 / §4.7 |
| `pre_init` | `prepare_and_enter_kernel_image`（UEFI 两条路径）/ `opensbi_helpers::prepare_boot`（U-Boot 路径） | §2.1–§2.3 / §3.1 / §3.5.1 / §4.7 |
| `get_parameters` | `prepare_and_enter_kernel_image` + `ebs_pair` / `prepare_boot`（U-Boot）/ `run_self_boot`（直核）的发送侧 `BootReport` | §1.3 / §2.2 / §3.2 / §4.7 |
| `add_memmap` / `cut_memmap` | 构建侧：`ebs_pair::pair_and_classify`（UEFI）/ `DtbMemoryMap`（U-Boot 与直核）/ `build_memmaps`（测试辅助）；内核侧：`vm_handoff::FreeRangeSet` 扣减 | §2.2 / §3.3 / §3.4.1 / §4.7 |
| `alloc_lowest` | 无对应物（AP 启动归 SMP 篇；低地址代码拷入端 `install_at` 已有） | §4.7 |
| `overlaps` | 防线 A–D：A 段文件字节区间与目标 LMA 不相交、B 各段目标 LMA 两两不相交、C 模块区间不落进内核物理跨度、D 接收侧 `KernelInfo::validate_requiring_sources` 重查同一对关系并追加模块对模块 | §4.3 / §4.7 |
| `pg_clear` / `pg_identity` / `pg_mapkernel` / `pg_load` / `vm_enable_paging` | Step 1–3、`new_from_page`、`enable` | §4.1 / §4.7 / [02 篇](02-higher-half-kernel.md)的 4.3 节 |
| `freepde_start` | 字段已退场（handoff 与 `GET_KINFO` 载荷均不含该位） | §3.2.1 / §3.4.3 |
| `alloc_pagetable` | `os/arch/src/arch/pt_alloc.rs:fn alloc_pt_page`（注册式分配器） | §3.4.2 / §3.8 / §4.7 |
| `pg_alloc_page` | 无同名对应物（运行期 VM 物理分配器；引导期页表页见 `alloc_pt_page`） | §3.4.2 / §4.7 |
| `bootstrap_start` / `bootstrap_len` | 字段已退场（字段删除；C 侧回收机制照旧） | §2.2 / §3.2.1 / §3.4.1 / §4.2 |
| `mem_high_phys` | 无对应物（boot identity 窗口） | §3.2.1 |
| `kinfo`（全局） | `KernelInfo`（按值交接 + `.bss` 深拷） | §2.0–§2.3 / §3.2 / §4.4 / §4.7 |
| `kmain` | `kmain`（高半执行） | §2.0–§2.3 / §3.2 / §4.1 / §4.7 |
| `k_initial_stktop` | 角色对应（换栈目标），**不是同一对象**：`kern_stack_top` 是镜像尾（`jump_to_kmain` 把 sp 置到镜像尾），`kernel_boot_stack_top` 是 64 KiB 引导栈数组自身的顶（定在收口之前） | §4.4 / §4.7 |
| `mb_set_param` | `normalize_param_buf`（`minix-boot` 的规约化实现：统一分词/拒绝规则，替代 C 的边写边删） | §1.1 / §2.2 / §3.2.2 / §4.7 |
| `pg_map` | `map`（`os/arch/src/x86_64/paging.rs` 的 4 KB 细粒度映射）；`pg_mapkernel` 见 §4.7：`build_bootstrap_root_and_enable` 的 Step 2 | §4.7 |
| `kmessages`（别名 `kmess`） | `KernelConsole`（`os/kernel/src/kmess.rs`，独立内核消息设施） | §1.1 / §2.0 / §2.2 / §3.2.1 |
| `image[]` | `boot_procs[]`：内核侧从 `boot_modules` 构造 boot image 表（[build_vm_handoff](os/kernel/src/vm_handoff.rs)） | §1.1 / §2.1 / §2.2 / §3.2 |
| —（Rust 侧符号） | `BootHandoffV1`：固定宽度 wire 信封（`os/libs/minix-boot/src/handoff_v1.rs`，v10 固定 128 B，只含标量与 `byte_len` 描述符） | §3.2 / §3.2.3 / §4.2 |
| —（Rust 侧符号） | `VmBootHandoff`：VM 交接记录（定义在 `os/libs/minix-types/src/types/boot.rs`；构造处 `build_vm_handoff` 在 `os/kernel/src/vm_handoff.rs`；`free_regions`/`deducted` 容量见 §4.5） | §3.2.1 / §4.5 |
| —（Rust 侧符号） | `BootPrepareResult`：U-Boot 引导准备的返回类型（`os/libs/minix-boot/src/boot_prepare.rs`，含 `report` 等字段） | §3.5.1 |
| —（Rust 侧符号） | `FileLoader`：取件 trait（`os/boot-shim/src/loader.rs`；`FileBytes::Borrowed`/`Owned` 两种返回） | §3.5.1 / §4.3 |
| —（Rust 侧符号） | `SourceRecord`：来源记录（11 个字段；`input_object`/`kind`/`origin` 等，见 §3.3 字段表） | §3.3 / §4.4 / §5.1 |
| —（Rust 侧符号） | `EarlyConsole`：硬件输出通道 trait（`os/plat/src/early_console.rs`，每架构至少实现 `write_byte`） | §3.2.1 |
| —（Rust 侧符号） | `InputObjectId` / `RamAuthority`：输入对象标识与 RAM 权威（`RamAuthority` 二值 DTB/UEFI；wire tag 规则见 §3.3） | §3.3 / §4.4 |
| —（Rust 侧符号） | `BootAlloc`：页表页游标（每个镜像各链接一份副本） | §3.4 / §4.6 |
| —（Rust 侧符号） | `LiveBootstrap`：VM 消费侧复核用的“内核仍活着的引导区间”集合 | §4.6 |
| —（Rust 侧符号） | `BumpRegion`：bump 区间类型（`resumed(base, next, end)` 一致性检查） | §4.6 |
| —（Rust 侧符号） | `PlatformDescSource`：16 B 固件描述符句柄 | §3.2.1 / §4.2 / §4.4 |
| —（Rust 侧符号） | `BootWindows`：窗口类型（`push` 转换点，`PhysRange::new` 拒绝反向区间） | §4.4 |
| —（Rust 侧符号） | `PhysRange`：内核内部一律使用的区间类型 | §3.5.1 / §4.4 |
| —（Rust 侧符号） | `WireBootModule`：wire 固定宽度类型（布局由跨目标编译断言钉住） | §3.8 / §5.1 |
| —（Rust 侧符号） | `arch_boot_finish`：接收侧公共尾巴（两道校验、落盘、`arch_boot_impl`、`jump_to_kmain`） | §4.1 / §4.4 |
| —（Rust 侧符号） | `arch_boot_impl`：直核建根、开分页与建 DM 后进入 `kmain` | §4.1 / §4.4 |
| —（Rust 侧符号） | `arch_boot_resume_high_half`：aarch64 交接 v1 接收委托壳 | §6.1 / §6.4 |
| —（Rust 侧符号） | `boot_validate_and_prepare`：建根前准备与子步路标 | §4.1 / §4.4 / §4.6 |
| —（Rust 侧符号） | `inherit_supervisor_half`：Paging 高半继承接口 | §3.4.3 |
| —（Rust 侧符号） | `uboot_main`：U-Boot shim 入口 | §3.5.1 / §4.1 / §6.1 |
| —（Rust 侧符号） | `validate_view`：校验体（严格/宽松两级） | §3.3 / §3.7 / §6.2 / §6.3 |
| —（Rust 侧符号） | `validate_before_tables`：非 strict 校验入口 | §3.3 / §3.7 / §4.4 |
| —（Rust 侧符号） | `resume_after_v1_decode`：交接 v1 解码后的恢复路径 | §4.6 / §6.1 |
| —（Rust 侧符号） | `rust_image_main`：接收镜像的 Rust 入口 | §6.1 / §6.4 |
| —（Rust 侧符号） | `switch_to_user`：打印 `entering scheduler` 后进入调度循环 | §6.1 |
| —（Rust 侧符号） | `register_panic_diagnostic`：诊断钩子注册 | §3.2.1 / §6.2 |
| —（Rust 侧符号） | `boot_stage`：阶段路标打印宏 | §6.1 |
| —（Rust 侧符号） | `UbootFileLoader`：U-Boot 文件表取件实现 | §3.5.1 |
| —（Rust 侧符号） | `load_boot_modules_into`：模块按名装配、修剪与缺件 panic | §4.2 / §4.3 / §6.3 |
| —（Rust 侧符号） | `build_shim_table`：U-Boot 文件表构建 | §3.5.1 / §4.1 |
| —（Rust 侧符号） | `audit_source_coverage_for`：带 authority 过滤的覆盖审计 | §3.3 / §3.6 / §3.8 |
| —（Rust 侧符号） | `establish_boot_dm`：Direct Map 覆盖建立 | §4.1 / §4.5 / §4.8 |
| —（Rust 侧符号） | `boot_alloc_used_bytes`：bump 分配用量 | §3.2.1 / §4.1 |
| —（Rust 侧符号） | `init_boot_pt_alloc` / `resume_boot_pt_alloc`：bump 游标初始化与跨镜像续接 | §3.4 / §4.6 |
| —（Rust 侧符号） | `minix_plat::riscv64::early_console::write_str`：riscv64 早期控制台写串口（`\n` 前自动补 `\r`） | §6.1 |
| —（Rust 侧符号） | 测试符号：`envelope_contains_no_sender_pointers`、`envelope_contains_no_static_slice_pointers`、`test_validate_rejects_span_without_source_record`、`authority_binding_requires_a_record_from_the_declared_input`、`report_exposes_only_the_committed_prefixes`、`fill_source_records_exposes_the_committed_prefix`、`fill_modules_twice_is_refused`、`fill_platform_twice_is_refused`、`fill_param_twice_is_refused`、`fill_map_tables_twice_is_refused`、`fill_source_records_twice_is_refused`、`source_records_cover_the_classified_map_per_descriptor`、`kernel_entries_store_before_any_page_allocation`、`test_validate_requiring_sources_rejects_an_empty_partition`、`test_boot_postconditions_reject_low_virtual_base`、`pairing_audit_detects_an_injected_violation`、`protection_store_refresh_load_entry_base_order`、`reserved_projection_is_also_authority_filtered`、`the_source_audit_ignores_non_physical_records`、`uefi_projection_cannot_be_covered_by_a_dtb_memory_record` | §5.1 / §5.2 / §5.3 / §5.5 / §5.6 |
| —（Rust 侧符号） | 常量/类型：`BOARD_ID_INTEL`、`BOOT_PT_BUMP_PAGES`、`PT_BUMP_PAGES`、`BUMP_NEXT`、`KinfoStruct`、`MEMMAP_REGION_STORE_LEN`、`NR_PROCS`、`NR_TASKS`、`USER_STACK_TOP`、`boot_image`（定义与用途见所列章节） | §1.1 / §2.1 / §3.2.1 / §4.1 / §4.4 / §4.5 / §4.6 |
| `cstart` | 不在本篇对照范围，内部归 [03 篇](03-kmain-cstart.md) | §2.1 / §4.7 |
| `complete_bars` | 不在本篇对照范围（PCI 侧读取 `mem_high_phys` 的 C 读者，证明该字段已无 Rust 读者） | §3.2.1 |
| `set_machine_id` / `setup_mbi` | earm 构造侧按 `board_name=` 定板号、把 bootargs 整形为 multiboot 形状 | §1.3 / §2.2 |
| `machine` | `.usermapped` 的机器信息全局（板号映射的接收目标） | §2.1 |
| —（Rust 侧符号） | `arch_boot`：直核入口（x86_64 测试内核的 `kernel: arch_boot entered` 路标） | §4.1 / §6.1 |
| —（Rust 侧符号） | `fill_source_records`：来源记录族单次填充 | §3.2.1 / §3.7 / §4.3A |
| `user_sp` | 交接字段已删除，接收侧改读 `USER_STACK_TOP`；GET_KINFO 的 `KinfoStruct.user_sp` 仍活（同名不同物） | §3.2.1 / §4.4 |
| —（Rust 侧符号） | `smp_init`：AP 启动路径的入口（SMP 主题） | §4.7 |
| —（Rust 侧符号） | `KernelInfo`：接收侧 `.bss` 副本，10 个字段；`BootReport<'_>`：发送侧九字段借用视图 | §3.2 / §4.4 / §4.5 |
| —（Rust 侧符号） | `BootStorage`：发送侧定长载荷存储；`kern_stack_top()`：由 `kern_virt_base + kern_size` 派生 | §3.2 / §4.4 |
| —（Rust 侧符号） | `arena`：三条 v1 路径的八页交接区；`VmBootAllocator`：VM 启动期的取页游标 | §3.2.3 / §4.6 / §4.7 |
| —（Rust 侧符号） | `KERNEL_INFO`：一次性写入的 `.bss` 槽；`arch_boot_resume_v1`：v1 接收入口 | §3.2 / §4.1 / §4.4 / §4.5 |
