<!-- wf5 {"body_sha": "278c2df76b93b2bcde9ef01bb3c87d500a03530c8763c23f439a14a78a279cdc", "commit": "d602f5cb5c10f1fe90c02f256accba9855f47262", "dispatch": "ses_wf501bootcode74codecfff843b3d6c0", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r74-71d9ced6/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r74-71d9ced6/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r74", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

（无）

反例: §Ch2/D-I2 + `memmap_source::push_span`：尝试用 `addr=0x1001,len=0x1000` 证明 Rust 投影越过声明末端，但 `aligned_end = rounddown(addr+len) = 0x2000` 不大于 `aligned_start`，整段被丢弃，反例不成立；同一输入下 C `add_memmap` 的投影才是 `[0x2000,0x3000)`。

## Verdicts

- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单、§Ch4. 衔接声明、fact:fact#F1、fact:fact#F5；`KernelInfo`/`BootReport`/`BootHandoffV1` 三件与 C `kinfo_t*`/`pre_init` 路径的落点一致。
- §Ch1. 核心抽象 OK — 对照 §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）、fact:fact#F1、fact:fact#F5；`BootReport` 九字段、`run_self_boot` 的 memmap 归属、`KernelLoadResult` 的 `entry_point` 用法均在 scope 代码中找到对应。
- §Ch2. 四条不变量 OK — 对照 §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）、fact:fact#F2、body-ch12:§1.2；D-I1 的 wire/布局守卫、D-I2 的来源审计、D-I3 的 `BootStorage` 单所有者、D-I4 的 strict/lenient 校验顺序逐条在 `handoff_v1`、`memmap_source`、`boot_storage`、`kernel_info` 中成立。
- §Ch3. 决策清单 OK — 对照 §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）、fact:fact#F1、body-ch12:§1.1；P-1/P-2/P-3/P-4/P-5/P-6/P-6-A/P-6-B/P-7/P-8 的落点与 scope 符号一致。
- §Ch4. 衔接声明 OK — 对照 §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）、fact:fact#F3、fact:fact#F4、body-ch12:§1.3；01/02 分界、UEFI 的 EBS/DTB 校验序列、U-Boot shim 的 audit 位置在代码中可复核。

## Probes

- CE-01: PASS — evidence: 表：failures=[]；freeze_failures=[]（warnings 为 CE-02/CE-05/CE-06/CE-08，无 FAIL）
- 回读: 已回读 `main.c:kmain`、`pre_init.c:get_parameters`、`handoff_v1_read` 与 `kernel_info.rs` 的校验顺序；D-I4 的 strict/lenient 分级与代码一致。
- 结构判定: 五个位置都有 scope 符号落点；未发现 P0/P1/P2。
- 执行模型: 本单元路径均为启动期单线程/BKL 前上下文，未发现 `Rc`/`RefCell` 跨 CPU 或 BKL 内 sleep/IPC 证据。
- 未读懂处: 无。

SUBAGENT WORK END
