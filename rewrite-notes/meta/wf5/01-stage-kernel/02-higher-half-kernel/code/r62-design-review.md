<!-- wf5 {"body_sha": "1f03415e25a93aa879016e7905e887f6089911544cdcea2921ad3e245851a84d", "commit": "044049739dbd6d0587b084990b29585e5ac42244", "dispatch": "ses_wf502highecode62design5657a647828d", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r62-e529bf38/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r62-e529bf38/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r62", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — 依据: §02-design.v4, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §02-design.v4, fact:fact#F1, fact:fact#F3, body-ch12:§2.4
- §Ch3. 决策清单 OK — 依据: §02-design.v4, fact:fact#F4, body-ch12:§2.2
- §Ch4. 衔接声明 OK — 依据: §02-design.v4, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs 文件，failures: []；grep '#![no_std]' 命中 os/kernel-image/src/main.rs、os/kernel-image/src/gates.rs、os/libs/minix-elf/src/lib.rs、os/kernel/src/lib.rs；std 只在 #[cfg(test)] 下 extern crate std
- CE-02: PASS — evidence: 错误映射表：ElfError（解析/段枚举）与 PageSupportError（能力事实）都是启动期内部失败类型，不对外返回 Minix errno；本单元无新增 errno 映射，kernel 的 errno 表在 crate::errno（不在本代码集）
- CE-03: PASS — evidence: 表：failures: []（CE-03 机械层无失败）；rg 'CR3|TTBR|satp' 在 os/kernel/src/boot/higher_half.rs 无命中，os/kernel/src/lib.rs 的命中全为注释；通用接口 HigherHalf 只接收 &KernelInfo，寄存器操作在 os/kernel/src/arch/*/higher_half.rs 的 asm 内
- CE-04: PASS — evidence: BKL 区间表：idle 在 idle_halt 前 bkl_unlock、醒来后 bkl_lock；finish_and_restore 在 restore_to_user 前 bkl_unlock；两区间内无 sleep/schedule/IPC。共享数据：[BootAlloc](os/kernel/src/boot_alloc.rs) 用 AtomicU64，kernel-image 用 AtomicU64/AtomicUsize；表：failures: []
- CE-05: PASS — evidence: 三档表：[HugePages](os/arch/src/arch/paging_ext.rs) | C: pg_identity/pg_mapkernel | 重设计 | 大页是能力，策略与机制分离 | 备选：各架构直接写大页分支，否决 | PASS | delta: 本轮除 M-11 外无变化；[BootAlloc](os/kernel/src/boot_alloc.rs) | C: kmain add_memmap | 重设计 | 跨镜像续游标不重发页 | 备选：单一 init，否决 | PASS | delta: —
- CE-06: PASS — evidence: 抽象表：既有 HugePages（x86_64/arm64/riscv64 三个行为不同的实现 + MockPaging 测试替身，真实调用点 map_huge/split_huge）；PageSize 封住字节数/页数/移位混淆；无过渡实现、注释代码或无主 TODO；SUBTRACTION-TABLE: 0 数据行（本轮无新增抽象）
- CE-07: PASS — evidence: 五标签表：[run_self_boot](os/kernel-image/src/bootface_common.rs) 带 @semantic/@c-anchor/@owner/@failure/@test；[KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 同；SAFETY 写不变量由谁建立：[land_slice](os/kernel/src/lib.rs) 以 src.len() <= dst.len() 与指针不相交为前置
- CE-08: PASS — evidence: test 表：bootface_layout_constants_are_pinned | KERN_SIZE 与三份 .ld 的 ASSERT 上界 | 都等于 0x400000 | 改 .ld 上界→红；test_resume_accepts_consistent_range | 跨镜像 resume 游标 | 下次分配从 next 开始 | resume 忽略 next→红；test_segment_iter_filesz_exceeds_memsz_is_err | PT_LOAD 校验 | filesz>memsz 返回 Err | 删守卫→红；test_validate_requiring_sources_accepts_adjacent_memmap_union | 内核跨距覆盖 | 相邻 /memory 节点按并集覆盖 | 改成逐节点判断→红。cargo test 机械层 failures: []（CE-08 为 AI 复核项）

SUBAGENT WORK END
