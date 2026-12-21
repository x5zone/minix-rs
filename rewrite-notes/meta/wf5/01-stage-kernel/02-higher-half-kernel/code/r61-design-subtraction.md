<!-- wf5 {"body_sha": "167458af51c8460c9384651101af6384fdaae2db29178dddb07a994889033efd", "commit": "9c748492096a93b2f7e964abc51946bfbeb6e7d8", "dispatch": "ses_wf502highecode61design880b3d33157d", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r61-9ddc806d/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r61-9ddc806d/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r61", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch4. 衔接声明 — Ch4 说「半开区间相交判据统一为 span_overlaps，模块源/落点与两个自举保留区共用」，但代码里模块源只经单行转发 module_source_overlaps_kernel，模块落点 module_dest_ok 自算 checked 跨度而不调 span_overlaps；同族已核层次与终态：module_gate 的 bump 相交直接调 span_overlaps（保留）、两个自举保留区 DTB/BootFileTable 直接调 span_overlaps（保留）、boot_alloc 六个单例转发与 KernelInfo::kern_stack_top 各有唯一所有者（保留）。 — 删掉 module_source_overlaps_kernel，唯一调用点直接写 span_overlaps(entry.phys_addr, entry.len, pool.kern.start().0, pool.kern.end().0)；若落点也要统一，module_dest_ok 先做 checked_mul/checked_add 再调 span_overlaps（溢出时两者都拒绝），否则把 Ch4 收窄为「模块源与两个自举保留区共用」。 — 依据: §02-design.v4
- [P3] §Ch3. 决策清单 — M-2 记「x86_64 首段 VMA 含物理基址，aarch64/riscv64 不含」，但 aarch64.ld 头注写「与 x86_64 的唯一实质差异是物理基址」，riscv64.ld 头注又把 VMA convention 列为与 aarch64 的差异（两者同为 virt 约定，check-layout 也这样分组）。 — 两份 .ld 头注按 M-2 的同一口径改写（差异是基址常量、VMA 约定、收段/丢弃清单与 OUTPUT_ARCH），不改语义。 — 依据: §02-design.v4

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — §02-design.v4, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — §02-design.v4, body-ch12:§2.4, body-ch12:§2.5, fact:fact#F3
- §Ch3. 决策清单 OK — §02-design.v4, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.3
- §Ch4. 衔接声明 OK — §02-design.v4, body-ch12:§2.5

## Probes
- CE-01: PASS — evidence: 表：failures 为空、freeze_failures 为空，warnings 只有 CE-02/CE-05/CE-06/CE-08，不含 CE-01
- 删法: §Ch4 kernel_image_gates::module_source_overlaps_kernel 是 span_overlaps 的单行转发，删除后唯一调用点直接写 span_overlaps，语义不变。
- 教学概念账: PageSize（封住非页大小，保留）、PageSupport（size 加 supported；改成 Option 会丢掉 unsupported 时的 size，保留）、BootPageSupport（把快照绑到 A::Paging，保留）、PlacementPool/SelfBootParams/ModuleCandidate（参数捆绑，各有防换位理由，保留）；没有发现能用既有概念表达却引入新词的项。
- 减法棘轮: 按当前代码集清点的抽象为 PageSize、PageSupport、BootPageSupport、HugePages、HigherHalf、BootWindows、BootAlloc、PlacementPool、SelfBootParams 九项；wf5 没有可读的 SUBTRACTION-TABLE 实物（元数据目录禁读），CE-06 机械层为 REPORT 非 FAIL，未发现占位行。
- 结构判定: HugePages 有 x86_64/arm64/riscv64/Mock 四个实现，HigherHalf 有三个生产实现加 Mock；本单元没有单实现单导入者的 trait，CE-06 不独判 FAIL。
- 转发家族: 除 module_source_overlaps_kernel 外，代码集里的薄层都有唯一所有者或类型理由：boot_alloc 六个单例转发（静态实例是唯一所有者）、KernelInfo::kern_stack_top（M-4 要求与预检共用 derive_kern_stack_top）、segment_iter（主 API，SegmentIter::new 仅此一处调用）、PageSize::try_from_usize（两处调用，省去 u64 转换）、fdt_table_pa/table_magic_ok（单调用点但承担属性名与 unsafe 读）；没有第二处可删。
- 回读: M-11 的两条 [ARCH] 在 02-design.v4 与 os/kernel/src/lib.rs 的 arch_boot_impl 都在；body-ch12 §2.4 只写了「恒等映射不置 USER」并把完整对照指到未写的 §4.3，文档一侧本轮无法判三处一致。
- 范围疑问: lib.rs 里的 [ARCH: kernel-text-rx]、[ARCH: mmio-device]、[ARCH: gate-semantics] 不在 02-design.v4；若 kernel-text-rx 属于本篇的运行期映射，需要补一条设计口径，否则应指到所属篇目的决策记录。

SUBAGENT WORK END
