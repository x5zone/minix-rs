<!-- wf5 {"body_sha": "f300d5f3a8aae896956ef13bad2f44a20832698474c2b732a7e0463a060656cc", "commit": "aa1bea8f830035f7c680e1cf4a37279c4836d28c", "dispatch": "ses_wf501bootcode47codec7669bb6b69f3", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r47-5bac7fbd/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r47-5bac7fbd/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r47", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch3. 决策清单 — P-3 的当前落点把 `memmap`/`reserved_regions` 写成 `KernelInfo` 的直接字段，代码实际在 `KernelInfo.report`（`BootReport`，`os/libs/minix-boot/src/boot_storage.rs`）上，且与本文件 Ch1「九个字段只存一份（`report` 字段）」的表述不一致 — 将 P-3 落点改为 `KernelInfo.report` 的 `memmap`/`reserved_regions` 两字段 — 依据: §Ch3. 决策清单, §Ch1. 核心抽象

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单、§Ch4. 衔接声明
- §Ch1. 核心抽象 OK — 对照 §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）、§Ch2. 四条不变量、fact:fact#F1、fact:fact#F5、body-ch12:§1.1
- §Ch2. 四条不变量 OK — 对照 §Ch1. 核心抽象、§Ch3. 决策清单、fact:fact#F2、body-ch12:§1.2
- §Ch3. 决策清单 OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch4. 衔接声明、fact:fact#F5、body-ch12:§1.3
- §Ch4. 衔接声明 OK — 对照 §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）、§Ch3. 决策清单、fact:fact#F3、body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：代码集 9 个 os/**/*.rs 文件，failures 为空、freeze_failures 为空
- CE-03: PASS — evidence: 表：同一代码集，failures 与 freeze_failures 均为空，warnings 不含 CE-03
- CE-04: PASS — evidence: 表：同一代码集，failures 与 freeze_failures 均为空，warnings 不含 CE-04
- CE-08: REPORT — evidence: 表：warnings 列 CE-08，机械层未报 FAIL
- 反例: §Ch2 D-I2 / os/libs/minix-boot/src/memmap_source.rs:records_cover_mixed — 用未对齐的 /memory 与 /reserved-memory 声明构造混合来源，核对投影取整与审计取整（声明 outward、/memory raw）；未找到投影字节没有记录解释的反例，D-I2 成立
- 范围疑问: os/kernel/src/misc.rs:GetInfoRequest 的文档仍写「19 个 C 处理的子请求、未定义值 7 走 EINVAL」，同文件已定义 `KMessages = 7`（与设计 P-7 的 GET_KMESSAGES 一致）；该符号不在本篇 scope 清单，未写成 finding
- 范围疑问: os/libs/minix-types/src/types/boot.rs:USER_STACK_TOP 的文档仍称 boot shims 把它发布为 `KernelInfo::user_sp`，而 `KernelInfo` 已无该字段；该文件不在本篇必读/scope 集，未写成 finding

SUBAGENT WORK END
