<!-- wf5 {"body_sha": "0e80f626216ece722cf386c382947fea6a93d9fa1a24a3943911e455f2b36dab", "commit": "704fc84d3e7bb7637b3a74bf679576c36f90d828", "dispatch": "ses_wf502highecode28design2e74d7d454a5", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r28-b99be165/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r28-b99be165/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r28", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — 依据: §Ch2. 四条不变量, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 依据: body-ch12:§2.2, body-ch12:§2.3, body-ch12:§2.4, body-ch12:§2.5
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, body-ch12:§2.0

## Probes
- CE-01: PASS — evidence: 表：CE-01 PASS（机械层 failures 为空）；#![no_std] 见 [arch_boot](os/kernel/src/lib.rs)、[rust_image_main](os/kernel-image/src/main.rs)、[module_gate](os/kernel-image/src/gates.rs)；build.rs 是宿主构建脚本，按判据不在目标范围
- CE-02: PASS — evidence: 表：PageTableError|无 errno（[PageTableError](os/arch/src/arch/paging_ext.rs) 是架构内部错误，启动路径内处理）|minix3/include/errno.h；ElfError|无 errno（[ElfError](os/libs/minix-elf/src/lib.rs) 是引导期解析诊断）|无；本代码集无自造对外错误码
- CE-03: PASS — evidence: 表：CE-03 PASS（机械层 failures 为空）；[identity_piece_is_device](os/kernel/src/lib.rs) 只按窗口区间选 PageFlags::DEVICE，硬件编码留在架构层
- CE-04: PASS — evidence: 表：CE-04 PASS（机械层 Rc/RefCell 无命中）；BKL 区间：[scheduler_loop](os/kernel/src/lib.rs) 持 BKL 完成 pick/misc/quantum，[finish_and_restore](os/kernel/src/lib.rs) 在 restore 前解锁，[idle](os/kernel/src/lib.rs) 在 halt 前解锁、唤醒后重取
- CE-05: PASS — evidence: 表：[resume_additive](os/kernel/src/lib.rs)|pre_init|重设计|接收侧不重建活动根|重建会丢已有映射|PASS|相对上轮无变化；[BootAlloc](os/kernel/src/boot_alloc.rs)|kmain 的 add_memmap|重设计|init 委托 resume 续游标|单一 init 跨镜像游标不连续|PASS|相对上轮无变化
- CE-06: PASS — evidence: 表：SUBTRACTION-TABLE：HugePages（[map_huge](os/arch/src/arch/paging_ext.rs)）|三架构实现 + MockPaging|封住大页能力差异|MMU 能力，不新增接口概念|PASS；HigherHalf（[HigherHalf](os/kernel/src/boot/higher_half.rs)）|三架构实现 + MockHigherHalf|封住换栈与跳转差异|无新概念|PASS
- CE-07: PASS — evidence: 表：CE-07 PASS（机械层标签检查通过）；五元组实例：[run_self_boot](os/kernel-image/src/bootface_common.rs) 带 @semantic/@c-anchor/@owner/@failure/@test；SAFETY 写不变量由谁建立，如 [place_modules](os/kernel-image/src/bootface_common.rs)
- CE-08: PASS — evidence: 表：test_boot_flow_identity_and_kernel_map|J3 Step1/2/3|query 断言映射、标志与根|删 Step 2 映射循环→红；test_boot_rejects_unaligned_kern_stack_top|J2/J4 栈顶对齐|should_panic|删对齐断言→红；linker_scripts_satisfy_boot_alignment_constraints|J1/J2 链接约束|逐值解析三份 .ld|基址漂移→红；bootface_bases_match_linker_scripts|M-2 基址对账|include_str 逐值|改常量→红；test_resume_accepts_consistent_range|M-10 续游标|断言 region/used/next|改 resume→红
- 回读: 无；必读集按清单读全，长文件分段读到底
- 结构判定: 设计五节与代码落点逐条对上，本轮无新增偏离

SUBAGENT WORK END
