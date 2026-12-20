<!-- wf5 {"body_sha": "dc29044ac947d79084d01e82917f9eb9b040ea01354e05e4117ee78627f1acd7", "commit": "c011a41566616a2e348f8a46dd578b630e54f53c", "dispatch": "ses_wf502highecode27design43753b94ecf6", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r27-234da35c/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r27-234da35c/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r27", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- CE-01: PASS — evidence: 表：failures=[]，warnings 只列 CE-02/05/06/08；[segment_iter](os/libs/minix-elf/src/lib.rs) 所在 crate 根为 #![no_std]，[rust_image_main](os/kernel-image/src/main.rs) 所在 bin 只用 alloc 与 core，非 test 代码无 std::/println!
- CE-02: PASS — evidence: 本单元无 syscall 面新增错误码；[PageSupportError](os/arch/src/arch/paging_ext.rs) 是启动期能力事实错误、只经 panic 消费，[ElfError](os/libs/minix-elf/src/lib.rs) 是解析错误而非 errno，两者都不冒充 Minix errno
- CE-03: PASS — evidence: 表：failures=[]，CE-03 不在 warnings；[identity_piece_is_device](os/kernel/src/lib.rs) 只表达 2 MiB 窗口语义，硬件名留在 os/arch/** 与启动契约注释
- CE-04: PASS — evidence: 表：failures=[]，CE-04 不在 warnings；[BootAlloc](os/kernel/src/boot_alloc.rs) 用 AtomicU64 承载游标，[account_interrupt_stop_with](os/kernel/src/lib.rs) 以 BklSection 见证 BKL，无 Rc/RefCell
- CE-05: PASS — evidence: Ch3 的 M-1..M-11 每行含档位、C 锚点、理由、备选与否决、delta；例 [resume_additive](os/kernel/src/lib.rs) 对应 M-7（重设计，landmarks: Option），[derive_kern_stack_top](os/libs/minix-boot/src/kernel_info.rs) 对应 M-4
- CE-06: PASS — evidence: 本轮无新增抽象；既有 [HugePages](os/arch/src/arch/paging_ext.rs) 有 5 个实现，[HigherHalf](os/kernel/src/boot/higher_half.rs) 有 3 个实现 + Mock，[PageSize](os/arch/src/arch/paging_ext.rs) 封住非 2 幂页大小；SUBTRACTION-TABLE: 0 数据行（无新增），无占位行
- CE-07: PASS — evidence: [KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 与 [run_self_boot](os/kernel-image/src/bootface_common.rs) 带 @semantic/@c-anchor/@owner/@failure/@test 五标签；模块级 //! 说明职责，unsafe 的 SAFETY 写的是不变量由谁建立
- CE-08: PASS — evidence: TEST-DELTA: +0（全量轮无新增）；[module_gate_rejects_source_overlapping_bump](os/kernel-image/src/gates.rs)、[test_resume_accepts_consistent_range](os/kernel/src/boot_alloc.rs)、[test_segment_iter_filesz_exceeds_memsz_is_err](os/libs/minix-elf/src/lib.rs)、[test_first_vm_allocation_never_lands_in_bump_or_root](os/kernel/src/lib.rs) 都断言具体机制，删对应生产分支即红
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单、§Ch4. 衔接声明
- §Ch1. 核心抽象 OK — 对照 §02-design.v4、body-ch12:§1.1、fact:fact#F3
- §Ch2. 四条不变量 OK — 对照 §02-design.v4、body-ch12:§2.4、body-ch12:§2.5、fact:fact#F1
- §Ch3. 决策清单 OK — 对照 §02-design.v4、fact:fact#F2、fact:fact#F4、body-ch12:§2.2A 两段式布局：unpaged 段与高半段
- §Ch4. 衔接声明 OK — 对照 §02-design.v4、body-ch12:§1.3、body-ch12:§2.8

## Probes
- 未读懂处: 无；必读集 27 项全部读毕，lib.rs 7517 行按段读完
- 可删句: 无；设计文档每节都能落到代码或检查脚本上
- 回读: J2 的 L7 判据与三份 .ld 的 kernel_boot_stack_top→__bss_end→ALIGN(0x200000) 顺序逐条对上
- 结构判定: 五节结构成立，Ch1 只作索引、不重复 Ch2 的时刻表

SUBAGENT WORK END
