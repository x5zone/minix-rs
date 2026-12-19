<!-- wf5 {"body_sha": "1612f76171e9438a654474aa4146cef327d0b406e5e3e0b4c881a8fa60cf86e6", "commit": "277621cca12967eaa1333c8fd81a42ed9ad61ee3", "dispatch": "ses_wf502highecode15design6729c386fbc4", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r15-50ca918b/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r15-50ca918b/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r15", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch4. 衔接声明 — os/kernel/src/lib.rs 的注释保留了四处手写行号且都已漂移（lib.rs:656-659 现落在 arch_boot_resume_v1 的 cfg 属性上、smp.rs:134 的 fpu_presence 现为 177、plat/src/lib.rs:60-69 的 TIMER_IRQ 现为 90-114、x86_64/paging.rs:383/399 的 walk_alloc 现为 447） — 改写成符号名或小节名，不写行号（L0 锚点纪律：行号只由工具派生） — 依据: §Ch4. 衔接声明

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch1. 核心抽象 OK — 依据: §Ch2. 四条不变量, fact:fact#F3
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, body-ch12:§2.4
- §Ch3. 决策清单 OK — 依据: body-ch12:§2.1, fact:fact#F4
- §Ch4. 衔接声明 OK — 依据: body-ch12:§2.0, §Ch2. 四条不变量

## Probes
- CE-01: PASS — evidence: 表：CE 机械层 failures=[]（代码集 13 个 os/**/*.rs；warnings 只有 CE-02/05/06/08 报告层语义项）
- CE-02: PASS — evidence: 表：ElfError（TooShort..FileszExceedsMemsz）| 无 Minix errno，boot 诊断 | loadfile_elf32.c 无 errno 返回；ModuleReject（4 变体）| 无 errno，boot 诊断 | 无 C 对应；PageSupportError（4 变体）| 无 errno，boot 诊断 | 无 C 对应；未新增错误码
- CE-03: PASS — evidence: 表：CE 机械层 failures=[]；硬件名命中仅在 os/arch 与启动契约（允许目录），非 arch 文件无命中
- CE-04: PASS — evidence: 表：CE 机械层 failures=[]；os/kernel 无 Rc/RefCell，BKL 临界区无 sleep/schedule/IPC 候选
- CE-05: PASS — evidence: 表：[HugePages](os/arch/src/arch/paging_ext.rs) | pg_identity/pg_mapkernel (pg_utils.c) | 重设计 | 大页策略与机制分离 | 各架构直写分支（否决） | PASS | delta 无变化；[derive_kern_stack_top](os/libs/minix-boot/src/kernel_info.rs) | k_initial_stack (mpx.S)/multiboot_init (head.S) | 重设计 | 符号值随形态变 | wire 携带栈顶（否决） | PASS | delta 无变化；[BootWindows](os/kernel/src/lib.rs) | pg_identity (pg_utils.c) | [ARCH] | 最小窗口+supervisor-only+DEVICE | 全铺 4 GiB（否决） | PASS | delta 扩写
- CE-06: PASS — evidence: 表：[HigherHalf](os/kernel/src/boot/higher_half.rs) 4 实现；[HugePages](os/arch/src/arch/paging_ext.rs) 4 实现；[PageSize](os/arch/src/arch/paging_ext.rs) 封非法尺寸；[PlacementPool](os/kernel-image/src/bootface_common.rs) 封参数换位；[BootWindows](os/kernel/src/lib.rs) 取代 CheckedWindows；无过渡实现/无主 TODO/注释代码 0；SUBTRACTION-TABLE 13 行新增 + 3 行删除、占位行 0（明细见下一行）
- CE-07: PASS — evidence: 表：13/13 代码集 .rs 有模块级 //!；pub 项 /// 覆盖；[KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 与 [run_self_boot](os/kernel-image/src/bootface_common.rs) 带 @semantic/@c-anchor/@owner/@failure/@test 五标签；SAFETY 写明不变量建立者（[BootAlloc](os/kernel/src/boot_alloc.rs) 的 identity 前提、place_modules 的 memmap 门）
- CE-08: PASS — evidence: 表：[test_resume_accepts_consistent_range](os/kernel/src/boot_alloc.rs) 跨镜像游标→续 next 非 base→init 改回 base 起→红；[test_first_vm_allocation_never_lands_in_bump_or_root](os/kernel/src/lib.rs) 引导期排除→703 帧且不落 root/bump→删任一排除→红；[test_segment_iter_filesz_exceeds_memsz_is_err](os/libs/minix-elf/src/lib.rs) ELF 防越界→迭代器自身报 Err→删检查→期望失败；test_boot_flow_identity_and_kernel_map 生产建表→恒等/高半/root 记录→改窗口或标志→query 断言红；J1–J4 均有具名测试或 CI 的 L 断言
- SUBTRACTION-TABLE: HugePages(+1) HigherHalf(+1) PageSize(+1) PageSupport(+1) BootPageSupport(+1) PageSupportError(+1) BootWindows(+1) PlacementPool(+1) SelfBootParams(+1) PreparedJump(+1) ModuleCandidate(+1) ModuleReject(+1) BootAlloc(+1) CheckedWindows(−1) 重复栈顶算术(−1) 两处跳转 cfg(−1)；净 +10；占位行 0
- 三架构: x86_64/aarch64/riscv64 共用同一 BootArch 接口；Step 2b 仅 aarch64，Step 2c 的设备窗口按架构登记；实现各异、语义同一
- 代码锚点: M-1..M-11 的当前落点逐条在代码集里核到（三份 .ld、segment_iter、derive_kern_stack_top、HugePages、resume_additive、HigherHalf、Riscv64HigherHalf、init/resume_boot_pt_alloc、Step 1）
- 未读懂处: 无

SUBAGENT WORK END
