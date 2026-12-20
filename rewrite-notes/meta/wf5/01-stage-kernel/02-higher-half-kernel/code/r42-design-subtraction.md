<!-- wf5 {"body_sha": "f1324da941c352bf4a6b14a4b2ab617d6a37a85b221394eba1071fee4dd74093", "commit": "2b05b998fb2b1a4be52f1f82f32fb5fd4e184223", "dispatch": "ses_wf502highecode42design6e3500b3cba3", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r42-6dd0c9a3/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r42-6dd0c9a3/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r42", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch3. 决策清单 — M-10 把 `BootAlloc::init` 当作换手入口之一记录，但它只是 `resume(base, base, end)` 的单行转发（唯一生产调用者是 `init_boot_pt_alloc`，其余调用都在 `boot_alloc.rs` 自己的单元测试里）→ 删掉 `init`，让 `init_boot_pt_alloc` 直接调 `resume(base, base, end)`、测试同步改；`resume` 已包含 `BumpRegion::resumed(...).is_consistent()` 断言与三个原子写，fresh-init 语义只由 `next = base` 表达，语义覆盖不减 — 最小修法：删除 `os/kernel/src/boot_alloc.rs:BootAlloc::init`，并把 M-10 括号里的 `init`/`resume` 描述收成 `resume` 单一入口 — 依据: §Ch3. 决策清单

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4, fact:fact#F1, body-ch12:§1
- §Ch1. 核心抽象 OK — §02-design.v4, §Ch1. 核心抽象, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §02-design.v4, §Ch2. 四条不变量, body-ch12:§2.2A
- §Ch3. 决策清单 OK — §02-design.v4, §Ch3. 决策清单, fact:fact#F2
- §Ch4. 衔接声明 OK — §02-design.v4, §Ch4. 衔接声明, body-ch12:§1.3

## Probes
- 删法: §Ch3 M-10 / os/kernel/src/boot_alloc.rs:BootAlloc::init → 直接 resume(base, base, end)；全仓 os/ 调用点已核：仅 init_boot_pt_alloc 与本文件测试调用 init，外部一律走 init_boot_pt_alloc，删后无调用者落空。
- CE-01: PASS — evidence: 表：failures=[]；warnings=[CE-02,CE-05,CE-06,CE-08]（无 CE-01；本角色未重跑工具）
- 减法棘轮: 设计文档没有独立的 `## SUBTRACTION-TABLE`；以 M-1..M-11 的「备选与否决」列逐项对账，BootWindows/PageSize/PageSupport/BootPageSupport/PreparedJump/PlacementPool/ImageBump 均有多调用点或封住可命名非法态，未发现占位行或漏记。
- ARCH 三处: 设计 Ch2 两行 + M-11、代码 os/kernel/src/lib.rs 的 Step 1 两行、正文 §4.3 同句两处 `[ARCH]` 标记，三处口径一致。
- 教学概念账: 四时刻、J1–J4、VMA/LMA、符号值/可访问地址、unpaged 的两套命名机制都有承载作用；未发现能用既有概念表达却另起的新词。
- 范围: 必读集全部读到（os/kernel/src/lib.rs 7515 行分段读完全部 8 段；kernel_info.rs 1594 行、minix-elf 1223 行读完全部段落）。

SUBAGENT WORK END
