<!-- wf5 {"body_sha": "10e39ee6651c9015a3f48255d89b5e079ac703cd82f3d459ee5b1aa8071676fb", "commit": "6e473c0b66728957a2594e7fe2288cd63f941948", "dispatch": "ses_wf501bootcode16design5569d354f951", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r16-a316c589/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r16-a316c589/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r16", "rules": "e290b256b35f9b3c", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch3. 决策清单 — Ch3 末段的注释纪律承诺与落点代码不符：`loader.rs` 的测试注释保留「146 tests」这一调试计数，`handoff_v1.rs` 的测试注释保留「The old suite … went unnoticed」的失败史 — 把这两处注释改成不依赖计数与旧套件历史的理由句 — 依据: §Ch3. 决策清单, §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）
- [P3] §Ch3. 决策清单 — P-7 的「vir_kern_start（有生产者、仓内无读者）」不准确：minix3 的 VM 经 `sys_getkinfo` 读 `kernel_boot_info.vir_kern_start`（pagetable.c），仓内有读者 — 改成「Rust 侧无读者（C 侧 VM 仍读）」 — 依据: §Ch3. 决策清单
- CE-01: PASS — evidence: 表：机械层 failures 与 freeze_failures 均为空；9 个代码文件在 no_std/alloc 边界内，`#[cfg(test)]` 例外显式。
- CE-02: PASS — evidence: 表：DtbMemMapError/HandoffV1ReadError/SourceAuditError 为 boot 侧类型化错误，不映射 errno；内核侧 [copy_struct_to_caller](os/kernel/src/misc.rs) 只用 E2BIG/EFAULT（C do_getinfo.c），未知 GETINFO 请求 EINVAL（C default）。
- CE-03: PASS — evidence: 表：机械层无 failure；代码集内无 CR3/CR4/TSS/PTE/MSR/GIC/CSR/EFER/IDT/IOAPIC 命中（rg 为空），DTB/EFI 名只出现在启动契约层。
- CE-04: PASS — evidence: 表：机械层无 failure；[profile_clock_hook](os/kernel/src/misc.rs) 用 BklSection::assume_held + AtomicU64，无 Rc/RefCell；BKL 区间不 sleep/schedule/IPC。
- CE-05: PASS — evidence: 表：P-1 KernelInfo 按值（C anchor param.h:kinfo_t；备选 wire ABI 被否）→ 重设计 PASS；P-2 RamAuthority 闭合枚举（备选 InputObjectId 直用被否：provenance 可冒充权威）→ 重设计 PASS；P-5 BootStorage 单所有者 [ARCH]（C 分散全局；备选沿用被否：无提交位）→ PASS；P-8 参数规约化 [ARCH]（C mb_set_param；十条分歧见 §3.2.2）→ PASS；delta：本轮重判未改设计文本，落点符号全部命中。
- CE-06: PASS — evidence: 表（SUBTRACTION-TABLE）：FileLoader→2 生产实现+MockLoader；ValidatedKernelImage→唯一构造 validate()；BootStorage→5 族 fill_* 单次提交；RamAuthority→2 变体闭合枚举；SourceRecord→逐段 provenance；KernelInfoView→2 实现共用校验；MapCounts/PlacementPool→字段命名防互换；无 TODO/注释代码，教学概念账见 Ch1/Ch3。
- CE-07: PASS — evidence: [FileLoader](os/boot-shim/src/loader.rs) 五标签齐全；[BootStorage](os/libs/minix-boot/src/boot_storage.rs)、[run_self_boot](os/kernel-image/src/bootface_common.rs)、[KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 同；模块 //! 首句说职责与边界。
- CE-08: PASS — evidence: 表：`gated_loader_runs_gate_before_any_segment_write`（变异：gate 移到 copy 后 → 0xA5 哨兵变 0 → 红）；`fill_modules_twice_is_refused`（变异：去掉提交位 → 二次 fill 不 panic → 红）；`source_audit_rejects_a_free_span_without_a_memory_record`（变异：audit 恒 Ok → 红）；`di1_wire_plain_fixed_width_round_trip_guard`（变异：wire 加指针字段 → 尺寸/round-trip 红）；TEST-DELTA: +0。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, fact:fact#F1
- §Ch1. 核心抽象 OK — fact:fact#F5, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §Ch1. 核心抽象, body-ch12:§1.2
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — §Ch3. 决策清单, body-ch12:§1.3

## Probes
- 未读懂处: 无；D-I4 的跨镜像顺序按 lib.rs 的 decode→validate→resume_boot_pt_alloc 核对，无歧义。
- 可删句: 设计无冗余句；P-2 的括注已由作者豁免，不再重报。
- 回读: Ch1 三件套与 KernelInfo/BootReport/BootHandoffV1 落点逐一回读，无缺项。
- 结构判定: 五节均有设计-代码落点，未发现结构性缺口。
- CE 机械层: failures 与 freeze_failures 为空，CE-01/03/04 按表判 PASS。

SUBAGENT WORK END
