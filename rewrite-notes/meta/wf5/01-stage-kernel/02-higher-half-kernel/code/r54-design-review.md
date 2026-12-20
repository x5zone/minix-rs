<!-- wf5 {"body_sha": "148d2c7bc54f16d210b54f0eb78b152de62fe0f95438b280ca79fa41e8f5fab6", "commit": "3a9c9307f90be5f63afdb2a6cbcaa17f09c63645", "dispatch": "ses_wf502highecode54designe22981ec8e70", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r54-1223ca71/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r54-1223ca71/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r54", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

（无）

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch1. 核心抽象 OK — §02-design.v4, §Ch2. 四条不变量
- §Ch2. 四条不变量 OK — fact:fact#F1, body-ch12:§2.4
- §Ch3. 决策清单 OK — §Ch2. 四条不变量, §Ch4. 衔接声明
- §Ch4. 衔接声明 OK — §Ch3. 决策清单, body-ch12:§1.3

## Probes

- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs；机械层 failures: []、warnings 不含 CE-01；crate 根 #![no_std]（main.rs、gates.rs、minix-elf、kernel lib 显式；paging_ext/kernel_info/bootface 属各自 no_std crate）；build.rs 是宿主构建脚本，按判据豁免
- CE-02: PASS — evidence: 表：Error | errno | C anchor：PageSupportError::InvalidBasePageSize / InvalidPhysAddrLimit | 无（内部能力错误，不进入 Minix errno 集） | 无；PageTableError、ElfError、ModuleReject 同为内部错误变体；本单元无对外错误码新增，无自造 errno
- CE-03: PASS — evidence: 表：代码集 12 个 os/**/*.rs；机械层 failures: []、warnings 不含 CE-03；os/arch/**（paging_ext.rs）与启动契约豁免；kernel 侧硬件名只出现在启动路径注释里，接口与类型名不携带硬件名
- CE-04: PASS — evidence: 表：代码集 12 个 os/**/*.rs；机械层 failures: []、warnings 不含 CE-04；os/kernel 生产代码无 Rc/RefCell 跨 CPU，共享状态用 Atomic（boot_alloc 的 AtomicU64、ImageBump 的 AtomicUsize）；scheduler_loop 持 BKL，idle 先 bkl_unlock 再 idle_halt，临界区内无 sleep/schedule/IPC
- CE-05: PASS — evidence: 表：02-design.v4 Ch3 的 M-1..M-11 七列齐备（决策 | 档位 | 理由 | C 源锚点 | 备选与否决 | 当前落点 | delta）；档位为保留 M-1、重设计 M-2..M-10、[ARCH] M-11；C 锚点均可解析（kernel.lds、mpx.S、head.S、pg_utils.c、pre_init.c、loadfile_elf32.c、main.c）；delta 列 M-11 写明「扩写，并入 Step 1 的 PDE 标志偏离，回应 F-66dfbb80510e」，其余行「—」，并有「除 M-11 外本轮无变化」的汇总
- CE-06: PASS — evidence: 表：本轮 design delta 仅 M-11 说明扩写，无新增抽象；既有抽象均有真实实现/调用点：HugePages（x86_64/arm64/riscv64/mock 四实现）、HigherHalf（三架构 + Mock）、PlacementPool（两个自举面）、PreparedJump（enter_kernel_image_v1 的唯一解构点）；无过渡实现、注释掉的代码或无主 TODO；SUBTRACTION-TABLE 数据行 = 0 = 新增抽象 0，无占位行
- CE-07: PASS — evidence: 表：五标签覆盖 [run_self_boot](os/kernel-image/src/bootface_common.rs)（@semantic/@c-anchor/@owner/@failure/@test）与 [KernelInfo](os/libs/minix-boot/src/kernel_info.rs)；样本 os/kernel-image/src/bootface_common.rs:291-295、os/libs/minix-boot/src/kernel_info.rs:25-29、os/kernel/src/boot/higher_half.rs:31；金样本：「Shared direct-boot producer flow that builds a validated BootReport and hands it to arch boot.」；SAFETY 注释均写不变量由谁建立，无 caller-ensures 空话
- CE-08: PASS — evidence: 表：test | mechanism | assertion | mutation | verdict：boot_alloc::test_resume_accepts_consistent_range | 跨镜像游标续接 | 首次分配落在 next、used_bytes=0x3000 | 删去 resume 的游标存储→首配落在 base→红 | PASS；boot_alloc::test_region_rejects_corrupted_inverted_range | 读取侧一致性守卫 | valid resume 后直写 end→region panic | 删 region 的 is_consistent→不 panic→红 | PASS；gates::module_gate_rejects_source_overlapping_bump | 模块源与 bump 相交 | Some(SourceOverlapsBump) | 删相交分支→None→红 | PASS；kernel_info::test_validate_requiring_sources_accepts_reserved_only_coverage | reserved 覆盖臂 | 仅 reserved 覆盖时通过 | 删「|| covered(reserved_regions)」→panic→红 | PASS；paging_ext::bad_base_arch::detect_rejects_non_page_size_base | 非法基页 | Err(InvalidBasePageSize) | 删 try_from_usize 检查→Ok→红 | PASS；gates::bootface_bases_match_linker_scripts | 字面量漂移 | face 与 .ld 逐值相等 | 改 bootface 的 KERN_PHYS_BASE→不等→红 | PASS；命令侧：SKIP_BUILD=1 bash os/kernel-image/check-layout.sh all → CHECK-LAYOUT=PASS（L0–L10，三架构）
- 必读覆盖: 27/27 项全读（含重复列出的 code-excellence；design、fact、body-ch12 与 18 个代码文件均从首行读到末行）
- 结构判定: Ch1 只作四时刻索引，J1–J4 表集中在 Ch2 且带「时刻」列，没有重复表
- 对账: check-layout.sh 的 arch_expect 三行与三份 .ld 基址逐一相等（x86_64 ffff800000000000/200000；aarch64 ffff800000000000/40200000；riscv64 ffffffc000000000/80200000）
- 反例: boot_alloc 的 region() 负例是 valid resume 后直接破坏 end/next，钉的是读取侧守卫，不是 resume 的重复拒绝
- 删法: 删掉 validate_view 的「|| covered(reserved_regions)」臂，test_validate_requiring_sources_accepts_reserved_only_coverage 变红
- 变异: 改 bootface_common::KERN_SIZE 字面量，gates::bootface_layout_constants_are_pinned 与 check-layout 的 L9 同时变红
- 回读: riscv64 跳转的 bltu 探针（t3=当前 PC，t4=kern_virt_base）与 M-9「direct/resume 两条路径 PC 视图不同」一致
- 已知限制: 32 位 PageSize::try_as_usize 的 None 臂在 64 位宿主不可达，按设计登记为已知限制

SUBAGENT WORK END
