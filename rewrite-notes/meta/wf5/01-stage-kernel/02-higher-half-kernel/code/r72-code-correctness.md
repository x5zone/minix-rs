<!-- wf5 {"body_sha": "18630224f6bbcc13ee2ab7f9dc25f1f7ee864f4c7a2161d505f1cde727b61645", "commit": "85cb5bed88c77de329461b7fce0980f8e64b8110", "dispatch": "ses_wf502highecode72codec5efb9a92ace0", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r72-19311f06/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r72-19311f06/inputs/body-ch12-077d9adc.md": 1.0}, "role": "code-correctness", "round": "r72", "rules": "bd09d2a4b7ff84ca", "unit": "code", "upstream": {"body-ch12": "077d9adce7c1aba6efb168d022d9a9c9fc51005a1c43b6c22dffb94e59a5eefb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch2. 四条不变量, §Ch3. 决策清单, fact:fact#F1, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2
- §Ch1. 核心抽象 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F1, fact:fact#F3, body-ch12:§2.3, body-ch12:§2.5
- §Ch3. 决策清单 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F1, fact:fact#F2, fact:fact#F4, body-ch12:§2.2
- §Ch4. 衔接声明 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch3. 决策清单, body-ch12:§1.3, body-ch12:§2.8

## Probes
- CE-01: PASS — evidence: 表：failures=[]、freeze_failures=[]；代码集 12 个 os/**/*.rs 文件，warnings 仅 CE-02/CE-05/CE-06/CE-08（REPORT，非 FAIL）
- 反例: §Ch2 J2 / os/kernel-image/src/gates.rs:span_overlaps — 尝试用 pa=u64::MAX-0x10、len=0x100 构造 checked_add 溢出绕过，谓词保守返回 true，被 module_dest_ok 与 module_gate 拒绝，未找到放行反例
- 回读: §02-design.v4 全文与 18 个必读代码文件逐一对照，设计中的符号、常量与宿主测试名均在源码中命中；check-layout.sh 以 SKIP_BUILD=1 实测三架构 L0–L10 全 PASS
- 结构判定: §Ch1–§Ch4 与代码布局、映射、进入高半实现一致，未发现设计-代码偏离或违背 C 行为的反例

SUBAGENT WORK END
