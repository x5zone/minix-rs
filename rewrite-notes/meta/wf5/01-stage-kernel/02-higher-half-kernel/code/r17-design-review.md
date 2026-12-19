<!-- wf5 {"body_sha": "26fa97338a231bc6f4806343ecdf142dd9a67b49e8e8d7c5b29e52054de7648e", "commit": "05fb9a6fc2ca6cebce14c829240a18e8131972ed", "dispatch": "ses_wf502highecode17designfcab5508eb8a", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r17-3a91957b/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r17-3a91957b/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r17", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4, fact:fact#F1, body-ch12:§2.1
- §Ch1. 核心抽象 OK — §Ch1, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §Ch2, fact:fact#F1, fact:fact#F3, body-ch12:§2.4
- §Ch3. 决策清单 OK — §Ch3, fact:fact#F4, body-ch12:§2.2
- §Ch4. 衔接声明 OK — §Ch4, body-ch12:§1.3, body-ch12:§2.5

## Probes
- CE-01: PASS — evidence: 表：failures []（warnings 不含 CE-01）；[rust_image_main](os/kernel-image/src/main.rs)、[arch_boot](os/kernel/src/lib.rs)、[segment_iter](os/libs/minix-elf/src/lib.rs) 所在 crate 均有 no_std 根属性，std 只在 cfg(test) 模块里出现。
- CE-02: PASS — evidence: 表：Error | errno | C anchor：代码集没有对外的 errno 面（boot 失败一律 panic/halt）；[ElfError](os/libs/minix-elf/src/lib.rs)、[PageSupportError](os/arch/src/arch/paging_ext.rs) 是诊断枚举，不映射成 Minix errno；[PageTableError](os/kernel/src/boot_alloc.rs) 直接沿用 arch 错误。
- CE-03: PASS — evidence: 表：rg 硬件名 CR3/CR4/TSS/PTE/MSR/GIC/CSR/EFER/IDT/IOAPIC 在通用层文件零命中；硬件机制只出现在 arch 层与启动契约 [arch_boot](os/kernel/src/lib.rs)。
- CE-04: PASS — evidence: 表：rg Rc/RefCell 类型在内核代码集零命中；共享状态用 Atomic/SyncUnsafeCell 加 BklSection；[idle](os/kernel/src/lib.rs) 在 halt 前释放 BKL、醒来后重新获取，临界区内没有 sleep/schedule/IPC。
- CE-05: PASS — evidence: 表：[resume_additive](os/kernel/src/lib.rs)、[derive_kern_stack_top](os/libs/minix-boot/src/kernel_info.rs)、[HugePages](os/arch/src/arch/paging_ext.rs) 等落点与 Ch3 的 M-1..M-11 的三档、C 锚点、备选与否决、delta 列一一对应（M-11 的 delta 记为扩写并回应 F-66dfbb80510e）。
- CE-06: PASS — evidence: 表：HugePages（多架构实现加调用点）封住「大页能力混进布局策略」；[try_from_bytes](os/arch/src/arch/paging_ext.rs) 封住非 2 的幂或小于 4KiB 的页大小；HigherHalf（3 个真实实现加 mock）由 [arch_boot_finish](os/kernel/src/lib.rs) 单点调用；[build_bootstrap_root_and_enable](os/kernel/src/lib.rs) 用固定容量 BootWindows 加首句 check。SUBTRACTION-TABLE: 4 data rows（HugePages、PageSize、HigherHalf、BootWindows），0 placeholder rows；grep TODO/FIXME 零命中。
- CE-07: PASS — evidence: 表：五标签覆盖 [KernelInfo](os/libs/minix-boot/src/kernel_info.rs)（@semantic/@c-anchor/@owner/@failure/@test）与 [run_self_boot](os/kernel-image/src/bootface_common.rs)；[place_modules](os/kernel-image/src/bootface_common.rs) 的 SAFETY 说明不变量由 memmap 门与独占 bump 区建立；[BootAlloc](os/kernel/src/boot_alloc.rs) 的模块注释首句给职责。
- CE-08: PASS — evidence: 表：test | mechanism | assertion | mutation | verdict：[test_resume_accepts_consistent_range](os/kernel/src/boot_alloc.rs) 跨镜像续游标 | 从 next 续分配 | 忽略 next 即红；[test_segment_iter_rejects_filesz_greater_than_memsz](os/libs/minix-elf/src/lib.rs) ELF 段越界 | Err(FileszExceedsMemsz) | 删迭代器内检查即红；[test_validate_requiring_sources_rejects_an_empty_partition](os/libs/minix-boot/src/kernel_info.rs) 严格来源门 | 空记录 panic | 删 authority 分支即红；[module_gate_rejects_source_overlapping_bump](os/kernel-image/src/gates.rs) 模块源与 bump 重叠 | Some(SourceOverlapsBump) | 删重叠判即红。
- 回读: 必读 28 项全部读完（设计 49 行、fact 29 行、正文 605 行、代码集 13 个 rs 文件与 5 个非 rs 文件），没有跳读。
- 未读懂处: 无。
- 可删句: 未发现死代码、注释掉的代码或无主 TODO。
- 结构判定: 设计 Ch1–Ch4 与代码落点一一对应，五个位置全部 OK。

SUBAGENT WORK END
