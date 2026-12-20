<!-- wf5 {"body_sha": "39791acbfb63cafbd9fd6852f19626e3ad21f1dce69d94ba46b1deef4f17d44a", "commit": "bb2a1d9eb673f940a5b5d8b9d32deda59146356f", "dispatch": "ses_wf502highecode49design61e9d48975c1", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r49-eaf80b74/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r49-eaf80b74/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r49", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — `SelfBootParams` 统一引用 `KERN_SIZE` 这句与代码不符：该结构没有这个字段，实际引用在 `run_self_boot` 的 DTB 界、模块落点和 `BootReport` 构造里（[run_self_boot](os/kernel-image/src/bootface_common.rs)）。最小修法：改成「自举流程统一引用 `KERN_SIZE`」，若本意是让参数携带跨距则给 `SelfBootParams` 加字段并同步两个启动面。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — §Ch1. 核心抽象, §02-design.v4
- §Ch2. 四条不变量 OK — §Ch2. 四条不变量, body-ch12:§1.2
- §Ch3. 决策清单 OK — §Ch3. 决策清单, §02-design.v4
- §Ch4. 衔接声明 OK — §Ch4. 衔接声明, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：机械层 failures 为空、warnings 不含 CE-01；代码集 crate 根 os/kernel-image/src/main.rs、os/kernel/src/lib.rs、os/kernel-image/src/gates.rs、os/libs/minix-elf/src/lib.rs 均 `#![no_std]`；`extern crate std` 只在 `cfg(test)` 下出现，build.rs 属宿主脚本不在目标范围。
- CE-02: PASS — evidence: 表：Error | errno | C anchor：PageSupportError/PageTableError/ElfError 均为启动期内部拒绝或 Result，不新增用户可见 errno；代码集 grep 无 ENOMEM/EPERM/ENOSYS/EINVAL 的新定义；ELF 拒绝路径对照 minix3/sys/lib/libsa/loadfile_elf32.c。
- CE-03: PASS — evidence: 表：机械层 failures 为空、warnings 不含 CE-03；通用接口 [HugePages](os/arch/src/arch/paging_ext.rs) 只表达大页能力与映射语义，CR3/PTE 等机制留在 arch 实现与启动契约。
- CE-04: PASS — evidence: 表：BKL 区间 | 操作 | 判定：scheduler_loop 持锁读写进程与队列；idle 在 bkl_unlock 后才 idle_halt；finish_and_restore 在 context_stop 后 unlock 再 restore；机械层无 Rc/RefCell 失败。
- CE-05: PASS — evidence: 表：02-design.v4 §Ch3 M-1..M-11 每行含档位 | 理由 | C 源锚点 | 备选与否决 | 落点 | delta；M-11 记本轮扩写与 F-66dfbb80510e，其余行记「无变化」。
- CE-06: PASS — evidence: TABLE：8 rows｜HugePages（三架构 + Mock/Overlap 实现，真实映射调用点）｜HigherHalf（三架构 + Mock，arch_boot_finish 调用）｜PageSize（封住字节数与页数混淆）｜PageSupport（尺寸 + 支持位）｜BootPageSupport（能力快照，不混策略）｜BootWindows（None 槽 + PhysRange 拒倒序）｜ImageBump（单一镜像期堆）｜BootAlloc（跨镜像游标一致性）｜每行 verdict=PASS；无占位行；纯数据载体不计。
- CE-07: PASS — evidence: [KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 与 [run_self_boot](os/kernel-image/src/bootface_common.rs) 五标签齐全；[BootAlloc](os/kernel/src/boot_alloc.rs) 与 [table_magic_ok](os/kernel-image/src/bootface_common.rs) 的 SAFETY 写明不变量建立者与前提；模块级 `//!` 均以职责首句开头。
- CE-08: PASS — evidence: 表：test | mechanism | assertion | mutation | verdict：test_boot_flow_identity_and_kernel_map｜Step1/2 映射｜命中/未命中与 flags｜删 Step2 即红｜PASS；builder_enables_paging_last_and_rejects_later_maps｜J3 次序｜enable 后 map=PermissionDenied｜提前 enable 即红｜PASS；test_store_kernel_info_lands_firmware_slices｜落 .bss｜指针不等于源且 len/内容相等｜去掉 land_slice 即红｜PASS；test_segment_iter_truncated_mid_segment_is_err｜ELF 截断｜第二项=Err(SegmentOutOfBounds)｜改回 continue 即红｜PASS；test_resume_accepts_consistent_range｜跨镜像游标｜从 next 继续且 used=next-base｜重置 cursor 即红｜PASS；两条不可构造臂按设计登记（32 位 try_as_usize None、riscv 反序 panic）。
- 回读: 必读清单逐项读到文件尾，长文件（lib.rs、kernel_info.rs、minix-elf）分段读完；未读禁读目录。
- 结构判定: 五个位置均为 OK；唯一发现是 P3 记录级，不把 §Ch2 写成 OPEN。

SUBAGENT WORK END
