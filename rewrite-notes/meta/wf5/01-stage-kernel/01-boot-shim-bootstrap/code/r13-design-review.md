<!-- wf5 {"body_sha": "6e293f2787cd0f9d9e5ca134c0b2fe85bc0b1af68985d3538e19621c64740205", "commit": "ce08681fca522656ebaf83bc27f1d92053b635c9", "dispatch": "ses_wf501bootcode13design13a545f6a444", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r13-1123fb29/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r13-1123fb29/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r13", "rules": "e290b256b35f9b3c", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P0] §Ch3. 决策清单 — 代码集内核侧文件 os/kernel/src/misc.rs 的 getinfo_cpu_ticks 把 cycles-per-tick 算成 `DEFAULT_HZ * TSC_PER_MS / 1000`（HZ=100 时只有 TSC_PER_MS/10），而 C 的 `tsc_per_tick`（arch_clock.c）与同仓 os/kernel/src/lib.rs 的注释都是 `TSC_PER_MS * 1000 / HZ`（应为 TSC_PER_MS×10），GET_CPUTICKS 返回的 tick 数因此约大 100 倍，且该路径没有测试。 — 改成 `tsc_per_ms.saturating_mul(1000) / hz`（hz 取运行期 clock_state，或至少 DEFAULT_HZ），并补一个给定 TSC_PER_MS/hz 的具名单测。 — 依据: §Ch3. 决策清单
- [P3] §Ch3. 决策清单 — os/kernel/src/misc.rs 两处注释落后于现状：GET_MONPARAMS 的注释仍写「empty until UEFI load options are wired」，而 UEFI 腿已用 collect_param_buf_into 读取 LoadOptions（P-8 的两源共用）；GetInfoRequest 的注释称只含 C 处理的 19 项，实际枚举有 20 个变体（含新增的 KMessages=7）。 — 更新两处注释：说明 LoadOptions 已是真实参数来源、KMessages 是新增 arm。 — 依据: §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — fact:fact#F1, fact:fact#F5, body-ch12:§1.1
- §Ch2. 四条不变量 OK — fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单
- §Ch4. 衔接声明 OK — fact:fact#F4, body-ch12:§1.0

## Probes
- CE-01: PASS — evidence: 表：机械层 failures=[]；代码集 9 个文件所属 crate 均在 no_std 边界，非 test 代码无 std::/println!，String/Vec 走 alloc，std 只在 #[cfg(test)] 内出现。
- CE-02: PASS — evidence: 表：misc.rs 的 dispatch_* 只返回 crate::errno 的 Minix 码（EINVAL/EBUSY/ENOMEM/EFAULT/ENOSYS/EPERM/ENOENT/OK），minix-boot 用内部枚举（DtbMemMapError/SourceAuditError）做 fail-fast、不冒充 errno，无自造错误码。
- CE-03: PASS — evidence: 表：机械层 failures=[]；[WIRE_MEMMAP_CAP](os/libs/minix-boot/src/handoff_v1.rs) 等通用层常量不含 CR3/PTE/MSR 之类硬件名，硬件机制留在 arch 实现与启动契约。
- CE-04: PASS — evidence: 表：os/kernel 无 Rc/RefCell（机械层 failures=[]）；[SPROFILING](os/kernel/src/misc.rs) 用 AtomicBool，BKL 临界区内只做受控页表访问，不 sleep/schedule/IPC。
- CE-05: PASS — evidence: 表（三档）: [BootStorage](os/libs/minix-boot/src/boot_storage.rs) | minix3/minix/kernel/main.c:kmain 的 kinfo_t* 全局暂存 | [ARCH] 单所有者+借用视图 | 生命周期由 'a 绑死以取代 'static 断言 | 备选 'static sender 视图，否决：接收侧本就深拷贝 | PASS | delta：本轮无新增抽象；[normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) | minix3/minix/kernel/arch/i386/pre_init.c:mb_set_param | [ARCH] 参数语义规约化 | UEFI 与 DTB 两源共用一条规则 | 备选照搬 C 的边写边删，否决：重复键语义分裂 | PASS | delta：本轮无新增规则。
- CE-06: PASS — evidence: SUBTRACTION-TABLE（3 行）: [FileLoader](os/boot-shim/src/loader.rs) | 2 个生产实现（UEFI/U-Boot）+ MockLoader，调用点 load_kernel_with_loader_gated / load_boot_modules_into | 消除两份加载逻辑 | 教学概念账：固件无关取件 | PASS；[KernelInfoView](os/libs/minix-boot/src/kernel_info.rs) | KernelInfo 与 BootReport 两实现，调用点 validate_view | 消除发送/接收两套判据 | 账：一个校验体 | PASS；[RamAuthority](os/libs/minix-boot/src/memmap_source.rs) | 由 decoder / bootface 构造 | 封住 provenance 冒充 authority | 账：身份与权威分离 | PASS。无过渡实现、无注释掉的代码、无无主 TODO。
- CE-07: PASS — evidence: 五标签覆盖 [BootStorage](os/libs/minix-boot/src/boot_storage.rs)（@semantic/@c-anchor/@owner/@failure/@test 齐全）、[KernelInfo](os/libs/minix-boot/src/kernel_info.rs)、[FileLoader](os/boot-shim/src/loader.rs)；unsafe 的 SAFETY 写明不变量由谁建立（单 hart、身份映射、链接脚本 LMA 不重叠），无空洞的「pointer is valid」套话；模块 //! 首句说明职责。
- CE-08: PASS — evidence: test 表：[di1_wire_plain_fixed_width_round_trip_guard](os/libs/minix-boot/src/handoff_v1.rs) | D-I1 固定宽度 | 逐字段 round-trip 断言 | 去掉 repr(C) 或字段错位会红；[fill_modules_twice_is_refused](os/libs/minix-boot/src/boot_storage.rs) | D-I3 二次 fill | should_panic 精确消息 | 去掉 assert 会红；[test_validate_rejects_memmap_reserved_overlap](os/libs/minix-boot/src/kernel_info.rs) | 跨表不交叠 | should_panic | 去掉 merge-walk 会红；[dtb_more_than_capacity_is_rejected_not_truncated](os/libs/minix-boot/src/memmap_source.rs) | 容量 fail-closed | Err 精确变体 | 改成截断会红。TEST-DELTA: 0（本轮无新增测试）。
- 回读: 必读 20 项全部从头读到尾（设计、fact、正文、两份 C 源与 9 个代码文件），无跳读。
- 结构判定: 五节设计逐条对到代码集，除上面 CPU ticks 换算外未发现设计文本与代码行为相反的断言；D-I4 的四个校验检查点在 os/kernel/src/lib.rs 里逐一对上。
- 非阻断观察: normalize_param_buf 在 BOARD 记录放不下时提前返回，stats.bytes 保持 0 而缓冲区已写入 ARCH 记录；生产调用都传 1024 字节，未按 finding 计。
- 未读懂处: 无。
- 可删句: 无。

SUBAGENT WORK END
