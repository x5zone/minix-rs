<!-- wf5 {"body_sha": "eb81a559737aff8c816241d533434953c6ffdfbde0cde5306fda4f6e0bf5387e", "commit": "ca6bde3cb379c893e5db20094931fdc4201b2cf2", "dispatch": "ses_wf502highecode63designb7eb4cfbffc2", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r63-2448eaf6/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r63-2448eaf6/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r63", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- CE-01: PASS — evidence: 表：CE-01 无 failure（warnings 不含 CE-01）；[no_std](os/kernel/src/lib.rs) 与 [no_std](os/kernel-image/src/main.rs) 均在 crate 根声明，build.rs 属宿主构建脚本例外。
- CE-02: PASS — evidence: 表：ElfError（坏 magic/class/phdr/段越界）→ boot 期拒收停机；PageSupportError（坏基页/零物理上界）→ boot 配置错；PageTableError（AllocationFailed/NotSupported）→ boot 分配与能力错；代码集无自造数值错误码，C anchor 为 loadfile_elf32.c 的 loadfile 筛选与 internalize_phdr。
- CE-03: PASS — evidence: 表：CE-03 无 failure；通用接口只用 [HugePages](os/arch/src/arch/paging_ext.rs) 与 PageSize 这类语义类型，CPUID 等硬件名只出现在 os/arch 实现文档与启动契约（豁免边界）。
- CE-04: PASS — evidence: `grep -rn 'Rc<|RefCell<' os/kernel/src` 仅命中 cfg(test)（misc.rs test_hooks、syscall_device.rs MockPortIo）；BKL 区间表：idle 在 idle_halt 前 bkl_unlock、唤醒后重取；finish_and_restore 记账后 bkl_unlock 再 restore；临界区内无 sleep/schedule/IPC。
- CE-05: PASS — evidence: 表：M-1 保留 AT()｜M-2 重设计三脚本｜M-3 重设计 ELF 解析｜M-4 重设计栈顶派生｜M-5 重设计 HugePages｜M-6 重设计 2MiB 收口｜M-7 重设计 additive 恢复｜M-8 重设计换栈跳转｜M-9 重设计 riscv delta｜M-10 重设计 resume 入口｜M-11 [ARCH] 窗口与 PDE 标志；每行有 C anchor、理由、备选与否决、落点、delta（M-11 扩写并回应旧 finding，其余行以上轮无变化声明收口）。
- CE-06: PASS — evidence: 表：PageSize→封住非 2 的幂与小于 4KiB 的页大小；BootPageSupport→3 架构加 mock 的能力快照；HugePages::split_huge→3 架构实现加默认臂；huge_page_layout_is_static→4 个 const 调用点；PlacementPool→2 个 face 调用点；ModuleReject→4 个可构造变体；SUBTRACTION-TABLE 6 行，无占位行。
- CE-07: PASS — evidence: 表：五标签在 [run_self_boot](os/kernel-image/src/bootface_common.rs) 与 [KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 全覆盖；[alloc](os/kernel/src/boot_alloc.rs) 的 SAFETY 写清页由 bump 分配器建立、单线程前提；无 caller ensures / pointer is valid 式空话。
- CE-08: PASS — evidence: 表：test_interrupt_stop_charges_interrupted_process｜quantum/state bucket/cpuavg｜三个计数器相等断言｜去掉 delta 记账即红；test_region_rejects_corrupted_inverted_range｜读取侧一致性守卫｜should_panic BootAlloc::region｜删掉 region 的 is_consistent 即红；test_segment_iter_filesz_exceeds_memsz_is_err｜p_filesz 超 p_memsz 覆写守卫｜Err 断言｜把检查移回单一调用方即红；linker_scripts_satisfy_boot_alignment_constraints｜三份 .ld 基址与对齐｜逐值 assert｜任一基址漂移即红；TEST-DELTA: +0（本轮纯审查，不改代码）。
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, body-ch12:§1.1
- §Ch1. 核心抽象 OK — 依据: §Ch2. 四条不变量, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, fact:fact#F3, body-ch12:§2.4
- §Ch3. 决策清单 OK — 依据: fact:fact#F4, body-ch12:§2.2
- §Ch4. 衔接声明 OK — 依据: §Ch3. 决策清单, body-ch12:§2.5

## Probes
- 结构判定: 设计的 Ch1 索引、Ch2 不变量、Ch3 决策、Ch4 衔接与代码集 12 个文件逐项对应，未发现无落点的决策或未登记的偏离。
- 回读: 重读必读集后核对 J1–J4：三份 .ld 的 AT() 平移、kernel_info 的栈顶派生、五步建表次序与三段跳转 asm 均与设计一致。
- 可删句: 未发现可删句；Ch2 的已知限制与 M-11 的“没有运行期断言”都是诚实登记，有对应代码事实。
- 未读懂处: 无；BootWindows 与 BootPageSupport 分属 lib.rs 与 paging_ext.rs，按上下文已区分。
- 三架构对照: x86_64/aarch64/riscv64 的机制各异（VMA 约定、页大小阶梯、跳转指令），语义同一（J1–J4），设计在 J2、M-2、M-9 处逐处点明。
- TEST-DELTA: +0（本轮为设计审查，不改代码；断言清单见 CE-08）。

SUBAGENT WORK END
