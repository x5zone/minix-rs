<!-- wf5 {"body_sha": "cc3170a941a562d683a6d4f085e9e5a57e5697a500cb0dd3084ed9e6b90cb8e8", "commit": "93d56a44e5b55a152014f4107183e5a7c3feebfb", "dispatch": "ses_wf502highecode40codec21b9ca82f19d", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r40-6a7484d3/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r40-6a7484d3/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r40", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

（无）

反例: os/kernel/src/lib.rs:finish_and_restore → 单核 debug 内核第一次调度进程时：`crate::smp::bkl_unlock()`（lib.rs:4965）之后第 6 步仍调用 `restart_local_timer()`（lib.rs:5023），而它在非 test 构建里的第一句是 `BklSection::assume_held()`（lib.rs:4596），其 `debug_assert!(bkl_is_locked())` 在 BKL 已释放时必然失败（release 下该 witness 同样不成立：SMP 上另一个 CPU 可持 BKL 并取得同一 `&mut SmpState`）。最小修法：解锁前取出本 CPU 计时所需的值，或让 `restart_local_timer` 接收 `CpuId` 而不再用 BKL witness。该符号不在 02 设计认领的符号集内，按 note 记录；已核对 27 项必读的 unsafe 前提、边界、初始化次序与注释契约，未发现别的具体反例。
范围疑问: os/kernel/src/lib.rs:account_interrupt_stop_with（lib.rs:3460）用 `smp.bsp_cpu_id()` 取当前进程与 TSC 基线；AP 上发生用户态中断时，这段时间会被记到 BSP 的当前进程并把 BSP 基线推到该 TSC。`clock.rs:decrement_quantum_in_with_delta`（clock.rs:684）同样固定 BSP。两处都落在 02 认领的符号集之外（clock.rs 也不在 12 文件代码集里），留给 switch-to-user / SMP 篇。

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F1, fact:fact#F3, body-ch12:§1.2, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F1, fact:fact#F2, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2A, body-ch12:§2.3
- §Ch4. 衔接声明 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§1.3, body-ch12:§2.2, body-ch12:§2.5, body-ch12:§2.8

## Probes

- 覆盖: 27 项必读全部读毕（os/kernel/src/lib.rs 分四段、kernel_info.rs 分两段、body-ch12 分两段）。
- 回读: 五位置逐条对照代码锚点，未发现需要回改 fact 或 body-ch12 的矛盾。
- 结构判定: J1/J2 静态性质由三份 .ld 与 check-layout L0–L10 对账；J3/J4 运行期次序由生产 builder 与 HigherHalf 实现钉住。
- CE-01: PASS — evidence: 表：failures 为空；CE-01 不在 warnings
- CE-02: PASS — evidence: 表：failures 为空；CE-02 在 warnings（语义判定归 design-review）
- CE-03: PASS — evidence: 表：failures 为空；CE-03 不在 warnings
- CE-04: PASS — evidence: 表：failures 为空；CE-04 不在 warnings
- CE-05: PASS — evidence: 表：failures 为空；CE-05 在 warnings（语义判定归 design-review）
- CE-06: PASS — evidence: 表：failures 为空；CE-06 在 warnings（语义判定归 design-review）
- CE-07: PASS — evidence: 表：failures 为空；CE-07 不在 warnings
- CE-08: PASS — evidence: 表：failures 为空；"CE-08": "REPORT" 且在 warnings（语义判定归 design-review / test-audit）

SUBAGENT WORK END
