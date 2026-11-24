## 4. 实现详解

### 4.0 本章导读

#### 问题入口

设计定了，代码仍要在两个镜像、五条生产腿的入口和一次 `ExitBootServices` 之间落地。本章回答三件事：九件事按什么顺序做、每件事失败落在哪、交接载荷最后被谁深拷进内核自己的 `.bss`。读完后还应能说出两条产出路径（直核与跨镜像）、六个落地区，以及门链在各腿上的实际执行序。叙述以两条 UEFI 链的实际入口为主，兼及共用取件函数与 C 函数落点。

#### 前置概念

- 第 1 章的三份数据与 I1–I4。
- 第 2 章的 C 侧调用树：`get_parameters` 与 `pg_*` 五步的接缝。
- 第 3 章的 wire v1、arena、五条生产腿与 `BootStorage` 的所有权规则。

### 4.1 入口与调用链

本章有六套容易相撞的编号，后文出现数字时先按这张表判断它属于哪一套：

| 编号 | 范围 | 是否时间序 |
|---|---|---|
| Step 0–4 | 内核建根：校验/注册、恒等映射、高半映射（2b/2c）、开分页、Direct Map（DM）覆盖 | 是 |
| 动作 1–9 | UEFI 链的九件事：分配根/bump、读 ELF/预订/拷贝/模块、平台源/参数、arena、写信封、ExitBootServices（EBS）分类、提交计数、报告复核、建根跳转 | 否，稳定标签 |
| 时间拍 1–10 | 九动作按真实执行序展开（动作 2 拆读/预订与拷贝/模块两段） | 是 |
| 防线 A–D | 模块装载的四道检查：A/B 守内核段、C 守模块、D 在接收侧 | 否，按对象分类 |
| Step 2b/2c | 高半设备别名 / 设备窗口页，是 Step 2 内部的两小步 | 是（Step 2 内） |
| D1–D5 | 第 2 章的次序约束名，不是本章动作 | 否 |

UEFI 入口是固件加载 `.efi` 后调用的那个函数（[os/boot-shim/src/main.rs:fn main](os/boot-shim/src/main.rs)）。它只做一件事：调用 `prepare_and_enter_kernel_image(boot_shim::BOOT_PT_BUMP_PAGES)`，把后续工作交给这个函数。后者返回 `!`，内部再分三段：

- **准备**：读内核 ELF 并预订其 LMA 跨度，分配根页表页与 bump 区，拷贝段与装载模块，定位平台源与参数，分配 arena 并序列化非内存图载荷。
- **退出固件服务**：配对循环里分类最终内存图并调 `ExitBootServices`。
- **交接**：提交分类计数，构造报告并复核，激活自举根，补运行期字段，跳独立镜像。

下面这张图标的是 x86_64 UEFI 一条腿的完整路标；每一步的失败落点在后文各节展开。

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

失败落点：读文件失败在 shim 的 `read_required` panic；EBS 配对失败在配对循环重试或停机；结构校验失败在发送侧 `boot_validate_and_prepare` 或接收侧 `resume_additive` 的断言；建根与开分页失败在 `build_bootstrap_root_and_enable` 的 halt；`kmain` 的 strict 门失败在进入 scheduler 之前 panic。直核腿把“跳 kernel.elf”换成“同镜像直接调 `arch_boot`”。

Step 0–4 在本章立住：Step 0 是校验与分配器注册检查（`boot_alloc_region()` 为 `None` 即停机，没有从内存图切一段作兜底的路径）；Step 1 恒等映射；Step 2 内核高半映射（2b 高半设备别名、2c 设备窗口页）；Step 3 开分页；Step 4 DM 覆盖（概念入口见 §4.8）。收敛点按腿分两个：直核家族收敛在 `arch_boot_finish`，跨镜像三腿经 `arch_boot_resume_v1` 汇入 `resume_additive`。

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

- 跨镜像腿要建恒等映射、内核高半映射、Direct Map 覆盖、引导身份窗口的逐页拆解（只拆 ELF 段页与 64 MiB VM heap 窗口）以及 arena 之后的页表链，全部从同一个 bump 池取页；两个直核面的覆盖量级更小，1 MiB 够用。两者没有共享常量，因为它们描述的不是同一个上界。
- 实际消耗由 `boot_alloc_used_bytes()` 在交接时记为 `kernel_allocated_dynamic`（[os/kernel/src/vm_handoff.rs:fn build_vm_handoff](os/kernel/src/vm_handoff.rs)），不靠预算反推。
- 未用部分不退回：VM 交接按 `boot_alloc_region()` 把整段扣除。UEFI 路径下 bump 区不在 conventional 列表里，这条扣除对 free list 是空操作；扣整段防的是自引导等路径把 bump 区记进清单的情形。

### 4.2 UEFI 路径：九个动作与产出归属

两条 UEFI 产线（x86_64 与 aarch64）共用同一个入口（[os/boot-shim/src/uefi_helpers.rs:fn prepare_and_enter_kernel_image](os/boot-shim/src/uefi_helpers.rs)）。U-Boot 腿的入口是 `opensbi_helpers::prepare_boot`，两条入口不共享函数；取件共用 `FileLoader` trait（两个实现分别走 `SimpleFileSystem` 与 `BootFileTable`）。端到端路标以 §4.1 的图为准。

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

本节的 A/B/C/D 是装载防线，不是第 2 章的次序约束 D1–D5。三条 v1 发送腿（两条 UEFI 链加 U-Boot shim）的模块顺序没有编译期检查，只能靠装载顺序、运行期断言与测试兜住；两个直核腿另有运行期 `place_modules` 的 basename 核对；编译期常量只核对池自身（截断/NUL）。四道防线：

- **A**：每个段的文件字节区间与该段及所有段的目标 LMA 区间不相交。
- **B**：各段的目标 LMA 区间两两不相交。
- **C**：模块区间不落进内核物理跨度。两条 UEFI 腿用 `alloc_module_pages` 拷贝前拒绝加 `assert_modules_clear_of_kernel` 装载后复查；U-Boot shim 腿用编译期 `KERNEL_MAX_LMA_END <= MODULE_REGION_BASE` 与 root/bump 复查。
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

**若把 `MODULE_NAMES` 里 `tty` 与 `mib` 两项互换会怎样**：三条 v1 发送腿的装载会全部成功，数组长度不变，strict 门的按位置核名也只会看到“每个位置都有名字”。两个直核腿不同：`place_modules` 在装载时按 `NAME_POOL` 逐槽核对 `BootFileTable` 条目的 basename，互换会当场打印 “path basename mismatches contract order” 并停机；编译期常量只核对池自身（截断/NUL），拦不住顺序互换。反事实只对三条 v1 腿成立。位置 6 上的 `BootModule` 记的是 `mib` 的镜像与名字，内核按位置把它绑到 `tty` 的进程号上；位置 7 上则是 `tty` 的镜像，被绑到 `mib`。启动仍能走到 `kmain`，症状出现在第一次对 `tty` 或 `mib` 发系统调用时——表现为“服务没有响应”或“收到协议外的回复”，与“装载时顺序错了”之间隔着整个启动流程。

### 4.4 五条腿的 `BootReport<'_>` 发送视图与接收侧 `KernelInfo` 构造

五条生产腿（两条 UEFI 链、U-Boot shim、两个直核面）在数据形状上收敛：发送侧都只构造 `BootReport<'_>`——两个直核面直接借用栈上的 `BootStorage`，三条 v1 腿把它序列化进 arena 协议；接收侧统一走 `land_and_store`：两个直核腿经 `store_boot_report`，三条 v1 腿经 `arch_boot_resume_v1` 解码后由 `store_kernel_info` 包装。两条路径都先把切片深拷进内核 `.bss`，再生成唯一的 `KernelInfo`。发送侧不构造 `KernelInfo`。每条路径仍各自产出自己的两张表，共享的是形状而不是一个构造函数。

直核腿的公共尾巴只有五行（[os/kernel/src/lib.rs:fn arch_boot_finish](os/kernel/src/lib.rs)）：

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
| `memmap` | 发送侧五条腿都填；UEFI 用配对循环最后一次成功 `GetMemoryMap` 的 conventional 列表，U-Boot 走 `argv[0]`，riscv64 直核走 `a1`，aarch64 直核读固定 `DTB_PA` |
| `reserved_regions` | UEFI 用 `ReservedMapped` 列表（`Excluded`/`DevicePath`/`Side` 不进）；U-Boot 与 riscv64 直核用 DTB 以 `KERN_PHYS_BASE` 裁剪的保留段；aarch64 直核 `fw_end = 0` |
| 三个镜像跨度字段 | 装载函数由各 PT_LOAD 段的 `min(vaddr)`/`min(paddr)`/`max(paddr+memsz)-min(paddr)` 算出；装载器另断言 `e_entry == min(vaddr)` |
| `boot_modules` | 按 `MODULE_NAMES` 顺序的 12 项 |
| `source_records` | U-Boot shim 与两个直核腿填 `BootReport`；两条 UEFI 腿由分类器直写 wire（storage 切片为空）；接收侧按腿落 `.bss` |
| `authority` | 直核面 `store_boot_report` 传 `RamAuthority::DTB`；v1 接收侧从 wire 解码（UEFI 发送侧传 `InputObjectId::UefiMemoryMap`，解码为 `RamAuthority::UEFI`） |
| `platform_sources` | UEFI：Configuration Table 扫描结果（DTB/RSDP，带 `len`）；OpenSBI：`[DTB]` 或空；直核面：DTB |
| `param_buf` | 各路径 normalizer 输出：UEFI 读 `LoadOptions`，OpenSBI 与直核读 DTB `/chosen/bootargs` |
| v10 起不再是字段 | `user_sp` 取 `minix_types::USER_STACK_TOP`；`kern_stack_top` 由 `kern_virt_base + kern_size` 派生；`syscall_entry` 取各架构的 `syscall_entry_va()` |

`kern_stack_top` 有三条语义。**两个对象**：`kern_stack_top` 是镜像尾（Rust 链接脚本 `.bss` 末尾 `ALIGN(0x200000)` 收口后的地址），与 C 的 `_kern_size` 不可混用；`kernel_boot_stack_top` 是 64 KiB 引导栈数组自身的顶，定在收口之前，两者相差 0 到 2 MiB 减 16。**收口填充**：`jump_to_kmain` 把 sp 置到镜像尾，栈向下生长先穿过这段填充；填充属于末段 memsz，已映射可写。**清零语义**：只对跨镜像腿成立——两个直核面的 `_start` 只清到 `__bss_end`，栈是先写后读，安全性不依赖清零。

分配器与布局门在 `boot_validate_and_prepare`（[os/kernel/src/lib.rs:fn boot_validate_and_prepare](os/kernel/src/lib.rs)）；它在各腿上的执行位置不同，完整次序见 §4.4.1：

```rust
// 节选（校验段；诊断宏与窗口检查删节），os/kernel/src/lib.rs:fn boot_validate_and_prepare。
assert!(ks > 0, "arch_boot: kern_size must be > 0");
assert!(
    kp.is_multiple_of(0x1000),
    "arch_boot: kern_phys_base must be page-aligned"
);
require_boot_region::<A>(boot_alloc::boot_alloc_region());
```

校验按防线层次组织，不是所有腿共用一条执行序：

1. `boot_validate_and_prepare`（建表前）：`ks > 0`、两个基址页对齐、`kern_stack_top` 16 字节对齐、boot bump 区间已注册（`boot_alloc_region()` 非 `None`，否则停机）、页大小能力（`detect_boot_page_support`）。`pt_alloc` 由本函数按 `is_registered()` 守卫注册，不是 fail-closed。物理上限不在这里查——窗口表由调用方随后组装，组装完调 `BootWindows::check(phys_addr_limit)` 逐窗比较 `end <= phys_addr_limit`，并把返回的 `CheckedWindows` 交给建根函数。
2. `validate_before_tables`（建表前门）：`kern_size != 0`、`memmap` 非空、`param_buf.len() <= 1024`。它不查 `boot_modules` 非空（QEMU 测试内核合法携带空模块表）。共享校验体还检查 `platform_sources` 的空址、kind、溢出、两表升序与两两不相交等，完整清单以源码为准。
3. `check_boot_postconditions`：v10 之后只剩一条可被剩余字段证伪的关系——`kern_virt_base > u32::MAX`（4 GiB 门，不是各架构的用户/内核分界，而是“内核不能在 4 GiB 以下”的保守下界）。
4. `KernelInfo::validate_requiring_sources`（`kmain` 入口）与生产腿的 strict 变体：复核非地址不变量、检查生产内核的 `boot_modules` 非空、按 `authority` 要求 `source_records` 覆盖投影内存图，并要求内核物理跨度落在某条 `memmap` 或 `reserved_regions` 区间内。

窗口类型的边界规则：裸 `(u64, u64)` 只允许出现在固件与分配器边界——`boot_alloc_region()` 的返回值、U-Boot 主函数把 bump 拆成两个数交给 `init_boot_pt_alloc` 的那一处；进入内核内部一律 `PhysRange`。`BootWindows::push` 是转换点，`PhysRange::new` 拒绝反向区间，`push` 自己拒绝空区间，两条负控都有宿主测试。

#### 4.4.1 门链与逐腿执行序

腿间实际执行序不同。直核面是 strict（`validate_requiring_sources`，两个 `bootface` 在调 `arch_boot` 之前显式调用）→ 建表前门（`validate_before_tables`）→ postconditions → `store_boot_report` → `boot_validate_and_prepare` → `kmain` 的 strict 与 postconditions 复核。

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
| `validate_requiring_sources`（生产腿 strict 与 `kmain` 入口） | 复核非地址不变量、`boot_modules` 非空、`source_records` 按 `authority` 覆盖、内核跨度落在某条记录内 | 生产者漏写 provenance、声明了没有记录的权威、内核跨度无人解释 |
| 共享校验体（建表前门、`kmain` 入口与生产腿 strict 三处都跑） | 两表互不相交；内核与模块、模块与模块按半开区间不重叠（相切放行，加法用 `checked_add`）；按 `MODULE_NAMES` 位置核对模块名 | 保留区被当空闲页发出、跨二进制载荷踩到别人身上、伪造模块名 |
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
| `VmBootHandoff.deducted` | `VM_BOOT_HANDOFF_MAX_DEDUCTED` | 47（3 条固定扣除 + `MAX_BOOT_REGIONS` 32 + `NR_BOOT_MODULES` 12；编译期断言） | 交接前容量断言 panic（fail-closed） |

名字池是唯一允许截断的存储区（`param_buf` 的超长在规范化阶段已按整条记录丢弃，不会超容量落到这里）：直核腿 `store_boot_report` 路径取 `n = bytes.len().min(BOOT_MODULE_NAME_LEN - 1)`（16 减 1，保留一个字节给 NUL 语义上的余量），截断后用 `core::str::from_utf8` 造 `&'static str`，若切开多字节序列则取 `valid_up_to()` 的最长合法前缀；v1 接收路径由 `arch_boot_resume_v1` 直接写池，`name_len` 取到 16，不做 `min(15)`，随后用 `from_utf8(...).expect` 按握手协议要求 ASCII（不合法即 panic）。`store_kernel_info` 对同址的 v1 切片跳过拷贝，不重写名字。

`land_slice` 里的 `if src.as_ptr() != dst.as_ptr()` 不是防御性假设：生产路径有两个 store 调用点——`arch_boot_finish` 的 `store_boot_report` 传发送侧 `BootReport`（真正拷贝一次）；`resume_additive` 的 `store_kernel_info` 源已是前一步解码落进 store 的切片（同址，跳过）。`kmain` 不再调用 `store_kernel_info`：它通过 `kernel_info()` 读同一 `.bss` 槽；`store_kernel_info` 顶部的一次性守卫会让第二次调用直接 panic，不是同址 no-op。守卫是 check-then-write，不是原子 CAS，它依赖启动路径在 BKL/SMP 之前的单线程前提。`ptr::copy` 是为**部分重叠**保留；精确同址由指针相等检查跳过。

三个容量各有独立依据：`RESERVED_REGION_STORE_LEN = 256` 是真机 127 条 reserved 翻倍后向上取整到 2 的幂；`MEMMAP_REGION_STORE_LEN = 128` 直接定义在 [os/kernel/src/globals.rs:const MEMMAP_REGION_STORE_LEN](os/kernel/src/globals.rs)，交接扣减由 [os/kernel/src/vm_handoff.rs:struct FreeRangeSet](os/kernel/src/vm_handoff.rs) 承担，行为契约由“与参考区间减法逐页等价”的对拍测试锁住；`BOOT_MODULE_NAME_LEN = 16` 与 `vm_handoff::copy_name` 的 16 字节 `proc_name` 字段同宽。

`PLATFORM_SOURCE_STORE_LEN = 4` 是“一个 DTB/ACPI 源加一个回退”的真实上限再乘二；`PARAM_BUF_STORE_LEN = 1024` 对齐 C 的定长语义，复制前先清零；`SOURCE_RECORD_STORE_LEN` 取 wire 分区容量，与解码端同一口径。

**只做一半深拷会怎样**：`reserved_regions` 深拷进去，但 `memmap` 与 `boot_modules` 保持原指针。后果是 free list 退化成空记录，第一次物理页分配失败时，现场离“三个切片里有两个没落地”隔着整个分类阶段。

### 4.6 arena 与分配器换手的落地

三个名字先立住：arena 是三条 v1 腿交接用的八页物理区，属于 wire；`BootAlloc` 是接收镜像的页表页游标，属于内核分配器；`VmBootAllocator` 是 VM 启动期的取页游标，属于 VM 交接。

同一份 `BootAlloc` 有两种进入方式：boot-shim 侧的 `init` 与跨镜像接收侧的 `resume`。

```rust
// 节选（一致性断言与游标续接），os/kernel/src/boot_alloc.rs:fn resume。
assert!(
    BumpRegion::resumed(base, next, end).is_consistent(),
    "BootAlloc::resume: inconsistent region base={base:#x} next={next:#x} end={end:#x}"
);
self.next.store(next, Ordering::Release);
```

- `init(base, end)` 把游标置回 `base`：跨镜像腿由 boot-shim 在进入内核之前设定区间；两个直核面经共用的 `run_self_boot` 只初始化 bump 区间，注册发生在随后调用的 `boot_validate_and_prepare`。`minix-kernel` 自身不再调用 `init`：Step 0 看到 `boot_alloc_region()` 为 `None` 时直接停机。
- `resume(base, next, end)` 从“已被消耗到的位置”继续：跨镜像路径必须用这一种，因为接收侧链接的是这份分配器的另一份副本。跨镜像接收侧的 `arch_boot_resume_v1` 在解码信封后、进入本架构委托壳之前调用它。

次序约束：跨镜像路径上必须先 `resume_boot_pt_alloc`、再进委托壳。三架构各有一个同名 cfg 壳经 `resume_after_v1_decode` 分派：aarch64 的壳再转 `arch_boot_resume_high_half`，x86_64 与 riscv64 的壳直接转 [os/kernel/src/lib.rs:fn resume_additive](os/kernel/src/lib.rs)，两条路径最终都落 `resume_additive`。顺序反了，Step 0 会看到 `boot_alloc_region()` 为 `None`——没有从内存图切兜底区间的路径，后果是 fail-closed 停机，而不是把游标重置回某段内存图的起点。

扣除表的读法：`build_vm_handoff` 把“内核保留”与“引导已用”两类区间收进同一份记录，其中 bump 区是**整段**（UEFI 腿这条是空操作，因为 bump 区不在 conventional；自引导与 U-Boot 腿才实际扣）；`VmBootAllocator` 的已用后缀是同段内的另一笔。两份记录随交接页交给 VM，VM 在消费侧校验 `LiveBootstrap ∩ VM-free = ∅`——内核记账对不对不由 kernel 单方面声明，而是在 VM 侧再复核一次。

**两个 bump 实例共享一套算法**。U-Boot shim 的固定池从 `MODULE_REGION_BASE` 起按“根页 → 1024 页页表子区间 → 模块页 → arena”的顺序发放；内核镜像的 `BootAlloc` 只续用其中的页表子区间。两个实例**不共享游标**：若让 shim 的游标跨过子区间末尾（模块与 arena 在子区间之外），`BootAlloc::resume` 会直接看到 `next > end`，在 U-Boot 门的早期路标就 panic。共享的是纯值核心 `minix_boot::BumpRegion`：`alloc_pages` 的边界检查、`used_bytes` 与一致性谓词都只有这一份。编译期断言固定常量（池基址与大小按 4 KiB 对齐、`KERNEL_MAX_LMA_END <= MODULE_REGION_BASE`、根页加页表子区间加 `ARENA_CAP` 不超过池大小、`BUMP_END <= boot_dm_admissible_end()`）；运行期断言实例区间。

**arena 生命周期合同**。`arch_boot_resume_v1` 的解码是 arena 的最后一次读取：六个载荷全部复制进内核 `.bss` store，`KernelInfo` 的切片指向这些 store，`arena_pa` 不保留。VM 自由页清单在 `kmain → build_vm_handoff` 才发布，严格晚于解码，于是 `LastRead(arena) ≺ Publish(VMFreePages)`——arena 页可以按生命周期回收，不做永久扣除。这条合同只对 arena 会落进 conventional 的腿有意义（U-Boot shim 与合成测试）；两条 UEFI 腿的 arena 是 `LOADER_DATA` 转 `ReservedMapped`，从不在 free list 里。宿主测试 `decoded_map_survives_arena_poison_and_reissues_the_arena_frames` 用真实序列化 arena 解码后整块 poison，再跑与 VM 相同的 `classify_regions`：自由清单与解码值一致，落在 conventional 区间里的 arena 页被重新发给 VM，内核镜像仍被扣除。若未来有人在跳转后读 arena，必须同时移动解码边界或把 arena 加进扣除表，否则 VM 可能发到一份活的 wire 镜像。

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

Direct Map 覆盖建立发生在启动信息存储之后、进入 `kmain` 之前，但两组腿的链不同：直核面是 `store_boot_report` → `arch_boot_impl`（内含 `build_bootstrap_root_and_enable` 与 `establish_boot_dm`）→ `jump_to_kmain`；v1 接收面在 `resume_additive` 内是 `boot_validate_and_prepare` → `store_kernel_info` → `establish_boot_dm` → `jump_to_kmain`，**不调用** `arch_boot_impl`——活动根只做加法，重建会清零活动根。[os/kernel/src/dm_coverage.rs:fn establish_boot_dm](os/kernel/src/dm_coverage.rs) 在已经活动的 bootstrap 页表根上追加映射，不重新创建或替换根页表。

**能够通过 Direct Map 访问，不代表该物理页可以分配给 VM。** VM 的可分配集合还要考虑固件内存分类、Direct Map 的覆盖范围，以及启动期间已经占用的物理页。未被 Direct Map 覆盖的候选内存不能进入 VM 自由表，否则 VM 分配出的页面可能无法被内核正常访问。完整布局与覆盖策略属于独立的内存管理主题。

---

### 4.9 失败对照

把 `boot_validate_and_prepare` 内的 `pt_alloc::register` 挪到第一次 `alloc_pt_page` 之后，Step 1/2 第一次 `map_huge` → `alloc_pt_page` 会断言 `pt_alloc::alloc_pt_page called before register`；`init_boot_pt_alloc` 只初始化 bump 区间，不写注册槽。`boot_alloc_region()` 为 `None` 时 `boot_validate_and_prepare` 直接停机。所以注册必须先于第一次 `alloc_pt_page`，且不能从内存图推断；跨镜像发送侧还把它放在进入内核之前，两个直核面则由同一镜像内的 `boot_validate_and_prepare` 按 `is_registered()` 守卫完成。同类的“顺序写错”在 §4.3 还有一例：互换 `tty` 与 `mib` 的模块位置，三条 v1 腿全部装载成功，症状推迟到第一次系统调用才出现。

### 4.10 最小示例

```bash
# 示意（复算命令；source-symbol: kmain），os/kernel/src/lib.rs:fn kmain。
$ grep -n 'boot_stage!\|### minix-rs kernel-image' os/kernel/src/lib.rs os/kernel-image/src/main.rs os/kernel-image/src/bootface*.rs
# 预期（行号随提交变化）：内核侧命中 16 行 boot_stage!，含 Step 1/2、Step 4 与 kmain 各 Phase；
# 镜像侧命中 6 行 "### minix-rs kernel-image"（每个 cfg 产品一行）。
```

命中的 `boot_stage!` 覆盖 Step 1/2、Step 4 与 `kmain` 各 Phase；`### minix-rs kernel-image` 是各 cfg 产品进入 Rust 面的横幅。

### 4.11 小结

- 入口骨架只有一句：`main` 把页表页预算交给 `prepare_and_enter_kernel_image`，后者不返回。
- 九个动作按“准备 → 退出固件服务 → 交接”三段排列；读文件在 EBS 之前，跳转在 EBS 之后。
- 两条 UEFI 链共用发送侧；接收端按腿解码 arena 后汇入 `resume_additive`。
- 五条腿的发送侧都只构造 `BootReport<'_>`；接收侧两条路径都生成唯一的 `KernelInfo`，切片字段指向内核 `.bss` 里的 store。
- 六个落地区把切片深拷进内核 `.bss`，此后只使用这份副本；门链按腿不同：直核面 strict → 建表前门 → postconditions → `store_boot_report` → `boot_validate_and_prepare` → `kmain` 的 strict 与 postconditions 复核，v1 面 strict → postconditions → `resume_boot_pt_alloc` → `boot_validate_and_prepare` → `store_kernel_info`（跳过建表前门）→ `kmain` 的 strict 与 postconditions 复核；失败落点见各节。

### 4.12 术语

- **九个动作**：`prepare_and_enter_kernel_image` 内部九件事的稳定标签，执行序见 §4.2.1 的时间拍表。
- **落地区**：内核 `.bss` 里的六个定长存储区；直核腿由 `store_boot_report` 深拷，v1 腿由 `arch_boot_resume_v1` 解码写入。
- **门链**：按腿不同的一组校验门，包括 `validate_requiring_sources`、`validate_before_tables`、`check_boot_postconditions`、`boot_validate_and_prepare`；各腿执行序见 §4.4.1。
- **arena**：三条 v1 腿交接用的八页物理区，解码后即失去用途。
- **DM**：Direct Map 的缩写，定义见 §4.8。
- **EBS**：`ExitBootServices` 的缩写，动作 6 用它退出固件服务。
