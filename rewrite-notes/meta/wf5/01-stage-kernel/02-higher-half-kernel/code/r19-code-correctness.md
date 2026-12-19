<!-- wf5 {"body_sha": "ffdbd3c45e83c59e560173ea21e6ada586a61bbdf54a842c3a1ca06c209fcaf2", "commit": "daa68a2712b2a7cf2d6fbed2599dfe703d827376", "dispatch": "ses_wf502highecode19codec3f7b2151ea2c", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r19-cc5bb808/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r19-cc5bb808/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r19", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）
反例: os/kernel/src/boot_alloc.rs:BootAlloc::alloc — 跨镜像载荷把 next 改到 end 之外时，alloc 重建 BumpRegion 后先 is_consistent 失败并返回 AllocationFailed，不执行页清零的 unsafe 写，游标也不推进（test_alloc_fails_closed_on_corrupted_cursor 钉住）。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§1.1
- §Ch2. 四条不变量 OK — fact:fact#F1, fact:fact#F3, body-ch12:§1.2, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F1, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.3
- §Ch4. 衔接声明 OK — body-ch12:§1.3, body-ch12:§2.8

## Probes
CE-01: PASS — evidence: 表：代码集 13 个 os/**/*.rs 文件；failures 空、freeze_failures 空（warnings CE-02/CE-05/CE-06/CE-08 是语义判断项，表未判 FAIL）
结构判定: Ch1–Ch4 齐全；J1–J4 判据指向 L3c/L4/L5/L7/L9/L10 与 Step1–Step3，均可在 check-layout.sh 与 os/kernel/src/lib.rs 定位。
回读: 本机 os/target 三份 release/kernel 的 PT_LOAD 实测跨距均为 0x400000、组内 vaddr−paddr 一致、kernel_boot_stack_top == __bss_end，与 J1/J2 的判据一致。

SUBAGENT WORK END
