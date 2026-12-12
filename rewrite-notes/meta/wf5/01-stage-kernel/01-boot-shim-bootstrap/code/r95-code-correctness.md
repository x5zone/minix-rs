<!-- wf5 {"body_sha": "9553d3a883aa0e3c3aab600f55b2f43b00a49033199e66107c24d198b5760f55", "commit": "7525e2d7047f4e5f4b9e017fb19b5fafc8a6cf20", "dispatch": "ses_wf501bootcode95codec696d50d4b15d", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r95-ce2cde8d/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r95-ce2cde8d/inputs/body-ch12-ffb20015.md": 1.0}, "role": "code-correctness", "round": "r95", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "ffb2001595ae187ca42afe35be4ef8b3af6038989db57bf5134cdb2295a31f3c", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）
反例: os/boot-shim/src/loader.rs:load_segments_into_phys_memory — 试图构造「段 0 已经写入、段 1 在 segment_spans 以 paddr+memsz 溢出返回 Err」的半加载反例；compute_kernel_layout 已在入段表前对同一端点做 checked_add 拒绝，ValidatedKernelImage 只能由该产物生成，因此任何 Err 都发生在首字节写入之前，半加载反例不成立。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F5, body-ch12:§1.2
- §Ch1. 核心抽象 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量, fact:fact#F1, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, fact:fact#F2, fact:fact#F5, body-ch12:§1.2
- §Ch3. 决策清单 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, fact:fact#F1, fact:fact#F4, fact:fact#F5, body-ch12:§2.2
- §Ch4. 衔接声明 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, §Ch2. 四条不变量, fact:pre, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：代码集 9 个 os/**/*.rs 文件；"failures": []；"freeze_failures": []
- 反例: os/libs/minix-boot/src/boot_storage.rs:BootStorage::fill_map_tables — 试图用超过 WIRE_MEMMAP_CAP(128) 的直核 memmap 触发越界提交；run_self_boot 的输入来自 DtbMapOwned（DTB_MEMMAP_MAX = 8），越界不可达，fill 内两条计数断言又封闭了任意伪计数，反例不成立。
- 回读: §Ch2 D-I2 的取整契约与 memmap_source.rs 逐条对上——declared_page_range 向外取整到页、push_span 对 /memory 内向取整、records_cover_mixed 对 FirmwarePrefix 用原幅而对其余保留向外取整。
- 未读懂处: 无；D-I2 的「reserved 逐段带 SourceRecord」按 audit 的覆盖判据读，不与「一条记录恰配一段」混同。
- 可删句: 无（未发现只重复判据、不承载新约束的句子）。
- 结构判定: 五位置与 scoped 符号的落点一一对应；未发现跨位置错挂或设计条目落空。
- 范围疑问: memmap_source.rs:DtbMemoryMap::collect_owned 不在本篇符号表——固件前缀先进入 reserved，随后 carve_free 只裁 free；落在 [DRAM_BASE, fw_end) 内的 MRB 条目仍会随前缀留在 reserved（该表语义是「可经 Direct Map 访问」），与本文件「MRB 两表皆不入」的注释措辞不一致，建议后续认领 collector 的篇目核对。

SUBAGENT WORK END
