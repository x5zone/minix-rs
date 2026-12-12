<!-- wf5 {"body_sha": "ac9965099acac080706684581cb6d3b75206f2d9b0e46ca6a96940aca96bdb71", "commit": "77e0901bfb9efa4eb4bbb2ae038caf2ba1165a3e", "dispatch": "ses_wf501bootcode89codec247df6ebb35f", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r89-6874ef6b/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r89-6874ef6b/inputs/body-ch12-ffb20015.md": 1.0}, "role": "code-correctness", "round": "r89", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "ffb2001595ae187ca42afe35be4ef8b3af6038989db57bf5134cdb2295a31f3c", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch4. 衔接声明 — run_self_boot 在 fdt_layout::validate 的 64 MiB 上限之前按 header totalsize 构造整块 DTB slice，dtb_bounded 只证 >= dram_base、< 4 GiB 且不压内核，不保证 [dtb_pa, dtb_pa+fdt_total) 全在 DRAM，伪造 totalsize（riscv64 直核面的 DTB 位于内核上方、总量仍落在 4 GiB 内）时 from_raw_parts 的 SAFETY 前提不成立（UB）— 在第二次 dtb_bounded 前先过 minix_boot::dtb_len_ok（与 prepare_boot 同一条 DTB 信任门），并把真实 DRAM 上界纳入 dtb_bounded/SelfBootParams — 依据: §Ch1. 核心抽象, §Ch4. 衔接声明

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照: §Ch1. 核心抽象, §Ch3. 决策清单
- §Ch1. 核心抽象 OK — 对照: §Ch2. 四条不变量, §Ch3. 决策清单
- §Ch2. 四条不变量 OK — 对照: §Ch1. 核心抽象, §Ch3. 决策清单
- §Ch3. 决策清单 OK — 对照: §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch4. 衔接声明 OPEN — 依据: §Ch1. 核心抽象, §Ch4. 衔接声明

## Probes
- CE-01: PASS — evidence: 表：failures=[]，warnings 不含 CE-01（CE-01 机械层无失败）
- 反例: os/kernel-image/src/bootface_common.rs:run_self_boot — riscv64 直核面的 a1 DTB 位于 RAM 顶端时，伪造 header totalsize 可使 dtb_bounded 通过而 [dtb_pa, dtb_pa+fdt_total) 越过 DRAM 顶端；整块 slice 的 from_raw_parts 前提失效（同位置已作为 [P2] 记录）
- 未读懂处: 无；run_self_boot 的 QEMU 固定 DTB 放置与 fdt_layout 的 64 MiB 上限关系已在 §Ch4 finding 中说明
- 结构判定: §Ch1–§Ch3 的代码落点与设计表对位一致；§Ch4 因上述 DTB slice 信任门留 OPEN

SUBAGENT WORK END
