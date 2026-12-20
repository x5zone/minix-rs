<!-- wf5 {"body_sha": "b6c786d5c5f56f812dfe721e845c37f8fb4e7a5999f7c2ea0f083c4f845306f7", "commit": "91af28da65bf05cd08df4eab503036927c6ad70a", "dispatch": "ses_wf502highecode30design1d111dc98885", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r30-b1585205/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r30-b1585205/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r30", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P3] §02-design.v4 — os/kernel/src/boot/higher_half.rs 的模块注释把 ARM 侧第二次跳转标为 head.S:34-40，但该区间止于 pre_init 调用与注释，真正的换栈与跳转在 head.S:42-46。 — 改引符号 multiboot_init（或把区间改为 head.S:42-46），并按锚点纪律不手写行号。 — 依据: body-ch12:§2.3

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — body-ch12:§1.1, body-ch12:§1.2, body-ch12:§2.8
- §Ch1. 核心抽象 OK — body-ch12:§1.1, fact:fact#F1
- §Ch2. 四条不变量 OK — body-ch12:§1.2, body-ch12:§2.4, fact:fact#F1
- §Ch3. 决策清单 OK — body-ch12:§2.1, body-ch12:§2.2, fact:fact#F4
- §Ch4. 衔接声明 OK — body-ch12:§1.3, fact:fact#F3

## Probes

- CE-01: PASS — evidence: 表：引擎表 failures=[]；#![no_std] 在 crate 根（os/kernel-image/src/main.rs:49、os/kernel-image/src/gates.rs:9、os/kernel/src/lib.rs:11、os/libs/minix-elf/src/lib.rs:41）；rg 'std::|println!' 代码集只在 #[cfg(test)] 块命中（lib.rs:175,6024、boot_alloc.rs:264、minix-elf/src/lib.rs:495），build.rs 是宿主构建脚本不判。
- CE-02: PASS — evidence: 表：Error|errno|C anchor：PageTableError（AllocationFailed/AlreadyMapped/NotSupported）是启动期内部错误、失败即停机，无 errno 出口；PageSupportError 四变体是能力事实错误，不跨用户边界；ElfError 是解析错误，由调用方在系统调用边界映射；本集无自造错误码、无新增映射，故无 C 源锚点（minix3/include/errno.h 不适用）。
- CE-03: PASS — evidence: 表：引擎表 failures=[]；rg 命中集中在 os/arch/** 的 arch trait（[HugePages](os/arch/src/arch/paging_ext.rs)）与启动契约（[HigherHalf](os/kernel/src/boot/higher_half.rs)），通用数据结构（KernelInfo、ELF 解析器）不含硬件名或编码。
- CE-04: PASS — evidence: 表：rg 'Rc<|RefCell<' 代码集 0 命中（os/kernel 仅 misc.rs 的 #[cfg(test)] test_hooks 与 syscall_device.rs 的测试 MockPortIo）；BKL 区间：idle 先 bkl_unlock 再 idle_halt（os/kernel/src/lib.rs:4572-4573），finish_and_restore 先 bkl_unlock 再 restore（lib.rs:4965）；共享状态用 AtomicU64/AtomicUsize 与 BklSection 见证。
- CE-05: PASS — evidence: 表：Ch3 M-1..M-11 每行含档位（保留/重设计/[ARCH]）、C 源锚点、理由、备选与否决、delta（M-11 为扩写，其余相对上轮无变化）；锚点均可解析，如 [resume_additive](os/kernel/src/lib.rs)、[derive_kern_stack_top](os/libs/minix-boot/src/kernel_info.rs)。
- CE-06: PASS — evidence: 表：新增项|实现/调用点|封住的非法态/消除的重复|教学概念账|verdict：本轮无新增抽象；[HugePages](os/arch/src/arch/paging_ext.rs) 有 4 个实现（x86_64/aarch64/riscv64/Mock）与真实调用点，[HigherHalf](os/kernel/src/boot/higher_half.rs) 有 3 个架构实现加测试替身，[PageSize](os/arch/src/arch/paging_ext.rs) 封住非 2 的幂或小于 4 KiB 的尺寸；代码集无过渡实现、注释掉的代码或无主 TODO；SUBTRACTION-TABLE 数据行 0。
- CE-07: PASS — evidence: 表：五标签覆盖 [run_self_boot](os/kernel-image/src/bootface_common.rs)（@semantic/@c-anchor/@owner/@failure/@test）；unsafe 的 SAFETY 都写「不变量由谁建立」（os/kernel-image/src/bootface_common.rs:121、os/kernel/src/boot_alloc.rs:155、os/kernel/src/lib.rs:1484）；模块 //! 首句说职责；金样本引用「@failure Panics/halt on invalid DTB/table/layout/module/param state (fail-closed before handoff).」
- CE-08: PASS — evidence: 表：test|mechanism|assertion|mutation|verdict：dtb_bounded_rejects_an_overlap_at_the_kernel_boundary（[dtb_bounded](os/kernel-image/src/gates.rs)）|DTB-内核相交门|恰好边界接受、越一字节拒绝|把 end<=kern_phys_base 改成 < 即红|PASS；segment_iter_rejects_filesz_greater_than_memsz（[segment_iter](os/libs/minix-elf/src/lib.rs)）|覆盖写守卫|filesz>memsz 出 Err|删该分支即红|PASS；kernel_stack_top_rejects_overflow（[derive_kern_stack_top](os/libs/minix-boot/src/kernel_info.rs)）|栈顶派生|近 u64::MAX 基址 panic|改 saturating_add 即红|PASS；TEST-DELTA: 0（本轮无新增测试）。
- 未读懂处: 无；27 项必读全部读完，设计的每条断言都能落到代码或 C 源锚点。
- 回读: body-ch12 已全读（605 行）；Ch2 的 J2 与三份 .ld 的 ALIGN(0x200000)/ASSERT 对照，L7 的栈顶=__bss_end 与脚本一致，§2.7/§2.8 的 J1–J4 索引与 Ch2 判据列一致。
- 结构判定: 四时刻（Ch1）→ J1–J4（Ch2）→ 11 条决策（Ch3）→ 衔接声明（Ch4）无断链，也无重复表。
- 可删句: 无；M 表每行的备选列都带否决理由，不是空占位。

SUBAGENT WORK END
