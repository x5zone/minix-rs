<!-- wf5 {"body_sha": "c44ddd85c8cd20640ad5b95744320648a95bcd0ae19d09d9bb8a259a74d29a5e", "commit": "a660a6708939c0a2254b0992b5359c7781cba8cd", "dispatch": "ses_wf502highecode59design805ea1c1a53f", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r59-1e5072e2/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r59-1e5072e2/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r59", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — 设计写「页大小文字量统一读 minix_boot::BUMP_PAGE_SIZE」，但 `kernel_image_gates::module_dest_ok` 仍用 4096 计算模块目标页跨度：调用方按 `BUMP_PAGE_SIZE` 取整得到 `pages`，这里却乘 4096，常量一旦变化重叠检查就会少算并静默放行 — 把 `module_dest_ok` 的 4096 换成 `minix_boot::BUMP_PAGE_SIZE`（对应测试同步用同一常量），或把设计句限定为括号里那三处 — 依据: §Ch2. 四条不变量, body-ch12:§2.2

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — fact:fact#F1, fact:fact#F4, body-ch12:§1.1
- §Ch1. 核心抽象 OK — fact:fact#F3, body-ch12:§1.2
- §Ch2. 四条不变量 OK — fact:fact#F1, fact:fact#F3, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F1, fact:fact#F2, fact:fact#F4, body-ch12:§2.2A
- §Ch4. 衔接声明 OK — body-ch12:§1.3, body-ch12:§2.8

## Probes
- CE-01: PASS — evidence: 表：代码集 12 个 .rs 都在 no_std 边界内（gates.rs、minix-elf、kernel-image main.rs、kernel lib.rs 有 #![no_std]，其余为 no_std crate 的模块），std 只在 #[cfg(test)] 下引入；build.rs 是宿主构建脚本，不在范围；机械层 failures 为空
- CE-02: PASS — evidence: 表：ElfError 只是解析失败分类，由 boot-shim 在启动期处理，不进用户 ABI；PageTableError 与 PageSupportError 是 arch 层/启动期内部错误类型，最终由 VM 与 syscall 边界映射 Minix errno；代码集没有新增 errno 数字或自造错误码，C 锚点为 minix3/include/errno.h 与 loadfile_elf32.c
- CE-03: PASS — evidence: 表：硬件名与编码只出现在 os/arch/**（paging_ext 的 HugePages/PageSize 属 arch 层）与启动契约（boot::HigherHalf 的说明、KernelInfo 注释）；内核通用层接口没有新增 CR3/PTE/CSR 一类名字；机械层 failures 为空
- CE-04: PASS — evidence: 表：代码集无 Rc/RefCell（rg 无命中）；内核共享状态用 AtomicU64（BootAlloc、CURRENT_ROOT_PHYS）与 AtomicUsize（ImageBump）；BKL 临界区内没有 sleep/schedule/IPC，idle 与 finish_and_restore 都在 halt/restore 之前显式 bkl_unlock
- CE-05: PASS — evidence: 表：Ch3 的 M-1..M-11 每行都有档位、理由、C 源锚点（M-9 明写「无（C 只有 i386/earm）」）、备选与否决理由与当前落点；delta 列 M-11 写「扩写，并入 Step 1 的 PDE 标志偏离，回应 F-66dfbb80510e」，其余由「除 M-11 外，本轮决策相对上轮无变化」一句覆盖
- CE-06: PASS — evidence: 表：SUBTRACTION-TABLE 无数据行（本轮无新增抽象；Ch3/Ch4 记录的是删除与合并：重复的数值 pin 测试、e_machine/machine_type、恒真二次断言、无调用者的 mock 助手、Default 转发、jump_kernel_image_v1/boot_table_addr_ok）；HugePages 有 4 个实现、HigherHalf 有 3 个实现加 Mock，均有真实调用点；代码集没有无主 TODO 或注释掉的代码
- CE-07: PASS — evidence: 表：五标签覆盖 run_self_boot（@semantic/@c-anchor/@owner/@failure/@test）与 KernelInfo；模块 //! 首句说明职责（boot_alloc、gates、minix-elf、higher_half）；SAFETY 注释写不变量由谁建立（table_magic_ok 写 select_boot_table 的域检查、place_modules 写 memmap 门、IMAGE_HEAP 写 image_bump_alloc 的边界）；代码集无台账编号
- CE-08: PASS — evidence: 表：test_resume_accepts_consistent_range（续游标：region/used_bytes/下次分配在 next；删 next 写回即红）| test_alloc_fails_closed_on_corrupted_cursor（非对齐游标：alloc 返回 Err 且游标不动；删一致性守卫即红）| test_store_kernel_info_lands_firmware_slices（.bss 落地：指针改指 landing pad、二次 store panic）| module_gate_rejects_source_overlapping_bump（bump 相交：相接接受、相交拒绝）| in_memmap_range_rejects_overflowing_span（checked_add：回绕跨度拒绝）；测试与实现同轮收敛；TEST-DELTA: +0

SUBAGENT WORK END
