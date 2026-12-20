<!-- wf5 {"body_sha": "93c56eb9cdde701f918b21aec315adb4b623c66d7d9c12690cd23957888734be", "commit": "509e3a1add5de98f0a234df01feaa02cf9b78499", "dispatch": "ses_wf502highecode38design866c820981b3", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r38-3e718f23/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r38-3e718f23/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r38", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- CE-01: PASS — evidence: 机械表 failures 为空（CE-01/03/04 已跑）；[halt](os/kernel-image/src/main.rs) 所在 bin、[dtb_bounded](os/kernel-image/src/gates.rs) 所在 lib 与 [ElfError](os/libs/minix-elf/src/lib.rs) 所在 crate 均声明 `#![no_std]`，非 test 代码无 `std::`
- CE-02: PASS — evidence: 表：PageSupportError→无 errno（boot 期 halt）| ElfError→无 errno（装载拒绝）| ModuleReject→无 errno（boot 期 halt）；代码集未自造错误码，[PageSupportError](os/arch/src/arch/paging_ext.rs)
- CE-03: PASS — evidence: 机械表 failures 为空；通用层接口无 CR3/PTE 等硬件名，arch trait 与启动契约豁免（[HugePages](os/arch/src/arch/paging_ext.rs)、[HigherHalf](os/kernel/src/boot/higher_half.rs)）
- CE-04: PASS — evidence: 机械表 failures 为空（代码集无 `Rc`/`RefCell`）；[idle](os/kernel/src/lib.rs) 在 halt 前释放 BKL、唤醒后重取，[finish_and_restore](os/kernel/src/lib.rs) 在 restore 前释放，临界区内无 sleep/schedule/IPC
- CE-05: PASS — evidence: [HugePages](os/arch/src/arch/paging_ext.rs)、[HigherHalf](os/kernel/src/boot/higher_half.rs)、[resume_additive](os/kernel/src/lib.rs) 在 Ch3 M-5/M-8/M-7 各有三档、C 锚点、理由、备选否决与 delta
- CE-06: PASS — evidence: HugePages 四实现（x86_64/arm64/riscv64/MockPaging）、HigherHalf 三架构实现 + 测试替身；[PageSize](os/arch/src/arch/paging_ext.rs) 封住非 2 的幂/亚页大小；代码集无 TODO、无注释掉的代码
- CE-07: PASS — evidence: [run_self_boot](os/kernel-image/src/bootface_common.rs) 与 [KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 五标签齐全；各文件 `//!` 首句说职责，`pub` 项均有 `///`，SAFETY 写明不变量由谁建立
- CE-08: PASS — evidence: 表：[test_resume_rejects_cursor_below_base](os/kernel/src/boot_alloc.rs)→resume 一致性→panic→删 is_consistent 即红 | [dtb_bounded_rejects_an_overlap_at_the_kernel_boundary](os/kernel-image/src/gates.rs)→内核重叠→false→删内核区间判断即红 | [test_segment_iter_filesz_exceeds_memsz_is_err](os/libs/minix-elf/src/lib.rs)→文件字节越界→Err→删检查即 Ok | [builder_enables_paging_last_and_rejects_later_maps](os/kernel/src/lib.rs)→enable 次序→PermissionDenied→提前 enable 即红；TEST-DELTA: +0（代码冻结，本轮无测试改动）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, body-ch12:§2.4
- §Ch1. 核心抽象 OK — §02-design.v4, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — fact:fact#F3, body-ch12:§2.3, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F1, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2A 两段式布局：unpaged 段与高半段
- §Ch4. 衔接声明 OK — body-ch12:§1.3, fact:fact#F3

## Probes
- 读回: 必读 27 项全量读完：design 52 行、fact 29 行、body-ch12 605 行分三段、12 个代码集文件、3 份 .ld 与 check-layout.sh 330 行。
- 未读懂处: 无；M-11 的「运行期没有访问者」前提设计已自述为当前无运行期断言，不另立 finding。
- 可删句: 无；Ch1 只作索引、Ch2 给判据、Ch3 记决策、Ch4 定边界，未见重复表。
- 结构判定: 四段结构成立（Ch1 索引 / Ch2 不变量 / Ch3 决策 / Ch4 衔接），与 body-ch12 的 §1.2、§2.4、§2.5 一一对得上。

SUBAGENT WORK END
