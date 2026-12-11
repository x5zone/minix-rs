<!-- wf5 {"body_sha": "bacc99c3c7c4dab76032f9fbdd5d9a7b7c21942698c4c0ea832b19a78b3fc38e", "commit": "90d7e0b04fae02a0ce15775b840a57c742258177", "dispatch": "ses_wf501bootcode77designe9e9aed8dc53", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r77-c6795f0b/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r77-c6795f0b/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r77", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch3. 决策清单 — 落点注释还保留两处不符合 Ch3 注释纪律的表述：[BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs) 的“freepde_start was dropped...”是设计变更史，[KinfoStruct](os/libs/minix-types/src/types/kinfo.rs) 的“Signed like every vir_bytes field here”把 C 的 `unsigned long` 说成有符号 — 改成当前契约表述（“the narrowed payload has no freepde_start”）与“Rust wire uses i64; bit pattern matches C unsigned vir_bytes” — 依据: §Ch3. 决策清单
- [P3] §Ch2. 四条不变量 — [AddressDomain](os/libs/minix-boot/src/memmap_source.rs) 的注释说 decode 会拒绝所有非物理 provenance 记录，但 [WireSourceRecord::decode](os/libs/minix-boot/src/handoff_v1.rs) 接受 `UefiExcluded` 与 `AddressDomain::Virtual` 的组合（测试 `wire_source_decode_rejects_noncanonical_images` 也钉住这一接受集），注释与源码不符 — 改成“decode 拒绝非物理的普通记录；`UefiExcluded` 可作为非物理 provenance 解码，覆盖审计忽略它” — 依据: §Ch2. 四条不变量
- CE-01: PASS — evidence: 表：engine-run CE-01/03/04 failures=[]，warnings=CE-02/05/06/08；代码集 9 个 os/**/*.rs 文件，非 test 代码无 std/println
- CE-02: PASS — evidence: 表：Error | errno | C anchor：`getinfo_kinfo` 的对外错误走 crate::errno 的 E2BIG/EFAULT（C 锚点 do_getinfo.c 的长度检查与跨空间复制）；minix-boot 的 boot 期 typed error 是 fail-closed/panic，不是 syscall errno，C 也无对应 errno 路径
- CE-03: PASS — evidence: 表：engine-run CE-03 failures=[]；非 os/arch、非启动契约文件无 CR3/PTE/MSR/GIC/CSR 等硬件名；bootface_common 的 satp 只出现在启动契约注释
- CE-04: PASS — evidence: 表：engine-run CE-04 failures=[]；os/kernel 的非 test 代码无 Rc/RefCell，misc.rs 的 RefCell 在 `#[cfg(test)]` 的 test_hooks 内；共享状态用 Atomic
- CE-05: PASS — evidence: 表：P-1..P-8 的六列决策表见下，均含 C 锚点、三档归属、理由与否决项；本轮无代码改动，delta 无新增偏离
- CE-06: PASS — evidence: 表：SUBTRACTION-TABLE 9 行见下，数据行数等于新增抽象组数；无注释掉的实现、无主 TODO 或过渡占位
- CE-07: PASS — evidence: 表：9 个文件均有模块级 //!，pub 项有 ///；FileLoader/BootStorage/BootReport/KernelInfo/run_self_boot 五个机制带 @semantic/@c-anchor/@owner/@failure/@test 五标签；unsafe 块写明不变量由谁建立
- CE-08: PASS — evidence: 表：test | mechanism | assertion | mutation 见下；测试为具名真断言，期望值由 C 行为或布局自证；TEST-DELTA +0（本轮评审无代码改动）

CE-05 表：符号 | C 锚点 | 三档 | 理由 | 备选与否决 | verdict | delta
P-1 BootHandoffV1/WIRE_MEMMAP_CAP/WIRE_RESERVED_CAP | C 无跨镜像 wire（pre_init 同镜像传 kinfo_t） | [ARCH] 重设计 | 两个镜像各有 .bss，wire 固定宽度与显式分区容量 | 以 KernelInfo 内存布局跨界否决 | PASS | 无代码改动
P-2 RamAuthority | C 无独立权威类型 | 重设计 | 权威域与输入对象域分开，0/1 从信封解码 | InputObjectId 直接充当权威否决 | PASS | 无代码改动
P-3 MemoryRegion 双表与 fill_map_tables | C kinfo.memmap[]（pg_utils.c add_memmap/cut_memmap） | 重设计 | free 与 reserved 消费语义不同，双表一次提交 | 单表带标志位否决 | PASS | 无代码改动
P-4 SourceRecord/SourceRange/SourceKind | C 无来源记录层 | [ARCH] 补充 | 每个投影字节可追溯到声明 | 只存字符串/丢弃 provenance 否决 | PASS | 无代码改动
P-5 BootStorage | C 的分散全局与 kinfo_t 暂存 | [ARCH] 重设计 | 单所有者、fill_* 一次提交、report 只读前缀 | 保留分散全局否决 | PASS | 无代码改动
P-6 FileLoader/run_self_boot | C 只有 i386/earm 两条 C 构造路径 | [ARCH] 重设计 | 取件差异留在 loader，载荷形状共用 BootReport | 每条腿复制加载逻辑否决 | PASS | 无代码改动
P-6-A FileBytes | C 无对应类型 | 重设计（作者裁决） | 显式借用/拥有，避免 Cow 的隐式拷贝 API | Cow 否决 | PASS | 无代码改动
P-6-B AddressDomain::Virtual | C 无 wire tag | 重设计 | tag 1 钉为保留值，非物理记录只作 provenance | 改成未知 tag 或升版本否决 | PASS | 无代码改动
P-7 KinfoStruct | C param.h 的 kinfo 字段 | [ARCH] 重设计 | 只保留有读者字段与显式 4 B 零填充 | 整结构拷贝否决 | PASS | 无代码改动
P-8 ParamStats/normalize_param_buf | C pre_init.c mb_set_param | [ARCH] 重设计 | 分词、拒绝、整条丢弃与 BOARD 不生成统一 | 照搬 C 的边写边删否决 | PASS | TEST-DELTA +0

SUBTRACTION-TABLE：
FileLoader | UefiFileLoader/UbootFileLoader/Mock；load_kernel_with_loader_gated、load_boot_modules_into | 三条取件链共用加载逻辑，不再复制 | 取件面抽象 | PASS
FileBytes | UEFI/U-Boot 的 read 与 load_dumpdtb_blob | 借用期所有权显式，无变异 API | 所有权载体 | PASS
BootStorage + MapCounts | UEFI/U-Boot/直核 fill_* 与 report() | 二次 fill panic，双表同轮提交 | 单所有者与提交前缀 | PASS
BootReport | arch_boot、report()、validate_* | 只暴露已提交前缀，生命周期绑定 backing | 借用视图 | PASS
KernelInfo | v1 decode、arch_boot_finish、kmain、直核面 | 权威与投影同行，校验先于消费 | 接收快照 | PASS
RamAuthority | 两条直核面与 UEFI 分类器 | 权威域窄于 InputObjectId（作者已裁决保留） | 权威类型 | PASS
SourceRecord/SourceRange/SourceKind/SourceOrigin/InputObjectId/AddressDomain | DTB 收集器、UEFI 分类器、audit_source_coverage* | 每个投影字节有来源；非物理域不进 PMM | provenance 层 | PASS
KinfoStruct | getinfo_kinfo/kinfo_payload、RS、IS | 32 B 布局与零填充 | GET_KINFO 载荷 | PASS
ParamStats + normalize_param_buf | UEFI/U-Boot/直核的参数源 | 分词、拒绝、整条丢弃统一 | 参数规约化 | PASS

CE-08 表：
test_kinfo_layout_frozen | GET_KINFO 32 B 布局 | size 32 与字段 offset | 改字段宽度或顺序即红 | PASS
di1_full_handoff_frame_round_trip | D-I1 wire 固定宽度 | 标量与分区边界 round-trip | 改字段宽度即红 | PASS
source_audit_* | D-I2 来源覆盖 | free/reserved 覆盖与取整 | 删 kind 过滤或取整规则即红 | PASS
fill_*_twice_is_refused | D-I3 单次提交 | 第二次 fill panic | 删 Option 断言即红 | PASS
gated_loader_runs_gate_before_any_segment_write | 装载门先于写入 | gate 内读目标页仍为 sentinel | 把 gate 移到拷贝后即红 | PASS
load_segments_into_buffer_too_small_writes_nothing | 先检后写 | 失败时缓冲逐字节不变 | 改成边验边写即红 | PASS
normalize_param_buf 测试组 | P-8 参数规约化 | 容量、重复键、内部键、整条丢弃 | 改分词或拒绝规则即红 | PASS
boot_report_before_tables_accepts_layout_without_sources 与 boot_report_strict_rejects_same_layout_without_sources | D-I4 宽松/严格 | 无源布局过宽松门、不过严格门 | 删 strict 分支即红 | PASS
test_dispatch_getinfo_kinfo_wired_to_data_copy_vmcheck | GET_KINFO 复制 | 复制源字节等于 kinfo_payload | 换 payload 即红 | PASS
run_self_boot | 直核发送面 | 设计 Ch4 的 halt 臂与 QEMU 可合成负例 | 删 halt 臂或 audit 即红 | PASS
TEST-DELTA: +0（本轮评审未改代码）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch1. 核心抽象 OK — §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch2. 四条不变量 OK — §Ch2. 四条不变量, fact:fact#F5, body-ch12:§1.2
- §Ch3. 决策清单 OK — §Ch3. 决策清单, fact:fact#F1, body-ch12:§2.2
- §Ch4. 衔接声明 OK — §Ch4. 衔接声明, fact:fact#F3, body-ch12:§1.3

## Probes
- 回读: 设计五节与代码集九个文件逐条对照，未发现新的 P0/P1/P2。
- 结构判定: §Ch1/§Ch2/§Ch3/§Ch4 的落点都能在代码集中找到，设计契约与当前代码一致。
- 三架构: C 侧 i386/earm 是行为基线；Rust x86_64/aarch64/riscv64 的取件差异由 FileLoader 与 run_self_boot 隔离，载荷形状与四条不变量同一。
- 可删句: 无整段可删；注释中的过程史与 signed 说明已作为 §Ch3 的 P3 记录。
- 未读懂处: 无。

SUBAGENT WORK END
