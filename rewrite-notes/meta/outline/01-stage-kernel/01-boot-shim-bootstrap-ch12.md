# 01-boot-shim-bootstrap — Ch1&&Ch2 大纲

## 本质 / 大纲原则

引导器与内核之间传递的不是地址，而是**一组必须被复制成内核可消费形状的数据**。三架构的交接机制各异，但都必须回答同一问题：哪些数据要整理成暂存、什么时候复制成 `.usermapped` 最终副本才算“交接成立”。本篇主线：ML-1 三个接收对象（`pre_init` 的暂存 `kinfo_t`、`cbi->kmess` 指向的 `kmessages`、kernel `image[]`）、ML-2 四条接收侧不变量、ML-3 多条构造侧路径收敛到同一接收形状（身份/数量由 Ch3 锚定；本篇按 §1.3 展开为三条生产链 + 两条直核辅助面）。

编号契约：本篇 I1–I4 的编号与语义以 §1.2 为准；后续设计章沿用 I 编号必须同义；旧 ch34 的 I2=来源/I3=所有权/I4=校验不得带回。

## 构件声明

| Ch | 章首第一句（≤2 句角色） | 小结 | 术语候选（≤4，词：为何） | 失败对照 |
|----|----------------------|------|----------------------|---------|
| Ch1 | 本章作为接收契约的理论章，从读者已知的“固件把机器交给内核”出发，追问内核实际拿到的到底是什么。 | 需要 —— 三个接收对象、四条不变量、多条构造侧路径收敛到同一接收形状（身份/数量由 Ch3 锚定，见 §1.3）是读者必须带走、后续设计章不重述的总纲。 | 接收对象：接收段必须处理的三个对象；`kinfo_t`：Ch2 接收契约的类型锚点；`boot_image`：I2 形状一致判据的类型锚点；生产/辅助路径：ML-3 主计数（身份/数量由 Ch3 锚定，见 §1.3）。 | 无（失败对照仅在 Ch3 设计章） |
| Ch2 | C 接手的第一件事是把 `pre_init` 的暂存 `kinfo` 复制成 `.usermapped` 最终副本，而不是把暂存指针当最终全局。 | 需要 —— 四条不变量的代码落点与三个对象的产生/消费/窗口是读者必须带走、后续设计章不重述的 Ch2 收束结论。 | `kmess`：`kmain` 第二次复制的对象，避免把“三件套”说成两件；不变量：判断交接成立的四条接收侧条件。 | 无（失败对照仅在 Ch3 设计章） |
| Ch3 | 不在本篇：设计取舍与失败对照归 Ch3 设计章，本大纲只写 Ch1&&Ch2。 | 不需要 —— 本篇不写 Ch3 大纲，设计内容见正文 Ch3。 | 无 | 无（失败对照仅在 Ch3 设计章） |

## Ch1 大纲（理论）

### 1.0 问题与范围

- 讲什么：内核接手时必须回答的三个问题（带什么、何时带、带成什么形状）；边界：`cstart` 内部初始化归 03 篇，链接布局/ELF 摆放/进入高半归 02 篇。
- 学会什么：能说出三个问题，并能指出 `cstart` 内部不属于本篇；不提前命名破坏形态（留 §1.2）。
- 代码锚点：无（理论章）。
- 教学要点：用三问开场；只指出失效可能发生在哪类数据上，不展开四种破坏形态（§1.2 给）。边界误判：把 `cstart` 内部初始化或链接布局当作本篇接收问题，即为范围误判。

### 1.1 接收对象：三件套

- 讲什么：`kmain` 接收的三对象的身份与窗口：`kinfo_t`（`pre_init` 在 `.unpaged_bss` 构建的暂存副本；与 `kmessages` 同窗口）、`kmessages`（`pre_init` 在 `.unpaged_bss` 的暂存诊断缓冲；与 `kinfo_t` 同窗口）、`image[]`（kernel 自带 `boot_image` 表，不是 loader 载荷）。本节只给“谁产生/谁消费/在哪个窗口内可用”；`.unpaged_bss`（staging）/`.usermapped`（final）仅区分暂存与最终副本，链接布局归 02 篇。`kinfo_t` 形状见 `param.h`；`image[]` 定义在 `table.c`、声明在 `glo.h`。
- 学会什么：能按“谁产生、谁消费、在哪个窗口内可用”描述三个对象，并明确 `image[]` 是 kernel table、`kmessages` 是内核 BSS 缓冲，二者都不是 loader 载荷；不提前判断“是否仍有效”（判据与破坏形态留 §1.2）。
- 代码锚点：`minix3/minix/kernel/main.c:kmain`（三件套的接收点）、`minix3/minix/kernel/arch/i386/pre_init.c:pre_init`（暂存 `kinfo`）、`minix3/minix/kernel/arch/i386/pre_init.c:get_parameters`（`cbi->kmess = &kmess`）、`minix3/minix/include/minix/param.h`（`kinfo_t` 形状，路径引用）、`minix3/minix/kernel/table.c:image`（`image[]` 定义）。
- 教学要点：`kinfo_t`/`kmessages` 各给一个“为什么暂存副本不能当最终全局”的概念问题，`image[]` 改问“为什么内核自带表不是 loader 载荷”，但不展开失败对照；复制失误的破坏形态与判据留给 §1.2；本节只写“谁产生/谁消费/在哪个窗口内可用”的字段事实。窗口边界：`kinfo_t`/`kmessages` 的源是 `pre_init` 的 `.unpaged_bss` 暂存，复制到 `.usermapped` 最终副本前可用；`image[]` 是内核自带表，无这一窗口；`memmap` 只按 `memmap`/`mmap_size` 的字段事实描述，不额外声称区间类型分类。

### 1.2 四条不变量

- 讲什么：I1 复制先于使用（`local_cbi` 是 `pre_init` 的 `.unpaged_bss` 暂存 `kinfo`，全局 `kinfo` 是 `.usermapped` 最终副本；`kmessages` 也须从 `.unpaged_bss` 暂存复制到 `.usermapped` 全局 `kmess`，两者都不能把暂存当最终全局）；I2 形状一致（`image[]` 是 kernel 自带 `struct boot_image` 数组，`kinfo.boot_procs` 与它元素类型相同，`sizeof(kinfo.boot_procs)==sizeof(image)`；`kmain` 用它覆盖全局 `kinfo.boot_procs`（复制来的零值；唯一来源是 `minix3/minix/kernel/table.c:image`，不是 loader 载荷））；I3 下游顺序（`cstart` 在复制之后、下游进程初始化之前；`cstart` 内部归 03，符号落点见 §2.1）；I4 缺省有来源（`board` 键由生产侧 `pre_init` 在交接前写入；`kmain` 调用的 `get_board_id_by_name` 只把未知的非空名字映射为 0）。I1–I4 编号与语义以本节为准；这些 C 符号的语义见 §2.1。
- 学会什么：能用四条判据判断一次交接是否成立，并说出每条不变量的破坏形态：使用未复制的 `kinfo`/`kmess` 暂存指针、`boot_procs` 与 `image` 尺寸不等、`cstart` 在复制前运行、缺省没有生产侧来源或未知非空 `board` 名被映射为 0 当板号；键缺失时 `env_get` 返回 NULL 可穿过 `kmain` 进入无守卫 `strncmp`（机制与代码落点见 §2.1）。
- 代码锚点：`minix3/minix/kernel/main.c:kmain`（I1/I2/I3/I4 的接收侧判据）、`minix3/minix/include/minix/board.h:get_board_id_by_name`（名字→板号）、`minix3/minix/kernel/main.c:cstart`（仅作下游边界）。
- 教学要点：每条给名称＋判据＋破坏形态；I1 的正反只做概念反例，具体失败对照 Ch3；I3 的符号落点留给 §2.1；缺省来源由生产侧 `pre_init` 在交接前写入（见 §2.2 的 `pre_init`/`get_parameters` 锚点）；§1.2 只点名 I4 的 NULL 穿透失败形态，不展开 `env_get` 的完整 NULL 链（代码落点见 §2.1）。

### 1.3 三架构对照

- 三架构: §1.3 x86_64/aarch64/riscv64（CPU）× UEFI/U-Boot/直核（引导面）——三条生产链 + 两条直核辅助面收敛到同一 `kinfo_t` 接收形状（实现各异、语义同一）。
- 讲什么：按上行契约展开五条路径的分组与名字：三条生产链是 x86_64 UEFI、aarch64 UEFI、riscv64 U-Boot shim；两条直核辅助面是 riscv64 `bootface`、aarch64 `bootface_a64`（QEMU `-kernel` 覆盖测试用，不与生产链等量齐观）。按引导面分组（UEFI 面含前两条，U-Boot 面含 shim，直核面含后两条），名字就地列出；设计章 §3 的接线状态表与发送侧（当前 §3.1.1/§3.6）是同路径的接线/发送侧出处，不重新定义。
- 学会什么：能逐条说出三条生产链与两条辅助面的名字、CPU 架构、引导面与共同接收形状，并能说明“实现各异、语义同一”；不把引导面误当成 CPU 架构。
- 代码锚点：C 接收锚点：`minix3/minix/kernel/main.c:kmain`（C 侧共同接收点）。命名出处（Ch3/设计侧，非 C fact）：`os/boot-shim/src/main.rs:main`（x86_64/aarch64 共用 UEFI shim 入口，命名出处）、`os/boot-shim/src/uboot_main.rs:uboot_main`（riscv64 U-Boot shim）、`os/kernel-image/src/bootface.rs:bootface`（riscv64 直核辅助面）、`os/kernel-image/src/bootface_a64.rs:bootface_a64`（aarch64 直核辅助面）；不改写 C fact。
- 教学要点：一张五行表（三条生产链 + 两条辅助面 / CPU 架构 / 引导面 / C 侧接收形状（`kmain` 的 `kinfo_t`；`boot_procs` 元素类型为 `boot_image`））；三条是主计数、两条是辅助面，三面是引导面分组，CPU 架构另列，不把两个“三”混成一个计数。再用一句说清“实现各异”：UEFI 面从固件配置表取件，U-Boot 面从设备树/引导参数取件，直核面无加载器、由自举代码直接布置交接块；“shim”是 U-Boot 面的引导适配层，具体机制归 Ch3；“语义同一”的落句是表第 4 列——三条生产链与两条辅助面共用同一接收形状。Rust 类型/字段标识符（`KernelInfo`/`BootReport`）归 Ch3，Ch1 不提前引入。（写作约束：本篇五个名字为教学命名，最终身份与数量以 Ch3 依据 fact/design 锚定；不是 minix3 C fact，C 侧只证明 `kmain` 的接收形状；构建目标归属只作证据边界。）

### 1.4 章末掌握物

- 讲什么：一张三层分组、逐项一行的自检表：接收对象 3 行、不变量 4 行、生产/辅助路径 5 行，末行“缺项”汇总；表前给总纲“五条路径（三生产链 + 两辅助面）共用 §1.3 的同一接收形状，故 I1–I4 对每条路径同一适用”；五条路径已在 §1.3 定义，读者可在 Ch1 内独立完成。
- 学会什么：能独立完成自检表，并指出缺哪一项时对应对象/不变量/路径收敛不成立。
- 代码锚点：无（理论章总结）。
- 教学要点：自检表在 Ch1 内闭合；Ch2 只兑现接收代码，不补定义；表的每一行必须能回指 §1.1–§1.3 的对应小节；末行写 `缺项：<缺失的对象/不变量/路径行名；无则写“无”>`（元信息，不回指小节）。三问的回收点：§1.1 回收“带什么”，§1.2 的 I1 回收“何时带”、I2 回收“带成什么形状”；I3 把“何时带”延伸到下游边界，I4 补齐“带什么/带成什么形状”的来源完整性（缺省从何而来）。三问只做开场，I1–I4 是完整判据。

## Ch2 大纲（C 实现）

### 2.0 接收点：kmain 的第一段

- 讲什么：这一段兑现 I1。`kmain` 的签名 `kinfo_t *local_cbi`；入口 `memcpy(&kinfo, local_cbi, sizeof(kinfo))` 与 `memcpy(&kmess, kinfo.kmess, sizeof(kmess))`；`local_cbi` 是 `pre_init` 的 `.unpaged_bss` 暂存 `kinfo`，两次复制的目标是 `.usermapped` 最终 `kinfo`/`kmess`；为什么先复制再使用，而不是把暂存当最终全局。
- 学会什么：能在代码里指出两次复制的位置，并说明它们分别保护哪类载荷。
- 代码锚点：`minix3/minix/kernel/main.c:kmain`（两次 `memcpy`）。
- 教学要点：贴这两段代码并逐行标注“源/目标/长度”；不逐行翻译整个 `kmain`。失败形态只到“缺哪条不变量、坏在哪类数据”：跳过第一次 `memcpy`，全局 `kinfo` 不含 `pre_init` 暂存数据；不得把 `local_cbi` 当最终全局。漏第二次 `memcpy`，全局 `kmess` 缺诊断缓冲。设计取舍对照在 Ch3。

### 2.1 缺省来源、形状与顺序

- 讲什么：承接 §2.0 两次复制完成后，本节只处理 I4/I2/I3，按 I4→I2→I3 顺序展开（与教学要点一致）：
  - I4（缺省来源/板号）：`env_get(BOARDVARNAME)` 从 `kinfo.param_buf` 取键，键缺失时返回 NULL（`get_value` 末尾），`kmain` 不做 NULL 检查，直接把返回值交给 `get_board_id_by_name`（`board.h` 的 `strncmp` 无 NULL 守卫）；`board` 键的缺省由生产侧 `pre_init` 在交接前写入（fact F2）。`get_board_id_by_name` 只把不认识的非空名字映射为 0。边界注记：i386/ARM 的具体分支差异不在本篇展开；ARM 短名缺失或查表为 0 时的故障链见 fact#F2，本节只标注不进入正常交接，不展开分支。
  - I2（形状一致）：`assert(sizeof(kinfo.boot_procs)==sizeof(image))` 与 `memcpy(kinfo.boot_procs, image, sizeof(kinfo.boot_procs))`。
  - I3（顺序）：`cstart` 在复制之后、`BKL_LOCK`/`proc_init` 之前（`cstart` 内部归 03，`BKL_LOCK`/`proc_init` 仅作下游边界标记，内部归 03/进程管理篇，不在本篇展开）。
- 学会什么：能解释 I2/I3/I4 在代码里的落点，并指出顺序颠倒、缺省没有生产侧来源或未知非空 board 名被映射为 0 当板号会破坏哪条不变量；能说明键缺失时 NULL 会穿过 `kmain` 进入无守卫的 `strncmp`。
- 代码锚点：`minix3/minix/kernel/main.c:kmain`（`assert`/`boot_procs` 复制、`env_get(BOARDVARNAME)` 与调用顺序）、`minix3/minix/kernel/main.c:get_value`（键缺失返回 NULL）、`minix3/minix/include/minix/board.h:get_board_id_by_name`（名字→板号）、`minix3/minix/kernel/main.c:cstart`（仅下游边界）。
- 教学要点：承接 §2.0 已完成的两次复制后，按“I4 板号映射 → I2 断言与 `boot_procs` 覆盖 → I3 `cstart` 边界”展开（不重贴 §2.0 的两次 `memcpy`）；贴四处节选：`assert`/`memcpy(kinfo.boot_procs, image, ...)` 各一行、`get_value` 的 `return(NULL)`、`get_board_id_by_name` 的 `strncmp`，每处配一行结论。再用一句失败边界收束 ARM 异常链（见 fact#F2，细节不入正文）。`env_get` 在此处首次完整展开：它从 `kinfo.param_buf` 取键，NULL 返回说明缺省为何必须由生产侧 `pre_init` 在交接前补齐；`cstart` 内部的键展开归 03。失败形态粒度同 §2.0（只到“缺哪条不变量、坏在哪类数据”，设计取舍归 Ch3）：`sizeof` 不等导致 `boot_procs` 越界/截断；`cstart` 先于复制运行读到不含引导器数据的 `kinfo`；缺省没有生产侧来源，或未知非空 board 名被映射为 0 当板号；键缺失时 NULL 穿过 `kmain` 进入无守卫的 `strncmp`。

### 2.2 构造侧与接收侧共同字段

- 讲什么：§2.0–§2.1 已给 I1/I2/I4 的代码落点，本节补齐“哪些 `kinfo_t` 字段承载这些判据/记账”的逐字段映射，供逐项核对。
  - 构造侧（写入暂存与记账）：`pre_init` → `get_parameters` 把 multiboot 参数与内存信息写入暂存 `kinfo_t`；`add_memmap` 追加区间、`cut_memmap` 裁掉内核与模块占用区间并更新 `memmap`/`mmap_size`；同一函数填 `bootstrap_start`/`bootstrap_len`，并由 `_kern_size` 与 `bootstrap_len` 计算 `kernel_allocated_bytes`。这些记账字段随暂存 `kinfo` 整体复制进入 `.usermapped` 最终副本（I1），本篇只核对生产与交接存在，不展开消费。
  - 接收侧（字段如何投影 I1/I2/I4）：五条路径（三条生产链 + 两条辅助面，§1.3 已定义）在 C 侧的接收形状同一。与 I1–I4 相关的字段：`mbi`、`memmap`/`mmap_size`、`module_list`（I1 整体复制）、`boot_procs`（I2，由 kernel `image[]` 覆盖全局 `kinfo.boot_procs`）、`kmessages`（I1 字段复制，消息缓冲区回指 §2.0 第二次 `memcpy`）、`param_buf`（I1 搬运，`BOARDVARNAME` 子行见 §2.1 的 I4 落点）；I3 是调用顺序判据，不落字段。
- 学会什么：能说明 `get_parameters` 如何构造 memmap/引导记账字段，并能把五条路径的共同接收字段清单与 §1.2 的 I1/I2/I4 字段投影对应起来；不要求逐路径映射，也不重复 §1.3 的路径枚举。
- 代码锚点：`minix3/minix/kernel/arch/i386/pre_init.c:pre_init`（构造入口）、`minix3/minix/kernel/arch/i386/pre_init.c:get_parameters`（multiboot 参数与 memmap/记账）、`minix3/minix/kernel/arch/i386/pg_utils.c:add_memmap`（追加区间）、`minix3/minix/kernel/arch/i386/pg_utils.c:cut_memmap`（裁剪保留区）、`minix3/minix/kernel/main.c:kmain`（共同字段的接收点）、`minix3/minix/include/minix/param.h`（字段清单）。
- 教学要点：本节只回答哪些字段承载 I1/I2/I4 及构造侧记账。本节将构造侧与接收侧并列，是为了让读者在同一张字段表里看到“写入暂存”到“I1 复制”的连续链路；盲重建时不得把构造侧拆成独立小节而丢失 I1 复制语境。一张“`kinfo_t` 字段/构造或接收/对应判据/缺项后果”表（不列路径构造细节）；每行必须回指 I1/I2/I4 中至少一条：`mbi`/`memmap`/`module_list` 回指 I1（构造后随 `kinfo` 整体复制），`bootstrap_start`/`bootstrap_len`/`kernel_allocated_bytes` 回指构造侧记账与 I1 复制，`kmessages` 字段回指 I1、消息缓冲区回指 §2.0 的第二次 `memcpy`，`boot_procs` 回指 I2，`param_buf` 的搬运回指 I1、其中 `BOARDVARNAME` 子行只写“见 §2.1 的 I4 落点”；I3 不列表；五条路径的名字与分组只在 §1.3 出现，本节不重列表。表题注明“与 I1–I4 及本篇构造侧记账相关的字段，不是全集”；未列字段按 scope 排除范围分派（`kmain` 尾段 bootstrap 回收归 08、`image[]` 17 项/boot 循环 12 动作归 06、链接布局/ELF/高半归 02、`cstart` 内部与 env 键填充归 03）；`cstart` 内部 `env_get` 键（如 `VERBOSEBOOTVARNAME`）属 03 篇，I4 的 `BOARDVARNAME` 符号链不在本节重复。正文只写锚点、不出现 F 编号。失败形态粒度同 §2.0：`memmap`/记账字段未正确写入或裁剪时，错误字段仍会随暂存 `kinfo` 被 I1 整体复制，接收侧拿到结构完整但语义错误的内存视图；字段缺项后果与字段表“缺项后果”列一一对应。

### 2.3 章末掌握物

- 讲什么：一张“步骤 / 对应不变量 / 出处节”索引表（`memcpy(&kinfo, local_cbi, sizeof(kinfo))`、`memcpy(&kmess, kinfo.kmess, sizeof(kmess))`、`sizeof` 断言、`boot_procs` 复制、`cstart` 边界、I4 映射）；索引只指回 §2.0–§2.1，不重述代码事实；字段清单见 §2.2，概念自检表见 §1.4，三者不互相重复。
- 学会什么：能用清单核对 Ch2 的四条不变量落点，并说出缺项对应哪条不变量。
- 代码锚点：`minix3/minix/kernel/main.c:kmain`（清单对应的接收契约）。
- 教学要点：清单与 §1.4 的自检表分列“概念层/代码层”；失败边界同 §2.0–§2.1（字段缺项见 §2.2）。

## 审查

大纲必须过 instructional-outline + editor-outline + reader-b 三份 3/3；
`INPUT-SHA256` 等于大纲 sha。冻结后正文据以撰写。

## Ch3（不在本篇）

失败对照在 Ch3 设计章；本大纲只写 Ch1&&Ch2，Ch1/Ch2 只做概念反例。
