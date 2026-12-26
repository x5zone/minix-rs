# 02-higher-half-kernel — Ch3&&Ch4 大纲

## 本质 / 大纲原则

Rust 侧把 C 的镜像布局、映射与进入高半语义重表达为“按装载地址摆放 + 自建 ELF 解析 + 派生栈顶 + 自举根五步映射 + 成对跳转”，三架构入口各异，但共同守住同一组不变量 J1–J4：J1 落 §3.1，J2 落 §3.3/§3.5，J3/J4 落 §3.6/§3.7/§3.8；Ch4 只讲实现与 C 对照。

三架构: Ch4 §4.3/§4.4 对照 x86_64、aarch64、riscv64 的建根与成对跳转（实现各异、语义同一）。

## 构件声明

| Ch | 章首第一句 | 小结 | 术语候选 | 失败对照 |
|---|---|---|---|---|
| Ch3 | Ch3 把内核镜像的链接布局、自举映射与进入高半转成 Rust 设计决策，关键决策都给出保留或重设计的理由与失败对照。 | 需要 —— M-1–M-11 的取舍为 Ch4 实现提供总纲（§3.1–§3.8 逐节回收，其中 M-7–M-11 见 §3.6/§3.7/§3.8）。 | 装载地址 LMA：区分 VMA 与 LMA 才能读 AT()；自举根：开分页前建立的根页表，是 J3 五步映射的落点；成对跳转：换栈与跳 kmain 必须同时成立，否则返回地址留旧栈或 SP 落低半；跨距收口：2 MiB 对齐使大页阶梯与栈顶对齐成立 | §3.1/§3.2/§3.3/§3.5/§3.6–3.8 各节内联，J2 集中在 §3.5 |
| Ch4 | Ch4 沿 Ch3 决策落到实现，逐层重建从装载到 kmain 的控制流，最后回到 C 的启动顺序做对照。 | 需要 —— 把 J1–J4 落到实现顺序与三架构差异（§4.5/4.6 回收）。 | AT()：装载地址与 VMA 的偏移表达式，是读 `.ld` 装载地址的前提；开分页：映射先于 enable（Step 1 建窗口、Step 3 打开），顺序错则取指 fault；kmain_verify：入口 SP/PC/FP 检查，是入口契约的唯一验证点；C 对照：同一语义在三架构与 C 中的落点，用于核对语义同一 | 无（失败对照归 Ch3 设计章） |

## Ch3 大纲（Rust 设计决策）

（本章覆盖 M-1–M-11；§3.4 为大页能力落点，M-5 归此。）

### 3.1 链接脚本三种形态

- 讲什么：按三份脚本各列一类（aarch64 与 riscv64 在 VMA/AT() 形态上相同，仅基址常量不同）：`x86_64.ld` 首段 VMA 含物理基址；`aarch64.ld` 与 `riscv64.ld` 的 VMA 不含物理基址。保留 `AT()`（M-1）：装载器按 `p_paddr` 写入，删 `AT()` 会把段体写到 VMA；具体 `AT()` 算式归 §4.1。三形态不合并为一份模板（M-2）：合并模板 + `build.rs --defsym` 会新增生成层并须同步 `check-layout` 预期表与链接脚本测试，故保留三份明文脚本。失败形态：LMA 责任判错会让段体落到 VMA 或错误物理地址（J1）。
- 学会什么：能判断某形态由谁负责 LMA，并说出三份脚本在 VMA/AT() 形态与基址常量上的差异。
- 代码锚点：`os/kernel-image/x86_64.ld:KERNEL_HIGH_BASE`、`os/kernel-image/aarch64.ld:KERNEL_PHYS_BASE`、`os/kernel-image/riscv64.ld:KERNEL_PHYS_BASE`
- 教学要点：先给分类标准再列三形态；J1 的落点。

### 3.2 ELF 解析器自建

- 讲什么：决策理由只有两条：输入字节无对齐保证；错误变体可测。M-3 档位为 `[ARCH: ELF 段过滤不继承 C 的 PF_W/PF_X 过滤，所有 PT_LOAD 均装载]`：C 的 `loadfile` 跳过 `(p_flags & (PF_W|PF_X)) == 0` 的段，三份 `.ld` 的 `.rodata` 是独立 PF_R-only 段，必须装载；`PT_LOAD` 遍历与摆放细节归 §4.2。失败形态：把未对齐字节当结构体直接解引用会 UB，解析器必须用字节切片并返回错误。
- 学会什么：能说出自建解析器的边界（无对齐保证、错误变体可测）并指出解析入口归属。
- 代码锚点：`os/libs/minix-elf/src/lib.rs:segment_iter`、`os/libs/minix-elf/src/lib.rs:parse_ehdr`、`os/boot-shim/src/loader.rs:load_segments_into_phys_memory`
- 教学要点：先讲动机再讲边界；解析器本体与消费方分开。

### 3.3 栈顶派生

- 讲什么：进入 kmain 的栈顶改由 `kern_virt_base + kern_size` 派生（M-4：符号值随镜像形态变、测试载体没有符号）；跨距不 2 MiB 对齐会触发 `NoKernelPageSize`。引导栈须在 `.bss` 尾（`kernel_boot_stack_top == __bss_end`），否则会覆盖内核数据并造成映射错位（§3.5 展开，J2）。
- 学会什么：能推导栈顶并说明为何不能只依赖符号值。
- 代码锚点：`os/libs/minix-boot/src/kernel_info.rs:derive_kern_stack_top`、`os/kernel-image/x86_64.ld:kernel_boot_stack_top`
- 教学要点：先推公式，再用未对齐反例说明 2 MiB 收口。

### 3.4 大页能力与 HugePages

- 讲什么：大页是可选能力，策略与机制分离；`split_huge` 也归 `HugePages`，大页机制只放在 `HugePages` 一个 trait。
- 学会什么：能说明为何 `split_huge` 也归 `HugePages`，并区分基础分页与可选大页能力。
- 代码锚点：`os/arch/src/arch/paging_ext.rs:HugePages`
- 教学要点：先给「能力 vs 基础分页」的边界。

### 3.5 跨距收口与 ASSERT

- 讲什么：Rust 镜像跨距按 2 MiB 收口，跨度字面量以 `KERN_SIZE` 为准，三份 `.ld` 的 ASSERT 为链接期上界兜底；失败形态是栈不落 `.bss` 尾、跨距不 2 MiB 对齐（`NoKernelPageSize` 或映射错位，J2）。
- 学会什么：能说明 2 MiB 收口与链接期 ASSERT 各自兜住什么。
- 代码锚点：`os/kernel-image/aarch64.ld:__image_end`、`os/kernel-image/riscv64.ld:__image_end`
- 教学要点：先推公式，再用未对齐反例说明收口。

### 3.6/3.7/3.8 映射与跳转契约

- 讲什么：自举根与映射按 J3 五步：Step1 恒等窗口、Step2 内核高半、Step2b 仅 aarch64（把设备 MMIO 窗口映射到内核高半）、Step2c 把设备窗口装入自举根、Step3 enable；M-10 分配器 `resume` 换手（跨镜像续游标、不重发页，单一 `init` 会断游标）；M-11 Step 1 窗口与 PDE 标志 [ARCH: boot 最小恒等窗口；跨镜像通路不再铺低 4 GiB] [ARCH: Step 1 supervisor-only、仅设备窗口 DEVICE；不继承 C 的 USER/PWT/PCD]（C 的全铺 + USER/PWT/PCD 为否决备选：掩盖野访问且无收益）；跳转按 J4 换栈与跳 kmain 成对，并收敛到 `HigherHalf` trait 的单一契约落点（`jump_to_kmain -> !`，不返回）。
- 学会什么：能说明 J3/J4 如何落地，并指出失败形态：J3 开分页后取指 fault，J4 返回地址留旧栈或 SP 落低半；M-10：说明为何必须用 `resume` 单一入口（单一 `init` 会断跨镜像游标）；M-11：说明 Step 1 只铺登记窗口与 supervisor-only/仅设备窗口 DEVICE 的偏离；J4 的不返回由 `HigherHalf` trait 的 `jump_to_kmain -> !` 表达。
- 代码锚点：`os/kernel/src/lib.rs:build_bootstrap_root_and_enable`、`os/kernel/src/boot_alloc.rs:BootAlloc`、`os/kernel/src/boot/higher_half.rs:HigherHalf`
- 教学要点：按五步讲顺序约束与对应失败；M-5/M-10/M-11 各有落点（M-10 检查 `resume` 单一入口与续游标，M-11 检查窗口范围与 PDE 标志），M-8 检查 `HigherHalf` 单一契约与 `-> !`；三架构差异留 §4.3/4.4。

## Ch4 大纲（实现详解）

### 4.1/4.2 脚本落地与 ELF 摆放

- 讲什么：三份 `.ld` 的 `AT()` 写法（x86_64 减 `KERNEL_HIGH_BASE`；aarch64/riscv64 减 `KERNEL_VIRT_BASE` 加 `KERNEL_PHYS_BASE`）；ELF 解析与摆放把链接符号对应到运行时读值，例如 `kernel_boot_stack_top == __bss_end`、`KERN_SIZE` 与 `__image_end` 的 ASSERT 上界；段过滤对照：Rust 的 `segment_iter` 对所有 `PT_LOAD` 无条件产出，C 的 `loadfile` 跳过 `(p_flags & (PF_W|PF_X)) == 0` 的段（`[ARCH: ELF 段过滤不继承 C 的 PF_W/PF_X 过滤，所有 PT_LOAD 均装载]`，三份 `.ld` 的 `.rodata` 是独立 PF_R-only 段，必须装载）。
- 学会什么：能把 2–3 个链接符号对应到运行时读值，写出三份脚本的 `AT()` 算式，并说出段过滤的 C/Rust 偏离。
- 代码锚点：`os/boot-shim/src/loader.rs:compute_kernel_layout`、`os/boot-shim/src/loader.rs:load_segments_into_phys_memory`、`os/kernel-image/x86_64.ld:KERNEL_HIGH_BASE`、`os/kernel-image/aarch64.ld:KERNEL_VIRT_BASE`、`os/kernel-image/x86_64.ld:kernel_boot_stack_top`
- 教学要点：按装载路径分记，不堆机制细节；符号对账的判据见本节，失败形态归 §3.5。

### 4.3/4.4 建根与成对跳转

- 讲什么：三架构 `HigherHalf` 落地：换栈与跳 kmain 成对，QEMU 测试载体的 `kmain_verify` 验证入口 SP/PC/FP；resume 路径不重建活动根：记录已有根、登记分配器、落 KernelInfo、在活动根上补 Direct Map，最后换栈跳 kmain。
- 学会什么：能重建三架构从低地址/高半入口到 kmain 的控制流。
- 代码锚点：`os/kernel/src/lib.rs:resume_additive`、`os/kernel/src/lib.rs:arch_boot_resume_v1`、`os/kernel/src/arch/x86_64/higher_half.rs:jump_to_kmain`、`os/kernel/src/lib.rs:kmain_verify`
- 教学要点：先讲共同语义再讲架构差异；顺序约束与失败形态见 §3.6/3.7/3.8。

### 4.5/4.6 完整路径与 C 对照

- 讲什么：按阶段列路径：装载→建根→开分页→换栈跳转→kmain；C 对照给语义点：`head.S` `multiboot_init` 的第二跳、`pre_init` 的映射先于开分页。C 侧顺序为 `multiboot_init`→`pre_init`→`kmain`，映射先于开分页。
- 学会什么：能点明三架构实现各异、语义同一，并列出 J1–J4 作为“同一”的语义清单。
- 代码锚点：`minix3/minix/kernel/arch/i386/head.S:multiboot_init`、`minix3/minix/kernel/arch/i386/pre_init.c:pre_init`
- 教学要点：对照表按阶段（装载→建根→开分页→换栈跳转→kmain）行、三架构与 C 列，J1–J4 标在对应格；机制细节回指 §4.1–§4.4。
