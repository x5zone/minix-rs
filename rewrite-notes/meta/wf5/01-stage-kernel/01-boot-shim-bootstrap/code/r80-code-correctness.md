<!-- wf5 {"body_sha": "a95c6851fa979932e3bb9b0fbe597f5ef45925c1edc9eefb5615c1bd743c6ab6", "commit": "0e6f859445b6146628d854203de3c209509d3604", "dispatch": "ses_wf501bootcode80codecd878a341e186", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r80-2e31fb1b/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r80-2e31fb1b/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r80", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch1. 核心抽象 — `run_self_boot` 第一次 `from_raw_parts(dtb_pa, 40)` 的 SAFETY 称 `dtb_bounded` 已证明头部在 DRAM 内，但该谓词只证明 `dtb_pa >= dram_base`、末端低于 4 GiB 身份窗口且不与内核镜像重叠；固件传入落在窗口内却不在实际 DRAM 的地址（如 QEMU virt riscv64 128 MiB RAM 下的 `0x9000_0000`）时谓词为真，构造 40 字节切片即违反有效性前提（早期启动无 trap 处理，读到未映射物理区会挂死）。 — 最小修法：把 SAFETY 改成「DTB 指针由固件启动契约提供、位于身份映射 RAM；`dtb_bounded` 另证其高于 `dram_base`、低于 4 GiB 且不与内核镜像重叠」，或给 `SelfBootParams` 增加 DRAM 上界并纳入 `dtb_bounded`。 — 依据: §Ch1. 核心抽象, §Ch4. 衔接声明

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 fact:fact#F1, fact:fact#F5, body-ch12:§1.2：三份接收对象、发送侧内存记账与四条不变量的描述与 C 及正文一致；唯一问题记在 §Ch1. 核心抽象。
- §Ch1. 核心抽象 OPEN — 依据: §Ch1. 核心抽象, §Ch4. 衔接声明
- §Ch2. 四条不变量 OK — 对照 fact:fact#F2, body-ch12:§1.2：D-I1 的布局守卫与 plain round-trip 测试、D-I2 的审计取整、D-I3 的 fill_* 一次性提交、D-I4 的各校验入口在代码里均有落点。
- §Ch3. 决策清单 OK — 对照 §01-design.v4, body-ch12:§2.2：P-1..P-8 的落点符号逐一在代码中找到（handoff 常量、RamAuthority、fill_map_tables、SourceRecord、BootStorage、FileLoader/run_self_boot/BootReport、FileBytes、AddressDomain、KinfoStruct、normalize_param_buf）。
- §Ch4. 衔接声明 OK — 对照 fact:pre, body-ch12:§1.0：loader 只复制段体（load_segments_into_phys_memory 不写页表），run_self_boot 在 arch_boot 前跑 validate_requiring_sources，01/02 分工声明与代码一致。

## Probes
- CE-01: PASS — evidence: 表：failures=[]；warnings 仅 CE-02/CE-05/CE-06/CE-08，CE-01 不在其中。
- 反例: os/libs/minix-boot/src/memmap_source.rs:audit_source_coverage_for — 构造了固件前缀记录只盖半页、声明保留未对齐、以及 prefix 与声明保留相邻三种输入：records_cover_mixed 对 prefix 用原始区间、对声明用向外取整，结果分别正确拒绝、正确接受、正确链接，与 /memory 内向取整、声明外向取整的投影规则逐一吻合，未找到错误接受或错误拒绝。

SUBAGENT WORK END
