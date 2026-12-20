<!-- wf5 {"body_sha": "8a29f38a20e7762b4bba9e4422e90ff339b532d99f4fa0f800cb9efec37b68da", "commit": "c011a41566616a2e348f8a46dd578b630e54f53c", "dispatch": "ses_wf502highecode27codec772eda4e93d5", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r27-234da35c/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r27-234da35c/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r27", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.8
- §Ch1. 核心抽象 OK — §02-design.v4, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — §02-design.v4, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — §02-design.v4, fact:fact#F1, fact:fact#F4, body-ch12:§2.2A, body-ch12:§2.3
- §Ch4. 衔接声明 OK — §02-design.v4, body-ch12:§1.3, body-ch12:§2.8

## Probes
CE-01: PASS — evidence: 表：failures: []；freeze_failures: []；warnings 不含 CE-01（代码集 12 个 os/**/*.rs 文件）
反例: §Ch2. 四条不变量 J2：怀疑 bootface_common::KERN_SIZE 只是上界、与实测跨距可能不等；check-layout.sh L9 对三架构做实测跨距与 KERN_SIZE 的精确相等比较，三份 .ld 又都以 ALIGN(0x200000) 收口到同一 __image_end，未找到不等的反例。
CE 警告: 表内 warnings 为 CE-02/CE-05/CE-06/CE-08（非 failures）；CE-05/CE-06/CE-08 属 design-review 的语义轴，本角色不重复判定。

SUBAGENT WORK END
