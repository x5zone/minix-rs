<!-- wf5 {"body_sha": "6815d88f81e87a9ed811f0d05821366de2748682c8414e1c102975d4d9095245", "commit": "aae1af7cff7b0ff7da9056287e4a346d3a1c2762", "dispatch": "ses_wf501bootcode79designd9e1275a0e55", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r79-bc776f12/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r79-bc776f12/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r79", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — §Ch1. 核心抽象, fact:fact#F1, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §Ch2. 四条不变量, fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OK — §Ch3. 决策清单, fact:fact#F5, body-ch12:§1.3
- §Ch4. 衔接声明 OK — §Ch4. 衔接声明, fact:fact#F3, fact:fact#F4

## Probes
- CE-01: PASS — evidence: 表：引擎机械层 failures=[]（代码集 9 个 os/**/*.rs；warnings: CE-02/CE-05/CE-06/CE-08）
- 删法: 核过 §Ch1 的 BootReport/KernelInfo 拆分、§Ch3 P-3 的 MapCounts、P-6 的 ValidatedKernelImage 与 FileLoader 三实现；删除任一项都要在调用点重建不变量或协议，故零删除提案。
- 族级终态: rg 'impl.*Deref|fn [a-z_]+\(&self\)' 覆盖 9 个代码集文件：无 Deref/DerefMut/as_report 残留；仅有的单行转发是 BootStorage::boot_modules（uefi_helpers 有外部读者）与 ValidatedKernelImage::layout（类型票据的唯一出口），均不删。
- 减法棘轮: 决策表 P-1..P-8 的落点逐项对账（kernel_info/boot_storage/handoff_v1/memmap_source/boot_params/kinfo/loader/bootface_common），新增抽象均可找到调用点与非法态/载荷契约，未发现漏记或占位抽象。
- 回读: 设计 v4 五节与 9 个代码集文件、fact F1–F5、body-ch12 §1–§2.3 已逐段核对，未发现 P0/P1/P2 级减法项。

SUBAGENT WORK END
