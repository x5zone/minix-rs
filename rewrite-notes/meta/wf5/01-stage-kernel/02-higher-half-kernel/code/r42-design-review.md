<!-- wf5 {"body_sha": "e160d7f60ba5b1dac1498dad80ee838f4ab953ce4134b03cf37ca8db973a403e", "commit": "2b05b998fb2b1a4be52f1f82f32fb5fd4e184223", "dispatch": "ses_wf502highecode42designdd5555610eae", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r42-6dd0c9a3/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r42-6dd0c9a3/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r42", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P1] §Ch3. 决策清单 — CE-08 FAIL：os/kernel/tests/store_before_alloc_pin.rs 的 aarch64 条目仍以已并入 resume_after_v1_decode 的 pub fn arch_boot_resume_high_half 作源片段标记，fn_body 找不到标记即 panic（"M4 pin: entry marker not found"），`cargo test -p minix-kernel --features mock` 不能通过。最小修法：把该条 marker 的 "pub fn arch_boot_resume_high_half" 改成 "fn resume_after_v1_decode"（cfg 行不变），保留对 resume_additive 的断言。依据: §Ch3. 决策清单, §02-design.v4
- CE-01: PASS — evidence: 表：机械层 failures=[]，freeze_failures=[]；12 个 os/**/*.rs 文件的 crate 根均为 #![no_std] 或 no_std 模块（lib.rs、main.rs、gates.rs、minix-elf）
- CE-02: PASS — evidence: 表：本单元错误面只有 PageTableError/ElfError/PageSupportError 等启动期内部错误，没有新增对外 syscall 错误码，也没有自造 Minix errno
- CE-03: PASS — evidence: 表：机械层 failures=[]；通用层接口（HigherHalf::jump_to_kmain、KernelInfo 访问器）只表达 OS 语义，硬件名与编码留在 arch 层和启动契约
- CE-04: PASS — evidence: 表：机械层 failures=[]；内核代码无 Rc/RefCell，BKL 在 idle 与 finish_and_restore 都是先释放再 halt/restore
- CE-05: PASS — evidence: 表：Ch3 决策表 M-1..M-11 六列齐全（档位、理由、C 源锚点、备选与否决、当前落点、delta）
- CE-06: PASS — evidence: 表：HugePages（3 架构实现 + Mock，真实调用点 boot_policy 与 harden_kernel_text）、HigherHalf（3 架构 + Mock）、PageSize newtype、PlacementPool/PreparedJump 防参数换位、BootWindows 定容；无单实现单导入 trait、无 TODO 或注释代码
- CE-07: PASS — evidence: 表：[run_self_boot](os/kernel-image/src/bootface_common.rs) 与 [KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 带全五标签；[table_magic_ok](os/kernel-image/src/bootface_common.rs) 的 SAFETY 写明对齐与范围由 select_boot_table 建立
- CE-08: FAIL — evidence: 表：os/kernel/tests/store_before_alloc_pin.rs 的 aarch64 源片段标记 arch_boot_resume_high_half 已不存在（并入 resume_after_v1_decode），fn_body 直接 panic；其余测试均为真断言（如 boot_identity_device_window_piece_is_marked_device、test_resume_accepts_consistent_range、dtb_bounded_rejects_out_of_window_and_overflow）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch1. 核心抽象 OK — 依据: §02-design.v4, body-ch12:§1
- §Ch2. 四条不变量 OK — 依据: §02-design.v4, body-ch12:§2
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单, §02-design.v4
- §Ch4. 衔接声明 OK — 依据: §02-design.v4, body-ch12:§2.5

## Probes
- 回读: 必读清单 27 项全部读到 100%，lib.rs 7515 行分七段读全。
- 未读懂处: 无，必读材料均读完并逐项核对。
- 可删句: 无，代码集里没有 TODO、FIXME 或注释掉的代码。
- 结构判定: J1–J4 与三份 .ld、check-layout.sh 的 L0–L10 一一对得上；唯一不一致是 store_before_alloc_pin.rs 的旧源锚点（见 Findings）。

SUBAGENT WORK END
