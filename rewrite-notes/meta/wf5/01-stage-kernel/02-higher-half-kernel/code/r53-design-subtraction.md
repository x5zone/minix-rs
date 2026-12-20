<!-- wf5 {"body_sha": "0e4ef0787b5c42b287ed467ee893b7f3b00e08f845731aff112f7da6f664ffe6", "commit": "dc358e341a907c528553912a55ab718e2fd7e214", "dispatch": "ses_wf502highecode53design1a340bb0371e", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r53-5b54c603/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r53-5b54c603/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r53", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — J2 的括注「C 侧 `pg_mapkernel` 按 4MB 大页向上取整」只对 i386 成立：earm 的同名函数按 `ARM_SECTION_SIZE`（1 MB）步进（`minix3/minix/kernel/arch/earm/pg_utils.c:184`、`minix3/minix/include/arch/earm/include/vm.h:27`），正文 §2.2A.3 也明确 i386 的判据不能直接套用到 ARM；改为「i386 的 `pg_mapkernel` 按 4MB 大页向上取整（earm 按 1MB section）」后语义覆盖不减。 — 给该括注加 i386 限定（必要时补 earm 半句）。 — 依据: body-ch12:§2.2A, §02-design.v4
- [P3] §Ch3. 决策清单 — M-8 的 16 字节栈顶对齐断言有两份同谓词拷贝：`boot_validate_and_prepare`（`os/kernel/src/lib.rs:867`）先断言，`checked_kern_stack_top`（`os/kernel/src/boot/higher_half.rs:36`）在跳转前再断言一次；族内各层已核完：`derive_kern_stack_top`（唯一算术，保留）、`KernelInfo::kern_stack_top`（多读者，保留）、`checked_kern_stack_top`（包装 + 重复断言）、三架构 jump（`os/kernel/src/arch/{x86_64,aarch64,riscv64}/higher_half.rs`）、`kmain_verify` 的入口 SP 检查（不同谓词，保留）；删掉 checked 后三架构 jump 直接用 `kinfo.kern_stack_top()`，预检的宿主负例 `test_boot_rejects_unaligned_kern_stack_top` 仍在。 — 删除 `checked_kern_stack_top` 及其宿主负例、改三处调用，并把 M-8 行与「M-8 的栈顶对齐断言由 `checked_kern_stack_top` 提供宿主负例」改成「预检断言 + 入口 SP 检查」。 — 依据: §02-design.v4, §Ch2. 四条不变量

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: fact:fact#F1, fact:fact#F4, body-ch12:§1
- §Ch1. 核心抽象 OK — 依据: §02-design.v4, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §02-design.v4, body-ch12:§2.2A, body-ch12:§2.4
- §Ch3. 决策清单 OK — 依据: §02-design.v4, fact:fact#F1, fact:fact#F4
- §Ch4. 衔接声明 OK — 依据: §02-design.v4, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：failures 为空；代码集 crate 根维持 no_std 边界（kernel-image/src/main.rs、minix-elf/src/lib.rs、gates.rs 均为 `#![no_std]`，kernel/src/lib.rs 为 `#![no_std]` + `cfg(test)` std）。
- CE-03: PASS — evidence: 表：failures 为空；硬件名只出现在 arch 实现与启动契约（main.rs 入口 asm、riscv64/higher_half.rs、各 arch paging 实现）。
- CE-04: PASS — evidence: 表：failures 为空；内核侧共享状态用 AtomicU64（boot_alloc）或单线程 boot 独占值，代码集内未见 Rc/RefCell 跨 CPU。
- CE-06: PASS（本角色轴）— 12 文件逐个过减法：HugePages（x86_64/arm64/riscv64/Mock 多实现）、HigherHalf（三架构 + Mock）、BootArch（四实现）都不是单实现单导入；PageSize 封住字节数/页数/移位混用；BootPageSupport<A> 的 PhantomData 绑定 detect 的 A；PlacementPool/SelfBootParams 用类型字段防换位；BootAlloc 的六个自由函数是全仓数十调用点的模块 API，删掉只会把全局实例暴露给调用者。SUBTRACTION-TABLE 未随本轮输入提供，无法做行数对账，只按代码集清点。
- CE-02: PASS（note）— evidence: 表：warnings 含 CE-02、failures 为空；PageSupportError 只服务启动期校验并以 panic 文本落地，不跨 syscall 边界。
- CE-05: PASS（note）— evidence: 表：warnings 含 CE-05；M-1..M-11 每行都有档位、C 锚点、备选与否决、当前落点，delta 由「除 M-11 外，本轮决策相对上轮无变化」总述承担。
- CE-08: 移交 test-audit（note）— evidence: 表：warnings 含 CE-08；断言强度与测试有效性不属本角色轴。
- 删法: §Ch3 M-8 — checked_kern_stack_top 与 boot_validate_and_prepare 的 16 字节断言同谓词同值，可删前者；jump 直接用 kinfo.kern_stack_top()，预检与 kmain_verify 仍覆盖该不变量。

SUBAGENT WORK END
