<!-- wf5 {"body_sha": "00217118e7ff3e19fc4b7ff3c099d7514afe38395950e9fa0cb64b526669c411", "commit": "7d64489af1443de1a36debb0c81c198f2903a53e", "dispatch": "ses_wf501bootcode30design8bd9e70ba197", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r30-9084c258/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r30-9084c258/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r30", "rules": "f96673e6b57d2938", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P0] §Ch2. 四条不变量 — D-I4 的判据引用了代码中不存在的 `ValidationLevel::Standard` 与 `KernelInfo::validate`：现行 `kernel_info.rs` 只有 `BeforeTables`/`Strict` 两级，入口是 `BootReport::validate_before_tables` 与 `KernelInfo`/`BootReport` 各自的 `validate_requiring_sources`，宿主测试同样用前者 — 把该句改成现行两级 API，或删除这句 — 依据: fact:fact#F2, body-ch12:§2.0

## Verdicts
- §01-design.v4 OK — 依据: §Ch1. 核心抽象, fact:pre
- §Ch1. 核心抽象 OK — 依据: fact:fact#F1, body-ch12:§1.1
- §Ch2. 四条不变量 OPEN — 依据: fact:fact#F2, body-ch12:§2.0
- §Ch3. 决策清单 OK — 依据: §Ch1. 核心抽象, fact:fact#F5
- §Ch4. 衔接声明 OK — 依据: fact:fact#F3, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：机械层 `code-excellence-check --only CE-01,CE-03,CE-04` failures: []；9 文件代码集非 test 代码无 `std::`/`println!`，crate 根 `#![no_std]`（`#[cfg(test)]` 例外显式）
- CE-02: PASS — evidence: 表：Error | errno | C anchor：OK=0、EPERM=1、ENOENT=2、E2BIG=7、ENOMEM=12、EFAULT=14、EBUSY=16、EINVAL=22、ENOSYS=78，均取自 `crate::errno`（minix3/include/errno.h）；`DtbMemMapError` 只在启动期 halt 路径，不跨 Minix ABI，无自造对外错误码
- CE-03: PASS — evidence: 表：机械层 failures: []；通用层（`minix-boot`、`minix-types`、kernel 通用代码）无 CR3/CR4/TSS/PTE/MSR/GIC/CSR/EFER/IDT/IOAPIC 等硬件机制，架构细节留在 `minix_arch` 与启动契约
- CE-04: PASS — evidence: 表：机械层 failures: []；内核共享态用 `Arc`/`Mutex`/`Atomic`，无 `Rc`/`RefCell` 跨 CPU，BKL 临界区不 sleep/schedule/IPC
- CE-05: PASS — evidence: 表：P-1..P-8（`01-design.v4` §Ch3）每行有决策、理由、落地锚点；`[ARCH]` 行带 C 锚点，非 ARCH 行是 Rewrite；备选与否决见 P-2（为何不把权威做成转换）与 P-1（为何取固定上限）；delta：v4 相对 v3 是重写轴（前序只作事实来源）
- CE-06: PASS — evidence: 表：FileLoader（UefiFileLoader/UbootFileLoader/MockLoader）| BootStorage（5 族单所有者）| BootReport（借用视图）| RamAuthority（权威域窄于输入对象域）| 均有真实调用点，无过渡实现/注释代码/无主 TODO；SUBTRACTION-TABLE 数据行 4 对应 4 个抽象，无占位行
- CE-07: PASS — evidence: [BootStorage](os/libs/minix-boot/src/boot_storage.rs) [BootReport](os/libs/minix-boot/src/boot_storage.rs) [FileLoader](os/boot-shim/src/loader.rs) [run_self_boot](os/kernel-image/src/bootface_common.rs) [KernelInfo](os/libs/minix-boot/src/kernel_info.rs)；模块级 `//!` 首句说明职责，五标签覆盖核心机制，unsafe 的 SAFETY 写明不变量由谁建立
- CE-08: PASS — evidence: 表：boot_params::caps_the_output_at_the_smaller_of_out_len_and_param_cap（去掉 `.min` 即越界写红）| boot_storage::fill_map_tables_commits_each_family_with_its_own_count（交换两计数即红）| handoff_v1::wire_source_decode_rejects_noncanonical_images（删任一 canonical 零校验即接受）| kernel_info::test_validate_requiring_sources_does_not_borrow_another_inputs_coverage（去掉 authority 过滤即接受）；均为具名真断言

SUBAGENT WORK END
