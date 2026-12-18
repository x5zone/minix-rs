<!-- wf5 {"body_sha": "5e57b1123adbba6946907d612b4cc2e172870e272cc6730262eee90aca7bcd67", "commit": "5aefb51be5b56f1603e8ee9a8a9530152d6f7894", "dispatch": "ses_wf502highecode01designe4da1f6a7333", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r01-bc51ffaf/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r01-bc51ffaf/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r01", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §Ch2. 四条不变量 — J4 的失败落点写成「返回地址在新栈」，与上游 §1.2 的「返回地址留在旧栈」相反：换栈后 `call` 把返回地址压进新栈正是成对行为，真正的失败是未换栈或 SP 仍低半 — 改为「返回地址留在旧栈；SP 未切到高半」 — 依据: body-ch12:§1.2, body-ch12:§2.3
- [P1] §Ch3. 决策清单 — CE-05 FAIL：M-1..M-10 决策表只有「决策/理由/当前落点」，缺三档标注（保留/重设计/[ARCH]）、C 源锚点、备选与否决理由、与上轮 delta（首轮也应写明无基线） — 为每条决策补三档、C 锚点、备选与否决理由（或注明唯一可行），并写与上轮 delta — 依据: body-ch12:§2, fact:fact#F1
- CE-01: PASS — evidence: 表：机械层 failures 为空，CE-01 不在 warnings；crate 根 os/arch/src/lib.rs、os/kernel/src/lib.rs、os/kernel-image/src/main.rs、os/kernel-image/src/gates.rs 均带 no_std 或合法的 cfg_attr(not(runtime-window), no_std)；build.rs 是宿主构建脚本，按判据豁免。
- CE-02: PASS — evidence: 表：Error | errno | C anchor：PageSupportError、ModuleReject、PageTableError::AllocationFailed 都是引导期终止性错误（panic/halt），不跨到用户态 errno 面；本轮没有新增 errno 映射，故没有需要 C 锚点的映射；C 的 pre_init 同样以 assert 终止。
- CE-03: PASS — evidence: 表：机械层 failures 为空，CE-03 不在 warnings；硬件名只出现在 arch trait（paging_ext.rs）与启动契约（kernel/src/lib.rs 的引导路径），通用接口没有把硬件机制带进 OS 语义层。
- CE-04: PASS — evidence: 表：机械层 failures 为空，CE-04 不在 warnings；内核代码无 Rc/RefCell；BKL 区间：scheduler_loop 到 finish_and_restore/idle 全程持 BklSection 见证，idle 只在 bkl_unlock 之后 idle_halt，boot_alloc 明确单线程并以 AtomicU64 避免 static mut。
- CE-05: FAIL — evidence: 表：Ch3 的 M-1..M-10 只有 决策/理由/当前落点 三列，无三档标注、无 C 源锚点、无备选与否决理由、无上轮 delta（见同位置的 [P1] finding）。
- CE-06: PASS — evidence: 表：SUBTRACTION-TABLE 数据行 7 = 新增抽象 7：PageSize（12+ 调用点，封住非 2 的幂/小于 4KiB 的页大小）、HugePages（三架构实现 + boot_policy/boot_dm 两处调用）、BootPageSupport/PageSupport/PageSupportError（detect 到 policy 两处消费，validate 拒非法静态配置）、BootWindows/CheckedWindows（三个调用者，未校验窗口不可传给建表器）、BootAlloc（全局实例 + 测试实例，resume 防跨镜像重发页）、ModuleCandidate/ModuleReject（place_modules + 宿主测试）、PlacementPool/SelfBootParams（两个 face + run_self_boot，参数换位变类型错误）；无占位行、无过渡实现、无主 TODO。
- CE-07: PASS — evidence: 十份 rs 文件都有模块级 //!，pub 项有 ///（机械层 CE-07 为 PASS）；机制级五标签覆盖见 [KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 与 [run_self_boot](os/kernel-image/src/bootface_common.rs) 的 @semantic/@c-anchor/@owner/@failure/@test 五行。
- CE-08: PASS — evidence: 表：test | mechanism | assertion | mutation | verdict：test_boot_flow_identity_and_kernel_map（Step1 恒等 + Step2 高半 + 根记录；断言 kern_phys 的 PA/flags、kern_virt 的 PA、末页 PA；交换 Step1/2 或删 map_huge 即红）；test_vm_boot_exclusions_cover_kernel_root_and_bump（VM 引导扣除；断言 3 条且分配面不含 root/bump；删 bump 分支即红）；test_resume_accepts_consistent_range（跨镜像续游标；断言 region/used/next；改回 init 即红）；test_alloc_fails_closed_on_corrupted_cursor（坏游标；断言 Err 且游标不动；删一致性检查即红）；dtb_bounded_rejects_an_overlap_at_the_kernel_boundary（DTB/内核重叠门；边界恰接收、越一字节拒；把 <= 改 < 即红）；module_dest_gate_rejects_kernel_overlap_and_overflow（模块落点门；重叠/溢出；删 checked_add 即红）；check-layout.sh L4/L5/L7/L9（链接与摆放不变量；ELF 对脚本常量；改任一 AT() 平移、删 ALIGN(0x200000)、把栈移出末段、改 KERN_SIZE 均红）；test-higher-half 三架构载体（J4 的 SP/PC/FP；不换栈或跳飞即红）；TEST-DELTA: +0（r01 首轮，无上轮基线）。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — body-ch12:§1, body-ch12:§2, fact:fact#F1
- §Ch1. 核心抽象 OK — body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OPEN — 依据: body-ch12:§1.2
- §Ch3. 决策清单 OPEN — 依据: body-ch12:§2
- §Ch4. 衔接声明 OK — body-ch12:§1.3

## Probes
- 覆盖: 25 项必读全部读完；10 个代码集文件逐段读全，上游 fact/body 与五份规则原文均从头读到尾
- 结构门: 设计 J1–J4 与代码落点一致，M-1..M-10 的「当前落点」在仓库中均可解析（M-3 的 minix-elf 在 os/libs 下）
- 回读: J4 失败落点的表述与上游相反，已按 P2 报出；CE-05 缺决策元数据，已按 P1 报出
- 可删句: 设计 Ch1 的证据列足以定位，未发现冗余段

SUBAGENT WORK END
