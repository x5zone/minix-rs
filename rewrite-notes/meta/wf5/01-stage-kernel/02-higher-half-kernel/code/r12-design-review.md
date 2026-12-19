<!-- wf5 {"body_sha": "3aa85a8537d81fb4e376db6fc094a8e646da90422b91801d8050303cbedf254b", "commit": "05903c3e1e41bdda17ff188e7c9586d55e7157e3", "dispatch": "ses_wf502highecode12design3578dddc0ff2", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r12-1fab3f49/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r12-1fab3f49/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r12", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P0] §Ch4. 衔接声明 — check-layout.sh 的 L9 在 check_arch 内对三架构一律执行，x86_64 并不例外；x86_64.ld 的 ASSERT 只给上界与 2 MiB 对齐，盖不住 L9 的「跨距恰好等于 KERN_SIZE」 — 把括注改为「L9 三架构同判（跨距须恰好等于 KERN_SIZE），x86_64.ld 的 ASSERT 只是链接期上界兜底」 — 依据: §02-design.v4, §Ch4. 衔接声明
- [P3] §Ch2. 四条不变量 — bootface.rs 与 bootface_a64.rs 的 KERN_SIZE/Image span 文档注释悬空、会并进下一个 pub 项的文档，且 main.rs 的 IMAGE_HEAP 注释仍把字面量指到 bootface.rs（实际在 bootface_common.rs） — 删掉两段悬空注释，并把 main.rs 的指路改为 bootface_common.rs

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch1. 核心抽象 OK — 依据: §02-design.v4, §Ch2. 四条不变量
- §Ch2. 四条不变量 OK — 依据: §02-design.v4, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 依据: §02-design.v4, fact:fact#F1, fact:fact#F4
- §Ch4. 衔接声明 OPEN — 依据: §02-design.v4

## Probes
- CE-01: PASS — evidence: 表：crate 根 no_std 覆盖 kernel-image/src/main.rs、minix-elf/src/lib.rs、kernel/src/lib.rs；arch/src/lib.rs 用 cfg_attr(not(runtime-window), no_std)；std:: 只出现在 #[cfg(test)] 块与 build.rs（宿主脚本，豁免）。
- CE-02: PASS — evidence: 表：ElfError（解析层）、PageSupportError（启动能力）、ModuleReject（引导门）、PageTableError（架构层）都是内部枚举，无自造 errno 编号；代码集内无 E* 错误码字面量，对外 errno 由 minix-errno 消费方映射。
- CE-03: PASS — evidence: 表：CE 机械层 failures 为空；代码集内硬件名只落在 os/arch/**（paging_ext.rs、arch/lib.rs 的 arch trait 与启动常量）和启动契约段（kernel/src/lib.rs 的 boot 路径、kernel-image 入口 asm），通用层接口参数未见 CR3/PTE/TTBR 之类机制名。
- CE-04: PASS — evidence: 表：代码集内 Rc/RefCell 命中 0；内核共享态用 AtomicU64（BootAlloc）、AtomicUsize（ImageBump）、AtomicBool（panic 重入守卫）；调度循环持 BKL，idle 在 halt 前释放、唤醒后重取，临界区内无 sleep/schedule/IPC。
- CE-05: PASS — evidence: 表：§Ch3 M-1..M-11 均含档位/C 源锚点/理由/备选与否决/当前落点/delta 六列；M-11 的 delta 为扩写并并入 Step 1 的 PDE 标志偏离，其余行写相对上轮无变化。
- CE-06: PASS — evidence: 表：HugePages（3 架构实现 + SimPaging，调用点 arch/boot.rs）；HigherHalf（3 架构实现 + mock，调用点 arch_boot_finish/resume_additive）；PageSize（私有字段 + 可失败转换，封住字节数截断）；BootWindows（push 拒空/反向窗口，替掉 CheckedWindows token）；BootAlloc（全局单例 + 测试实例，snapshot 单一算术源）；PlacementPool/SelfBootParams（角色字段防互换）。SUBTRACTION-TABLE: 6 数据行 = 6 项，无占位行；无「单实现 + 单导入者」的 trait。
- CE-07: PASS — evidence: 表：run_self_boot（bootface_common.rs）与 KernelInfo（kernel_info.rs）带 @semantic/@c-anchor/@owner/@failure/@test 五标签；SAFETY 注释写明不变量由谁建立（table_magic_ok 依赖 select_boot_table 的 8 字节对齐与 DRAM 界，land_slice 的不重叠由指针相等守卫保证）。
- CE-08: PASS — evidence: 表：gates::dtb_bounded_rejects_an_overlap_at_the_kernel_boundary（边界半开区间）；kernel_info::test_validate_requiring_sources_does_not_borrow_another_inputs_coverage（authority 过滤）；minix-elf::test_segment_iter_filesz_exceeds_memsz_is_err（共享迭代器护栏）；boot_alloc::test_resume_accepts_consistent_range（跨镜像游标）；kernel::test_interrupt_stop_charges_interrupted_process（quantum/总值/CP_USER 桶）。TEST-DELTA: +193（代码集 #[test] 全量计数：gates 19、kernel_info 56、minix-elf 28、boot_alloc 12、kernel lib 72、paging_ext 6）。
- 未读懂处: 无（全部必读文件已从头读到尾）。
- 可删句: bootface.rs 与 bootface_a64.rs 的悬空 KERN_SIZE/Image span 注释（已在 P3 提出）。
- 回读: check-layout.sh 289-301 行确认 L9 无架构分支，与 §Ch4 的「x86_64 不判」相左。
- 结构判定: 五位置齐全；Ch4 因 L9 事实错误记 OPEN，其余 OK。
SUBAGENT WORK END
