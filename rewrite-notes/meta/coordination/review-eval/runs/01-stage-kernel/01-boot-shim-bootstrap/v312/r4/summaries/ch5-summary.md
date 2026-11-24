DOC: 01-boot-shim-bootstrap.md
CHAPTER: 5
INPUT-SHA256: 6df6cfd80d657467e90cf195bd0a7a07e4b2ae387da0659f54d307fd5b4ddc25

本章回答的问题是四条不变量的“测试通过”背书并不等价：宿主测试证明形状与负控，真机门证明某条链能走到终点，二者都不能证明任意畸形输入会被拒绝（§5.0，第 7 行）。答案是把 I1–I4 拆成按不变量分行的证据矩阵，每行同时给宿主证据、真机证据与“不证明什么”（§5.1，第 25–30 行）。
证据强度三档一次性声明：`[结构保证]` 由类型/常量/编译期断言/代码结构直接保证；`[观测]` 是单片真机或仓内探针读数，不构成对所有环境的保证；`[预防性不变量]` 是为防已知风险而设、机制尚未证实（§5.1，第 17 行；§5.3，第 40 行）。

## I1–I4 证据矩阵（§5.1，第 25–30 行）

- I1 值可跨边界：宿主侧是 `KernelInfo` 字段布局（结构保证）与 `handoff_v1` encode/decode round-trip、`store_kernel_info` 落地区测试（观测）；真机侧是 `test-shim-bootmarks-x86.sh`（x86 v1 交接）与 `test-riscv64-uboot-shim.sh` 6/6（§5.1，第 27 行）。
- I1 不证明：任意畸形 wire 都被拒绝；负控只覆盖已知变体；aarch64 UEFI 只到发送侧分类点（§5.1，第 27 行）。
- I2 来源可追溯：宿主侧是 DTB 收集器 40 槽上限（结构保证）与 `memmap_source` 的 `SourceRecord`/`audit_source_coverage` 正负控（观测）；真机侧是 riscv64/aarch64 直核的 DTB memmap 路径，其中 riscv64 `bootface` 门只验表址解析与空表的 fail-closed 负控（§5.1，第 28 行）。
- I2 不证明：UEFI 腿的 source 由分类器直写 wire，宿主只测分类器（§5.1，第 28 行）。
- I3 所有权唯一：宿主侧是 `BootReport` 生命周期编译检查（结构保证）与 `BootStorage` 容量/半提交/one-shot 测试（观测）；真机侧五条生产腿都有证据，但覆盖深度不同（§5.1，第 29 行）。
- I3 不证明：覆盖范围外不存在未检查的调用点，也不证明所有调用点遵守 one-shot（§5.1，第 29 行）。
- I4 校验先于消费：宿主侧是布局/跨度的类型约束（结构保证）与 `KernelInfo::validate_*` 的 `should_panic` 负控（观测）；真机侧是 QEMU 各腿启动门（§5.1，第 30 行）。
- I4 不证明：所有畸形布局；只覆盖接收侧已构造的负例；aarch64 UEFI 未执行接收侧 I4 校验（§5.1，第 30 行）。
- I4 的补充边界：v1 发送侧窗口消费（`prepare_kernel_image_v1`）不在 §5.4 门链内（见 第 4 章）；接收侧顺序由 第 4 章 调用序与代码走查保证（§5.1，第 30 行）。
- 四条不变量各有证据层、不能互相借用；门覆盖不等于成功路径覆盖，读矩阵必须逐行看“不证明什么”列（§5.1，第 19 行）。
- 矩阵按不变量分行而不是按脚本分行，为的是让每条主张同时带证明范围与不证明范围，而不是让一个脚本的通过去背书全部主张（§5.6，第 78 行）。

## 宿主读数（§5.2，第 34 行）

- `cargo test -p minix-boot --lib` 190/0；`-p boot-shim --lib` 136/0；`-p minix-kernel --features mock --lib` 866/0/8；`-p minix-elf --lib` 27/0（§5.2，第 34 行）。
- 宿主测试只证明形状、负控与纯逻辑，不证明任何真机链能走通；真机门也不反过来证明宿主侧的形状约束（§5.0，第 7 行；§5.2，第 34 行）。
- 最小示例：`cd os` 后跑 `cargo test -p minix-boot --lib` 与 `cargo test -p minix-kernel --features mock --lib`，预期分别全绿，§5.2 记录的读数是 190/0 与 866/0/8（§5.7，第 82–89 行）。

## 五个真机门脚本与证明深度（§5.4，第 56–62 行）

- 先看总分类：`test-shim-bootmarks-x86.sh` 与 `test-riscv64-uboot-shim.sh` 为发送/接收全链，`test-shim-bootmarks-aarch64.sh` 到发送侧分类点，`test-riscv64-uboot.sh` 是直载测试链，`test-kernel-image-riscv64-bootface` 是直核，aarch64 直核由 `test-smp-aps-aarch64` 到 boot/SMP 标记（§5.2，第 34 行）。
- `test-shim-bootmarks-x86.sh`（x86_64 UEFI）：判据 `kernel loaded (entry staged)`、`12 boot modules loaded`、`[raw] entering kernel image v1`、`resuming high-half boot`、`entering scheduler`，深度为发送/接收全链（§5.4，第 58 行；§5.2，第 34 行）。
- `test-shim-bootmarks-aarch64.sh`（aarch64 UEFI）：前两条固定标记 `kernel loaded (entry staged)`、`12 boot modules loaded` 加第三条变体——默认配置看 `memmap source` 行，`DTB_CFGTABLE=1` 看 `DTB preflight failed` 行，两者互斥且都要求前两条标记同时出现；证明深度只到发送侧分类点，未证明走到 `kmain`（§5.4，第 59 行；§5.1，第 21 行）。
- `test-riscv64-uboot-shim.sh`（riscv64 U-Boot shim）：6/6 路标 `uboot leg enter`、`table built`、`kernel + 12 modules loaded`、`[raw] entering kernel image v1`、`resuming high-half … riscv64`、`entering scheduler`，深度为发送/接收全链（§5.4，第 61 行；§5.2，第 34 行）。
- `test-riscv64-uboot.sh`（riscv64 U-Boot 直载测试链）：判据 `### TEST_RESULT: PASS hello-boot-riscv64 ###`；它是辅助测试、不是生产腿，宿主 U-Boot 不兼容时 SKIP（exit 2）（§5.4，第 60 行；§5.1，第 23 行）。
- `test-kernel-image-riscv64-bootface.sh`（riscv64 直核 bootface）：B1 表址行、B2 空表/模块定位失败的 fail-closed 负控（预期 `table holds 0x0 entries` + `module placement failed`）、B3 错误路径收尾行；表本身是空表，只验表址解析与 fail-closed，不证明正常启动（§5.4，第 62 行）。
- aarch64 直核不在上表：`test-smp-aps-aarch64.sh` 用 `-kernel` 驱动，判据是 SMP 交付（`ap-arrived`/`ap-irq-ready`），不是启动路标门；`test-sysboot` 是 x86 用户态 IPC 交换测试，也不是本表的启动门（§5.4，第 64 行）。
- 因此“五个脚本”不等于“五条生产腿”：表内第 3 行是测试链，aarch64 直核的驱动脚本在表外（§5.4，第 54 行、64）。

## 成员表与逐行边界

- 五条生产腿 = x86_64 UEFI、aarch64 UEFI、riscv64 U-Boot shim、riscv64 `bootface`、aarch64 `bootface_a64`；§5.4 表列五条链（含一条测试链）与“四条有启动门链的腿”成员不同，成员对照见 第 3 章 节末表（§5.4，第 54 行；§5.1，第 23 行）。
- I3 的真机证据按覆盖深度写成三条：四条腿有启动门链（x86 UEFI、aarch64 UEFI、riscv64 U-Boot shim、riscv64 `bootface`）；aarch64 UEFI 的门链判据只到发送侧分类点；aarch64 直核不在 §5.4 表列的五条链内，只由 `test-smp-aps-aarch64` 驱动到 SMP 交付（§5.1，第 21 行）。
- riscv64 `bootface` 的门只验证表址解析与空表的 fail-closed 负控，不证明走到 `kmain`；不把 fail-closed 形态算成走到 `kmain`（§5.1，第 21 行；§5.5，第 70 行）。
- 这五条腿的真机证据都不证明覆盖范围外不存在未检查的调用点，也不证明所有调用点遵守 one-shot；aarch64 直核的判据是 SMP 交付而不是 `kmain` 路标（§5.1，第 29 行）。
- §5.3 的机制表（深拷 I1/I3、来源覆盖 I2、校验先于消费 I4）与 §5.1 使用同一批证据，只按机制重排，不是第二份独立证据（§5.3，第 38 行、44–46）。

## 零化读数结论（§5.3，第 48 行）

- 候选①“页表不重放”与候选②“被当空闲复用清零”都未排除，因此“入口尽早深拷”只能按 `[预防性不变量]` 读，不是已证机制；读数与两条候选的出处是 第 3 章（§5.3，第 48 行）。
- 真机门只证明 §5.4 表列的链各自走到其判据终点，且覆盖深度不同；它不为零化机制提供证据（§5.3，第 48 行）。

## SKIP 与退出码陷阱（§5.6，第 78 行）

- `test-riscv64-uboot.sh` 的 SKIP 是 exit 2（前置不满足），不是链失败；把它当作 PASS（exit 0）会让“宿主没有可用的 U-Boot”看起来像“这条链已经通过”（§5.6，第 78 行）。
- 同一类误读也发生在校验上：把 `KernelInfo::validate` 负控当成“所有畸形布局都会被拒绝”会高估覆盖，任意畸形 wire 仍需负控扩展（§5.6，第 78 行）。
- `DTB_CFGTABLE=1` 是“存在但不可用”的拒绝分支（AAVMF 的 DTB 页不是 `EfiACPIReclaimMemory`），不是“无 DTB 配置”；默认配置没有可用的 DTB，判据看 `memmap source` 行（§5.4，第 52 行、59）。

## 缺口与关闭记录（§5.5，第 68–74 行）

- 本节范围内没有已登记但未关闭的测试缺口；覆盖度限制已在 §5.1“不证明什么”列明（含 aarch64 直核只到 SMP 交付），按范围声明不计缺口（§5.5，第 68 行）。
- aarch64 直核用户链的 Data Abort 是已登记的 A2 功能遗留（A2 = SMP 交付后进入用户链时的 Data Abort），不是测试缺口，单列不计入矩阵，也不作为本节启动判据的通过证据（§5.5，第 70 行；§5.1，第 17 行；§5.2，第 34 行）。
- 五条生产腿各有对应的真机证据；aarch64 直核经 `test-smp-aps-aarch64` 到 SMP 交付，不在 §5.4 表列的五条链内，按 §5.1 的“不证明什么”列读（§5.5，第 70 行）。
- 三项原候选缺口已被现有证据覆盖：C 侧段归属由 `check-layout.sh` 的 L10（`Makefile.inc` 改名名单 ↔ `kernel.lds` 收段）覆盖；riscv64 载体的 PC 高半判据在 `kmain_verify` 的 PASS 条件内；生产 `kmain` 入口的 ABI 栈形由三份 `jump_to_kmain` 的运行期断言覆盖（§5.5，第 72 行）。
- 第 6 章“step1+2 之后没有发送侧路标”是已知诊断边界，不为此增加打印，由 QEMU `-d int` 覆盖；第 6 章 的窗口断言关闭记录指 `BOOT_IDENTITY_MAP_END` 的 Step 1 断言（§5.5，第 74 行）。

## 术语与下游用法

- 宿主证据 = 在宿主上跑 `cargo test` 得到的证据；真机门 = 在 QEMU 或真板上跑脚本、按串口路标判定；负控 = 故意构造非法输入、要求代码拒绝或 panic 的测试（§5.9，第 101–103 行）。
- 生产腿 = 当前源码里接线的完整启动路径；v1 腿 = 跨镜像 arena 交接的三条腿；直核面 = 同镜像直接调 `arch_boot` 的两个面（§5.9，第 105–106 行）。
- 下游引用证据时按 §5.1 矩阵逐行带上“不证明什么”，不要把某条腿的门当成全链或全输入覆盖证明；失败链定位用 §5.4 的关键路标（§5.1，第 19 行；§5.4，第 58–64 行）。
- 任何“零化已证实”或“SKIP 即通过”的表述都不成立，须分别按 `[预防性不变量]` 与 exit 码语义纠正（§5.3，第 48 行；§5.6，第 78 行）。
- §5.8 小结复述同一结论：四条不变量各有证据层、不能互相借用；宿主测试证明形状与负控；真机门证明表列链各自走到判据终点；每条证据都要读它的“不证明什么”列，失败链路标与命令见第 6 章（§5.8，第 93–97 行）。

VERDICT: READY
