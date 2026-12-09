<!-- wf5 {"body_sha": "946de8544e95d195a3b72d2b34fe57f5c0188c8309cc6fb7bdcdcc97b469b8f7", "commit": "635955aa75d838890c067744f5d0193e11c46473", "dispatch": "ses_wf501bootcode33designdf19d72088c9", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r33-ebb45f25/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r33-ebb45f25/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r33", "rules": "b384e408983c9ffe", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §Ch2. 四条不变量 — D-I4 的 `validate_view` 同时收 `Option<RamAuthority>` 与两级 `ValidationLevel`，而两个调用点恒为 (None, BeforeTables) / (Some, Strict)，该枚举只是「权威是否存在」的第二份状态，并让 (None, Strict) 这种自相矛盾的组合可表示。 — 删 `ValidationLevel` 及 `requires_boot_modules`/`is_strict`，签名改为 `validate_view(view, authority: Option<RamAuthority>)`，两处判断都用 `authority.is_some()`；D-I4 删去「ValidationLevel 只有 BeforeTables / Strict 两级」一句，保留 `BootReport::validate_before_tables` 的宿主测试说明。 — 依据: §01-design.v4, §Ch2. 四条不变量
- [P2] §Ch3. 决策清单 — P-7 落点有两层单调用者单行转发（`getinfo_kinfo → getinfo_kinfo_payload → kinfo_payload`、`kernel_virt_base → kernel_virt_base_from`），删除后语义覆盖不减。 — `getinfo_kinfo` 直接写 `kinfo_payload(kernel_virt_base_from(crate::kernel_info()))`，删 `getinfo_kinfo_payload` 与 `kernel_virt_base`；`test_kernel_virt_base_reads_the_virtual_field` 改调 `kernel_virt_base_from`（e2e 测试 `test_getinfo_kinfo_reads_the_stored_kernel_image` 已断言 virt 字段）。 — 依据: §01-design.v4, §Ch3. 决策清单
- [P2] §Ch3. 决策清单 — P-6 的加载层把 `load_segments_into_buffer` 留在生产 API，但它只有测试调用者，生产代码从不使用。 — 给该函数加 `#[cfg(test)]`，生产面不变；若整块删，相关测试改走 `load_segments_into_phys_memory` 的宿主分配页。 — 依据: §01-design.v4, §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §01-design.v4, §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — 依据: §01-design.v4, §Ch1. 核心抽象, fact:fact#F1, fact:fact#F5
- §Ch2. 四条不变量 OPEN — 依据: §01-design.v4, §Ch2. 四条不变量, fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OPEN — 依据: §01-design.v4, §Ch3. 决策清单
- §Ch4. 衔接声明 OK — 依据: §01-design.v4, §Ch4. 衔接声明, fact:fact#F4
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS"
- §Ch3. 决策清单 RESOLVED — F-97c0b35a0961 — "「借用期背衬不得覆盖」与「UEFI 必读进堆」两条合同只在构造点可见"

## Probes
- 删法: os/libs/minix-boot/src/kernel_info.rs:ValidationLevel 与 `authority: Option<RamAuthority>` 是同一状态的两份表示；删枚举后 strict 即 `authority.is_some()`，非法组合不再可表示。
- 减法表: 本轮输入未提供 `## SUBTRACTION-TABLE`；按设计契约与 9 个代码文件逐项核对，未据此判 FAIL，也未发现占位行。
- 未读懂处: 无（必读集 20 项全部读完，含 misc.rs 5132 行与 memmap_source.rs 4054 行分段读全）。
- 结构判定: 设计五处位置与代码符号一一对应；除 Findings 所列三处外，未发现多余间接层。

SUBAGENT WORK END
