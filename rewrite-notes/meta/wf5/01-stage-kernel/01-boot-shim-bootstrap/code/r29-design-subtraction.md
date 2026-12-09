<!-- wf5 {"body_sha": "f8c9d1a0416fcf11299782cc59541a39bb5ba3b4060d0f6598c8960d03a6d143", "commit": "23d7617b0803b80d83b0fade7831d24bfda6a6df", "dispatch": "ses_wf501bootcode29design080e79b5b67d", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r29-15c0fe0c/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r29-15c0fe0c/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r29", "rules": "f96673e6b57d2938", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §Ch1. 核心抽象 — `KernelInfo` 与 `BootReport` 各自重复九个字段（memmap/reserved_regions/source_records/boot_modules/platform_sources/param_buf/kern_virt_base/kern_phys_base/kern_size），`as_report()` 再做一次逐字段投影；收成 `KernelInfo { report: BootReport<'static>, authority: RamAuthority }` 后发送侧仍只构造 `BootReport`（权威仍只在接收侧绑定），`as_report()` 退化为一次复制，九个字段只有一份定义，字段集合、生命周期与权威分离的语义覆盖不减。 — 最小修法：把 `KernelInfo` 的九个字段换成一个 `report` 字段（加 `Deref<Target = BootReport>` 或访问器保持读取点），改写 `as_report()` 与各构造点。 — 依据: §01-design.v4, §Ch1. 核心抽象
- [P2] §Ch2. 四条不变量 — `ValidationLevel::Standard` 只被 `KernelInfo::validate` 使用、后者只被宿主测试调用（生产零消费者），且 `requires_kernel_span_coverage()` 与 `is_strict()` 是同一个 `matches!(self, Strict)` 判据；删掉 `Standard` 与 `validate()` 后，纯布局测试改用 `as_report().validate_before_tables()`，来源测试改用自带匹配权威的 `validate_requiring_sources()`，并删 `requires_kernel_span_coverage` 统一调 `is_strict`，生产语义零变化，宽松审计仍由 BeforeTables 在直核通路覆盖、严格审计仍由 Strict 覆盖。 — 最小修法：枚举收成 `BeforeTables` 与 `Strict`，删两个冗余入口/谓词并改测试调用。 — 依据: §01-design.v4, §Ch2. 四条不变量

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OPEN — 依据: §01-design.v4, §Ch1. 核心抽象
- §Ch2. 四条不变量 OPEN — 依据: §01-design.v4, §Ch2. 四条不变量
- §Ch3. 决策清单 OK — fact:fact#F3, fact:fact#F5, body-ch12:§2.2
- §Ch4. 衔接声明 OK — fact:pre, body-ch12:§2.0
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS，按 U-Boot 交接序列交付"

## Probes
- 删法: §Ch1. 核心抽象 第 3 项与 §Ch2 D-I4：KernelInfo 的九个重复字段收成 report 加 authority，ValidationLevel::Standard 与重复谓词一并删除；合计约减一个结构体定义、一次逐字段投影、一个枚举变体。
- CE-01: PASS — evidence: 表：failures 为空，warnings 只列 CE-02/CE-05/CE-06/CE-08（代码集 9 个 os/**/*.rs 文件）。
- 回读: handoff_v1 的布局守卫、kernel_info 的 D-I1 到 D-I4 审计分支、bootface_common 的发送门与 lib.rs 的三处接收门逐条对照，未发现事实出入。
- 结构判定: Ch4 的 01/02 分界与 main.c/pre_init.c 的调用顺序、head.S 的栈切换一致。

SUBAGENT WORK END
