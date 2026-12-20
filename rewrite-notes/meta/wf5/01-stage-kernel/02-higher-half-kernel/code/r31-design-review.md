<!-- wf5 {"body_sha": "e835ff11dc6bc6d5d91838823c92ca23eb9186dba0b0bfae174ef65898032241", "commit": "b5aad1521884d44f71805c6075b834018b67abfc", "dispatch": "ses_wf502highecode31design21495e57e05b", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r31-80ef5be4/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r31-80ef5be4/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r31", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- CE-01: PASS — evidence: 表：机械层 failures 为空、warnings 不含 CE-01；crate 根 kernel lib.rs、kernel-image main.rs、minix-elf lib.rs 都有 #![no_std]，gates.rs 亦显式 no_std，其余文件属既有 no_std crate 的模块，build.rs 的 std 按判据豁免。
- CE-02: PASS — evidence: 表：PageTableError 是 arch 内部错误分类（Display 文本，不是 errno 码）| ElfError 是 ELF 解析诊断 | ModuleReject 是启动期拒收原因 | 代码集未新增 Minix errno 码，也没有新增 errno 到 C 锚点的映射。
- CE-03: PASS — evidence: 表：机械层 failures 为空、warnings 不含 CE-03；没有 FAIL 命中，硬件名只在 arch trait、平台层与启动契约的允许面出现。
- CE-04: PASS — evidence: 表：机械层 failures 为空、warnings 不含 CE-04；代码集的 os/kernel 文件无 Rc/RefCell，bump 游标用 AtomicU64，idle 与 finish_and_restore 都在 halt/restore 之前释放 BKL。
- CE-05: PASS — evidence: 表：保留 1 条（M-1）| 重设计 10 条（M-2 至 M-10）| [ARCH] 1 条（M-11）| 11 条都写了 C anchor、理由、备选与否决、当前落点与 delta；M-9 的 C anchor 写明 C 只有 i386/earm 故无对应。
- CE-06: PASS — evidence: 表（SUBTRACTION-TABLE）：HugePages | 3 个架构实现加 MockPaging | 封住大页机制散落各架构，教学概念账见 M-5；HigherHalf | 3 个架构实现加测试 mock | 封住换栈与跳转契约分裂，见 M-8；BootAlloc | 生产 static 加测试实例 | 封住未初始化与倒置区间，见 M-10；BootWindows | 私有定长窗口表 | 拒绝空与倒置窗口，物理上限只在 check 一处判，见 M-11。代码集无 TODO/FIXME，也没有无主注释代码。
- CE-07: PASS — evidence: 表：代码集 12 个文件都有模块级 //! 与 pub 项的 ///；机制级五标签样本见 [run_self_boot](os/kernel-image/src/bootface_common.rs) 与 [KernelInfo](os/libs/minix-boot/src/kernel_info.rs)，@semantic/@c-anchor/@owner/@failure/@test 齐全；SAFETY 注释都说明不变量由谁建立，而不是只写调用方保证。
- CE-08: PASS — evidence: 表：test | mechanism | assertion | mutation | verdict：construction_rejects_non_powers_of_two_and_sub_page_sizes | PageSize 构造 | 非法尺寸返回 None | 去掉 is_power_of_two（M01）| 红；validate_rejects_impossible_static_configurations | 能力快照校验 | 零物理上限与错误基页被拒 | 改判据（M02、M03）| 红；default_split_huge_reports_not_supported | split_huge 默认 | 返回 NotSupported | 改成 Ok(false)（M04）| 红；image_bump_alloc_handles_alignment_exhaustion_overflow_and_zero | 镜像堆 bump | 对齐、耗尽、溢出 | 去掉对齐（M05）| 红；in_memmap_range_rejects_overflowing_span | 区间包含 | 溢出拒收 | 换成 wrapping_add（M06）| 红；bootface_layout_constants_are_pinned | 布局常量 | BUMP 与 KERN_SIZE 字面量 | 改常量（M07、M08）| 红；module_gate_rejects_same_length_basename_and_allows_end_at_bump_start | 模块门 | bump 边界半开 | 把边界改成大于等于（M09）| 红；named_sizes_have_their_byte_values | 命名页尺寸 | 2 MiB 值 | 改位宽（M10）| 红。本轮 test-audit 的 10 条变异实验全部被具名测试杀死。TEST-DELTA: +0（design-review 本轮不改代码）。
- [P3] §Ch3. 决策清单 — M-2 的括注称各 .ld 与 build.rs 头注同列收段/丢弃清单与 OUTPUT_ARCH，实际只有 riscv64.ld 头注列了，x86_64.ld 与 aarch64.ld 头注没有，build.rs 头注却写 each script's head documents its list — 把括注限定为 riscv64.ld，并在代码解冻后同步 build.rs 头注那一句 — 依据: §02-design.v4

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch1. 核心抽象 OK — §02-design.v4, §Ch2. 四条不变量
- §Ch2. 四条不变量 OK — fact:fact#F1, body-ch12:§2.4
- §Ch3. 决策清单 OK — §Ch2. 四条不变量, body-ch12:§2.5
- §Ch4. 衔接声明 OK — body-ch12:§1.3, §Ch3. 决策清单

## Probes
- 结构判定: 设计五节齐全，Ch1 作索引、Ch2 列 J1 至 J4、Ch3 列 M-1 至 M-11、Ch4 声明与 01 篇的边界，与 body-ch12 的章序一致。
- 回读: 三份生产 ELF 实测跨距都是 0x400000，kernel_boot_stack_top 等于 __bss_end，与 KERN_SIZE 及 L7/L9 的判据一致。
- 未读懂处: 无。

SUBAGENT WORK END
