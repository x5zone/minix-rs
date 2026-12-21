<!-- wf5 {"body_sha": "fcdc8d01dab3412eaf17468974e495012ab70a76cd73704d0c1974b809ba4899", "commit": "36460563ef52e3381948f391d5b1bd330992aa5e", "dispatch": "ses_wf502highecode55design16aa1c8ad7a7", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r55-85f96b24/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r55-85f96b24/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r55", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- CE-01: PASS — evidence: 引擎表 failures=[]（CE-01 无失败）；rg -n 'no_std' 四个 crate 根 os/kernel/src/lib.rs、os/libs/minix-elf/src/lib.rs、os/kernel-image/src/main.rs、os/kernel-image/src/gates.rs 均声明 #![no_std]；代码集内 std:: 只在 #[cfg(test)] 模块，build.rs 属宿主构建脚本（豁免）
- CE-02: PASS — evidence: 表 Error | errno | C anchor：本代码集没有对外 errno 映射行；rg -n 'errno|EINVAL|ENOMEM|EFAULT' 12 个文件仅命中 os/kernel/src/lib.rs 的 `pub mod errno;` 声明；PageTableError/ElfError/PageSupportError 是启动期内部错误，进入用户态前 fail-fast
- CE-03: PASS — evidence: 引擎表 failures=[]（CE-03 无失败）；硬件名只出现在 os/arch 与架构/启动实现，[HugePages](os/arch/src/arch/paging_ext.rs) 位于 os/arch；通用层接口没有 CR3/PTE/GIC/CSR 一类机制词
- CE-04: PASS — evidence: 引擎表 failures=[]（CE-04 无失败）；rg -n 'Rc<|RefCell<' os/kernel 只命中 #[cfg(test)] 的 MockPortIo 与 test_hooks；BKL 临界区无 sleep/schedule/IPC，[idle](os/kernel/src/lib.rs) 在 halt 前释放 BKL
- CE-05: PASS — evidence: 表：02-design.v4 §Ch3 的 M-1..M-11 每行给出 档位（保留/重设计/[ARCH]）| 理由 | C 源锚点 | 备选与否决 | 当前落点 | delta；落点逐条对到代码（M-4 derive_kern_stack_top、M-5 HugePages、M-8 HigherHalf、M-10 resume、M-11 Step 1）
- CE-06: PASS — evidence: 表：HugePages | 3 架构实现 + MockPaging | 隔离大页机制差异 | 大页阶梯 | PASS；HigherHalf | 3 架构实现 + mock | 进入契约单一落点 | 换栈进入 | PASS；PageSize | 3 个常量 + 两种回退转换 | 封住字节/页数混淆 | 大页阶梯 | PASS；BootWindows | 3 个调用点 | 封住容量与倒序窗口 | 启动窗口 | PASS；SUBTRACTION-TABLE 4 数据行 = 4 个抽象，无占位行
- CE-07: PASS — evidence: 五标签覆盖表：[KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 与 [run_self_boot](os/kernel-image/src/bootface_common.rs) 带齐 @semantic/@c-anchor/@owner/@failure/@test；模块级 //! 首句说明职责（[HugePages](os/arch/src/arch/paging_ext.rs)、[BootAlloc](os/kernel/src/boot_alloc.rs)）；SAFETY 注释写明不变量由谁建立（[BootAlloc](os/kernel/src/boot_alloc.rs) 的页独占与恒等映射，[jump_to_kmain](os/kernel/src/boot/higher_half.rs) 的调用方契约）
- CE-08: PASS — evidence: TEST-DELTA: +0；表：test_boot_flow_identity_and_kernel_map | Step 1/2 映射 | 断言生产 builder 的首尾 PA 与段内偏移 | 删 Step 2 循环即红 | PASS；test_validate_requiring_sources_does_not_borrow_another_inputs_coverage | 权威过滤 | 他源覆盖不得借用 | 去掉 authority 过滤即红 | PASS；test_alloc_fails_closed_on_corrupted_cursor | 游标守卫 | 未对齐游标返回 Err 且不推进 | 删一致性检查即红 | PASS；dtb_bounded_rejects_an_overlap_at_the_kernel_boundary | DTB 边界 | 恰好相邻通过、越一字节拒绝 | 删 kernel-overlap 条件即红 | PASS

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§2.4
- §Ch1. 核心抽象 OK — 依据: body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, fact:fact#F3, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 依据: fact:fact#F1, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2A
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, body-ch12:§2.2A

## Probes
- 未读懂项: 无；27 份必读材料全部读完，设计里的每个符号锚点都能在代码集里找到对应定义
- 结构判定: 设计条目与代码落点一一对上（M-4/M-5/M-7/M-8/M-10/M-11 逐个核过）
- 可删句: 无
- 回读: Ch2 的 J2 与 check-layout.sh 的 L5/L7/L9 三处判据一致

SUBAGENT WORK END
