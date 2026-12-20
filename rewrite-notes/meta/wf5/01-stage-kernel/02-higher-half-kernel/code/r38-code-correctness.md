<!-- wf5 {"body_sha": "468ababd9444b1d1956123b3963f02250d5ce77c085574d32d4f46a35d25020a", "commit": "509e3a1add5de98f0a234df01feaa02cf9b78499", "dispatch": "ses_wf502highecode38codec9ecdad6a0364", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r38-3e718f23/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r38-3e718f23/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r38", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

（无）

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§2.3, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F1, fact:fact#F2, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.4
- §Ch4. 衔接声明 OK — §Ch2. 四条不变量, §Ch3. 决策清单, body-ch12:§1.3

## Probes

- 反例: §Ch2.J2（L7/L9） — 反例构造失败：三份产物 nm/readelf 显示 kernel_boot_stack_top == __bss_end，且末段跨度恰为 0x400000。
- 核对: §Ch2.J1（L4） — 三份产物每个 PT_LOAD 的 vaddr−paddr 全等（x86_64 一组，aarch64/riscv64 各一组），未找到平移不一致的段。
- 回读: kernel.lds 的 .unpaged_* 三段（无 AT）与五处 AT() 的平移分组，与 §2.1/§2.5 的推演一致。
- 结构判定: 设计 Ch1–Ch4 与代码及上游无矛盾；M-1..M-11 的当前落点均可在代码中定位。
- CE-01: PASS — evidence: 表：failures 为空，CE-01 未列于 warnings（CE-02/05/06/08 为 AI 判读项，归 design-review）。

SUBAGENT WORK END
