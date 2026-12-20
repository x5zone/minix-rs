<!-- wf5 {"body_sha": "ac8c85c528a562fad205b129de4614b5f5d3e783ae713992e3c7f766338e5112", "commit": "a988828df1a3797c9355f2b2ab93fedfc978347d", "dispatch": "ses_wf502highecode34design44dbae1807f4", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r34-f5a6ab4f/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r34-f5a6ab4f/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r34", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — 「唯一上界校验」比代码强：Step 1 的映射循环还会断言 `end <= IDENTITY_MAP_END`，`BootWindows::check` 只是唯一的平台物理地址上界校验。 — 把括注改成「唯一平台物理地址上界校验」，或补一句 VA 上限由 Step 1 断言。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: body-ch12:§1.2, body-ch12:§2.4, fact:fact#F1
- §Ch1. 核心抽象 OK — 依据: body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: body-ch12:§1.2, body-ch12:§2.4, body-ch12:§2.5, fact:fact#F3
- §Ch3. 决策清单 OK — 依据: body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.3, fact:fact#F4
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：CE-01 PASS（引擎机械层，failures 为空）；#![no_std] 见 [rust_image_main](os/kernel-image/src/main.rs)、[in_memmap_range](os/kernel-image/src/gates.rs)、[arch_boot_impl](os/kernel/src/lib.rs)、[segment_iter](os/libs/minix-elf/src/lib.rs)；build.rs 是宿主构建脚本，不在目标范围。
- CE-02: PASS — evidence: 表 Error|errno|C anchor：[ElfError](os/libs/minix-elf/src/lib.rs) 是内部解析错误、不对外暴露 errno（C 侧 loadfile_elf32.c 同样只返回错误）；PageTableError 由调用方映射；本代码集无新增 errno 常量，minix3/include/errno.h 仍是唯一错误码集合。
- CE-03: PASS — evidence: 表：CE-03 PASS（引擎机械层，failures 为空）；通用接口 [HigherHalf](os/kernel/src/boot/higher_half.rs) 只谈换栈与入口语义，寄存器/satp 等硬件名只出现在架构实现 [Riscv64HigherHalf](os/kernel/src/arch/riscv64/higher_half.rs)。
- CE-04: PASS — evidence: 表：CE-04 PASS（引擎机械层；rg 'Rc<|RefCell<' os/kernel 的生产命中为零，命中均为 #[cfg(test)]）；[BootAlloc](os/kernel/src/boot_alloc.rs) 用 AtomicU64 并在模块文档限定单线程启动期，BKL 区间无 sleep/schedule/IPC。
- CE-05: PASS — evidence: 表：[derive_kern_stack_top](os/libs/minix-boot/src/kernel_info.rs) | C anchor mpx.S 的 k_initial_stack、head.S 的 multiboot_init | 重设计 | 理由：符号值随形态变 | 备选：wire 携带栈顶（否决：重复算术恒等式） | delta：相对上轮无变化；[resume_additive](os/kernel/src/lib.rs) 同。
- CE-06: PASS — evidence: 表：[HigherHalf](os/kernel/src/boot/higher_half.rs) 有 3 个架构实现 + MockHigherHalf、真实调用点 arch_boot_finish/resume_additive；[HugePages](os/arch/src/arch/paging_ext.rs) 有 3 架构实现 + MockPaging；PageSize 用私有字段 + 校验构造封住非 2 的幂与过小页；SUBTRACTION-TABLE: 0 数据行（本轮无新增抽象）。
- CE-07: PASS — evidence: 表：五标签覆盖 [run_self_boot](os/kernel-image/src/bootface_common.rs)（@semantic/@c-anchor/@owner/@failure/@test 五行齐全）、[KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 同；SAFETY 样本 [place_modules](os/kernel-image/src/bootface_common.rs) 写明不变量由 memmap 与 bump 门建立，而非「caller ensures」。
- CE-08: PASS — evidence: 表：test_segment_iter_filesz_exceeds_memsz_is_err | ELF 段越界守卫 | 断言 Err(FileszExceedsMemsz) | 变异：删守卫 → 红 | PASS；test_first_vm_allocation_never_lands_in_bump_or_root | VM 启动排除 | 交付帧不落 bump/root 且恰 703 帧 | 变异：少一项排除 → 红 | PASS；bootface_bases_match_linker_scripts | 基址漂移 | bootface 与 .ld 逐值对账 | 变异：改任一常量 → 红 | PASS。
- 回读: 必读清单全部读到文件尾（设计 52 行、fact 29 行、body 605 行、代码集 18 份材料；其中 lib.rs 7557 行、kernel_info.rs 1594 行、minix-elf 1223 行）。
- 未读懂处: 无，全部材料读到文件尾，未遇歧义到需要提问的地方。
- 可删句: 无，当前的设计句都承载契约或证据；第 25 行的 MockPaging 句是 J3 次序可测的证据记录。
- 结构判定: 设计 J1–J4、M-1–M-11 与 Ch4 边界主张逐条对到代码集，除上面一条 P3 措辞外未见偏离。

SUBAGENT WORK END
