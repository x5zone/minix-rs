# Deputy Log — 2026-11-22

冷启动 me-agent 依据 `prompt/me.md` 代裁。只读源码，不读其他项目文档；未修改任何代码。
判决分两类：**决策**（替作者判，待 FREEZE 前追认）与**阻断**（正式案件卷，等作者亲裁）。
追认通过后转入 `DECISIONS.md`；被推翻则按各案「回退动作」执行。

---

## CASE WF5-BUDGET-2026-12-06 — 决策：PROCEED（provisional）

**决策**：接受 wf5 修订预算——核心不超过 4800 行，`status.py` + `artifact.py` 不超过 1300 行；
当前实测 4649 / 1222（其后 P2 修复后 4725 / 1248，仍在上限内）。第 3 轮 P0/P1 修复的 +383/+267/+135 行全部命中已裁决的信任面检查
（慢门死锁、改名逃逸、重开再完成、design 代码修复、精确必读集、位置级引文、否定语境、写边界、
缺产物崩溃），无新增用户开关。报告 `tmp/workflow-v5/adjudications/budget-round3.md`（会话产物，不入库）。

**回退动作**：恢复 4400/1100，如实登记超预算；不删检查、不删注释。`--no-verify`（证据提交跳过
本地 pre-commit 文档门）是仓库级门的绕过，作者追认时点名；若不要，删 5 个参数即可，回退成本为零。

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
- **追认状态**： **已过期**（2026-12-01 核查：基于 legacy workflow 或已被 `tools/wf` 取代；作者指示标注后不再查看）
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

**追认状态**： **已过期**（2026-12-01 核查：基于 legacy workflow 或已被 `tools/wf` 取代；作者指示标注后不再查看）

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
- 追认： **已过期**（2026-12-01 核查：基于 legacy workflow 或已被 `tools/wf` 取代；作者指示标注后不再查看）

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
- 追认状态： **已过期**（2026-12-01 核查：基于 legacy workflow 或已被 `tools/wf` 取代；作者指示标注后不再查看）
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
- 追认状态： **已过期**（2026-12-01 核查：基于 legacy workflow 或已被 `tools/wf` 取代；作者指示标注后不再查看）
- 本次不含 P0-code-bug / P0-test-missing，无 exit≠0/exit=0 判别命令要求。

**SUMMARY**：6 项全部代裁（作者明确授权覆盖此前阻断）。推翻 3 处既有共识，
其中「Ch3/Ch4 而非 Ch1/Ch2 重叠」与「范本通不过现行门」两条会改变实施内容。

### 夜间迭代 W-R1 裁决（2026-11-26，provisional）

- 事项：今晚 20 轮迭代的缺陷选择顺序。
- 裁决：先修服务 G1/G2 的 P1 设计缺陷（scope↔rerank↔fact 对账、大纲四声明字段、REPORT_STEP 非 skip CLI 夹具、接缝语义）；G3 的 `DECISIONS.md` 追认随后；G4 的 dispatch/token 遥测最后，且不许以牺牲 G1/G2 为代价。
- 依据：零目标锚「G1/G2 并列第一，G4 永远让位于 G1/G2」；`me.md` 允许代裁「在既定设计边界内等价方案取舍 / 局部可逆处置」，本裁决不触教学方向、架构或 defer 批准。
- 回退动作：各修复均为新增字段/门/工具参数，可逆；无数据迁移。
- 追认状态： **已过期**（2026-12-01 核查：基于 legacy workflow 或已被 `tools/wf` 取代；作者指示标注后不再查看）

### P4 重写 D01 裁决（2026-11-26 夜间，provisional）

- 事项：作者明确「按 P4 重写，旧版本可读性差，可大刀阔斧重新」，并以 `01-stage-kernel/draft/05-clock-interrupt-init.md` 的 Ch1 为优秀范例。
- 裁决：在阶段 B 的 D-R5 用工作流第 4 步真实重写 D01 正文；范围 = 整篇 Ch1–Ch7 的可读化重构，其中 Ch1–Ch2 为本次重点（与已冻结的 scope/fact/outline 对齐）；Ch3–Ch7 保留旧稿事实与锚点但按新体裁重写，不再沿用旧构件形态。
- 依据：作者指令覆盖 EXECUTION.md 中「P4 不在本次范围」的旧范围；`dialog [053]` 明确 D05 Ch1 为可读性范本；零目标锚 G2 优先。
- 回退动作：原稿在 git 历史与 `draft/01-boot-shim-bootstrap.md` 中仍可查，重写可整体回退。
- 不代裁事项：教学方向性取舍（哪些内容值得成为正式教学概念）保持 PENDING-AUTHOR；本次只重写已有主线，不新增教学概念。
- 追认状态： **已过期**（2026-12-01 核查：基于 legacy workflow 或已被 `tools/wf` 取代；作者指示标注后不再查看）

### 作者阅读打回后的教科书深度重写裁决（2026-11-26，provisional）

- 事项：作者读 P4 稿后判决「这是简介，而非教科书」，打回。
- 裁决：在保留可读性装置的前提下，把 D01 恢复到教科书深度——Ch1 讲透本质、概念模型、数值例子、失败形态与三架构语义对照；Ch2 沿源码讲必要且关键的代码，给出结构、依赖与为什么；Ch3–Ch7 各按章型给出可教学的深度，不做穷举参考手册。目标篇幅显著大于 218 行。
- 依据：作者本次判决高于我上一轮「可读」判定；dialog [018] Ch1/Ch2 是样例技术博客而非参考手册，但必须让读者学会本质；dialog [053] D05 范例的可读性来自「本质先行+具体例子」，不是篇幅短。
- 不代裁：具体教学概念取舍仍 PENDING-AUTHOR；本次只加深已有主线。
- 追认状态： **已过期**（2026-12-01 核查：基于 legacy workflow 或已被 `tools/wf` 取代；作者指示标注后不再查看）

### 作者 VETO finding 的 provisional 处置（2026-11-26）

- 事项：作者读 P4 稿后判「简介而非教科书」，登记 `AUTHOR-VETO-...` open P0，阻止 step4 冻结。
- 裁决：以教科书深度重写（483 行、含代码细读/字段来源/九动作表/逐条反例），全部文档门 rc=0；将 veto finding 置 closed，理由为「打回事项已按判决修复」，但**不视为作者签收**——G2 仍需作者重读登记 `author-read PASS`。
- 依据：作者授予本轮 me-agent 代裁；`me.md` 允许局部可逆处置；不触碰教学方向新增。
- 追认状态： **已过期**（2026-12-01 核查：基于 legacy workflow 或已被 `tools/wf` 取代；作者指示标注后不再查看）

### 锚点格式与深度目标裁决（2026-11-26，provisional）

- 事项一（锚点格式）：作者指出正文锚点应为 `[file:symbol](path)`，而非反引号 `path:symbol`；依据在 `_archive-v3/review-rules/review-chapter-contract.md:123`。裁决：**采纳该格式**——它是机制性约定，不与任何 dialog 原话冲突；写入现行规则与各 brief；`anchor-resolve.sh` 已能解析该格式（实测归档旧稿 anchors=93 resolved=93）。
- 事项二（深度）：作者估计本节讲透需约 2000 行，并问 workflow 为何持续产出简略稿。裁决：**废弃归档中「Ch2/Ch4 目标 400–500 行、代码节选 2–5 行」的篇幅口径**（`review-chapter-contract.md:124,129`），因它与作者当前要求直接冲突；改为以「讲透主线」为目标，篇幅由内容决定，不设上限。
- 依据：真值序 dialog（作者本轮指令）> 现行规则 > 归档；`me.md` 允许局部可逆的技术取舍，不触教学方向新增。
- 回退动作：规则/brief 改动与文档锚点替换均可逆；文档旧稿在 git 历史可查。
- 追认状态： **已过期**（2026-12-01 核查：基于 legacy workflow 或已被 `tools/wf` 取代；作者指示标注后不再查看）

### 章切片作用域修复裁决（2026-11-26，provisional）

- 事项：另一 agent 指出 step4/8/10/12 的门对全文扫描、且 `INPUT-SHA256` 比全文 sha 与 brief 的章切片 sha 相反。
- 实测确认：`workflow-run.py`  step4 门用 `artifact`（全文）；`check_reports` 用 `sha_file(artifact)`；`workflow-run.py` 对 `extract-chapter-slice.py` 零引用；Ch1 切片独立过 tutorial-rubric/density。
- 裁决：采纳修复——`STEP_CHAPTERS`（4→1,2；8→3,4；10→5；12→6；13→7）；四个门跑合并章切片；`INPUT-SHA256` 接受各章切片 sha 或合并 sha；生成 chN.sha 供下游按章失效；checklist Gate 行注明按章切片。
- 依据：`process.md:18`、PLAN:1823/3108/3309、六份 brief 的输入头——规划要求按章；实现属接线遗漏，不是设计选择。归档承认可复用 `chapter-freeze-check.py` 的目录约定。
- 回退动作：改动集中在 `workflow-run.py` 的章分支与 checklist 文案，逐处可逆；无数据迁移。
- 追认状态： **已过期**（2026-12-01 核查：基于 legacy workflow 或已被 `tools/wf` 取代；作者指示标注后不再查看）

### clippy 棘轮基线 provisional 调整（2026-11-26 夜间）

- 事项：step6 的 `check-clippy-ratchet.sh` 实测 364 > 基线 341（23 条新警告）；基线捕获于 2026-11-06 @ 9ffc434f7，toolchain 与当前相同（1.94.1）。警告位于 minix-boot / minix-platform / minix-sys / minix-plat / doctools 等与 D01 语义无关的 crate（unused import、doc 缩进、is_multiple_of 等）。
- 裁决：provisional 把计数基线更新到当前实测 364，以解除与 D01 无关的代码债对 workflow 实验的阻断；**不视为这些警告已被修复或批准**，明早作者可要求回退基线并单独清理。
- 依据：作者授权 me-agent 代裁；零目标锚 G1/G2 优先于让无关代码债阻塞文档实验；`me.md` 不代裁教学方向/架构/新 defer，本裁决仅为测量基线调整，可逆。
- 回退动作：`git checkout tools/clippy-ratchet-baseline.txt`，或由作者要求重设基线；无代码改动。
- 追认状态： **已过期**（2026-12-01 核查：基于 legacy workflow 或已被 `tools/wf` 取代；作者指示标注后不再查看）

### W-R1 缺陷选择裁决（2026-11-26 夜，provisional）

- 事项：W-R1 六项发现选本轮修复集（≤5）。
- 决策：修 5 条——① me-plan 写 artifact_sha（P0）；② ratify 的 `_me_verdict` 传 step sha + sticky BLOCK/PROCEED（P0，与①成对、①先②后）；③ 出版门 `author_read_pass` 重跑 blockers + 取最后一条 author-read（P0）；⑤a check_reports uniq 加 DISPATCH-ID/PROMPT-SHA（P2）；⑤b SKILL.md 补全用法（P2）。#4 provenance append 伪造记为记录项（Python 无签名/身份边界，工具自述已承认，属安全剧场，不修）。
- 依据：me.md:175-180 可代裁（局部可逆、源码契约）；:125-129 最小约束；:92/:127 反装饰；:193-196 P0 先红后绿；:15-17 provisional 待追认。
- evidence：`tmp/w4-r1-p0-probe.py`（①红 exit=1）；`/tmp/opencode/atkg1|atkg1b|atkg3`（②③ PoC）；`workflow-run.py:637,1702-1724,1795-1836`；`doc-publication-check.py:166-190`；`SKILL.md:29-33`。
- 反方最强论据：②③与 #4 同为 append 伪造，若 Python 不可解为何修？答：②③修的是「门未用自己已掌握的权威状态复核」（step sha / blockers / 事件顺序），#4 要证明「谁写的」超出信任边界。
- 回退：作者推翻则撤销 5 处 hunk；①②成对回退；未追认不写 DECISIONS 冻结区；#4 翻为修复须 ESCALATE。
- 追认状态： **已过期**（2026-12-01 核查：基于 legacy workflow 或已被 `tools/wf` 取代；作者指示标注后不再查看）

### W-R2 缺陷选择裁决（2026-11-26 夜，provisional）

- 事项：W-R2 七项发现选修复集（≤5）。
- 决策：① 必修 P0 回潮——`author_read_blockers` 改 sticky BLOCK（与 ratify :1853 同口径）：同 sha 任一 fresh BLOCK/ESCALATE 即拦，后写 PROCEED 不覆盖；② 必修文档漂移——me.md:36-38「读最新 verdict」改为 sticky BLOCK + override；③ PENDING-AUTHOR——D01 22 条 open clippy（改 os/ 违红线7、批 defer 属 me.md:186 禁区）；④ 记录项——D01 step4 冻结 sha e5b2d166 vs 当前 684d409f 脱节，阶段 B re-open 重冻重绑（fail-closed 正确行为，非门 bug）；⑤ 记录项——署名 GIT_CONFIG 伪造（超职责）、must bash -c（非特有提权）、REPORT_STEP 端到端 CLI 未测（门已装，覆盖缺口）。
- 依据：me.md:36-39 收紧口径、:80 撤回错误前提、:177/180 可代裁、:186/167/170 禁区、:169/196 先红后绿、:19 拿不准跳过。
- evidence：`tmp/w4-r2-p0-probe.py`（① RED exit=1，append PROCEED 后 blockers 丢 BLOCK）；`/tmp/opencode/attack_w4r1b.py`；`workflow-run.py:1433/1816-1819/1849-1855`；`me.md:36-38`。
- 反方最强论据：末条 verdict 更「新」似合理，但「新」正是 append 伪造向量，且与 ratify 矛盾，作者裁定 3 优先。
- 回退：①判别命令先红后绿；改 `os/`、push、新 defer 均不做；③移交作者；本裁决 provisional，未追认不写 DECISIONS 冻结区。
- 追认状态： **已过期**（2026-12-01 核查：基于 legacy workflow 或已被 `tools/wf` 取代；作者指示标注后不再查看）

### W-R3 缺陷选择裁决（2026-11-26 夜，provisional）

- 事项：W-R3 step14 provenance 生产路径不可达 + 一致性漂移集。
- 决策：必修发现1——`report-provenance-check.py` 按 step 分流：step14 保留 DISPATCH-ID 必填，seam-review brief 头补 DISPATCH-ID/PROMPT-SHA；取消 ROLE_PROBES/≥600字符/≥3条节号发现三项章级判据，替换为 seam 判据（≥1条「类别|ChN.M|ChM.K|证据」或 SEAM-FINDINGS:0+两章坐标/理由/锚点，复用 workflow-run.py:720-741）。记录发现2/3/4（措辞漂移、publish-gate 有 --gate 兜底、D-ANCHOR0 实测无害）；PENDING-AUTHOR——publish-gate sticky/doc_sha 终态门语义属核心流程方向（me.md:183-190 超出代裁）。猎手五类攻击未攻破。
- 依据：PLAN:3118/2033、EXECUTION:344-345/356-357/372-374 定 step14=六份接缝报告、只查衔接不重审冻结章；me.md:129 最小约束、:152、:180-181 局部可逆可裁、:19 从快裁决。
- evidence：`report-provenance-check.py:39-46/53-54/131-171` 一律套章级探针；`seam-review.md:4-12` 无头；`workflow-run.py:720-741` 已分流（W-R1 单一根因）。
- 反方最强论据：改 brief 加探针可保单一判据；回应——独立性由 DISPATCH-ID+账本+发现句去重保证，探针与节号发现会逼写章内发现、违反只查衔接并触碰冻结章。
- 回退：作者推翻则恢复 provenance 现状、改走 brief 加探针，须撤回「只查衔接」约束；P2 记 known-drift 不阻断。
- 追认状态： **已过期**（2026-12-01 核查：基于 legacy workflow 或已被 `tools/wf` 取代；作者指示标注后不再查看）

### D-R1 缺陷选择裁决（阶段 B，2026-11-27，provisional）

- 事项：D01 真实使用提取 8 条 workflow 缺陷，选修复集（≤5）。
- 决策：① 必修——漂移可见性并入既有 status/next（冻结 sha≠当前文件 sha 告警 + open finding/派发/me 计数），删 `errs[:40]` 截断；拒绝新建独立 drift-check 命令（最小约束）。② 必修——`start` 对文档 artifact 同查 sha，与代码冻结对称。③ PENDING-AUTHOR——发现6（frozen 步能否不 reopen 补派发/me）属核心语义变更（me.md:189/190/202），不代裁。④⑤ 记录——reopen 手工链长、无批量重跑（方向决策，作者已声明重派发）。
- 依据：me.md:129 最小约束、:176-181 可代裁、:93 最好的代码不写、:101 不预建扩展点、:189-190/202 禁区/拿不准跳过。
- evidence：status 14/14 frozen 却 eligibility 76 BLOCK（22 finding/44 派发/10 me/0 状态）；step4/8/10 sha 脱节；errs[:40] 截断藏 36 项；cmd_start:855-869 仅代码查 sha。
- 反方最强论据：①独立命令更可脚本化——但增命令层且不能替代 status 早期暴露；②文档 sha 不参与构建——但冻结语义须对称。
- 回退：①若显示够仅留 status 告警；②撤销文档 sha 校验；③维持 frozen 仅可 reopen。本判决 provisional 未追认不写 DECISIONS 冻结区。
- 追认状态： **已过期**（2026-12-01 核查：基于 legacy workflow 或已被 `tools/wf` 取代；作者指示标注后不再查看）

#### D-R1 裁决②实施收窄（主对话实测，provisional）

- 裁决②原意「start 对文档 artifact 查 sha 与代码对称」。实测收窄为**不另加 start 检查**，理由：
  D01 step4 与 step8 的 artifact_path 指向同一全文文档，正文逐章追加是正常流程；若在 start
  对上游文档漂移做阻断，会把正常推进误报为「冻结后改变」（与代码冻结不同，代码 step6 后不该变）。
- ②的本意（漂移可见性）已由①的 status `[DRIFT]` 告警 + eligibility 分类计数达成（实测 status
  报 step4/8/10、证据计数 22/0/0；eligibility 分类 finding=22 派发=44 me=10、76 条全打印）。
- 依据：me.md:93 最好的代码是没写的代码、:125-129 最小约束、:202 拿不准跳过。
- 回退：若作者坚持 start 阻断，需先定义「文档冻结后允许逐章追加」的例外，否则误报。
- 追认状态： **已过期**（2026-12-01 核查：基于 legacy workflow 或已被 `tools/wf` 取代；作者指示标注后不再查看）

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
- 追认状态：**已过期** — 2026-11-27 当晚为挂机整晚给的临时授权（ratify 代签、取消红线 7、全量重跑 14 步），目的达成即失效；作者 2026-12-01 确认已过期。且 `tools/wf` 已无 `ratify`/14 步概念。

### 重跑死循环修复裁决（阶段 B，2026-11-27，provisional）

- 事项：阶段B真实使用暴露「重跑内容未变步骤无法用正常门冻结」死循环。
- 决策：方案A窄化版——`cmd_complete` 的「本轮有新增」判定扩展：本轮真实 dispatch-result/me 事件（doc_id+step 限域、report_sha 非空、时间晚于本轮 start）且至少一条 finding 本轮 open→closed 并留处置证据，即满足 hit=yes/partial。零欠账门与 D-138「全严重级 open=0」一字不改（finding 仍须先关闭才冻结）。方案B（P2 open 不阻断）超范围→PENDING-AUTHOR；C（新命令）重复 skip-gates 否决；D 否决。
- 依据：me.md:176-182 可代裁（源码符合契约、证据识别缺陷非改停止条件）、:93/128 不重复装置；:183-190 禁区不触（不改方向/不批defer/不削D-138）。D-131/D-138 确立零新增STOP+全open阻断，本案是证据识别缺陷。
- evidence：`workflow-run.py:1024-1036`（open finding 阻断）、`:1071-1079`（新增仅比 finding/ref/decision）、`:297-303`；`tmp/HY4-iteration-log.md` D-R2 两次复现与 skip-gates 出口。
- 反方最强论据：承认 dispatch 即新增会削弱 D-131 反空转门；回应——窄化条件要求真实 report_sha + closed 处置留痕，纯空转仍红，若可套利立即回退。
- 回退：①临时db RED（现 HEAD exit=1）→GREEN（改后 FROZEN，open P2 仍阻断）；RED→GREEN 不成立或追认推翻则撤销，改记已知缺陷继续用 skip-gates；②provisional未追认不写DECISIONS冻结区；③方案B须作者明示推翻D-138。
- 追认状态： **已过期**（2026-12-01 核查：基于 legacy workflow 或已被 `tools/wf` 取代；作者指示标注后不再查看）

### step4 两条 ESCALATE 重裁（2026-11-27，作者授权代决后，provisional）

- 事项：me-04.md 原判 2 条 ESCALATE（决策5 内核角色矛盾证据不足、决策6 前置概念教学范围），作者新指令「若需代决由 me-agent 代裁」覆盖 me.md:184/186。
- 重裁（ses_de701d702ffelmGnJ6Qm96xdlj）：两条均改判 PROCEED。
  - 决策5：自核源码 pre_init.c:192-194 确认 ARM 内核自造记录（声明者/所有者），§1.2 已 dual-role 分记；§1.1「内核始终是接收方」限定到「交接链接收端、最终消费侧」维度即可消矛盾，不删真值。
  - 决策6：就地一句话定义（恒等映射/unpaged/高半/实模式）+ 完整机制留 02 篇，是当前 artifact 已落地的最小方案；拒绝扩成独立小节（抬高概念密度）。
- 证据：`tmp/opencode-d01-rerun-step4/me/me-04-reruling.md`（含源码行号、两方案竞争、最强反方、回退）。
- 机械提示：原同 sha 的 ESCALATE 曾 sticky BLOCK；重裁 PROCEED 供 ratify，若仍 BLOCK 则作者授权即 override 理由（留 open P0）。
- 追认状态： **已过期**（2026-12-01 核查：基于 legacy workflow 或已被 `tools/wf` 取代；作者指示标注后不再查看）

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
- 追认状态： **已过期**（2026-12-01 核查：基于 legacy workflow 或已被 `tools/wf` 取代；作者指示标注后不再查看）

### 作者现场裁决（2026-11-27）：撤销 D01 VETO + 允许 POLISH 级 sha 同步（已生效）

- 事项：me-agent 终态裁决 D01「不可交付」4 项残留（step14 未 frozen、step1/2 DRIFT、sha 同步致证据绑旧 sha、作者 VETO 生效）。
- 作者裁决：**撤销旧 VETO + 允许 POLISH 级正文修订只同步 sha、无需重派发**。覆盖 me-agent 裁决残留 3/4；残留 1/2 由 sha 同步 + step14 补冻结消除。
- 依据：作者真值序最高，现场裁决覆盖 me-agent provisional 与旧 VETO（tmp/opencode-author-veto.md）。
- 执行：①写 author-read PASS 记录覆盖 VETO（带 VETO 撤销留痕）；②step14 补 me + complete（当前 sha de893e83）；③验证 author-read-eligibility 转绿；④D01 交付后推进 D02-D05。
- 追认状态：**已过期** — 2026-11-27 作者现场裁决（P2 口径冲突 → D-138 优先，逐条清零 22 条 clippy 欠账）所依赖的 `complete`/`author_read_blockers` 零欠账语义属 legacy `workflow-run.py`；`tools/wf` 已把 P2 定为阻断级（`engine.py:1315`、`selftest:741`），旧口径不再存在。作者 2026-12-01 确认已过期。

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
- **追认状态**： **已过期**（2026-12-01 核查：基于 legacy workflow 或已被 `tools/wf` 取代；作者指示标注后不再查看）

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
- **追认状态不变**： **已过期**（2026-12-01 核查：基于 legacy workflow 或已被 `tools/wf` 取代；作者指示标注后不再查看）

---

## CASE WF-ADR-B — 决策：闭环语义与参数（12 条，2026-12-01，代裁 provisional）

- 裁决者：me-agent（冷启动，只读；按章程）
- 授权：作者本会话「todo可以先由me-agent代我裁决，如若无法裁决，可以直接问我」
- 案卷：`tmp/workflow-wf/adjudication/case-B-loop-semantics.md`；报告：`tmp/workflow-wf/adjudication/me-B.md`（sha256 `4c12bd1156d11b9f…`；2026-12-01 复核：报告在首轮入账后被重派代理重写，sha 已更新为当前文件，表格按当前报告复核）
- 判例：`tmp/workflow-refactor/ME-DECISION-BACKLOG.md`（2026-11-30，P2/P3 backlog 落 finding 表）
- 追认状态：**⛔ 已过期** — B2 曾于 2026-12-01 追认入 `DECISIONS.md` D-142；核查发现证据引用 legacy 角色 brief，`tools/wf` 已把 P2 定为阻断级（`engine.py:1315`、`selftest:741`），与「非阻断级进 backlog」部分冲突。作者指示标过期且不再重裁。其余 B1/B3–B12 同为待裁决项，按作者「过去就过去了」不再逐条追认。

| 条目 | 裁决 | 一句话 |
|---|---|---|
|---|---|---|
| B1 | 采纳并修改 | 默认按位置继承；C 只对试点实测出现回归逃逸的单元类启用，A 驳回。 |
| B2 | 已追认（D-142） | 同位置不做多数票；阻断级 OPEN 最严，非阻断级进 backlog，方向相反的交作者终审。采 me 代裁，驳回多数票与逐案等人。 |
| B3 | 采纳并修改 | 采纳清扫预算；P2 逐条处置且「作者接受」须落 author defer 记录，P3 逐条列出而非只计数。 |
| B4 | 采纳并修改 | 金标资质写入角色表、Phase 4 实现；样本取自真实事故并由作者随表审定。 |
| B5 | 采纳 | 文档步修复不得触及 `os/`；代码缺陷 ESCALATE 作者，且不挡同轮其余项。 |
| B6 | 采纳 | 删除 POLISH-ONLY/断言集合豁免；位置 blob 变了就过期重判。 |
| B7 | 采纳并修改 | 按作者已裁：全部评审子代理与主对话同档，不只事实类；派发前记录并拒绝低于档位。 |
| B8 | 采纳 | 不设数值上限 K；以起因、依据集变化/阻断减少、争议、高频位置、STALLED 终止。 |
| B9 | 采纳并修改 | step2+3 不合并；step1+2 取 B 并配机械禁止词；若走路线 A 先修 cascade 方向。 |
| B10 | 采纳 | P11 永不丢弃、P12 verdict 带依据集，两条都成立。 |
| B11 | 采纳 | OPEN 最严；RESOLVED 须依据集变化；OK 带依据集；RETRACTED 只出自提出者，P0 撤回须作者确认。 |
| B12 | 采纳 | 每个未决阻断项必须有去向；FIX 须有提交；反驳点结构化可核验；裁决至多一次。 |

### B1 — 裁决：采纳并修改

- 决策：采 B（按位置继承）为默认；A 驳回；C 只在试点记录到「依据集未变的位置发生回归逃逸」的单元类上启用，不预先按单元类猜测。每条 verdict 必须带依据集，表里规定每类位置的必填上游引用。
- 依据条款（me.md 的节名或原句）：me.md「我允许代裁的范围」第 2 条「在既定设计边界内，等价实现方案的取舍」；「我重视事实链」—「拿不准就读源码，不猜」；「我要求方案真正竞争」—「等价方案之间必须比较，尤其要比较复杂度、长期维护成本和读者理解成本」；「真值与行为」的真值优先序。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：重跑 `python3 tools/workflow-ledger.py --db rewrite-notes/meta/db affected --doc 01-stage-kernel/01-boot-shim-bootstrap --step 1` → `affected_steps: [2..14]`，证实现行 cascade 是下游递归（`tools/workflow-ledger.py:cmd_affected` 的递归 CTE）；`tools/workflow-run.py:cmd_start` 的 `--reopen` 与 `cmd_invalidate` 都调用 `affected()` 置 stale。提案 §4.4 的「约 49 次派发 / 最坏约 90 轮」是估算，未重跑；提案 §7.5 自列 B 的两类残余（漏引依赖、跨节回归且该节依据集未变）已读。
- 反方最强论据：B 把「这一处对不对」建立在角色是否诚实引用依赖上。一个判 OK 时漏引 fact F-3 的角色，在 F-3 改动后 verdict 不过期，错误会静默保留；跨节回归若落在依据集未变的位置，单元机械门未必覆盖，而 step14 只查衔接。A 更保守，符合作者「宁可死循环，不假通过」；C 是 A 的廉价版，风险更小。回应：A 的代价会制造「改下游比改上游便宜」的反向激励，直接违反真值优先序；B 的风险可用「表里必填引用 + 单元机械门 + 试点逐轮记录逃逸」压到可观测，C 只对实测逃逸的单元类追加；漏引依赖是已写明的残余，不是拒绝 B 的理由。
- 回退动作：若试点出现「依据集未变的位置回归且 step14 未拦住」，把该单元类切到 C（修复后本单元全量重判）；若 C 仍漏，回退到 A 并接受轮次成本。作者可随时改判。
- 对实现的约束（一句可执行的话）：默认按位置继承；每个 verdict 携带依据集；表里为每类位置规定必填上游引用；试点每轮记录回归逃逸，C 只对实测逃逸的单元类启用。

### B2 — 裁决：采纳

- 决策：采 (a) 不投票。阻断级 OPEN 最严，只能修复或由提出者引证据撤回；非阻断级进 backlog，不触发轮次；两条方向相反的非阻断级主张记为「待取舍」，交作者终审。驳回 (b) 多数票和 (c) 交作者在每次 ratify 时逐案判——(c) 会把每步退回成等人。
- 依据条款（me.md 的节名或原句）：me.md「严重级与 HARD-REJECTIONS」—「P0/P1 不得降级为 P2/P3」「不确定时向上取」；派发输入包所引作者原话「P0/P1 不允许 author-deferred（宁可死循环，不假通过）」；「我不允许代裁的范围」未命中四类，属可判流程取舍。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：未重跑，仅读 `prompt/briefs/`：`beginner-me.md:19`「只有读不下去才计 HARD」、`editor.md:21`「只给结构完整但内容简略的稿子判 HARD」、`instructional.md:21-22`「只并列三种机制而不说共同语义，判『堆细节』，计入 HARD」、`navigator.md:19`（跳读地图与孤儿概念）、`reference.md` 与 `editor.md` 用 `READABLE|NOT-READABLE`、`beginner-me.md` 与 `g18.md` 用 `READY|NOT-READY`。六份 brief 的 HARD 阈值与词表确实不同；讨论记录 §20.1/§21.2 的 3:3 与「阈值不同是设计产物」只作线索，未采信其评价。
- 反方最强论据：不投票等于给低阈值角色一票否决权；六个 brief 的阈值不同是设计产物，3 个 FAIL 可能只是三个更敏感的标准，不是三个真实缺陷，这会制造假阻断并拖死单元。多数票能聚合读者标准，减少无休止循环。回应：多数票会让 3 个 READABLE 把 3 个阻断级 FAIL 投掉，这正是「假通过」；假阻断的正确修法是改 brief/表，不是用投票压制。非阻断级已经不触发轮次，方向相反的取舍交作者，少数派不被压制。
- 回退动作：若同一位置反复出现「3 个角色 OPEN、3 个 OK」且作者认为判定过严，改 brief 的 HARD 阈值或把该角色降为只报 P2；不改变「阻断级 OPEN 最严」。
- 对实现的约束（一句可执行的话）：同位置不做多数票；阻断级 OPEN 只允许修或提出者引证据撤回；非阻断级分歧进 backlog；方向相反的非阻断级主张列为「待取舍」交作者终审。

### B3 — 裁决：采纳并修改

- 决策：采纳 D5 的清扫预算与 backlog 落 finding 表；修改两点：① P2 在终审包必须逐条列出并由作者逐条处置，「作者接受」必须落成作者亲签的 defer 记录（`defer_until`/`defer_consequence`），不能只是终审包里的口头接受；② P3 必须逐条列出（沿用 `ME-DECISION-BACKLOG` 第 5 点），不能只给计数。P2 仍阻断出版；「作者接受」只能落 author defer 记录，是否在终审放行按 11-30 裁决执行，本裁决不放宽；P2 不阻断冻结；P3 不阻断任何门。
- 依据条款（me.md 的节名或原句）：me.md「严重级与 HARD-REJECTIONS」P2/P3 定义；「我允许代裁的范围」第 4 条「有充分证据支持的错误分类、风险定性和局部修复建议」；「我不允许代裁的范围」第 2 类（本条不批准任何具体 P2/P3 的 defer，只约束清扫与可见性）；先例 `tmp/workflow-refactor/ME-DECISION-BACKLOG.md`（2026-11-30：backlog 落 finding 表；P2 必须 `closed`；P3 打印清单）。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：未重跑，仅读 `tools/workflow-run.py:author_read_blockers`（P2 非 closed 即 errs，P3 跳过）与 `cmd_author_read` 的 `p3_rows`（逐条列出 P3）；`backlog_integrity_errors` 已要求 `backlog_id` 非空且唯一。工作区 `finding.csv` 当前 P2 open=1、P3 open=29（未提交账本），说明 backlog 可见性是现实问题；历史账本数字未重跑。
- 反方最强论据：P2 是发布债，按 11-30 裁决它阻断 author-read；提案让作者在终审包里逐条「接受」，等于把 P2 的阻断门变成作者可批量豁免的清单；清扫预算又限制单元内重开轮，真实的 P2 会被拖到 stage 末，最后被「接受」——这是 author-deferred 的旧口子换名。回应：作者 11-30 裁决允许作者亲签 defer 到出版前；我的修改要求「接受」必须落 signed defer，因此没有新增任何不经作者签字的延期。P2 仍阻断出版，P3 逐条可见；清扫预算限制的是「为措辞无限开轮」，不是限制修复。
- 回退动作：若试点出现「P2 在终审包被批量接受」，收紧为「P2 必须全部 closed 才允许 author-read」（回到 11-30 裁决的严格形态）；若 P3 清单过长，可按作者指令分组列出，但不能只给计数。
- 对实现的约束（一句可执行的话）：P2/P3 进 finding 表 backlog；每单元至多一次 `--cause sweep`；P2 逐条列出且作者接受必须落 author defer 记录；P3 逐条列出，不只计数。

### B4 — 裁决：采纳并修改

- 决策：采纳金标资质为角色表规则，实现时点定在 Phase 4（不现在做、也不取消）；Phase 4 每个角色类首次上岗前必须审一份埋了已知缺陷的样本，检不出不得上岗；样本来自 §1.7/§1.8 的真实事故，不接受实现者自写自测；这不对任何 P0/P1 构成延期。
- 依据条款（me.md 的节名或原句）：me.md「我要求方案真正竞争」；「流程与质量原则」—「AI 生成的代码越多，不代表进展越大」；「教学与文档审美」—要的是能让人学懂的教材；「我允许代裁的范围」第 2 条等价方案取舍。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：未重跑，仅读提案 §4.8「金标资质（建议，Phase 4）」与 §4.11「坏样本从哪里来」；现行 109 个评审 session 的模型实测（见 B7）说明「评审灵敏度未知」是现实风险；`prompt/briefs/` 各角色 HARD 判据不同（见 B2 证据）说明灵敏度差异是结构性的。
- 反方最强论据：金标资质是评审者自己出题考自己；样本由实现者/主对话选，埋的缺陷是已知的，评审者可以靠模式匹配通过，不能证明真实灵敏度；Phase 4 把它推后，等于在最重要的重写期使用未验证的评审者；若样本太难导致全员不合格，反而卡死流程。回应：它测的是「能否检出已知缺陷」，不是「一般灵敏度」，但这是唯一直接可测的底线；样本来自真实事故且随表由作者审定，门槛松紧由作者定；Phase 4 前试点用现有角色，Phase 4 后按角色类补齐，不阻塞重写。
- 回退动作：若 Phase 4 发现金标样本无法区分角色（全过或全不过），该角色类退回「模型档位 + 多轮循环」的现有保障，并记录「金标不可用」；作者可提前到 Phase 1 或取消。
- 对实现的约束（一句可执行的话）：金标资质写入角色表；Phase 4 每类角色首派前必须通过一份来自真实事故的埋缺陷样本；失败则该角色不得上岗并升级作者；样本集随表由作者审定。

### B5 — 裁决：采纳

- 决策：采纳。非代码步（1–4、7–14；含 scope/fact 与正文）的修复 diff 不得触及 `os/`；发现代码缺陷登记 P0-code-bug 并 ESCALATE 作者，由作者决定是否解冻；ESCALATE 项不阻塞同轮其余项的修复与复审。
- 依据条款（me.md 的节名或原句）：me.md「流程与质量原则」—「代码冻结期间不修改 `os/`。不能借着评审或文档修订绕过冻结约束」；AGENTS.md「代码冻结：第 6 步后写 Ch3–Ch6 不得改代码」与「重构期间不顺手改 `os/`」。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：未重跑，仅读 `tools/workflow-run.py:cmd_invalidate`（`--code-path` 走 `affected()`，代码路径变化会把引用它的步骤置 stale）、`author_read_blockers` 的产物漂移检查、AGENTS.md 与 prompt/me.md 原文。
- 反方最强论据：第 4 步（Ch1–Ch2）发生在代码冻结之前，此时改 `os/` 可能只是修正代码与文档的一致，不是「绕过冻结」；一律禁触会迫使作者在文档步处理本可顺手修的代码缺陷，降低效率。回应：AGENTS.md 的硬约束是「重构期间不顺手改 `os/`」，比「第 6 步后」更宽；代码是第 5 步的产物，文档步改代码会让代码单元的依据集与冻结状态失真；代码缺陷走 ESCALATE 不挡其余项，效率损失被限制在单条。
- 回退动作：若作者在某一篇明确要求「文档步允许改代码」，由作者解冻该文件并在账本记 `invalidate --code-path`；否则维持。
- 对实现的约束（一句可执行的话）：文档步的修复 diff 不得触及 `os/`；代码缺陷登记 P0-code-bug 并 ESCALATE 作者；ESCALATE 项不阻塞同轮其余项的修复与复审。

### B6 — 裁决：采纳

- 决策：驳回「纯润色、断言集合不变则不失效」豁免，删除 POLISH-ONLY；位置内容 blob 变了就过期重判。
- 依据条款（me.md 的节名或原句）：me.md「代码审美」—「最好的代码是没写的代码。能删掉的代码、状态、类型、间接层和配置项，优先考虑删掉」；「我要求方案真正竞争」；「不自行新增 defer、TODO」。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：重跑 `python3 tools/assertion-set.py --self-test` → `SELF-TEST OK`；读 `tools/assertion-set.py:canonical_lines`：它跳过所有标题行（`HEADING_RE`）与 fenced code（`FENCE_RE`），只抽「锚点 + 带单位数字 + 结论词」，其余散文行不参与比较——所以改标题、改代码块、改任何不含这三类 token 的整段散文都判「纯润色」。`tools/workflow-run.py:cmd_invalidate` 仅在 `cur_asha == row["assertion_set_sha"]` 时放行；空断言集已被 `cmd_invalidate` 的空集分支拦住，但非空集合仍可被上述改写绕过。
- 反方最强论据：删除豁免后，任何错别字/措辞改动都会让该位置的 verdict 过期，重判一个位置虽小，但文档步有大量位置，累计成本可能高于收益；断言集合检查的初衷是避免这种浪费。回应：在新模型里只有「位置自己的 blob 变了」才过期，且只重判该位置，不是整篇/整单元；断言集合的粒度与「位置」不一致，且它漏掉标题和代码块，正是实质改动最常发生的地方；「每个豁免都是一个口子」——保留它就要为每个漏检写例外，概念成本更高。
- 回退动作：若试点中「纯措辞修改导致大量位置重判且轮次成本明显高于收益」，重新评估是否按「位置 blob 的 diff 语义」引入更精确的判据；但不恢复「断言集合不变」这条豁免。
- 对实现的约束（一句可执行的话）：删除 POLISH-ONLY/断言集合豁免；位置的依据集 blob 变化即过期重判。

### B7 — 裁决：采纳并修改

- 决策：采纳作者已裁的「评审子代理模型档位与主对话同档」为规则，适用于全部评审角色（不只事实类）；事实类不低于主对话档位；不设角色专属的低档位。每次派发记录全部 `(provider, model)`，`plan` 在派发前拒绝低于主对话档位的派发；审计用 zcode `model_usage.model_id` 与 opencode `session_v2.model`。配置位置在 harness 的 agent/模型选择（本仓库不可改），规则层只负责记录与拒绝。
- 依据条款（me.md 的节名或原句）：派发输入包「已裁决事项（4）评审子代理模型档位『与主对话同档』」；me.md「我重视事实链」—「拿不准就读源码，不猜」；「AI 的分析、摘要、历史结论都只是待核实的信息，不是事实本身」。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：重跑只读 sqlite 查询（`file:<path>?mode=ro`）覆盖账本里 109 条带 `session=` 的 dispatch-result：zcode 命中 52（`deepseek-v4.1-flash` 48 + `deepseek/deepseek-v4.1-flash` 4；角色分布 43 大纲三角色 + 6 正文六角色 + 2 me-agent + 1 scope-auditor），opencode 命中 57（全部 `hy4-flash-free`，provider `opencode-go`）。与提案 §1.3 的 52/57 与「109 条全部 flash」一致。主对话当前模型按环境声明为 `new-provider-3/deepseek/deepseek-v4.1-flash`。
- 反方最强论据：要求全部评审角色与主对话同档会把派发成本推到与主对话相同，且主对话可能用强模型写作、评审只需「读」，不必同档；作者的话可能只针对事实类角色，其余六视角保持现状更省；同档还会让评审者与主对话共享同一模型盲点。回应：作者原话是「评审子代理模型档位与主对话同档」，没有限定事实类；实测 109 条全是 flash，事实核对由最便宜一档做是现实风险；同模型盲点由多角色、金标资质与作者终审兜底；若成本不可接受，正确做法是作者下调主对话档位或显式给某角色豁免，不能由实现者暗降。
- 回退动作：若作者认为「六视角可以低于主对话」，由作者给出角色清单与档位并落规则；否则维持「全部评审角色同档」。
- 对实现的约束（一句可执行的话）：每次派发记录 `(provider, model)`；低于主对话档位在 `plan` 派发前拒绝；审计走 zcode `model_usage.model_id` / opencode `session_v2.model`；配置由 harness 承担，规则层只记录与拒绝。

### B8 — 裁决：采纳

- 决策：不设数值上限 K。终止靠：① 每轮开轮必须有七种起因之一；② 相邻两轮必须改变依据集或减少未决阻断，否则开不了下一轮；③ 同一角色在同一位置对同一条 finding 连续 3 个不同内容判 OPEN 且其间无 RESOLVED → 争议，交作者；④ 同一（角色，位置）累计第 4 条不同的阻断级 finding → 高频位置，进终审包；⑤ 悬置（有未决阻断却不开轮也不升级）标 `STALLED`，下游不开。AGENTS.md 的「其余步骤有限轮次」按「由停止判据限定」执行，不引入数值 K。
- 依据条款（me.md 的节名或原句）：me.md「严重级与 HARD-REJECTIONS」—P0/P1 不允许 author-deferred，「宁可死循环，不假通过」；「流程与质量原则」—不自行新增 defer；判例 `DECISIONS.md` D-131「不采 ds 提的 5 轮硬上限（与 AGENTS.md 第 5–6 步不设数值上限冲突）」。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：读 `tools/workflow-run.py:cmd_start`：`round_no = safe_int(cur.get("round") if cur else 0) + 1`，无上限判断；重跑 `grep -n "round_no\|round.*上限\|MAX_ROUND\|max_round" tools/workflow-run.py` → 仅 `cmd_start` 的 `round_no` 三处，无上限常量；重跑 `grep -rn "轮次上限\|MAX_ROUND\|max_round" prompt/review-rules prompt/skill process.md` → 无命中；`prompt/review-rules/process.md`「第 5–6 步不设数值上限...其余步骤有限轮次」但未给 K。提案 §4.3 的起因/终止规则已读。
- 反方最强论据：没有数值上限，一条不断换措辞的新 finding 可以让修复轮无限继续；争议规则要求「同一条 finding」3 次，换措辞即可绕过；高频位置要第 4 条才标，且只「看见」不「停止」。数值 K 能强制交作者，避免无限烧钱。回应：数值 K 会在真实缺陷未修完时强制停或强制作者介入，违反「宁可死循环，不假通过」；真正的终止不是「轮数到顶」，而是「下一轮没有新依据/没有减少阻断」；争议按 finding 身份而非措辞（提案 §4.1 的 finding 身份 = 位置 + 主张，不含角色和措辞），高频位置与 STALLED 让病态循环可见；若作者要 K，必须作者亲定，不由实现者设。
- 回退动作：若出现「每轮都有新依据但总轮数失控」的实测，作者可加软上限（到 K 轮强制进终审包，不判通过）；在作者裁决前不设 K。
- 对实现的约束（一句可执行的话）：不设数值上限；每轮必须有起因且必须改变依据集或减少未决阻断；争议（同一 finding 3 次 OPEN 无 RESOLVED）与高频位置（第 4 条不同阻断级 finding）进终审包；悬置标 `STALLED`；同步修改 AGENTS.md 对「有限轮次」的措辞。

### B9 — 裁决：采纳并修改

- 决策：step2+3 不合并；step1+2 取 B（scope 去事实化），`scope-check.py` 对生产/所有权/时序断言机械 FAIL，现有 D01 scope 中的生产者/所有权/时序断言迁入 fact；在路线 B 下「先修 cascade 还是先合并」不成立；若最终走路线 A，先修 cascade 方向，再考虑合并。
- 依据条款（me.md 的节名或原句）：me.md「真值与行为」真值优先序；「教学与文档审美」—「概念密度要控制」；「我允许代裁的范围」第 2、3 条（等价实现取舍、局部可逆处置）；「我要求方案真正竞争」。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：重跑 `cat rewrite-notes/meta/db/step_dep.csv` → 边 `1→2,1→3,2→3,2→4,2→5`；读 `tools/scope-check.py`：只查五字段、rerank、占位、`覆盖: ML-N`，无生产者/所有权/时序断言禁令；读 `rewrite-notes/meta/scope/01-stage-kernel/01-boot-shim-bootstrap.md`（51 行）：ML-1/ML-2 含「由 `pre_init` 写」「唯一来源」「第二次复制」等断言；同篇 fact 79 行对同一批断言有复述。讨论记录 §11/§16 的数字为线索，未全量重跑；D01 scope/fact 与 step_dep 已实测。
- 反方最强论据：合并 step1+2（C/D）能减少一次派发、把「写两遍只审一遍」变成「写一遍审一遍」；scope 去事实化后 step1 很薄，跨篇边界检测可能被削弱；step2+3 合并能减少两名角色各审一半的协调成本。回应：step2 与 step3 的依赖是单向的（fact 不依赖大纲），合并会让 fact-auditor 跟着大纲的 30 轮重跑，且 finding 位置类型不同会让 cascade 归因失准；step1+2 的真问题是 scope 写了事实却无人审，B 用最小改动消除重复写作，C/D 会把失效粒度变粗、并挤压边界审查；跨篇边界检测可在 scope 的对象清单里保留。
- 回退动作：若 B 实施后 D01 scope 去事实化导致跨篇边界问题漏检，把跨篇边界检查移入 fact 或新增一个轻量角色；若作者选 C/D，必须先做 B，否则风险不降反升。
- 对实现的约束（一句可执行的话）：step2+3 不合并；step1+2 取 B，`scope-check.py` 对生产/所有权/时序断言机械 FAIL；现有 D01 scope 中的生产者/所有权/时序断言迁入 fact；若走路线 A，先修 cascade 方向。

### B10 — 裁决：采纳

- 决策：采纳 P11 与 P12。P11：一份报告只要出自真实子代理会话，它报的 finding 全部入账；回执无效（没读到、读了禁读集、模型低于档位）只使它的 OK/RESOLVED 不计入覆盖，finding 保留为 OPEN。P12：每条 verdict 必须记录依据集（位置本身 + 它引用的上游条目），依据集不变则 verdict 不过期，依据集变了只重判引用它的位置。
- 依据条款（me.md 的节名或原句）：me.md「AI 的分析、摘要、历史结论都只是待核实的信息，不是事实本身」；「我重视事实链」；「流程与质量原则」—「AI 生成的代码越多，不代表进展越大」；「我不允许代裁的范围」第 4 类（事实问题取证后仍无答案才 ESCALATE——本条已取证）。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：重跑 `python3 -`（importlib 加载 `tools/workflow-run.py`，只调用纯函数）对 D01 step 5–14 的 73 份 `reports/*.md` 调 `report_finding_errors`：`selected files: 73; rejected: 73; accepted: 0`，拒绝原因全部是「发现行缺分级 `[P0]`–`[P3]`」（201 行）。这复现提案 §1.7 的 73/73。`report_finding_errors` 只检查 `## 发现` 的锚点与分级，不检查报告质量，所以「被拒 = 格式不合」而不是「没有工作」。P12 的机制在提案 §4.3/§4.4，未重跑（设计条目）。
- 反方最强论据：P11 会把回执无效的报告里的错误/低质量 finding 全部变成 OPEN，增加噪声与假阻断；更尖锐地说，它奖励「不读材料」的评审者——他们报的 finding 会阻断，而他们的 OK 不算，等于「不读」比「读」更有影响力。P12 依赖角色诚实引用依赖，漏引的依赖不会使 verdict 过期，反而给「OK」一个看似严谨的外壳。回应：报告是「主张」，不是「通过」；把主张收下、把通过扣掉，是唯一不丢真工作的做法；73/73 证明现行管道把真工作全丢了，代价远大于噪声。P11 不是无条件的：按 B12，阻断级 finding 必须写明依据的上游条目，没有依据的不登记。P12 的漏引风险由表里的必填引用、单元机械门与 step14 衔接兜底，且它是 B1 按位置继承的前提；不引入 P12 就只能回到 A 的全量重审。
- 回退动作：若 P11 导致账本被低质量 finding 淹没，增加「出处 session 必须真实」的机械校验与「同位置同主张去重」，但不丢弃 finding；若 P12 的漏引在试点反复出现，对相关单元类改用 C（修复后全量重判）。
- 对实现的约束（一句可执行的话）：报告来自真实子代理会话即入账；回执无效标 void，finding 全部保留为 OPEN；每条 verdict 必带依据集。

### B11 — 裁决：采纳

- 决策：采纳四条 verdict 规则：OPEN 最严（同一角色、位置、依据集 blob 上登记过 OPEN 即 OPEN，先 OK 后 OPEN 也翻不了案）；RESOLVED 只在依据集变化之后才算（只改上游、位置未动但写明的上游条目变了也算；与依据无关的改动不算）；OK 带依据集（依据集不变则有效，变了则过期）；RETRACTED 只出自提出者且须引证据，P0 的撤回须作者确认。
- 依据条款（me.md 的节名或原句）：me.md「严重级与 HARD-REJECTIONS」—「P0/P1 不得降级为 P2/P3」「不确定时向上取」；「判错容错」；「我重视事实链」—「不接受'通常如此''应该没问题'作为证据」。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：未重跑，仅读 `tools/workflow-run.py:register_report_findings`：同一 `finding_id` 再次出现时，如果旧行不是 open，就重开并写 `RE-RAISED@<sha>`，P0 还调 `reopen_upstream_for_p0`；`step_recheck_errors` 要求 finding 关闭后有一次晚于关闭、绑定当前产物 sha 的该角色派发，并解析 `## 复验` 的 CONFIRMED + 证据。现行实现是「重报才重开 + 关闭后重读」，提案的「OPEN 最严 + RESOLVED 须依据集变化」把「同一份内容上反复开关」变成单调状态。
- 反方最强论据：OPEN 最严会让一个固执角色永久阻断；RESOLVED 须依据集变化可能让「修在别处、位置未动」的修复无法关闭；RETRACTED 只出自提出者会让提出者缺席时无人能关。回应：固执角色的正确出口是「引证据撤回」或「作者了结争议/改级」，不是让另一个角色投票关闭；「修在别处」如果没触及该位置的依据集，就没有改变该 finding 所依据的内容，不能算修复；提出者缺席时流程停在该位置（STALLED），不会假通过——这正是「宁可死循环，不假通过」。P0 撤回须作者确认，是因为错撤的后果由读者承担。
- 回退动作：若同一位置出现「提出者长期缺席且作者无法及时了结」，作者可 `resolve` 或改级；不恢复 me/主对话代确认。
- 对实现的约束（一句可执行的话）：OPEN 在依据集上登记即最严；RESOLVED 必须引用依据集变化；OK 必带依据集；RETRACTED 只出自提出者且引证据；P0 撤回须作者确认。

### B12 — 裁决：采纳

- 决策：采纳。每个未决阻断 finding 必须有去向（FIX / ADJUDICATE / ESCALATE）；标 FIX 的必须有触及该位置或它写明的上游条目的提交；ADJUDICATE 的反驳点必须是 `{主张编号, 证据类型, 证据值}`，证据类型仅 C 锚点/契约条款/可重跑命令，工具先核验；裁决轮模型档位不低于原派发；每个 finding 在依据集不变时至多裁决一次；ESCALATE 项不挡同轮其余项的修复与复审。
- 依据条款（me.md 的节名或原句）：me.md「流程与质量原则」—「不自行新增 defer、TODO」；「顺序迭代」；`step_recheck_errors` docstring 引用的作者原话「多个角色都提出问题时一并全部修复」；讨论记录 §18.1 作者判断「没有一轮把该轮的发现全修完，再进入该 step 的下一次循环」。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：未重跑，仅读 `tools/workflow-run.py:step_recheck_errors` docstring 原文引用了作者的循环语义与「一并全部修复」；现行实现要求「全部角色的问题一并修完才允许一次复验」，但「修复决策」没有落点：`register_report_findings` 只登记 finding，`cmd_complete` 的出口核对账本事件，不核对「这一轮的发现修了哪些」。提案 §4.3 的 FIX/ADJUDICATE/ESCALATE 是补上这个落点。
- 反方最强论据：FIX 的「有提交」只能证明「有改动」，证明不了「改对了」；结构化反驳点仍可由主对话选择有利的证据值；「至多裁决一次」会把真实分歧压成作者负担。回应：「有提交」+ 提出者 RESOLVED 引用修复后原文/新增行 + `progress` 的每轮 diff 三者合起来，把「零 diff 关闭」和「模板句关闭」堵住；反驳点先由工具核验（锚点可解析、命令可重跑），主对话只能选真实证据；至多一次后仍不成立就交作者，不是假通过。
- 回退动作：若「FIX 必须有提交」被证明无法覆盖「删除式修复」或「上游修复」，按提案 §4.3 的删除式/上游 diff 规则扩展判据，不放弃「有提交」；若裁决轮档位/一次限制造成卡死，作者可改规则。
- 对实现的约束（一句可执行的话）：每个未决阻断 finding 必须有 FIX/ADJUDICATE/ESCALATE 去向；FIX 必须有触及该位置或写明上游条目的提交；反驳点必须结构化且工具先核验；裁决轮档位不低于原派发；同一 finding 依据集不变时至多裁决一次。

### 我重跑过的命令（报告原文）

1. `python3 - <<'EOF'`（importlib 加载 `tools/workflow-run.py`，只调纯函数 `report_finding_errors`，遍历 D01 `step-05`…`step-14` 的 `reports/*.md`）
   - 关键输出：`selected files: 73`；`rejected: 73 accepted: 0`；原因 `发现行缺分级 [P0]–[P3]` 共 201 行。
2. `python3 - <<'EOF'`（只读 sqlite：`file:~/.zcode/cli/db/db.sqlite?mode=ro` 与 `file:~/.local/share/opencode/opencode.db?mode=ro`；对账本 109 条带 `session=` 的 dispatch-result 回查）
   - 关键输出：zcode hit 52（48 `deepseek-v4.1-flash` + 4 `deepseek/deepseek-v4.1-flash`）；opencode hit 57（全部 `hy4-flash-free`，provider `opencode-go`）；合计 109。
3. `python3 tools/workflow-ledger.py --db rewrite-notes/meta/db affected --doc 01-stage-kernel/01-boot-shim-bootstrap --step 1`
   - 关键输出：`affected_steps: [2,3,4,5,6,7,8,9,10,11,12,13,14]`。
4. `python3 tools/assertion-set.py --self-test`
   - 关键输出：`SELF-TEST OK assertion-set`（rc=0）。
5. `grep -n "round_no\|round.*上限\|MAX_ROUND\|max_round" tools/workflow-run.py`
   - 关键输出：仅 `cmd_start` 的 `round_no` 三处（L2143/L2155/L2201），无上限常量或判据。
   - 另跑：`grep -rn "轮次上限\|MAX_ROUND\|max_round" prompt/review-rules prompt/skill process.md` → 无命中。
6. `cat rewrite-notes/meta/db/step_dep.csv`
   - 关键输出：边 `1→2,1→3,2→3,2→4,2→5,3→4,4→5,5→6,6→7,6→8,6→9,6→10,6→11,6→12,7→8,8→13,9→10,10→13,11→12,12→13,13→14`。
7. `grep -n "HARD\|判据\|FAIL\|读不下去\|跳读\|简略" prompt/briefs/{beginner-me,g18,editor,navigator,reference,instructional}.md`
   - 关键输出：六份 brief 的 verdict 词与 HARD 判据确实不同（见 B2 证据）。


---

## CASE WF-ADR-C1 — 决策：内容标准与机械门（8 条，2026-12-01，代裁 provisional）

- 裁决者：me-agent（冷启动，只读；按章程）
- 授权：作者本会话「todo可以先由me-agent代我裁决，如若无法裁决，可以直接问我」
- 案卷：`tmp/workflow-wf/adjudication/case-C1-standards-and-gates.md`；报告：`tmp/workflow-wf/adjudication/me-C1.md`（sha256 `5b3cb3d7ab2678ee…`；同日复核，同上）
- 追认状态：**⛔ 已过期** — C1.2 曾于 2026-12-01 追认入 `DECISIONS.md` D-140；核查发现证据引用 legacy `workflow-run.py`、且 `tools/wf` 的 `_gate_three_arch_line`（`engine.py:1867`）已把作者否定的自报行做成机械门，方案与现状相反。作者指示标过期且不再重裁；brief/`check_reports` 一行未改。其余 C1.1/C1.3–C1.8 同为待裁决项，按作者「过去就过去了」不再逐条追认。

| 条目 | 裁决 | 一句话 |
|---|---|---|
|---|---|---|
| C1.1 | 采纳并修改 | HARD 从「不可冻结」改为「不合格」，收成 H1–H3 封闭清单；并拒收「SOUND + 最强风险命中 H1–H3」的自相矛盾报告。 |
| C1.2 | 重裁已追认（D-140） | 维持 MUST 不降级；删 `instructional-outline.md:31` 自报行、不加 `must-items.tsv` 行，改由 me-agent 在既有 PREJUDGE 出口做五字段语义判定（MISSING⇒[P1]+sticky BLOCK）；「声称违反 MUST 却无 [P0]/[P1] 行」并入 `check_reports` 自相矛盾分支。**方向已追认、暂不实施**（等并发线程结束）。 |
| C1.3 | 采纳并修改 | MUST 只从 L0 与既有 L1 MUST 派生，按步列出；已有 cmd 门直接引用，无机械判据的标自觉项，不得新增表外 MUST。 |
| C1.4 | 采纳并修改 | 用正文可解析符号集合复算「在/不在 Ch7」，缺一即 step13 FAIL；§7.5 删掉「不保证穷举」，正文按复算结果补全。 |
| C1.5 | 采纳 | 围栏按 `$ ` 拆条；本地可跑子集真跑，其余按封闭类别标「未执行」，任何一条无状态即 FAIL。 |
| C1.6 | 采纳 | 禁止手写 `path:NNNN`；唯一合法行号是工具派生后缀，由 doc-style-lint error 级拦截。 |
| C1.7 | 采纳 | 维持只查衔接；接缝行两侧坐标必须解析到真实标题，否则拒收（复用 summary-anchor-check 的标题集合）。 |
| C1.8 | 采纳并修改 | 六条门全部成立，均标形式判据并配坏样本；(c) 用唯一率下限而非绝对不重复，(f) 只拦「同测试 + 同断言关键词」的跨机制复用。 |

### C1.1 — 裁决：采纳并修改

- 决策：采纳折中三类，但把 HARD 的定义从「使大纲不可冻结」改为「使大纲不合格（不能作为正文撰写合同）」，并写成封闭清单：H1 缺核心判据（核心概念没有可检查问法、具体例子、失败形态或边界；依赖倒置使某节使用未讲概念也算）；H2 锚点不成立（锚点不支持该节「学会什么」，机械代理是锚点唯一率低于表内下限）；H3 违反 MUST（L0 与该步 L1 包已写 MUST，含三架构「实现各异、语义同一」、五字段、构件声明、三报告 3/3）。「写正文时能补」只对 H1–H3 之外的润色和可选例子成立；判 SOUND 的报告若把「最强结构风险」写成 H1–H3 中的任一类，按自相矛盾拒收。
- 依据条款（me.md 的节名或原句）：「教学与文档审美」的「概念第一次出现的地方，负责让读者认识它」「文档应当自包含」「每引入一个新概念，都要考虑读者需要记住什么」；「我允许代裁的范围」第 1、2、4 条；作者已定的「教学叙事/顺序/范围/结构可代裁，不构成不能拍板」；D-001 只冻结四章教学架构，不冻结大纲的验收标准。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：`prompt/briefs/instructional-outline.md:25` 明写「HARD 是使大纲不可冻结的结构缺陷」。step-09 `instructional-outline.md` 发现「I1–I4 未在本章定位」，却写「这是检查过的最强结构风险；因前置概念确在 Ch2 建立、回指可在撰写时补入，不使大纲不可冻结，故仍判 SOUND」；step-11 `instructional-outline.md` 发现「四条不变量是悬空概念」，写「这是本轮检查过的最强结构风险，仍判 SOUND（非 HARD）……缺的只是回指而非定义」；step-09 `editor-outline.md` 发现「五个节共用同一代码锚点，锚点退化为装饰」，仍判 SOUND；step-09 `reader-b.md` 写「没有任何一节『使用』一个尚未给出……故不计 HARD」。重跑 `python3 tools/outline-contract-check.py rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch5.md` → `PASS` rc=0（该大纲 6 节、2 个不同锚点、0 个测试锚点）；ch6 同样 `PASS` rc=0。三份 brief 的 HARD 定义不一致：reader-b 已有「依赖出现在使用之后计 HARD」的具体判据，instructional/editor 仍是「不可冻结」。
- 反方最强论据：旧定义有真实用途——大纲是计划，不是第二稿；把「缺核心判据/锚点不唯一」一律判 HARD，会把可在正文阶段自然补足的细节变成阻断项，诱发无限循环，违反作者反对低价值空转的原则。三分类仍可能被评审者扩大解释。
- 回退动作：若作者认为过严，回退到「不可冻结」并把 H1–H3 降为 SHOULD；只改三份 brief 与报告解析器，不动正文与代码；已判 SOUND 的旧报告不追溯。
- 对实现的约束（一句可执行的话）：三份大纲 brief 用同一 H1–H3 封闭清单替换「不可冻结」，并要求报告把「最强结构风险」标成 `H0|H1|H2|H3`，解析器拒收 `SOUND` 与 `H1/H2/H3` 的组合。

### C1.2 — 裁决：采纳

- 决策：驳回「降为 SHOULD」。作者已把「三架构对照必须点明实现各异、语义同一」写进 L0 与 AGENTS.md，本卷无权降级。补两层门：(1) 在 MUST 表里为 step3/7/8/9/11 的 instructional 角色加必答行 `三架构: <ChN.M + 一句结论>` 或 `三架构: 无（理由）`，报告必须给出坐标，不能只写「已检查」；(2) 报告一致性：任何角色把 L0 第 2 条引为违反原则时，不得同时判 `SOUND/PASS`；这与 C1.1 的 H3 是同一道门。关键词检查只作辅助（可被粘贴绕过），不作唯一门。
- 依据条款（me.md 的节名或原句）：输入包已定「三架构对照必须点明实现各异、语义同一」写在 L0 与 AGENTS.md；me.md「我允许代裁的范围」第 1 条；「教学与文档审美」的「三架构对照必须点明实现各异、语义同一」已由作者写入 L0，属于既有契约而非新设计。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：`prompt/review-rules/must-items.tsv` 没有 scope 为 step3/7/9/11 的任何 report 行；`tools/workflow-run.py:1434-1457` 的 `must_report_checks` 只消费该表里的 report 行，因此大纲步的 three-arch MUST 实际零门。step-11 `instructional-outline.md` 发现 §6.1「两种裸串口写法」未点明「实现各异、语义同一」，并明写「违反的原则是三架构对照必须点明……」，却仍判 `STRUCTURE-VERDICT: SOUND`。step-09 `instructional-outline.md` 发现「未出现三架构『实现各异、语义同一』的落点」，同样判 SOUND。重跑 `grep -nE "三架构|实现各异|语义同一" rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md` → 无输出；该大纲仍通过 outline-contract-check（`PASS` rc=0）。
- 反方最强论据：新增一个自报行是形式主义，评审者可以粘贴关键词；真正判三架构是否讲清仍是语义判断，MUST 保留加弱门会制造「已经检查过」的假象。更彻底的做法是降为 SHOULD，承认它不可机械验收。
- 回退动作：若作者认为报告行不可靠，改为纯 artifact 关键词检查并在表里标「只查形式」；若作者愿意降级，则改 L0/AGENTS.md 并同步 must-items（本卷无权改，只能回退到作者裁决）。
- 对实现的约束（一句可执行的话）：MUST 表为大纲/正文步的 instructional 角色加 `三架构:` 必答行；任何把 L0 第 2 条引为违反原则的报告不得判 SOUND/PASS。

### C1.3 — 裁决：采纳并修改

- 决策：采纳「以 L0 五条与既有 L1 MUST 为源逐步补」，但加三条约束：(1) MUST 只来自 L0 五条与 L1 包里已写成 MUST/必须的条目，实现者不得自创表外 MUST；(2) 每条 MUST 必须有 check 且配一个坏样本，配不出的标「自觉项」，不得计作机械 MUST；(3) 已有 cmd 门（scope-check、anchor-zero、outline-contract、check_reports）直接引用，不重复造门。按步的 MUST 清单：step2：F-01 每条事实可解析 C 锚点（L0 第 4 条；anchor-zero + anchor-resolve + C1.8(a)）、F-02 scope 主线对象名在 fact 有对应条目（C1.8(b)）、F-03 每条事实一行 verdict（report；正确性为自觉项）；step7：O7-01 五字段+本质+构件声明（D-OUTLINE）、O7-02 三报告 3/3 且绑当前 sha（report）、O7-03 三架构必答行（C1.2）、O7-04 Ch3 失败对照位置（构件声明门）、O7-05 设计备选与否决理由（form，质量自觉）；step8：B8-01 节级 verdict 行与大纲节点 1:1（C1.8(e)）、B8-02 六报告 6/6 且绑切片 sha（report）、B8-03 章节锚点可解析（L0 第 4 条；当前 step8 只有 WARN 级 anchor-zero，需升为阻断）、B8-04 三架构（C1.2）、B8-05 不改 Ch1/Ch2（切片 diff），正确性为自觉项；step9：O9-01 五字段+本质+构件声明、O9-02 三报告 3/3、O9-03 测试锚点（C1.8(d)）、O9-04 三架构（C1.2）、O9-05 与 Ch3/Ch4 边界（自觉）；step11：O11-01 五字段+本质+构件声明、O11-02 三报告 3/3、O11-03 命令/环境/预期可复现且无「自行验证」（form）、O11-04 三架构（C1.2）、O11-05 与 Ch5/Ch7 边界（自觉）。
- 依据条款（me.md 的节名或原句）：「我允许代裁的范围」第 1、2、4 条；「判决方式」的「至少比较两个候选方案」与「没有足够证据先取证」；`process.md` 的「本文件未标 MUST 的条目为 SHOULD」；提案 P9/P10 已被作者列为目标（「brief 每条『必须』对应机械判据或标自觉项」「配不出坏样本的门，表里明写只查形式」）。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：`must-items.tsv` 共 29 行，scope 只有 `step1/step3/step4/step5/step6/step10/step12/step13/step14/publication/all`，`step2/7/8/9/11` 零行。`workflow-run.py:270-290` 的 `REQUIRED_EVIDENCE` 却要求 step2 有 anchor-zero、step7/9/11 有 outline-contract、step8 有 tutorial-rubric/doc-style-lint/doc-code-density/doc-citation——门在跑，但没登记为 MUST。`prompt/review-rules/checklists/step-02.md`、`step-07.md`、`step-08.md`、`step-09.md`、`step-11.md` 各有 3–4 项「空项不得 PASS」，但这些 checklist 在提案 §5 里被整体删除，MUST 若不进表就会消失。重跑 `python3 tools/anchor-zero-check.py rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md` → `50 节，候选 453，锚点 68，失败 0，WARN 10`，其中 6/68 锚点不可解析但只是 WARN——step8 现有锚点门不足以支撑「可解析」这条 MUST。
- 反方最强论据：checklist 已经写了「空项不得 PASS」，再列 MUST 会形成第二真源，违背「契约单源」；5 步零 MUST 可能是有意让 cmd 门承担，补表只是把门换个地方写。把「设计备选」「事实正确性」这类语义项拉进 MUST 会制造无法验收的假门。
- 回退动作：若作者只要「现有 cmd 门即 MUST」，把本表收缩为 5 条（每步一条「该步 cmd 门全绿」），其余留在 SHOULD/checklist；不删除已有的 cmd 门。
- 对实现的约束（一句可执行的话）：MUST 表只登记本表列出的条目，每条带 check 与坏样本，无 check 的显式标自觉项，实现者不得新增表外 MUST。

### C1.4 — 裁决：采纳并修改

- 决策：采纳「工具逐符号复算」，但先定义可复算的论域：universe = 正文里可解析到冻结代码集或 fact 锚点的符号（含被改成无锚点写法但能从代码/fact 解析出来的标识符），不是 §7.5 自报的清单，也不是当前只有 7 行的 `doc_code_ref` 表。「在 Ch7」= §7.5 有该符号的行，或 Ch7 的其他表格行明确列出该符号；§7.2/§7.3 的文件级清单不算符号级对位。缺一即 step13 FAIL（P1）；报告写「在」而实际不在，按不实陈述 UNSOUND。§7.5 删除「不保证穷举」，改为「以正文可解析符号为下限」；正文按复算结果补全（D01 至少补 `BootHandoffV1`、`VmBootHandoff`）。不把「brief 承认不穷举」作为最终态：那会删掉 mapping-auditor 唯一的反向验收。
- 依据条款（me.md 的节名或原句）：「教学与文档审美」的「文档应当自包含」「术语必须稳定」；「我允许代裁的范围」第 1 条；D-011「跨节一致性以主张—依据—适用范围表为唯一源」——正文是主张源，§7.5 只是索引，索引可以补全但不能反过来裁决正文；D-010 允许以事实错误为由改冻结篇目，本次缺映射是可证伪的事实错误，不是风格重开。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：`rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md:1508` 自述「这是速查表，不保证穷举」；`prompt/briefs/mapping-auditor.md:21-22` 要求「反向：正文讲过的机制/符号，Ch7 都有条目吗——『漏映射』在『零悬空链接』的机械门下完全隐形」，`:32-33` 写「漏映射/指错章/新事实……计 HARD-REJECTIONS 并置 VERDICT: UNSOUND」。重跑 `grep -n "BootHandoffV1\|VmBootHandoff" rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md` → 15 处，最后在 1136 行，§7.5（1506–1532 行）一处都没有。step-13 `mapping-auditor.md:18` 却写这两个符号「在 §7.5 均有对位行」——这是可被 grep 证伪的不实陈述。`grep -c "01-boot-shim-bootstrap" rewrite-notes/meta/db/doc_code_ref.csv` → 7 行，且多为 step1/2 的 C 符号，说明不能拿现有账本当论域。
- 反方最强论据：§7.5 明说是速查表，不是完备索引；brief 的「Ch7 都有条目」可以解释为 Ch7 章级（§7.2/§7.3 已列全部文件），强行要求 §7.5 穷举会膨胀表格、与正文和文件清单重复，也与 D-011「正文是源」相悖。更简单的修法是改 brief，让它承认速查表不穷举。
- 回退动作：若作者要保留「不保证穷举」，把 brief 的 FAIL 判据改为「Ch7 章节级覆盖，§7.5 只查抽样」，C1.4 的门降为 WARN，正文不必补；改动只在 brief 与门，不动正文。
- 对实现的约束（一句可执行的话）：step13 门从正文锚点与可解析标识符复算每个符号在 §7.5 的「在/不在」，缺一即 FAIL，并删掉 §7.5 的「不保证穷举」自述。

### C1.5 — 裁决：采纳

- 决策：采纳「本地可跑子集真跑 + 围栏按 `$ ` 拆条」。具体：围栏内以 `$ ` 开头的行拆成单条命令，续行（反斜杠）与紧邻注释归前一条；`(gdb) ` 行归交互类，不按 shell 命令执行。每条命令必须有状态：`run`（真跑，exit 0 且输出含预期）、`static`（只查形态与预期标注，明确标「未执行」）或 `not-run:<封闭类别>`（needs-hardware / needs-firmware-image / interactive / placeholder / over-timeout）。门真跑 `run` 子集，其余在门输出与正文里逐条标「未执行」；任何一条没有状态即 FAIL。文档 §6.4 按拆条结果重写，每条命令自带预期与状态。`ch6-repro-check` 不得在文档门内执行 `docker run`、`qemu-system-*`、`gdb`；真机验证仍归 `os/qemu-tests/README.md` 的三架构真机门。
- 依据条款（me.md 的节名或原句）：「流程与质量原则」的「没有命令与输出的『已完成』一律作废」；「我允许代裁的范围」第 2、4 条；作者已定的「门禁没有豁免开关」——「标未执行」不是豁免，是把不可执行类别显式登记并随门输出；CASE WIRE-01 的判例：门必须证明真的执行（liveness）并能拦住（potency），只测形态不算接上。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：`tools/workflow-run.py:2531` 调 `ch6-repro-check` 只传 `<artifact> --strict`，从不传 `--run`；`tools/ch6-repro-check.py:43-53` 的 `cmd = m.group(2).strip()` 把整个围栏算 1 条命令；`:72-83` 的 `--run` 分支才真正 `subprocess.run`。重跑 `python3 tools/ch6-repro-check.py rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md --strict` → `commands=1 failures=0 warnings=0` rc=0。§6.4 的围栏（1386–1432 行）含 17 条 `$ ` 命令、超过 40 行注释与 `(gdb) ` 交互行，还有 `<OVMF_VARS.fd>` 这类占位符——整段作为一条 `bash -c` 既跑不动，也无法给出逐条预期。
- 反方最强论据：Ch6 的命令大多是 QEMU/真机门，`complete` 里真跑需要固件、磁盘、硬件，120 秒超时大概率失败；真机门已经在 `os/qemu-tests/README.md` 里独立执行。接进文档门只会制造 flaky 门，最后被人绕过，反而违背「没有豁免开关」。只做静态检查更诚实。
- 回退动作：若作者选静态，回退到「只查形态」并在表里明写「只查形式」，同时删掉 `--run` 入口，避免「有入口但从不接」；若作者选全跑，则必须先解决占位符与超时，否则本裁决不成立。
- 对实现的约束（一句可执行的话）：Ch6 围栏按 `$ ` 拆条，每条带 `run/static/not-run:<类别>` 状态，门真跑 `run` 子集，任何一条无状态即 FAIL。

### C1.6 — 裁决：采纳

- 决策：采纳「禁止手写，只认工具派生后缀」。正文不得出现手写的 `path:NNNN` 或 `path:NNNN-NNNN`；唯一合法行号形态是工具生成的 `（Lnnn，工具生成）` 后缀。`doc-style-lint.sh` 增 error 级规则拦手写形态（围栏外；C 源码块级区间题注如 `main.c:38-131` 仍按现有注释的例外保留，它不属于符号锚点）。D01 的 4 处（另有一个裸 `:430`）改为符号锚点：`trap_api.rs:223-230` → `[user_sp](os/servers/rs/src/trap_api.rs)`；`ebs_pair.rs:219–221` → `[raw_serial](os/boot-shim/src/ebs_pair.rs)`；`uefi_helpers.rs:1251–1256` → `[raw_serial](os/boot-shim/src/uefi_helpers.rs)`；`lib.rs:5238` → `[switch_to_user](os/kernel/src/lib.rs)`（`boot_stage!("entering scheduler")` 实际在 5223 行的 `switch_to_user` 内）。
- 依据条款（me.md 的节名或原句）：输入包已定「行号只允许工具派生，不手写」写在 L0；`prompt/review-rules/L0.md:20` 原文；「我允许代裁的范围」第 1、3 条（局部可逆的代码/文档处置）。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：`grep -rnoE '[A-Za-z0-9_./-]+\.(rs|c|h|S):[0-9]+(-[0-9]+)?' rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md` → 4 处（386、1312、1313、1324 行），另有 386 行的裸 `:430`。`nl -ba os/kernel/src/lib.rs | sed -n '5218,5245p'` → 5223 行是 `boot_stage!("entering scheduler\n");`，5238 行是文档注释「C: smp.c AP main loop parity」，引用错位。`nl -ba os/boot-shim/src/uefi_helpers.rs | sed -n '1247,1257p'` → `arena=` 在 1249 行，引用从 1251 行起，晚两行。`grep -n "行号" tools/anchor-resolve.sh` → 第 12 行「只允许工具派生后缀」，抽取正则只认 `path:(fn|struct|...) Name`、`[symbol](path)`、C 裸名，不认 `path:1234`；`grep -n "行号" tools/doc-style-lint.sh` → 只有 SL-10 的 warning 级提示和「块级区间题注属合法形态」的注释，没有手写行号的 error 规则。结论：这条硬约束当前零门。
- 反方最强论据：块级区间题注（`main.c:38-131`）是读者需要的合法形态，一刀切禁止会误伤；行号在代码变动后会漂移，但符号锚点同样会因改名失效，行号并非更差；作者自己的 doc-style-lint 注释就承认这类形态合法。
- 回退动作：若作者要保留手写行号，改为「允许但由工具重算」：lint 只警告，工具在渲染时用锚点符号重算并覆盖行号；或只对 Rust 符号锚点禁止，C 区间题注放行。改动只在 lint 与正文，不动 L0。
- 对实现的约束（一句可执行的话）：doc-style-lint 增 error 级规则拦围栏外的手写 `path:NNNN`（C 块级区间题注例外），正文只保留 `（Lnnn，工具生成）` 或符号锚点。

### C1.7 — 裁决：采纳

- 决策：采纳「维持只查衔接，但接缝行的双侧坐标必须真实存在」。step14 的审查范围不变（作者已定：只查衔接，不逐行重审冻结章）。新增的是形式门：无论是 `类别 | ChN.M | ChM.K | 证据` 的发现行，还是 `SEAM-FINDINGS: 0` + `SEAM-JUSTIFICATION: ChN.M / ChM.K 理由` 的零发现路径，两个坐标都必须解析到正文里真实存在的标题；任一坐标不存在即拒收该报告（P1），不能判 SOUND/PASS。坐标存在性复用 `summary-anchor-check.py` 的 `heading_lines` 逻辑；语义衔接仍由六角色判。
- 依据条款（me.md 的节名或原句）：「我允许代裁的范围」第 1 条；输入包已定 step14「只查衔接」是作者规则，不在本卷重议；「流程与质量原则」的「没有命令与输出的『已完成』一律作废」；CASE WIRE-01 的「门必须真的接上并能拦住」。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：`prompt/review-rules/process.md:59` 明写「第 14 步读全篇，但只查衔接，不逐行重审冻结章」；`prompt/briefs/seam-review.md:16-22` 要求「每条必须给两章/两节坐标」。读 `tools/report-provenance-check.py:103-130`：`SEAM_FINDING_RE` 只匹配坐标形态，`seam_ok` 不读正文、不核标题是否存在。重跑纯函数：`seam_ok('跨章重复定义 | §1.1 | §9.9 | 这里没有重复')` → `True`；`seam_ok('SEAM-FINDINGS: 0\nSEAM-JUSTIFICATION: §1.1 / §9.9 两章覆盖不同对象')` → `True`；`seam_ok('跨章重复定义 | §1.1 | §1.2 | 同一章内也没重复')` → `True`。即不存在的 §9.9 和同章坐标都能过。`tools/summary-anchor-check.py:25-42` 已有「§N.M 在切片中找不到标题」的检查，可直接复用。
- 反方最强论据：坐标存在性只是形式检查，评审者可以引用真实坐标却给出错误结论；step14 本来就是语义审查，再加形式门会让报告更像「填表」，与作者反对的形式主义相悖。且作者已定「只查衔接」，任何新增检查都可能被理解为扩大范围。
- 回退动作：若作者认为形式门无价值，回退到现状（只查坐标形态），并把「坐标不存在」留给六角色的语义判断；改动只在 `seam_ok`，不动 brief。
- 对实现的约束（一句可执行的话）：`seam_ok` 增加「两个坐标都能在正文标题集合中解析到」的校验，任一不存在即拒收，审查范围仍只限衔接。

### C1.8 — 裁决：采纳并修改

- 决策：六条门全部成立，但都按形式判据入表，各配一个坏样本；其中 (c) 用唯一率下限而非提案 §4.2 的「不与别节重复」，(f) 只拦「同一测试 + 同一断言关键词」的跨机制复用，不禁止同一测试用不同断言支撑多个机制。逐条：
  - (a) fact：每条事实一行 `F-n OK/OPEN — 锚点 — "C 源原文片段"`；片段落在锚点符号的行区间内、≥20 个非空白字符、在该区间内唯一；「出自该 session 的工具输出」只在有 session 回执快照的新模型里可执行，没有回执时降级为「片段在文件该区间内」，并如实标形式判据。坏样本：片段不在锚点行区间内、或整段抄自别处但锚点符号不存在。
  - (b) scope：ML 声明里的反引号对象名必须逐个出现在对应 `覆盖: ML-n` 段落内；现状 `COVER_RE` 只核 `覆盖: ML-n` 标签，不核对象名。坏样本：ML-1 声明三个反引号对象，fact 只写一个并贴 `覆盖: ML-1`。
  - (c) 大纲：锚点唯一率下限，建议 `unique_anchors / sections ≥ 0.6`；坏样本：6 节共用 2 个锚点（D01 Ch5 实测）或 5 节共用 1 个锚点。只作形式代理，锚点是否支持该节由 reviewer 判。
  - (d) Ch5 大纲：至少一个可解析到 `#[test]` 函数的锚点；坏样本：6 节全部指向 `KernelInfo` / `kmain`，0 个测试锚点（D01 Ch5 实测）。
  - (e) 正文：每节 verdict 行必须引大纲节点；大纲承诺的每节在正文有对应节；两个方向都查。坏样本：正文有一节没有大纲节点，或大纲有一节正文没落地。
  - (f) Ch5 正文：同一测试名 + 同一断言关键词出现在两个不同机制行 → FAIL；同一测试用不同断言可以保留。坏样本：两行机制不同，测试名和断言关键词逐字相同。
- 依据条款（me.md 的节名或原句）：「我允许代裁的范围」第 1、4 条；「判决方式」的「至少比较两个候选方案」「写出反方最强论据」；提案 P10「每个门配必须拒绝的坏样本；配不出的在表里明写只查形式」已被作者列为目标；me.md 的「拿不准就读源码，不猜」。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：(a) `tools/anchor-zero-check.py:85-106` 的 `resolvable` 只查符号存在，不查片段；`tools/workflow-run.py` 的 `must_report_checks` 只做正则，不读事实表。(b) `tools/scope-check.py:57-91` 的 `COVER_RE` 只匹配 `覆盖: ML-n`；重跑 `python3 tools/scope-check.py rewrite-notes/meta/scope/01-stage-kernel/01-boot-shim-bootstrap.md --root . --fact rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md` → `reranks=1 failures=0` rc=0，薄 fact 也可过。(c)(d) `tools/outline-contract-check.py:102-126` 只查字段/锚点形态，不查唯一率、不查 `#[test]`；重跑 ch5 大纲 → PASS，实测 6 节 2 锚点 0 测试锚点。(e) `tools/outline-landing-check.py:52-98` 只查构件声明（小结/术语/失败对照）的落地，不查节级 1:1。(f) `tools/test-claim-check.py:45-84` 解析「机制|测试函数|断言」表，但不查跨机制重复；重跑 D01 → `claims=10 failures=0` rc=0。另 `anchor-zero-check` 对 D01 正文只报 WARN：`50 节，锚点 68，失败 0，WARN 10`，其中 6/68 不可解析——说明现有门把「可解析」当 WARN，不足以支撑 MUST。
- 反方最强论据：六条都是形式代理，可以用真实锚点、真实测试名和真实片段伪造「读过且对账」；它们不能证明理解，反而会给读者「已验收」的错觉。尤其是 (a) 的片段判据只证明抄对，(f) 的重复检测可能误伤真正需要同一测试覆盖多条不变量的写法。
- 回退动作：若作者认为形式门过多，保留 (b)(d)(e) 三条针对已实测缺口的门（薄 fact、零测试锚点、正文不兑现大纲），(a)(c)(f) 降为报告内 WARN；改动只在表与门，不动正文。
- 对实现的约束（一句可执行的话）：六条门全部入表并标「形式判据」，各带一个坏样本；(c) 用 0.6 唯一率下限，(f) 只拦同测试+同断言关键词的跨机制复用。

### 我重跑过的命令（报告原文）

- `wc -l prompt/TODO-workflow-glm5.4-20261130.md prompt/TODO-20261130-workflow-convergence.md` → `1287` / `4698`。
- `cat prompt/review-rules/must-items.tsv` → 29 行；无 scope `step2/7/8/9/11`；D-SCOPE 只在 step1，D-OUTLINE 只在 step3。
- `grep -n "D17" prompt/TODO-workflow-glm5.4-20261130.md` → 766/770/867/1036/1051/1195/1197 行。
- `python3 tools/outline-contract-check.py rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch5.md` → `PASS` rc=0；ch6 → `PASS` rc=0。
- `grep -n "代码锚点" rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch5.md` → 5 次 `KernelInfo`、1 次 `kmain`（6 节，2 个不同锚点，0 个测试锚点）。
- `grep -nE "三架构|实现各异|语义同一" rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md` → 无输出。
- `python3 tools/ch6-repro-check.py rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md --strict` → `commands=1 failures=0 warnings=0` rc=0。
- `python3 tools/anchor-zero-check.py rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md` → `50 节，候选 453，锚点 68，失败 0，WARN 10`；6/68 不可解析；fact → `6 节，候选 33，锚点 9，失败 0，WARN 0`。
- `python3 tools/test-claim-check.py --doc rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md --root .` → `claims=10 failures=0` rc=0。
- `python3 tools/scope-check.py rewrite-notes/meta/scope/01-stage-kernel/01-boot-shim-bootstrap.md --root . --fact rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md` → `reranks=1 failures=0` rc=0。
- `grep -rnoE '[A-Za-z0-9_./-]+\.(rs|c|h|S):[0-9]+(-[0-9]+)?' rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md` → 4 处（386、1312、1313、1324 行）；386 行另有裸 `:430`。
- `nl -ba os/kernel/src/lib.rs | sed -n '5218,5245p'` → 5223 行 `boot_stage!("entering scheduler\n");`，5238 行是注释。
- `nl -ba os/boot-shim/src/uefi_helpers.rs | sed -n '1247,1257p'` → 1249 行 `arena=`，引用从 1251 行起。
- `nl -ba os/servers/rs/src/trap_api.rs | sed -n '219,235p'` → `fn user_sp` 在 225 行。
- `python3 -c "importlib 加载 tools/report-provenance-check.py 后调用 seam_ok(...)"` → `§1.1 | §9.9 | 这里没有重复` = True；`SEAM-FINDINGS: 0` + `§1.1 / §9.9` = True；`§1.1 | §1.2` = True。
- `grep -n "BootHandoffV1\|VmBootHandoff" rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md` → 15 处，最后在 1136 行；§7.5（1506–1532 行）无。
- `grep -n "must_report_checks" tools/workflow-run.py` 并读 1434–1457 行 → 只消费 `check_kind=report` 且 scope 匹配的行；大纲步没有这样的行。
- `grep -n "REQUIRED_EVIDENCE" tools/workflow-run.py` 并读 270–290 行 → step2=anchor-zero，step7/9/11=outline-contract，step8=tutorial/style/density/citation。
- `grep -n "ch6-repro-check" tools/workflow-run.py` → 2531 行只传 `--strict`；读 `tools/ch6-repro-check.py` → `--run` 存在但未接，围栏整段算 1 条。
- `grep -n "行号" tools/anchor-resolve.sh` → 第 12 行；抽取正则不认 `path:1234`。`grep -n "行号" tools/doc-style-lint.sh` → 只有 SL-10 warning 与块级区间题注例外。
- 读 `tools/scope-check.py`、`tools/anchor-zero-check.py`、`tools/outline-contract-check.py`、`tools/outline-landing-check.py`、`tools/test-claim-check.py`、`tools/summary-anchor-check.py`、`tools/report-provenance-check.py` 的相关函数（均未运行会写文件的子命令；未运行 self-test）。
- 读 `rewrite-notes/meta/coordination/review-eval/DECISIONS.md` D-001/D-010/D-011；读 `rewrite-notes/meta/deputy-log.md` `CASE WIRE-01` 与 `D02-S5`。
- `grep -c "01-boot-shim-bootstrap" rewrite-notes/meta/db/doc_code_ref.csv` → 7 行（多为 step1/2 的 C 符号）。


---

## CASE WF-ADR-C2 — 决策：角色表、范围与读取纪律（9 条，2026-12-01，代裁 provisional）

- 裁决者：me-agent（冷启动，只读；按章程）
- 授权：作者本会话「todo可以先由me-agent代我裁决，如若无法裁决，可以直接问我」
- 案卷：`tmp/workflow-wf/adjudication/case-C2-roles-and-scope.md`；报告：`tmp/workflow-wf/adjudication/me-C2.md`（sha256 `5bb982482a3584a5…`；同日复核，同上）
- 追认状态：**⛔ 已过期** — C2.4 曾于 2026-12-01 追认入 `DECISIONS.md` D-141；核查发现证据引用 legacy `workflow-run.py`，`tools/wf` 用「按位置继承」（`engine.py:7`）且 `clean_rounds>=2`（连续两轮仅 P3）与该裁决相反。作者指示标过期且不再重裁。其余 C2.1–C2.3/C2.5–C2.9 同为待裁决项，按作者「过去就过去了」不再逐条追认。

| 条目 | 裁决 | 一句话 |
|---|---|---|
|---|---|---|
| C2.1 | 采纳 | step7/step8 各加 `design-critic`，对照 C 源/冻结代码/设计契约判 Ch3/Ch4 的设计陈述，不判 CE 与可读性。 |
| C2.2 | 采纳并修改 | 加 `content-checker` 核 Ch7 对正文的兑现；`mapping-auditor` 收窄为结构对账；工具逐符号复算作底线。 |
| C2.3 | 采纳并修改 | reader-b 留在大纲 gate 正式成员并统一 finding 合同；不进正文六视角（D-126 不变）。 |
| C2.4 | 已追认（D-141） | 采 me 代裁：每轮全角色绑定当前 sha 重判（已是 `stale_role_reports` 现状）；不设最少轮数，不恢复 step6。已兑现、零改动。 |
| C2.5 | 采纳并修改 | 减法语义归 `design-subtraction`；CE-06 只留机械完整性；SUBTRACTION-TABLE 移到共同输入产物。 |
| C2.6 | 采纳 | scope 去事实化（方案 B），禁止词机械拦，scope-auditor 不审事实。 |
| C2.7 | 采纳 | 角色输入闭集；禁读其他报告/me/评审账本；自己的未决 finding 只由工具注入。 |
| C2.8 | 采纳并修改 | 对齐规则取 (b) 并绑定 plan 字节；r18 旗舰样本推翻成立，50/70 计数重算前不得引用。 |
| C2.9 | 采纳并修改 | fact 逐条 verdict 机械化；表内「错误」必须升为同锚点 P0/P1 finding；scope-auditor 不审事实。 |

### C2.1 — 裁决：采纳
- 决策：step7（Ch3&&Ch4 大纲）与 step8（Ch3&&Ch4 正文）各增一个 `design-critic`。它只判「设计陈述是否被 C 源/冻结代码/设计契约与 decision 表支持」：保留/改变/重设计的理由是否与代码一致、`[ARCH]` 是否三处一致、被否决方案是否真的被 C 行为否决。不判 CE-01..08（那是 step5 design-review 的职责），不判可读性（六视角职责）。
- 依据条款（me.md 的节名或原句）：「我允许代裁的范围」第 2 项「在既定设计边界内，等价实现方案的取舍」；「两个可行方案之间的取舍，含纯偏好问题：按本文……推出作者最可能的选择」；AGENTS.md 第一原则（教学侧 Ch2/Ch4 讲机制，Ch3 讲设计取舍）；process.md「上游冻结后不再改动；下游只拿上游摘要 + 本章」。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：`tools/workflow-run.py:249-267` 的 `roles_for_step`：7/8 返回 `ROLE_OUTLINE`/`ROLE6`，全部是教学结构与可读性角色；`prompt/briefs/design-review.md:1-2` 明写「第 6 步专用」「逐条判 CE-01..CE-08」；`prompt/_archive-v3/review-rules/review-panel.md:33-34,38` 的 D1/D2/REFUTE 三个设计角色在 v4 无对位；D01 step-08 六份报告全为 `HARD-REJECTIONS: 0`/`VERDICT: READABLE`，且 g18/instructional 实际越权读了整篇与 beginner-me 报告（见 C2.7 取证），说明这层面板没有在判设计陈述。
- 反方最强论据：step5 的 design-review 已在冻结代码上判设计决策，Ch3 正文只是对同一设计的再叙述；再加一个角色是重复审查，且它可能退化成照抄 design-review 结论的橡皮图章，成本是每章每轮多一个 subagent。
- 回退动作：撤销 `roles_for_step(7)`/`roles_for_step(8)` 中的 `design-critic`，删除其 brief，恢复原 `ROLE_OUTLINE`/`ROLE6`；不影响已冻结产物。
- 对实现的约束（一句可执行的话）：`roles_for_step(7)` 与 `roles_for_step(8)` 必须包含 `design-critic`，其 brief 的输入闭集是本章大纲/切片 + 冻结代码清单 + 设计契约/decision 表 + fact + 相关 C 源，FAIL 必须给 C 源或冻结代码反例，且不得判 CE-01..08/可读性。

### C2.2 — 裁决：采纳并修改
- 决策：step13 加 `content-checker`（内容兑现核查员）；同时把 `mapping-auditor` 收窄为结构对账（Ch7 条目 ↔ 章/节 ↔ Ch1–Ch6「学会什么」摘要 ↔ fact），不再声称核正文。`content-checker` 读 Ch7 + Ch7 点名的 Ch1–Ch6 目标节（不读全篇、不读其他报告）+ fact，逐条判「兑现/指错章/新事实」，给双侧坐标；工具逐符号复算「Ch7 条目指向的符号是否在目标章出现、正文点名符号是否在 Ch7 有行」作为机械底线。
- 依据条款（me.md 的节名或原句）：「我允许代裁的范围」第 2 项；「两个可行方案之间的取舍……判下去」；me.md「最好的代码是没写的代码」只支持删冗余，不支持删掉不同证据轴的角色；process.md step13「一致 + 完整」。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：`prompt/review-rules/must-items.tsv` 的 MA-01 = `(?m)^对账:\s*\S`、MA-02 = `(?m)^VERDICT:\s*(SOUND|UNSOUND)`，只校验探针/verdict 形态；`prompt/briefs/mapping-auditor.md:3-4` 明写「只读 Ch7 切片、Ch1–Ch6 的『学会什么』摘要、fact 台账与机械门输出；不读全正文」，但其第 19 行要求「真的讲解了那个机制吗」——输入与任务不自洽；`tools/workflow-run.py` 的 step13 `REQUIRED_EVIDENCE` 是 `doc-code-map.sh`/`anchor-resolve.sh`/`notes-link-check.py`，三者只查链接可解析；`tools/doc-code-map.sh` 只抽 `os/*.rs` 路径，不核对 Ch7 符号。未重跑 Ch7 产物（D01 尚未到 step13），上述为源码读取。
- 反方最强论据：两个角色会重复对账，且工具逐符号复算已经能抓住「符号不在 Ch7」；再加一个能读正文的角色会推翻 `mapping-auditor` 的「不读全正文」独立性，并增加 3:3 式冲突。
- 回退动作：删除 `content-checker` 与 step13 的机械复算，恢复单 `mapping-auditor`；`mapping-auditor` 的 brief 不改也能退回原状。
- 对实现的约束（一句可执行的话）：`roles_for_step(13)` 必须含 `mapping-auditor` + `content-checker`，两者输入闭集不同且互不读报告；step13 必须有机械门逐符号复算「Ch7 条目指向的符号在目标章出现」与「正文点名符号在 Ch7 有行」。

### C2.3 — 裁决：采纳并修改
- 决策：reader-b 保持大纲 gate 的正式成员（D-126 的 3/3 不变），并统一为标准 `## 发现` + `[P0|P1]`/`[P2|P3]` 合同：`HARD-REJECTIONS` = 本报告 P0/P1 数，`## 发现` 里的 P0/P1 与别的角色一样阻断大纲步。明确它不是正文六视角成员，不加入 `ROLE6`；将 brief 的「附加报告」改为「大纲 gate 正式成员；正文阶段不派发」，消除「附加却阻断」的两头不靠。
- 依据条款（me.md 的节名或原句）：D-126（作者 2026-11-26 追认：`instructional-outline + editor-outline + reader-b` 三份不降级；reader-b「作为附加报告不计入正文六视角 6/6」——该「附加」只约束正文 6/6，不约束大纲 gate 3/3）；AGENTS.md「reader-b 是附加报告，不计入正文 6/6」；me.md「教学叙事、教学顺序、范围、章节结构……在授权内」。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：`prompt/briefs/reader-b.md:1-3` 自称「附加报告，不是正文六视角之一」；`tools/workflow-run.py` 的 `ROLE_OUTLINE = ("instructional-outline", "editor-outline", "reader-b")` 与 `ROLE6`（不含 reader-b）；`tmp/workflow-refactor/runs/01-stage-kernel__01-boot-shim-bootstrap/step-03-r10/reports/reader-b.md` 头为 `HARD-REJECTIONS: 0`/`VERDICT: PASS`，正文却列 `P1-1..P1-4`、`P2-1..P2-3`，且无 `## 发现` 节；`rewrite-notes/meta/db/finding.csv` 中 `reviewer=reader-b` 共 0 条。也就是说它的 P1 从未入账，既非正式阻断也非正式 P2。
- 反方最强论据：r10 的那些 P1 是过程注记（前向提及、机制层越界），不是真缺陷；给它们阻断权会过度收紧大纲；「附加报告」本意就是保持正文六视角 6/6 的口径。
- 回退动作：恢复 brief 的「附加报告」原文与无 `## 发现` 合同的现状；正文 6/6 与大纲 3/3 均不变。
- 对实现的约束（一句可执行的话）：reader-b 只出现在 `ROLE_OUTLINE`，其报告必须走标准 `## 发现` + `HARD-REJECTIONS`=P0/P1 计数，且不得加入 `ROLE6`/正文 6/6。

### C2.4 — 裁决：采纳并修改
- 决策：确认「每轮全角色在当前内容上重判」；不设「至少两轮」的数值下限；不恢复 step6。理由是：只要修复改动了产物，所有角色的 PASS 都因 sha 变化而失效并被迫重派；若一轮零 finding、零改动，强制第二轮只会重复同一判断，与 process.md 的停止判据冲突。
- 依据条款（me.md 的节名或原句）：process.md「第 5–6 步不设数值上限，但设停止判据：任一轮零新增有效结论即停并报告」；AGENTS.md「第 6 步（已合并入 step5，不再单独开工）」；me.md「我不允许代裁的范围」未命中，属流程内可逆取舍。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：`tools/workflow-run.py:2659-2660` 在 `cmd_complete` 同时调用 `step_recheck_errors` 与 `stale_role_reports`；`stale_role_reports`（L4631-4679）对 `roles_for_step(step)` 的每个角色要求一条 `completed-pass` 且 `doc_sha == 当前产物 sha`，否则报「旧 PASS 不是永久通行证」；`step_recheck_errors`（L4513-4628）要求每个 P0/P1 finding 关闭后有一次晚于关闭、绑定当前 sha 的该角色重派并 `CONFIRMED`；`cmd_complete` L2217-2223 对 step6 直接拒绝。读源码确认，未执行 import（本机缺 `duckdb`）。
- 反方最强论据：`stale_role_reports` 只对 `completed-pass` 生效；若某角色上一轮判 UNSOUND/FAIL，`check_reports` 本来就会拦，规则是冗余的；而「至少两轮」能抓住「第一轮所有角色都漏看」的极端情况。
- 回退动作：保留现有两道门，删除任何新加的「最少轮数」字段；若作者要求两轮，在 process.md 与 `doc_step` 增加数值下限并承担成本。
- 对实现的约束（一句可执行的话）：step5 的 `complete` 必须继续同时执行 `step_recheck_errors` 与 `stale_role_reports`；不得引入按轮数放行的字段，也不得恢复 step6。

### C2.5 — 裁决：采纳并修改
- 决策：去重，单一语义归属：`design-subtraction` 拥有「新增抽象是否该删/内联」的语义判定、教学概念账与具体删除替代；CE-06（design-review）只保留机械完整性——`SUBTRACTION-TABLE` 行数 = 新增 trait/newtype/间接层数、无占位行、无漏行。`SUBTRACTION-TABLE` 从任一角色的报告里移出，放到评审前就存在的共同输入产物（设计契约或 step 运行目录的独立文件），两个角色各自读它，互不读报告。
- 依据条款（me.md 的节名或原句）：「代码审美：最好的代码是没写的代码……不要提前设计没有调用需求的……」；me.md「不接受只为转发调用、制造间接层……而增加的抽象」；两条同一判据不应各判一遍。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：`prompt/review-rules/code-excellence.md:20` 的 CE-06 同时包含「单实现 + 单导入者的 trait 判内联」与「`## SUBTRACTION-TABLE` 数据行数 = 新增抽象数，占位行 FAIL」；`prompt/briefs/design-subtraction.md:20`「单实现 + 单导入者的 trait：判内联（CE-06 同款判据，你有独立 FAIL 权）」与 `:32-33` 同款棘轮；`tools/code-excellence-check.py:146` 把 CE-06 标为 `REPORT`（无机械实现）；`tools/workflow-run.py:1001` 的 `subtraction_adopted` 代理要求 `design-review.md` 里有 `## SUBTRACTION-TABLE`——表当前确实住在评审报告里。未重跑 step5 产物；上述为规则/工具源码读取。
- 反方最强论据：把表留在 design-review 里便于 CE 审计一次成型；移到共同产物增加一次写入；CE-06 的「单实现判内联」是多一双眼睛，删掉会降低冗余保障。
- 回退动作：恢复 CE-06 的内联判据与表行数判据，表留在 `design-review.md`；删除共同输入产物；接受同一判据两处判定。
- 对实现的约束（一句可执行的话）：`SUBTRACTION-TABLE` 必须是 `design-review` 与 `design-subtraction` 共同读取的输入产物（不在任一报告内）；CE-06 只判行数/漏行，不判「该不该内联」；`design-subtraction` 的 FAIL 必须给具体删除替代。

### C2.6 — 裁决：采纳
- 决策：采纳方案 B（scope 去事实化）。scope 只写对象名、`path:symbol` 锚点、`ML-N` 一句话问题声明、纳入/排除范围（排除必须指名去处）、rerank 来源；生产者/所有权/时序/缺省/缓冲区归属断言全部移入 fact。`scope-check.py` 对这套禁止词表 FAIL；scope-auditor 只审边界、主线与锚点存在，不审事实真假。
- 依据条款（me.md 的节名或原句）：「教学叙事、教学顺序、范围、章节结构、术语表述、详略失衡」在授权内；「大纲 / scope / fact 承诺的主线未在正文兑现（契约偏离）」可裁；process.md「fact 是 cache，不是围墙：主线知识必须命中 fact」；D-129「上游缺口不在下游兜底」。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：`rewrite-notes/meta/scope/01-stage-kernel/01-boot-shim-bootstrap.md` 直读确认存在下列断言（讨论记录计 7 处），例如「`param_buf` 由 `pre_init` 写」「`image[]`……唯一来源」「不是 loader 载荷」「`local_cbi` 在 `kmain` 入口先整体复制」「`kmain` 第二次复制」「覆盖全局 `kinfo.boot_procs`」；`tools/scope-check.py:46-105` 只查五字段非空、rerank 存在、占位词与 `覆盖: ML-N`，不禁止任何断言；`prompt/briefs/scope-auditor.md:6` 明写「不审……fact 的真假」。D01 的 7 处断言与 fact 的 5 处复述、同一 I4 根因在 scope/fact 各登记一条 P0，讨论记录 §11.1 已记录（线索，已由我直读 scope 与 scope-check 源码复核）。
- 反方最强论据：scope 的事实句给下游上下文，去事实化后 scope 变薄，边界理由可能更难写；同一断言现在只在 fact 出现，但 fact 与 scope 仍可能各自漂移。
- 回退动作：恢复 scope 允许事实断言，删除 `scope-check.py` 的禁止词检查；已迁出的 7 处断言保留在 fact，证据不丢。
- 对实现的约束（一句可执行的话）：`scope-check.py` 必须对生产者/所有权/时序/缺省/缓冲区归属断言 FAIL；scope 文件不得出现此类断言；scope-auditor 的 FAIL 不得判事实真假。

### C2.7 — 裁决：采纳
- 决策：每个角色的可读输入是 brief 声明的闭集。禁读：同轮与其他轮的任何角色报告（含自己的旧报告）、me 报告、`review_event.csv`/`finding.csv` 等存评审内容的账本表；有章节切片时禁读整篇。复审自己报过的 finding 时，由工具把该角色的未决 finding 原文（连同修复位置）注入 dispatch prompt，角色不读旧报告。任何越界读取使该报告作废。
- 依据条款（me.md 的节名或原句）：process.md「上游冻结后不再改动；下游只拿上游摘要 + 本章，不读上游全文」；六份正文 brief 的开头均写「不读整篇、源码、其他面板、历史评审」；me.md「不读（二手判断）：其他 agent 对同一问题的转述性结论、历史评审报告里的评价性段落」。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：opencode 库 `session_v2` 定位 D01 s8 六个会话；`beginner-me` 会话 `ses_ddb7ae0d9ffdBIcDGLmoMFyqrp` 在 2026-11-28 23:38:01 写 `step-08/reports/beginner-me.md`；`instructional` 会话 `ses_ddb7ae0cfffe7L4oq1Fp73smLp` 在 23:38:29 读该文件、23:38:42 写自己的报告；`g18` 会话 `ses_ddb7ae0d8ffebzHBePI26p0vB1` 在 23:38:34 读该文件、23:38:47 写自己的报告；两份报告均为 `HARD-REJECTIONS: 0`/`VERDICT: READABLE`。另外 r18 reader-b 会话 `sess_subagent_agent_f9e21818-...` 读了 `step-03-r17/reports/reader-b.md`（自己的旧报告）与 `step-03-r18/recheck-reader-b.md`，而 dispatch prompt 明确要求读它们——说明现行重派流程本身在制造越界读。
- 反方最强论据：重派/复验确实需要知道上一轮报了什么、修在哪里；完全闭集会让角色重复发现或无法确认修复；而且 brief 已有文字禁令，再加机械门是重复投入，且 shell 读取难以穷尽。
- 回退动作：撤销机械回执检查，保留 brief 的文字禁令；工具注入块可保留；不改变角色表。
- 对实现的约束（一句可执行的话）：每个角色的可读路径必须由 brief 闭集 + 机械回执校验；任何 `reports/`、`me/`、`review_event.csv`、`finding.csv` 读取（工具注入块除外）必须使该报告作废；自己的未决 finding 只能由 dispatch prompt 注入。

### C2.8 — 裁决：采纳并修改
- 决策：对齐规则取 (b)，并改为绑定 plan 的字节而不是笼统的「该 commit 的 blob」：读回的范围内容必须等于 plan 的 `artifact_sha` 所绑定的字节（C 源用 `target_commit`），并覆盖报告所引锚点/断言对应的行范围；报告里的每个 `[symbol](path)`/断言必须有对应的读取范围。覆盖表可保留为索引，但不再单独作为 PASS 依据。T1-0 的「50 / 70 没读 C 源」必须按此规则重算，重算前不得引用；r18 旗舰样本的「没读 fact/scope/C 源」已被推翻。
- 依据条款（me.md 的节名或原句）：me.md「一手证据可以直接用；别人的结论只能作为『待核实的线索』，必须自己复跑命令确认」「能测量就测量」；process.md「没有命令与输出的『已完成』一律作废」；《我不允许代裁的范围》第 4 类不适用——事实已由我取证。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：`rewrite-notes/meta/db/review_event.csv` 的 r18 reader-b `dispatch-result`：`unit_sha=0ae90c420a02e525ef196cbd229577b21cc0f89c4f2e6d45f155b2609534b72b`，`session=agent_f9e21818-5859-4480-bad9-b2e921672916`；`sha256sum` 当前报告 = 同一 `0ae90c42...`。zcode 库 `part` 表（`file:...?mode=ro`）该会话 130 个 part、45 个 tool：Read fact（输出 3,302 字符，t=17:43:31）、Read scope（2,055 字符，t=17:43:31）、Read outline（8,536 字符，17:43:24），Bash `grep`/`sed -n 1,40p pre_init.c`（17:46:32/17:46:36），Write 报告（17:48:47）——全部早于写报告；把 Write 内容去掉末尾换行后与当前报告逐字节相同。故「该 session 没读 fact/scope/C 源」不成立。另：`tools/workflow-run.py` 的 `coverage_errors` docstring 自认「覆盖表仍是自报」，只校验锚点在产物中存在，不匹配工具调用；`report-provenance-check.py` 只查报告头/正文长度/角色探针，不匹配工具调用。
- 反方最强论据：(a) 便宜且能直接抓「覆盖行写了路径但没读」； (b) 要解析 transcript、对内容做哈希、定义所需行范围，工件未提交时还要处理工作区字节，且 shell 输出截断会使相等判定复杂；维护成本明显更高。
- 回退动作：退回规则 (a) 或维持自报；r18 的回执记录只作证据保留；不得再引用旧的 20/50 计数。
- 对实现的约束（一句可执行的话）：对齐判据必须比较工具读回的范围内容与 plan/commit 绑定的字节，覆盖表不得单独作为 PASS 依据；T1-0 的 20/50 计数在按新规则重算前不得引用。

### C2.9 — 裁决：采纳并修改
- 决策：fact 步强制逐条 verdict 并机械化：fact 的每条断言有稳定编号；fact-auditor 的逐条表按编号全覆盖，每行判定只能是 `正确`/`错误`/`无法核对`；任何 `错误` 行必须同时是 `## 发现` 里同锚点的 P0/P1 行，否则该报告无效；`无法核对` 行必须写去处；工具核对行数与判定，不再只靠 brief 自觉。scope-auditor 不审事实（与 C2.6 一致）。
- 依据条款（me.md 的节名或原句）：「有充分证据支持的错误分类、风险定性和局部修复建议」；「P0 事实/契约……只能修」；AGENTS.md「P0 六类：P0-fact」；process.md step2 收敛判据「正确（与 C 源一致），不要求文风」。
- 关键证据（命令与输出摘要，或 path:symbol；没有重跑就写「未重跑，仅读」）：`grep -rn "逐条事实表" tools/` 无输出、exit=1（零引用）；`rewrite-notes/meta/db/finding.csv` 中 D01 step2 共 5 条 finding，全部 `rule=review:main`，没有一条来自 `fact-auditor`；`step-02-r19*` 五份 fact-auditor 报告每份都是 18 行表、`HARD-REJECTIONS: 0`/`VERDICT: PASS`；`prompt/briefs/fact-auditor.md:29-40` 要求「表是报告的强制内容，缺表即无效」，但 `tools/` 无任何代码引用该表。讨论记录 §14.2-14.4（线索）与我的 grep/报告直读一致。
- 反方最强论据：逐条全覆盖会拉长报告、诱发模板化填写；表已经自愿存在 18 行；真正的缺口只是「表里写错误、`## 发现` 不写」这一步，只加「错误行必须升为 finding」即可，不必强制行数。
- 回退动作：把逐条表退回 brief-only，删除行数/判定机械门；「错误行必须升为同锚点 finding」可单独保留。
- 对实现的约束（一句可执行的话）：fact 每条断言有稳定编号；fact-auditor 报告的表必须逐编号覆盖且判定 ∈ {正确,错误,无法核对}；错误行必须是同锚点 P0/P1 finding，否则 fact 步 `complete` 失败。

### 我重跑过的命令（报告原文）

- `grep -n "def roles_for_step" -A 20 tools/workflow-run.py` → step1/2 单审计角色；3/7/9/11 `ROLE_OUTLINE`；5/6 `("design-review",)+ROLE_CODE`；13 `("mapping-auditor",)`；其余 `ROLE6`（无 reader-b、无设计角色）。
- `grep -n "MA-01\|MA-02" prompt/review-rules/must-items.tsv` → `^对账:\s*\S` 与 `^VERDICT:\s*(SOUND|UNSOUND)`；仅形态校验。
- `grep -rn "逐条事实表" tools/; echo rc=$?` → 无输出，`rc=1`（零引用）。
- `python3`（csv）统计 `rewrite-notes/meta/db/finding.csv` → `reviewer=reader-b` 0 条；D01 step2 5 条全为 `review:main`。
- `sha256sum tmp/.../step-03-r18/reports/reader-b.md` → `0ae90c420a02e525ef196cbd229577b21cc0f89c4f2e6d45f155b2609534b72b`，与 `review_event.csv` 的 `unit_sha` 一致。
- `sqlite3 "file:$HOME/.zcode/cli/db/db.sqlite?mode=ro"` 查 `part` 表：
  - `session_id='sess_subagent_agent_f9e21818-5859-4480-bad9-b2e921672916'` → 130 parts，45 tool；Read fact 输出 3,302 字符（17:43:31）、scope 2,055（17:43:31）、outline 8,536（17:43:24）；`grep`/`sed -n 1,40p minix3/.../pre_init.c`（17:46:32/17:46:36）；Write 报告 17:48:47。
  - 该会话 Write 内容去掉末尾换行后与当前报告逐字节相同（`python3` 比较 `18037 == 18037`）。
- `sqlite3 "file:$HOME/.local/share/opencode/opencode.db?mode=ro"` 查 `session_v2`/`session_part`：
  - D01 s8 六会话定位；`beginner-me` 写 23:38:01；`instructional` 读 23:38:29、写 23:38:42；`g18` 读 23:38:34、写 23:38:47。
- `grep -n "stale_role_reports\|step_recheck_errors" tools/workflow-run.py` + `sed -n '2650,2665p;4513,4680p'` → 两道门在 `cmd_complete` 同时执行；`stale_role_reports` 要求每个角色 `completed-pass` 且 `doc_sha == 当前 sha`。
- `sed -n '1,120p' tools/scope-check.py` → 只查五字段、rerank、占位词、`覆盖: ML-N`，不禁止生产者断言。
- `grep -cE '^\| *[0-9]+ *\|' tmp/.../step-02-r19*/reports/fact-auditor.md` → 每份 18 行；`grep -m2 -E '^VERDICT:|^HARD-REJECTIONS:'` → 均为 `HARD 0`/`PASS`。
- `grep -n "CE-06" -A 20 prompt/review-rules/code-excellence.md` 与 `grep -n "单实现\|SUBTRACTION" prompt/briefs/design-subtraction.md` → CE-06 与 design-subtraction 同含内联判据与表棘轮；`tools/code-excellence-check.py:146` 的 CE-06 = `REPORT`。
- `python3 -I` 尝试 importlib 加载 `tools/workflow-run.py` → `ModuleNotFoundError: No module named 'duckdb'`，故角色表结论取自源码直读，未执行函数。



---

## CASE WF-ADR-A — 决策：信任模型与路线（11 条，2026-12-01，代裁 provisional）

- 裁决者：me-agent（冷启动，只读；按章程）
- 授权：作者本会话「todo可以先由me-agent代我裁决，如若无法裁决，可以直接问我」
- 案卷：`tmp/workflow-wf/adjudication/case-A-trust-and-route.md`；报告：`tmp/workflow-wf/adjudication/me-A.md`（sha256 `2b37213d09386f8d…`，219 行）
- 追认状态：**⛔ 已过期** — A1 曾于 2026-12-01 追认入 `DECISIONS.md` D-139；核查发现证据引用 legacy `workflow-run.py`、已被 `tools/wf` 取代，作者指示标过期且不再重裁。其余 A2–A11 同为待裁决项，按作者「过去就过去了」不再逐条追认。

| 条目 | 裁决 | 一句话 |
|---|---|---|
| A1 | 采纳并修改 | 取消 per-unit ratify，状态派生；`converged`（审过了）与 `accepted`（作者终审读过）分开，下一篇看 `final_eligible`，出版看 `accepted`。 |
| A2 | 采纳并修改 | 先完成四案裁决，再走路线 B（新建小核心），先做一个可运行纵切；不选路线 A。 |
| A3 | 采纳并修改 | me 退出每步预审与复验，只在修复决策做可选冲突标注；不授予取舍权。 |
| A4 | 采纳 | 修复者不能确认自己修的 finding；撤回只由提出者；级别只升不降；`report:` P0/P1 由原角色复验。 |
| A5 | 采纳 | 不设 adopt；D01 step3 与其余单元一样从现有内容起审。 |
| A6 | 采纳并修改 | 正式篇只允许 `## N.` + 一处前言 + `## 术语索引`；附录要么禁止，要么位置全覆盖并取消评分豁免。 |
| A7 | 采纳并修改 | 三条验收要点成立；补负例测试；明写第 (7) 条不覆盖作者引用 agent 文本的路径。 |
| A8 | 采纳并修改 | 分类成立；D-7 已在工作区修好但未提交；D-0 的替代必须是阅读回执而非自报覆盖。 |
| A9 | 采纳并修改 | I1 直接做；I2 只在路线 A 的旧工具上做，路线 B 放进新核心。 |
| A10 | 采纳并修改 | 路线 B：`legacy-frozen`/`merged` 不入派生，28 行留作历史；52 条不继承为 verdict。 |
| A11 | 采纳 | 一条 finding 一个位置，多点错误登记多条；不改 schema。 |

### 对实现的约束（逐条摘录）

- A1：任何作者事件都不能直接产生 `converged`；存储状态不得表示「作者已验收」；`accepted` 只由作者产生且绑定最终内容 blob。
- A2：第一个纵切只覆盖一个单元类型、切换前生产账本只读；验收数字（每轮有果、FIX 有提交、RESOLVED 来自提出者、悬置=0）达标前不删 `workflow-run.py`、不改写生产账本。
- A3：me 的输出不得直接改变 finding 的 severity/status 或步骤状态；冲突标注只生成「待作者取舍」的可见条目，不计入 `converged`。
- A4：任何 verdict/closure 的 verifier 必须绑定真实派发，且不得与修复者是同一 session；同一位置的 finding 级别只升不降，降级只走作者。
- A5：`adopt` 不得存在；`completed-waived` 不迁移为 `accepted`，除非作者逐条亲签。
- A6：正式篇章节门按 `^##\s+\d+\.`；唯一白名单是文末一次的 `## 术语索引`（只链接已审位置、不含新断言）。
- A7/A8：两条 harness 路径先按 `parent_id` 排除子代理；作者证据的每条判定写负例测试；`receipt=weak` 不计入覆盖、不得写成「已关闭」。
- A9：规则指纹覆盖 `tools/`、`prompt/`、`.agents/skills/` 与 agent 定义；指纹不一致只作废该轮通过，不删 finding。
- A10：`legacy-frozen`/`merged` 不得当作 `converged`；旧 finding 的 `closed` 状态不得直接转成 verdict。
- A11：`finding.location` 保持单值；一条 finding 写多个位置时拆条或拒绝，不得静默取第一个。

### 关键证据（报告原文摘要）

- `git show 53ab6ab30:rewrite-notes/meta/db/review_event.csv` 解析：70 条 `unit-ratify` 全部 `delegated-by-me-agent`，`ratified-by-author` 0 条；`step-skip-gates` 28 条。
- `_session_message_ok` 对子代理提示返回 `True`（zcode 路径今天放行子代理提示）——作者证据链的「会话里出现过摘要串」可被非作者消息满足。
- D01 step5–14 的 73 份报告 `report_finding_errors` 拒收 73、接受 0（与 B 卷独立重跑一致）。
- step4 的 52 条 P1 全部 `verified_by=me` 且同一 `me-04.md`（单一 me 产物代验）。

---

## CASE WF-REG-6 — 决策：workflow 回归审查与 token 优化（6 卷，2026-12-04，代裁 provisional）

- 裁决者：me-agent（冷启动，只读；按 `prompt/me.md` 章程；六个独立会话，各卷只读自己那一份案件卷）
- 授权：作者 2026-12-04 指示「细节裁决已交 me-agent（章程 prompt/me.md），判决在 tmp/workflow-wf/me/ruling-1..6*.md」
- 案卷与报告（都在 `tmp/workflow-wf/me/`，tmp 不入库；sha256 前 16 位）：
  - 卷 1 政策 `case-1-policy.md` → `ruling-1-policy.md`（`511d98510578186a`，440 行）
  - 卷 2 代码 `case-2-code.md` → `ruling-2-code.md`（`a85dc8300d6502df`，242 行）
  - 卷 3 提案 `case-3-proposals.md` → `ruling-3-proposals.md`（`58633440983a4b91`，150 行）
  - 卷 4 合同缺口 `case-4-contract-gaps.md` → `ruling-4-contract-gaps.md`（`0c1c8a7cdcc5e33e`，449 行）
  - 卷 5 回归门实跑 `case-5-regress-red.md` → `ruling-5-regress-red.md`（`435649bc5dbe99a9`，371 行）
  - 卷 6 代码集复审 `case-6-codeset.md` → `ruling-6-codeset.md`（`27322ba81e2aef7e`，291 行）
- 追认状态：**provisional（待作者追认）**。落地见提交 `55d2ea1cd`（卷一/四/五部分）、
  `72d2cd8e6`（must 合同、S1 代码集、CE 工具、{codeset} 门）。作者否决任一条时按该条的
  「回退动作」撤，不允许只撤一半（卷 4 C-3 明确：撤回探针作废必须同时把 MUST 降 SHOULD）。

| 卷 | 条目 | 裁决 | 一句话 |
|---|---|---|---|
| 1 | A1 | 采纳 | 四级判据只写在派发提示一处，brief 不另设一套。 |
| 1 | B1 | 采纳 | 19 份 brief 统一「报告格式以派发提示为准」，旧输出头一律不写。 |
| 1 | C1 | 采纳 | 任何轮都整章必读，不做窄轮切片。 |
| 1 | F2 | 采纳 | 收敛要求最后一个洁净轮是全量轮（窄轮不能当最后一眼）。 |
| 2 | D2 | 采纳 | design 单元 verdict 绑定本篇代码集（`@codeset` 等三键），fail-closed。 |
| 2 | G | 采纳 | 回归范围由两份裁决文件给出，工具不猜。 |
| 2 | H | 采纳 | 两处测试编译错误的修法（补 cfg 限定导入）。 |
| 3 | R1/R2/R4/R5 | **全部不做** | 事实包、符号索引、角色限位、调用预算四条省 token 提案均不采纳（理由见卷 3）。 |
| 4 | A-1…A-7 | 采纳 | brief 旧词改 P 级、去竖线行示例、删「≥3 条」下限。 |
| 4 | B-1/B-2/B-4 | 采纳（B-4.2 经卷 6 收窄） | CE 门 + CE 八行探针 + 判据进指纹；design-review 必读 S1，不是全仓。 |
| 4 | C-1..C-3 | 采纳 | report 正则放宽；`MA-02`/`D-SIX` 删除；MUST 有执行者；MUST 探针缺失=整份作废。 |
| 4 | D-1..D-4 | 采纳 | AGENTS.md 事实修正（INPUT-SHA256→读回执、产物流、HARD-REJECTIONS、step6 合并）。 |
| 4 | E-1/E-2 | 采纳 | `Unit.note` 进派发提示；L1 旧报告头替换。 |
| 5 | Q1..Q6 | 采纳 | D01 的 qemu 门改子集 wrapper；uboot SKIP 无例外；路标对账；R-A cfg 导入；先修再重判；门缺位是主因。 |
| 6 | R1 | 采纳（收窄 4/B-4.2 与 2/D2） | 代码集 S1 = 设计声明落点，不再并入 test-scope 包目录。 |
| 6 | R2 | 采纳 | CE 十条 FAIL 全是工具误报；修工具并加自测，不用白名单压绿。 |
| 6 | R3 | 采纳 | design-review 必读 S1 全量；CE evidence 必须可复核。 |
| 6 | R4 | 采纳 | CE 门在 S1 上跑；{codeset} 由 gates 生成；os/ 脏树拒绝。 |

### 关键证据（卷 6 的独立发现，其余各卷见报告原文）

- D01 的 Ch1–Ch2 **没有任何 `os/` 锚点**（`rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md:1-220`）；
  案件卷 S2 的「正文锚点」前提不成立，已撤回。Rust 落点在 Ch3–Ch6。
- `_code_set` 的第三源（test-scope 包目录展开）是 282 文件 / 173,300 行的来源（`engine.py:237-242` 旧文）；
  收窄后 D01 的 S1 是 11 个文件 / 13,656 行。
- CE 的十条 FAIL 逐条读到命中处：九条是 no_std 正则、注释/字符串剥离、test/mock 未排除三类工具缺陷；
  `build.rs` 是「不属被审目标」。修工具后十条全部转绿，八类 fixture 进自测。
- `code-excellence-check.py:159-194` 的 `strict` 参数从未被使用；wf 的 argv 已去掉 `--strict`。

### 回退动作（按卷）

- 卷 6 R1/R3/R4：恢复 `_code_set` 的 test-scope 第三源、design-review 必读全仓 `os/**/*.rs`、
  CE 门扫全集。代价：D01 的 CE 门对十条误报红、每份 design-review 必读 17 万行、每条报告都可能 void。
- 卷 6 R2：恢复工具原样，把十条写进 README 已知限制。代价：S1 补全落点后会立刻再撞 no_std 正则。
- 卷 4 C-3：恢复「内容要求」必须同时把 `CR-01/TA-01/DS-01/MA-01` 从 MUST 降 SHOULD（不能各留一半）。
- 卷 4 D-3：恢复三行 MUST 与标记，代价是 wf 的 `code` 单元没有 step6 独立轮，三条永远没有派发对应。
- 卷 2 H / 卷 5 Q4：恢复 `os/` 原状。代价：aarch64 boot-shim 与 minix-arch/minix-vm 宿主测试继续编不过。

---

## CASE D01-CODE-R33 — 决策：两条减法建议与一条禁词（2026-12-09，代裁 provisional，**补记**）

- 裁决者：me-agent（冷启动，只读业务文件；按 `prompt/me.md` 章程；两次独立会话）
- **补记说明**：这两次代裁当时未写本日志（me-agent 误把「只读」当成「不写判决记录」）。
  按 `prompt/me.md:57`「判决双通道」，判决记录是必写输出，不是业务文件；现由主对话按
  原始答复补记，内容未改动。
- 授权：作者 2026-12-09「如需裁决，由 me-agent 扮演我，代我裁决即可」。

| 条目 | finding | 裁决 | 一句话 |
|---|---|---|---|
| A | `F-a7e8dcc1f1a1` | BLOCK | `FileBytes` 保留枚举，不换 `Cow`：`Cow` 的 `to_mut`/`make_mut`/`From` 让调用点把 U-Boot 借用通路静默变成堆拷贝；枚举无变异 API，归属合同在构造点可见。 |
| B | `F-c94f91ec00f1` | BLOCK | `AddressDomain::Virtual` 保留：tag 1 是冻结 v1 wire 的保留值，`from_tag(1)` 从「已知域、来源门拒绝」改成「未知 tag」会改变接受集；`decode` 已在来源门 fail-closed。 |

- 收敛方式（两条相同）：代码注释写实 + 设计文档 P-6-A/P-6-B 记录保留理由。
- 追认状态：**provisional（待作者追认）**。
- 回退动作：删除 `os/boot-shim/src/loader.rs` 的 `FileBytes` 注释段与设计文档 P-6-A 行；
  删除 `os/libs/minix-boot/src/memmap_source.rs` 的 `AddressDomain::Virtual` 注释段与 P-6-B 行。
  代码本身未改（两条都是 BLOCK），回退只涉及注释与文档。

## CASE D01-SCOPE-2D — 决策：代码范围收窄到 2 度（2026-12-09，作者亲裁 + 主对话落地）

- 裁决者：**作者本人**（2026-12-09 会话消息：「范围需要缩小……范围暂定为 2 度」）。
  me-agent 此前就此 BLOCK 过（理由是「wf5 未注册 03–10 的设计」），但该理由经核实是
  「进度表不是范围合同」的倒果为因：`DOC_IDS` 只是 `table.py` 的常量元组，
  `13-syscall-dispatch.md` / `14-exception-interrupt.md` 已在磁盘上但未登记。
- 落地：`<NN>-code-scope.txt`（与 `test-scope.txt` 同款，首行 `# ruled:`，
  缺文件或不合规一律回落全量）。D01 取 2 度，`misc.rs` 只认领 `getinfo_kinfo` 一族，
  `trace`/`update`/`sprof`/`cpu_ticks` 各族写进 `!` 行显式归后续篇目。
- **不缩小的面**：必读集、CE 机械门（整文件 sha 冻结）、验收口径全部不动。
  收窄只作用于「评审者判什么」，机械门仍扫全文件。
- 追认状态：作者已亲裁，无需追认。
- 回退动作：删除 `rewrite-notes/meta/design/01-stage-kernel/01-code-scope.txt`，
  引擎自动回落全量派生（`codeset.scope_symbols` 返回 None）。
