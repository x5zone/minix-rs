<!-- wf5 {"body_sha": "54a2b4cb9b66aad61a296ff3534e52612ac01d9afe8ad54b35c1189c86bb87a5", "commit": "9d0127740548c73f20eaaeb07649e8cd63dbc1a9", "dispatch": "ses_wf502highecode25designfcf39e62c4e9", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r25-3dfdd325/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r25-3dfdd325/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r25", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）
- CE-01: PASS — evidence: 表：机械层 failures 为空、CE-01 不在 warnings；代码集根文件均带 #![no_std]，如 [no_std](os/kernel-image/src/main.rs)、[no_std](os/libs/minix-elf/src/lib.rs)；build.rs 属宿主构建脚本，按判据豁免
- CE-02: PASS — evidence: 表：Error | errno | C anchor：ElfError | 无 errno 号（内部 Result 变体）| minix3/sys/lib/libsa/loadfile_elf32.c；ModuleReject | 无 errno 号（仅串口诊断）| 无；PageSupportError | 无 errno 号（能力事实）| minix3/minix/kernel/arch/i386/pg_utils.c；结论：本设计未新增对外错误码
- CE-03: PASS — evidence: 表：机械层 failures 为空、CE-03 不在 warnings；硬件名只落在 os/arch/** 与启动契约内，通用接口 [HugePages](os/arch/src/arch/paging_ext.rs) 只表达页大小与能力语义
- CE-04: PASS — evidence: 表：机械层 failures 为空、CE-04 不在 warnings；Rc/RefCell 命中均为 cfg(test) 或文档反例，[BootAlloc](os/kernel/src/boot_alloc.rs) 用 AtomicU64 并注明单线程启动前提；BKL 临界区不 sleep/schedule/IPC
- CE-05: PASS — evidence: 表：M-1..M-11 共 11 行，每行含档位（保留/重设计/[ARCH]）、C 源锚点、理由、备选与否决、当前落点与 delta 列；M-11 的 delta 记本轮扩写，其余记相对上轮无变化
- CE-06: PASS — evidence: 表：HigherHalf | 3 实现（x86_64/aarch64/riscv64）| 换栈契约单一落点 | 高半切换 | PASS；HugePages | 3 架构实现 + MockPaging | 非法页大小被 PageSize 拒绝 | 大页能力 | PASS；PageSize | 构造只收 2 的幂且不小于 4KiB | 非法页大小 | 页大小类型 | PASS；PlacementPool | place_modules 唯一调用 | 三个 u64 换序 | 参数角色 | PASS；BootWindows | 3 个调用点 | 反向/空区间 | 恒等窗口 | PASS。SUBTRACTION-TABLE：上表 5 行均为数据行（非占位），行数与本表列出的新增抽象数 5 相等
- CE-07: PASS — evidence: 表：五标签覆盖见 [KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 与 [run_self_boot](os/kernel-image/src/bootface_common.rs)；unsafe 的 SAFETY 写明不变量建立者，如 [BootAlloc](os/kernel/src/boot_alloc.rs) 的零填与 [arch_boot_resume_v1](os/kernel/src/lib.rs) 的 arena 生命周期
- CE-08: PASS — evidence: 表：test | mechanism | assertion | mutation | verdict：test_resume_accepts_consistent_range | 跨镜像续游标 | region/used_bytes 与下一分配等于 next | 去掉 resume 一致性校验 | PASS；bootface_span_literals_are_pinned | KERN_SIZE/BUMP_SIZE 字面量 | include_str 逐字包含 | 改任一字面量 | PASS；test_first_vm_allocation_never_lands_in_bump_or_root | 排除区间 | 穷尽分配后无 bump/root 帧 | 漏掉任一排除项 | PASS；module_gate_rejects_basename_mismatch/zero_length/source_outside_memmap/source_overlapping_bump | 四类拒收 | 每变体精确相等 | 去掉任一 gate | PASS

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, fact:fact#F1
- §Ch1. 核心抽象 OK — 依据: §Ch2. 四条不变量, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §Ch3. 决策清单, fact:fact#F1, body-ch12:§2.4
- §Ch3. 决策清单 OK — 依据: §Ch2. 四条不变量, §Ch4. 衔接声明
- §Ch4. 衔接声明 OK — 依据: §02-design.v4, body-ch12:§1.3

## Probes
- 未读懂处: 无；18 个代码集文件与说明/上游文件全部读完，设计的每条子句都能在代码集里找到落点。
- 可删句: Ch2 的 J2 行信息密度高，但跨度对齐、栈落点、字面量与 ASSERT 兜底互不重复，本轮没有可删项。
- 回读: 三份 .ld 的 AT()/ASSERT 与 check-layout 的 L3c/L4/L5/L7/L9/L10，以及 M-1/M-2/M-6 交叉回读一致。
- 结构判定: 五处位置全部 OK；CE-01..CE-08 均 PASS，本轮无阻断项。

SUBAGENT WORK END
