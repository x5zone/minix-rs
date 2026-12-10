<!-- wf5 {"body_sha": "5a36bc503814023849afb965ba28873002cdfe973aec102faf87ef973d3f33a0", "commit": "8eab741c90f1259a58cc85703ae0ae2d1a442366", "dispatch": "ses_wf501bootcode55designd879b4fdc6b6", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r55-c8862fea/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r55-c8862fea/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r55", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、fact:fact#F1、fact:fact#F5、body-ch12:§2.2
- §Ch1. 核心抽象 OK — 对照 §Ch2. 四条不变量、fact:fact#F5、body-ch12:§1.1、body-ch12:§2.2
- §Ch2. 四条不变量 OK — 对照 §Ch1. 核心抽象、fact:fact#F2、body-ch12:§1.2、body-ch12:§2.1
- §Ch3. 决策清单 OK — 对照 §Ch2. 四条不变量、fact:fact#F5、body-ch12:§2.2、body-ch12:§2.3
- §Ch4. 衔接声明 OK — 对照 §Ch1. 核心抽象、fact:fact#F3、body-ch12:§1.3、body-ch12:§2.0

## Probes
- CE-01: PASS — evidence: 表：CE-01 PASS（9 个 os/**/*.rs，failures 空）；[KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 所在 crate 以 `#![no_std]` 编译，测试与 `#[cfg(test)]` 例外在机械层已单列
- CE-02: PASS — evidence: 表：对外 errno 仅用 crate::errno 的 EINVAL/EFAULT/E2BIG/EPERM/EBUSY/ENOMEM/ENOSYS/ENOENT（C: minix3/include/errno.h）；[dispatch_getinfo](os/kernel/src/misc.rs) 的 E2BIG/EINVAL 分支即该映射；DtbMemMapError/HandoffV1ReadError/ElfError 是启动期内部错误，不冒充 errno
- CE-03: PASS — evidence: 表：CE-03 PASS（failures 空）；通用层的来源与载荷类型只表达 RAM/保留/模块语义，硬件名只出现在自举契约 [run_self_boot](os/kernel-image/src/bootface_common.rs) 与架构实现
- CE-04: PASS — evidence: 表：CE-04 PASS（failures 空）；os/kernel 无 Rc/RefCell，[SPROFILING](os/kernel/src/misc.rs) 用 AtomicBool、SPROF_INFO 在 BKL 下访问
- CE-05: PASS — evidence: 表：CE-05 三档表（10 个设计项，含 C anchor、备选与否决理由、与上轮 delta）
- CE-06: PASS — evidence: 表：SUBTRACTION-TABLE 12 行，新增抽象均有实现/真实调用点或类型态封堵，无占位行
- CE-07: PASS — evidence: 表：模块 `//!` 与 pub `///` 覆盖；五标签样本 [BootStorage](os/libs/minix-boot/src/boot_storage.rs)、[KernelInfo](os/libs/minix-boot/src/kernel_info.rs)、[FileLoader](os/boot-shim/src/loader.rs)、[run_self_boot](os/kernel-image/src/bootface_common.rs)；金样本：BootStorage 的 `@failure` 写明 double fill/commit-order/over-capacity 均 panic
- CE-08: PASS — evidence: 表：CE-08 test 表（9 行，覆盖布局、来源权威、one-shot、容量门、loader 顺序）；TEST-DELTA: +0（本轮只读审查，未改代码与测试）
- 未读懂处: 无——Ch1 三件套、Ch2 D-I1–D-I4、Ch3 P-1–P-8、Ch4 分界都能在代码里找到对应落点
- 可删句: 无——未发现重复句或只作口号不落到代码的句子
- 回读: 先按 Ch1 找三件套，再按 D-I1–D-I4 查校验时序，最后按 P-1–P-8 与 Ch4 把发送/接收两侧接上
- 结构判定: 设计按“数据—不变量—决策—衔接”分层，和代码的“wire/载荷/存储/校验”分层一致
- 三架构: x86-64、ARM64、RISC-V 各自保留取件机制差异；共同语义是同一 `BootReport`/`KernelInfo` 载荷，文档与代码都没有把某一个架构的取件方式写成通用规则

**CE-05 三档表**

| 设计项 | 代码落点 | C anchor | 三档 | 理由与备选 | delta | verdict |
|---|---|---|---|---|---|---|
| P-1 跨镜像 wire | [BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs)、[KernelInfo](os/libs/minix-boot/src/kernel_info.rs) | `minix3/minix/kernel/main.c:kmain`；`minix3/minix/include/minix/param.h:kinfo_t` | [ARCH] | 保留 C 的接收形状，改用固定宽度 wire；备选“直接拷贝 KernelInfo 内存布局”因两镜像各有 `.bss` 被否 | 无新增偏离 | PASS |
| P-2 权威与来源分离 | [RamAuthority](os/libs/minix-boot/src/memmap_source.rs)、[authority_has_source_record](os/libs/minix-boot/src/kernel_info.rs) | 无直接 C 类型；C 以 `kinfo_t*` + 全局隐式携带 | [ARCH] | 保留“来源可追溯”语义，权威用独立枚举；备选“InputObjectId 直接充当权威”因输入类会增长而被否 | F-cbb008bef456 已由作者豁免，本轮不重报 | PASS |
| P-3 两表分离 | [MemoryRegion](os/libs/minix-boot/src/kernel_info.rs)、[fill_map_tables](os/libs/minix-boot/src/boot_storage.rs) | `minix3/minix/kernel/arch/i386/pg_utils.c:add_memmap`、`cut_memmap` | 保留 | free 可分配、reserved 经 Direct Map 可达但不再分配；备选“单表”让两类消费语义混在一起 | 无 | PASS |
| P-4 来源记录 | [SourceRecord](os/libs/minix-boot/src/memmap_source.rs)、[audit_source_coverage](os/libs/minix-boot/src/memmap_source.rs) | 无直接 C 类型；C 的 `memmap[]` 只有区间 | [ARCH] | 每个投影字节有来源；备选“只留区间”使失败无法解释 | 无 | PASS |
| P-5 BootStorage | [BootStorage](os/libs/minix-boot/src/boot_storage.rs) | `minix3/minix/kernel/arch/i386/pre_init.c` 的分散暂存与 `kinfo_t` | [ARCH] | 单所有者 + 提交位，二次 fill 运行期拒绝；备选“分散全局”无法检查提交顺序 | 无 | PASS |
| P-6 五条取件链收敛 | [FileLoader](os/boot-shim/src/loader.rs)、[run_self_boot](os/kernel-image/src/bootface_common.rs)、[BootReport](os/libs/minix-boot/src/boot_storage.rs) | `minix3/minix/kernel/arch/i386/pre_init.c:get_parameters`、`minix3/minix/kernel/arch/earm/pre_init.c:get_parameters` | [ARCH] | 差异在取件来源，不在载荷形状；备选“每条链各写一套载荷”会导致形状漂移 | 无 | PASS |
| P-6-A FileBytes | [FileBytes](os/boot-shim/src/loader.rs) | 无 C 对应；C 由 loader 内存直接给内核 | 保留 | 显式区分借用/自有；备选 `Cow` 会让 U-Boot 借用通路被静默堆拷贝，故否 | F-a7e8dcc1f1a1 已由作者豁免，本轮不重报 | PASS |
| P-6-B Virtual tag | [AddressDomain](os/libs/minix-boot/src/memmap_source.rs)、[WireSourceRecord](os/libs/minix-boot/src/handoff_v1.rs) | 无 C 对应；C 无 wire 域标签 | [ARCH] | 保留 tag 1 为已知保留域，普通来源记录被来源门拒绝；备选“当未知 tag”会改变 v1 接受集 | F-c94f91ec00f1 已由作者豁免，本轮不重报 | PASS |
| P-7 GET_KINFO 收窄 | [KinfoStruct](os/libs/minix-types/src/types/kinfo.rs)、[getinfo_kinfo](os/kernel/src/misc.rs) | `minix3/minix/include/minix/param.h:kinfo_t`；`minix3/minix/kernel/system/do_getinfo.c` | [ARCH] | 只留五个有读者的字段与 4 B 对齐填充；备选“整结构拷贝”会暴露进程内布局 | 无 | PASS |
| P-8 参数表规约化 | [normalize_param_buf](os/libs/minix-boot/src/boot_params.rs)、[ParamStats](os/libs/minix-boot/src/boot_params.rs) | `minix3/minix/kernel/arch/i386/pre_init.c:mb_set_param` | [ARCH] | UEFI 与 DTB 共用分词/拒绝/整条丢弃规则；备选“照 C 边写边删”保留重复键分裂 | 无 | PASS |

**SUBTRACTION-TABLE**

| 新增项 | 实现/调用点 | 封住的非法态/消除的重复 | 教学概念账 | verdict |
|---|---|---|---|---|
| BootStorage | [BootStorage](os/libs/minix-boot/src/boot_storage.rs)；`run_self_boot`、`prepare_boot`、`prepare_and_enter_kernel_image` | 二次 fill、半提交前缀 | 单所有者 + 提交位 | PASS |
| BootReport | [BootReport](os/libs/minix-boot/src/boot_storage.rs)；`KernelInfo.report`、`arch_boot_finish`、`run_self_boot` | 借用视图被提升为 `'static` | 借用视图与所有者分离 | PASS |
| BootHandoffV1/Wire* | [BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs)、[WireSourceRecord](os/libs/minix-boot/src/handoff_v1.rs)；writer/reader | 指针跨镜像、宽度漂移 | 固定宽度 wire + 布局守卫 | PASS |
| SourceRecord 族 | [SourceRecord](os/libs/minix-boot/src/memmap_source.rs)、[SourceRange](os/libs/minix-boot/src/memmap_source.rs)、[SourceKind](os/libs/minix-boot/src/memmap_source.rs)、[SourceOrigin](os/libs/minix-boot/src/memmap_source.rs) | 投影字节无来源 | 来源记录与投影分离 | PASS |
| RamAuthority | [RamAuthority](os/libs/minix-boot/src/memmap_source.rs)；`KernelInfo.authority`、`validate_requiring_sources` | 输入 tag 冒充 RAM 权威（作者已豁免域形状争议，保留本行） | 权威域与来源域分开 | PASS |
| FileBytes | [FileBytes](os/boot-shim/src/loader.rs)；`FileLoader::read` | U-Boot 借用被静默堆拷贝（作者已豁免与 `Cow` 同构争议，保留本行） | 字节所有权显式化 | PASS |
| FileLoader | [FileLoader](os/boot-shim/src/loader.rs)；UEFI×2、U-Boot shim、MockLoader | 两条 loader 逻辑漂移 | 取件边界唯一 | PASS |
| ValidatedKernelImage | [KernelImage::validate](os/boot-shim/src/loader.rs)、`load_segments_into_phys_memory` | 未校验镜像进物理装载 | 类型态即证据 | PASS |
| MapCounts | [MapCounts](os/libs/minix-boot/src/boot_storage.rs)；`fill_map_tables` | 两个 count 位置互换 | 命名成对值 | PASS |
| PlacementPool | [PlacementPool](os/kernel-image/src/bootface_common.rs)；`place_modules` | name pool / bump 边界互换 | 命名角色 | PASS |
| KinfoStruct | [KinfoStruct](os/libs/minix-types/src/types/kinfo.rs)；`getinfo_kinfo` | C 整结构布局暴露 | 有读者的收窄载荷 | PASS |
| ParamStats | [ParamStats](os/libs/minix-boot/src/boot_params.rs)；`normalize_param_buf` | 半记录、重复键、静默截断 | 整条记录容量门 | PASS |

**CE-08 test 表**

| test | mechanism | assertion | mutation | verdict |
|---|---|---|---|---|
| `test_kinfo_layout_frozen` | GET_KINFO 32 B 布局 | size/offset 精确冻结 | 交换字段或改 padding | PASS |
| `wire_tag_constants_are_pinned` / `every_source_kind_and_origin_round_trips` | wire tag 身份 | 每个 kind/origin 往返 | 两个 kind 共用一个 tag | PASS |
| `test_validate_requiring_sources_rejects_records_from_the_other_input` | 权威过滤 | 另一输入的记录不能结掉本权威 | 删 filter 改传 `None` | PASS |
| `test_validate_requiring_sources_accepts_adjacent_memmap_union` | 内核跨度覆盖 | 相邻 `/memory` 节点的并集可覆盖 | 改成单节点判断 | PASS |
| `fill_modules_twice_is_refused` / `fill_map_tables_twice_is_refused` | one-shot fill | 第二次 fill panic | 删 Option 提交位 | PASS |
| `source_audit_does_not_widen_a_firmware_prefix_record` | 审计与投影同一取整 | 前缀记录不放大，缺口报错 | 所有记录统一向外取整 | PASS |
| `drops_tail_records_whole_at_capacity` | 参数容量门 | 首个不装下的记录之后整条丢弃 | 只跳过那一条继续写 | PASS |
| `gated_loader_runs_gate_before_any_segment_write` | loader 门序 | gate 看到目标页仍为哨兵 | 把 gate 移到拷贝之后 | PASS |
| `test_load_boot_modules_loads_all_in_contract_order` | 模块顺序与落点 | 名称顺序、字节落在 `start` | 交换 `MODULE_NAMES` 或零长度拷贝 | PASS |

SUBAGENT WORK END
