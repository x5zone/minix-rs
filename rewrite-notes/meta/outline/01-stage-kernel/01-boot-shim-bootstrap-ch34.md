# 01-boot-shim-bootstrap — Ch3&&Ch4 大纲

> 术语口径：启动路径写“通路”，连接关系写“衔接”；设计编号口径：D-I1–D-I4、P-1–P-9（含 P-6-A/P-6-B）。

## 本质 / 大纲原则

01 的职责不是“传地址”，而是把引导侧一次性、来源可追、随时会失效的输入，收敛成接收侧可校验、可追溯、与发送方生命周期解耦的静态快照：跨镜像通路先收敛成固定宽度的 `BootHandoffV1` wire，直核通路先收敛成借用视图 `BootReport<'_>`，接收侧再统一落进内核 `.bss` 的 `KernelInfo`。类型边界是：`BootStorage` 才是字段私有、每族 `fill_*` 只接受一次调用的所有者类型；`KernelInfo` 是字段全 `pub`、由接收侧直接构造的公开快照，不存在“唯一构造函数”。

编号契约：本大纲的 D-I1–D-I4 是设计侧交接不变量（D-I1 值可跨镜像、D-I2 来源可追溯、D-I3 所有权明确、D-I4 校验先于消费）；正文 §1.2 的 I1–I4 是接收侧交接不变量（复制先于使用、形状一致、下游顺序、缺省有来源）。两组同号不同义，引用必须带文档限定，不把本大纲的 D-I2/D-I3/D-I4 直接写进正文 Ch1&&Ch2。

## 构件声明

| Ch | 章首第一句（≤2 句角色） | 小结 | 术语候选（≤4，词：为何） | 失败对照 |
|----|----------------------|------|----------------------|---------|
| Ch3 | 设计章回答“为什么是这四个类型、这套所有权与这条校验链”，而不是复述接收代码。 | 需要 —— P-1–P-9（含 P-6-A/P-6-B，P-9 为模块长度裁剪）的决策与失败对照是 Ch4 实现与后续章审查的输入，Ch4 不重述理由；小结落点见 §3.8 教学要点。 | `BootReport`：发送侧借用视图，接住“借用不跨构造”；`BootHandoffV1`：固定宽度 wire，接住“值可跨镜像”；`BootStorage`：私有字段与一次性提交的所有者；门链：按序分层而非互斥的校验组合。 | §3.8（四类反例） |
| Ch4 | 实现章回答 Ch3 的类型承诺如何落到具体代码：每条启动路径在哪里发送、每份数据落在哪个 `.bss` 区、接收侧又在哪里重建。 | 需要 —— 五条发送侧各有自己的取件、交接与异常出口：UEFI 见 §4.2；U-Boot shim 为 `prepare_boot` → arena（无 EBS，交付前 `audit_source_coverage`）；两条直核辅助面为 `run_self_boot`（DTB 解析与填表）→ `arch_boot`（发布）→ `arch_boot_finish`（公共尾与失败出口）；六个 `.bss` 落地区与两段接收构造是正文 Ch4 的收束结论，Ch5/Ch6 不重述机制；小结落点见 §4.9 教学要点。 | 落地区：`land_and_store` 深拷贝进的六个 `.bss` store；arena：跨镜像通路一次性交接区；换手：bump 游标从 init 到 resume 的续接；`'static` 切片：接收侧最终快照的背衬。 | 无（失败对照只在 Ch3 设计章） |

## Ch3 大纲（设计决策）

本章决策覆盖 P-1–P-9（含 P-6-A/P-6-B）；落点：P-1 见 §3.2.1/§3.4，P-2 见 §3.3，P-3/P-4 见 §3.3，P-5 见 §3.2.1，P-6 见 §3.6，P-6-A 见 §3.5，P-6-B 见 §3.3，P-7 见 §3.2.1，P-8 见 §3.2.2，P-9 见 §3.2.1/§4.3。四个类型不合并的理由见 §3.2.1：`BootReport` 尚未宣称 RAM 权威，`KernelInfo` 在构造时绑定 `authority`。

### 3.1 协议换代

- 讲什么：01 的语义边界：从固件/引导器手里接过一次性的字节与标量，收敛成跨镜像通路的 `BootHandoffV1` wire 或直核通路的 `BootReport<'_>`，交给 02 做镜像解释、映射与进入。项目启动链从 Multiboot 换到 UEFI/U-Boot/直核三类引导面（三类引导面、五条路径见 §3.6），但 `minix3` 的 i386 C 启动路径仍是 Multiboot（earm 走 bootargs）——这里只说项目侧换代，不改写 C 事实。架构层（UEFI 服务、U-Boot 文件表、OpenSBI）与通用层（`minix-boot` 的 `BootStorage`、wire 编解码、校验）的分工是本节的落点。
- 学会什么：能说明“为什么固件机制不能进入通用层”，并能指出 01 的语义边界止于 wire/`BootReport`，02 才开始解释与映射；能说出 i386 C 路径的 Multiboot 与本篇协议换代的边界，并知道 earm 走 bootargs。
- 代码锚点：`minix3/minix/kernel/arch/i386/head.S`（Multiboot 入口）、`minix3/minix/kernel/arch/earm/pre_init.c:get_parameters`（bootargs）、`os/libs/minix-boot/src/handoff_v1.rs:BootHandoffV1`（wire 形状）、`os/libs/minix-boot/src/boot_storage.rs:BootReport`（发送视图）。
- 教学要点：先给“接过来的是什么、交给谁”两问，再讲分工；用一句“i386 C 路径仍是 Multiboot、earm 走 bootargs”钉住边界，不把项目换代写成 C 侧事实。

### 3.2 按值交接、字段台账与参数表

#### 3.2.1 类型分工与字段台账

- 讲什么：本节分三段：先定名四条设计不变量并给四类型角色分工，再给类型嵌套与字段台账，最后只点名 P-7/P-9 的收窄（P-9 细节见 §4.3）。四条设计不变量：D-I1 值可跨镜像、D-I2 来源可追溯、D-I3 所有权明确、D-I4 校验先于消费；后文按此名引用。四个类型：`KernelInfo` 是接收侧公开快照（字段全 `pub`，由接收侧从已落盘的切片构造：跨镜像由 wire 解码，直核由 `BootReport` 深拷贝；成对校验随后在消费前跑）；`BootStorage` 是字段私有、每族 `fill_*` 只接受一次调用、`report()` 只暴露已提交前缀的所有者（UEFI 来源记录例外：分类器直写 wire source 分区，接收侧解码落 `.bss`，不经 `BootStorage`）；`BootReport<'_>` 是发送侧借用视图；`BootHandoffV1` 是固定宽度 wire。类型嵌套是 `KernelInfo { report: BootReport<'static>, authority }`：九个交接字段（见 `BootReport` 定义）只存一份；`BootReport` 尚未宣称 RAM 权威，`KernelInfo` 在构造时绑定 `authority`，合并会让 `authority_has_source_record` 退化成自洽检查；authority 来源见 §3.3，门链见 §3.7。字段台账：C `kinfo_t` 的每个字段去哪（进 wire 标量/分区、进 `BootStorage`、只留接收侧或退场）。内核位置记录是 `kern_virt_base`/`kern_phys_base`/`kern_size` 三个标量，`entry_point` 只用于 ELF 校验、不进交接载荷。按 P-7，`GET_KINFO` 只保留五个有 Rust 读者字段（`user_sp`/`nr_procs`/`nr_tasks`/`release`/`version`）与一个 4 B `_padding` 尾部对齐填充（保证零值，共 32 B；`user_sp` 固定为 `USER_STACK_TOP`）。按 P-9，模块记录长度只按 `BootModule.len` 的裁剪值记账，细节见 §4.3。逐字段去向：`param_buf`→GET_MONPARAMS、模块位置/名字→GET_IMAGE、`kmessages`→GET_KMESSAGES；`memmap` 经 wire 分区进 `MEMMAP_REGION_STORE`，接收侧仍供 `vm_handoff` 使用，`bootstrap_*` 退场，台账逐项写明。
- 学会什么：拿到一个新字段，能用三分类判断它该进 wire、进 `BootStorage`、还是留第三类；能说明 `BootReport` 与 `KernelInfo` 为何不合并；能说出三个内核位置标量与 `entry_point` 的归属；能说出 P-7 保留的五个字段、4 B `_padding` 与 P-9 的记账口径（裁剪细节见 §4.3）。
- 代码锚点：`minix3/minix/include/minix/param.h:kinfo_t`、`os/libs/minix-boot/src/kernel_info.rs:KernelInfo`、`os/libs/minix-boot/src/boot_storage.rs:BootStorage`、`os/libs/minix-boot/src/handoff_v1.rs:BootHandoffV1`、`os/boot-shim/src/loader.rs:load_boot_modules_into`、`os/libs/minix-types/src/types/kinfo.rs:KinfoStruct`、`os/kernel/src/misc.rs:getinfo_kinfo`、`os/kernel/src/misc.rs:getinfo_image`、`os/kernel/src/misc.rs:getinfo_mon_params`、`os/kernel/src/kmess.rs:copy_snapshot_to_caller`、`os/kernel/src/vm_handoff.rs:build_vm_handoff`、`os/libs/minix-types/src/types/kerninfo.rs:MinixKerninfo`。`GET_KINFO` 的 `KinfoStruct` 是 32 B 载荷，`MinixKerninfo` 是共享页 88 B ABI，两者不可混称。
- 教学要点：先用反例“把 `KernelInfo` 当唯一构造入口”纠正，再给台账三列（字段/交接载体/理由）；用户态读取接口单列一段，不混入交接载体；不把 P-5 的私有字段说成 `KernelInfo` 的属性；P-7 的收窄与 P-8 的十条分歧分别落进台账与 §3.2.2 对照表。

#### 3.2.2 参数表语义规约化：十条可观察分歧

- 讲什么：`normalize_param_buf` 的规约规则（按 NUL/ASCII 空白分词、逐条要求可打印 ASCII 的 `key=value`、拒绝非 ASCII/无等号/空键/内部键、整条丢弃）；与 C `mb_set_param` 的十处可观察分歧逐条列出（分词、重复键、删除语义、`ARCH`/`BOARD` 生成、`cttyline`/`cttybaud` 去专用字段、空键（C 接受 `=value`，Rust 拒绝）、前导空白、非 ASCII、键大小写、越界截断），每条给 C 行为、Rust 行为与 `GET_MONPARAMS` 上的可观察结果；`cttyline`/`cttybaud` 的可观察面是 C 另写 `kinfo` 专用字段，两侧 `GET_MONPARAMS` 字节相同。UEFI 与 DTB 两源共用同一规约。
- 学会什么：能指出主表十条在 `GET_MONPARAMS` 上的可观察差异，并说明 `cttyline`/`cttybaud` 两侧字节相同、差异在 `kinfo` 专用字段；能说明两源共用 `normalize_param_buf`，不会因来源不同而分叉。
- 代码锚点：`os/libs/minix-boot/src/boot_params.rs:normalize_param_buf`、`minix3/minix/kernel/arch/i386/pre_init.c:mb_set_param`。
- 教学要点：先给规约规则，再给十条对照表；不把 C 的边写边删语义带进 Rust。

### 3.3 两张内存表与来源记录

- 讲什么：本节分两条主线：两张表的语义，以及来源/权威。先说差异：`KernelInfo` 的 `report.memmap`（可用 RAM 投影，未预过滤）与 `report.reserved_regions`（保留区间）的语义差别；两张表在 `BootStorage::fill_map_tables` 一次提交；按通路分（五条路径分组见 §3.6），直核辅助面与 U-Boot shim 把内核与模块留在表内，UEFI 分类时把内核预留成 `LOADER_DATA` 并落保留表，模块 blob 也按 `LOADER_DATA` 落保留表且不在 memmap，消费者各自扣除，不提前合并（C 的 `add_memmap` 追加、`cut_memmap` 裁剪；扣除动作归 `cut_memmap`/消费者）；每个投影字节由 `SourceRecord` 解释（输入对象、种类、地址域、偏移、长度），覆盖审计 `audit_source_coverage` 逐字节对账（审计与投影同一取整：声明保留向外取整到整页，固件前缀保留 `push_span` 的内向取整，再逐段链接）；`reg` 字节长度不是地址/长度单元宽度的整数倍时在投影前拒绝；混合来源通路按声明的 `RamAuthority` 用 `audit_source_coverage_for` 过滤，防止 DTB `/memory` 记录顶替缺失的 UEFI 描述符（P-2：来源身份不等于 RAM 权威；P-6-B：`AddressDomain::Virtual` 保留为 wire tag 1，普通记录由来源门拒绝，`UefiExcluded` 例外仅作 provenance）。`SourceRecord.id` 只是 `local_source` 的 72 B wire 布局别名，语义身份只用 `(input_object, local_source)`，解码拒绝 `id != local_source`。authority 的取值在发送侧以 wire tag 表示：跨镜像面把 RAM 权威写成 tag（UEFI=1、DTB=0），接收侧解码为 `RamAuthority::UEFI`/`RamAuthority::DTB` 并拒绝其他值（`BadRamAuthority` 即 fail-closed）；直核辅助面直接传 `RamAuthority::DTB`。
- 三架构: §3.3 `/memory` 页对齐与 C `add_memmap` 不同：`[ARCH: C 对起点 roundup、对长度独立 rounddown；Rust 取 rounddown(addr+len) 作末端，未声明页不交给分配器]`；占用语义见前段；C 的 i386/earm 两个 32 位端口用 `LIMIT 0xFFFFF000` 截在 4 GiB，Rust 三架构保留 4 GiB 以上；同一输入投影不同，但来源审计与权威过滤的语义同一。
- 学会什么：解释“未预过滤为什么是正确语义”，并能说明 authority 过滤为什么不是可选项；能回答 authority 从哪里来、伪造 2 为什么会整包拒绝；能说明 `reg` 长度拒绝、覆盖审计、权威过滤与地址域 tag 1 拒绝各自拦哪类失败；能指出设计侧 D-I2（来源可追溯）与正文 §1.2 的接收侧 I2（形状一致）不同义；能指出双表一次提交的落点。
- 代码锚点：`os/libs/minix-boot/src/memmap_source.rs:SourceRecord`、`os/libs/minix-boot/src/memmap_source.rs:AddressDomain`、`os/libs/minix-boot/src/memmap_source.rs:RamAuthority`、`os/libs/minix-boot/src/memmap_source.rs:UnsupportedMemoryReg`、`os/libs/minix-boot/src/memmap_source.rs:audit_source_coverage_for`、`os/libs/minix-boot/src/boot_storage.rs:fill_map_tables`、`os/libs/minix-boot/src/handoff_v1_read.rs:BadRamAuthority`、`minix3/minix/kernel/arch/i386/pg_utils.c:add_memmap`、`minix3/minix/kernel/arch/i386/pg_utils.c:cut_memmap`。
- 教学要点：先讲两张表的消费语义，再讲来源记录如何逐字节对账；接着点名 `id` 别名与 `(input_object, local_source)` 身份；最后讲 authority 三来源、0/1 取值与未知值拒绝（`BadRamAuthority`）、tag 1；明确“未预过滤”指不提前合并/裁剪，不是“不做来源审计”；`[ARCH]` 差异分页对齐、按通路占用与 4 GiB 截断三处，不把 C 的越界取整说成同一语义。

### 3.4 bootstrap 区间与分配器换手

- 讲什么：本节标题的 bootstrap 区间已退场为字段名；这里讲的 bump 是物理页分配区间，不是 `bootstrap_*` 交接字段。换手点：`init_boot_pt_alloc(base, end)` 建立 bump 游标，`resume_boot_pt_alloc(base, next, end)` 跨镜像续上游标而不重发页；wire 携带的是 `root_page`、`bump_base`、`bump_next`、`bump_end` 等标量，页表对象本身不跨镜像。机制对象不进 wire、机制标量进 wire；wire 标量让接收侧续接同一 bump 区间，页表仍由启动期分配器分配，D-I3 的 `BootStorage` 只拥有交接数据表。
- 学会什么：能区分分配器换手（续游标不重发页的机制续接）与 D-I3 的存储所有权（D-I3 只管交接数据表），并能区分“机制对象”与“机制标量”。
- 代码锚点：`os/kernel/src/boot_alloc.rs:init_boot_pt_alloc`、`os/kernel/src/boot_alloc.rs:resume_boot_pt_alloc`、`os/libs/minix-boot/src/handoff_v1.rs:BUMP_NEXT`、`os/kernel/src/lib.rs:enter_kernel_image_v1`、`os/libs/minix-boot/src/handoff_v1_write.rs:patch_runtime_fields_in`。
- 教学要点：把换手画成时间线；把“机制字段不进 wire”纠正为“机制对象不进 wire，标量进 wire”，并说明 D-I3 的 `BootStorage` 只拥有交接数据表，bump 换手是 01 的交接约定。

### 3.5 取件抽象与依赖方向

- 讲什么：`FileLoader` trait 与 `UefiFileLoader`/`UbootFileLoader` 两种实现背后的同一“给一段字节”语义；`FileBytes` 的所有权策略由实现决定（UEFI 必复制、U-Boot 可借用）；显式保留该载体而不用 `Cow`，是因为 `to_mut`/`make_mut`/`From` 会把 U-Boot 借用通路静默变成堆拷贝（P-6-A）；依赖方向：通用 loader 只依赖 trait，不依赖 UEFI/U-Boot 类型。
- 学会什么：判断新增一种文件来源应改 `FileLoader` 实现还是通用 loader，能说明为什么保留 `FileBytes` 而非 `Cow`，并能说明依赖为什么必须单向。
- 代码锚点：`os/boot-shim/src/loader.rs:FileLoader`、`os/boot-shim/src/loader.rs:FileBytes`、`os/boot-shim/src/uefi_helpers.rs:UefiFileLoader`、`os/boot-shim/src/opensbi_helpers.rs:UbootFileLoader`。
- 教学要点：先讲“给一段字节”的语义，再给两种实现的差异表；不把 `BootReport` 当作取件抽象的锚点。

### 3.6 三条生产链与两条直核辅助面

- 三架构: §3.6 三条生产链（x86_64 UEFI、aarch64 UEFI、riscv64 U-Boot shim）与两条直核辅助面（riscv64/aarch64 `bootface`）跨三种 CPU 架构，共用同一交接语义（实现各异、语义同一）。
- 讲什么：逐一列出五条路径的名字、CPU 架构与引导面；三条生产链 + 两条直核辅助面按发送语义收敛到 `BootReport`/wire；直核辅助面共享 `run_self_boot`；U-Boot shim 通路没有 EBS（ExitBootServices），按 U-Boot 交接序列交付，并在把投影交给 wire/内核之前跑 `audit_source_coverage`；`[ARCH: FW_PAYLOAD 直核形态（Minix3 无对应）]` 只标在两条直核辅助面所在行，不覆盖三条生产链。
- 学会什么：能说出五条路径的名字与 3+2 分组，并解释“为什么直核辅助面不等于生产链”；能指出“实现各异、语义同一”的两侧落点。
- 代码锚点：`os/boot-shim/src/loader.rs:FileLoader`（文件通路）、`os/boot-shim/src/uefi_helpers.rs:prepare_and_enter_kernel_image`（UEFI 入口）、`os/boot-shim/src/uboot_main.rs:uboot_main`（U-Boot shim 入口）、`os/libs/minix-boot/src/memmap_source.rs:audit_source_coverage`（来源审计）、`os/kernel-image/src/bootface_common.rs:run_self_boot`（直核通路）。
- 教学要点：只给分组与路径名；发送侧落点与入口清单统一见 §4.1，不在本节重列。判据：生产链各有独立取件来源与固件交互，直核辅助面共用 `run_self_boot` 且服务嵌入式/测试；载荷形状相同，不因分组变成两类语义。

### 3.7 所有权与校验门链

- 讲什么：门链按执行位置共五处（头门、直核发送、直核接收、跨镜像接收、`kmain`）：头门 `check_header` 只校验 magic/version/wire 头（envelope）尺寸/arena（固定容量交接区）边界；直核发送面在交接前跑 `validate_requiring_sources`；直核接收面 `arch_boot_finish` 在建表前按 `validate_before_tables` → `check_boot_postconditions` → `authority_has_source_record` 顺序跑（末道仅在 source_records 非空时执行）；跨镜像接收面在解码并落进 `.bss` store 之后、`resume_boot_pt_alloc` 与消费之前跑 `validate_requiring_sources` + `check_boot_postconditions`；`kmain` 对全局副本再跑 `validate_requiring_sources` + `check_boot_postconditions`（defense-in-depth，属 D-I4 的 kmain 段）；`validate_view` 是 `validate_requiring_sources`（严格）与 `validate_before_tables`（宽松）共同调用的分级辅助，不单独成链环；分级依据是有无声明 RAM 权威（`Some` 严格、`None` 宽松），`authority_has_source_record` 只比对 `input_object`。每道门的检查对象：`validate_before_tables` 查非地址不变量（kern_size/对齐/非空/param_buf 上限/内存区间对齐/模块位置），`check_boot_postconditions` 查内核映像地址下界（`kern_virt_base > u32::MAX`），`authority_has_source_record` 查 authority 是否有来源记录，`validate_requiring_sources` 在严格门内查模块位置、来源记录非空、authority 覆盖与 kernel span 覆盖。所有权保证见 §3.2.1；D-I4 为什么不能由 D-I1–D-I3 代替。
- 学会什么：画出校验顺序链，能说出每道门拦哪类失败，并说明“顺序”与“互斥”的区别（各拒一类、不可互相代替）；能指出 `check_boot_postconditions` 属于建表前的成对门，不是建表后的后置门。
- 代码锚点：`os/libs/minix-boot/src/handoff_v1_read.rs:check_header`、`os/libs/minix-boot/src/kernel_info.rs:validate_before_tables`、`os/libs/minix-boot/src/kernel_info.rs:check_boot_postconditions`、`os/libs/minix-boot/src/kernel_info.rs:validate_requiring_sources`、`os/libs/minix-boot/src/kernel_info.rs:authority_has_source_record`、`os/kernel/src/lib.rs:arch_boot_finish`、`os/kernel/src/lib.rs:kmain`。
- 教学要点：按门链顺序逐道讲，失败形态的成组对照放 §3.8；给“绕开一道门”的边界例，说明门链不是可交换的集合；直核/跨镜像两条路径的门序按 D-I4 分开写；authority 来源分类回指 §3.3，本节只讲门序。

### 3.8 失败对照

- 讲什么：四条设计不变量已在 §3.2.1 成组定名，本节按名做反例对位。四类有学习价值的失败反例：发送侧只传指针（违反 D-I1）、来源缺失或 authority 错配（违反 D-I2）、重复 fill/借用逃逸（违反 D-I3；UEFI 来源记录例外见 §3.2.1）、先消费再校验（违反 D-I4）；每条给“违反哪条不变量 + 正确做法 + 代码落点”。与正文 §3.8 实际交付同名同序。
- 学会什么：把每类反例对位到被违反的不变量与门链，并能指出 D-I3 的失败形态（第二次 `fill_*` panic、slice 活过 backing）。
- 代码锚点：`os/libs/minix-boot/src/boot_storage.rs:fill_source_records`（D-I3 二次提交 panic）、`os/libs/minix-boot/src/boot_storage.rs:report`（D-I3 只读已提交前缀）、`os/kernel/src/lib.rs:land_and_store`（D-I3 深拷贝落 `.bss`）、`os/libs/minix-boot/src/handoff_v1.rs`（D-I1 固定宽度布局守卫）、`os/libs/minix-boot/src/handoff_v1_write.rs`（D-I1 指针值扫描，断言 wire 不含发送侧指针；覆盖 envelope 与 payload 分区）、`os/libs/minix-boot/src/kernel_info.rs:validate_requiring_sources`（D-I2/D-I4 门）。
- 教学要点：失败对照只在 Ch3 出现，Ch4 不重复；每条反例必须有代码落点，不只讲概念；小结落在这里：用四类反例回收 D-I1–D-I4 与门链。

## Ch4 大纲（实现）

本章按五条发送侧展开；下表给出每条路径可核对的实际序列，细节分别落到 §4.1–§4.3A、§4.6：

| 路径 | 入口 | 取件与准备 | 交接 | 结束 / 异常 |
|---|---|---|---|---|
| x86_64 UEFI | `main` → `prepare_and_enter_kernel_image` | `UefiFileLoader` 取件 → `load_kernel_with_loader_gated` 验布局 → `reserve_kernel_span` / `record_kernel_span` → `alloc_root_page` / `alloc_bump_region` / `init_boot_pt_alloc` → ELF 段拷贝 → `load_boot_modules_into` → `find_platform_sources_into` / `collect_param_buf_into` → `alloc_arena` | `Serializer` 分两段：前段写 envelope/模块/平台/参数；`fill_map_tables` 内 `preflight_dtb` → `pair_and_classify`（`NeedBiggerBuffer` 重试、含 `raw_exit_boot_services`）写 map/source 分区；EBS 后 `cross_validate_config_dtb` / `assert_bootstrap_outside_memmap` → `enter_kernel_image_v1` | `arch_boot_resume_v1` → `resume_additive` → `kmain`；错误由 `main` 以 `panic` 退出 |
| aarch64 UEFI | 同上（共用入口与链） | 同上；差异在 aarch64 入口寄存器与跳转实现 | 同上 | 同 x86_64 UEFI，最终到 `kmain`；错误出口同上 |
| riscv64 U-Boot shim | `uboot_main` → `prepare_boot` | `parse_hex_arg` / `install_dtb_ptr` / `build_shim_table` / `install_boot_file_table`；`UbootFileLoader` 取件；`DtbMemoryMap::collect_owned` 后 `audit_source_coverage`；无 EBS | `init_boot_pt_alloc` → `Serializer` → `enter_kernel_image_v1`；接收侧 `arch_boot_resume_v1` | 经 `resume_additive` → `kmain`；失败走 `halt` / `panic` |
| riscv64 直核 bootface | `bootface` → `run_self_boot` | 见 §4.3A（DTB 几何、模块摆放与填表） | `storage.report` → `validate_requiring_sources` → `arch_boot` → `arch_boot_finish` → `store_boot_report` → `arch_boot_impl` → `establish_boot_dm` | `H::jump_to_kmain` → `kmain`；失败 `halt` / `panic` |
| aarch64 直核 bootface | `bootface_a64` → `run_self_boot` | 见 §4.3A（与 riscv64 直核共用准备段） | 同上；`arch_boot` 为 aarch64 定义，公共尾同为 `arch_boot_finish` | `H::jump_to_kmain` → `kmain`；失败出口同上 |

表只列主干；UEFI 诊断符号与重试见 §4.2，门序见 §3.7，路径落点见 §4.1/§4.3A。

锚点：`os/boot-shim/src/main.rs:main`、`os/boot-shim/src/uefi_helpers.rs:prepare_and_enter_kernel_image`、`os/boot-shim/src/opensbi_helpers.rs:prepare_boot`、`os/boot-shim/src/uboot_main.rs:uboot_main`、`os/kernel-image/src/bootface_common.rs:run_self_boot`、`os/kernel/src/lib.rs:arch_boot`、`os/kernel/src/lib.rs:arch_boot_finish`、`os/kernel/src/lib.rs:arch_boot_resume_v1`。

调用链以 §4.1 为准：跨镜像路径的成对校验在 `resume_boot_pt_alloc` 之前完成；`resume_additive` 在 DM 规划之后、`establish_boot_dm` 之前发布 `store_kernel_info`，随后才跳 `kmain`。

### 4.1 入口与调用链

- 讲什么：三条生产链 + 两条直核辅助面的入口与共同下游：UEFI `prepare_and_enter_kernel_image`、U-Boot `uboot_main`、直核 `run_self_boot`；接收侧分两条链：直核辅助面 `arch_boot_finish` → `store_boot_report` → `arch_boot_impl` → `establish_boot_dm` → `jump_to_kmain`；跨镜像面 `arch_boot_resume_v1` → 解码并落 store → 构造 `KernelInfo` → 成对校验 → `resume_boot_pt_alloc` → `resume_additive`（内部顺序：DM 规划 → `store_kernel_info` → `establish_boot_dm` → `jump_to_kmain`；`resume_additive` 的换手位置见 §4.6，`store_kernel_info` 见 §4.4，`establish_boot_dm` 见 §4.8）。`resume_additive` 内的 DM 准备（布局/策略计算）不等于 `establish_boot_dm`；直接映射（Direct Map，DM）的建立只在 §4.8 作概念入口。跨镜像面的切片在解码阶段已落进各 `.bss` store，校验读这些 store；`resume_additive` 的 `store_kernel_info` 只发布已校验快照（同址切片不重写），不是首次落盘。两条链在 `kmain` 消费前汇合。沿用 §3.1 的跨镜像/直核两分；§3.6 的 3+2 是按发送侧的路径分组，不另立分类，§3.5 只定义 `FileLoader` 取件抽象，不另立第三套分类。U-Boot shim 准备段：`uboot_main` 先 `parse_hex_arg` 解析 argv，再 `install_dtb_ptr` 装 DTB 指针，随后 `build_shim_table` 自建 MNXBOOT1 表（U-Boot 只 stage 文件，预置表的 `phys_addr` 可能读到陈旧值），最后 `install_boot_file_table` 装表地址；表项路径越界 fail-closed；文件超出 staged 槽位时按槽位截断并告警。
- 学会什么：能从入口名判断它属于哪条通路，并指出共同下游与 01/02 的责任分界；能按 argv 解析 → 装 DTB 指针 → 自建 MNXBOOT1 表 → 装文件表地址 → fail-closed 的顺序说明 U-Boot shim 准备段。
- 代码锚点：`os/boot-shim/src/uefi_helpers.rs:prepare_and_enter_kernel_image`、`os/boot-shim/src/opensbi_helpers.rs:prepare_boot`（`uboot_main` 的准备段：把投影交给 wire 前完成来源审计（该通路不调用 ExitBootServices））、`os/boot-shim/src/uboot_main.rs:uboot_main`、`os/boot-shim/src/uboot_main.rs:parse_hex_arg`、`os/boot-shim/src/uboot_main.rs:build_shim_table`、`os/boot-shim/src/opensbi_helpers.rs:install_dtb_ptr`、`os/boot-shim/src/opensbi_helpers.rs:install_boot_file_table`、`os/kernel-image/src/bootface_common.rs:run_self_boot`、`os/kernel/src/lib.rs:arch_boot`（`run_self_boot` 的发布段，公共尾为 `arch_boot_finish`）、`os/kernel/src/lib.rs:arch_boot_finish`、`os/kernel/src/lib.rs:arch_boot_impl`、`os/kernel/src/boot/higher_half.rs:jump_to_kmain`、`os/kernel/src/lib.rs:store_boot_report`、`os/kernel/src/lib.rs:store_kernel_info`、`os/kernel/src/lib.rs:arch_boot_resume_v1`、`os/kernel/src/lib.rs:resume_additive`、`os/kernel/src/lib.rs:kmain`。
- 教学要点：先给链，再按通路分组；U-Boot 动作清单见 Ch4 章首表的 U-Boot 行与上一段；明确“分类只有一套”，避免 3.5/3.6/4.1 各说一套。

### 4.2 UEFI 路径九个动作

- 讲什么：九个动作按冻结代码的实际顺序列出：① 读 kernel ELF 并验布局（`UefiFileLoader`；`entry_point` 只作 ELF 校验，不进交接载荷）→ ② 预留 kernel span（`reserve_kernel_span`/`record_kernel_span`）→ ③ 分配 root page 与 bump region，`init_boot_pt_alloc` → ④ 把 ELF 段拷入 LMA → ⑤ `load_boot_modules_into` 取数 → `fill_modules` 提交 boot modules（长度裁剪见 §4.3） → ⑥ `find_platform_sources_into`/`collect_param_buf_into` 取数 → `fill_platform`/`fill_param` 提交平台来源与参数 → ⑦ 分配 arena 并序列化 envelope/模块/平台/参数分区 → ⑧ `fill_map_tables` 内先 `preflight_dtb`（`NeedBiggerBuffer` 时扩大 map buffer 重试），再 `pair_and_classify` 配对同一 map key、写 map/source 分区并 `ExitBootServices`（memmap/reserved/source records 写入 wire）→ ⑨ EBS 后 `cross_validate_config_dtb`（配置表 DTB 的已拷贝）/`assert_bootstrap_outside_memmap`、`report_memmap_source`（诊断快照）、跳入镜像。每个动作给产出、归属（01 发送侧/02 接收侧）与实现级异常出口（不重开 §3.8 的不变量对照）。两层关系：表里的 `load_boot_modules_into` / `find_platform_sources_into` / `collect_param_buf_into` 是取数函数，`fill_modules` / `fill_platform` / `fill_param` 是 `BootStorage` 的提交方法；先取数，再由 `fill_*` 提交。
- 学会什么：按产出归属定位责任层，并能指出第几步之后 01 不再负责；能说明分类与 EBS 是同一个 `fill_map_tables` 步骤，不是开场动作。
- 代码锚点：`os/boot-shim/src/uefi_helpers.rs:prepare_and_enter_kernel_image`（链）、`os/boot-shim/src/ebs_pair.rs:pair_and_classify`（分类+EBS）、`os/boot-shim/src/ebs_pair.rs:preflight_dtb`、`os/libs/minix-boot/src/handoff_v1_write.rs:Serializer`、`os/libs/minix-boot/src/boot_storage.rs:fill_map_tables`。
- 教学要点：章首表只作索引，不替代本节九动作；四列表（动作/产出/归属/实现级异常出口）；顺序以锚点代码为准，不把“取内存图/分类”放到 ELF 加载之前；envelope/模块/平台/参数分区在 EBS 前写入，map/source 分区由配对循环写入；发送侧在 EBS 后做两项校验（`cross_validate_config_dtb`/`assert_bootstrap_outside_memmap`）；ELF 布局校验在装载前。

### 4.3 取件、模块裁剪与装载分界

- 讲什么：`FileLoader` 的两种实现如何在取件边界汇合（差异表回指 §3.5）；`load_kernel_with_loader_gated` 如何把“取件”与“装载段”解耦；模块长度由 `load_boot_modules_into` 按 P-9 裁剪（[ARCH: module length is trimmed to the last PT_LOAD file end; C reports the whole module file span]）。生产/测试分界：`load_segments_into_buffer` 只在测试里编译，生产用 `load_segments_into_phys_memory`；越界与低于 `buf_base` 的段各有夹具。零字节或裁剪后为空的模块在取页前 fail-fast，不构造 `len = 0` 的 `BootModule`；P-9 的裁剪由带 `#[test]` 的集成测试钉住（CE-08），`read_required` 与缺失模块的 panic 文案由 `should_panic(expected = ...)` 钉住。
- 学会什么：能说出空模块取页前 fail-fast 的边界与 P-9 集成测试的钉住方式；能指出取件与装载段的解耦点；能指出生产/测试段装载入口（`load_segments_into_phys_memory` 与测试专用 `load_segments_into_buffer`）及越界夹具；两种实现的差异表回指 §3.5。
- 代码锚点：`os/boot-shim/src/loader.rs:load_kernel_with_loader_gated`、`os/boot-shim/src/loader.rs:load_boot_modules_into`、`os/boot-shim/src/loader.rs:load_segments_into_buffer`、`os/boot-shim/src/loader.rs:load_segments_into_phys_memory`、`os/boot-shim/src/loader.rs:test_load_boot_modules_into_trims_elf_to_file_end`、`os/boot-shim/src/loader.rs:test_read_required_panics_on_missing_kernel`、`os/boot-shim/src/loader.rs:test_load_boot_modules_panics_on_missing`、`os/boot-shim/src/uefi_helpers.rs:UefiFileLoader`、`os/boot-shim/src/opensbi_helpers.rs:UbootFileLoader`。
- 教学要点：先展示共用部分，再讲取件/装载解耦与生产/测试分界；点名 P-9 集成测试与空模块 fail-fast；两种实现的差异表只在 §3.5，不重列；不把 `BootReport` 当锚点。

### 4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖

- 讲什么：`run_self_boot` 的准备段依次为 `dtb_blob_aligned` / `dtb_bounded` / `dtb_magic_ok` / `dtb_len_ok` / `fdt_layout::validate` → `Fdt::new` / `DtbMemoryMap` → `fdt_table_pa` / `select_boot_table` / `table_magic_ok` → `bump_alloc_pages` × 3 → `init_boot_pt_alloc` → `place_modules` → `fill_platform` / `fill_param` / `fill_map_tables` / `fill_source_records`；随后 `storage.report` → `validate_requiring_sources` → `arch_boot` 收尾；接收侧后续见 §4.4，直接映射见 §4.8。本节标题里的“失败覆盖”按“验证覆盖”使用；表把坏表址作为 no BootFileTable 的子例合列，只列验证手段；构件声明“失败对照=无”与 §审查“不变量失败对照只在 §3.8”禁止的是不变量失败对照，不是这里的验证手段清单。验证覆盖回指设计 Ch4 衔接声明；失败形态回指 §3.8 的四类反例。
| 条件 | 放行或 halt | 验证覆盖手段 |
|---|---|---|
| DTB 对齐 / header 越界 / blob 越界 / bump 耗尽 | 放行侧：QEMU 固定放置稳定执行；halt 侧：fail-closed 分支 + 代码审阅 | QEMU `os/qemu-tests/test-kernel-image-riscv64-bootface.sh`、宿主谓词与代码审阅 |
| container invalid / DTB parse failed / 无可用 `/memory` | halt | fail-closed 分支 + 代码审阅 |
| BootFileTable magic bad / no BootFileTable / module placement failed；坏表址（unaligned / outside）归入 no BootFileTable | halt | QEMU 可合成负例（同上脚本） |
| DTB magic bad | halt | 宿主 `dtb_magic_is_pinned` 钉住谓词；QEMU 先拒绝，内核臂不可达 |
| bump 池重叠（两条 halt 分支） | halt | 代码审阅；宿主与 QEMU 不构造冲突常量，且该臂依赖具体物理布局 |

- 学会什么：能按几何 → 摆件 → 填表 → 发布的顺序复述直核发送侧；能说出 DTB magic bad 为什么内核臂不可达、bump 池重叠为什么只能靠代码审阅；失败形态回指 §3.8。
- 代码锚点：`os/kernel-image/src/bootface_common.rs:run_self_boot`、`os/kernel-image/src/gates.rs:dtb_magic_ok`、`os/kernel-image/src/gates.rs:dtb_magic_is_pinned`、`os/kernel-image/src/gates.rs:select_boot_table`、`os/kernel-image/src/gates.rs:boot_table_addr_requires_alignment_and_containment`、`os/kernel/src/lib.rs:arch_boot`。
- 教学要点：章首表只作索引；本节展开两条直核路径共用的准备段，不重讲 arena 换手（§4.6）；覆盖表只列手段、不判级。

### 4.4 发送视图与接收构造

- 讲什么：发送侧两种输入在接收侧汇合为同一 `KernelInfo`：直核通路把栈上 `BootStorage` 的 `BootReport` 交给 `store_boot_report`；跨镜像通路在解码阶段把切片落进各 `.bss` store（`handoff_v1_read`），校验后由 `store_kernel_info` 发布已校验快照；两个入口最终都经 `land_and_store` 发布 `KernelInfo`，但直核是首次深拷贝，跨镜像只发布已校验快照。wire 与 arena 只是发送侧来源，不是接收侧 `'static` 切片的背衬；直核通路没有 wire。
- 学会什么：解释“一次结构拷贝”为什么不够，能区分 wire 解码落 `.bss` 与直核 `BootReport` 深拷贝两条路径，并说明直核通路没有 wire、arena 不在接收侧 backing 里。
- 代码锚点：`os/libs/minix-boot/src/boot_storage.rs:BootReport`、`os/kernel/src/lib.rs:store_boot_report`、`os/kernel/src/lib.rs:store_kernel_info`、`os/kernel/src/lib.rs:land_and_store`、`os/libs/minix-boot/src/handoff_v1_read.rs:decode_envelope`、`os/libs/minix-boot/src/handoff_v1.rs:BootHandoffV1`、`os/libs/minix-boot/src/kernel_info.rs:KernelInfo`。
- 教学要点：先给两条路径图，再讲共同落点；把“wire + arena”限定为发送侧来源，接收侧 `'static` 切片背靠 `.bss` landing store；直核通路没有 wire。

### 4.5 六个落地区

- 讲什么：六个 `.bss` landing store：`RESERVED_REGION_STORE`、`MEMMAP_REGION_STORE`、`BOOT_MODULE_STORE`（伴生 `BOOT_MODULE_NAME_STORE`）、`PLATFORM_SOURCE_STORE`、`PARAM_BUF_STORE`、`SOURCE_RECORD_STORE`；每个 store 的容量、写入者、消费字段、“为什么必须落地”与容量不足时的 fail-closed。
- 学会什么：用落地区清单审查新增字段，能指出某字段该落哪个 store、容量不够时为什么会 fail-closed。
- 代码锚点：`os/kernel/src/globals.rs:RESERVED_REGION_STORE`、`os/kernel/src/globals.rs:MEMMAP_REGION_STORE`、`os/kernel/src/globals.rs:BOOT_MODULE_STORE`、`os/kernel/src/globals.rs:BOOT_MODULE_NAME_STORE`、`os/kernel/src/globals.rs:PLATFORM_SOURCE_STORE`、`os/kernel/src/globals.rs:PARAM_BUF_STORE`、`os/kernel/src/globals.rs:SOURCE_RECORD_STORE`、`os/kernel/src/lib.rs:land_and_store`。
- 教学要点：表格化（store/容量/写入者/消费字段/为什么必须落地/容量不足时的 fail-closed）；把 `BOOT_MODULE_NAME_STORE` 作为 module store 的伴生池说明。

### 4.6 arena 与换手落地

- 讲什么：换手点唯一的代码形态：`init_boot_pt_alloc`/`resume_boot_pt_alloc` 的游标字段与 arena 布局；02 的镜像入口 `enter_kernel_image_v1` 内经 `patch_runtime_fields_in` 把运行期标量写进 wire（四个运行期字段见 §3.4，偏移见 `handoff_v1.rs` 的 `envelope_offsets`），接收侧才按固定偏移读取；`BootHandoffV1` 的固定偏移（`BUMP_NEXT` 等）如何让接收侧续上发送侧的 bump 游标；原因与所有权判断回指 §3.4；门序见 §3.7；`resume_additive` 在 `resume_boot_pt_alloc` 之后进入；四步顺序见 §4.1，本节只点名这一相对位置。
- 学会什么：能在代码里定位 init、resume 与 `BUMP_NEXT` 三处续接字段，并回指 §3.4 的理由与所有权判断。
- 代码锚点：`os/kernel/src/boot_alloc.rs:init_boot_pt_alloc`、`os/kernel/src/boot_alloc.rs:resume_boot_pt_alloc`、`os/libs/minix-boot/src/handoff_v1.rs:BUMP_NEXT`、`os/kernel/src/lib.rs:enter_kernel_image_v1`、`os/libs/minix-boot/src/handoff_v1_write.rs:patch_runtime_fields_in`。
- 教学要点：对照 Ch3 的时间线；只讲 01 的交接形态，不讲 02 的映射；直核辅助面的 DTB 几何与失败覆盖见 §4.3A。

### 4.7 与 C 函数落点对照

- 讲什么：两侧回答同一组问题的不同实现；C 侧接收点是 `kmain`（`kinfo_t *local_cbi`），`cstart` 内部初始化归 03；Rust 侧接收点是 `arch_boot_finish`（直核通路）/`arch_boot_resume_v1`（跨镜像通路），消费在 `kmain`。设计 Ch4 的衔接还写明 `pre_init.get_parameters` 属 01，`pre_init` 的 `pg_clear`/`pg_identity`/`pg_mapkernel`/`pg_load`/`vm_enable_paging` 属 02，`head.S` 的 `load_stack_start → pre_init` 属 01 / `k_initial_stktop → kmain` 属 02。语义对照分两组：接收侧 I1–I4 均有 C 对应（I1 复制先于使用、I2 形状一致、I3 下游顺序、I4 缺省有来源）；设计侧 D-I2 来源对应 C 的 `get_parameters` 填 memmap，D-I3 所有权对应 `kmain` 把 `local_cbi` 复制进全局，D-I4 校验顺序对应 C 在覆盖 `boot_procs` 与 `cstart` 之前的 `sizeof` 断言，与 I1 的“复制先于使用”分工不同；D-I1 是 wire 形状，C 无对应，单列。
- 学会什么：避免把机制差异当语义差异，能指出 `cstart` 不在本篇对照范围、`kmain` 才是 01 的 C 接收落点，并能复述 `pre_init`/`head.S` 的 01/02 分工（含页表建立函数归 02）。
- 代码锚点：`minix3/minix/kernel/main.c:kmain`（C 接收点）、`minix3/minix/kernel/main.c:cstart`（03 边界）、`minix3/minix/kernel/arch/i386/pre_init.c:get_parameters`（01 侧取参）、`minix3/minix/kernel/arch/i386/head.S`（第一跳/第二跳）、`minix3/minix/kernel/arch/i386/pg_utils.c`（`pg_clear`/`pg_identity`/`pg_mapkernel`/`pg_load`/`vm_enable_paging` 的 02 侧落点）、`os/kernel/src/lib.rs:arch_boot_finish`（Rust 直核接收）、`os/kernel/src/lib.rs:arch_boot_resume_v1`（Rust 跨镜像接收）。
- 教学要点：先语义后机制；明确 01 止于 `kmain` 接收，`cstart` 内部归 03。

### 4.8 直接映射（Direct Map）概念入口

- 讲什么：直接映射把物理内存映射进固定的高半虚拟窗口，使内核不必逐段建映射就能访问物理地址；本节只讲 01/02 边界：01 只保证 `root_page` 与 arena 在交接时可被接收侧使用，映射建立、粒度与页表内容归 02。本节只给概念入口与锚点，不写映射机制。
- 学会什么：能说出 DM 解决什么问题、为什么 01 只保证 `root_page` 与 arena 在交接时可访问；归章判断留给 §4.9。
- 代码锚点：`os/kernel/src/lib.rs:arch_boot_finish`（交接边界）、`os/kernel/src/dm_coverage.rs:establish_boot_dm`（仅指出归 02，不展开）。
- 教学要点：点到为止；明确“概念入口≠实现讲解”。

### 4.9 边界与归属

- 讲什么：为什么需要这张清单：01 的载荷形状在发送侧冻结，02/03 的机制若提前进入，会打乱 §4.7 的衔接与接收侧的成对门；因此本节只列归属、不展开机制。本节只给归章判据与三条内部边界条件，不重列 §4.7 的 01/02/03 归属；判据是：改动 01 的载荷形状、来源覆盖或接收侧成对门归 01，纯映射与页表归 02，`cstart`/`kmain` 之后的内部初始化归 03；失败形态回指 §3.8；01 内部三条边界条件是 wire 固定宽度、arena 一次性、`.bss` landing 一次性。
- 学会什么：能按 §4.7 的归属回指正确章节，不把 02/03 的机制拉进 01。
- 代码锚点：`os/kernel/src/lib.rs:store_kernel_info`（跨镜像通路的落盘终点）、`os/kernel/src/lib.rs:store_boot_report`（直核通路的落盘终点）、`os/kernel/src/dm_coverage.rs:establish_boot_dm`（02 侧映射）、`minix3/minix/kernel/main.c:cstart`（03 侧内部）。
- 教学要点：只列边界与归属，不重开失败对照；失败形态回指 §3.8；小结落在这里：回收 01 的边界与归属。

## 审查

大纲必须过 instructional-outline + editor-outline + reader-b 三份 3/3（`HARD-REJECTIONS: 0`）；`INPUT-SHA256` 等于大纲 sha。大纲未收敛不得写正文（R-14）；冻结后正文据以撰写。自检：每个核心概念有可检查问法；§3.2 已锚 C `kinfo_t`，§4.3 锚实际符号，§4.5 锚 `globals.rs` 六个 store；各节锚点支持“学会什么”且全篇唯一锚点数 ≥ 有锚点节数的 0.6；`三架构:` 行在 §3.3 与 §3.6；构件声明逐章表格化；不变量失败对照只在 §3.8；§4.3A 的验证覆盖表不计入失败对照。
