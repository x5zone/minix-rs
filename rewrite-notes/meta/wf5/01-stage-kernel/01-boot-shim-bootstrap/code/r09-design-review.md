<!-- wf5 {"body_sha": "aee6bcecc1e7a396f13a89f2e7e8f5a9521b0d0d61eb6ea0c0427b8b856a33ca", "commit": "2a26e4bcb8d4701a6c3782be75a8b84dd2ac3c8c", "dispatch": "ses_wf501bootcode09designdf6ae3363ff6", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kerninfo.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r09-48a96a5c/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r09-48a96a5c/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r09", "rules": "e290b256b35f9b3c", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch3. 决策清单 — P-7 把 `vir_kern_start` 列入“六个有读者字段”，但仓内除生产者与测试外没有读者（`grep vir_kern_start` 只命中 `kinfo.rs`、`kernel_info.rs` 与 `misc.rs` 的注释/生产代码）；该字段的读者只存在于 C 侧 VM，Rust 侧没有消费点 — 在 P-7 的括注里写明“`vir_kern_start` 的读者是 C 侧 VM，仓内零读者”，或改为“五个仓内有读者字段 + 一个 C 侧语义字段” — 依据: §Ch3. 决策清单
- [P3] §Ch3. 决策清单 — P-7/P-8 的落点注释把正文小节写成 `§3.4`，而 P-8 自己指向正文 §3.2.2，读者按注释找不到参数对照与 GET_KINFO 收窄 — 把 `os/libs/minix-types/src/types/kinfo.rs` 与 `os/libs/minix-boot/src/boot_params.rs` 中的 `§3.4` 改为 `§3.2.2` — 依据: §Ch3. 决策清单
- [P3] §Ch3. 决策清单 — `os/boot-shim/src/loader.rs` 的 `test_compute_kernel_layout_from_mock_elf` 上有两个连续的 `#[test]`，`FileBytes::into_owned` 上方还留着 `/// Byte length.` 的旧注释 — 删掉重复的 `#[test]` 与那行旧注释 — 依据: §Ch3. 决策清单
- [P3] §Ch2. 四条不变量 — `kernel_info.rs` 的 `validate_requiring_sources` 注释说它是“exactly `validate` + 记录非空”，实际 `ValidationLevel::Strict` 还要求内核镜像区间被 memmap/reserved 覆盖、模块名与位置匹配，并按 `RamAuthority` 过滤来源记录，注释把门链说少了 — 在 `validate_requiring_sources` 的文档里补列 Strict 级独有的三项检查 — 依据: §Ch2. 四条不变量

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F5, body-ch12:§1.1, body-ch12:§2.2
- §Ch1. 核心抽象 OK — 依据: fact:fact#F1, fact:fact#F5, body-ch12:§1.1, body-ch12:§1.3
- §Ch2. 四条不变量 OK — 依据: fact:fact#F2, body-ch12:§1.2, body-ch12:§2.0, body-ch12:§2.1
- §Ch3. 决策清单 OK — 依据: fact:fact#F3, fact:fact#F5, body-ch12:§1.3, body-ch12:§2.2
- §Ch4. 衔接声明 OK — 依据: fact:fact#F3, fact:fact#F4, body-ch12:§1.0, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：failures=[]；各 crate 根均 `#![no_std]`（boot-shim 为 `cfg_attr(not(test), no_std)`），代码集内 [normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) 无 `std::`/`println!`
- CE-02: PASS — evidence: 表：failures=[]；[dispatch_getinfo](os/kernel/src/misc.rs) 与 [dispatch_profile](os/kernel/src/misc.rs) 的错误码全部来自 crate::errno（EINVAL/EFAULT/E2BIG/EBUSY/ENOSYS/EPERM/ENOMEM，对应 C errno.h），无新错误码
- CE-03: PASS — evidence: 表：failures=[]；[WireMemoryRegion](os/libs/minix-boot/src/handoff_v1.rs) 与 [BootStorage](os/libs/minix-boot/src/boot_storage.rs) 无 CR3/PTE 等机制名；bootface 的硬件名属启动契约豁免
- CE-04: PASS — evidence: 表：failures=[]；[BootStorage](os/libs/minix-boot/src/boot_storage.rs) 无 Rc/RefCell；[profile_clock_hook](os/kernel/src/misc.rs) 走 BKL + Atomic
- CE-05: PASS — evidence: 表：warnings=CE-05；P-1..P-8 的“理由/落点”逐项对照 [KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 的 @c-anchor 与 [BootReport](os/libs/minix-boot/src/boot_storage.rs) 的所有权注释；本轮 delta=0
- CE-06: PASS — evidence: 表：warnings=CE-06；[FileLoader](os/boot-shim/src/loader.rs) 有 2 个生产实现 + MockLoader，[KernelInfoView](os/libs/minix-boot/src/kernel_info.rs) 有 2 个实现；代码集无 TODO/占位实现
- CE-07: PASS — evidence: 表：failures=[]；[BootStorage](os/libs/minix-boot/src/boot_storage.rs) 与 [run_self_boot](os/kernel-image/src/bootface_common.rs) 的 @semantic/@c-anchor/@owner/@failure/@test 五标签齐全
- CE-08: PASS — evidence: 表：warnings=CE-08；[validate_requiring_sources](os/libs/minix-boot/src/kernel_info.rs) 所在模块 37 个、[audit_source_coverage](os/libs/minix-boot/src/memmap_source.rs) 所在模块 78 个具名测试，含变异说明；TEST-DELTA: 0
- 未读懂处: 无；必读 21 项按段读完。
- 回读: D-I4 四处校验门与 `os/kernel/src/lib.rs` 的 `arch_boot_finish` / `resume_entry_v1` / `kmain`、`os/kernel-image/src/bootface_common.rs` 的 `run_self_boot` 对上。
- 结构判定: 设计契约与代码落点一致；本轮只有 P3，无 P0/P1/P2。
- 可删句: 无新增可删句。

SUBAGENT WORK END
