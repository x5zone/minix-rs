<!-- wf5 {"body_sha": "7eb13f1135d60fa0fa602348360339f0a46d2fa1ee3f4aa0d8d15c8bc30c4565", "commit": "1986ea0552119cdd186025b1a21fe31cf933dcca", "dispatch": "ses_wf501bootcode14codec2f6cccb4f232", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r14-d46e69f5/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r14-d46e69f5/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r14", "rules": "e290b256b35f9b3c", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch1. 核心抽象 — /memory 的 free 投影未做注释所引 FullPages 的向内取整：DtbMemoryMap 的 push_span 原样写入 base/len，而接收侧 KernelInfo::validate_view 断言 memmap 的 base 与 len 都必须 4 KiB 对齐，于是一条合法的未对齐 reg（如 base=0x8000_0000、size=0x1_0001）会让直达内核在 arch_boot_finish 的预表校验处 panic，并被消息归因为 boot-shim bug（C 的 add_memmap 是 roundup/rounddown 后继续） — 在 /memory 投影处向内取整（roundup base、rounddown len），或加一个具名错误在收集器处拒绝。依据: fact:fact#F5, §Ch2. 四条不变量
- [P1] §Ch3. 决策清单 — GET_CPUTICKS 在 TSC 未校准时返回全零：getinfo_cpu_ticks 直接用 TSC_PER_MS（生产路径恒为 0，globals.rs 明说消费者应回退 DEFAULT_TSC_PER_MS）算出 tsc_per_tick 为 0，再被 if tsc_per_tick > 0 跳过；clock.rs 的 ms_to_cpu_time/cpu_time_to_ms 都做了该回退，只有这里没有，而 C 用 cpu_get_freq/system_hz 给出真实每 tick 周期 — 在 getinfo_cpu_ticks 里 TSC_PER_MS 为 0 时回退 DEFAULT_TSC_PER_MS（与 clock.rs 一致）。依据: §01-design.v4, §Ch1. 核心抽象

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: body-ch12:§1, fact:pre
- §Ch1. 核心抽象 OPEN — 依据: fact:fact#F5, §Ch2. 四条不变量
- §Ch2. 四条不变量 OK — 依据: §01-design.v4, fact:fact#F2
- §Ch3. 决策清单 RESOLVED — F-5d3511f7af84 — "五个有 Rust 读者字段（user_sp/nr_procs/nr_tasks/release/version）"
- §Ch3. 决策清单 OPEN — F-a461b34e5c30 — 剩余一点：os/kernel/src/misc.rs 的 monparams 测试注释仍写「UEFI load options not wired yet」，而 LoadOptions 已由 uefi_helpers 的 collect_param_buf_into 接线
- §Ch4. 衔接声明 OK — 依据: §01-design.v4, fact:fact#F3

## Probes
- CE-01: PASS — evidence: 表：failures=[]，warnings=[CE-02, CE-05, CE-06, CE-08]，freeze_failures=[]
- 反例: os/libs/minix-boot/src/memmap_source.rs:push_span — /memory 声明 base=0x8000_0000、size=0x1_0001 时 free 表带出未对齐长度，KernelInfo::validate_view 在 arch_boot_finish 预表校验处 panic；C 的 add_memmap 会 rounddown 后继续。

SUBAGENT WORK END
