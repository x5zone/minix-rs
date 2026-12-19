<!-- wf5 {"body_sha": "137d877e5f8e2bcbbf656821fea2ab9dbf014aaf5dc5b6caf8cbd24d2eb991a5", "commit": "0079a2fa9fa2a7033482425310fb6807c6f32cf7", "dispatch": "ses_wf502highecode20designe1e0100cb608", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r20-a2ae1c8e/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r20-a2ae1c8e/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r20", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — body-ch12:§1.1, fact:fact#F1
- §Ch2. 四条不变量 OK — body-ch12:§1.2, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F1, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2
- §Ch4. 衔接声明 OK — body-ch12:§1.3, fact:pre

## Probes
- CE-01: PASS — evidence: 表：failures []，warnings 只有 CE-02/CE-05/CE-06/CE-08；[no_std](os/arch/src/lib.rs) 为 cfg_attr 的合法形态，kernel-image 的 main.rs 与 gates.rs 各有 #![no_std]，std 只出现在 #[cfg(test)] 分支。
- CE-02: PASS — evidence: 表：ElfError 是启动期内部错误、不进入 errno（[segment_iter](os/libs/minix-elf/src/lib.rs)）；PageSupportError 是启动能力自检；PageTableError 是 arch 内部错误；用户面错误在服务层统一映射到 minix_types::Errno（如 rs 的 ENOEXEC），本单元无自造错误码、无新增 errno 映射。
- CE-03: PASS — evidence: 表：failures []，warnings 不含 CE-03；通用层接口不出现硬件名或编码，[BOOT_IDENTITY_MAP_END](os/arch/src/lib.rs) 位于 os/arch 边界，kernel-image 的启动契约文件属豁免范围。
- CE-04: PASS — evidence: 表：failures []，warnings 不含 CE-04；rg 'Rc<|RefCell<' 在 13 个代码集文件零命中；BKL 在 [idle](os/kernel/src/lib.rs) 与 [finish_and_restore](os/kernel/src/lib.rs) 的 halt/restore 之前释放，临界区内没有 sleep/schedule/IPC，共享状态用 AtomicU64/原子游标。
- CE-05: PASS — evidence: 表：AT() 保留（C kernel.lds）、三形态脚本重设计、ELF 解析器重设计、栈顶派生重设计、[HugePages](os/arch/src/arch/paging_ext.rs) 重设计、2 MiB 收口重设计、自举根 additive 恢复重设计、[HigherHalf](os/kernel/src/boot/higher_half.rs) 重设计、riscv 条件 delta 重设计、init/resume 重设计、Step 1 [ARCH]；每项带 C 锚点、理由与备选否决，delta 列逐项写明（M-11 扩写回应 F-66dfbb80510e）。
- CE-06: PASS — evidence: 表：新增项|实现·调用点|封住的非法态|教学账|verdict：PageSize→三个 arch 加 Mock，封非 2 的幂与小于 4KiB；HugePages→三个 arch 加 MockPaging，真实调用 [map_huge](os/kernel/src/lib.rs)；HigherHalf→三个 arch 加 Mock，调用 [jump_to_kmain](os/kernel/src/lib.rs)；PlacementPool/PreparedJump→封地址字段位置互换；BootWindows→取代 CheckedWindows token；无主 TODO 与注释掉的代码零命中。
- CE-07: PASS — evidence: 表：五标签覆盖 [run_self_boot](os/kernel-image/src/bootface_common.rs)（@semantic/@c-anchor/@owner/@failure/@test）与 [KernelInfo](os/libs/minix-boot/src/kernel_info.rs)；模块 //! 首句说职责；SAFETY 写明不变量由谁建立（[table_magic_ok](os/kernel-image/src/bootface_common.rs) 的前置 Gates 已验范围）；没有 caller ensures 式空话。
- CE-08: PASS — evidence: 表：test|mechanism|assertion|mutation|verdict：test_boot_flow_identity_and_kernel_map（J3 映射与根记录，断言生产 builder 的真实表项）；linker_scripts_satisfy_boot_alignment_constraints（三份 .ld 基址/对齐/2MiB 收口）；check-layout L4/L5/L7/L9/L10（CI 腿，J1/J2）；boot_alloc resume 三条拒绝臂与 fail-closed 游标；kernel_info strict gate 错路全覆盖；[segment_iter](os/libs/minix-elf/src/lib.rs) 的 Err 项；TEST-DELTA: +0（本轮无代码改动）。

SUBAGENT WORK END
