<!-- wf5 {"body_sha": "887b88af3e12fa0ca0a5b9d2c3544c38a6be0b9bd910f151f035e5ff0595eca1", "commit": "7790315ad165606b6d005c7072e48308aa4106dc", "dispatch": "ses_wf501bootcode02design79cc9519a218", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kerninfo.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r02-22ec950d/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r02-22ec950d/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r02", "rules": "266009b39ee5e73e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch1. 核心抽象 RESOLVED — F-62a00e043d7b — "`memmap` 与 `reserved_regions` 两张表，加来源记录"
- §Ch1. 核心抽象 RESOLVED — F-8681a7b8a2e9 — "Rust 按腿保留或标记，消费者各自扣除"
- §Ch2. 四条不变量 RESOLVED — F-e84e6e9acd51 — "每族 `fill_*` 只接受一次调用"
- §Ch3. 决策清单 RESOLVED — F-29157ef89438 — "handoff_v1.rs:struct BootHandoffV1"
- §Ch3. 决策清单 RESOLVED — F-7105896f5ca7 — "文件路径共用 `FileLoader`，直核路径共用 `run_self_boot`"
- §Ch3. 决策清单 RESOLVED — F-841d3eb9fa61 — "GET_KINFO 载荷收窄为五个 used 字段 + 两个 C 布局占位"
- §Ch4. 接缝声明 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象

## Probes
- 删法: §Ch3. 决策清单：P-1 的 wire 字段已直接是 u64，P-6 的 FileLoader 有两个行为不同的实现，本轮没有可整块删除的单实现 trait 或无调用点薄包装。
- CE-01: PASS — evidence: 表：failures=[]、freeze_failures=[]，warnings=[CE-02, CE-05, CE-06, CE-08]（均非 CE-01）
- 回读: 6 条旧 finding 均在当前代码中找到修复形态：裸 u64 字段、DtbMapOwned 直构、无 gated 薄包装、自由函数构建器、memmap 字段的 [ARCH] 注释、Option 提交位；逐字引文均取自设计对应节且在该节内唯一。
- 核对范围: 必读 21 份全部读完；另按 grep 核实 kernel/src/lib.rs 的 kmain 终点门与 Ch4 的 prepare_and_enter_kernel_image/pair_and_classify/cross_validate_config_dtb/assert_bootstrap_outside_memmap/enter_kernel_image_v1 落点，未发现设计-代码偏离。

SUBAGENT WORK END
