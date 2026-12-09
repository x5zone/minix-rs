<!-- wf5 {"body_sha": "fa17571773e5cb59bea2e67ff509b35bed4cdb46d802efaea4255400241e1f15", "commit": "56ff6f7f88096e69a40094ed535b091d5e035aff", "dispatch": "ses_wf501bootcode27codec0aadbd0a9c17", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r27-35a1d4fd/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r27-35a1d4fd/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r27", "rules": "f96673e6b57d2938", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — D-I2 说 C 的 `add_memmap` 与 `push_span`「同向内缩」，但 C 是先 roundup 起点、再对长度独立 rounddown：`addr=0x1001, len=0x1000` 时 C 投影为 `[0x2000,0x3000)`，越过声明末端 `0x2001`，「同向内缩」只在页对齐起点下成立 — 改成「C 对起点向上、长度向下分别取整，非页对齐时可能越过声明末端；Rust 对 `start..start+len` 取整后内缩」 — 依据: §Ch2. 四条不变量

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch2. 四条不变量 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch3. 决策清单 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象

## Probes
- CE-01: PASS — evidence: 表：failures 为空，warnings 不含 CE-01
- CE-03: PASS — evidence: 表：failures 为空，warnings 不含 CE-03
- CE-04: PASS — evidence: 表：failures 为空，warnings 不含 CE-04
- CE-02/CE-05/CE-06/CE-08: REPORT — 表：warnings 列出这些项；语义判定归 design-review，本轮无 FAIL 可报
- 反例: §Ch2 D-I2 / os/libs/minix-boot/src/memmap_source.rs:records_cover_mixed — 若把 FirmwarePrefix 也按 outward 取整，reserved 记录 `[0x8000_0000,0x8000_0800)` 会被扩成整页，`source_audit_does_not_widen_a_firmware_prefix_record` 从 Err 变 Ok，从而掩盖投影在 `0x800..0x1000` 留下的真实空隙。
- 回读: Ch1 的三份数据（内存表 / 内核位置 / 交接结构）与 Ch2 的 D-I1..D-I4 在 handoff_v1、kernel_info、boot_storage、memmap_source、bootface_common 的落点上逐条对应，未发现空转断言。

SUBAGENT WORK END
