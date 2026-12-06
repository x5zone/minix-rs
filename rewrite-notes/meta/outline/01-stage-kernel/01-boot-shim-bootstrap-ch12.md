# 01-boot-shim-bootstrap — Ch1&&Ch2 大纲

## 本质 / 大纲原则

引导器与内核之间传递的不是地址，而是**一组必须被复制成内核可消费形状的数据**。三架构的交接机制各异，但都必须回答同一问题：哪些数据要整理成暂存、什么时候复制成 `.usermapped` 最终副本才算“交接成立”。本篇主线：ML-1 三个接收对象（`pre_init` 的暂存 `kinfo_t`、`cbi->kmess` 指向的 `kmessages`、kernel `image[]`）、ML-2 四条接收侧不变量、ML-3 多条构造侧路径收敛到同一接收形状（路径身份与数量由 Ch3 锚定；本篇只对照已证实的 C 侧路径——x86-32 与 earm——并以 riscv64 作契约示意，见 §1.3）。

编号契约：本篇 I1–I4 的编号与语义以 §1.2 为准；后续设计章沿用 I 编号必须同义；旧 ch34 的 I2=来源/I3=所有权/I4=校验不得带回。

## 构件声明

| Ch | 章首第一句（≤2 句角色） | 小结 | 术语候选（≤4，词：为何） | 失败对照 |
|----|----------------------|------|----------------------|---------|
| Ch1 | 本章作为接收契约的理论章，从读者已知的“固件把机器交给内核”出发，追问内核实际拿到的到底是什么。 | 需要 —— 三个接收对象、四条不变量、多条构造侧路径收敛到同一接收形状（身份/数量由 Ch3 锚定，见 §1.3）是读者必须带走、后续设计章不重述的总纲。 | 接收对象：接收段必须处理的三个对象；`kinfo_t`：Ch2 接收契约的类型锚点；`boot_image`：I2 形状一致判据的类型锚点；构造路径：ML-3 的对照对象（本篇只对照 x86-32、earm 两条已证实的 C 侧路径，riscv64 作契约示意，见 §1.3，路径身份与数量归 Ch3）。 | 无（失败对照仅在 Ch3 设计章） |
| Ch2 | C 接手的第一件事是把 `pre_init` 的暂存 `kinfo` 复制成 `.usermapped` 最终副本，而不是把暂存指针当最终全局。 | 需要 —— 四条不变量的代码落点与三个对象的产生/消费/窗口是读者必须带走、后续设计章不重述的 Ch2 收束结论。 | `kmess`：`kmain` 第二次复制的对象，避免把“三件套”说成两件；不变量：判断交接成立的四条接收侧条件。 | 无（失败对照仅在 Ch3 设计章） |
| Ch3 | 不在本篇：设计取舍与失败对照归 Ch3 设计章，本大纲只写 Ch1&&Ch2。 | 不需要 —— 本篇不写 Ch3 大纲，设计内容见正文 Ch3。 | 无 | 无（失败对照仅在 Ch3 设计章） |

## Ch1 大纲（理论）

### 1.0 问题与范围

- 讲什么：内核接手时必须回答的三个问题（带什么、何时带、带成什么形状）；边界：`cstart` 内部初始化归 03 篇，链接布局/ELF 摆放/进入高半归 02 篇。
- 学会什么：能说出三个问题，并能指出 `cstart` 内部不属于本篇；不提前命名破坏形态（留 §1.2）。
- 代码锚点：无（理论章）。
- 教学要点：用三问开场；只指出哪些数据类别会受影响（不命名破坏形态），四种破坏形态留 §1.2。边界误判：把 `cstart` 内部初始化或链接布局当作本篇接收问题，即为范围误判。

### 1.1 接收对象：三件套

- 讲什么：`kmain` 接收的三对象的身份与窗口：暂存 `kinfo`（`kinfo_t` 类型，`pre_init` 的文件作用域暂存）、`kmessages`（`pre_init` 的文件作用域暂存 BSS 缓冲，与暂存 `kinfo` 同窗口）、`image[]`（kernel 自带 `boot_image` 表，不是 loader 载荷）。本节只给“谁产生/谁消费/在哪个窗口内可用”；文件作用域暂存（staging）/`.usermapped`（final）仅区分暂存与最终副本，具体链接节名归 02 篇。
- 学会什么：能按“谁产生、谁消费、在哪个窗口内可用”描述三个对象，并明确 `image[]` 是 kernel table、`kmessages` 是内核 BSS 缓冲，二者都不是 loader 载荷；不提前判断“是否仍有效”（留 §1.2）。
- 代码锚点：`minix3/minix/kernel/main.c:kmain`（三件套的接收点）、`minix3/minix/kernel/arch/i386/pre_init.c:pre_init`（暂存 `kinfo`）、`minix3/minix/kernel/arch/i386/pre_init.c:get_parameters`（`cbi->kmess = &kmess`）、`minix3/minix/include/minix/param.h`（`kinfo_t` 形状，路径引用）、`minix3/minix/kernel/table.c:image`（`image[]` 定义）。
- 教学要点：`kinfo_t`/`kmessages` 各给一个“为什么暂存副本不能当最终全局”的概念问题，`image[]` 改问“为什么内核自带表不是 loader 载荷”，但不展开失败对照；复制失误的破坏形态与判据留给 §1.2；本节只写“谁产生/谁消费/在哪个窗口内可用”的字段事实。窗口边界：`kinfo_t`/`kmessages` 的源是 `pre_init` 的文件作用域暂存，复制到 `.usermapped` 最终副本前可用；`image[]` 是内核自带表，无这一窗口；若涉及内存映射字段（`memmap`/`mmap_size`），只按字段事实描述，不额外声称区间类型分类。

### 1.2 四条不变量

- 讲什么：I1 复制先于使用（`local_cbi` 是 `pre_init` 的文件作用域暂存 `kinfo`，全局 `kinfo` 是 `.usermapped` 最终副本；`kmessages` 也须从文件作用域暂存复制到 `.usermapped` 全局 `kmess`，两者都不能把暂存当最终全局）；I2 形状一致（`image[]` 是 kernel 自带 `struct boot_image` 数组，`kinfo.boot_procs` 与它元素类型相同，`sizeof(kinfo.boot_procs)==sizeof(image)`；`kmain` 用它覆盖全局 `kinfo.boot_procs`（复制来的零值；唯一来源是 `minix3/minix/kernel/table.c:image`，不是 loader 载荷））；I3 下游顺序（`cstart` 在复制之后、下游进程初始化之前；`cstart` 内部归 03，符号落点见 §2.1）；I4 缺省有来源（`board` 键由生产侧 `pre_init` 在交接前写入；`kmain` 调用的 `get_board_id_by_name` 只把未知的非空名字映射为 0）。I1–I4 编号与语义以本节为准；这些 C 符号的语义见 §2.1。
- 学会什么：能用四条判据判断一次交接是否成立，并说出每条不变量的破坏形态：使用未复制的 `kinfo`/`kmess` 暂存指针、`boot_procs` 与 `image` 尺寸不等、`cstart` 在复制前运行、缺省没有生产侧来源或未知非空 `board` 名被映射为 0 当板号；键缺失时 `env_get` 返回 NULL 可穿过 `kmain` 进入无守卫 `strncmp`（机制与代码落点见 §2.1）。
- 代码锚点：`minix3/minix/kernel/main.c:kmain`（I1/I2/I3/I4 的接收侧判据）、`minix3/minix/include/minix/board.h:get_board_id_by_name`（名字→板号）、`minix3/minix/kernel/main.c:cstart`（仅作下游边界）。
- 教学要点：每条给名称＋判据＋破坏形态；I1 的正反只做概念反例，具体失败对照 Ch3；I3 的符号落点留给 §2.1；缺省来源由生产侧 `pre_init` 在交接前写入（见 §2.2 的 `pre_init`/`get_parameters` 锚点）；§1.2 只点名 I4 的 NULL 穿透失败形态，不展开 `env_get` 的完整 NULL 链（代码落点见 §2.1）。

### 1.3 三架构对照

- 三架构: §1.3 x86-32（Multiboot）/ earm（bootargs）两条已证实的 C 侧构造路径与 riscv64 契约示意路径实现各异，接收侧语义同一（同一 `kinfo_t` 接收形状，I1–I4 同一适用）；构造侧路径的身份与数量由 Ch3 锚定，本节不给出总数结论。
- 讲什么：C 侧构造路径的对照，落在真实 C 源上：x86-32 走 Multiboot（引导器备好 `multiboot_info_t`，`pre_init(u32_t magic, u32_t ebx)` 经 `get_parameters` 整体抄入 `mbi`）；earm 走 bootargs（引导器传 `argv[1]`，`set_machine_id` 解析 `board_name=`，`get_parameters` 首句经 `setup_mbi` 把键值串整形成 multiboot 形状再取字段）。这两条已证实的 C 路径最终填出同一个 `kinfo_t`；riscv64 在 Minix3 C 源没有实现，按同一契约给一条**示意**路径（明确标注，只说明契约如何适用，不展开移植细节），其接收侧同样对准该 `kinfo_t` 形状。本节只拿这三条做对照，不代表构造侧路径只有三条——完整身份与数量由 Ch3 §3.6 锚定；发送侧的路径分类与命名也归 Ch3 §3.6，本节不认领。
- 学会什么：能说出两条真实构造路径的取件差异（现成的 `multiboot_info_t` 结构 vs 需要整形的 `bootargs` 键值串与 `board_name=`）与同一接收形状；能指出 riscv64 在 C 侧没有实现、示意只说明契约适用；不把引导器传入方式误当成 CPU 架构。
- 代码锚点：`minix3/minix/kernel/arch/i386/pre_init.c:pre_init`（Multiboot 入口）、`minix3/minix/kernel/arch/i386/pre_init.c:get_parameters`（i386 参数/memmap 写入）、`minix3/minix/kernel/arch/earm/pre_init.c:pre_init`（bootargs 入口）、`minix3/minix/kernel/arch/earm/pre_init.c:set_machine_id`（board_name 解析）、`minix3/minix/kernel/arch/earm/pre_init.c:get_parameters`（bootargs 整形/字段写入）、`minix3/minix/kernel/main.c:kmain`（两条路径的共同接收点）。
- 教学要点：对照的落点是接收形状同一（I1–I4 对每条路径同一适用），不是路径数量；riscv64 行必须带「示意」标注（Minix3 C 侧无实现），读者问到 riscv 细节按「示意、超出本书范围」回应；「实现各异、语义同一」是全书总纲，在 §1.3 定调；发送侧如何在 Rust 里统一（取件抽象）见 Ch3。

### 1.4 章末掌握物

- 讲什么：一张三层分组、逐项一行的自检表：接收对象 3 行、不变量 4 行、构造路径行（覆盖本篇对照的 x86-32、earm 两条已证实的 C 侧路径，加 riscv64 契约示意行；路径身份与数量以 Ch3 为准），末行“缺项”汇总；表前给总纲“本篇对照的构造路径共用 §1.3 的同一接收形状，故 I1–I4 对每条路径同一适用”。
- 学会什么：能独立完成自检表，并指出缺哪一项时对应对象/不变量/路径收敛不成立。
- 代码锚点：无（理论章总结）。
- 教学要点：自检表在 Ch1 内闭合；Ch2 只兑现接收代码，不补定义；表的每一行必须能回指 §1.1–§1.3 的对应小节；riscv64 行保留「示意」标注；末行写 `缺项：<缺失的对象/不变量/路径行名；无则写“无”>`（元信息，不回指小节）。三问的回收点：§1.1 回收“带什么”，§1.2 的 I1 回收“何时带”、I2 回收“带成什么形状”；I3 把“何时带”延伸到下游边界，I4 补齐“带什么/带成什么形状”的来源完整性（缺省从何而来）。三问只做开场，I1–I4 是完整判据。

## Ch2 大纲（C 实现）

### 2.0 接收点：kmain 的第一段

- 讲什么：这一段兑现 I1。`kmain` 的签名 `kinfo_t *local_cbi`；入口 `memcpy(&kinfo, local_cbi, sizeof(kinfo))` 与 `memcpy(&kmess, kinfo.kmess, sizeof(kmess))`；`local_cbi` 是 `pre_init` 的文件作用域暂存 `kinfo`，两次复制的目标是 `.usermapped` 最终 `kinfo`/`kmess`；为什么先复制再使用，而不是把暂存当最终全局。
- 学会什么：能在代码里指出两次复制的位置，说明它们分别保护哪类载荷，并回扣 §1.2 的 I1（复制先于使用）。
- 代码锚点：`minix3/minix/kernel/main.c:kmain`（两次 `memcpy`）。
- 教学要点：贴这两段代码并逐行标注“源/目标/长度”；不逐行翻译整个 `kmain`。失败形态只到“缺哪条不变量、坏在哪类数据”：跳过第一次 `memcpy`，全局 `kinfo` 不含 `pre_init` 暂存数据；不得把 `local_cbi` 当最终全局。漏第二次 `memcpy`，全局 `kmess` 缺该 BSS 缓冲副本。设计取舍对照在 Ch3。

### 2.1 缺省来源、形状与顺序

- 讲什么：承接 §2.0 两次复制完成后，本节只处理 I4/I2/I3。展开序是 I4→I2→I3，依据是 `minix3/minix/kernel/main.c:kmain` 里这些代码出现的先后：复制之后先做板号映射（I4），再 `assert`/`boot_procs`（I2），最后到 `cstart` 边界（I3）；§1.2 的 I1–I4 是定义序，本节不按定义序铺开。§2.3 的清单行序与此一致，两处都保留 I 编号回指。
  - I4（缺省来源/板号）：`env_get(BOARDVARNAME)` 从 `kinfo.param_buf` 取键，键缺失时返回 NULL（`get_value` 末尾），`kmain` 不做 NULL 检查，直接把返回值交给 `get_board_id_by_name`（`board.h` 的 `strncmp` 无 NULL 守卫）；`board` 键的缺省由生产侧 `pre_init` 在交接前写入（fact F2）。`get_board_id_by_name` 只把不认识的非空名字映射为 0。边界注记：i386/ARM 的具体分支差异不在本篇展开；ARM 短名缺失或查表为 0 时的故障链见 fact#F2，本节只标注不进入正常交接，不展开分支。
  - I2（形状一致）：`assert(sizeof(kinfo.boot_procs)==sizeof(image))` 与 `memcpy(kinfo.boot_procs, image, sizeof(kinfo.boot_procs))`。
  - I3（顺序）：`cstart` 在复制之后、`BKL_LOCK`/`proc_init` 之前（`cstart` 内部归 03，`BKL_LOCK`/`proc_init` 仅作下游边界标记，内部归 03/进程管理篇，不在本篇展开）。
- 学会什么：能解释 I4/I2/I3 在代码里的落点，并指出顺序颠倒、缺省没有生产侧来源或未知非空 board 名被映射为 0 当板号会破坏哪条不变量；能说明键缺失时 NULL 会穿过 `kmain` 进入无守卫的 `strncmp`。
- 代码锚点：`minix3/minix/kernel/main.c:kmain`（`assert`/`boot_procs` 复制、`env_get(BOARDVARNAME)` 与调用顺序）、`minix3/minix/kernel/main.c:get_value`（键缺失返回 NULL）、`minix3/minix/include/minix/board.h:get_board_id_by_name`（名字→板号）、`minix3/minix/kernel/main.c:cstart`（仅下游边界）。
- 教学要点：承接 §2.0 已完成的两次复制后，按“I4 板号映射 → I2 断言与 `boot_procs` 覆盖 → I3 `cstart` 边界”展开（不重贴 §2.0 的两次 `memcpy`）；贴四处节选：`assert`/`memcpy(kinfo.boot_procs, image, ...)` 各一行、`get_value` 的 `return(NULL)`、`get_board_id_by_name` 的 `strncmp`，每处配一行结论。再用一句失败边界收束 ARM 异常链（见 fact#F2，细节不入正文）。`env_get` 在此处首次完整展开：它从 `kinfo.param_buf` 取键，NULL 返回说明缺省为何必须由生产侧 `pre_init` 在交接前补齐；`cstart` 内部的键展开归 03。失败形态粒度同 §2.0（只到“缺哪条不变量、坏在哪类数据”，设计取舍归 Ch3）：`sizeof` 不等导致 `boot_procs` 越界/截断；`cstart` 先于复制运行读到不含引导器数据的 `kinfo`；缺省没有生产侧来源，或未知非空 board 名被映射为 0 当板号；键缺失时 NULL 穿过 `kmain` 进入无守卫的 `strncmp`。

### 2.2 构造侧与接收侧共同字段

- 讲什么：§2.0–§2.1 已给 I1/I2/I4 的代码落点，但哪些 `kinfo_t` 字段承载这些判据/记账、缺一项会让哪条不变量失真？本节用逐字段映射回答，供逐项核对。分两段：
  - 构造侧记账——为什么此刻要知道这些字段如何写入暂存：接收侧的字段值不是凭空出现的，它们由构造侧按引导器的参数来源写进暂存 `kinfo_t`，再随 I1 整体复制；先看清写入路径，才能判断接收侧拿到的值是否可信。本节只交代这条链路与关键字段，rounddown 前后的扣减时序留到教学要点与节选里。
  - 接收侧投影——如何回扣 I1/I2/I4：逐字段说明每个字段服务哪条不变量、缺项时哪条判据失真。
  - 构造侧（以 x86-32 i386 为代表例；锚点见 fact#F5）：`pre_init` → `get_parameters` 把 multiboot 参数与内存信息写入暂存 `kinfo_t`；`add_memmap` 追加区间、`cut_memmap` 裁掉内核与模块占用区间并更新 `memmap`/`mmap_size`；同一函数填 `bootstrap_start`/`bootstrap_len` 与 `kernel_allocated_bytes`（bootstrap 指 02 篇定义的低端引导暂存区间，本篇只核对其范围被写入并随 I1 复制；先扣减后页对齐的时序见教学要点与节选）。earm 由其 `pre_init`/`get_parameters` 走另一套参数来源写入暂存 `kinfo`（见 fact#F2），riscv64 无 C 实现；本节不展开逐路径 memmap 构造差异，共同点仅为“写入暂存 `kinfo` 后由 I1 复制进入最终副本”。
  - 接收侧（字段如何投影 I1/I2/I4）：本篇对照的构造路径（见 §1.3；身份与数量归 Ch3）在 C 侧的接收形状同一。与 I1–I4 相关的字段：`mbi`、`memmap`/`mmap_size`、`module_list`（I1 整体复制）、`boot_procs`（I2，由 kernel `image[]` 覆盖全局 `kinfo.boot_procs`）、`kmessages`（I1 字段复制，消息缓冲区回指 §2.0 第二次 `memcpy`）、`param_buf`（I1 搬运，`BOARDVARNAME` 子行见 §2.1 的 I4 落点）；I3 是调用顺序判据，不落字段。
- 学会什么：能说明 `get_parameters` 如何构造 memmap/引导记账字段，并把本篇对照的构造路径（x86-32、earm 已证实的 C 侧路径与 riscv64 示意）的共同接收字段清单与 §1.2 的 I1/I2/I4 字段投影对应起来；不要求逐路径映射，也不重复 §1.3 的路径枚举。
- 代码锚点：`minix3/minix/kernel/arch/i386/pre_init.c:pre_init`（构造入口）、`minix3/minix/kernel/arch/i386/pre_init.c:get_parameters`（multiboot 参数与 memmap/记账）、`minix3/minix/kernel/arch/i386/pg_utils.c:add_memmap`（追加区间）、`minix3/minix/kernel/arch/i386/pg_utils.c:cut_memmap`（裁剪保留区）、`minix3/minix/kernel/arch/earm/pre_init.c:pre_init`（另一套参数来源的构造入口）、`minix3/minix/kernel/arch/earm/pre_init.c:get_parameters`（bootargs 整形后写入暂存 `kinfo`）、`minix3/minix/kernel/main.c:kmain`（共同字段的接收点）、`minix3/minix/include/minix/param.h`（字段清单）。
- 教学要点：
  - 写作步骤：先用上面的驱动问题引入，再贴 1 处短节选（`get_parameters` 中 `add_memmap`/`cut_memmap` 与 `bootstrap_start`/`bootstrap_len`/`kernel_allocated_bytes` 赋值附近）并配一行结论“构造侧记账（含上述先扣减后页对齐时序）写入暂存 `kinfo`，随后由 I1 整体复制进入最终副本”，然后给字段表；构造侧与接收侧并列呈现，让读者在同一张表里看到“写入暂存”到“I1 复制”的连续链路（盲重建时不得拆成独立小节而丢失 I1 复制语境）。
  - 表格约束：一张“`kinfo_t` 字段/构造或接收/对应判据/缺项后果”表（不列路径构造细节）；每行必须回指 I1/I2/I4 中至少一条（`mbi`/`memmap`/`module_list`→I1；`bootstrap_start`/`bootstrap_len`/`kernel_allocated_bytes`→构造侧记账与 I1；`kmessages` 字段→I1、缓冲区回指 §2.0 第二次 `memcpy`；`boot_procs`→I2；`param_buf` 搬运→I1、`BOARDVARNAME` 子行见 §2.1 I4）。I3 不列表；本篇对照的构造路径名字与分组只在 §1.3 出现，身份与数量归 Ch3，本节不重列表。表题注明“与 I1–I4 及本篇构造侧记账相关的字段，不是全集”；未列字段按 scope 排除范围分派（kmain 尾段 bootstrap 回收归 08、`image[]` 17 项/boot 循环归 06、链接布局/ELF/高半归 02、`cstart` 内部与 env 键填充归 03）；`cstart` 内部 `env_get` 键（如 `VERBOSEBOOTVARNAME`）属 03 篇。正文只写锚点、不出现 F 编号。失败形态粒度同 §2.0：`memmap`/记账字段未正确写入或裁剪时，错误字段仍会随暂存 `kinfo` 被 I1 整体复制，接收侧拿到结构完整但语义错误的内存视图；字段缺项后果与表“缺项后果”列一一对应。

### 2.3 章末掌握物

- 讲什么：一张“步骤 / 对应不变量 / 出处节”索引表，行序即 `minix3/minix/kernel/main.c:kmain` 的代码出现顺序（复制 → I4 → I2 → I3）：`memcpy(&kinfo, local_cbi, sizeof(kinfo))`、`memcpy(&kmess, kinfo.kmess, sizeof(kmess))`、I4 映射、`sizeof` 断言、`boot_procs` 复制、`cstart` 边界；表头写明“前两项是 §2.0 的复制步骤，其后按 kmain 代码出现顺序 I4→I2→I3”，与 §2.1 同序；索引只指回 §2.0–§2.1，不重述代码事实；字段清单见 §2.2，概念自检表见 §1.4，三者不互相重复。
- 学会什么：能用清单核对 Ch2 的四条不变量落点，并说出缺项对应哪条不变量。
- 代码锚点：`minix3/minix/kernel/main.c:kmain`（清单对应的接收契约）。
- 教学要点：清单与 §1.4 的自检表分列“概念层/代码层”；清单遍历序与 §2.1 一致（I4→I2→I3），开头两句是 §2.0 的复制前提；失败边界同 §2.0–§2.1（字段缺项见 §2.2）。

## 审查

大纲必须过 instructional-outline + editor-outline + reader-b 三份 3/3；
`INPUT-SHA256` 等于大纲 sha。冻结后正文据以撰写。

## Ch3（不在本篇）

失败对照在 Ch3 设计章；本大纲只写 Ch1&&Ch2，Ch1/Ch2 只做概念反例。
