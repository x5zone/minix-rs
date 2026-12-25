<!-- wf5 {"body_sha": "df4bbe33deda5a24b1f459aba86b20ac1d6801f5c342feead9d46bbe7c0b57b4", "commit": "47631b6ebc52d27e8075d641005f3688da72f3fe", "dispatch": "ses_wf502highecode70codeccdc9645c2691", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r70-75cf94dd/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r70-75cf94dd/inputs/body-ch12-6b123ce0.md": 1.0}, "role": "code-correctness", "round": "r70", "rules": "bd09d2a4b7ff84ca", "unit": "code", "upstream": {"body-ch12": "6b123ce08d0fdcdd5e581d07551e318c6b40f058a0bc995a1758b8a055275225", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）
反例: os/kernel-image/src/gates.rs:span_overlaps + module_dest_ok — 取 dest=u64::MAX-0x10、pages=1，dest+len 溢出由 checked_add 直接拒绝、span_overlaps 溢出也保守判重叠；取 pages=u64::MAX 则由 checked_mul 拒绝，内核镜像区间检查无法被绕过。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§1.1, body-ch12:§2.1, body-ch12:§2.3, body-ch12:§2.5
- §Ch1. 核心抽象 OK — 对照: §Ch2. 四条不变量, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 对照: fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.3, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 对照: fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.3, body-ch12:§2.5, §Ch2. 四条不变量
- §Ch4. 衔接声明 OK — 对照: body-ch12:§2.2A 两段式布局：unpaged 段与高半段, body-ch12:§2.5, §Ch2. 四条不变量, fact:fact#F3

## Probes
- 反例: os/kernel-image/src/gates.rs:span_overlaps + module_dest_ok — dest=u64::MAX-0x10/pages=1 的加法溢出与 pages=u64::MAX 的乘法溢出均被拒绝，模块落点无法绕过内核区间检查；span_overlaps 对 len=0 或 lo>=hi 返回假、溢出返回真。
- 回读: 逐条核对 design v4 对 os/kernel-image（.ld/check-layout/build.rs/bootface*/gates/main）、os/kernel/{boot_alloc,lib,higher_half/riscv64}、paging_ext、kernel_info、minix-elf 的符号名、常量值、测试名与 C 锚点，未发现设计-代码不一致。
- 安全前提: 核查 bootface_common::place_modules/table_magic_ok、arch_boot_resume_v1、store_kernel_info/land_and_store 的 unsafe 块，指针/长度/对齐/别名前提均有对应守卫或调用方契约，未发现可构造的越界或别名反例。
- CE-01: PASS — evidence: 表：failures=[]；warnings=[CE-02, CE-05, CE-06, CE-08]

SUBAGENT WORK END
