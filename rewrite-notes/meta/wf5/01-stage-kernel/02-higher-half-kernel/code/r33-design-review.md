<!-- wf5 {"body_sha": "ddd8ead31416683d197ec085077dd59ea540bf7b66023238c3ae88f030530775", "commit": "485485d25b6a45503b5ca29dbfa6c17ea678f3fb", "dispatch": "ses_wf502highecode33design9f4e4393d177", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r33-374b3162/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r33-374b3162/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r33", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- CE-01: PASS — evidence: 表：机械层 failures []，warnings 不含 CE-01；代码集各 crate 根均为 #![no_std]（gates.rs、minix-elf/src/lib.rs、kernel/src/lib.rs），kernel-image/build.rs 属宿主构建脚本例外，kernel 的 std 只在 #[cfg(test)]。
- CE-02: PASS — evidence: 表：Error | errno | C anchor：PageTableError（AllocationFailed/NotSupported/InvalidAddress 等）→ 内部页表错误，不对外映射 Minix errno，无 C 对应；ElfError → 解析器内部错误；ModuleReject → 引导拒收诊断；无自造错误码，本轮无新增 errno 映射。
- CE-03: PASS — evidence: 表：机械层 failures []，warnings 不含 CE-03；硬件名只出现在豁免边界：启动契约（kernel/src/lib.rs 的 Step 1–4 注释与代码、boot/higher_half.rs）与 os/arch 实现（paging_ext.rs），通用接口未新增硬件机制。
- CE-04: PASS — evidence: 表：对 os/kernel 检索 Rc 与 RefCell 只命中 #[cfg(test)] 代码与注释；BKL 区间：scheduler_loop 持锁，idle/finish_and_restore 在 halt/restore 前按 C 释放，boot_alloc 用 AtomicU64 并在注释里声明单线程引导期前提。
- CE-05: PASS — evidence: 表：HugePages | C anchor pg_identity/pg_mapkernel | 重设计 | 策略与机制分离 | 各架构直写大页分支否决 | PASS | 相对上轮无变化；M-1..M-11 每行都有档位、理由、C 锚点、备选与否决、当前落点与 delta（M-11 为扩写，回应 F-66dfbb80510e）。
- CE-06: PASS — evidence: 表：新增抽象 0（本轮设计无新增）| HugePages：三架构实现加 MockPaging，有真实调用点 | HigherHalf：三架构实现加测试 mock | BootWindows：三个调用点，替代 CheckedWindows token | PageSize newtype 封住非 2 的幂与小于 4 KiB | SUBTRACTION-TABLE 数据行 0 等于新增抽象 0，无占位行。
- CE-07: PASS — evidence: 五标签样本 [run_self_boot](os/kernel-image/src/bootface_common.rs) 与 [KernelInfo](os/libs/minix-boot/src/kernel_info.rs)；3 条 path:line：os/kernel-image/src/bootface_common.rs:326、os/libs/minix-boot/src/kernel_info.rs:25、os/kernel/src/boot/higher_half.rs:39；金样本 @failure「Panics/halt on invalid DTB/table/layout/module/param state (fail-closed before handoff)」；SAFETY 段列具体前置（页表已开、kinfo 在当前视图可访问、仅引导 CPU 调用一次）。
- CE-08: PASS — evidence: 表：test | mechanism | assertion | mutation | verdict：in_memmap_range_rejects_overflowing_span | 区间端点溢出 | u64::MAX-3 加 8 判 false | 去掉 checked_add 改裸加会回绕成 true，测试变红 | PASS；test_resume_accepts_consistent_range | 跨镜像游标 | 首次分配 0x7000_3000 | resume 不存 next 则从 base 起，断言变红 | PASS；module_gate_rejects_source_overlapping_bump | 源区间与 bump 相交 | SourceOverlapsBump | 删相交判断返回 None，测试变红 | PASS；linker_scripts_satisfy_boot_alignment_constraints | 三份 .ld 的基址与对齐 | 逐架构字面值 | 改任一 .ld 基址即红 | PASS；test_consume_kbill_kcall_attributes_delta | kcall 归账 | kcall 等于 500 | 不累加则为 0，断言变红 | PASS；TEST-DELTA 不入本轮（设计文档无测试节，测试名对账留待 §5）。
- （无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§1.2
- §Ch1. 核心抽象 OK — body-ch12:§1.1, fact:fact#F3
- §Ch2. 四条不变量 OK — fact:fact#F1, fact:fact#F3, body-ch12:§2.2, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F1, fact:fact#F4, body-ch12:§2.4
- §Ch4. 衔接声明 OK — body-ch12:§1.3, body-ch12:§2.5

## Probes
- 未读懂处: 无；riscv64 higher_half 的 delta 分支、bootface_common 的物理视图约束与 check-layout.sh 的 L0–L10 都已逐段对照。
- 可删句: 无；Ch2 末段三句各自锚定一处代码事实（CheckedWindows 已删、DEVICE 测试、gate 函数边界）。
- 回读: 设计 Ch2/Ch4 引用的 L5/L7/L9/L10 与 check-layout.sh 的编号、判据一一对应。
- 结构判定: 五位置全 OK；设计 52 行覆盖四时刻、四条不变量、M-1..M-11 与衔接声明，无阻断项。

SUBAGENT WORK END
