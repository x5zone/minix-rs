<!-- wf5 {"body_sha": "4299476f6b986bce4c14dbae48a609067381ee46dd04303b30331a8fe1492933", "commit": "0b15cc73223ca4f34cc0d45a120266ce5c7e190a", "dispatch": "ses_wf502highecode13design64233652f69d", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r13-0aac93dc/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r13-0aac93dc/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r13", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, fact:fact#F1, body-ch12:§2.4
- §Ch1. 核心抽象 OK — 依据: §02-design.v4, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F3, body-ch12:§2.1, body-ch12:§2.3, body-ch12:§2.4
- §Ch3. 决策清单 OK — 依据: fact:fact#F4, body-ch12:§2.2, body-ch12:§2.5, body-ch12:§2.7
- §Ch4. 衔接声明 RESOLVED — F-20c876f37f4a — "L9 三架构同判（跨距须恰好等于 `KERN_SIZE`）"

## Probes
- CE-01: PASS — evidence: no_std 边界成立：`#![no_std]` 在 [IMAGE_ALLOCATOR](os/kernel-image/src/main.rs) 所在 crate 根与 [BOOT_ALLOC](os/kernel/src/boot_alloc.rs) 所在 crate 根，os/arch/src/lib.rs 用合法的 `#![cfg_attr(not(feature = "runtime-window"), no_std)]`；`std` 只在 `#[cfg(test)]` 与宿主 build.rs 出现。
- CE-02: PASS — evidence: 表：`PageTableError::AllocationFailed`（boot_alloc 的分配失败，不自造数值码）| [ElfError](os/libs/minix-elf/src/lib.rs)（解析器内部的类型化原因，不是 wire 错误码）| [ModuleReject](os/kernel-image/src/gates.rs)（四个可构造变体的启动拒收原因，非 errno）；集合内没有新增 errno 数值，C 锚点为 minix3/include/errno.h。
- CE-03: PASS — evidence: 通用层接口只表达 OS 语义：[BOOT_IDENTITY_MAP_END](os/arch/src/lib.rs) 是启动恒等窗口的 VA 上界（带 `[ARCH: minimal boot identity windows / supervisor-only / DEVICE flags]`），[HigherHalf](os/kernel/src/boot/higher_half.rs) 只约定「换栈 + 跳到 kmain」不出现寄存器名；硬件名只留在 os/kernel/src/arch/riscv64/higher_half.rs 这类架构实现与启动契约里。
- CE-04: PASS — evidence: 对 13 个代码集文件 `rg 'Rc<|RefCell<'` 无命中；共享启动状态用原子（[BootAlloc](os/kernel/src/boot_alloc.rs) 的 AtomicU64、[BUMP_NEXT](os/kernel-image/src/bootface_a64.rs) 的 AtomicU64）；本单元的 BKL 区间都是单线程启动期（arch_boot_impl / resume_additive 的注释写明），区内没有 sleep/schedule/IPC。
- CE-05: PASS — evidence: 表：设计 Ch3 M-1..M-11 每行都有档位（保留/重设计/[ARCH]）、理由、C 源锚点、备选与否决、当前落点与 delta；M-11 写「扩写…回应 F-66dfbb80510e」，其余写「相对上轮无变化」。
- CE-06: PASS — evidence: 表：HugePages（x86_64/arm64/riscv64/mock 四实现 + Step 2、Step 4、split_huge 真实调用）| PageSize（封住非 2 的幂与小于 4KiB）| BootWindows（取代 CheckedWindows token，私有且只有 check/as_slice）| HigherHalf（三架构 + 测试 mock）| PlacementPool（三个同类 u64 防调换）；无占位行、无注释掉的代码、无无主 TODO。
- CE-07: PASS — evidence: 五标签覆盖：[run_self_boot](os/kernel-image/src/bootface_common.rs) 带 @semantic/@c-anchor/@owner/@failure/@test，[KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 同样五行齐全；模块注释先说职责，SAFETY 都写「不变量由谁建立」（如 [table_magic_ok](os/kernel-image/src/bootface_common.rs) 指明由 select_boot_table 的对齐/范围门建立）。
- CE-08: PASS — evidence: 表：[test_resume_accepts_consistent_range](os/kernel/src/boot_alloc.rs)（resume 游标；变异：删掉游标续接会重发 boot-shim 页而变红）| test_alloc_fails_closed_on_corrupted_cursor（next>end 不分配且不推进游标）| module_gate 四个变体各有反例与 clean 正例 | segment_iter 截断与 filesz>memsz 都断言 Err | bootface_span_literals_are_pinned（KERN_SIZE 漂移不只靠 L9）。
- 未读懂处: 无
- 可删句: 无
- 回读: 设计五节逐条对照三份 .ld、check-layout.sh、higher_half.rs、boot_alloc.rs 与 kernel_info.rs 后无矛盾。
- 结构判定: 设计没有超出代码可支撑的断言，五节都有对应落点。

SUBAGENT WORK END
