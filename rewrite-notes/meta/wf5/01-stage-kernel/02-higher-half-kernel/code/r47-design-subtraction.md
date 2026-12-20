<!-- wf5 {"body_sha": "41956eb5bf54749d94b8e1e4e67a979fd4efeda2a35a88fc70c7546589c9eb8d", "commit": "b3d380ddde68525266acb21f722f463e6a771363", "dispatch": "ses_wf502highecode47designf21681e0bd04", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r47-5a1db738/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r47-5a1db738/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r47", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — Step 1 的 2 MiB 粒度在 os/kernel/src/lib.rs 里有四份独立写法（DEV_PIECE、PageSize::MIB_2、MMIO_BLOCK、Step 2c 的 2 << 20）：DEV_PIECE 与 map_huge 的页大小一旦分叉，恒等窗口要么留洞，要么在 map_huge 的对齐检查处 panic。 — 最小修法：把 DEV_PIECE 定义为 PageSize::MIB_2.bytes()（或加 const 断言钉住相等），并让 MMIO_BLOCK 与 Step 2c 的步进复用它。 — 依据: §02-design.v4

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, fact:fact#F3, body-ch12:§1.2
- §Ch1. 核心抽象 OK — 对照: §02-design.v4, body-ch12:§1
- §Ch2. 四条不变量 OK — 对照: §02-design.v4, fact:fact#F1, fact:fact#F3, body-ch12:§2.4
- §Ch3. 决策清单 OK — 对照: §02-design.v4, fact:fact#F1, fact:fact#F4
- §Ch4. 衔接声明 OK — 对照: §02-design.v4, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：failures: []（代码集 12 个 os/**/*.rs 文件；CE-01 不在 warnings）
- 删法: os/kernel/src/lib.rs:build_bootstrap_root_and_enable（配合 push_common_boot_windows）核对全族：device_windows 以两条通道进入同一次构建，窗口列表里由 push_device_windows 压一次，参数里再传一次 identity_device_windows；可删一条，让 builder 在 windows.check 前自行压入 device_windows、公共窗口函数去掉设备一节，三处调用点的窗口集合与 DEVICE 判定保持不变，语义覆盖不减。
- 对账: SUBTRACTION-TABLE 不在本轮输入（02-design.v4.md 无该节，CE-06 的实物属 design-review 报告）；我按 M-1..M-11 逐条核对抽象决策，每条都有理由与否决替代，未见漏记或占位。
- 三处一致: M-11 的 [ARCH] 在 design（Ch2 与 M-11）、正文 §4.3 与 code（lib.rs Step 1 两行）三处口径一致；未发现只在代码里标的 02 轴。
- 范围疑问: os/kernel/src/lib.rs:harden_kernel_text 带 [ARCH: kernel-text-rx]，但 meta/design 下没有任何设计文档、正文也没有该标记；若该轴归 02 则是三处一致缺口，若归后续篇目则本篇无责，请裁决归属。

SUBAGENT WORK END
