<!-- wf5 {"body_sha": "dbfdd3af713d11010a660a03846e85dcfc4473a4e504de0a797ed39759defc77", "commit": "d32fef51b239ce462495f45f3e5d0dca46f8bf78", "dispatch": "ses_wf502highecode44design8470b6ad2091", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r44-ff71f5f0/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r44-ff71f5f0/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r44", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照: body-ch12:§1.1, body-ch12:§2, fact:fact#F1, fact:fact#F3
- §Ch1. 核心抽象 OK — 对照: body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 对照: fact:fact#F1, fact:fact#F3, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 对照: fact:fact#F2, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.5
- §Ch4. 衔接声明 OK — 对照: body-ch12:§1.3, body-ch12:§2.8

## Probes
- CE-01: PASS — evidence: 表：failures=[]（CE-01 不在 warnings）；[rust_image_main](os/kernel-image/src/main.rs) 与 [module_gate](os/kernel-image/src/gates.rs) 都在 #![no_std] crate 内，std 只出现在 #[cfg(test)]；build.rs 是宿主构建脚本，按判据豁免。
- CE-02: PASS — evidence: 表 Error|errno|C anchor：rg 'errno|EINVAL|ENOMEM|EFAULT|ENOTSUP' 在代码集只命中 os/kernel/src/lib.rs 的 pub mod errno; 与 DEFAULT_HZ 子串，没有自造错误码；[ElfError](os/libs/minix-elf/src/lib.rs) 与 [ModuleReject](os/kernel-image/src/gates.rs) 是引导内部错误枚举，不跨用户边界；本轮无新增 errno 映射，无 C anchor 需列。
- CE-03: PASS — evidence: 表：failures=[]；硬件名命中只落在 os/arch 之下（[HugePages](os/arch/src/arch/paging_ext.rs)，arch trait 文档按判据豁免）与启动契约（[PreparedJump](os/kernel/src/lib.rs) 的 v1 跨镜像跳转）；通用层接口没有硬件机制。
- CE-04: PASS — evidence: 表 BKL：rg 'Rc<|RefCell<' 在 12 个代码集文件零命中（[scheduler_loop](os/kernel/src/lib.rs) 全程持 BklSection）；[BootAlloc](os/kernel/src/boot_alloc.rs) 用 AtomicU64 且文档声明 boot 单线程；代码集内 BKL 区无 sleep/schedule/IPC。
- CE-05: PASS — evidence: 表（三档）：02-design.v4 §Ch3 的 M-1..M-11 每行含「档位|C 锚点|理由|备选与否决|当前落点|delta」；代码落点抽查 [HugePages](os/arch/src/arch/paging_ext.rs)（M-5）、[derive_kern_stack_top](os/libs/minix-boot/src/kernel_info.rs)（M-4）、[resume_boot_pt_alloc](os/kernel/src/boot_alloc.rs)（M-10）；delta 列 M-11 有实质变更，其余写明「相对上轮无变化」。
- CE-06: PASS — evidence: SUBTRACTION-TABLE：无占位行；逐项核对均有真实实现与调用点——[PageSize](os/arch/src/arch/paging_ext.rs)（封住非 2 的幂/小于页/静默截断）、[HugePages](os/arch/src/arch/paging_ext.rs)（三架构实现，map_huge 与 split_huge）、[HigherHalf](os/kernel/src/boot/higher_half.rs)（三架构实现 + 测试替身）、[BootAlloc](os/kernel/src/boot_alloc.rs)（可实例化，封住跨镜像游标不一致）、[BootWindows](os/kernel/src/lib.rs)（封住空/反序窗口）、[ImageBump](os/kernel-image/src/main.rs)（单次 CAS，无回收接口）；代码集无 TODO 或注释掉的代码。
- CE-07: PASS — evidence: 五标签覆盖见 [run_self_boot](os/kernel-image/src/bootface_common.rs)（@semantic/@c-anchor/@owner/@failure/@test）与 [KernelInfo](os/libs/minix-boot/src/kernel_info.rs)；三条位置：os/kernel-image/src/bootface_common.rs:296（@semantic）、os/libs/minix-boot/src/kernel_info.rs:25（@semantic）、os/kernel/src/boot_alloc.rs:148（SAFETY 零填）；金样本：@semantic 首句「Shared direct-boot producer flow that builds a validated BootReport and hands it to arch boot.」说明该流程替读者解决什么问题，而不是机制清单。
- CE-08: PASS — evidence: 表 test|mechanism|assertion|mutation|verdict：test_validate_rejects_module_overlapping_kernel_image（[KernelInfo](os/libs/minix-boot/src/kernel_info.rs)）|模块与内核区间相交|should_panic 期望「overlaps the kernel image」|删掉相交断言即红|PASS；test_resume_rejects_cursor_past_end（[BootAlloc](os/kernel/src/boot_alloc.rs)）|跨镜像游标校验|should_panic 期望「BootAlloc::resume」|去掉一致性检查即红|PASS；module_gate_rejects_source_overlapping_bump（[module_gate](os/kernel-image/src/gates.rs)）|模块源与 bump 池相交|Some(SourceOverlapsBump)|把区间判据改成恒假即红|PASS；TEST-DELTA: +0（代码冻结，无新增测试）。
- 未读懂处: 无；27 项必读文件全部读毕，设计各节都有代码或上游落点。
- 可删句: 无可删句，各节都承载判据或代码落点。
- 回读: J1–J4 与正文 §1.2 逐项对照，语义一致。
- 结构判定: 设计 Ch1–Ch4 与代码集 12 个 rs 文件的落点能一一对应，无悬空小节。

SUBAGENT WORK END
