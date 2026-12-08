<!-- wf5 {"body_sha": "29c529e5207a4550647c877cd9de3c56978d7dcdec97903d417e93272b96d7af", "commit": "16aaa1bc8d08326bc661b4cb1c5de771ad8006ac", "dispatch": "ses_wf501bootcode23design313843ecdf25", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r23-b5cd3700/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r23-b5cd3700/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r23", "rules": "f96673e6b57d2938", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §Ch1. 核心抽象 — memmap 的 `[ARCH]` 只记了 C 的 kernel/module 裁剪，漏了 C `add_memmap` 的 4 GiB 截断（`LIMIT 0xFFFFF000`，`pg_utils.c`）；Rust 的 `push_span` 与 UEFI 分类保留 >4 GiB RAM，这是可观察的 memmap 内容差异，设计/代码的 `[ARCH]` 都没有覆盖 — 最小修法：在 Ch1 内存表条目与 D-I2 的“与 C 一致”句补 `[ARCH: C 的 add_memmap 在 4 GiB 处截断；Rust 64 位目标保留完整物理 RAM]`，并在 `memmap_source.rs` 的 `push_span`/`DtbMemoryMap` 文档与 `kernel_info.rs` 的 memmap 注释镜像同一句 — 依据: fact:fact#F5, §Ch2. 四条不变量
- [P2] §Ch2. 四条不变量 — D-I4 只列 before-tables/strict 两档校验，代码另有 `ValidationLevel::Standard` + `KernelInfo::validate`（仅 `kernel_info.rs` 自己的单测调用；生产接收面走 `validate_requiring_sources`，直核面走 `validate_before_tables`，QEMU 测试内核直接 `arch_boot_impl`），是第三档无生产消费者的薄入口 — 最小修法：删 `KernelInfo::validate` 与 `Standard` 变体，单测改走 `self.as_report().validate_before_tables()` 或 strict 入口，`validate_view` 与全部生产门不变；同步修正 `KernelInfo.source_records` 文档里“test kernels use the lenient gate”的说法 — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch1. 核心抽象 OPEN — 依据: fact:fact#F5, §Ch2. 四条不变量
- §Ch1. 核心抽象 RESOLVED — F-b52022fd3260 — "两者共用的校验体收 `&BootReport<'_>`；`KernelInfo::as_report()` 做一次逐字段借用"
- §Ch2. 四条不变量 OPEN — 依据: §Ch1. 核心抽象
- §Ch3. 决策清单 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS，按 U-Boot 交接序列交付"

## Probes
- CE-01: PASS — evidence: 表：failures 为空，warnings 为 CE-02/05/06/08 报告项，无 FAIL
- 删法: §Ch2 D-I4 — KernelInfo::validate/ValidationLevel::Standard 只有 kernel_info.rs 自己的单测调用，删掉后单测改走 as_report().validate_before_tables() 或 strict 入口，共享 validate_view 与全部生产门不变
- 可删句: §Ch3 P-5 / §Ch2 D-I2 — BootStorage 的 Default impl 与 SourceRange::len 全仓无调用，清理时删除即可，不影响语义
- 范围: 设计 49 行逐节读完；9 个代码文件全读；对照 C main.c/pre_init.c/pg_utils.c、fact#F1–F5、body §1–§2；未读历史评审报告，未用 git 历史
- 结构判定: Ch1 三份数据与代码 KernelInfo/BootReport/BootHandoffV1 一一对应；Ch2 四条不变量均有单点落点；Ch3 八条决策的落点全部命中；未发现单实现 + 单导入者的 trait，FileLoader 有 UEFI/U-Boot 两个真实实现

SUBAGENT WORK END
