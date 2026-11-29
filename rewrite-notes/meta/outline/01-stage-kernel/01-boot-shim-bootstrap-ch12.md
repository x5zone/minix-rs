# 01-boot-shim-bootstrap — Ch1&&Ch2 大纲

## 本质 / 大纲原则

引导器与内核之间传递的不是地址，而是**一组必须被复制成内核可消费形状的数据**。三架构的交接机制各异，但都必须回答同一问题：哪些数据能安全带走、什么时候复制、复制成什么形状才算“交接成立”。本篇主线：ML-1 三类载荷（`kinfo_t`/`boot_image`/`kmess`）、ML-2 四条接收侧不变量、ML-3 五条生产路径收敛到同一接收形状。

## 构件声明

- 章首第一句（Ch1 理论）：本篇从读者已知的“固件把机器交给内核”出发，追问内核拿到的到底是什么。
- 章首第二句（Ch2 C 实现）：C 接手的第一件事是把交接块复制成 `kinfo_t`，不是信任引导器给的地址。
- 小结声明：需要 —— 三类载荷、四条不变量、五条生产路径是后续设计章不重述的总纲。
- 术语候选：
  - 交接载荷：跨边界必须复制成内核可消费形状的数据（`kinfo_t`/`boot_image`/`kmess`）；用它统一三类复制对象的称呼。
  - `kinfo_t`：`param.h` 定义的内核接收结构，含引导参数、`memmap` 与 `boot_procs`；它是 Ch2 接收契约的类型锚点。
  - `boot_image`：元素类型；`image[]` 与 `kinfo.boot_procs[]` 是它的同类型数组，用它解释 I2 的 `sizeof` 断言。
  - `kmess`：内核消息缓冲，`kmain` 入口第二次复制的对象；用它避免把“三件套”说成两件。
  - 五条生产路径：x86_64 UEFI、aarch64 UEFI、riscv64 U-Boot shim、riscv64 `bootface`、aarch64 `bootface_a64`；它是 ML-3 的主计数，三面（UEFI/U-Boot/直核）只是分组。
  - 不变量：判断交接成立的四条接收侧条件（复制先于使用、形状一致、下游顺序、缺省有来源）；I4 指缺省值在交接前由生产侧 `pre_init` 补齐、接收侧只做值映射，不是接收侧处理 NULL。本篇 I1–I4 的编号以 §1.2 为准；后续设计章若沿用 I 编号必须同义，旧 ch34 的 I2=来源/I3=所有权/I4=校验不得带回。
- 失败对照位置：Ch3

## Ch1 大纲（理论）

### 1.0 问题与范围

- 讲什么：内核接手时必须回答的三个问题（带什么、何时带、带成什么形状）；边界：`cstart` 内部初始化归 03 篇，链接布局/ELF 摆放/进入高半归 02 篇。
- 学会什么：能说出三个问题，并能指出 `cstart` 内部不属于本篇；失效形态在 §1.2 展开，不在本节提前使用。
- 代码锚点：无（理论章）。
- 教学要点：用三问开场；只指出失效可能发生在哪类数据上，不展开四种破坏形态（§1.2 给）。

### 1.1 交接载荷：三件套

- 讲什么：`kinfo_t`（引导参数、`memmap`/`mmap_size`、`boot_procs`）、`boot_image`（`image[]` 的元素类型）、`kmessages`（内核消息缓冲，`glo.h` 别名 `kmess`）各自的产生者、消费者与失效时机；`kinfo_t` 的字段形状见 `param.h`，`image` 是 C 侧全局 `struct boot_image image[NR_BOOT_PROCS]` 符号（定义 `table.c`，声明 `glo.h`），`kinfo.boot_procs` 与它元素类型相同。
- 学会什么：能按“谁产生、谁消费、何时失效”描述三类载荷，不提前判断“是否仍有效”（留给 §1.2）。
- 代码锚点：`minix3/minix/kernel/main.c:kmain`（三件套的接收点）、`minix3/minix/include/minix/param.h`（`kinfo_t` 形状，路径引用）、`minix3/minix/kernel/table.c:image`（`image` 定义）。
- 教学要点：三类各给一个“如果复制错/漏复制会怎样”的概念问题，但不展开失败对照；`memmap` 只按 `memmap`/`mmap_size` 的字段事实描述，不额外声称区间类型分类。

### 1.2 四条不变量

- 讲什么：I1 复制先于使用；I2 形状一致（`image` 是 `struct boot_image` 数组，`kinfo.boot_procs` 与它元素类型相同，`sizeof(kinfo.boot_procs)==sizeof(image)`）；I3 下游顺序（`cstart` 在复制之后、下游进程初始化之前；`cstart` 内部归 03，符号落点见 §2.1）；I4 缺省有来源（`board` 键由生产侧 `pre_init` 在交接前写入；`kmain` 的 `get_board_id_by_name` 只把未知的非空名字映射为 0；NULL 不由 `kmain` 处理）。本篇 I1–I4 的编号契约：后续设计章沿用 I 编号必须与本节同义；旧 ch34 的 I2=来源/I3=所有权/I4=校验不得带回。
- 学会什么：能用四条判据判断一次交接是否成立，并说出四种破坏形态：使用未复制的指针、`boot_procs` 与 `image` 尺寸不等、`cstart` 在复制前运行、把未知/缺省的 `board` 名当作已识别板号（或假定 `env_get` 一定非空）。
- 代码锚点：`minix3/minix/kernel/main.c:kmain`（I1/I2/I3/I4 的接收侧判据）、`minix3/minix/kernel/main.c:cstart`（仅作下游边界）。
- 教学要点：每条给名称＋判据＋破坏形态；I1 的正反只做概念反例，具体失败对照 Ch3；I3 的符号落点留给 §2.1；I4 在 §2.1 只讲接收侧的名字→板号映射，缺省来源标到 02 篇的 `pre_init`；不在本节提前引入 `env_get` 的 NULL 分支。

### 1.3 三架构对照

- 讲什么：CPU 架构有三个：x86_64/aarch64/riscv64；加载器面有三个：UEFI/U-Boot/直核。五条生产路径是 x86_64 UEFI、aarch64 UEFI、riscv64 U-Boot shim、riscv64 `bootface`、aarch64 `bootface_a64`；它们跨三个 CPU 架构、按加载器面分组（UEFI 面含前两条，U-Boot 面含 shim，直核面含后两条）。五条路径的具体命名出处是正文 §3.1.1（接线状态表）与 §3.6（五条生产路径与发送侧）；`os/boot-shim` 只产出 `boot-shim`（UEFI）与 `riscv64-uboot-shim` 两个 bin，两个直核面 `bootface`/`bootface_a64` 在 `os/kernel-image`（`kernel` bin 的 `fw-*-none` 形态），不是 `os/boot-shim` 构建目标；`01-code-design.md` 的 §3.6 是“硬前置与实施次序”，与五条路径命名无关。不是 minix3 C fact；minix3 C 侧只证明 `kmain` 的接收形状。
- 学会什么：能逐条说出五条路径的名字、CPU 架构、加载器面与共同接收形状，并能说明“实现各异、语义同一”；不把加载器面误当成 CPU 架构。
- 代码锚点：`minix3/minix/kernel/main.c:kmain`（C 侧共同接收点）。
- 教学要点：一张五行表（路径/CPU 架构/加载器面/C 侧接收形状（`kmain` 的 `kinfo_t`）与 Rust 侧对应字段（`KernelInfo`/`BootReport`））；五条是主计数，三面是加载器面分组，CPU 架构另列，不把两个“三”混成一个计数。

### 1.4 章末掌握物

- 讲什么：一张“载荷 → 不变量 → 五条路径”自检表；五条路径已在 §1.3 定义，读者可在 Ch1 内独立完成。
- 学会什么：能独立完成自检表，并指出缺哪一项时交接不成立。
- 代码锚点：无（理论章总结）。
- 教学要点：自检表在 Ch1 内闭合；Ch2 只兑现接收代码，不补定义。

## Ch2 大纲（C 实现）

### 2.0 接收点：kmain 的第一段

- 讲什么：`kmain` 的签名 `kinfo_t *local_cbi`；入口 `memcpy(&kinfo, local_cbi, sizeof(kinfo))` 与 `memcpy(&kmess, kinfo.kmess, sizeof(kmess))`；为什么先复制再使用，而不是信任引导器指针。
- 学会什么：能在代码里指出两次复制的位置，并说明它们分别保护哪类载荷。
- 代码锚点：`minix3/minix/kernel/main.c:kmain`（两次 `memcpy`）。
- 教学要点：贴这两段代码并逐行标注“源/目标/长度”；不逐行翻译整个 `kmain`。失败形态：跳过第一次 `memcpy`，`.usermapped` 的 `kinfo` 保持全零；持有 `local_cbi` 越过 `main.c:add_memmap` 归还引导内存后才会读到已归还内存。漏第二次 `memcpy`，`kmess` 丢失。

### 2.1 形状与顺序

- 讲什么：`assert(sizeof(kinfo.boot_procs)==sizeof(image))` 与 `memcpy(kinfo.boot_procs, image, sizeof(kinfo.boot_procs))`；I3 的落点：`cstart` 在复制之后、`BKL_LOCK`/`proc_init` 之前（`cstart` 内部归 03，不在本篇展开）；I4 的落点（按 C 源）：`env_get` 在键缺失时返回 NULL（`get_value` 末尾），`kmain` 不做 NULL 检查，直接把返回值交给 `get_board_id_by_name`（`board.h` 的 `strncmp` 无 NULL 守卫）；`board` 键之所以存在，是 `pre_init` 在交接前用 `mb_set_param` 写入的（i386 固定 `BOARD_ID_INTEL`，earm 由 `machine.board_id` 查表；ARM 短名缺失或查表为 0 时 `set_machine_id` 在进 `kmain` 前停机，见 02 篇）。`get_board_id_by_name` 只把不认识的非空名字映射为 0。
- 学会什么：能解释 I2/I3/I4 在代码里的落点，并指出顺序颠倒或把未知/缺省 board 名当已识别板号会破坏哪条不变量。
- 代码锚点：`minix3/minix/kernel/main.c:kmain`（`assert`/`boot_procs` 复制、`env_get` 与调用顺序）、`minix3/minix/include/minix/board.h:get_board_id_by_name`（名字→板号）、`minix3/minix/kernel/main.c:cstart`（仅下游边界）。
- 教学要点：用“复制 → 断言 → 下游调用”三步表；`env_get` 只在此处作为 I4 的接收侧名字→板号映射出现，缺省由 02 篇的 `pre_init` 写入，`cstart` 内部的键展开归 03。失败形态：`sizeof` 不等导致 `boot_procs` 越界/截断；`cstart` 先于复制运行读到未初始化 `kinfo`；把未知/缺省 board 名当已识别板号。

### 2.2 五条生产路径的收敛

- 讲什么：五条路径（§1.3 已定义）收敛到 `kmain` 所定义的接收形状；与 I1–I4 相关的接收侧字段是：`mbi`/`memmap`/`mmap_size`、`module_list`（`kmain` 后段按 `i - NR_TASKS` 取模块区间）、`boot_procs`、`kmessages`（`glo.h` 的别名 `kmess`）、`param_buf`（`env_get` 的键值串）；这不是 `kinfo_t` 全集，`nr_procs`/`nr_tasks` 由 `cstart` 写入、属 03 篇。本篇只核对字段清单与 §2.1 的断言，不声称逐路径的填充细节，也不展开发送侧如何构造。`cstart` 内部的 `env_get` 键（`VERBOSEBOOTVARNAME` 等）属 03 篇；`kmain` 的 `BOARDVARNAME` 是 I4 的接收侧（只做名字→板号映射，NULL 不在 `kmain` 处理），其缺省由生产侧 `pre_init` 写入，详见 02 篇。
- 学会什么：能把五条路径的共同接收字段清单与 §2.1 断言对应起来；不要求逐路径映射，也不重复 §1.3 的路径枚举。
- 代码锚点：`minix3/minix/kernel/main.c:kmain`（共同字段的接收点）、`minix3/minix/include/minix/param.h`（字段清单）。
- 教学要点：一张“`kinfo_t` 字段/接收侧判据/缺项后果”表（不列路径构造）；五条路径的名字与分组只在 §1.3 出现，本节不重列表；表题注明“与 I1–I4 相关的接收侧字段，不是全集”。

### 2.3 章末掌握物

- 讲什么：一张“代码接收检查清单”（两次 `memcpy`、`sizeof` 断言、`boot_procs` 复制、`cstart` 边界、I4：`BOARDVARNAME` 的缺省来源（`pre_init` 写入）与未知名字→0 的映射）；它是步骤顺序清单，字段清单见 §2.2，概念自检表见 §1.4，三者不互相重复。
- 学会什么：能用清单核对 Ch2 的四条不变量落点，并说出缺项对应哪条不变量。
- 代码锚点：`minix3/minix/kernel/main.c:kmain`（清单对应的接收契约）。
- 教学要点：清单与 §1.4 的自检表分列“概念层/代码层”；失败点只标类别，不写具体对照（Ch3）。

## 审查

大纲必须过 instructional-outline + editor-outline + reader-b 三份 3/3；
`INPUT-SHA256` 等于大纲 sha。冻结后正文据以撰写。

## Ch3（不在本篇）

失败对照在 Ch3 设计章；本大纲只写 Ch1&&Ch2，Ch1/Ch2 只做概念反例。
