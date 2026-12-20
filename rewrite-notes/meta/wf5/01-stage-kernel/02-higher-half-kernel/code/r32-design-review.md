<!-- wf5 {"body_sha": "302e2dd5adde6442be1e39c3e234317d4264142ea4ca24246bffd44a86f3ba25", "commit": "a36b8bc5f85e3bbf3a90ac9dd24dcb2ab63edff4", "dispatch": "ses_wf502highecode32design408792a4b31c", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r32-28e84746/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r32-28e84746/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r32", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）
- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs；机械层 failures 为空且 CE-01 不在告警清单；[SegmentIter](os/libs/minix-elf/src/lib.rs) 所在 crate 根为 `#![no_std]`（minix-elf/src/lib.rs:41），kernel-image bin 根 `#![no_std]`（main.rs:49），gates lib 根 `#![no_std]`（gates.rs:9）；`#[cfg(test)] extern crate std` 是显式例外。
- CE-02: PASS — evidence: 表：Error | errno | C anchor：PageSupportError→无 errno（启动期能力事实，validate 失败即 panic；C anchor minix3/minix/kernel/arch/i386/pre_init.c:pg_identity 的前置断言）｜PageTableError→无 errno（boot bump 耗尽 AllocationFailed 即 panic；C anchor minix3/minix/kernel/arch/i386/pg_utils.c:pg_mapkernel）｜ElfError→无 errno（引导期解析 fail-closed；C anchor minix3/sys/lib/libsa/loadfile_elf32.c:loadfile）｜代码集未定义任何 errno 常量，`pub mod errno` 的集合在本代码集之外。
- CE-03: PASS — evidence: 表：机械层 failures 为空且 CE-03 不在告警清单；通用层接口 [HugePages](os/arch/src/arch/paging_ext.rs) 只表达大页语义（PageSize/PageFlags/PageTableError），硬件名只出现在 os/arch 豁免区与启动契约文件（main.rs、三份 .ld、check-layout.sh）。
- CE-04: PASS — evidence: 表：代码集 12 文件的 `Rc<|RefCell<` 检索无命中（机械层 CE-04 无 FAIL）；BKL 区间：idle 在 idle_halt 前 bkl_unlock、finish_and_restore 在 restore_to_user 前 bkl_unlock，临界区内无 sleep/schedule/IPC。
- CE-05: PASS — evidence: 表：Ch3 M-1..M-11 每行含 档位（保留/重设计/[ARCH]）| 理由 | C 源锚点 | 备选与否决 | 当前落点 | delta；C 锚点逐条在 minix3 树内可解析（kernel.lds、loadfile_elf32.c、mpx.S、head.S、pg_utils.c、pre_init.c、main.c）。
- CE-06: PASS — evidence: 表：新增项 | 实现/调用点 | 封住的非法态/消除的重复 | 教学概念账 | verdict：HugePages（含 split_huge）| AArch64Paging/X86_64Paging/Riscv64Paging/SimPaging 四个行为不同实现 + 启动映射调用 | 策略与机制不耦合 | 大页能力只在一个 trait | PASS；HigherHalf | 三架构实现 + MockHigherHalf | 统一换栈跳转契约 | 同一语义、三种机制 | PASS；PageSize | try_from_bytes/try_from_usize 构造 | 非 2 的幂或小于 4 KiB 不可表示 | 类型防混淆 | PASS；BootWindows | 三个建根调用点 | 未校验窗口不可传入 | 上界一次校验 | PASS；代码集无 TODO/FIXME/注释掉的代码。
- CE-07: PASS — evidence: 模块级 `//!` 覆盖 12/12 文件；五标签在 [run_self_boot](os/kernel-image/src/bootface_common.rs) 与 [KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 齐全（@semantic/@c-anchor/@owner/@failure/@test）；unsafe 块均有 SAFETY 并写明不变量来源（如 boot_alloc.rs 的 bump 区间与单线程前提）；注释为英文、解释为什么。
- CE-08: PASS — evidence: 表：test | mechanism | assertion | mutation | verdict：linker_scripts_satisfy_boot_alignment_constraints｜三份 .ld 的基址与对齐｜逐值断言｜改任一基址或删 ALIGN(0x200000) 变红｜PASS；bootface_bases_match_linker_scripts｜bootface 常量对 .ld｜逐值相等｜改 KERN_PHYS_BASE 变红｜PASS；test_segment_iter_truncated_mid_segment_is_err｜ELF 装载错误路径｜Err(SegmentOutOfBounds)｜把错误改回 continue 变红｜PASS；test_resume_accepts_consistent_range｜跨镜像续游标｜从 next 继续分配｜resume 存 base 变红｜PASS；kernel_stack_top_rejects_overflow｜栈顶派生｜checked_add panic｜去掉 checked_add 变红｜PASS；test_boot_flow_identity_and_kernel_map｜Step1/Step2 映射与标志｜PA 与 USER/DEVICE 位查表｜id_flags 加 USER 变红｜PASS；TEST-DELTA 由 test-audit 角色对照 §5 主张另账，本角色不判 Ch5。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — fact:fact#F4, body-ch12:§2.2
- §Ch1. 核心抽象 OK — body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — fact:fact#F1, body-ch12:§2.4
- §Ch3. 决策清单 OK — body-ch12:§2.1, body-ch12:§2.5
- §Ch4. 衔接声明 OK — body-ch12:§1.3

## Probes
- 结构判定: 全量重判五节：Ch1 索引 → Ch2 J1–J4 → Ch3 M-1..M-11 → Ch4 衔接，逐条对到代码集与 check-layout L0–L10，无新的阻断或应修项。
- 可删句: 未发现可删句；§Ch1 的索引句与 Ch2 的时刻列不重复。
- 回读: 02-design.v4 与 fact F1/F3/F4、body-ch12 §2.1/§2.4/§2.5 互读，未发现矛盾。
- 上游旁注: rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md 仍写 BootWindows::check 返回 CheckedWindows，而 os/kernel/src/lib.rs 已无该 token（check 返回 ()）；属 01 篇范围，不在本单元 verdict。

SUBAGENT WORK END
