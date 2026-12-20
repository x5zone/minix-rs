<!-- wf5 {"body_sha": "159589d764aee5f757fc143de95f92498a9622829fe3ce9a6be04eef057a70fc", "commit": "47582522dfa613973c92063c0267d0d0c2baebfc", "dispatch": "ses_wf502highecode45designd47b6b5aacc4", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r45-aa166905/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r45-aa166905/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r45", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照: fact:fact#F1, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.4, body-ch12:§2.5
- §Ch1. 核心抽象 OK — 对照: body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 对照: body-ch12:§1.2, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 对照: fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.1
- §Ch4. 衔接声明 OK — 对照: body-ch12:§1.3, body-ch12:§2.2A

## Probes
- CE-01: PASS — evidence: 表：failures=[]（代码集 12 个 os/**/*.rs）；非 test 代码无 std::/println!，crate 根为 #![no_std]（[SegmentIter](os/libs/minix-elf/src/lib.rs)、[module_gate](os/kernel-image/src/gates.rs)、[run_self_boot](os/kernel-image/src/bootface_common.rs)）；build.rs 是宿主构建脚本，按判据不在目标范围。
- CE-02: PASS — evidence: 表：warnings 含 CE-02、failures=[]；本单元不新增 Minix errno 映射：能力事实错误是 arch 内的 PageSupportError（[HugePages](os/arch/src/arch/paging_ext.rs)），分配失败是既有 PageTableError（[BootAlloc](os/kernel/src/boot_alloc.rs)），无 errno.h 之外的自造错误码，也没有需要 C 锚点的新增 Error→errno 映射。
- CE-03: PASS — evidence: 表：failures=[]（无 CE-03 失败项）；硬件名只出现在启动契约与 #[cfg(target_arch)] 架构分支（[identity_device_windows](os/kernel/src/lib.rs)），通用接口用 PageFlags/PageSize 语义（[HugePages](os/arch/src/arch/paging_ext.rs)）。
- CE-04: PASS — evidence: 表：failures=[]（无 CE-04 失败项）；内核共享数据用 AtomicU64（[BootAlloc](os/kernel/src/boot_alloc.rs)）与 BKL witness（[proc_table_with](os/kernel/src/lib.rs)），生产路径无 Rc/RefCell；BKL 临界区不 sleep/schedule/IPC，[idle](os/kernel/src/lib.rs) 在 halt 前释放 BKL、唤醒后重新获取。
- CE-05: PASS — evidence: 表：warnings 含 CE-05、failures=[]；M-1..M-11 每行都有档位、C 源锚点、理由、备选与否决理由与 delta 列（M-11 为 [ARCH] 且 delta 写明「扩写，并入 Step 1 的 PDE 标志偏离，回应 F-66dfbb80510e」，其余写明相对上轮无变化）。
- CE-06: PASS — evidence: SUBTRACTION-TABLE 4 数据行 = 新增抽象 4（无占位行）：PageSize | 3 架构共用 + 唯一转换点 try_as_usize | 封住字节数/页数互串 | 大页粒度 | PASS；HugePages | x86/arm/riscv 三实现 + [split_huge](os/arch/src/arch/paging_ext.rs) 生产调用点 | 封住大页机制散落各架构 | 大页能力与地址空间布局分离 | PASS；BootWindows | 3 个建根入口 | 封住空/逆序/越界窗口 | 引导窗口表 | PASS；BootAlloc | init/resume 两入口 + [snapshot](os/kernel/src/boot_alloc.rs) | 封住跨镜像游标回退重发 | 引导期 bump 分配 | PASS；无死代码、无注释掉的实现、无无主 TODO。
- CE-07: PASS — evidence: 五标签覆盖样本 [run_self_boot](os/kernel-image/src/bootface_common.rs)（@semantic/@c-anchor/@owner/@failure/@test）与 [KernelInfo](os/libs/minix-boot/src/kernel_info.rs)；模块首句说明职责边界（[BootAlloc](os/kernel/src/boot_alloc.rs) 首句「Boot-stage page table page allocator」）；SAFETY 写「不变量由谁建立」（[table_magic_ok](os/kernel-image/src/bootface_common.rs)：select_boot_table 先保证对齐与 DRAM 内，单 hart）。
- CE-08: PASS — evidence: 表："CE-08": "REPORT"、warnings 含 CE-08、failures=[]；具名测试与变异对位：in_memmap_range_rejects_overflowing_span（删 checked_add 即红）、dtb_bounded_rejects_an_overlap_at_the_kernel_boundary（边界改 < 即红）、module_gate_rejects_source_overlapping_bump（删重叠判即红）、test_resume_rejects_cursor_past_end（删一致性断言即红）、test_segment_iter_filesz_exceeds_memsz_is_err（删 filesz>memsz 守卫即红）、test_kernel_load_simulation_two_segments（期望由 phdr 构造推导）。
- 未读懂处: 无（全部必读文件已从头读到尾）。
- 结构判定: 设计 Ch1–Ch4 与代码集一致，本轮无阻断级发现。

SUBAGENT WORK END
