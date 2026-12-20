<!-- wf5 {"body_sha": "ded0ee5c2f5b4ef7019c9d1490569065cd32bdae8a2802c8e0a7f0803d696a46", "commit": "321d0d67e5808a51d50f5a9c5c66a8e5e30107e8", "dispatch": "ses_wf502highecode37designcef9e0019e2c", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r37-42f3c837/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r37-42f3c837/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r37", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — §02-design.v4, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — fact:fact#F1, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F1, fact:fact#F4, body-ch12:§2.2, body-ch12:§2.3
- §Ch4. 衔接声明 OK — body-ch12:§1.3, body-ch12:§2.7, body-ch12:§2.8

## Probes
- CE-01: PASS — evidence: 表：机械层 failures=[]；#![no_std] 见 [no_std](os/kernel-image/src/main.rs)、[no_std](os/kernel-image/src/gates.rs)、[no_std](os/kernel/src/lib.rs)、[no_std](os/libs/minix-elf/src/lib.rs)；非 test 代码无 std:: 与 println!（lib.rs 的两处 std:: 都在 cfg(test) 模块内）；build.rs 是宿主构建脚本，按判据例外。
- CE-02: PASS — evidence: 表：ElfError（解析）| PageTableError（arch 层）| PageSupportError（能力事实）都不携带 errno 数值；对外 Minix errno 映射集中在 os/kernel/src/errno.rs（代码集外，C 锚点 minix3/include/errno.h）；代码集内无自造错误码。
- CE-03: PASS — evidence: 表：机械层 failures=[]；通用层类型与签名无 CR3/CR4/PTE/MSR/GIC/CSR/EFER/IDT/IOAPIC 泄漏，硬件操作留在 arch 实现与启动契约；[build_bootstrap_root_and_enable](os/kernel/src/lib.rs) 只经 A::Paging/A::DirectMap 抽象。
- CE-04: PASS — evidence: 表：代码集 grep Rc/RefCell 为空；共享数据用 SyncUnsafeCell/AtomicU64/AtomicUsize（[BOOT_ALLOC](os/kernel/src/boot_alloc.rs)、[CURRENT_ROOT_PHYS](os/kernel/src/lib.rs)、[IMAGE_ALLOCATOR](os/kernel-image/src/main.rs)）；BKL 区间：kmain 取锁 → smp_init 的 UNLOCK/等待/LOCK 舞步 → scheduler_loop 持锁；[idle](os/kernel/src/lib.rs) 与 [finish_and_restore](os/kernel/src/lib.rs) 在 halt/restore 前释放，trap 入口重取。
- CE-05: PASS — evidence: 表：02-design.v4 Ch3 的 M-1..M-11 每行都有档位（保留/重设计/[ARCH]）、C 源锚点、理由、备选与否决、当前落点与 delta 列；M-11 的 delta 写明「扩写，并入 Step 1 的 PDE 标志偏离，回应 F-66dfbb80510e」。
- CE-06: PASS — evidence: 表：HugePages 在 os/arch 内有 3 个架构 impl 加 MockPaging，split_huge 有 harden_kernel_text 与 VM 装载的真实调用；HigherHalf 有 3 个架构 impl 加 MockHigherHalf，arch_boot_finish/resume_additive 调用；PageSize 封住非 2 的幂与小于 4 KiB；BootWindows 用 PhysRange 封住端点倒置；无过渡实现、注释掉的代码或无主 TODO。
- CE-07: PASS — evidence: 表：模块 //! 首句说职责（[segment_iter](os/libs/minix-elf/src/lib.rs)、[KernelInfo](os/libs/minix-boot/src/kernel_info.rs)）；[KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 与 [run_self_boot](os/kernel-image/src/bootface_common.rs) 带 @semantic/@c-anchor/@owner/@failure/@test 五标签；SAFETY 写明不变量由谁建立（[alloc](os/kernel/src/boot_alloc.rs) 的零填页、[table_magic_ok](os/kernel-image/src/bootface_common.rs) 的读取边界）。
- CE-08: PASS — evidence: 表：test_store_kernel_info_lands_firmware_slices（landing：断言指针重指向 .bss，删 land_slice 即红）| test_resume_accepts_consistent_range（跨镜像续游标：断言下一分配续在 0x7000_3000，退回 init 语义即红）| test_validate_requiring_sources_does_not_borrow_another_inputs_coverage（authority 过滤：去掉过滤即接受）| bootface_bases_match_linker_scripts（.ld 与 bootface 常量逐值对账，改字面量即红）；TEST-DELTA: +0（未见测试增删）。
- 结构回读: 设计五节（总轴与 Ch1–Ch4）逐节对照代码集：J1–J4 的判据在 check-layout.sh 与三份 .ld 里可复核，M-1..M-11 的当前落点全部命中；没有需要 OPEN 的契约偏离。

SUBAGENT WORK END
