<!-- wf5 {"body_sha": "b931764ee4590df6bf9cf8361a020008f6ecf799e9e6eea5516a09f0c8f11dcd", "commit": "93d56a44e5b55a152014f4107183e5a7c3feebfb", "dispatch": "ses_wf502highecode40designa22c3a87c71e", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r40-6a7484d3/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r40-6a7484d3/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r40", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: fact:fact#F1, fact:fact#F3, body-ch12:§1.1
- §Ch1. 核心抽象 OK — 依据: body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, fact:fact#F3, body-ch12:§2.4
- §Ch3. 决策清单 OK — 依据: fact:fact#F4, body-ch12:§2.2, body-ch12:§2.5
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, body-ch12:§2.8

## Probes
- CE-01: PASS — evidence: 表：机械层 CE-01 PASS（failures 空、freeze_failures 空）；[IMAGE_ALLOCATOR](os/kernel-image/src/main.rs)、[segment_iter](os/libs/minix-elf/src/lib.rs) 都在 no_std 镜像里，build.rs 是宿主构建脚本（豁免）
- CE-02: PASS — evidence: 表：代码集没有对外 Minix errno 出口；ElfError（os/libs/minix-elf/src/lib.rs）是解析器内部错误，PageTableError（os/kernel/src/boot_alloc.rs）是启动期页表错误，均未自造 errno
- CE-03: PASS — evidence: 表：机械层 CE-03 PASS（failures 空）；[HugePages](os/arch/src/arch/paging_ext.rs) 在 os/arch 抽象层，[HigherHalf](os/kernel/src/boot/higher_half.rs) 属启动契约（硬件名豁免）
- CE-04: PASS — evidence: 表：机械层 CE-04 PASS（failures 空）；[BootAlloc](os/kernel/src/boot_alloc.rs) 用 AtomicU64 管共享游标，[BklSection](os/kernel/src/lib.rs) 作 BKL witness 约束临界区，内核侧无 Rc/RefCell 跨 CPU
- CE-05: PASS — evidence: 表：Ch3 的 M-1..M-11 每行六列齐全（档位、理由、C 源锚点、备选与否决、当前落点、与上轮 delta），M-11 标 [ARCH]
- CE-06: PASS — evidence: 表：新增项|实现/调用点|封住的非法态|教学概念账|verdict：HigherHalf 三实现加一测试替身；[HugePages](os/arch/src/arch/paging_ext.rs) 三实现；[PageSize](os/arch/src/arch/paging_ext.rs) 封住非 2 的幂与子页；[BootWindows](os/kernel/src/lib.rs) 拒绝反序与空窗口；无死代码、无过渡实现、无无主 TODO
- CE-07: PASS — evidence: [run_self_boot](os/kernel-image/src/bootface_common.rs) 五标签齐全（@semantic/@c-anchor/@owner/@failure/@test），[KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 同样五标签齐全；SAFETY 都写明不变量由谁建立（如 select_boot_table 的对齐与 DRAM 门）
- CE-08: PASS — evidence: 表：test|mechanism|assertion|mutation|verdict：gates::module_gate_*（模块门，字面期望，删门转红）；gates::dtb_bounded_*（DTB 边界，越界与溢出，删 checked_add 转红）；boot_alloc::test_resume_*（跨镜像游标，反序与越界应 panic，删一致性检查转红）；minix-elf::test_segment_iter_*（截断与 filesz 超 memsz 应 Err，改回 continue 转红）；lib::linker_scripts_satisfy_boot_alignment_constraints（三份 .ld 与架构常量对账，改基址转红）；lib::test_boot_flow_identity_and_kernel_map（生产 builder 的映射断言）；verdict PASS
- 未读懂处: 无；必读集全部读完（含 os/kernel/src/lib.rs 7522 行的 7 段）
- 回读: J2 的 2 MiB 收口在三份 .ld 的 ALIGN(0x200000) 加 ASSERT 与 check-layout 的 L5/L9 处一致
- 结构判定: 设计 Ch1–Ch4 与代码集逐条对照，未发现 P0/P1/P2

SUBAGENT WORK END
