<!-- wf5 {"body_sha": "a4ccc71980689a6742ab18c09d8afa5af7109a48dc91f6f600eae7433d5993b9", "commit": "e542def0a48f6007c08e2a811c049cb3dc1653a5", "dispatch": "ses_wf501bootcode91design71c8b2f57f09", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r91-d1229204/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r91-d1229204/inputs/body-ch12-ffb20015.md": 1.0}, "role": "design-subtraction", "round": "r91", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "ffb2001595ae187ca42afe35be4ef8b3af6038989db57bf5134cdb2295a31f3c", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — §Ch1. 核心抽象, fact:fact#F5, body-ch12:§2.2
- §Ch2. 四条不变量 OK — §Ch2. 四条不变量, fact:fact#F2, fact:fact#F5, body-ch12:§1.2
- §Ch3. 决策清单 OK — §Ch3. 决策清单, fact:fact#F3, fact:fact#F4, body-ch12:§1.3
- §Ch4. 衔接声明 OK — §Ch4. 衔接声明, fact:fact#F3, fact:fact#F5, body-ch12:§2.1

## Probes
- CE-01: PASS — evidence: 表：failures=[]，代码集 9 个 os/**/*.rs，freeze_failures=[]
- 覆盖: 必读 20 份文件已全部读完；`boot_storage.rs` 第 690 行（测试模块收尾的 `}`，文件无尾随换行）为上一轮漏读的末行，本轮已补读，全文 1–690 覆盖完整。
- 删法: §Ch1. 核心抽象 — `KernelInfo` 是 `BootReport<'static>` 加 `RamAuthority` 的薄包装；删掉它只能把 authority 并入共享 `BootReport`（新增 `Option` 哨兵态）或退回两参数配对，前者引入非法态、后者削弱“投影与权威同体”，保留。
- 删法: §Ch3 P-4 — `SourceRecord.id` 与 `local_source` 在所有生产编码里同值（`push_source` 两者都取 `*n`，`ebs_map.rs` 两者都取 `index`）；本可合并为一个字段，但记录层文档把 72 B 布局与 v1 wire 显式冻结（要求 arena 压力与逐字段证明），本轮只记录、不提案。
- 删法: §Ch3 P-6 — `FileLoader` 是单 trait 双实现（UEFI 与 U-Boot shim，另有测试替身），没有可删的单实现转发层；`FileBytes` 由作者豁免（F-a7e8dcc1f1a1），且 `into_owned` 在 `uefi_helpers.rs` 有生产读者（此前“无调用点”的误判不成立）。
- 删法: §Ch3 P-5 — `BootStorage` 的五个 `fill_*` 是“写入即提交、二次 fill 拒绝”的单所有者接口；成员数组私有、`report()` 只读已提交前缀，没有可删的薄包装层。
- 删法: §Ch2 D-I2 — `audit_source_coverage` 是 `audit_source_coverage_for(..., None)` 的单行转发；生产 3 处（U-Boot shim、直核 bootface、内核宽松门）与测试多处都在调用它，删除只会把 `None` 扩散到每个调用点，保留。
- 核对: §Ch2 D-I2 — `audit_source_coverage_for` 的过滤参数类型是 `Option<InputObjectId>`，但严格门从 `KernelInfo.authority`（`RamAuthority`）经 `input_object()` 映射后传入；跨镜像面 `handoff_v1_read.rs` 只把信封 `ram_authority` 的 0/1 解成 `RamAuthority`，未知值拒绝。来源 tag 没有直接充当权威，D-I2 的“任何面上不能充当权威”成立，不另写 finding。
- 核对: §Ch2 D-I1 — `handoff_v1.rs` 的布局断言覆盖 128 B envelope 与 72 B record 的逐字段偏移，`di1_wire_plain_fixed_width_round_trip_guard` / `di1_full_handoff_frame_round_trip` 钉住标量/数组与分区偏移；与 D-I1 的“固定宽度、接收侧重建切片”一致。
- 核对: §Ch2 D-I3 — `BootStorage::fill_*` 的 `Option<len>` 提交位、二次 fill 断言、`report()` 读 `unwrap_or(0)` 前缀与 D-I3 一致；UEFI 分类器直写 wire、不经 `BootStorage` 的分工与代码注释一致。
- 核对: §Ch2 D-I4 — 直核发送面 `run_self_boot` 在 `arch_boot` 前跑 `report.validate_requiring_sources(RamAuthority::DTB)`；`arch_boot_finish` 在建表前跑 `validate_before_tables` + `check_boot_postconditions` 并做 authority 绑定；跨镜像面 `arch_boot_resume_v1` 在 `resume_boot_pt_alloc` 前跑严格校验；`kmain` 入口再跑一次。四个落点与 D-I4 的时序一致。
- 核对: §Ch1.1 / §Ch2 D-I2 — C 侧 `add_memmap` 的 `LIMIT 0xFFFFF000`、起点 `roundup`/长度 `rounddown`、`cut_memmap` 裁 kernel/modules、以及 `addr=0x1001,len=0x1000` 投影 `[0x2000,0x3000)` 的 ARCH 注记，均能在 `pg_utils.c` 与 `pre_init.c` 对上；Rust 的 `push_span` 内向取整与 `records_cover_mixed` 的外向内取整分工和 D-I2 一致。
- 核对: [ARCH] 三处一致 — 代码里的 `[ARCH: ...]` 注记（`FileLoader`、`run_self_boot`、`BootStorage`/`BootReport` 的 C 无对应类型与 memmap 注记、`BootHandoffV1`、`GET_KINFO` 收窄与 `ac_layout` 两条、`parameter-table`、`push_span`）在 P-1/P-5/P-6/P-7/P-8、Ch1.1 或 D-I2 都有同口径的设计侧对应，没有只在代码里标的偏离。
- 范围: 只判本篇 `01-code-scope.txt` 列出的 9 个文件中的 34 个符号；`KernelImage`/`ValidatedKernelImage`/`compute_kernel_layout`、`place_modules`、`misc.rs` 的 `trace`/`update`/`sprof` 各族等 scope 外符号未判。
- 结构判定: 五处设计位置逐条对上：§Ch1 的三份数据加一条衔接、§Ch2 的 D-I1–D-I4、§Ch3 的 P-1–P-8 落点、§Ch4 的 01/02 边界与 UEFI/U-Boot 发送面，均能在本单元代码集与 fact/body-ch12 里找到对应；没有发现可整块删除且语义覆盖不减的设计构件。

SUBAGENT WORK END
