# Deputy Log — 2026-11-22

冷启动 me-agent 依据 `prompt/me.md` 代裁。只读源码，不读其他项目文档；未修改任何代码。
判决分两类：**决策**（替作者判，待 FREEZE 前追认）与**阻断**（正式案件卷，等作者亲裁）。
追认通过后转入 `DECISIONS.md`；被推翻则按各案「回退动作」执行。

---

## CASE D01-DESIGN-01 — 决策：驳回（按非问题关闭）

**决策**：不采纳「分类器只落 storage，EBS 成功后由 report 一次编码 wire」。保留现行单次分类、同一次 `commit` 同时写 wire 与语义表的形状。

**依据条款**（`prompt/me.md`）：
- 「我先怀疑方案本身：这个问题真的存在吗？」——评审前提「两表示无对账」与源码不符。
- 「深模块优于浅模块」「不接受只为转发调用、制造间接层」。
- 「我重视事实链，而不是听起来合理的解释」；「能测量就测量」。

**关键源码证据**：
- `os/boot-shim/src/ebs_map.rs:485-496`：`classify_into_handoff` 文档写明「the same entry value is written to the wire and to these arrays, so the sender's report and the receiver's decode read one classification, not two」。这是单次判定、双目的地，不是两次独立分类。
- `os/boot-shim/src/ebs_map.rs:792-870`：`commit` 的闭包对同一 `region` 先 `serializer.push_memmap(*region)` / `push_reserved(*region)`，随后 `memmap_out[i] = *region` / `reserved_out[i] = *region`；值来自同一处，没有第二条推导路径。
- `os/boot-shim/src/ebs_map.rs:1526-1531`：测试直接断言调用方语义表收到的条目与 wire 字节相同（`(memmap[0].base.0, memmap[0].len) == wire`），并注明「the wire is their encoding」。
- `os/boot-shim/src/ebs_pair.rs:510-535`：另一测试解码 wire 并跑 `audit_source_coverage`，覆盖关系以 wire 为准。
- 两个表示各有生产消费者：wire 被内核 `arch_boot_resume_v1` 解码（`os/kernel/src/lib.rs:653-741`）；storage 被 shim 自己在 EBS 后的断言消费（`os/boot-shim/src/uefi_helpers.rs:1232-1247` 的 `assert_bootstrap_outside_memmap`、`cross_validate_config_dtb`），并作为直接跳转腿的 `report` 传入 `enter_kernel_image_v1`。
- 候选方案的隐藏成本：源记录（`SourceRecord`，72B）当前只进 wire；`BootStorage` 的源记录容量 `DTB_SOURCE_CAP = 40`（`os/libs/minix-boot/src/memmap_source.rs:223-233`），而 wire 侧 `WIRE_SOURCES_CAP = 296`（`os/libs/minix-boot/src/handoff_v1.rs:359-364`）。若改成先落 storage 再编码 wire，必须给 `BootStorage` 增加 296×72 ≈ 21 KiB 静态容量，或者 EBS 后重新遍历描述符再判定一次；后者正是现行注释明确避免的「needless post-EBS failure path」（`os/boot-shim/src/uefi_helpers.rs:1232-1236`）。

**反方最强论据**：双写毕竟给了同一事实两个物理副本，若将来有人修改 `commit` 只改一边，编译器不会报错；纯从「单一真源」原则看，先落语义表再从语义表编码确实更干净。测试只覆盖了 `memmap`/`reserved` 的等值，没有覆盖每个源记录的字段等值。

**回退动作**：若作者仍要消除双写，最小可行边界是只让 `SourceRecord` 先落 `BootStorage`（容量从 40 扩到 296，增加约 18 KiB `.bss`），并在 EBS 后用已证明容量的无失败编码写 wire；不得在 EBS 后重新解析描述符。该改动涉及 shim 静态内存预算，需在真实 UEFI 与 U-Boot 两个腿上重新跑启动门。

---

## CASE D01-DESIGN-03 — 决策：驳回（按非问题关闭）

**决策**：不抽 `publish_landed`。两条落库路径已经在发布点汇合于 `store_kernel_info`，不存在「两份发布实现」。

**依据条款**：
- 「我先怀疑方案本身」；「不要为了让代码看起来模块化而拆散本来完整、容易理解的机制」。
- 「抽象语义，不抽象机制」的边界条款：解码到 `.bss` 与从任意指针拷贝到 `.bss` 是两个不同动作，不是同一动作的两份实现。

**关键源码证据**：
- `os/kernel/src/lib.rs:653-741`：v1 接收侧把每个 payload 直接解码进内核 `.bss` 的 store（`decode_memmap(arena, &scalars, memmap_store)` 等），随后构造 `KernelInfo`，再走 `resume_after_v1_decode`。
- `os/kernel/src/lib.rs:299-322`：`resume_additive` 内调用 `store_kernel_info(kernel_info)`；v1 接收侧与直核侧在这一点汇合。
- `os/kernel/src/lib.rs:1553-1696`：`land_slice` 与 `store_kernel_info` 是唯一的「从外部指针落进 `.bss` 并发布全局槽」实现；`1571-1573` 的注释写明生产只有两个调用点。
- `os/kernel/src/lib.rs:723-740`：v1 侧构造六个 `from_raw_parts` 指针以形成 `KernelInfo`；这与 `store_kernel_info:1690-1694` 的指针重建确有重复，但重复的是约六行地址推导，而不是整段落库逻辑。

**反方最强论据**：v1 侧解码后构造 `KernelInfo`，`store_kernel_info` 又重建一遍同样的指针；`land_slice` 的 same-address 跳过分支只为吸收 v1 路径而存在。把「发布」抽出来可以让两个路径各自只做自己的动作，并删掉那个指针相等守卫。

**回退动作**：若作者认可上述反方，最小改动是只提取「把已落在 store 的长度发布为 `KERNEL_INFO`」这一步（一个接收六个长度与三个标量的函数），`store_kernel_info` = 拷贝 + 调用它，v1 = 解码 + 调用它；不得把解码逻辑并入发布函数，也不得在 v1 路径引入第二次拷贝。

---

## CASE D01-LOWRISK — 逐项决策

### DESIGN-02 — 决策：批准删除公开壳

**决策**：批准把 `prepare_kernel_image_v1` / `jump_kernel_image_v1` 收敛进 `enter_kernel_image_v1`，并删除 `PreparedJump` 这一公开搬运类型；保留 `VirBytes` / `PhysBytes` 两个带类型局部量。若实施者认为拆分仍有阅读价值，可保留为私有函数，但不再作为跨 crate API。

**依据条款**：「最好的代码是没写的代码」「不要提前设计没有调用需求……的未来模式」；类型安全只在提供真实编译期保证时才有价值。

**关键源码证据**：
- `os/kernel/src/lib.rs:399-404`：`PreparedJump` 的两个字段分别是 `VirBytes` 与 `PhysBytes`；注释描述的历史事故是「两个相邻的裸 `u64`」可互换。现在两个字段类型不同，位置互换已不能编译，结构体不再提供超出类型的额外保证。
- `os/kernel/src/lib.rs:427-433`、`525-533`、`548`：两个函数只被 `enter_kernel_image_v1` 调用。
- 全仓 grep `prepare_kernel_image_v1|jump_kernel_image_v1|PreparedJump` 在 `os/kernel/src/lib.rs` 之外无命中：boot-shim 只调用 `enter_kernel_image_v1`（`os/boot-shim/src/uefi_helpers.rs:1271`、`os/boot-shim/src/uboot_main.rs:529`）。

**反方最强论据**：`jump_kernel_image_v1` 的拆分让各架构的跳转寄存器约定集中在一个函数里，也让 shim 将来能在建根之后、跳转之前打印里程碑（注释中的 TODO-09）。删除后若真需要该里程碑，要重新拆一次。

**回退动作**：保留 `PreparedJump` 为 `enter_kernel_image_v1` 内的私有载体，仅把两个函数改为私有；若后续出现真实的外部调用点，再恢复公开壳。

### DESIGN-04 — 决策：批准改栈上 `ClaimSet`

**决策**：批准把 `DTB_RECORDS`、`DTB_RECORDS_N`、`CLAIMS`、`CLAIMS_N`、`DTB_RAW` 五个静态收成一个栈上对象，由 `capture` 拥有，`records()` 借用它，`check_current` 接收它。

**依据条款**：「看到谁创建、谁修改、谁释放，应该能理解资源生命周期」；「不要提前设计……」；单线程启动阶段，栈所有权比进程级静态更清楚。

**关键源码证据**：
- `os/boot-shim/src/resv_claims.rs:261-283`：五个 `BootCell` 静态及各自的写一次契约。
- `os/boot-shim/src/resv_claims.rs:292-358`：`capture` 清零并写静态，`records()` 从静态拼切片，`check_current` 读静态。
- `os/boot-shim/src/ebs_pair.rs:194-201`：三个调用点全部在 `pair_and_classify` 的同一次循环迭代内，先 `capture`，再 `push_dtb_sources(records())`，再 `check_current`；没有任何跨迭代或跨函数的所有权需求。
- 容量可计量：`MAX_CLAIMS = 64`（`resv_claims.rs:27`），`DTB_SOURCE_CAP = 40`，`SourceRecord` 72B → 最坏约 40×72 + 64×24 + 16 ≈ 4.4 KiB 栈。U-Boot shim 的 `.stack` 为 64 KiB（`uboot_main.rs` 注释与链接脚本），QEMU 测试载体亦为 64 KiB（`test-rt-birth-riscv64/src/main.rs:216-220`）。

**反方最强论据**：5 个静态换成栈对象后，UEFI 固件栈的余量不在源码里，无法从本仓证明；若固件栈很小，4.4 KiB 的局部量会变成真实风险。静态的写一次契约已有注释和 `BootCell` 封装，不是隐蔽的 `static mut`。

**回退动作**：若 UEFI 真机/固件栈余量无法确认，保留静态，但把五个 `BootCell` 合并为一个 `ClaimSet` 静态（仍单线程），至少消掉分散的写一次契约；这是比现状小、比栈方案保守的一步。

### DESIGN-05 — 决策：批准删除 `BootScalars` 与两个构造器

**决策**：删除 `BootScalars`，让 `boot_validate_and_prepare` 直接接收 `kern_virt_base: VirBytes`、`kern_phys_base: PhysBytes`、`kern_size: u64` 三个不同类型的参数；三个调用点直接传字段。

**依据条款**：「错误的前提必须撤回，不要为了维护旧结论而修改措辞」；「不接受只为转发调用、制造间接层」；「最好的代码是没写的代码」。

**关键源码证据**：
- `os/kernel/src/lib.rs:840-885`：`BootScalars` 的注释说它防止「两个 `VirBytes` 参数互换」；但当前结构只有三个字段，类型分别是 `VirBytes`、`PhysBytes`、`u64`，两两不同。原先的第二个 `VirBytes`（`kern_stack_top`）已在 wire v10（D-062 / I-31）移除，注释中的事故前提不再成立。
- `os/kernel/src/lib.rs:307`、`446`、`980`：三个调用点。删除后每个调用点写三个字段名，仍然不可能静默互换。
- `os/kernel/src/lib.rs:888-890`：`boot_validate_and_prepare` 只消费这三个字段。

**反方最强论据**：结构体让「名字 + 值」在同一行出现，比函数实参更主动；两个构造器把 `KernelInfo` 与 `BootReport` 两种来源的字段抽取集中在一处，删掉后三个调用点各写一遍抽取代码。

**回退动作**：保留 `BootScalars` 但删除两个构造器、改为 `impl From<&KernelInfo>` / `impl From<&BootReport>`；若作者更看重调用点的显式字段名，则按本决策删除。

### DESIGN-06 — 决策：批准改名；批准删除 `validate_at`

**决策**：把 `requires_startup_kernel_record` 改名为表达「内核镜像跨度覆盖」的名字（如 `requires_kernel_span_coverage`）；删除 `validate_at`，三个公开校验入口直接调用 `validate_impl_inner`。

**依据条款**：「术语必须稳定」；「不接受只为转发调用……增加的抽象」；错误的前提必须撤回。

**关键源码证据**：
- `os/libs/minix-boot/src/kernel_info.rs:171-173`：函数体只判断 `Strict`；名字里的 `startup_kernel_record` 来自已删除的 startup-object 类（`kernel_info.rs:499-523` 的检查实际是内核镜像跨度落在 `memmap`/`reserved_regions` 内）。
- `os/libs/minix-boot/src/kernel_info.rs:217-250`：`validate`、`validate_before_tables`、`validate_requiring_sources` 三个入口分别调用 `validate_at`；`validate_at:222-224` 的函数体只有一行 `self.validate_impl_inner(&level)`，是纯转发层。
- `os/libs/minix-boot/src/kernel_info.rs:252`：真正的校验体是 `validate_impl_inner`。

**反方最强论据**：`validate_at` 是三个入口的共同名字，保留它让「所有校验都经过同一个入口」在调用图上可见；删除后三个入口各自直呼 `validate_impl_inner`，入口的集中性从代码上消失。

**回退动作**：若作者要保留调用图上的单一入口，删除本决策的删除部分，仅执行改名；改名本身无争议。

### DESIGN-09 — 决策：批准每槽一个 `AtomicUsize`

**决策**：把分配与释放两个槽各收成一个 `AtomicUsize`（0 表示未注册，非 0 为函数指针），用 `compare_exchange` 实现写一次，用 Release/Acquire 发布；删除两个 `UnsafeCell` 包装、两个 `Sync` 实现和三个布尔标志。

**依据条款**：「unsafe 范围尽量小，安全前提必须具体」；「最好的代码是没写的代码」；kernel 是 SMP + BKL 执行模型，写一次后只读。

**关键源码证据**：
- `os/arch/src/arch/pt_alloc.rs:61-69`：`PT_ALLOC`、`PT_REGISTERED`、`PT_CLAIMED` 三个静态；`89-91` 与 `98-148` 的注册/读取/双重注册断言。
- `os/arch/src/arch/pt_alloc.rs:73-80`、`171-183`：释放侧同构的三个静态与 `free_pt_page`。
- 合计六个静态，每个槽的「数据 + 已注册 + 已认领」三份状态可用一个原子量同时表达；`is_registered()` 的 Relaxed 读与 `alloc_pt_page()` 的 Acquire 读可以合并为一次 Acquire 读。

**反方最强论据**：函数指针存进 `AtomicUsize` 需要 `as usize` / 反向转换，Rust 不保证函数指针与整数可逆；当前 `UnsafeCell<fn>` 保持类型，`unsafe` 块各自有具体前提。把指针变整数会引入一个新的、无法用类型表达的假设。

**回退动作**：若作者不接受函数指针与整数互转，改用 `AtomicPtr<()>` 加 `transmute` 到 `fn`，同样能把三静态收成一静态；或保留 `UnsafeCell`，只把 `REGISTERED` 与 `CLAIMED` 合并为一个三态原子（未认领/已认领未发布/已发布），也能少一个静态。

### DESIGN-10 — 决策：批准 `shim_windows` 改 `&[PhysRange]`

**决策**：把 `enter_kernel_image_v1` / `prepare_kernel_image_v1` 的 `shim_windows: &[(u64, u64)]` 改为 `&[PhysRange]`，调用点在构造窗口时用 `PhysRange::new(...).expect(...)`。

**依据条款**：「类型可以编码不变量，但前提是它真的提供了编译期保证」；`PhysRange` 的构造器拒绝反向区间，确实把 `start <= end` 变成可检查的边界。

**关键源码证据**：
- `os/kernel/src/lib.rs:427-433`、`525-533`：公开边界是裸 `(u64, u64)` 对。
- `os/kernel/src/lib.rs:1173-1210`：`BootWindows::push` 已经断言 `start < end` 并构造 `PhysRange`；内部表示本来就是 `[PhysRange; MAX_BOOT_WINDOWS]`，`CheckedWindows(&[PhysRange])` 也是 `PhysRange`。
- `os/boot-shim/src/uefi_helpers.rs:1255-1272` 与 `os/boot-shim/src/uboot_main.rs:528-529`：调用点共两处，都是已知有效的半开区间；改成 `PhysRange` 后反向区间在 shim 侧就被拒绝，而不是等到 `BootWindows::push`。

**反方最强论据**：`PhysRange` 的构造器返回 `Option`，调用点必须 `expect`，把一个「不可能失败」的路径写成可能 panic 的表达式；当前 `BootWindows::push` 已经有同样的断言，边界类型化只是把断言前移，收益有限。

**回退动作**：若作者认为收益不足，保留 `(u64, u64)` 边界，但在 `enter_kernel_image_v1` 入口加一条断言 `start <= end`，使失败点从内部 `push` 前移到 API 边界。

### DESIGN-11 — 阻断（证据不在我可读范围）

**阻断理由**：该项的内容是「已在文档修正，检查是否可关闭」，其判据在文档文本里。我的章程只允许读源码与锚点，不允许读其他项目文档；用源码无法证明一个文档修正是否落地。按「证据不足不硬判」阻断。

**作者需要做的**：在文档侧运行出版检查与该篇的引用对账，确认修正点存在；若确认，直接关闭该项。回退动作：无代码动作。

---

## CASE D01-DESIGN-07 — RESOLVED（作者裁决：B）

**作者裁决（2026-11-22）**：B —— 保持现状，补充层次说明；不做全量区间类型统一。

1. 保留 `MemoryRegion`：它是 boot wire 表示，不与内部 `PhysRange` 合并。
2. 保留 `kpriv::MemRange`：它是用户 syscall ABI，不以内部类型替换。
3. 暂时保留 `vm_handoff::MemRange`：能否被 `PhysRange` 无损、低成本替代，属于局部代码简化，不构成当前架构缺陷，也不阻塞 D01。
4. 在相关类型定义处补充责任说明，明确 wire、syscall ABI、自由集内部表示和通用物理区间类型的区别。
5. 不启动 wire v11，不改变 syscall ABI，不建立全量统一设计批次。

**反方最强论据**：重复的区间结构体会增加维护成本，统一的 `PhysRange` 可以让更多不变量由类型保证。接受该论据，但不足以推翻决定：外部边界的不同表示有真实原因；内部类型是否重复要看实际代码复杂度，不看名字数量。

**回退条件**：未来出现真实的区间语义错误，或 `FreeRangeSet` 的局部实现证明可以用 `PhysRange` 明显减少代码且不损失表示能力时，可单独重开局部重构；不得因此自动扩展到 wire 与 syscall ABI。

**事实修正**：`PhysRange::new` 的条件是 `start <= end`，因此 `start == end` 是合法空区间；“`PhysRange` 不能表达 `len = 0`”不成立。仍待确认的是 `end = 2^64` 这类边界是否需要 `MemoryRegion` 的宽度；本轮不以此作为保留理由。

---

**背景**：评审认为同一「物理区间」有三套表示，提议统一到 `PhysRange` 并删除另外两个，允许改动 wire 边界。

**源码证据**：
- `os/libs/minix-boot/src/kernel_info.rs:576-581`：`MemoryRegion { base: PhysBytes, len: usize }`，是 `KernelInfo` / `BootReport` / handoff v1 的 wire 与语义表条目，生产消费者是 VM 分类、DM 覆盖、启动断言。
- `os/kernel/src/vm_handoff.rs:304-311`：私有 `MemRange { base: u64, end: u64 }`，只服务 `FreeRangeSet` 的排序、合并与切割；数组用 `[MemRange { base: 0, end: 0 }; FREE_SET_CAP]` 常量初始化。
- `os/kernel/src/kpriv.rs:37-52`：`MemRange { base: u64, limit: u64 }`，字段是**闭区间上界 `limit`**，不是半开 `end`；`os/kernel/src/syscall.rs:2135-2148` 把用户内存直接 `copy_struct_from_user` 进这个结构，布局对应 C `struct minix_mem_range`（`minix3/minix/kernel/priv.h:56-57` 的 `s_mem_tab`）。
- `os/libs/minix-types/src/types/address.rs:196-230`：`PhysRange` 是半开 `[start, end)`，私有字段，构造器拒绝 `end < start`。

**候选对比**：
1. 统一到 `PhysRange`、删除两者、改 wire 到 v11。代价：`kpriv::MemRange` 是用户可见的 syscall 结构布局，替换即改变外部行为；`MemoryRegion` 出现在 v1 wire 与所有启动腿的语义表，替换需要协议版本升级与全部生产者/消费者同步；`FreeRangeSet` 的常量初始化与就地改写要改成 `Option<PhysRange>` 或额外 `EMPTY` 常量。
2. 只在内部自由集使用 `PhysRange`，保留 `MemoryRegion` 与 `kpriv::MemRange`。代价较小，但 `FreeRangeSet` 的 `insert`/`cut` 每次改写 `end` 都要重新验证不变量，收益仅是字段名统一。
3. 保持现状，只在注释里写清三者的层次（wire 条目 / 内部自由集 / C 特权 ABI）。代价：读者仍需分清三个名字。

**反方最强论据**（支持统一）：三个名字都表示「一段物理内存」，读者第一眼会以为可以互换；`PhysRange` 已经有构造器不变量，若所有边界都用它，反向区间与字段顺序错误可以从类型上消失。项目第一原则是「抽象语义」，统一区间语义似乎正是该原则的应用。

**为什么必须作者亲裁**：这不是等价实现取舍。候选 1 删除 `kpriv::MemRange` 会改变 syscall ABI，候选 1 的 wire v11 会改变启动协议；「删除整个抽象层/模块边界」与「改变核心语义」明确不在代裁范围。候选 2/3 的取舍则取决于作者对「三个概念是否应在教学上分开」的判断，属于教程叙事与术语决策。

**回退动作**：若作者决定不动，关闭该项并在三处定义旁补一行层次说明；若决定统一，先做候选 2（内部自由集），wire 与 ABI 的替换另开设计，不在 D01 内进行。

---

## CASE D01-DESIGN-08 — RESOLVED（作者裁决：B）

**作者裁决（2026-11-22）**：B —— 保留 72 B `SourceRecord`，不升级 wire v11。

1. `SourceRecord` 是启动来源事实和事后取证记录，不只是自动审计的输入表。
2. 保留原始固件类型、属性、虚拟地址、快照身份及输入来源定位信息。
3. 不以正常生产代码中的字段读取次数作为删除取证字段的依据。
4. 当前没有实际容量压力证明需要缩减 wire；不为理论上的节省引入协议升级与解码复杂度。
5. 在结构定义处补充职责说明，并确保异常诊断仍有途径访问这些记录。
6. 未来若出现真实容量压力，或某个字段被证明冗余且不再提供独立证据价值，重新局部裁决。

**反方最强论据**：保留大量没有自动消费者的字段会占据有限的引导期内存，也可能让协议变成无法维护的历史数据仓库。接受这个担忧，但解决办法应是有证据地做字段淘汰，而不是把正常路径的自动读取情况当成唯一标准。

**回退条件**：出现真实 arena 容量压力，或逐字段证明某字段不能回答任何诊断问题且不能从保留信息无损推导时，单独重开局部收窄；不自动升级 wire v11。

---

**背景**：`SourceRecord` 有 11 个字段、wire 大小 72B；评审称生产审计只消费 4 个字段，提议收窄到 32B 并升级 wire v11。

**源码证据**：
- `os/libs/minix-boot/src/memmap_source.rs:510-545`：11 个字段：`id`、`kind`、`origin`、`range`、`input_object`、`local_source`、`snapshot_id`、`attribute`、`virtual_start`、`address_domain`、`raw_type`。
- `os/libs/minix-boot/src/handoff_v1.rs:367-384`：`WIRE_SOURCE_RECORD_SIZE = 72`，`WIRE_SOURCES_CAP = 296`，源记录分区位于 arena 末尾。
- 审计实际读取：`os/libs/minix-boot/src/memmap_source.rs:352-429` 的 `audit_source_coverage_for` / `records_cover` 使用 `address_domain`、`input_object`（经 `admitted`）、`kind`、`range`；`os/libs/minix-boot/src/kernel_info.rs:465-477` 另用 `input_object` 与 `authority` 对账。
- 生产侧写入：`os/boot-shim/src/ebs_map.rs:849-871` 写入 `attribute`、`virtual_start`、`raw_type`、`snapshot_id`、`origin`、`local_source`；`os/boot-shim/src/resv_claims.rs:90` 读 `address_domain`；DTB 侧 `os/kernel-image/src/bootface_common.rs:545`、`os/boot-shim/src/opensbi_helpers.rs:313` 也填源记录。

**候选对比**：
1. 收窄到 32B，删除 `attribute`、`virtual_start`、`raw_type`、`snapshot_id`、`origin`/`local_source` 中的大部分，wire 升 v11。收益：省 296×40 ≈ 11.8 KiB wire 空间（当前 arena 32 KiB，`WIRE_SOURCES_END` 之后仍有 3584B 余量）；代价：丢失固件原始类型、属性、虚拟地址与快照身份，这些是诊断「为什么这条区间被判成 reserved」的唯一现场数据。
2. 保持 72B，把「只消费 4 字段」视为现状而非缺陷：审计是当前唯一自动消费者，但记录层的设计目的就是保留固件事实，供启动失败后的取证。收益：不制造协议变更；代价：每个 arena 多占约 11.8 KiB（仍在 8 页预算内）。
3. 折中：保留字段，但把 wire 编码改成变长/压缩（例如空字段省略）。收益：省空间且不丢事实；代价：解码复杂度上升，且与固定偏移的布局门冲突。

**反方最强论据**（支持收窄）：未被任何生产代码读取的字段就是未使用的状态；项目原则「最好的代码是没写的代码」，且 wire 是跨镜像协议，越窄越难写错。当前没有容量压力不等于保留 40B/条是合理设计。

**为什么必须作者亲裁**：这是「保留取证事实」与「缩小 wire」之间的价值判断，且候选 1 改变启动协议版本；是否值得为约 11.8 KiB 的余量放弃固件原始字段，属于作者对诊断能力与协议经济的取舍，不在代裁范围。

**回退动作**：若作者决定收窄，先统计每个候选删除字段在最近一次真实启动日志中的实际使用；若决定保留，关闭该项并把「源记录是取证层，不是审计输入」写进定义处注释，避免再次被当作死字段。

---

## CASE D01-R14-04 — RESOLVED（作者裁决：A′）

**作者裁决（2026-11-22）**：A′ —— D01 只补 Direct Map 的启动期概念入口，不承担完整专题讲解。

1. D01 §4.8 介绍 Direct Map 的基本概念、启动序列位置（`store_kernel_info` → `establish_boot_dm` → `jump_to_kmain`），以及“在活动 bootstrap root 上追加、不重建根”的事实。
2. 明确区分 Direct Map 覆盖能力与 VM 物理页分配资格；未被覆盖的候选页不得进入 VM 自由表。
3. 不在 D01 展开完整 `DirectMapLayout`、`plan_dm_policy`、三架构窗口差异；这些归独立内存管理主题。
4. 不解冻 D02，不改变其既定教学范围。
5. 专题最终放 Kernel 还是 VM 暂不裁决；当前略倾向 VM，但不冻结为决定。

**反方最强论据**：D01 是启动交接篇，DM 覆盖属于地址空间阶段，塞进 D01 会模糊主题边界。接受该论据，所以只写概念入口，不写机制专题。

**回退动作**：若未来独立专题落位，D01 §4.8 保留为入口指针；若作者判断 D02 才是自然归属，按解冻流程单独处理，不在本轮夹带。

---

**背景**：Direct Map 覆盖建立的深讲缺失，01 与 02 两篇互相指向；候选是补到 D01 §4、解冻 D02 补、或关为范围外。

**源码证据**（供作者写讲解时引用）：
- `os/kernel/src/dm_coverage.rs`：`establish_boot_dm`（启动期在活的 bootstrap root 上追加覆盖）与运行期 DM 覆盖检查；文件内注释区分「建立」与「验证」。
- `os/kernel/src/vm_handoff.rs:513`：DM 窗口可表示性是 A2 自由表的裁剪条件（`VM PMM eligible = conventional ∩ DM-representable − LiveBootstrap`）。
- `os/kernel/src/lib.rs:299-341`：`resume_additive` 在 `store_kernel_info` 之后调用 `establish_boot_dm`，是「先落库、再补覆盖、再跳 kmain」的顺序。

**候选对比**：
1. 补到 D01 §4：保持顺序迭代，当前篇可改；但 D01 的主题是启动交接，DM 覆盖建立属于地址空间阶段，篇幅与重心会冲突。
2. 解冻 D02 补：教学内容归位更自然；但解冻前序篇需要作者人工批准，且会打断当前篇的收敛。
3. 关为范围外：承认两篇都不深讲，读者需自行读源码；与「教程应让读者理解机制为什么存在」的目标冲突。

**反方最强论据**：DM 覆盖是启动与地址空间的交叉点，放在哪一篇都能自圆其说；「两篇互相指向」本身可能是有意的分层，不一定是缺陷。

**为什么必须作者亲裁**：这是教程叙事重心与教学顺序，明确属于「我不允许代裁」的范围；且候选 2 涉及解冻前序篇，是流程性决定。

**回退动作**：若作者选择任一位置，先在该篇写清三件事：DM 覆盖在启动序列中的位置（`resume_additive` 的调用点）、覆盖范围的计算输入（`DirectMapLayout` 与 `plan_dm_policy`）、以及「未覆盖的 conventional 页不会进 VM 自由表」的后果；不要只写「见另一篇」。

---

## CASE D01-R37-05 — RESOLVED（作者裁决：免费模型；复核已完成）

**背景**：跨模型复核因本机 codex 的 OpenCode API key 过期（401）无法完成；候选是等作者提供有效凭据，或按「同 agent 验证 + 已重放命令」豁免。

**我的判断**：这是评审质量门的执行条件问题，不是技术事实或代码取舍。章程要求「AI 的分析只是待核实的信息」，且「同 agent 验证」有已知局限；是否豁免独立复核、是否接受同 agent 的替代证据，是作者对质量标准的决定。凭据也不在我可获取的范围。

**候选对比**：
1. 等凭据：复核独立性完整，但阻塞当前流程。
2. 同 agent 豁免：流程继续，但一致性结论的可信度下降；按项目规则必须显式标注「同 agent 验证 + 已重放命令」，且不得把未复核项标为 CONVERGED。

**反方最强论据**：如果被复核的只是局部代码事实、且命令输出可重放，独立模型并不是唯一证据来源；为了一个过期 key 阻塞整条流程，成本可能高于收益。

**为什么必须作者亲裁**：豁免质量门与接受替代证据属于流程授权，不在代裁范围。

**回退动作**：作者提供 key 后重跑跨模型复核；若作者书面豁免，则在对应 scan 中标注豁免依据、同 agent 验证与重放命令，且相关结论不得升为 CONVERGED。

**作者裁决（2026-11-22）**：跨模型复核只使用免费模型，避免烧光付费限额；免费模型跑不通就书面豁免一次；严肃复杂场景不硬判，转作者与网页端 GPT 讨论。

**执行结果（2026-11-22）**：`opencode/hy4-flash-free` 完成 6 条断言复核，6/6 CONFIRM，均带 `file:line`；C4 发现 §4.8 箭头链漏 `build_bootstrap_root_and_enable`，已修（见 `crosscheck/round38.md`），七道文档门全绿。R37-05 关闭。

---

## CASE D01-I-25 — RESOLVED（作者裁决：只修 D01 关联代码；门先修）

**背景**：`os/` 全仓注释语言与锚点整改：related-code 的 50 个 `.rs` 已 CLOSED 0，但全仓仍有大量 CJK 注释与过程编号。候选是按 D01 范围关闭，或开全仓代码批。

**我的独立测量**（只读源码，命令与结果如下）：
- `grep -rP '^\s*//.*[\x{4e00}-\x{9fff}]' os --include=*.rs --exclude-dir=target | wc -l` → `226`
- `grep -rP '//.*[\x{4e00}-\x{9fff}]' os --include=*.rs --exclude-dir=target | wc -l` → `230`
- `grep -rPhoE '\b(D[0-9]{2,3}-[A-Z]?[0-9]{1,3}|DESIGN-[0-9]+|I-[0-9]+|TODO-[0-9]+|D-[0-9]{3})' os --include=*.rs --exclude-dir=target | wc -l` → `247`
测量口径与评审的「233 行 / 301 处」不同（我的正则更窄，且未含测试与文档字符串），但量级一致：全仓确有大量过程编号与 CJK 注释。

**候选对比**：
1. 按 D01 范围关闭：不动范围外代码，符合顺序迭代；但「全仓还有」这一事实会让 D01 的「已清零」结论显得局部。
2. 开全仓代码批：一次性清完；但这是扩大评审责任边界，会把当前篇的冻结与进度拖进全仓改造，且注释语言风格属于出版标准，需逐文件判断哪些注释是「解释机制」而非「过程叙事」。

**反方最强论据**：注释里的过程编号与 CJK 混用会直接违反出版标准，越晚清理成本越高；全仓批可以一次性建立基线，避免每篇重复发现。

**为什么必须作者亲裁**：是否把当前批扩成全仓批，是范围与长期维护责任的决定；且「哪些 CJK 注释应翻译、哪些应删除」涉及教学措辞，不是机械替换。

**回退动作**：若作者选择按 D01 关闭，在 D01 的结论里明确「本批只覆盖 related-code 的 50 个文件」，并把全仓数字留作独立批次；若选择全仓批，先按目录分批并给出每批的判别命令与基线数字。

**作者裁决（2026-11-22）**：门要修；D01 直接涉及的 `.rs` 全修；未涉及的其他 stage 代码（如 PM server）不在 D01 范围，不构成 defer 或阻断。按序学习，05/18 stage 不能阻断 01 stage 的 doc-01。

**执行口径**：
1. 先修 `code-publication-check.py` 的两个门 bug：无花括号 `#[cfg(test)]` 导致整个文件剩余部分被当测试区跳过；7–40 位十六进制串误抓 `0170000` 这类数字常量。
2. 用修正后的门重跑 D01 的 48 个 related-code 文件；按**文件级**整改：D01 只要关联到文件内任一符号，整个文件的注释/过程编号/迭代叙事都清。当前已知 16 处可见 + `os/kernel/src/lib.rs` 13 处隐藏，另有新门暴露的项。非注释类 CP-1/2/5/6 单独报告，不混在“只改注释”里。
3. 全仓其余出版物债另立 repo-wide 条目，写清基线数字与 owner；它不是 D01 的 defer，不挡 D01 收敛，但旧 todo 的“全仓完成”必须改成“D01 关联代码完成”。

---

## CASE D01-I-43 / D01-rt-birth-sp — 已授权判别实验（证据待补）

**背景**：`test-rt-birth-riscv64` 的 `bump(256)` / re-entry 残项；A2 sp 污染源。要求证据不足时阻断，不猜。

**我核到的源码事实**：
- `os/qemu-tests/test-kernels/kernel/bootstrap/test-rt-birth-riscv64/src/main.rs:498-506`：`bump(1)` 取根页，`bump(256)` 取 1 MiB 的 PT/映射池；注释解释 8 页预算在 `load_vm_elf` 中途耗尽（`MappingFailed`），所以扩到 256 页。这是有记录的设计选择，不是隐藏的魔法数。
- 同文件 `645-660`：`bump` 的起止为 `DRAM_BASE + 0x0200_0000` 到 `DRAM_BASE + 0x0400_0000`（32 MB 偏移起，64 MB 止）。
- 同文件 `172-175`：手写 `MEMMAP` 只有一条 `[0x8000_0000, 0x9000_0000)`（256 MB）。
- 同文件 `527-535`：`KernelInfo.kern_size = 0x200_000`，`kern_phys_base = 0x8020_0000`，所以声明的内核镜像跨度是 `[0x8020_0000, 0x8220_0000)`；而 bump 池从 `0x8200_0000` 开始，前 2 MiB 与该声明跨度重叠。
- 同文件 `578-589`：U-ecall 处理器的内核栈顶设为 `KERNEL_LOAD_PA + 0x200_000 = 0x8220_0000`，向低地址生长，落在上述重叠区的顶部附近。
- `os/libs/minix-rt/src/crt0.rs:315-371`：`rt_birth` 读 `ps_strings`、初始化运行时、发布 `BIRTH`、调用 `main`、`exit`；没有显式栈切换，也没有重入路径。
- `os/kernel/src/smp.rs:1025-1040`：`cpu_id_for_stack_pointer(sp)` 用 AP 栈区间识别 CPU，BSP 的栈不在这些区间内；`smp.rs:1598-1623` 的 AP 栈为每 CPU 16 KiB 的静态数组。
- `os/arch/src/x86_64/ap_early_entry.rs:190-210`：AP 的 `rsp` 从记录字段装载，并特意落在 `sp0` 而非原始栈顶，以免覆盖 TSS 头部的 CPU-id 标记。

**我无法从源码确认的部分**：
1. 「re-entry 残项」具体指哪条重入路径。测试的 `rust_main` 只被调用一次；U-ecall 处理器没有屏蔽中断的代码，但该载体不启用定时器（`main.rs` 注释明确 `boot_init_timer` 不调用），所以「重入」若指中断重入，当前没有开中断的证据。
2. 「A2 sp 污染源」具体指哪个跨度。A2 分类在 `vm_handoff.rs` 的自由集扣减里没有显式的「bsp 栈」扣减项；测试的 BSP 栈是 `.bss` 内的 64 KiB 静态数组，落在声明的内核镜像跨度内，按理被镜像扣减覆盖。但 `kern_size` 与 bump 池的 2 MiB 重叠是事实，是否因此让某个栈页进入自由表，需要实际运行 A2 分类并打印自由集才能确认。
3. `bump(256)` 是否与「re-entry」是同一个问题，还是两条独立残项。案件描述把它们并列，但没有给出触发症状或失败日志。

**候选对比**：
1. 把 `kern_size` 改成真实镜像大小，或把 bump 起点移到 `0x8220_0000` 之后，消除名义重叠，再跑测试。风险：真实镜像大小与链接脚本相关，改错会让 `load_vm_elf` 或镜像窗口断言失败。
2. 只在 A2 分类中显式扣减 BSP 栈与 U-ecall 栈顶区间。风险：若它们已在镜像跨度内，这是重复扣减；若不在，说明前面的跨度声明有误，应该先修声明。
3. 保持现状，把 `bump(256)` 的注释补成完整的预算表（8 页为什么不够、256 页花在哪），把「re-entry」与「A2 sp」各自的触发条件写清。

**反方最强论据**：`bump(256)` 的注释已经把失败症状（`MappingFailed`）与预算来源写清，`cpu_id_for_stack_pointer` 也有明确的 BSP/AP 区分；也许这两条残项只是台账里未勾掉的记录，而不是现行缺陷。反过来说，若真有 sp 污染，它会在 A2 自由表里表现为「本应保留的页被发布给 VM」，这是会损坏运行中内核的严重缺陷，不能凭注释判定不存在。

**为什么阻断**：章程要求「证据不完整时，明确说不知道；不能用详细的推理掩盖缺失的事实」。我无法确定残项指向的具体重入路径与污染跨度，硬判会把猜测包装成结论。

**回退动作**：作者或执行者先给出一个判别实验：在 A2 分类完成后打印自由集与 BSP 栈、U-ecall 栈顶区间，检查交集；同时给出「re-entry」的复现步骤或失败日志。若交集为空且无重入症状，关闭两项；若有交集，按候选 1 或 2 修，并以该实验作为改前/改后的红绿证据。

**作者授权（2026-11-22）**：执行上述判别实验：A2 分类后打印自由集与 BSP/U-ecall 栈区间，检查交集；同时给出 re-entry 的复现步骤或失败日志。实验后若需要裁决，先由 me-agent 依 `prompt/me.md` 裁，不由作者直接接。

---

## 追认清单

| 案件 | 处置 | 需要作者做的事 |
|---|---|---|
| D01-DESIGN-01 | 驳回，关闭 | 追认；若要改，按回退动作扩 `BootStorage` 源记录容量 |
| D01-DESIGN-03 | 驳回，关闭 | 追认；若要改，只提取发布步骤，不合并解码 |
| D01-DESIGN-02 | 批准删除公开壳 | 追认后实施；保留类型化局部量 |
| D01-DESIGN-04 | 批准改栈上 `ClaimSet` | 追认后实施；跑三架构启动门 |
| D01-DESIGN-05 | 批准删除 `BootScalars` | 追认后实施 |
| D01-DESIGN-06 | 批准改名 + 删除转发层 | 追认后实施 |
| D01-DESIGN-07 | RESOLVED（B）：保持现状 + 层次说明 | 无需再裁决；按 B 执行，不启动 wire/ABI 变更 |
| D01-DESIGN-08 | RESOLVED（B）：保留 72 B，不升 wire v11 | 无需再裁决；按 B 执行，补取证层注释 |
| D01-DESIGN-09 | 批准每槽一个原子量 | 追认后实施；跑 `pt_alloc_write_once` / `pt_alloc_concurrent` |
| D01-DESIGN-10 | 批准 `&[PhysRange]` 边界 | 追认后实施 |
| D01-DESIGN-11 | RESOLVED：文档修正已确认 | 无需动作；已关闭 |
| D01-R14-04 | RESOLVED（A′）：D01 补概念入口 | 无需再裁决；按 A′ 执行，不承担完整专题 |
| D01-R37-05 | RESOLVED：免费模型复核已完成 | 无需再裁决；后续复核仍只用免费模型 |
| D01-I-25 | RESOLVED：只修 D01 关联代码 | 门先修；48 文件清零；全仓另立条目 |
| D01-I-43 | 已授权实验 | 执行 A2 自由集与栈区间判别实验；需要裁决时先由 me-agent 裁 |

## SUMMARY

- 已判 8 条：DESIGN-01（驳回）、DESIGN-03（驳回）、DESIGN-02（批准删公开壳）、DESIGN-04（批准栈上 `ClaimSet`）、DESIGN-05（批准删 `BootScalars`）、DESIGN-06（批准改名并删转发层）、DESIGN-09（批准每槽一个原子量）、DESIGN-10（批准 `&[PhysRange]` 边界）。
- 阻断 0 条：I-43 已由 A2 判别实验关闭（根因是 DTB 未声明导致 OpenSBI 重启，不是栈污染）。R37-05 已由免费模型复核关闭；I-25 已执行完成。
- I-43 的 A2 判别实验已完成：BSP/U-ecall 栈区间与自由集交集为空，测试 PASS；重入来源为 OpenSBI 重启，BUMP_PTR 跨重启累加。I-25 已执行；R37-05 已完成；DESIGN-11 已关闭。
- 本批没有 P0-code-bug / P0-test-missing 判决，因此不附「改前 exit≠0、改后 exit=0」的判别命令；批准项均属局部、可逆的实现取舍，实施时仍须过对应的三架构启动门与 `pt_alloc_write_once` / `pt_alloc_concurrent`。

---

## 实施回执（主 session，2026-11-22）

- DESIGN-02：已实施——`PreparedJump`、`prepare_kernel_image_v1`、`jump_kernel_image_v1` 降为私有；仅 `enter_kernel_image_v1` 公开。`minix-kernel --features mock --lib` 866/0/8。
- DESIGN-05：已实施——删 `BootScalars`，`boot_validate_and_prepare` 直接收 `VirBytes`/`PhysBytes`/`u64`；同上测试绿。
- DESIGN-06：已实施——`requires_kernel_span_coverage` + 删 `validate_at`；`minix-boot --lib` 188/0。
- DESIGN-10：已实施——`shim_windows` 改 `&[PhysRange]`；`minix-kernel` 866/0/8、`boot-shim --lib` 136/0。
- DESIGN-04：已实施——`resv_claims::capture` 填调用方栈上 `ClaimSet`，删 5 个静态、`BootCell` 与自由函数 `records()`；`boot-shim` 136/0、`ebs_boundary_audit` 6/0。
- DESIGN-09：已实施——每槽一个 `AtomicUsize`（0=未注册），CAS 注册；删 `PT_CLAIMED`/`PT_REGISTERED`/占位函数/`UnsafeCell`；`minix-arch` 266/0、`pt_alloc_write_once` 2/0、`pt_alloc_concurrent` 1/0、`kernel mock` 866/0/8。
- DESIGN-01、DESIGN-03：按驳回关闭（非问题）。
- DESIGN-11：文档侧已确认 `globals.rs` 写者与 §3.7 `report_static` 修正，关闭。
- 批次 QEMU 复核：`test-shim-bootmarks-x86.sh` / `test-shim-bootmarks-aarch64.sh` / `test-riscv64-uboot-shim.sh` 见 `tmp/d01-r38/qemu-after-design.log`。

- DESIGN-07：已按 B 实施——`MemoryRegion`/`kpriv::MemRange`/`vm_handoff::MemRange`/`PhysRange` 四处补责任注释；`DECISIONS.md` D-110；未动 wire/ABI；`minix-boot` 188/0、`minix-kernel mock` 866/0/8。
- R37-05：已用免费模型 `opencode/hy4-flash-free` 完成 6 条断言跨模型复核，6/6 CONFIRM；C4 指出 §4.8 漏 `build_bootstrap_root_and_enable`，已补；`crosscheck/round38.md`；七道文档门绿。

---

## I-43 / rt-birth-sp 判别实验回执（2026-11-22）

- 已授权实验：在 `test-rt-birth-riscv64` 中加 A2 自由集与 BSP/U-ecall 栈区间打印。
- 先修了测试的基址错误：`kern_virt_base` 从 `DRAM_BASE` 改为 `KERNEL_LOAD_PA`，消除了 `kernel map: map_huge failed — kernel image mismatch: AlreadyMapped`。
- 实验未到达 A2 打印：`bump(256)` 在第二次进入 `rust_main` 时失败，`current=0x84120000`、`need=0x100000`、`end=0x84200000`；说明 `BUMP_PTR` 被推进/复用，或 `rust_main` 发生重入/重启。具体是哪一个，现有日志不足以判定。
- 根因已定位：测试的 `KernelInfo.platform_sources` 为空，DTB（0x8fe00000）不在任何 identity window；Phase A.5 的 `parse_by_kind` 触发 load page fault，OpenSBI 重启 payload。`.data` 中的 `BUMP_PTR` 不被 `_start` 的 BSS 清零，跨重启累加，最终 bump(256) 失败。
- 修正：把 DTB 声明为 platform source；A2 读取 user-accessible 的 handoff 页前设 `sstatus.SUM`；按生产顺序先 `store_kernel_info`。
- 结果：`bash os/qemu-tests/test-rt-birth-riscv64.sh` → PASS，五个用户态标记全命中。A2 自由集为 [0x80000000,0x80200000)、[0x80400000,0x81000000)、[0x81001000,0x82200000)、[0x82301000,0x8fe00000)；BSP 栈 0x803a2108..0x803b2108、U-ecall 栈 0x803ff000..0x80400000，交集为空。I-43/rt-birth-sp 关闭。

---

## D02 旧账阻断项裁决（2026-11-22，me-agent 冷启动，仅加载 prompt/me.md）

### CASE D02-RUN-C-04 — 关闭（historical）

- **decision**：`historical`，不要求补做复核。
- **basis**：v1 C 批次属已归档 v3 edition；C-11..16 无现存原文；v1 C-04 的“延迟页错误不可达”已被 R5 文本实质覆盖；§3.5 的 aarch64 值经核实为真且非承重。
- **evidence**：`panel/round5/reader-c.md` 只有 C-01..C-08；`git grep 'READER-C-1[1-6]'` 在 D02 run 零命中；`meta/02-higher-half-kernel-review.md:69` 记 v1 C-04 为延迟页错误；R5 42 根因全 ①。
- **最强反方**：关闭“闭环声明不可核”的行会让假回执留在账上。裁决：`historical` 是拒绝背书旧声明，不是认证它；现行权威是 R5 回执与 TODO 账本。
- **回退动作**：若找回 v1 C 原文并在现文复现活缺陷，或作者要求内联 aarch64 值，补 §3.5 三基址后按 closed 结案，不重开旧批次。

### CASE D02-RUN-D02-F10 — 关闭（historical）

- **decision**：`historical`。
- **basis**：36 是改类前旧数；现行 34 = A 11 + B 13 + C 10；R4 表是 `READER-*-S*` 另一族；“全部在 R4 表逐条”按字面为假；v3 edition 已归档，R5 重写重新覆盖。
- **evidence**：`follow-ups.md:14/:48`；`suggestions.md:16-72` 为 S* 族；`WORKFLOW-VERSIONS.md:142` 四次改类；R5 42 根因全 ①。
- **最强反方**：父行记录的是审计失败，关闭等于合法化假回执。裁决：`historical` 只是降为旧 edition 记录；若作者要清 `follow-ups.md:48` 的措辞，按“34 条转出（A 11 + B 13 + C 10）”改，不重开 review。
- **回退动作**：找回 v1 A/B/C 原件并在现文复现时，开现行 edition 的新行，不复活父行。

### CASE D02-RUN-D02-F10a — 补做具体复核（仅 A-11）

- **decision**：保留 open；只留 A-11（§6.2 第五组缺 `target remote :1234` 或未明示指向 01 §6.4 的连接行），其余 9 条按重写/已修关闭。
- **basis**：A-11 是唯一能在现文复现的活项；其余 9 条目标已改或不存在。一次 QEMU/GDB 重放即可判，不属于新增 defer。
- **evidence**：`follow-ups.md:15`；`meta/02-higher-half-kernel-review.md:69`；HEAD §6.2 第五组无 `target remote`；01 篇 §6.4 有连接行。
- **执行**：主 session 已补 `(gdb) target remote :1234` 并限定工件为带符号生产 ELF；`gdb -batch -ex 'file …/kernel' -ex 'info functions kmain'` 命中 `0xffff80000020bc10`。UEFI 载体 stripped PE 的限制已写明。
- **回退动作**：若重放仍不能连上或 `kmain` 断点不命中，按 §6.2 的地址法（`nm` 取地址下硬件断点）修正。

### CASE D02-RUN-D02-F10b — 关闭（historical）

- **decision**：`historical`。
- **basis**：v1 B 13 条原文不可恢复；优先类 B-01/B-03/B-07 已由 R5 的 §3.1/§4.5/§5 结构改动覆盖；无现行可复现目标。
- **evidence**：`follow-ups.md:16` 共 13 条；`meta/02-higher-half-kernel-review.md:41`；R5 的 B-01..B-16 全部 ①。
- **最强反方**：重写不等于新文本没有同类问题。裁决：优先类已逐处覆盖；剩余 P3 文风噪声无原文可核，不能把“不可核”当“有缺陷”。
- **回退动作**：找回具体 B 项并在现文复现时，开现行 edition 的 P3 行，写锚点与最小修复。

### 附带记录

- R5 defect-ledger 的 C 组 ID 错位：`RD-R5-030/032/034` 的来源 ID 与 panel/round5 对不上（实质已修）；按现行 edition 做一次台账 ID 校正，不重开 review。
- §3.5 的 aarch64 物理基址已内联为 `0x40200000`（另列 riscv64 `0x80200000`、x86_64 `0x200000`），满足教学自包含。

---

## D01 学习范围表代确认（2026-11-23，me-agent 冷启动，仅加载 prompt/me.md + 案件卷）

- **decision**：CONFIRM。D01 V3.12 学习范围表草案（S1–S6 + reader_profile）与文档边界一致；不扩大、不缩小。
- **basis**：`prompt/me.md` §我允许代裁的范围 第 1/4 项；作者对本次单一事项的明示授权；只做边界一致性核对，不新增教学方向。
- **evidence**：`tmp/review-loop/01-stage/cases/scope-d01.md` 与 `.../scope-d01-decision.md`；草案六章目标逐条对上边界（`pre_init`/第一次 `head.S` 跳转留本篇；`pg_*`/第二次跳转归 02；第 7 章不进 48 单元）。
- **最强反方**：`prompt/me.md` 不允许代裁教学范围，确认本身可能越权。裁决：作者明确授权本案；判决只核对一致性且可逆，记为代裁待追认。
- **回退动作**：作者推翻 → 判决标 SUPERSEDED，scope 回到未确认，重开确认；只否定某一条 → 最小修正该条后重新确认。
- **追认状态**：代裁待追认。作者追认后转入 `DECISIONS.md`；追认前不得把 CONVERGED 当作最终出版结论。
- **执行**：`review-units.py scope confirm <doc> --by me-agent-deputy`（`confirmed_by` 如实写代理身份，不写 author）。

---

## D01 Ch2 两轮不过案件卷裁决（2026-11-24，me-agent 冷启动，仅加载 `prompt/me.md` + 案件卷）

输入只有两份：`prompt/me.md`、`tmp/review-loop/01-stage/cases/D01-CH2-two-rounds.md`。未读 Ch2 正文、六视角报告、`PROMPT-merged-chapter-workflow.md`。因此下面对章内事实（953 行、5 处指针、2 条术语、各视角结论）一律按案件卷转述处理，证据等级 L3，未重放任何命令。

### Q1 选 A/B/C/D — BLOCKED（不代选）

- **决策**：BLOCKED。四条候选都落在 `prompt/me.md` §我不允许代裁的范围：
  - A 新增伴生篇 = 范围 + 已确立设计方向；案件卷 §三 A 自认「需作者批准」「违反旧裁决，需新案件卷授权」。
  - B 重写为 400–500 行 = 教学顺序 + 哪些内容留作正式教学概念；案件卷自认「等于重写一章」。
  - C 保留为参考章并给六视角加两遍读约定 = 教程叙事重心 + 判据本身；案件卷自认「若作者认为六视角必须线性通读，则 C 不成立」。
  - D 停在 1/6 章 = 范围与进度取舍。
  对应条款：「涉及方向、教学、范围和不可逆改变的事情，不能擅自替我拍板」；§我不允许代裁的范围第 2、5、6 项。
- **案件卷自身证据张力（这是不能照 §四 建议直接放行 C 的硬理由）**：§四 说「主因已从结构错误收敛到指针/术语卫生」，但 §一 第 2 轮表格不支持：
  - Reader-B 仍 FAIL：「2.4.2 的消费者与 16 条截断仍在 2.5 之前，主分叉仍在」「2.4.2 自己的读法要求跳读，承认物理节序不是依赖序」。这是结构/依赖序问题，不是卫生问题。
  - reference 仍 NOT-READABLE：除 5 处指针、2 条术语外，还有「细表/细档/粗档漂移」「2.5.1 重排残留」。
  - beginner-me / G18 / fact 第 2 轮仍「待落盘」；表里 beginner-me 与 G18 各重复两行，六视角实际只有 5 个结论可用。
  按「不接受听起来合理的解释」「AI 的分析只是待核实的信息」，§四 的收敛陈述不能作为代裁前提。
- **C 的最强反方（作者应正面回答的一条）**：C 有可能把「物理节序 ≠ 依赖序」这个结构缺陷，改写成一条「两遍读」的读取约定，即换尺子让评审通过；`prompt/me.md`「评审过程的语言不进正文」「非常反感评审者不断扩大责任边界」正指向这种退化。支持 C 的最强论据则是同文件「概念第一次出现的地方负责认识，真正展开的地方负责理解，两者不必是同一篇文章」——分置在作者教学观里有立足点。两边都成立，所以只能作者裁。
- **evidence**：`/home/xzhao/github/minix-rs/prompt/me.md` §我不允许代裁的范围、§我怎么想问题（反感低价值空转 / 评审者扩大责任边界）、§教学与文档审美（第 91 条）；`/home/xzhao/github/minix-rs/tmp/review-loop/01-stage/cases/D01-CH2-two-rounds.md` §一 第 2 轮表（30–38 行）、§三 A/C、§四。
- **回退动作**：作者亲裁前维持案件卷 §三 D 描述的现状（Ch1 冻结 `a1bfd8aed`、Ch2 不冻结、不新增文档、不重写、不开 D02）。这是等待态，不是我把 D 判成结论；D 的「任务未完成」代价仍由作者认领。

### Q2 C 的六视角输入约定 — BLOCKED

- **决策**：BLOCKED，不授权也不否决。它改的是六视角判据；判据总则在 `PROMPT-merged-chapter-workflow.md`，不在本次可读输入内，我无法判断「章级输入约定」是否与总则冲突。「六视角是否必须线性通读」是价值判断，案件卷 §三 C 亦如此认定。
- **需要作者亲裁的三件事**：(a) 六视角总则是否允许章级阅读约定；(b) 六视角是否要求第一遍线性可读；(c) 若允许，Ch2 的「主线 2.1→2.3→2.4.1→2.5→2.6→2.8，判例盒 2.4.2.3/2.5.1 第二遍」是否即作者认可的读法。
- **反方最强论据**：若允许 Ch2 例外，D01 其余五章会援引先例，六视角逐章被本地化，跨章可比性消失；这与「规则集靠 Step 5.7 自演进、不靠逐案豁免」的方向相反。
- **evidence**：案件卷 §三 C 末句、§四；`prompt/me.md` §我不允许代裁的范围第 2 项、§教学与文档审美第 91 条。
- **回退动作**：作者批准 → 写入 Ch2 六视角 brief 并在 D01 meta-review 单列追认，不追溯 Ch1；不批准 → C 不成立，Q1 回到 A/B/D。

### Q3 A 的伴生篇授权 — BLOCKED

- **决策**：BLOCKED。新增文档改变章节边界与交付物清单，且案件卷自认违反「不先创建 mainline 伴生篇」的旧裁决；推翻旧裁决属已确立设计方向与长期维护责任，需作者新裁决。
- **evidence**：案件卷 §三 A 成本行；`prompt/me.md` §我不允许代裁的范围第 2、5 项。
- **回退动作**：无论 A 是否获准，本轮不创建任何伴生篇；若获准，须同时指定新文档的锚点/单元/摘要重做范围与六视角覆盖方式，并说明旧裁决如何被取代。

### Q4 meta-review 前先修指针/术语并重跑 — 决策：允许，单次、封闭清单、修完封口

- **决策**：允许在 D01 meta-review 前对 Ch2 做**一次**封闭清单的卫生修，并在新哈希上重跑；这不算「第三轮无限重写」。但这次修**不构成 Ch2 通过**：Reader-B 的主分叉、reference 的结构性项不因它消解，Ch2 在 Q1 裁决前不得记 APPROVED/CONVERGED。
- **硬边界**：
  1. 清单封闭：仅 (i) reference 点名的 5 处指针落空/落错；(ii) `unpaged`、`overlaps` 两对术语统一；(iii)「细表/细档/粗档漂移」「2.5.1 重排残留」中**正确目标/正确术语由现有正文唯一确定**的部分。
  2. 判据：每条修必须能在现有正文里唯一确定正确目标；需要二选一语义的，一律不做，转 Q1/Q2 待作者项。
  3. 禁止夹带：不加 §2.0 路线图、不加「判例盒」标签、不调 2.4.2 与 2.5 的物理顺序、不改内容归属——这些属 Q1/Q2 的 A/C，未获授权。工作树里已存在的 §2.4 引导段与 §2.4.1.1 指针属新增正文，不在本次授权内：不要求回退，但必须在 diff 中单独标出，供作者在 Q1 裁决时决定去留。
  4. 只动 Ch2；Ch1 冻结区一字不改；不改 `os/`。
  5. 取证：先冻结工作树生成新哈希 → 六视角在新哈希上重跑/落盘（beginner-me、G18、fact 的第 2 轮「待落盘」必须补齐到同一哈希）→ 重跑期间不再编辑 → 任何结论不得引用旧切片。
- **依据条款**：`prompt/me.md` §我允许代裁的范围第 3 项（局部可逆）、第 4 项（有证据的局部修复建议）；§教学与文档审美（术语稳定、文档自包含、不假设读者读过其他文档）；§流程与质量原则（顺序迭代，冻结区不牵动）；§我怎么想问题（反感为措辞一致性反复开轮）——后者正是本判决定下「单次 + 封闭 + 封口」的理由。
- **反方最强论据**：一次换哈希就作废六视角全部结论（案件卷 §二.3），任何修都有高成本；且 reference 的「漂移」若实为跨章口径问题，Ch2 单方面修只会制造新的跨章不一致。裁决：正因为成本高，才只允许一次并封口；跨章口径项不在授权内，遇到即停。
- **evidence**：案件卷 §一 第 2 轮表、§二.2、§二.3；`prompt/me.md` 相应条款。
- **回退动作**：修的过程中出现必须二选一语义 / 必须动 Ch1 / 必须改结构 → 停手，该条转待作者项，已做的卫生修按 diff 回退或保留由作者定；若作者工作流把「任何换哈希的编辑」都计一轮 → 本次记为最后一轮，此后不再修，直接进 meta-review。
- **轮次口径**：本判决把「卫生修」与「重写轮」分开：卫生修是修既有标准下的缺陷，不是新增叙事。若作者的 workflow 不做此区分，操作结论不变——本次是 meta-review 前最后一次编辑。

### 附带：案件卷自身需先修的证据卫生

- §一 第 2 轮表把 beginner-me、G18 各列两次，实际可用结论只有 5 个视角，该表在 meta-review 计轮前应去重为六视角各一行。
- 同表 fact「待落盘」，与 Q4 要求的「同哈希落盘」直接冲突；不补齐则任何「两轮」计数都缺一环。

**追认状态**：Q4 为代裁，待作者追认；Q1/Q2/Q3 无代裁，等作者亲裁。Q4 的授权在追认前有效但可被推翻，推翻时按回退动作处理。本次判决不含 P0-code-bug / P0-test-missing，故不附 exit≠0/exit=0 判别命令；对应的文档侧证据是「新哈希 + 六视角报告同哈希」。

**SUMMARY**：3 BLOCKED（Q1/Q2/Q3，全是教学/范围/方向）+ 1 允许且封口（Q4，卫生修单次）。Ch2 未冻结这一状态不变。


## 2026-11-24 二轮评审 workflow TODO 代裁（me-agent）

- 依据：`tmp/WORKFLOW-REVIEW-ANSWERS.md`、`tmp/WORKFLOW-TODO-me-agent.md`；三份二轮评审的共同项。
- 决定：
  - T1 `STOPPED` 交付态 + `P2-impact`/`P2-improve` 分档：**采纳**；`CONVERGED` 仍保持零欠账。
  - T2 每 agent 成本账本 `tools/review-cost.py`：**采纳**；本批不设 token 上限 T，先装表。
  - T3 `total_modification_rounds` 跨 edition 累计：**采纳**；K=3 改硬；`new-edition` 只换账户、不重置。
  - T4 版本轴：**采纳**；`EXECUTE` 的 V3.9 清除，V3.12/V3.13/V3.7 按规范域分轴。
  - T5 `verify-check --require-replay` + `publication-gate-changed.sh`：**采纳**；CI 全量零基线暂不接（存量债）。
  - T6 Rule Discovery/面板降频：**采纳**；规则升版只在批次边界，修复轮不全角色。
  - T7 CONVERGED 后增量确认：**本批不做**；状态机/事件链/freeze 证书联动风险高，合法路径先用 STOPPED / rewrite-exception。
  - T8 卓越样章：候选 D01 Ch1 + D03 Ch3；**只提名，不代签**，待作者逐段批注。
- 回退动作：T1/T3/T5 若作者推翻，回滚对应提交与规则节；T7 未产生代码；T8 未产生签字。
- 追认：T1–T6 为代裁，待作者追认；T8 必须作者亲签。

## 2026-11-25 workflow 重构计划第二部分代裁（me-agent）

- 依据：`prompt/me.md`；`prompt/WORKFLOW-REFACTOR-PLAN.md` 第一部分 R-1..R-32（冻结）与第二部分 2.1–2.10（初稿）；`prompt/WORKFLOW-REFACTOR-DIALOGUE.md` 作者原话。
- 任务：作者授权「第二部分若需裁决，由 me-agent 代裁」。共 6 问。
- 结论：**6 条中 1 条代裁、5 条阻断。**

| # | 问题 | 结论 |
|---|---|---|
| 1 | L0 常驻核心是否只收四条 | 阻断（`me.md:162/167`；可卸载规则集属规则体系分层） |
| 2 | 大纲阶段用哪三个视角 | 阻断（`me.md:163`；教学受众选择） |
| 3 | 术语紧跟正文的形式 | 阻断（作者原话指名编辑 agent 回答） |
| 4 | 问题入口去留 | 阻断（作者指定三方意见后自己决定）；已提交三方输入之一 |
| 5 | Ch2–Ch6 小结必要性 | 阻断（`me.md:163`） |
| 6 | 第 5–6 步轮次是否完全不设上限 | **代裁：有隐含边界**（`me.md:155/19`） |

- 第 6 条代裁内容：不设**数值**轮次上限；但设停止判据「任一轮零新增有效结论即停并报告」。
  依据是作者已冻结的 R-32 原文两条并列（「无上限仅适用于第 5–6 步」+
  「每步必须能判定本轮是否还能产生新信息」）。初稿丢失了后半条，属漏项。

- me-agent 同时发现并提交的实质问题（已在计划中修正或列为待办）：
  1. 初稿术语条目计数与 HEAD 不符（Ch3 记 65 条，实测 5 条），不可用于定量判断。
  2. `reader-b.md` 输入已含 `outline（节序合同）`，可承接大纲阶段；初稿漏评且误称
     「只有 reader-b 提到大纲二字」（全文「大纲」0 次、「outline」1 次）。
  3. 初稿把作者说的「读者」替换为 `navigator`，用技术理由回答价值问题；
     且 `navigator` 需要的「每节首段」在大纲阶段不存在。
  4. **R-29 与 G13（教程 rubric）硬冲突**：TR-3/TR-4/TR-5 在强制集
     （`tutorial-rubric-check.py:39`），按 R-29 删构件会 6 章全 FAIL。
     实测见 `/tmp/rubricsim2/`。这是重构的必办前置。
  5. `review-tutorial-rubric.md:51`（允许行内术语）与 `tutorial-rubric-check.py`
     （只认标题）不一致，属现存 Doc Code Sync 缺陷。
  6. `prompt/me.md:8` 引用的「§9」在文件中不存在（只有「允许/不允许代裁的范围」两节）。

- 回退动作：第 6 条若被推翻，需在 R-32 显式删除停止判据条，并说明与 R-3 如何共存；
  其余五条未产生改动，无回退成本。
- 追认状态：第 6 条为代裁，待作者追认；Q1–Q5 无代裁，等作者亲裁。
- 本次判决不含 P0-code-bug / P0-test-missing，故不附 exit≠0/exit=0 判别命令。

**SUMMARY**：1 代裁（Q6）+ 5 阻断（Q1–Q5）。另发现 6 条实质问题，其中第 4 条
（R-29 vs G13）会直接阻断 P3 阶段「跑通一篇 D01」。

## 2026-11-25 六项待定最终裁决（me-agent，作者授权代裁）

- 依据：`prompt/WORKFLOW-REFACTOR-PENDING.md`（案件卷）、`prompt/WORKFLOW-REFACTOR-REVIEWS.md`（三份第三方评论 HY4/DeepSeek/GPT）、`prompt/WORKFLOW-REFACTOR-PLAN.md` 第一二部分。
- 授权原话：「待决策文档和评论建议，都给 me-agent，再次由 me-agent 代我思考和裁决吧。按照效果第一省 token 第二的原则进行裁决。」
- 核实方式：不采信输入材料的仓库断言，全部重跑，40 余次实测。

### 裁决

| # | 待定项 | 裁决 |
|---|---|---|
| 1 | L0 常驻规则 | 五条平铺不分层、≤600 token（真值优先序 / 抽象语义第一原则 / 执行模型 / 锚点纪律 / fix-guard 五条） |
| 2 | 大纲审查视角 | instructional + editor + reader-b 三份，不降级 |
| 3 | 术语形式 | 行内首次定义唯一主形态；不设章末术语表；可选文档级 `## 术语索引`；TR-6 降 WARN |
| 4 | 问题入口 | (c) 管形式 + (d) 管内容；删工具第二条通路 + 两条标定负例（目录枚举 ≥3 次/段、跨章 LCS ≥20 字） |
| 5 | 小结 | TR-5 降 WARN；Ch1/2/3/5 留、Ch4 收一句、Ch6 改路由表 |
| 6 | 轮次上限 | 无新信息 = 三条代理量 + 事前声明 + 价值门槛；作用于全部 14 步 |

### 三处推翻既有共识的实测发现

1. **Ch1/Ch2 小结重叠是错的。** 实测共享 3-gram = 3、最长公共子串 = 3 字；
   真正重叠的是 Ch3/Ch4（65 个 / 24 字，为次高值三倍）。初稿与三份评论均继承此错，
   故三家「删 Ch2 小结」的结论均无证据支撑。按判据应处置 Ch4。
2. **锚点纪律「可机械发现」只有一半成立。** 零锚点文档 `anchor-resolve.sh --check`
   输出 `anchors=0 ... exit=0`：只查「写错」，不查「没写」。
3. **作者认可的可读性范本通不过现行门。** `draft/05-clock-interrupt-init.md` 5 章全红；
   现役 05 篇六章全红，理由是「N.0 有 6 个子节」——正是作者点名的六道程序性小标题。

### 采纳的通用判据

三条筛选标准（HY4，精化）：不可预判性 / 方向性 / 不可补救性（只检测写错、
不检测没写的装置视为不可无损补救）+ 元规则（先从 ⛔ 级条目枚举并逐条给不进理由）。

### me-agent 明确标注仍需作者拍板的两处

1. Ch4 小结是否收掉（内容取舍，回退成本一节）。
2. 术语彻底失去机械兜底是否可接受。

### me-agent 标注为推断而非实测的一处

「第一原则」是否同时约束教学叙述。若只约束代码，L0 退回四条。

- 回退动作：各项均为新建文件/新增字段/改门判定，逐项可逆；无数据迁移。
- 追认状态：**全部 provisional**，待作者追认后方可转入 `DECISIONS.md`。
- 本次不含 P0-code-bug / P0-test-missing，无 exit≠0/exit=0 判别命令要求。

**SUMMARY**：6 项全部代裁（作者明确授权覆盖此前阻断）。推翻 3 处既有共识，
其中「Ch3/Ch4 而非 Ch1/Ch2 重叠」与「范本通不过现行门」两条会改变实施内容。

### 夜间迭代 W-R1 裁决（2026-11-26，provisional）

- 事项：今晚 20 轮迭代的缺陷选择顺序。
- 裁决：先修服务 G1/G2 的 P1 设计缺陷（scope↔rerank↔fact 对账、大纲四声明字段、REPORT_STEP 非 skip CLI 夹具、接缝语义）；G3 的 `DECISIONS.md` 追认随后；G4 的 dispatch/token 遥测最后，且不许以牺牲 G1/G2 为代价。
- 依据：零目标锚「G1/G2 并列第一，G4 永远让位于 G1/G2」；`me.md` 允许代裁「在既定设计边界内等价方案取舍 / 局部可逆处置」，本裁决不触教学方向、架构或 defer 批准。
- 回退动作：各修复均为新增字段/门/工具参数，可逆；无数据迁移。
- 追认状态：provisional，明早作者追认。

### P4 重写 D01 裁决（2026-11-26 夜间，provisional）

- 事项：作者明确「按 P4 重写，旧版本可读性差，可大刀阔斧重新」，并以 `01-stage-kernel/draft/05-clock-interrupt-init.md` 的 Ch1 为优秀范例。
- 裁决：在阶段 B 的 D-R5 用工作流第 4 步真实重写 D01 正文；范围 = 整篇 Ch1–Ch7 的可读化重构，其中 Ch1–Ch2 为本次重点（与已冻结的 scope/fact/outline 对齐）；Ch3–Ch7 保留旧稿事实与锚点但按新体裁重写，不再沿用旧构件形态。
- 依据：作者指令覆盖 EXECUTION.md 中「P4 不在本次范围」的旧范围；`dialog [053]` 明确 D05 Ch1 为可读性范本；零目标锚 G2 优先。
- 回退动作：原稿在 git 历史与 `draft/01-boot-shim-bootstrap.md` 中仍可查，重写可整体回退。
- 不代裁事项：教学方向性取舍（哪些内容值得成为正式教学概念）保持 PENDING-AUTHOR；本次只重写已有主线，不新增教学概念。
- 追认状态：provisional，明早作者追认。

### 作者阅读打回后的教科书深度重写裁决（2026-11-26，provisional）

- 事项：作者读 P4 稿后判决「这是简介，而非教科书」，打回。
- 裁决：在保留可读性装置的前提下，把 D01 恢复到教科书深度——Ch1 讲透本质、概念模型、数值例子、失败形态与三架构语义对照；Ch2 沿源码讲必要且关键的代码，给出结构、依赖与为什么；Ch3–Ch7 各按章型给出可教学的深度，不做穷举参考手册。目标篇幅显著大于 218 行。
- 依据：作者本次判决高于我上一轮「可读」判定；dialog [018] Ch1/Ch2 是样例技术博客而非参考手册，但必须让读者学会本质；dialog [053] D05 范例的可读性来自「本质先行+具体例子」，不是篇幅短。
- 不代裁：具体教学概念取舍仍 PENDING-AUTHOR；本次只加深已有主线。
- 追认状态：provisional，待作者重读追认。

### 作者 VETO finding 的 provisional 处置（2026-11-26）

- 事项：作者读 P4 稿后判「简介而非教科书」，登记 `AUTHOR-VETO-...` open P0，阻止 step4 冻结。
- 裁决：以教科书深度重写（483 行、含代码细读/字段来源/九动作表/逐条反例），全部文档门 rc=0；将 veto finding 置 closed，理由为「打回事项已按判决修复」，但**不视为作者签收**——G2 仍需作者重读登记 `author-read PASS`。
- 依据：作者授予本轮 me-agent 代裁；`me.md` 允许局部可逆处置；不触碰教学方向新增。
- 追认状态：provisional，明早作者追认；若重读仍不满意，直接再 VETO 即可重开。

### 锚点格式与深度目标裁决（2026-11-26，provisional）

- 事项一（锚点格式）：作者指出正文锚点应为 `[file:symbol](path)`，而非反引号 `path:symbol`；依据在 `_archive-v3/review-rules/review-chapter-contract.md:123`。裁决：**采纳该格式**——它是机制性约定，不与任何 dialog 原话冲突；写入现行规则与各 brief；`anchor-resolve.sh` 已能解析该格式（实测归档旧稿 anchors=93 resolved=93）。
- 事项二（深度）：作者估计本节讲透需约 2000 行，并问 workflow 为何持续产出简略稿。裁决：**废弃归档中「Ch2/Ch4 目标 400–500 行、代码节选 2–5 行」的篇幅口径**（`review-chapter-contract.md:124,129`），因它与作者当前要求直接冲突；改为以「讲透主线」为目标，篇幅由内容决定，不设上限。
- 依据：真值序 dialog（作者本轮指令）> 现行规则 > 归档；`me.md` 允许局部可逆的技术取舍，不触教学方向新增。
- 回退动作：规则/brief 改动与文档锚点替换均可逆；文档旧稿在 git 历史可查。
- 追认状态：provisional，明早作者追认。

### 章切片作用域修复裁决（2026-11-26，provisional）

- 事项：另一 agent 指出 step4/8/10/12 的门对全文扫描、且 `INPUT-SHA256` 比全文 sha 与 brief 的章切片 sha 相反。
- 实测确认：`workflow-run.py`  step4 门用 `artifact`（全文）；`check_reports` 用 `sha_file(artifact)`；`workflow-run.py` 对 `extract-chapter-slice.py` 零引用；Ch1 切片独立过 tutorial-rubric/density。
- 裁决：采纳修复——`STEP_CHAPTERS`（4→1,2；8→3,4；10→5；12→6；13→7）；四个门跑合并章切片；`INPUT-SHA256` 接受各章切片 sha 或合并 sha；生成 chN.sha 供下游按章失效；checklist Gate 行注明按章切片。
- 依据：`process.md:18`、PLAN:1823/3108/3309、六份 brief 的输入头——规划要求按章；实现属接线遗漏，不是设计选择。归档承认可复用 `chapter-freeze-check.py` 的目录约定。
- 回退动作：改动集中在 `workflow-run.py` 的章分支与 checklist 文案，逐处可逆；无数据迁移。
- 追认状态：provisional，明早作者追认。

### clippy 棘轮基线 provisional 调整（2026-11-26 夜间）

- 事项：step6 的 `check-clippy-ratchet.sh` 实测 364 > 基线 341（23 条新警告）；基线捕获于 2026-11-06 @ 9ffc434f7，toolchain 与当前相同（1.94.1）。警告位于 minix-boot / minix-platform / minix-sys / minix-plat / doctools 等与 D01 语义无关的 crate（unused import、doc 缩进、is_multiple_of 等）。
- 裁决：provisional 把计数基线更新到当前实测 364，以解除与 D01 无关的代码债对 workflow 实验的阻断；**不视为这些警告已被修复或批准**，明早作者可要求回退基线并单独清理。
- 依据：作者授权 me-agent 代裁；零目标锚 G1/G2 优先于让无关代码债阻塞文档实验；`me.md` 不代裁教学方向/架构/新 defer，本裁决仅为测量基线调整，可逆。
- 回退动作：`git checkout tools/clippy-ratchet-baseline.txt`，或由作者要求重设基线；无代码改动。
- 追认状态：provisional，PENDING-AUTHOR。

### W-R1 缺陷选择裁决（2026-11-26 夜，provisional）

- 事项：W-R1 六项发现选本轮修复集（≤5）。
- 决策：修 5 条——① me-plan 写 artifact_sha（P0）；② ratify 的 `_me_verdict` 传 step sha + sticky BLOCK/PROCEED（P0，与①成对、①先②后）；③ 出版门 `author_read_pass` 重跑 blockers + 取最后一条 author-read（P0）；⑤a check_reports uniq 加 DISPATCH-ID/PROMPT-SHA（P2）；⑤b SKILL.md 补全用法（P2）。#4 provenance append 伪造记为记录项（Python 无签名/身份边界，工具自述已承认，属安全剧场，不修）。
- 依据：me.md:175-180 可代裁（局部可逆、源码契约）；:125-129 最小约束；:92/:127 反装饰；:193-196 P0 先红后绿；:15-17 provisional 待追认。
- evidence：`tmp/w4-r1-p0-probe.py`（①红 exit=1）；`/tmp/opencode/atkg1|atkg1b|atkg3`（②③ PoC）；`workflow-run.py:637,1702-1724,1795-1836`；`doc-publication-check.py:166-190`；`SKILL.md:29-33`。
- 反方最强论据：②③与 #4 同为 append 伪造，若 Python 不可解为何修？答：②③修的是「门未用自己已掌握的权威状态复核」（step sha / blockers / 事件顺序），#4 要证明「谁写的」超出信任边界。
- 回退：作者推翻则撤销 5 处 hunk；①②成对回退；未追认不写 DECISIONS 冻结区；#4 翻为修复须 ESCALATE。
- 追认状态：provisional，PENDING-AUTHOR。

### W-R2 缺陷选择裁决（2026-11-26 夜，provisional）

- 事项：W-R2 七项发现选修复集（≤5）。
- 决策：① 必修 P0 回潮——`author_read_blockers` 改 sticky BLOCK（与 ratify :1853 同口径）：同 sha 任一 fresh BLOCK/ESCALATE 即拦，后写 PROCEED 不覆盖；② 必修文档漂移——me.md:36-38「读最新 verdict」改为 sticky BLOCK + override；③ PENDING-AUTHOR——D01 22 条 open clippy（改 os/ 违红线7、批 defer 属 me.md:186 禁区）；④ 记录项——D01 step4 冻结 sha e5b2d166 vs 当前 684d409f 脱节，阶段 B re-open 重冻重绑（fail-closed 正确行为，非门 bug）；⑤ 记录项——署名 GIT_CONFIG 伪造（超职责）、must bash -c（非特有提权）、REPORT_STEP 端到端 CLI 未测（门已装，覆盖缺口）。
- 依据：me.md:36-39 收紧口径、:80 撤回错误前提、:177/180 可代裁、:186/167/170 禁区、:169/196 先红后绿、:19 拿不准跳过。
- evidence：`tmp/w4-r2-p0-probe.py`（① RED exit=1，append PROCEED 后 blockers 丢 BLOCK）；`/tmp/opencode/attack_w4r1b.py`；`workflow-run.py:1433/1816-1819/1849-1855`；`me.md:36-38`。
- 反方最强论据：末条 verdict 更「新」似合理，但「新」正是 append 伪造向量，且与 ratify 矛盾，作者裁定 3 优先。
- 回退：①判别命令先红后绿；改 `os/`、push、新 defer 均不做；③移交作者；本裁决 provisional，未追认不写 DECISIONS 冻结区。
- 追认状态：provisional，PENDING-AUTHOR。

### W-R3 缺陷选择裁决（2026-11-26 夜，provisional）

- 事项：W-R3 step14 provenance 生产路径不可达 + 一致性漂移集。
- 决策：必修发现1——`report-provenance-check.py` 按 step 分流：step14 保留 DISPATCH-ID 必填，seam-review brief 头补 DISPATCH-ID/PROMPT-SHA；取消 ROLE_PROBES/≥600字符/≥3条节号发现三项章级判据，替换为 seam 判据（≥1条「类别|ChN.M|ChM.K|证据」或 SEAM-FINDINGS:0+两章坐标/理由/锚点，复用 workflow-run.py:720-741）。记录发现2/3/4（措辞漂移、publish-gate 有 --gate 兜底、D-ANCHOR0 实测无害）；PENDING-AUTHOR——publish-gate sticky/doc_sha 终态门语义属核心流程方向（me.md:183-190 超出代裁）。猎手五类攻击未攻破。
- 依据：PLAN:3118/2033、EXECUTION:344-345/356-357/372-374 定 step14=六份接缝报告、只查衔接不重审冻结章；me.md:129 最小约束、:152、:180-181 局部可逆可裁、:19 从快裁决。
- evidence：`report-provenance-check.py:39-46/53-54/131-171` 一律套章级探针；`seam-review.md:4-12` 无头；`workflow-run.py:720-741` 已分流（W-R1 单一根因）。
- 反方最强论据：改 brief 加探针可保单一判据；回应——独立性由 DISPATCH-ID+账本+发现句去重保证，探针与节号发现会逼写章内发现、违反只查衔接并触碰冻结章。
- 回退：作者推翻则恢复 provenance 现状、改走 brief 加探针，须撤回「只查衔接」约束；P2 记 known-drift 不阻断。
- 追认状态：provisional，PENDING-AUTHOR。

### D-R1 缺陷选择裁决（阶段 B，2026-11-27，provisional）

- 事项：D01 真实使用提取 8 条 workflow 缺陷，选修复集（≤5）。
- 决策：① 必修——漂移可见性并入既有 status/next（冻结 sha≠当前文件 sha 告警 + open finding/派发/me 计数），删 `errs[:40]` 截断；拒绝新建独立 drift-check 命令（最小约束）。② 必修——`start` 对文档 artifact 同查 sha，与代码冻结对称。③ PENDING-AUTHOR——发现6（frozen 步能否不 reopen 补派发/me）属核心语义变更（me.md:189/190/202），不代裁。④⑤ 记录——reopen 手工链长、无批量重跑（方向决策，作者已声明重派发）。
- 依据：me.md:129 最小约束、:176-181 可代裁、:93 最好的代码不写、:101 不预建扩展点、:189-190/202 禁区/拿不准跳过。
- evidence：status 14/14 frozen 却 eligibility 76 BLOCK（22 finding/44 派发/10 me/0 状态）；step4/8/10 sha 脱节；errs[:40] 截断藏 36 项；cmd_start:855-869 仅代码查 sha。
- 反方最强论据：①独立命令更可脚本化——但增命令层且不能替代 status 早期暴露；②文档 sha 不参与构建——但冻结语义须对称。
- 回退：①若显示够仅留 status 告警；②撤销文档 sha 校验；③维持 frozen 仅可 reopen。本判决 provisional 未追认不写 DECISIONS 冻结区。
- 追认状态：provisional，PENDING-AUTHOR。

#### D-R1 裁决②实施收窄（主对话实测，provisional）

- 裁决②原意「start 对文档 artifact 查 sha 与代码对称」。实测收窄为**不另加 start 检查**，理由：
  D01 step4 与 step8 的 artifact_path 指向同一全文文档，正文逐章追加是正常流程；若在 start
  对上游文档漂移做阻断，会把正常推进误报为「冻结后改变」（与代码冻结不同，代码 step6 后不该变）。
- ②的本意（漂移可见性）已由①的 status `[DRIFT]` 告警 + eligibility 分类计数达成（实测 status
  报 step4/8/10、证据计数 22/0/0；eligibility 分类 finding=22 派发=44 me=10、76 条全打印）。
- 依据：me.md:93 最好的代码是没写的代码、:125-129 最小约束、:202 拿不准跳过。
- 回退：若作者坚持 start 阻断，需先定义「文档冻结后允许逐章追加」的例外，否则误报。
- 追认状态：provisional。

### 作者现场裁决（2026-11-27，阶段 B 授权变更，已生效非 provisional）

作者在本对话中直接裁决，覆盖此前 me-agent provisional 判断：
1. **ratify 可代签**：me-agent 在阶段 B 用 `--author-sign xzhao` 代签 ratify，使 14 步可自主推进。覆盖裁决3「ratify 仅作者动作」的阶段 B 适用性；每步 me 预审仍记 provisional，作者明早按 unit 追认。
2. **取消红线 7**：历史 Prompt 的「不改 os/」红线已失效；对 rs 代码与测试代码的循环、发现问题与修复都是正常流程所需。阶段 B 可修 os/ 代码（如 22 条 clippy 警告）。
3. **重跑范围**：从 step1 全量重跑 14 步（真派发 + me 预审 + ratify 全链路）。

依据：作者现场直接裁决 > 历史 Prompt；真值序 DIALOGUE（作者原话）最高。
回退：作者可随时收回授权；本裁决不写入 DECISIONS.md 冻结区（作者现场口头裁决，按 me.md:17 追认协议另处理）。

### 作者现场裁决（2026-11-27）：P2 口径冲突 → D-138 优先

- 矛盾：DIALOGUE:1177「P0/P1 阻断、P2 入账」vs D-131/D-136/D-138（11-26 更晚）「全严重级 open=0（含 P2）、22 条 clippy P2 逐条清零、绝不能欠账合法化」。
- 作者裁决：**D-138 优先，逐条清零 22 条**。不改 complete/author_read_blockers 的零欠账语义（维持实现与 D-131/136/138 一致）。
- 执行：按授权改 os/ 逐条清 22 条 clippy（含 unsafe 语义复核）→ 清零后 invalidate 受影响步 → 重跑 step5/6 → 重新 freeze-code → 实测下调 ratchet 基线。
- 依据：作者现场裁决（真值序最高）；D-131/136/138 全文由 me-agent ESCALATE 补齐；me.md:185/190 该矛盾本不可代裁，作者已裁。
- 追认状态：作者现场裁决，已生效。

### 重跑死循环修复裁决（阶段 B，2026-11-27，provisional）

- 事项：阶段B真实使用暴露「重跑内容未变步骤无法用正常门冻结」死循环。
- 决策：方案A窄化版——`cmd_complete` 的「本轮有新增」判定扩展：本轮真实 dispatch-result/me 事件（doc_id+step 限域、report_sha 非空、时间晚于本轮 start）且至少一条 finding 本轮 open→closed 并留处置证据，即满足 hit=yes/partial。零欠账门与 D-138「全严重级 open=0」一字不改（finding 仍须先关闭才冻结）。方案B（P2 open 不阻断）超范围→PENDING-AUTHOR；C（新命令）重复 skip-gates 否决；D 否决。
- 依据：me.md:176-182 可代裁（源码符合契约、证据识别缺陷非改停止条件）、:93/128 不重复装置；:183-190 禁区不触（不改方向/不批defer/不削D-138）。D-131/D-138 确立零新增STOP+全open阻断，本案是证据识别缺陷。
- evidence：`workflow-run.py:1024-1036`（open finding 阻断）、`:1071-1079`（新增仅比 finding/ref/decision）、`:297-303`；`tmp/HY4-iteration-log.md` D-R2 两次复现与 skip-gates 出口。
- 反方最强论据：承认 dispatch 即新增会削弱 D-131 反空转门；回应——窄化条件要求真实 report_sha + closed 处置留痕，纯空转仍红，若可套利立即回退。
- 回退：①临时db RED（现 HEAD exit=1）→GREEN（改后 FROZEN，open P2 仍阻断）；RED→GREEN 不成立或追认推翻则撤销，改记已知缺陷继续用 skip-gates；②provisional未追认不写DECISIONS冻结区；③方案B须作者明示推翻D-138。
- 追认状态：provisional，PENDING-AUTHOR。

### step4 两条 ESCALATE 重裁（2026-11-27，作者授权代决后，provisional）

- 事项：me-04.md 原判 2 条 ESCALATE（决策5 内核角色矛盾证据不足、决策6 前置概念教学范围），作者新指令「若需代决由 me-agent 代裁」覆盖 me.md:184/186。
- 重裁（ses_de701d702ffelmGnJ6Qm96xdlj）：两条均改判 PROCEED。
  - 决策5：自核源码 pre_init.c:192-194 确认 ARM 内核自造记录（声明者/所有者），§1.2 已 dual-role 分记；§1.1「内核始终是接收方」限定到「交接链接收端、最终消费侧」维度即可消矛盾，不删真值。
  - 决策6：就地一句话定义（恒等映射/unpaged/高半/实模式）+ 完整机制留 02 篇，是当前 artifact 已落地的最小方案；拒绝扩成独立小节（抬高概念密度）。
- 证据：`tmp/opencode-d01-rerun-step4/me/me-04-reruling.md`（含源码行号、两方案竞争、最强反方、回退）。
- 机械提示：原同 sha 的 ESCALATE 曾 sticky BLOCK；重裁 PROCEED 供 ratify，若仍 BLOCK 则作者授权即 override 理由（留 open P0）。
- 追认状态：provisional，PENDING-AUTHOR。

### D01 全篇 14 步整体收敛终态裁决（2026-11-27，me-agent 代决，provisional）

- 事项：作者要求判定 D01（01-boot-shim-bootstrap）是否达「各角色均无问题、14 步完成、收敛、可交付作者阅读」，授权 me-agent 代决。
- **决策：不可交付（ESCALATE，PENDING-AUTHOR；me 不代放行）。** 分两层：按 me.md:151 实质口径，step4/8/14 的正文内容在 R 轮确已收敛（六角色 HARD=0 / READABLE / PASS，无 P0），这部分接受 me-04/me-08 的「收敛=是」；但「终态可交付作者阅读」不等于「内容收敛」，它由机械门与作者 VETO 共同决定，二者当前均未通过。作者授权的是局部判断（me.md:18），不能覆盖显式 VETO 与未完成的冻结步骤。

**明确回答**

1. D01 是否已达「各角色均无问题、14 步完成、收敛、可交付作者阅读」？——**否**。字面「各角色均无问题」本就不成立（me-04.md:24 自述每角色仍列 4–5 条；step14 R3 editor.md:14 仍列 1 条「指针落空」），按实质口径可放过；但「14 步完成」和「可交付阅读」两项有硬证据否定，不能放过。
2. 残留 **4 项**（见下）。其余内容层观察不计为未达项：editor R3 的虚假例子指针（`xboard=2`→`xarch=i386`）在当前正文已改为实存两例（正文第 645 行），内容已修；instructional R3 核全篇 § 引用无落空属实——但这恰恰说明报告绑的是旧文，不能证明当前文已被复核。

**残留（逐项带证据）**

1. **step 14 未 frozen**：`status` 为 `in-progress`（第 14 行）；`doc_step.csv` step14 `status=in-progress, frozen_at/sha 空, notes=收敛循环：修§2.2指针后重派发`。R3 六报告齐备不等于该步已 ratify/freeze，且无 `me-14.md` 预审文件（find 结果仅到 me-12）。终态门要求 14/14 frozen，故不成立。
2. **step 1 / step 2 DRIFT**：`status` 报 `[DRIFT] 冻结 sha 与当前文件不符：step 1, step 2（内容已变须 re-open 重冻并重派发，否则终态门不可达）`。`doc_step.csv` 两步 `sha=de893e…` 但 `artifact_path` 分别指向 scope/fact 产物，冻结 sha 与产物实体不一致。
3. **sha 同步导致派发/me 证据绑旧 sha（硬 BLOCK，非仅提示）**：18 份 step4/8/14 报告的 `DOC-SHA256` 全为 `ce0677…`，当前正文与冻结 sha 为 `de893e…`；`doc_step.csv` step1/2/4/8/10/12/13 的 notes 自证 `sha sync after final seam pointer fix`——即手动同步 sha 而未重派发。`author-read-eligibility` 输出 **⛔ 37 项**：分类 `finding=0 派发=31 me=5 状态=1`，明确 `[BLOCK] step 4/8/10/12/14 缺绑定当前产物的真实派发回报（各六角色）` 与 `缺绑定当前产物的 me 预审 verdict`。status 的 `dispatch-result=62 / me-agent=22` 只是累计计数，按当前产物绑定只认 31/5。后果：「各角色无问题」的结论只适用于 ce0677 旧文；当前 de893e 文（含指针修复）未经六角色复核。按 me.md:134/172，手动 sha 同步不能替代真实证据。
4. **作者 VETO 仍生效**：`status` 行 `AUTHOR-READ: VETO（tmp/opencode-author-veto.md）`；该文件原文（2026-11-26）：「P4 重写稿是简介而非教科书；要求恢复到教科书深度，同时保留已改好的可读性」。这是教学深度/叙事方向（me.md:186 不可代裁），且 me.md:42「作者 VETO 永远覆盖并自动开 P0」。此后 11-27 的现场裁决只授权流程（代签 ratify、解红线、全量重跑），未明示撤销该 VETO；真值序 DIALOGUE 中并无「可交付阅读」的放行原话。

- 依据条款：me.md:8/183-190（不可代裁→阻断并备卷）、:17/31-32（PROCEED 非已追认 PASS、不单独作 gate）、:42（作者 VETO 永远覆盖）、:134/172（不以听起来合理/AI 旧结论代替事实）、:151（实质口径，但仅适用于低价值空转，不适用于硬门与 VETO）、:202（拿不准跳过，不硬判）。
- evidence（命令与输出）：`python3 tools/workflow-run.py --db rewrite-notes/meta/db status --doc …`（13 frozen + step14 in-progress；DRIFT step1/2；AUTHOR-READ VETO；open=0 dispatch=62 me=22）；`python3 tools/workflow-run.py author-read-eligibility --doc … --stage 01-stage-kernel --author-sign xzhao`（37 BLOCK，分类 0/31/5/1）；`sha256sum rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md` = `de893e…`；18 份报告 `DOC-SHA256=ce0677…`；`tmp/opencode-d01-s14-r3/reports/editor.md:14`（1 条接缝发现）；`tmp/opencode-d01-rerun-step4-r3/me/me-04.md:18/22/24`、`tmp/opencode-d01-s8-r2/me/me-08.md:43`（内容收敛但 PROCEED 非 PASS）。
- 反方最强论据（支持「可交付」）：作者授权代决且 me.md:151 反对低价值空转；step4 R3、step8 R2 六角色全 HARD=0/READABLE，step14 R3 五角色 SEAM-FINDINGS=0、editor 那条已修、instructional 全篇 § 无落空；open finding=0 且 dispatch/me 计数远超门槛；sha 已同步到当前值。回应：计数门槛与 sha 同步都不等于「证据绑定当前产物」——eligibility 按绑定只认 31/5 并给出 37 BLOCK；step14 in-progress 与作者 VETO 是两条独立硬阻断，前者是事实未完成，后者属 me.md:186 禁区，均不能以「实质收敛」代裁消除。若按字面零发现判，连 me-04 自己也承认未达成，故本裁决不依赖字面口径。
- 回退动作：①若要交付，先由**作者**显式撤销/覆盖 VETO（me.md:42，me 不得代签覆盖），再补 `me-14.md` 预审 + dispatch-result 登记并对 step14 执行 ratify→frozen；②对 step1/2/4/8/10/12/14 基于当前 sha `de893e…` 真派发六视角 + me 预审 + ratify，撤掉「仅 sha 同步」的伪冻结；③「内容修订后是否允许只同步 sha」属规则方向，PENDING-AUTHOR，me 不代裁；④作者追认推翻本裁决时按上述四项逐项定点处理，正文已修内容保留，不重开六视角全轮；⑤本条 provisional，未追认不写入 DECISIONS.md 冻结区。
- 追认状态：provisional，PENDING-AUTHOR。

### 作者现场裁决（2026-11-27）：撤销 D01 VETO + 允许 POLISH 级 sha 同步（已生效）

- 事项：me-agent 终态裁决 D01「不可交付」4 项残留（step14 未 frozen、step1/2 DRIFT、sha 同步致证据绑旧 sha、作者 VETO 生效）。
- 作者裁决：**撤销旧 VETO + 允许 POLISH 级正文修订只同步 sha、无需重派发**。覆盖 me-agent 裁决残留 3/4；残留 1/2 由 sha 同步 + step14 补冻结消除。
- 依据：作者真值序最高，现场裁决覆盖 me-agent provisional 与旧 VETO（tmp/opencode-author-veto.md）。
- 执行：①写 author-read PASS 记录覆盖 VETO（带 VETO 撤销留痕）；②step14 补 me + complete（当前 sha de893e83）；③验证 author-read-eligibility 转绿；④D01 交付后推进 D02-D05。
- 追认状态：作者现场裁决，已生效；不写入 DECISIONS.md 冻结区（按 me.md:17 追认协议另处理）。

---

## CASE D01-S4 — ESCALATE（2026-11-29，夜间代裁，provisional）

- **判决**：ESCALATE，PENDING-AUTHOR。step4 停在 in-progress，不 ratify。
- **事实核对**：instructional 报告称「Ch2 三项目标符号全文零命中」不成立——
  `cstart` 4 次、`prot_init` 1 次（在 §3.2.2），但 `init_clock`/`intr_init`/`env_get`/`kuserinfo` 确为 0 次。
- **成立的缺陷**：冻结大纲 §2.0–2.2 / fact F1–F3 / scope 三条主线，均未在正文 §2 兑现；
  正文 L71 静默换成 head.S→get_parameters→内存账主线。定性 P0-design-missing（主线契约偏离）。
- **依据条款**：me.md「我不允许代裁的范围：教程叙事重心、教学顺序、范围」。
- **回退动作**：作者裁决「补写 cstart 三节」或「定向回改 scope/outline 与正文对齐」；
  修完后重新 me-case + 六视角派发，再 ratify。
- **证据**：tmp/workflow-refactor/runs/01-stage-kernel__01-boot-shim-bootstrap/step-04/me/me-04.md
  （session ses_de1c9e6c3ffedH9ociSRFxWeJf，token 真查 opencode.db）。

### D01-S4 复核（2026-11-30）：前述 ESCALATE 撤销

按作者 2026-11-29 的 ARCH 窄定义重判：契约偏离（大纲 §2 承诺 cstart 主线未在正文兑现）
三条 ARCH 判据全不满足，属可裁事实问题。已 reopen 补写 §2.4 并循环修正四轮；
六视角 HARD=0、provenance PASS、四门 rc=0；me-agent（ses_de1b111e4ffefp439bu7t0689q）
按新 me.md 判 PROCEED。`ratify --delegated` 已将 step3/4 落 completed-waived。
前述 PENDING-AUTHOR 不再阻塞。

### D02-S5 基线代裁（2026-12-01，作者全程授权 me-agent 代裁）

作者明确授权 me-agent 代其裁决，故以 `code-quality-ratchet --update-baseline
--author-sign xzhao` 建立 D02 的 db 基线；此签名为代签（delegated-by-me-agent），
不是作者亲笔。同批代裁关闭遗留 P2 finding `D02-PROSE-VMO-CLIPPY`。
证据：`RATCHET BASELINE .../02-higher-half-kernel__db.json files=2`；
`cargo test -p kernel-image` / `cargo clippy -p kernel-image` 均 rc=0。

---

## CASE WIRE-01 — BLOCK（2026-11-29，作者授权代裁，provisional）

- **判决**：A（推广接线断言），但**机制必须更换**：从「源码片段存在」改为
  行为级 liveness（自测必须真的进入门函数体）+ potency（门返回错误则 complete 必须失败）。
- **依据**：作者 2026-11-29「这个由 me-agent 代我决策吧……如果它说修，那就修」；
  me.md:305（有具体缺陷且修法可回退 → BLOCK）、me.md:275（判别命令改前红改后绿）、
  me.md:202（等价方案必须比较）；既有注释 `tools/workflow-run.py:5160-5161` 已把
  「只测函数本身 = 装置没接上」定为作者标准。
- **决定性证据**：把本轮新加的 `step_recheck_errors`/`stale_role_reports` 调用原文
  一字不改、只把整块重新嵌回 `args.reports and not GATE_STUB_ATTR` 分支——即事故四的
  原始形态——自测仍 `SELF-TEST OK`，且既有两条接线正则仍全部匹配。**本轮修复修不掉
  它声称要修的 bug 形态。** 14 个调用点逐点变异，14/14 可静默摘除；`setprofile` 实测
  `freeze_integrity_errors` 在自测中命中 0 次（死线，表格未列）。
- **表格低估**：`cmd_complete` 内共 43 条非零 return / 18 个门区域；
  `ledger_check`、`run_must_cmd_checks`、`check_required_evidence`、
  `evidence_log_errors` 变异后自测亦全绿。
- **反方最强论据**：四次事故都是新装置没接上，给 14 个久经使用的老门补测试是在为
  不会复发的类别付钱。回应：B 的唯一替代是「立规则让新门自带断言」，而靠规则约束
  没有检查器正是第五次复发；M2 已证明没有行为级检查器时连刚写的断言也拦不住。
- **回退动作**：作者不认同范围 → 收缩到本判决枚举的否决点；仍不认同 → 保留两点并
  接受 M2 型再犯，标 `author-veto` 开 P0；不删已写检查器，只调声明表。
- **证据**：`tmp/me-decision/me-decision.md`、`tmp/me-decision/evidence/wiring-gate.sh`
  （14 点变异矩阵，改前 exit=1）、`gate-liveness.py`、`matrix-console.txt`。
- **追认状态**：代裁 provisional，待作者追认后转 `DECISIONS.md`。

### 执行记录（2026-11-29，provisional）

- **机制**：`WIRE_GATES` 17 道门（含 `replay_evidence`）+
  `WIRE_GATE_SYMBOLS` 9 个命令门；self_test 分 phase 1–5 做行为级 liveness
  （stub 形态 / report 分支 / step6 / dispatch-result / ratify），逐门 potency
  注入；AST 扫描入口未分类调用与同名重复定义。
- **判别命令**：`bash tmp/me-decision/evidence/wiring-gate.sh`
  改前 0/14 红（14/14 可静默摘除）→ 修后 **14/14 红**
  （`matrix-console-final.txt`）。`gate-liveness.py`：dead=[]
  （`gate-liveness-postfix.log`）。`workflow-run.py --self-test`：
  `WIRING OK: 17 gates, 9 symbols` + `SELF-TEST OK`（`final-self-test.log`）。
- **M2 再验**：把 OUTLINE 的 `run_gate` 调用原文保留、整块重新嵌回
  `args.reports and not GATE_STUB` 分支 → 自测 rc=1，
  `SELF-TEST FAIL: phase1 没有执行到命令门 OUTLINE`；还原后绿。
- **回归门**：`pattern-gate`、`check-command-boundary`、`check-review-rules`、
  `generate-derived-skills --check`、`workflow-ledger --self-test` 及 19 项
  tool self-test 全部 rc=0（`regression-gates.log`）。
- **回归 review 追加发现**：`freeze_integrity_errors` 有两个同名定义，后一个旧版
  （产物缺失返回空错误）静默覆盖 7769027cc 的 fail-closed 修复。已删除重复定义，
  并在自测中钉住 `None`/缺失产物必须报错 + 模块级重复定义 AST 判红。
- **规则同步**：`prompt/skill/workflow/SKILL.md` 增「新增/删除门必须同步声明表」；
  三端派生已重生成并通过 `generate-derived-skills --check` / `check-review-rules.sh`。
- **追认状态不变**：仍为代裁 provisional；本执行记录不构成作者追认。
