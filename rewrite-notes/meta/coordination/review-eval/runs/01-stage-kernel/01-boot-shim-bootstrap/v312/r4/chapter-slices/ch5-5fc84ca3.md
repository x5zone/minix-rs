## 5. 测试：四条不变量各自的证据

### 5.0 本章导读

#### 问题入口

四条不变量听起来都能用“测试通过”背书，但不同测试证明的东西并不一样：宿主测试证明形状与负控，真机门证明某条链能走到终点，二者都不能证明任意畸形输入会被拒绝。本章要解决的问题是把 I1–I4 拆成可核对的证据矩阵：每条不变量有哪些宿主证据、哪些真机证据、各自不证明什么，以及一条失败链应该用哪个路标定位。

#### 前置概念

- 第 1 章的 I1–I4 与第 3 章 §3.6 的生产腿成员表。
- 第 3 章的 wire、`BootStorage` 所有权、`SourceRecord` 与 §3.2.4 的零化读数。
- 第 4 章的 `store_kernel_info` 六个落地区与门链。

### 5.1 四条不变量的证据矩阵

证据标签：`[结构保证]` 由类型/常量/编译期断言/代码结构直接保证；`[观测]` 是单片真机或仓内探针读数；`[预防性不变量]` 是为防已知风险而设、机制尚未证实。A2 = aarch64 直核 SMP 交付后进入用户链的 Data Abort，已登记的功能遗留。

四条不变量各有自己的证据层，不能互相借用。门覆盖不等于成功路径覆盖；逐行读“不证明什么”列。

I3 的真机证据按覆盖深度写成三条陈述（第二条限定第一条中的一个成员）：**有启动门链的四条腿**是 x86 UEFI、aarch64 UEFI、riscv64 U-Boot shim 与 riscv64 `bootface`；其中 **aarch64 UEFI 的门链判据只到发送侧分类点**，未证明走到 `kmain`；**aarch64 直核不在 §5.4 表列的五条链内**，只由 `test-smp-aps-aarch64` 驱动到 SMP 交付。另有一条边界：riscv64 `bootface` 的门只验证表址解析与空表的 fail-closed 负控，不证明走到 `kmain`（§5.4 的对应行）。

五条生产腿、§5.4 表列五条链（含一条测试链）与“四条腿”的成员不同，成员对照见 §3.6 节末表。§5.4 的 riscv64 U-Boot 直载测试链是测试链，不是生产腿，也不在四条有门链的腿里；它的 SKIP 是环境不兼容，不是链失败。

| 不变量 | 宿主证据 | 真机证据 | 不证明什么 |
|---|---|---|---|
| I1 值可跨边界 | `[结构保证]` `KernelInfo` 字段布局；`[观测]` `handoff_v1` encode/decode round-trip、`store_kernel_info` 落地区测试 | `[观测]` `test-shim-bootmarks-x86.sh`（x86 v1 交接）、`test-riscv64-uboot-shim.sh` 6/6 | 不证明任意畸形 wire 都被拒绝；负控覆盖已知变体；aarch64 UEFI 只到发送侧分类点 |
| I2 来源可追溯 | `[结构保证]` DTB 收集器 40 槽上限；`[观测]` `memmap_source` 的 `SourceRecord`/`audit_source_coverage` 正负控 | `[观测]` riscv64/aarch64 直核的 DTB memmap 路径（riscv64 bootface 门只验表址解析与空表的 fail-closed 负控） | UEFI 腿的 source 由分类器直写 wire，宿主只测分类器 |
| I3 所有权唯一 | `[结构保证]` `BootReport` 生命周期编译检查；`[观测]` `BootStorage` 容量/半提交/one-shot 测试 | `[观测]` 五条腿都有真机证据；四条腿有启动门链（x86 UEFI、aarch64 UEFI、riscv64 U-Boot shim、riscv64 `bootface`），aarch64 直核只到 SMP 交付 | 五条生产腿的真机证据覆盖深度不同：aarch64 UEFI 只到发送侧分类点，riscv64 `bootface` 只验证表址解析与空表的 fail-closed 负控，aarch64 直核的判据是 SMP 交付而不是 `kmain` 路标；这些证据都不证明覆盖范围外不存在未检查的调用点，也不证明所有调用点遵守 one-shot |
| I4 校验先于消费 | `[结构保证]` 布局/跨度的类型约束；`[观测]` `KernelInfo::validate_*` 的 `should_panic` 负控 | `[观测]` QEMU 各腿的启动门（aarch64 UEFI 只到发送侧分类点，未执行接收侧校验；aarch64 直核只到 SMP 交付） | 不证明所有畸形布局；只覆盖接收侧已构造的负例；aarch64 UEFI 未执行接收侧 I4 校验；v1 发送侧的窗口消费（`prepare_kernel_image_v1`）不在 §5.4 的门链内，见 §4.2；接收侧顺序由 §4.4.1 的调用序与代码走查保证 |

### 5.2 宿主测试与真机门的边界

宿主测试的边界：`cargo test -p minix-boot --lib` 190/0、`-p boot-shim --lib` 136/0、`-p minix-kernel --features mock --lib` 866/0/8、`-p minix-elf --lib` 27/0。真机门：`test-shim-bootmarks-x86.sh` 与 `test-riscv64-uboot-shim.sh` 为发送/接收全链；`test-shim-bootmarks-aarch64.sh` 到发送侧分类点；`test-riscv64-uboot.sh` 是直载测试链；`test-kernel-image-riscv64-bootface` 直核；aarch64 直核由 `test-smp-aps-aarch64` 到 boot/SMP 标记（其后的用户链 Data Abort 是已登记的 A2 遗留，不作为本节启动判据的通过证据）。

### 5.3 机制 → 需要证明什么

下表与 §5.1 使用同一批宿主/真机证据，只按机制重排；它不是第二份独立证据，读证据去 §5.1 的对应行。

**证据强度分档（本节一次性声明；§5.1 行内逐项标注，§5.3 的机制表按所引 §5.1 行的标签读）**：`[结构保证]` 指由类型、常量、编译期断言或代码结构直接保证、不依赖运行环境的结论；`[观测]` 指来自真机记录或仓内探针的读数，读数与锚点随主张给出，但不构成对所有环境的保证（print-only 或未归档的探针同样按此档）；`[预防性不变量]` 指为防已知风险而设、机制尚未证实的约束。

| 机制 | 需要证明 | 证据 | 不证明什么 |
|---|---|---|---|
| 深拷不变量（I1/I3） | 接收侧消费前，载荷已在私有存储 | 见 §5.1 的 I1、I3 行（同一批证据） | 不证明任意畸形 wire；负控只覆盖已知变体 |
| 来源覆盖（I2） | 每个投影字节有来源记录 | 见 §5.1 的 I2 行（同一批证据） | UEFI 腿 source 由分类器直写 wire，宿主只测分类器 |
| 校验先于消费（I4） | 建表/分配之前完成校验 | 见 §5.1 的 I4 行（同一批证据） | 不证明所有畸形布局；不证明顺序（顺序由 §4.4.1 的调用序与代码走查保证） |

**零化读数的结论**（读数与两条候选见 §3.2.4）：候选①“页表不重放”与候选②“被当空闲复用清零”都**未排除**；因此“入口尽早深拷”按 `[预防性不变量]` 读，不是已证机制。真机门只证明 §5.4 表列的链各自走到其判据终点（覆盖深度不同）。

### 5.4 真机门链

`DTB_CFGTABLE=1` 指该固件配置把机器 DTB 发布到 UEFI 配置表；AAVMF 的 DTB 页不是 `EfiACPIReclaimMemory`，所以这是“存在但不可用”的拒绝分支，不是“无 DTB 配置”。默认配置没有可用的 DTB，判据看 `memmap source` 行。

五条生产腿 = x86_64 UEFI、aarch64 UEFI、riscv64 U-Boot shim、riscv64 `bootface`、aarch64 `bootface_a64`。本表第 3 行是 riscv64 U-Boot 直载测试链（辅助测试，不是生产腿）；aarch64 直核不在表内。

| 链 | 脚本 | 判据（关键路标） |
|---|---|---|
| x86_64 UEFI | `test-shim-bootmarks-x86.sh` | `kernel loaded (entry staged)`、`12 boot modules loaded`、`[raw] entering kernel image v1`、`resuming high-half boot`、`entering scheduler` |
| aarch64 UEFI | `test-shim-bootmarks-aarch64.sh` | 前两条固定标记 `kernel loaded (entry staged)`、`12 boot modules loaded` + 第三条变体：默认无 DTB 配置看 `memmap source` 行；`DTB_CFGTABLE=1` 的强制 DT 配置看 `DTB preflight failed`（存在但不可用）行。两者互斥，均须前两条固定标记同时出现 |
| riscv64 U-Boot 直载测试链（测试链，不是生产腿） | `test-riscv64-uboot.sh` | `### TEST_RESULT: PASS hello-boot-riscv64 ###`；宿主 U-Boot 不兼容时 SKIP（exit 2） |
| riscv64 U-Boot shim | `test-riscv64-uboot-shim.sh` | 6/6：`uboot leg enter`、`table built`、`kernel + 12 modules loaded`、`[raw] entering kernel image v1`、`resuming high-half … riscv64`、`entering scheduler` |
| riscv64 直核 bootface | `test-kernel-image-riscv64-bootface.sh` | B1 表址行；B2 空表/模块定位失败的 fail-closed 负控（预期 `table holds 0x0 entries` + `module placement failed`）；B3 错误路径的收尾行。表本身是空表，该门只验表址解析与 fail-closed，不证明正常启动 |

aarch64 直核面不在上表：它由 `test-smp-aps-aarch64.sh` 用 `-kernel` 驱动，判据是 SMP 交付（`ap-arrived`/`ap-irq-ready`），不是启动路标门；`test-sysboot` 是 x86 用户态 IPC 交换测试，也不是本表的启动门。

### 5.5 测试缺口与关闭记录

本节列出的范围内，没有已登记但未关闭的测试缺口；覆盖度限制已在 §5.1 的“不证明什么”列明（含 aarch64 直核只到 SMP 交付），按范围声明不计为缺口。

aarch64 直核的用户链 Data Abort 是已登记的 A2 遗留（A2 = aarch64 直核 SMP 交付后进入用户链时的 Data Abort），是功能遗留而不是测试缺口，单列不计入 §5.1 矩阵。五条生产腿各有对应的真机证据；其中 aarch64 直核经 `test-smp-aps-aarch64` 到 SMP 交付，不在 §5.4 表列的五条链内，按 §5.1 的“不证明什么”列读；不把 fail-closed 形态算成走到 `kmain`。

曾列为候选缺口的三项，现有证据已覆盖：C 侧段归属由 `check-layout.sh` 的 L10（`Makefile.inc` 改名名单 ↔ `kernel.lds` 收段）覆盖；riscv64 载体的 PC 高半判据在 `kmain_verify` 的 PASS 条件内；生产 `kmain` 入口的 ABI 栈形由三份 `jump_to_kmain` 的运行期断言覆盖。

§6.1 的“step1+2 之后没有发送侧路标”是已知诊断边界，不为此增加打印，由 QEMU `-d int` 覆盖。§6.3 的窗口断言关闭记录指 `BOOT_IDENTITY_MAP_END` 的 Step 1 断言。

### 5.6 失败对照

如果把 `KernelInfo::validate` 的负控当成“所有畸形布局都会被拒绝”的证据，就会高估覆盖：§5.1 的“不证明什么”列写明它只覆盖已构造的负例，任意畸形 wire 仍需负控扩展。所以证据矩阵按不变量分行，每行同时列出证明范围与不证明范围。同样的误读也会发生在退出码上：§5.4 第 3 行的 SKIP 是 exit 2（前置不满足），把它当作 PASS（exit 0）会让“宿主没有可用的 U-Boot”看起来像“这条链已经通过”。

### 5.7 最小示例

```bash
$ cd os
# 宿主证据：交接库与内核 mock 形态（§5.2 的读数）
$ cargo test -p minix-boot --lib
$ cargo test -p minix-kernel --features mock --lib
```

预期分别全绿；§5.2 记录的读数是 190/0 与 866/0/8。

### 5.8 小结

- 四条不变量各有证据层，不能互相借用。
- 宿主测试证明形状与负控；真机门证明 §5.4 表列的链各自走到其判据终点（覆盖深度不同）。
- §5.3 机制表与 §5.1 使用同一批证据；`store_kernel_info` 与 wire round-trip 是 I1/I3 的深拷证据。
- `audit_source_coverage` 的正负控与 DTB 收集器上限是 I2 的来源证据。
- 每条证据都要读它的“不证明什么”列；失败链路标与命令见第 6 章。

### 5.9 术语

- **宿主证据**：在宿主上跑 `cargo test` 得到的证据，覆盖形状、负控与纯逻辑。
- **真机门**：在 QEMU 或真板上跑脚本、按串口路标判定的门。
- **负控**：故意构造非法输入、要求代码拒绝或 panic 的测试。
- **证据矩阵**：按不变量分行、同时列出宿主/真机证据与“不证明什么”的表（§5.1）。
- **生产腿**：当前源码里接线的完整启动路径；五条生产腿见第 3 章 §3.6。
- **v1 腿 / 直核面**：跨镜像 arena 交接的三条腿 / 同镜像直接调 `arch_boot` 的两个直核面。
- **A2**：aarch64 直核 SMP 交付后进入用户链时的 Data Abort，已登记的功能遗留。
