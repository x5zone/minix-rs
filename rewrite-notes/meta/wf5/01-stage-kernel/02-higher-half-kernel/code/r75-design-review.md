<!-- wf5 {"body_sha": "2a5fb1834aa3ae2ed6718c715ef47e52a4f94d86a46f3033053dc91763539b63", "commit": "d81168c473ee2889cca77ced91240a4c3355e54a", "dispatch": "ses_wf502highecode75design7376bdf0a3c1", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r75-3692044b/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r75-3692044b/inputs/body-ch12-077d9adc.md": 1.0}, "role": "design-review", "round": "r75", "rules": "bd09d2a4b7ff84ca", "unit": "code", "upstream": {"body-ch12": "077d9adce7c1aba6efb168d022d9a9c9fc51005a1c43b6c22dffb94e59a5eefb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§1.1, body-ch12:§2.8
- §Ch1. 核心抽象 OK — body-ch12:§1.1, body-ch12:§1.2, fact:fact#F1, fact:fact#F3
- §Ch2. 四条不变量 OK — fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§1.2, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F1, fact:fact#F4, fact:pre, body-ch12:§2.2, body-ch12:§2.3
- §Ch4. 衔接声明 OK — body-ch12:§1.3, body-ch12:§2.2A 两段式布局：unpaged 段与高半段, body-ch12:§2.4

## Probes
- CE-01: PASS — evidence: 表：引擎机械层 CE-01 PASS（代码集 12 个 os/**/*.rs，failures=[]）；[no_std](os/kernel-image/src/main.rs)、[no_std](os/kernel-image/src/gates.rs) 与 [no_std](os/libs/minix-elf/src/lib.rs) 位于 crate 根，build.rs 属宿主构建脚本豁免。
- CE-02: PASS — evidence: 表：本集无对外 Minix errno 映射新增；启动期内部错误 [PageSupportError](os/arch/src/arch/paging_ext.rs) 仅在 detect_boot_page_support/validate 与 boot_policy 间传递并以 panic/停机收口，不经 syscall 返回错误码。
- CE-03: PASS — evidence: 表：引擎机械层 CE-03 PASS（failures=[]）；通用层 [span_overlaps](os/kernel-image/src/gates.rs)、[HugePages](os/arch/src/arch/paging_ext.rs) 只表达 OS/能力语义，硬件名与编码留在 os/arch 实现及启动契约 [HigherHalf](os/kernel/src/boot/higher_half.rs)。
- CE-04: PASS — evidence: 表：引擎机械层 CE-04 PASS（failures=[]）；[BootAlloc](os/kernel/src/boot_alloc.rs) 用 AtomicU64 并声明 boot 单线程非并发合同，内核无 Rc/RefCell，BKL 临界区无 sleep/schedule/IPC。
- CE-05: PASS — evidence: 表：§Ch3 M-1..M-11 三档表逐行含档位、理由、C 源锚点、备选与否决、落点与 delta；M-3 改标 [ARCH]、M-11 扩写并入 Step 1 PDE 标志偏离，与 §Ch2 的 [ARCH] 偏离声明同文。
- CE-06: PASS — evidence: 表：本轮新增抽象 0 项（SUBTRACTION-TABLE 0 行）；既有 [HigherHalf](os/kernel/src/boot/higher_half.rs) 3 架构实现加 Mock、[HugePages](os/arch/src/arch/paging_ext.rs) 3 架构加 MockPaging、[PlacementPool](os/kernel-image/src/bootface_common.rs) 三类型字段各封住非法态或消除重复，代码集无注释掉的代码与 TODO。
- CE-07: PASS — evidence: 表：代码集 12 文件均有模块级 //! 与 pub 项 ///（引擎 CE-07 PASS）；[KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 与 [run_self_boot](os/kernel-image/src/bootface_common.rs) 带 @semantic/@c-anchor/@owner/@failure/@test 五标签，[land_slice](os/kernel/src/lib.rs) 等 SAFETY 写明不变量建立者。
- CE-08: PASS — evidence: 表：宿主测试 217 条覆盖 J1–J4 与错误路径，如 [build_bootstrap_root_rejects_window_past_va_ceiling](os/kernel/src/lib.rs)（删 ceiling assert 即红）、[huge_page_layout_checks_all_four_static_conditions](os/arch/src/arch/paging_ext.rs)、[module_dest_gate_rejects_kernel_overlap_and_overflow](os/kernel-image/src/gates.rs)、[test_alloc_fails_closed_on_corrupted_cursor](os/kernel/src/boot_alloc.rs)、[kernel_stack_top_rejects_overflow](os/libs/minix-boot/src/kernel_info.rs)；HigherHalf 入口合同由 QEMU kmain_verify 验证。
- 回读: 必读 27 项全文覆盖，设计五节与 fact/body-ch12 及 12 个代码集文件逐条对账，无 P0/P1/P2 发现。
- 结构判定: 设计 Ch1–Ch4 与 02 篇范围/上游结论一致，代码锚点与测试名均可在源码集内复核。

SUBAGENT WORK END
