<!-- wf5 {"body_sha": "372d156f0e701d70ac1600b8475320e7dfadd6895b2e9329028f2da3cf2d87fc", "commit": "f5dc367a3d1fd96228c26d533d1398226f8d7221", "dispatch": "ses_wf501bootcode70codec58fac5d86dd8", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r70-02d44674/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r70-02d44674/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r70", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- （无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, fact:fact#F5：三件载荷的落点与代码一致（KernelInfo 九字段只存一份、report() 只收三标量、entry_point 不入载荷、BootHandoffV1 固定宽度），未发现偏离。
- §Ch1. 核心抽象 OK — 对照 §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量, body-ch12:§1.1：逐条核对 memmap/reserved 双表示、kern_virt_base/kern_phys_base/kern_size 三标量与 KernelInfo/BootReport/BootHandoffV1 三件，与 boot_storage.rs、handoff_v1.rs、kernel_info.rs 实现相符。
- §Ch2. 四条不变量 OK — 对照 §Ch1. 核心抽象, §Ch3. 决策清单, fact:fact#F5：D-I1 有布局守卫与 round-trip 守卫测试；D-I2 的取整规则与 records_cover_mixed/declared_page_range/push_span 一致，4 GiB 上与 C add_memmap 的差异按 [ARCH] 记录；D-I4 的五处校验时序在 arch_boot_finish/resume/ kmain 与 run_self_boot 中逐点对上。
- §Ch3. 决策清单 OK — 对照 §Ch1. 核心抽象, §Ch2. 四条不变量, fact:fact#F1：P-1..P-8 的当前落点均能在代码集找到对应符号，WIRE_MEMMAP_CAP=128/WIRE_RESERVED_CAP=256、RamAuthority 闭合枚举且无反向转换、fill_* 一次性提交、P-7 的 32 B 载荷与 P-8 的 normalize_param_buf 规则均与实现一致。
- §Ch4. 衔接声明 OK — 对照 §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量, fact:fact#F3：01/02 分工、pre_init 与 head.S 的边界、UEFI 发送面 EBS→config DTB 校验→bootstrap 边界→enter_kernel_image_v1、U-Boot shim 交付前 audit_source_coverage，以及 run_self_boot 的 halt 分支与 QEMU 可合成负例，与代码实现一致。

## Probes
- CE-01: PASS — evidence: 表：failures 为空（代码集 9 个 os/**/*.rs，仅 CE-02/CE-05/CE-06/CE-08 记为 warnings）
- 反例: 对 D-I3 试「暴露未提交前缀」：把 BootStorage::report 的 `unwrap_or(0)` 改成容量常量，empty_storage_exposes_no_tables 立即变红；对 D-I4 试「先分配再校验」：把 validate_requiring_sources 挪到 resume_boot_pt_alloc 之后，store_before_alloc_pin 的顺序断言会红，故两处不变量有真实护栏。
- 未读懂处: 无；§Ch4「六个 halt 臂」按「六条不可稳定合成 + qemu 三条可合成 + 其余兜底」读，run_self_boot 的 Fdt::new 失败臂落在「其余」内，不构成矛盾。
- 回读: 回读 handoff_v1 的 encode/decode 规范像检查、kernel_info 的 strict/lenient 分叉与 memmap_source 的分类型取整，再次核对后未发现契约缺口。
- 结构判定: 抽象—不变量—决策—衔接四段与代码落点一一对应，没有悬空的设计承诺，也没有只存在于设计的类型或字段。
- 范围疑问: 无越界；uefi_helpers/opensbi_helpers 只作 §Ch4 对照，未对其符号下判定。

SUBAGENT WORK END
