# 01 设计演化学习笔记（临时文件）

> **定位**：个人学习笔记，非正式教学文档。读法：每条按"它原来长什么样 → 为什么是坏的（带事故）→ 裁决方向 → 为什么新的是好的 → 落码/迁移时的观察点"走一遍。
> **三层现状**（2026-11-24 更新；原记录 2026-11-10）：语义/架构层三批裁决都已落码——第一批（R13–R22）是 §1–§6 的 D-1..D-7，第二批（R23–R29）是 §7，第三批（2026-11-21 起的 D01/D02 收口，`cdd0d1c77` / `d8ce8b29c` / `b70495eac` 等）是 §8；类型层迁移 D-1/D-2/D-4 全部落码，发送侧假堆 64 KiB、U-Boot 另有 16 MiB mfs staging 槽；文档表述层 2026-11-10 按 V3.1 冻结（`FREEZE-WITH-BACKLOG.md`，known backlog = 0，不宣称零缺陷），之后 D01 六章于 2026-11-23 前后陆续重新冻结。
> **重要**：2026-11-10 之后代码有结构性变动，`cdd0d1c77`（DESIGN-02b）把发送侧从"静态 `BootStorageCell` + `'static` 报告"改成"栈上 `BootStorage` + 借用 `&BootReport`"，`d8ce8b29c` 把跨镜像 wire 从 v9 推到 v10。本笔记凡是**代码已被删除**的段落都标注 `【历史】`——教益仍然成立，但不再是当前代码的事实描述；读的时候务必分清。
> 依据：`DECISIONS-PENDING-R18.md`、`DECISIONS-PENDING-BOOT-SCOPE.md`、`runs/01-stage-kernel/01-boot-shim-bootstrap/` 下的 `loop.md`（R13–R29）、`EDITION-RETRO.md`、`FREEZE-WITH-BACKLOG.md`、`metrics.md`、各 `meta/` 报告，第三批见 `git log --since=2026-11-10 -- os/`。面板原始输出在 `tmp/review-eval/01-stage-kernel/01-boot-shim-bootstrap/panel/`（2026-11-21 后部分归档迁至 `rewrite-notes/meta/coordination/review-eval/archive/V3.10/01-stage-kernel-runs/01-boot-shim-bootstrap/`）。行号以 **2026-11-24 工作树**为准。

---

## 1. 主线：`'static` 假所有权 → `BootStorage` + `BootReport<'a>`（D-1）

### 1.1 迁移前的账（R18 时点）【历史】

引导期没有堆、没有所有者，但 `KernelInfo` 的七个切片字段需要返回数据给内核。为了让编译器闭嘴，代码用了三类手段：

- **约 40 处 `static mut` 全局数组**（boot-shim 22 处 + kernel-image + minix-boot）——"反正只写一次，先放全局再说"；
- **5 处一次性原子守卫**（`STARTUP_TAKEN`×3、`PARAM_TAKEN`、`DTB_COLLECT_TAKEN`）——用运行期断言补"只写一次"的约束；
- **生产代码 7 处 `Box::leak`**——把堆分配"泄漏"成 `'static`（模块表、param、平台源、DTB 拷贝）。

U-Boot 腿更极端：`SHIM_HEAP_LEN = 16 * 1024 * 1024`——背一个 16 MiB 的 `.bss` 假堆，只为了让 `Box::leak` 有地方落地。**注意**：2026-11-21 又加了一个独立的 16 MiB **mfs staging 槽**（`MODULE_FILE_STAGE_MFS` / `MFS_SLOT_SIZE`，`uboot_main.rs:191-218`），那不是假堆；假堆本体今天仍为 64 KiB（§4.4）。

### 1.2 事故：一次性守卫撞上三次调用【历史，代码已删】

`DtbMemoryMap::collect` 用 `DTB_COLLECT_TAKEN.swap(true)` 断言"一次引导最多收集一次"。而 aarch64 UEFI 在**同一次引导里会走到三次 collect**：建 `KernelInfo`、配对循环后的复核、交接后的复核——第二次直接 halt。R14 判 P0。

修复方向不是"把守卫改宽"，而是 `collect_owned`：把"进程级一次性表"改成"调用方拿走所有权"。这是这条主线的第一次类型修正：**约束表达错了，补丁（守卫）只会换一种方式坏**。

当前代码状况（2026-11-24）：`DTB_COLLECT_TAKEN` 与 `'static` 版 `DtbMemoryMap::collect` 已被 `07b212c71` 删除，只剩 `collect_owned` 一个入口；文件从 `os/boot-shim/src/memmap_source.rs` 移到 `os/libs/minix-boot/src/memmap_source.rs:868`。生产调用点：`uefi_helpers.rs:859`（`report_memmap_source`）与 `:933`（config-table DTB 交叉核对）、`opensbi_helpers.rs:297`。三处残留的 `DTB_COLLECT_TAKEN` 字样只是注释（`resv_claims.rs:320/644`、`memmap_source.rs:1699`），不再是代码。

### 1.3 概念澄清（两轮第三方评审修正出来的，比原始表述值钱）

容易学错的三件事，先纠正：

1. **`'static` 引用不都是假的**。内核映像 `.bss` 真实拥有、生命周期覆盖整个运行期的数组，合法地提供 `'static` 视图——内核侧深拷进 `.bss` stores 之后就是这种（这也是为什么裁决明确"内核侧存储不动"）。
2. **`Box::leak` 不是天生非法**。它可以把堆分配永久转成静态引用，只是放弃了回收能力——对"活到停机"的数据这甚至是对的（历史上内核侧 VM 交接的 free/reserved 列表用过，今天那些调用点在 `#[cfg(test)]` 里，见 §1.7）。
3. **`static mut` 不是"一声明就 UB"**。危险在于**可变访问与引用别名的约束没有被类型表达**——单线程 boot 也保证不了"没有第二个可引用、没有第二次写"。

准确的问题公式：**数据的实际存储所有者、独占写入权、初始化完成点、最后使用点，没有统一的类型表达；当前靠静态可变存储 + 泄漏 + 调用顺序 + 注释组合维持。**一次性守卫撞三次调用，就是"调用顺序维持约束"失败的实例。

### 1.4 裁决：所有者与视图分开

```rust
pub struct BootStorage { /* 调用方真正持有的定长数组，可位于 .bss 或工作区 */ }
pub struct BootReport<'a> { pub memmap: &'a [MemoryRegion], /* … */ }
```

- `BootStorage` 管三件事：存储所有权、初始化、独占写入；
- `BootReport<'a>` 只是已完成初始化的数据的只读视图，**不拥有底层数组**；
- 报告不得在缺乏所有者支撑时被提升成 `'static`——这条专门防"迁移后又把短生命周期引用塞回 `'static`"的回潮；
- **内核侧 `.bss` 深拷存储不动**：它已经是真所有权，迁移面只有 shim/bootface 生产者与交接类型。

为什么这是好的：把"谁拥有、谁可写、何时定稿、何时最后使用"从注释搬进类型。下一轮修代码的人想写第二次，编译器拒绝，而不是等到 aarch64 真机上 halt。

### 1.5 落码后的形态（第一段：半提交 + 一次性 cell）【历史，两件都已删除】

R25 收口批到 R29 落码时，草图之外多出来的三个词是**半提交、one-shot、时序**。这三个词在 2026-11-20/21 的收口里又被进一步简化——今天只有"时序"这条教益以别的形式活着。按时间顺序读：

1. **半提交断言（已删）**。原 `BootStorage` 内部是七组定长槽加六个 `*_committed` 标志。分类器一次分类要同时填 memmap 与 reserved 两张表，如果允许"填完一张提交一张"，报告就可能暴露两张来自不同分类轮次的表。当时的落码是 `map_tables_mut()` 在一次 `&mut self` 借用里拆出两个不相交的可变切片，再用 `commit_map_tables` 一步提交两个长度；持脏引用期间未提交就被建立报告，断言当场拦下（R29 D2-20）。`3464a9aee`（2026-11-20）把这套两步 API 换成一次性的 `fill_*` 闭包：**写入与提交合成一步，半提交状态不再可表达**。今天 `boot_storage.rs:147` 是 `fill_map_tables<F>(&mut self, write: F)`，五个 `*_committed` 标志（map/modules/platform/param/sources）由各 `fill_*` 自行置位，重复 fill 直接 panic（`boot_storage.rs:151/173/188/206/221`）。**学**：断言拦住坏状态当然好，但如果 API 根本不让你构造那个坏状态，连断言都不用写。
2. **one-shot 领取（已删）**。四个生产腿各自持一个 `static BootStorageCell`（`boot-shim/src/lib.rs:143`），`take()` 第二次直接 panic："the boot storage has one owner"（`lib.rs:167`）。原来的 5 处一次性原子守卫（§1.1）全部消失——守卫被收进一个有名字、有安全论证的类型。`cdd0d1c77`（DESIGN-02b）删掉了整个类型：今天 `BootStorageCell` 全仓零命中，发送侧改为**栈上 `BootStorage`**，用借用 `&BootReport` 把视图传给下游（§1.8）。"一个所有者"的约束没丢，只是从运行期 cell 改成了栈生命周期——**约束还在，载体换了**。
3. **提交即只读（保留）**。`BootReport<'a>`（`boot_storage.rs:292`，仍带 `<'a>`）只从已提交前缀建切片。

### 1.6 第二幕：提升时序的 UB【历史，触发代码已删】

这是本主线最重要的一次事后事故，值得单独一节。

R25 收口批的 DESIGN-09 把两个 bootface 原先**四个**落地区（模块表、平台源、param、startup 记录各一份）合并成一个 `static mut BootStorage`（16 KiB 上界编译期断言）。合并本身是对的——但合并后的代码先把模块/平台/参数前缀提升成 `&'static` 切片，随后又对同一个 storage 调 setter（`&mut self`）写剩下的字段。

按 Stacked Borrows 别名模型，`&'static` 切片与后续的 `&mut` 写入叠加在同一个存储上就是未定义行为——哪怕单线程、哪怕"实际上先写完了"。R26 的 certify 只回读了改动的 hunk，没有重推演合并后的所有权模型，所以放行了；R27 的完整 survey 抓到，判 P0。

当时的修复形态：先取裸指针、结束唯一的 `&mut`、再建只读切片。今天这段代码已被 `d2ad56aef`（D2-04）连同发送侧 `'static` 提升一起删除——**当前 bootface 没有任何发送侧 `'static` 切片**，`d2ad56aef` 的提交信息明确写着 "no `from_raw_parts` laundering remains here"；随后 `cdd0d1c77` 把发送侧整体改成借用视图（§1.8）。16 KiB 上界断言仍以 `kernel-image/src/bootface_common.rs:18` 的形式存在。

教训三层，与代码是否还在无关：

- §1.4 的"报告不得在缺乏所有者支撑时提升成 `'static`"只防了**没有所有者**的提升；这里所有者存在，坏的**建立时序**照样 UB。所有权合同的完整版是：谁拥有 + 谁可写 + **提升发生在最后一次可变写入之后**。今天不再需要那条修复，是因为整个模式被拿掉了——"消除模式"优于"修对模式"。
- 合并两个落地区不是"行级改动"而是"所有权模型变更"——certify 只读 diff 抓不到别名问题，必须重推演写后读顺序。这就是 V3.1 在 certify 里加"所有权/接口顺序复核"硬步骤的由来（`review-loop.md` L4 第 9 步，判例就是本条）。
- R26 曾判 `CONVERGED`，被 R27 推翻——"上一轮修的东西引入了新 P0"。这是"自引入"类缺陷最贵的一次。

### 1.7 迁移后的账（对照 1.1 数，2026-11-24 实测）

- 发送侧落点：**0 个 `BootStorageCell`**（原四个全删）；每个 v1 sender 在栈上持一个 `BootStorage`，经 `&BootReport<'_>` 把视图交给 `arch_boot`（§1.8）。内核入口构造唯一的 `KernelInfo<'static>`。
- `static mut` 声明：boot 链生产代码从约 40 处降到 **5 处实际声明**——`BOOT_FILE_TABLE_PTR`（`opensbi_helpers.rs:443`）、`DTB_PTR`（`:498`）、`SHIM_HEAP`（`uboot_main.rs:87`）、`SHIM_TABLE`（`:287`）、`IMAGE_HEAP`（`kernel-image/src/main.rs:554`）。用旧 `grep -rn "static mut" …` 数会得到 14 行，其中 9 行是注释。4 张 DTB 表、5 张 `resv_claims` 表、`PAIR_STORAGE`、`BUMP_PTR` 都已进 `BootCell<T>` / `PairStorageCell` wrapper 或删除（`2624f0d50`）。重数方法：`grep -rn "static mut" os/{boot-shim,kernel-image,libs/minix-boot}/src --include=*.rs`。
- 一次性守卫：5 处 `*_TAKEN` 原子守卫在生产代码中归零（残留只是注释，见 §1.2）。
- `Box::leak`：boot 链生产代码为零。所有残留都在测试里——`opensbi_helpers.rs:659/663/703/745`（`#[cfg(test)] mod tests` 起于 633）、`loader.rs` 的 `LEAKED_BUFFERS`（1173+）、`vm_handoff.rs:1136/1138`（`#[cfg(test)]` 测试 `test_classification_free_list_is_exact_complement` 内）。旧笔记说的"内核侧两处合法保留"今天已不是生产代码。
- 假堆：`SHIM_HEAP_LEN = 64 * 1024`（`uboot_main.rs:85`），16 MiB → 64 KiB（R29 D2-23，见 §4.4）；另有独立的 16 MiB mfs staging 槽（`uboot_main.rs:191-218`），两者别混。
- 迁移后加的负控：`WIRE_MODULE_CAP >= NR_BOOT_MODULES`（`kernel-image/src/bootface_common.rs:23`，R27 D2-14）、`PARAM_BUF_CAP == WIRE_PARAM_CAP`（`boot_storage.rs:38`）、`globals.rs` 模块容量锁步断言（`:389`）。

### 1.8 第三幕：发送侧视图统一到 `BootReport`（DESIGN-02b，`cdd0d1c77`）

2026-11-23 的 `cdd0d1c77` 是 §1 终态的决定性一笔，单独记：

- `lib.rs` 删掉 `build_kernel_info`、`BootStorageCell::report_static`、`STORAGE` 共 108 行；
- v1 sender 不再持有静态存储，改为**栈上 `BootStorage`**；新增 `KernelInfoView` trait（`kernel_info.rs:188/200/212`）统一"谁能提供视图"；
- 内核入口变成 `arch_boot(&BootReport<'_>, RamAuthority, …)`；接收侧用新增的 `store_boot_report`（`kernel/src/lib.rs:1579`）深拷进 `.bss`，由 `store_kernel_info`（`:1573`）构造唯一的 `KernelInfo<'static>`；
- 直核腿另经 `7ff12bca4`（kmain 接受 direct-core 物理别名）放宽了 `ptr::eq` 判断：`arg == stored`，或相差 `kern_virt_base - kern_phys_base` 的同一份 `.bss` 拷贝也接受。
- wire、ABI、启动顺序都不变——所以 §1.1–§1.4 的概念叙述仍有效；变的是"谁持有 storage、视图怎么传"。**学**：所有权主线走完一圈，终态不是"更大的 cell"，而是"栈存储 + 借用视图 + 接收侧一次深拷"——能把静态所有权去掉就去掉。

---

## 2. arena 的双份内存图 → 唯一语义来源（D-2，已落码）

### 2.1 双写为什么存在（wire v8 时代，机制已删除）【历史】

九页 arena 里，同一份内存图存了两遍：

- **wire 分区**：固定宽度 16 B/条，跨镜像协议用，7616 B（两表 2048+4096 + 模块 384 + 平台 64 + 参数 1024）；
- **语义工作分区**：`MemoryRegion` 原生结构，16 B/条 × 384 = 6144 B。

双写的机制：分类循环里 `push_memmap` 一次写两个地方，发送侧 `KernelInfo` 的 memmap 切片**直接指向 arena 语义分区**（`arena_pa + SEMANTIC_MEMMAP_OFFSET`）。

存在的原因还是 §1 那个病：发送侧 `KernelInfo` 要 `'static` 切片，arena 里那块语义内存顺手就当了 backing——**arena 被征用成了 shim 的所有权伪造现场**。（当年 `write_semantic_region`、`SEMANTIC_MEMMAP_OFFSET` 这些符号在 wire v9 落码后已全仓删除；今天 wire 已是 v10，仍零命中——这段只作历史读。）

### 2.2 一个容量事实的修正过程（值得学的审阅姿势）

文档最初写"语义每条约 24 字节"。第三方按 384 × 24 = 9216 推出矛盾；实测 `MemoryRegion`（`kernel_info.rs:661-664`：`base: PhysBytes` + `len: usize`）是 **16 字节**，6144 = 384 × 16。教训：容量叙述必须以 `size_of` 与编译期断言为准，不能用"约"。当前代码里 `size_of::<WireMemoryRegion>() == 16` 在 `handoff_v1.rs:398` 和测试 `:446` 都有断言；`MemoryRegion` 自身没有专门的 `size_of` 断言（它是进程内值，不是跨镜像 ABI——见 §1.4 的 `repr(C)` 删除）。

另一个口径修正：wire 的 7616 **含**模块/平台/参数；两表本身的 wire 表示也是 6144。所以双份存储的重复量是 **6144 B**，不是"7616 对 6144"。

### 2.3 为什么坏

- 同一份数据有两个可独立写入的副本——改一处不改另一处，发送侧看到的就是接收方解码不出的图，且**可能直到接收端才暴露**；
- arena 白占 6144 B；
- 发送侧 KernelInfo 的所有权是假的（§1 的病灶在数据面的投影）。

### 2.4 裁决与落码：A2（唯一语义来源），不是 A1（发送侧解码自己的 wire）

第一直觉是"发送侧复用解码器"——被评审否了：编码成 wire 再立刻解码回来，是为消除重复而制造往返。正确形态：

```
唯一语义存储（栈上 BootStorage，shim 侧）
   ├─→ BootReport<'a>（发送侧自己的视图，跳转前用完）
   └─→ encode_wire() → arena 只留 wire → 接收侧 decode 到内核 .bss
```

**代码事实支撑**：发送侧 `KernelInfo` 视图的消费者只有两个——序列化、跳转前的 validate/layout，都在跳转前结束。所以语义存储放 shim 自己的存储就够，**不需要 arena 提供生命周期**。

落码状态：A2 已实施。语义分区删除，`push_memmap` 只写 wire（`handoff_v1_write.rs:329`，doc 注释 `:326-328` 明确语义副本在 `BootStorage`）；语义存储由 §1.5 的 `BootStorage` 承担。

### 2.5 ABI 纪律（顺带学，已兑现；版本号已再进一步）

删语义分区 = 跨镜像布局变化 → **wire v8→v9**；这是当时的收据。同一纪律后来又用了一次：R23 后清账删除恒空的 `kern_ident` 字段时，VM 交接协议 `VM_BOOT_HANDOFF_VERSION` 8→9（§6.5）。

2026-11-21 的 `d8ce8b29c` 又走了一轮同样的事：wire **v9→v10**——`BOOT_HANDOFF_V1_VERSION: u32 = 10`（`handoff_v1.rs:278`），信封 160→128 B、1440 B 的 startup 分区退役、arena 余量 3584 B；`WIRE_END == 7872`、`WIRE_SOURCES_END == 29184` 保持不变，所以 §2.1–§2.4 的分区算术仍成立。编译期断言块从 `422-467` 移到 **`396-438`**；版本负控测试移到 `handoff_v1_read.rs:614-656`（过去版本 `:627`、未来版本 `:633` 都被拒，不过 `:623` 的注释还写着"previous version (v8)"，是陈旧注释）。教训不变：**改偏移不改版本号，等于让接收方猜**；v10 的负控现在把 v9 当"过去版本"拒。

---

## 3. 两个 bump 分配器 → `BumpRegion` 纯核心（D-3，已落码）

### 3.1 物理分区为什么有理（不是历史包袱）

U-Boot 腿 32 MiB 池（`0x82000000..0x84000000`，`opensbi_helpers.rs:65/70-71`，编译期断言 `:559-570`）的切法：root 页 1 页 → **4 MiB 内核页表 bump 子区间**（`0x82001000..0x82401000`，由 `BOOT_PT_BUMP_PAGES = 1024` 推导，`boot-shim/src/lib.rs:168`）→ 模块与 arena（QEMU 实测游标到 0x8274d000，这只是测量值，不在代码里断言）。分区的原因：**内核页表页必须在 DM 可达界内、且不能被模块/arena 复用**——这是语义约束，不是实现巧合。

### 3.2 合并游标实验：一次值得读的失败【历史，已回滚】

"把两个游标合并成一个"的尝试在 QEMU U-Boot 门链 **3/6 个标记处 panic**：内核侧 `bump_end = 0x82401000`，shim 游标已到 0x8274d000，`resume` 一致性检查直接拒绝。已回滚。

教训：**统一算法 ≠ 统一状态/区间**。合并失败不是因为代码难写，是因为物理分区本来就承担不同责任。

### 3.3 裁决与落码：`BumpRegion { start, end, next }` 纯核心，两个实例

- 无全局状态、无分配的纯分配器 `minix_boot::BumpRegion`（`libs/minix-boot/src/bump.rs:31`，API 自 R18 起未变：`new/resumed/start/next/end/used_bytes/is_consistent/alloc_pages`）；内核 `BootAlloc`（`kernel/src/boot_alloc.rs:35`，三字段 `AtomicU64` 承载——模块头注释写明这是避开 Rust 2024 `static mut` 的别名 UB，不是为并发：单线程 boot 假设不变；`3f38a33e9` 又把它从普通原子改成 Acquire/Release）与 shim 各持一个实例、各管各的不相交区间；
- `BumpRegion::resumed(...).is_consistent()` 断言进了 `BootAlloc::init`（`boot_alloc.rs:60-68`，断言在 `:62`；`resume` 在 `:84-92`、`region` 在 `:100+` 也各有同款）——§3.2 里那个"resume 一致性检查拒绝合并游标"的运行期检查，现在成了初始化时点的合同：谁拿着不相容的游标来 init，启动当场停，不再等 QEMU 门链 3/6 处才炸；
- `d8ce8b29c` 把 aarch64 bump 也迁到 `BumpRegion` + `AtomicU64`，但没加新方法——再次印证"算法共享、状态各自"。
- 断言两层，且**编译期只断言常量**（区域不相交、root 范围、bump 终点、DM 上界、arena 最大位置）——运行时输入的合法性**不假装编译期已证**，由运行期断言接（每次分配属本实例、shim 游标不进 kernel 区、kernel 游标不越界）。

---

## 4. `FileLoader` 的整份拷贝 → `FileBytes<'a>`（D-4，已落码）

### 4.1 两次拷贝从哪来

`FileLoader::read(&self) -> Option<Vec<u8>>`。UEFI 从 ESP 读文件必须进堆，合理；U-Boot 腿的文件字节**本来就在 RAM**（`fatload` 放好、取件表记录地址），却被接口强迫：RAM 原位 → `Vec`（假堆）→ 最终 LMA。内核 ELF 加 12 个模块，每次装载两趟拷贝。

### 4.2 为什么 `Cow<'static, [u8]>` 是错的抽象

借用切片的生命周期应该由**数据所在的 RAM 区间**决定，不是 `'static`——`Cow<'static>` 会把"借用"重新伪装成"永久"。正确表达是显式枚举：

```rust
enum FileBytes<'a> { Borrowed(&'a [u8]), Owned(Vec<u8>) }
```

UEFI 返回 Owned，U-Boot 返回 Borrowed；装载器统一消费 `&[u8]`。偏枚举不偏 `Cow` 的理由：以后可以加来源诊断（文件物理范围、来源对象身份）。

落码：`FileBytes<'a>` 在 `boot-shim/src/loader.rs:97-102`（`Borrowed` 在 `:99`、`Owned` 在 `:101`；doc 注释 `:88-96` 保留"written before the shim runs and is not modified afterwards"的借用前提）。**2026-11-21 之后 `loader.rs`  insertions 让旧锚点 `:411` 移到 `:587/645`**，但枚举本身没动。

### 4.3 三条安全合同（借用不是免费的）

1. 借用前证明 RAM 区间可读、映射有效、借用期内内容与范围不变；
2. 借用存活期间该区域不得被覆盖或再分配；
3. 源文件范围 × 所有最终 LMA 目标范围的相交检查**保留**——零拷贝不是取消检查的理由。

### 4.4 假堆残量核算（学"怎么估"，已兑现）

16 MiB 假堆不会自动消失。清点方法：把生产分配点逐个列表（模块 `Vec`→BootStorage、param/平台源/DTB 拷贝→BootStorage、UEFI 文件读 Vec=协议刚需保留、`format!` 路径→定长数组），按剩余峰值重估容量。**"可能大幅缩小"是合法结论，"16 MiB 全删"在清点前不是。**

兑现结果（R29 D2-23）：`SHIM_HEAP_LEN` 16 MiB → **64 KiB**（`uboot_main.rs:85`），链接脚本同步（`riscv64-uboot.ld:65` 仍写"SHIM_HEAP 64 KiB lands here"；但文件头 `:27-28` 还残留"16 MiB SHIM_HEAP"的陈旧注释——`.ld` 本身不含数值，尺寸由 Rust `static` 决定，读的时候以 `:65` 为准）。缩小 256 倍，而不是清点前敢说的任何数字。

**别混**：`a6f1e4530` 新增的 16 MiB 是 mfs staging 槽（`MODULE_FILE_STAGE_MFS = 0x8800_0000`、`MFS_SLOT_SIZE = 16 MiB`，`uboot_main.rs:191-218`），用途是模块文件暂存，不是 `Box::leak` 的落地点。

---

## 5. arena 与扣除表 → 生命周期回收（D-5）

### 5.1 直觉的陷阱

看到"arena 不在第二跳扣除记录里"，第一直觉是"漏记账，补上"。**这个直觉是错的**——这正是本条最值得学的地方。

扣除表的真语义：**VM 获得自由页时仍然存活的对象**。不是"历史上曾被某阶段占用过的全部对象"。arena 解码完成后七载荷已在内核 `.bss`、无任何消费者再读它——它已经结束生命周期，重新成为自由页是**正确的回收**，不是漏扣。此时强行永久扣除 = 九页无谓泄漏。

### 5.2 证明的形态：三段序

```
LastRead(arena) ≺ Publish(VMFreePages) ≺ FirstVMAllocation(arena 页)
```

静态链已核实：`arch_boot_resume_v1` 的 `decode_*` 全部拷入 `.bss` stores、解码后不保留 `arena_pa`、`KernelInfo` 无指向 arena 的间接引用；`build_vm_handoff`（`vm_handoff.rs:575`）在 `kmain` 内执行，晚于解码，自由页发布在 `:583-592`。

**"测试仍缺"这条旧账已平**（注意：测试其实在笔记记录日 2026-11-10 前一天就已落地，是当时漏记）。`decoded_map_survives_arena_poison_and_reissues_the_arena_frames`（`vm_handoff.rs:1088`）先毒化 arena（`fill(0xA5)`），再分类并断言 arena 页被作为自由页重新发出（`:1165-1189`）；静态合同在 `kernel/src/lib.rs:652-664`。另一个测试 `decoded_payloads_survive_arena_poison`（`handoff_v1_read.rs:1005`）只证明"解码后的数组独立于 arena"——两个层次别混，前者才是三段序的运行时证据。

### 5.3 顺带学：B 方案的隐含缺陷

"把 arena 挪进 4 MiB 页表子区间、整段扣除"看似省事，但子区间交给内核 bump allocator——**落在被扣除的区间里 ≠ 内部分配器不会把它再发出去**。每个分配器只对自己的发页负责。

### 5.4 另一个分工原则

扣除决策由**内核**产生：shim 只交付对象物理范围与身份（`startup_objects`，今天叫 `source_records`——`ea53ef286` 把 `memmap_sources` 全仓改名，见 §8），内核掌握最后使用点与 VM 交接时机，由它判断谁仍需扣除。`source_records`（"这段属于谁"）与 `deducted`（"VM 拿自由页时谁还活着"）回答不同问题，不要求一一对应。

---

## 6. 已落码的第一批裁决（R13/R14 批，可直接对照代码学）

### 6.1 布尔事实别占两个字段（F03，wire v8）

`bootstrap_start/len`：所有生产者传 `(0,0)`，唯一读者是 `validate` 的 `==0` 断言——一个布尔事实占两个整数、两个 builder 参数、16 字节 wire。`free_upper_idx` 同病：全生产者写 `None`，唯一消费者 `unwrap_or(0)`。裁决：字段删除、wire v8、报告位固定填 0。**学**：先问"这个字段携带了什么信息"，答"没有"，就删——误设回收区间的接口面随字段一起消失。

### 6.2 startup 记录 ≠ 扣除记录（F07）

`source_records` 规范集合（内核+模块+root+bump+arena，四腿统一）与 `deducted` 回答不同问题（见 §5.4）。**学**：两条记录类各自的消费者是谁、什么时点——容量 20 的余量、strict 门的"盖住内核镜像"断言，都从这个问题推导。

### 6.3 C 形状账本 → `FreeRangeSet`/`PhysRange`（F08）

定长数组 + 零长空洞 + 高水位 + 首空槽插入，唯一生产消费者是 `classify` 的一次扣除。换成有序不相交页对齐集合（insert 追加+排序+合并；cut 外向取整、零长 no-op、容量 fail-closed），行为由"与参考区间减法逐页等价"的对拍锁住。R23 前置清债又补了一刀：区间表示统一为 `PhysRange`（`libs/minix-types/src/types/address.rs:198`，构造拒绝反向区间 `:205-211`），调用点不再传裸 `(start, size)` 对——"区间"有了单一类型。**学**：删模块不是删行为——先把旧实现的可观察契约列成测试，再换容器。

### 6.4 LMA 预订 + fail-closed（A+D，D-7 的背景）

UEFI 腿解析 ELF 后用 `AllocateType::Address` 把 LMA 跨度预订为 `LOADER_DATA`（`uefi_helpers.rs:52-92`，`reserve_kernel_span` 在 `:69`，预订在 `:79-80`，失败 panic 在 `:83-87`），失败即停机。为什么不做全局分配器守卫：读 ELF 的 `Vec` 先于跨度存在（循环依赖），且固件 pool 在返回**前**就写 `POOL_HEAD` 元数据——外层守卫拿到指针时已晚。**学**：防线放在"固件决策点"而不是"事后检查"；预订失败拒绝启动是正确行为（比静默覆盖安全）。

### 6.5 恒空记录别过协议（R23 后清账，F03 的同病再现）

`VmBootHandoff.kern_ident`/`kern_ident_count`/`VM_BOOT_HANDOFF_MAX_IDENT`：所有生产者不填、所有消费者不读——一套恒空字段跟着 VM 交接协议走。裁决：三件全删，`VM_BOOT_HANDOFF_VERSION` 8→9（当前仍是 9，`libs/minix-types/src/types/boot.rs:62`）。和 §6.1 是同一课的第二实例：**恒空字段占的不只是内存，还有 wire 容量、builder 参数与读者的注意力**；删了它，协议版本号是代价，也是收据。注意区分：跨镜像 arena wire 已到 v10（§2.5），VM 交接协议是 v9，两套版本号各走各的。

---

## 7. 第二批裁决（R23–R29，全部已落码）

这一批来自 review-loop 的 R23–R29 六轮。挑与 §1–§6 的原则直接呼应、值得单独学的八条。

### 7.1 铺 4 GiB 恒等映射 → 最小恒等窗口（BOOT-SCOPE 2a，用户裁决）

原设计在 boot 期间把低 4 GiB 全铺恒等映射，图省事、覆盖所有"内核可能从哪来"的入口。用户裁决改为**最小窗口**：boot 期间只建临时页表（256/512 MB 量级），按实际需要的跨度逐窗建映射——shim 镜像、栈、`dumpdtb` blob、内核 LMA、root、bump、arena、模块、平台表、设备窗口（`BootWindows`：固定容量 **180**（`kernel/src/lib.rs:1124`；`BOOT_WINDOW_FLOOR` 在 `:1133-1140`，const assert 在 `:1149`）、2 MiB 片（`:1194`）、`DEVICE` 标志位（`:1256/1372/1440/1457`））+ 低 2 MiB；`BOOT_IDENTITY_MAP_END`（`arch/src/lib.rs:222`，作 VA 上限用）越界断言 fail-closed。`[ARCH: boot 最小恒等窗口；跨镜像腿不再铺低 4 GiB]` 已按三档术语写入文档（§1.2/§4.6）与 `arch/src/lib.rs:221`、`kernel/src/lib.rs:1052` 的注释（实际源码写的是 "4 GiB"，旧笔记的 "4GB" 是笔误）。

落码时摔的第一跤有教学价值：首轮 x86 门失败于 `CR2=0x5000`——SMP AP trampoline 住低 2 MiB，窗口表里没有它。**"最小"的边界不是拍出来的，是缺页地址告诉你的**；补低 2 MiB 窗口后过门，这条事实进了 `DECISIONS-PENDING-BOOT-SCOPE.md` §8。

**学**：窗口表把"启动期哪些物理页必须可达"从"铺一大片"变成"逐项列举"——每一项有名有姓，缺一个 QEMU 当场告诉你名字。代价是每加一类启动产物要记得进表（`push_common_boot_windows` 是唯一权威入口，`kernel/src/lib.rs:1272`，在 `:489/990` 被调用，R24 把它做成公共 helper）。

### 7.2 两个 bootface 的重复 → `bootface_common` + `PlacementPool`

riscv64 与 aarch64 两个 bootface 各自维护一份几乎相同的模块放置与 DTB 界定逻辑（653 + 536 行）。裁决：公共部分下沉 `bootface_common`（`place_modules`/`dtb_bounded` 纯函数 + `PlacementPool` 承载两个面**真正不同**的东西）。R23 落码时两个面降到 492 + 430 行（旧笔记读数 487 + 433）；**2026-11-21 的 `b70495eac`（F08）又抽走约 573 行共享流程**，今天两个薄壳是 **198 + 178 行**，`bootface_common.rs` 自身 558 行。文件从 `os/boot-shim/src/` 迁到 **`os/kernel-image/src/bootface_common.rs`**：`dtb_bounded` 在 `:154`、`PlacementPool` 在 `:176`、`place_modules` 在 `:199`。

`PlacementPool` 也从 2 个字段扩到 **5 个**（`names, bump_start, bump_end, kern_start, kern_end`）——`15c167cd8` 给模块放置加了内核跨度断言，新增的两字段是这份约束的载体。所以旧笔记"差异只有 bump + console 两个词"的说法今天只对了一半：bump + console 仍是"差异"，但放置过程本身还要携带内核跨度边界。

**学**：合并重复时先问"两个面的差异到底是什么"——答案收敛成参数结构，剩下的就是同一份逻辑；后续新增的约束要放进这个结构，而不是重新分叉。

### 7.3 零信息抽象删两刀：单实现 trait 与三层空通道

两刀同一个标准：**这个结构携带了它消费者用不到的信息吗？**

- `minix-boot::BootShim` trait 只有一个实现——`dyn`/`impl` 的间接层是"假装多态"。删除，U-Boot 腿改普通函数 `opensbi_helpers::prepare_boot(storage, bump_pages)`，`uboot_main` 直接调。真要出现第二个 shim 实现时，trait 那时候再长出来，而不是现在替未来占着间接层。
- `KernelLayout::ident_regions()` 三层全空：方法恒返 `&[]` → 调用方原样传 → `map_kernel` 只断言为空。三层都在传递"没有这个输入"这个事实，而类型系统本来就能表达"没有这个输入"——删除方法、参数与断言，`map_kernel` 同时收 `&KernelLayout`（R25）。

### 7.4 数据来源进类型：`KernelInfo` 的 `authority` 字段

`validate_requiring_sources(...)` 原来靠调用方按腿传对参数；参数传错（该传 DTB 路径的腿传了 UEFI 内存图）编译器不管。裁决：`KernelInfo` 增字段 `authority`（`kernel_info.rs:151`，当前是**第 10 个也是最后一个字段**，旧笔记说的"第 14 字段"是当时的编号），`validate_requiring_sources()` 改**无参**读字段（`:297`）；wire 解码复制 `ram_authority`，两个直核面传 `DtbBootInput`、UEFI 腿传 `UefiMemoryMap`。

2026-11-21 的 `c8ac544bd` 把字段类型从 `InputObjectId` 换成 **`RamAuthority` 值类型**（`memmap_source.rs:570` 的 `RamAuthority(InputObjectId)` newtype）；`validate_view` 改收 `Option<RamAuthority>`。`cdd0d1c77` 之后 `BootReport` 侧也有一份一参的 `validate_requiring_sources(authority)`（`:645`），与 `KernelInfo` 的无参版并存——按接收对象区分，别混。

**学**：验证函数"需要什么上下文"是接口合同的一部分——把它从参数表搬进被验证对象的字段，"拿什么证明自己"就成了数据的一部分；再进一步用 newtype 把"这是 RAM 权威对象"与其他 `InputObjectId` 区分开。

### 7.5 顺序进类型：`CheckedWindows`

窗口表的使用顺序合同（先 `check` 逐窗可寻址、后 `build` 建页表）原来靠调用纪律维持；`check` 的结果可以丢弃、`build` 可以跳过 `check` 直接调。落码：`CheckedWindows<'a>`（`kernel/src/lib.rs:1307`，旧锚点 `:1194` 已移动）——`check` 在 `:1312` 返回这个类型，`build` 在 `:1328` 只收它。"检查过了"成为编译期可见的中间类型，跳过检查的 `build` 调用不再能通过编译。和 §1.5 的半提交断言同族：**把"某步骤必须在某步骤之后"从注释搬进类型**；类型表达不了的（`'static` 提升时序，§1.6），就写进 certify 的复核清单。

### 7.6 内核侧存储的交付形态：`store_kernel_info` 返回 `&'static KernelInfo`

原签名收 owned/借用混着调，调用方还要猜"存储在哪、谁负责活得够久"。落码（R26 D2-06 + R28 D2-16）：`pub fn store_kernel_info(kernel_info: &KernelInfo) -> &'static KernelInfo`（`kernel/src/lib.rs:1573`，旧锚点 `:1452`），内部 `ptr::copy` 深拷进 `.bss` stores，返回值就是"已安顿好的那份"；one-shot 守卫在 `:1593-1595`。`cdd0d1c77` 又加了 `store_boot_report`（`:1579`）：接收侧先安顿 `BootReport`，再由 `store_kernel_info` 构造唯一 `KernelInfo<'static>`；`kmain` 用返回值，不再自己找。与 §1.3 第 1 条呼应：内核侧 `.bss` 是真所有权，函数签名把这个事实写在脸上。

### 7.7 注册表 fail-closed：`pt_alloc` 二次注册 panic

`pt_alloc::register`/`register_free` 在 debug 构建才断言，release 静默容忍重复注册——"生产上没人会犯"的假设撑着。裁决（R23 DESIGN-13）：**全构建** `assert!`，二次注册/重复释放直接 panic（`arch/src/arch/pt_alloc.rs:55/99`，panic 在 `:66/104`）；配并发双写者测试（`arch/tests/pt_alloc_concurrent.rs:24` 的 `concurrent_registers_have_exactly_one_winner`）。`c8d14a85a`（DESIGN-09）把 `PT_CLAIMED`/`PT_REGISTERED` 拆字段换成单个 `AtomicUsize` + `compare_exchange` 写一次槽（`:64-66/102-104`）；`5981f1d5a` 又把"free 未注册页静默 no-op"改成 panic（`:118-124`）。与 §6.4 同一原则的另一面：fail-closed 不分构建形态——debug 拦得住的不代表 release 不需要拦。

### 7.8 设备内存属性不再借道 MTRR（TODO-10）

x86 设备页原靠 MTRR 推断缓存属性，LAPIC/IO-APIC 这类 MMIO 的属性随固件 MTRR 设置漂。落码：`flags_to_pte`（`arch/src/x86_64/paging.rs:136`）把 `DEVICE` 显式编码为 `PWT|PCD`（`:146-147`，逆运算 `:159-160`），设备页表项自带属性，不依赖 MTRR。**学**：能写进页表项的属性，别放在 CPU 模型寄存器里"全局生效"——属性跟着地址走，才是局部可推理的。

---

## 8. 第三批裁决（2026-11-10 之后，D01/D02 收口）

这一批来自 D01/D02 的 R1–R3 面板与作者裁决，全部已落码。与 §1–§7 的教训直接连着，单列一章。

### 8.1 发送侧视图统一到 `BootReport`（DESIGN-02b）

见 §1.8——这是 §1 主线的终局，不重复。一句话：发送侧静态所有权被拿掉，改成栈 `BootStorage` + 借用 `&BootReport`；`KernelInfoView` trait 统一视图来源，接收侧 `store_boot_report` + `store_kernel_info` 构造唯一 `KernelInfo<'static>`。

### 8.2 跨镜像 wire v10（D-120 配套）

见 §2.5——`BOOT_HANDOFF_V1_VERSION = 10`，信封缩小、startup 分区退役、arena 留 3584 B 余量。`7d6835aa5`（D-120）还做了合并模块表与严格 `kmain`；`7ff12bca4` 让 `kmain` 接受 direct-core 物理别名（§1.8）。**学**：删字段/改布局必带版本号，v10 的负控把 v9 当过去版本拒。

### 8.3 bootface 流程再抽取（F08，`b70495eac`）

见 §7.2——两个薄壳 198 + 178 行，`bootface_common.rs` 558 行，`PlacementPool` 5 字段。**学**：第一轮的"公共下沉"不是终点；每加一条跨腿约束，先问它能不能并进已有的参数结构。

### 8.4 值对象进装载器（F05 `b51fa46bd`、F04 `504500747`、F01 `8a519ca25`）

- `KernelImage<'a>` / `ValidatedKernelImage<'a>`（`loader.rs:178-241`）：装载前先过 `validate()` 门，`compute_kernel_layout` 返回 `KernelImage`（`:249`），`load_segments_into_phys_memory` 只收 `&ValidatedKernelImage`（`:462-464`）——**"验证过了"成为类型**，和 `CheckedWindows`（§7.5）同族；
- `SegmentSpans` / `segment_spans`（`:398-434`）：两版装载器共用同一套区间推导并加一致性测试，旧的 `loader.rs:411` 现在是这个函数，`Box::leak` 移除注释移到 `:587/645`；
- `jump_to_kmain` 删掉 `stack_top` 形参（三个架构同步），栈从 `kinfo.kern_stack_top()` 推导（`kernel/src/lib.rs:229/367`）——**能从数据推出的参数就别传**。

### 8.5 "静态全清"与原子槽（DESIGN-04/09，`c8d14a85a`；`2624f0d50`）

- `PAIR_STORAGE` → `PairStorageCell`（`ebs_pair.rs`），`DTB_RECORDS`/`DTB_RECORDS_N`/`CLAIMS`/`CLAIMS_N`/`DTB_RAW` → `BootCell<T>`（`resv_claims.rs`）：boot-shim 生产代码里最后的裸 `static mut` 进 wrapper（§1.7 的 5 处残留是尚未收完的，别当作"设计上允许"）；
- `PT_CLAIMED`/`PT_REGISTERED` → 单 `AtomicUsize` + CAS 写一次槽，`resv_claims.rs` 改用**栈上 `ClaimSet`**：和 §7.2 的"合并重复先找真正差异"、§1.5 的"让坏状态不可表达"是同一招在不同层面的复现。

### 8.6 端到端与语义收尾

- `69df13463`（E5(d)）：riscv64 U-Boot 腿上 boot shim 真正拉起 VM 到 self-pt adoption，是 §5 生命周期主张的运行时对应物（VM 真的消费自由页、映射真实页帧），但它加的是 diag/测试脚手架，不是新的生命周期断言；
- `dad5701c8` 删掉 `KernelInfo`/`MemoryRegion`/`BootModule` 的 `repr(C)`——它们是进程内值，不是跨镜像 ABI（wire 类型仍保留 `repr(C)`），坐实 §1.4"接收侧用自己的 `.bss` 重建 KernelInfo"；
- `ea53ef286` 把 `memmap_sources` 全仓改名 `source_records`（47 个文件），`c8ac544bd` 引入 `RamAuthority`（§7.4）；`9d51f9fbd` 删 v10 遗留的 startup-record 死分支——都是"零信息结构再删一刀"（§8-原则 7）的延续。

---

## 9. 贯穿的设计原则（九条提炼）

1. **谁持有字节 / 谁提供借用 / 谁分配区间 / 谁保证不越界 / 谁最后使用——分开回答，不设总管家。** 一个大而全 `BootMemoryManager` 会把所有权问题重新藏进全局对象。DESIGN-02b 的终局甚至把静态 cell 都拿掉，只留栈存储 + 借用视图。
2. **不变量进类型，不进注释与调用顺序。** 一次性守卫、`assert(kernel_may_alloc)`、`unwrap_or(0)` 都是"类型没表达约束"的代偿；代偿会失效（守卫撞三次调用、历史指标被改写）。类型也表达不了的部分（`'static` 提升时序，§1.6），写进固定的复核清单而不是靠记忆。今天很多代偿已被删除（§8.5），但"先问约束能不能进类型"的姿势不变。
3. **`'static` 视图的建立时点是所有权合同的一部分。** 先取裸指针、结束 `&mut`、再建只读切片（D2-13 判例）；合并所有权模型（落地区合并、存储合并）时，重推演写后读顺序，certify 不能只读 diff。最干净的解决是让发送侧根本不产生 `'static` 视图（§1.8）。
4. **fail-closed 优先于能用的 fallback，且不分构建形态。** 预订失败拒绝启动 > 静默覆盖；debug 断言升全构建断言（`pt_alloc`，§7.7）；未注册页释放从 no-op 改 panic（§8.5）。
5. **两本账不合并。** 固件账答"EBS 时什么是空闲"，对象账答"内核占了什么、哪个对象还活着"——合并会让分配语义互相污染。
6. **统一算法 ≠ 统一状态/区间/生命周期。** `BumpRegion` 复用算法，两个实例各管分区；内核 `.bss` 是真 `'static`，shim 侧才是要迁移的假所有权。
7. **零信息结构删三刀：单实现 trait、三层空通道、恒空字段/记录。** trait 只有一个实现、方法恒返空并原样传递、字段全生产者不填全消费者不读——删；协议版本号是删除的收据（wire 8→9→**10**、VM_BOOT_HANDOFF 8→9，注意两套版本独立）。
8. **布尔事实不占字段；容量必带断言。** `bootstrap_*` 删除、startup 容量余量、`WIRE_MODULE_CAP >= NR_BOOT_MODULES`（`bootface_common.rs:23`）、`PARAM_BUF_CAP == WIRE_PARAM_CAP`（`boot_storage.rs:38`）、`globals.rs` 容量锁步（`:389`）——每个数字有编译期或测试背书。
9. **跨镜像布局变更必走版本。** 改偏移不改版本号 = 让接收方猜；负控连"未来版本"一起拒（`handoff_v1_read.rs:614-656`，今天把 v9 当过去版本拒）。

---

## 10. 学习路径建议

1. 已读 Ch1/2（C 语义）——这是地基，永远有效；
2. **Ch3 对照本笔记读**：每个设计决策现在有"事实→备选→裁决→合同"四段；第一批裁决的评审辩论读 `runs/.../loop.md` 的 R13–R22 节与 `DECISIONS-PENDING-R18.md`，第二批读 R23–R29 节，第三批读 `git log --since=2026-11-10 -- os/` 里 `cdd0d1c77` / `d8ce8b29c` / `b70495eac` 三个提交；
3. **Ch4 带类型视角读**：看到借用切片或 `'static` 就对照 §1.3 三问——"这里的数据实际住在哪、谁保证它不变、提升成 `'static` 的时序对吗"；今天发送侧已无 `'static` 提升（§1.8），内核侧深拷是真所有权（§7.6）；
4. **用当前落码锚点对照读**（旧笔记给的 `bootface_a64.rs:376-396` 时序锚点已随删除消失，别再去 find）：`boot_storage.rs:147/292` 的 `fill_*` 提交与 `BootReport<'a>`、`kernel-image/src/bootface_common.rs:154/176/199` 的差异收敛、`kernel/src/lib.rs:1307/1573/1579` 的 `CheckedWindows`/`store_kernel_info`/`store_boot_report`，都是"裁决 → 代码"的直接样本；
5. 事故史精读五处：`DTB_COLLECT_TAKEN` 三次调用（R14 P0，代码已删，§1.2）、`mb_set_param` 删除扫描只对首条记录生效（实测复现）、合并游标 3/6 panic（已回滚，§3.2）、**D2-13 提升时序 UB**（R26 CONVERGED 被 R27 推翻的根因，触发代码已删，§1.6）、**DESIGN-02b 删掉整个静态 cell**（§1.8）——每条都是"约束没进类型/时序没进合同"的实证；
6. 读 `EDITION-RETRO.md` 与 `FREEZE-WITH-BACKLOG.md`（原在 `rewrite-notes/01-stage-kernel/`，2026-11-21 后归档到 `rewrite-notes/meta/coordination/review-eval/archive/V3.10/01-stage-kernel-runs/01-boot-shim-bootstrap/`）：为什么 R26 的收敛会被推翻、为什么线级补丁不收敛要整段重写、冻结时如实登记证据缺口（riscv64 U-Boot 直载链 SKIP 不写 PASS）——这些是流程层的同一批教训：**约束不表达，靠纪律维持的都会失效，流程也一样**。
