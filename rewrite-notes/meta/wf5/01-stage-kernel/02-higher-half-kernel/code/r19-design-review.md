<!-- wf5 {"body_sha": "ba1abbc1bdf9acb7c1901cf153165f195787a5f5b9b35ab55454b035ff2f6d17", "commit": "daa68a2712b2a7cf2d6fbed2599dfe703d827376", "dispatch": "ses_wf502highecode19designc1680b166c85", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r19-cc5bb808/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r19-cc5bb808/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r19", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- CE-01: PASS — evidence: 表：机械层 failures=[]，freeze_failures=[]，warnings=[CE-02,CE-05,CE-06,CE-08]；13 个 os/**/*.rs 逐文件核对 no_std 边界（os/arch/src/lib.rs 用 cfg_attr(not(runtime-window), no_std)，kernel/src/lib.rs、minix-elf、gates.rs 为 #![no_std]；std 只在 #[cfg(test)] 例外里），无未走 alloc 的 String/Vec 出现在非 test 代码
- CE-02: PASS — evidence: 表：Error|errno|C anchor（见 Probes 的 CE-02 表）：本代码集的 ElfError、PageTableError、PageSupportError、ModuleReject 都是引导或解析内部错误，不是对外 errno；没有自造错误码，也没有新增 errno 映射
- CE-03: PASS — evidence: 表：机械层 failures=[]；硬件名只出现在 os/arch/** 与启动契约（BOOT_IDENTITY_MAP_END 的 [ARCH] 行、kernel/src/lib.rs Step 1/2b/2c 的 [ARCH] 行、arch trait 与入口 asm）
- CE-04: PASS — evidence: 表：机械层 failures=[]；内核共享状态用 AtomicU64 与 SyncUnsafeCell + BklSection 见证（boot_alloc.rs:BootAlloc、kernel/src/lib.rs 的 *_with 访问器），代码集内无 Rc/RefCell，BKL 临界区内无 sleep/schedule/IPC
- CE-05: PASS — evidence: 表：02-design.v4 Ch3 的 M-1..M-11 每行都有档位、C 源锚点、理由、备选与否决、当前落点与 delta（M-11 的 delta 写明回应 F-66dfbb80510e）
- CE-06: PASS — evidence: 表：SUBTRACTION-TABLE 9 个数据行 = 9 个新增抽象，无占位行（见 Probes）
- CE-07: PASS — evidence: 表：13 个文件的模块级 //! 全覆盖；五标签金样本 [KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 与 [run_self_boot](os/kernel-image/src/bootface_common.rs)；unsafe 的 SAFETY 都写明不变量由谁建立
- CE-08: PASS — evidence: 表：test|mechanism|assertion|mutation（见 Probes 的 CE-08 表）；代码集共 195 条 #[test]；TEST-DELTA 无可见上轮基线，不虚构 +N
- （无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: body-ch12:§1.1, body-ch12:§2.8, fact:fact#F1
- §Ch1. 核心抽象 OK — 依据: body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 依据: body-ch12:§1.2, fact:fact#F1, fact:fact#F4
- §Ch3. 决策清单 OK — 依据: body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, body-ch12:§2.2A

## Probes
- 未读懂处: 无；必读集 28 项全部读完，设计的每条断言都能落到代码锚点
- 可删句: 无（设计文 49 行，每个断言都有下游证据口径，例如 J1/J2 引用 check-layout 的 L 编号）
- 回读: J1/J2 的 L3c/L4/L5/L7/L9/L10 与 check-layout.sh 的断言编号一一对应；CI 腿 kernel-layout-assertions 确实执行 bash os/kernel-image/check-layout.sh all，run_all.sh 不调用它
- 结构判定: 五个位置全部 OK，零 finding；设计-代码一致性逐条核对通过

CE-02 表:
| Error | errno | C anchor |
|---|---|---|
| ElfError（minix-elf） | 不经 errno（引导期解析错误，panic/halt 落点） | 无新增映射 |
| PageTableError（paging_ext、boot_alloc） | 不经 errno（引导期页表分配失败） | 无新增映射 |
| PageSupportError（paging_ext） | 不经 errno（能力事实自洽性校验） | 无新增映射 |
| ModuleReject（gates） | 不经 errno（引导期模块门拒收） | 无新增映射 |

SUBTRACTION-TABLE:
| 新增项 | 实现/调用点 | 封住的非法态/消除的重复 | 教学概念账 | verdict |
|---|---|---|---|---|
| HugePages（含 split_huge） | os/arch/src/arch/paging_ext.rs；调用点 os/kernel/src/lib.rs 的 map_huge/split_huge、os/kernel/src/boot_policy.rs | 大页能力不再散落在各架构分支；三架构 + MockPaging 多实现，有真实调用点 | body-ch12:§2.4 | PASS |
| HigherHalf | os/kernel/src/boot/higher_half.rs；x86_64/aarch64/riscv64 三实现 + MockHigherHalf | 封住换栈与跳转契约分裂；消除三份会漂移的跳转序列 | body-ch12:§2.3 | PASS |
| BootWindows | os/kernel/src/lib.rs；调用点 arch_boot_impl、prepare_kernel_image_v1、build_bootstrap_root_mock | 封住空/倒置窗口（PhysRange 构造 + push 断言）与越过平台上限（check） | body-ch12:§2.4 | PASS |
| BootAlloc | os/kernel/src/boot_alloc.rs；BOOT_ALLOC 全局与测试实例 | 封住不一致的跨镜像游标（resume/region/alloc 三处 is_consistent）；snapshot 消除三处重复状态读取 | body-ch12:§2.4, body-ch12:§2.5 | PASS |
| SegmentIter | os/libs/minix-elf/src/lib.rs；boot-shim、VM、RS 消费 | 封住截断镜像伪装成短镜像、p_filesz 大于 p_memsz 时越写 | body-ch12:§2.2 | PASS |
| derive_kern_stack_top | os/libs/minix-boot/src/kernel_info.rs；KernelInfo::kern_stack_top 与 boot_validate_and_prepare 共用 | 封住 wire 携带的栈顶与镜像跨距不一致 | body-ch12:§2.5 | PASS |
| riscv64 条件 delta | os/kernel/src/arch/riscv64/higher_half.rs 的 jump_to_kmain | 封住 direct/resume 两种 PC 视图误用同一 delta | body-ch12:§2.3, body-ch12:§2.7 | PASS |
| resume_additive | os/kernel/src/lib.rs；x86_64/aarch64/riscv64 的 resume 入口 | 封住「在活动根上重建页表」；消除三份 resume 序列漂移 | body-ch12:§2.4 | PASS |
| PageSize | os/arch/src/arch/paging_ext.rs | 封住字节数/页数/移位混淆，以及非 2 的幂、小于 4KiB 的非法页大小 | body-ch12:§2.4 | PASS |

CE-08 test 表:
| test | mechanism | assertion | mutation | verdict |
|---|---|---|---|---|
| test_resume_accepts_consistent_range | 跨镜像续游标 | 首分配等于 next，used_bytes 等于 next-base | resume 忽略 next（从 base 重发）→ 红 | PASS |
| test_resume_rejects_inverted_range | 区域一致性 | base 大于 end 时 panic | 删 resume 的 is_consistent 断言 → 不 panic → 红 | PASS |
| test_alloc_fails_closed_on_corrupted_cursor | 分配前一致性 | next 大于 end 时返回 Err 且游标不动 | 去掉 alloc 的 is_consistent 检查 → 会交给 unsafe 清零 → 红 | PASS |
| dtb_bounded_rejects_an_overlap_at_the_kernel_boundary | DTB 与内核不重叠 | 4fff_f800+0x1000 被拒，4fff_f000+0x1000 通过 | 把 end <= kern_phys_base 改成 < → 红 | PASS |
| module_gate_rejects_source_overlapping_bump | 模块源与 bump 池不相交 | 交集时返回 SourceOverlapsBump | 删交集判断 → 返回 None → 红 | PASS |
| test_segment_iter_filesz_exceeds_memsz_is_err | ELF 覆盖保护 | filesz 大于 memsz 产出 Err | 删检查 → 产出 Ok → 红 | PASS |
| test_segment_iter_truncated_mid_segment_is_err | 截断不伪装成短镜像 | 第二段为 Err(SegmentOutOfBounds) | 改回 continue → next() 为 None → 红 | PASS |
| test_store_kernel_info_lands_firmware_slices | .bss landing pad | 指针被重指向，且第二次 store 触发 panic | 去掉一次性守卫 → catch_unwind 不 panic → 红 | PASS |
| linker_scripts_satisfy_boot_alignment_constraints | 三份 .ld 的基址与 2MiB 对齐 | 基址常量匹配 DRAM 范围且 virt 2MiB 对齐 | 改任一 .ld 基址 → 红 | PASS |
| test_validate_requiring_sources_does_not_borrow_another_inputs_coverage | authority 过滤 | 借用其他输入覆盖仍被拒绝 | 把 Some(authority) 改成 None → 通过 → 红 | PASS |

SUBAGENT WORK END
