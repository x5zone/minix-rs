<!-- wf5 {"body_sha": "5b1759a479a96625824c50b4cc09c16c31feff2fa585c016575754cf28cd9578", "commit": "7d64489af1443de1a36debb0c81c198f2903a53e", "dispatch": "ses_wf501bootcode30codec139be92e5512", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r30-9084c258/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r30-9084c258/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r30", "rules": "f96673e6b57d2938", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P0] §Ch2. 四条不变量 — D-I4 写「`ValidationLevel::Standard`（`KernelInfo::validate`）没有生产消费者，只供宿主测试手工构造 `KernelInfo` 时使用」，但 `os/libs/minix-boot/src/kernel_info.rs` 的 `ValidationLevel` 只有 `BeforeTables` 与 `Strict` 两个变体、也没有 `KernelInfo::validate` 方法（枚举注释明说第三级已被删除），设计与冻结代码矛盾 — 把该句改成两级现实（`BeforeTables` 供发送侧与无模块测试，`Strict` 供生产与来源审计），或若宿主测试仍需要就恢复该变体与方法 — 依据: §Ch2. 四条不变量
- [P2] §Ch3. 决策清单 — `os/boot-shim/src/loader.rs` 的 `load_kernel_with_loader_gated` 是安全函数，却在内部以 `unsafe` 调 `load_segments_into_phys_memory` 写物理地址；「目标已映射、可写、不覆盖 shim 与固件结构」的前提只能由调用者建立（SAFETY 注释只写 Both firmware paths satisfy the contract），因此安全调用者传入 LMA 覆盖 shim 自身、而布局门闭包不做该检查的 ELF 时会静默改写运行中的镜像（UB） — 把该函数标为 `unsafe fn` 并补 `# Safety` 小节（或改收一个证明物理目标合法的 witness 类型），调用点补 SAFETY 说明 — 依据: §Ch3. 决策清单
- [P3] §Ch3. 决策清单 — `os/kernel/src/misc.rs` 的测试注释仍引用不存在的 `KernelInfo::validate`（「KernelInfo::validate forbids >1024」），与 `kernel_info.rs` 现状不符 — 改为「param_buf 上限 1024（由 `validate_before_tables` 断言）」或直接写结论 — 依据: §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — §Ch2. 四条不变量, §Ch3. 决策清单
- §Ch2. 四条不变量 OPEN — 依据: §Ch2. 四条不变量
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单
- §Ch4. 衔接声明 OK — §Ch2. 四条不变量, §Ch3. 决策清单

## Probes
- CE-01: PASS — evidence: 表：warnings 只列 CE-02/CE-05/CE-06/CE-08、failures 为空（代码集 9 个 os/**/*.rs 文件）
- 反例: §Ch2 D-I4 的 ValidationLevel::Standard 在 os/libs/minix-boot/src/kernel_info.rs 中不存在（只有 BeforeTables/Strict），设计句与代码矛盾

SUBAGENT WORK END
