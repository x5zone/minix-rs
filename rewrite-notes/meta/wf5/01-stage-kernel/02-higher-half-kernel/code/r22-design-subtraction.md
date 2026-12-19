<!-- wf5 {"body_sha": "643dc8e220ce5a2c739ab52b200749cb20a649d569af42bc09f2eaa10d7b4604", "commit": "b48a425dfcf9b617b1c733b4b8b1b043c8c76af1", "dispatch": "ses_wf502highecode22design935b3ba1473a", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r22-6ec88d25/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r22-6ec88d25/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r22", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: fact:fact#F1, fact:fact#F3, body-ch12:§1.2, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch1. 核心抽象 OK — 依据: fact:fact#F3, body-ch12:§1.1
- §Ch2. 四条不变量 RESOLVED — F-60c2b805e32f — "[ARCH: Step 1 supervisor-only、仅设备窗口 DEVICE；不继承 C 的 USER/PWT/PCD]"
- §Ch3. 决策清单 OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.3
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, body-ch12:§2.3, body-ch12:§2.5

## Probes
- CE-01: PASS — evidence: 表：failures=[]，freeze_failures=[]（代码集 12 个 os/**/*.rs 文件）
- 删法: §Ch2 窗口校验段的“窗口校验不再保留 CheckedWindows token”半句：删后只留“build_bootstrap_root_and_enable 首句 check、随后读 as_slice、三个调用点各传平台上限”，语义覆盖不减（token 已不存在，旧名对读者是零信息）。

SUBAGENT WORK END
