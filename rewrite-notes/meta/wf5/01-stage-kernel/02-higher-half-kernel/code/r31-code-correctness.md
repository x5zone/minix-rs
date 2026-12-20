<!-- wf5 {"body_sha": "f071c8279c704b5041644ffd021b365ecc8e3bbd3167e32450a22a89c1927843", "commit": "b5aad1521884d44f71805c6075b834018b67abfc", "dispatch": "ses_wf502highecode31codec862a210910f1", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r31-80ef5be4/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r31-80ef5be4/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r31", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — §02-design.v4, body-ch12:§1
- §Ch2. 四条不变量 OK — §02-design.v4, fact:fact#F1, fact:fact#F3, body-ch12:§2.2A 两段式布局：unpaged 段与高半段, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — §02-design.v4, fact:fact#F1, fact:fact#F2, fact:fact#F4, body-ch12:§2.2
- §Ch4. 衔接声明 OK — §02-design.v4, §Ch1. 核心抽象, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs 文件；failures []；warnings [CE-02, CE-05, CE-06, CE-08]（无 CE-01）
- 反例: os/kernel/src/arch/riscv64/higher_half.rs:jump_to_kmain — 试图构造“direct 腿已在高半却仍走 delta 分支”的反例未成立：t3 是当前 PC、t4 是 kern_virt_base，镜像入口不低于 kern_virt_base，bltu 不成立时直接 jalr 到已解析的链接地址。
- 调用点核对: build_bootstrap_root_and_enable 在源码中有三处调用（v1 发送、direct-core、mock 构建器）加一处 mock 测试负控；§Ch2 的“三个调用点”与前三处一致。

SUBAGENT WORK END
