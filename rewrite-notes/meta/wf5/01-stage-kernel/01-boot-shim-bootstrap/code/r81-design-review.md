<!-- wf5 {"body_sha": "8055d9e088dc6cac0f390e3fd8b6cb5645130c00e1bd7ec23deb1b66bd203a0d", "commit": "2ecc38f904cd2869469c1ce0789b8b3a9a6eae45", "dispatch": "ses_wf501bootcode81designd6a5e10a0bd4", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r81-1d80cdd6/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r81-1d80cdd6/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r81", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- CE-01: PASS — evidence: 表：代码集 9 个 os/**/*.rs 文件，机械层 failures: []；[BootStorage](os/libs/minix-boot/src/boot_storage.rs) 只用 core/alloc，非 test 代码无 std::/println!。
- CE-02: PASS — evidence: 表：EINVAL/EBUSY/ENOSYS/ENOMEM/EPERM/EFAULT/E2BIG 均取自 crate errno（C anchor：do_getinfo.c、do_trace.c、do_update.c、do_sprofile.c）；[dispatch_getinfo](os/kernel/src/misc.rs) 无自造错误码；boot 侧 DtbMemMapError/ElfError 是内部 fail-closed 类型，不是对外错误码。
- CE-03: PASS — evidence: 表：机械层 failures: []；[BootReport](os/libs/minix-boot/src/boot_storage.rs) 的接口只表达 OS 语义（memmap/reserved/modules/param/kernel span），CR3/PTE 等硬件名不出现在通用层，arch trait 与启动契约类型除外。
- CE-04: PASS — evidence: 表：机械层 Rc/RefCell failures: []；[SPROFILING](os/kernel/src/misc.rs) 是 AtomicBool，[profile_clock_hook](os/kernel/src/misc.rs) 显式取 BklSection；misc.rs 的 RefCell 只在 #[cfg(test)] test_hooks 里。
- CE-05: PASS — evidence: 表：[RamAuthority](os/libs/minix-boot/src/memmap_source.rs) | C 无对应 | 重设计 | 权威域窄于输入对象域，provenance 不能冒充权威 | 否决 newtype/from_tag | PASS | delta: 本轮全量重判，无重开 finding；[FileBytes](os/boot-shim/src/loader.rs) | U-Boot fatload 借用 / UEFI 读入堆 | 保留+重设计 | 无变异 API，借用期合同在构造点可见 | 否决 Cow | PASS | delta: 同上；[BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs) | C 无跨镜像 wire | [ARCH] | 固定宽度、分区按偏移不可伪造 | 无第二方案（C 无对应） | PASS | delta: 同上
- CE-06: PASS — evidence: 表：[FileLoader](os/boot-shim/src/loader.rs) 有 UEFI/U-Boot 两个生产实现、测试替身与真实调用点；[FileBytes](os/boot-shim/src/loader.rs) 两变体封住「借用期背衬被覆盖」；[BootStorage](os/libs/minix-boot/src/boot_storage.rs) 的 Option 提交位封住「写了未提交」；无过渡实现、无注释掉的代码、无主 TODO；SUBTRACTION-TABLE: 0 占位行，新增抽象各有实现或调用点。
- CE-07: PASS — evidence: 表：[FileLoader](os/boot-shim/src/loader.rs) 五标签齐全（@semantic/@c-anchor/@owner/@failure/@test）；[KernelInfo](os/libs/minix-boot/src/kernel_info.rs)、[run_self_boot](os/kernel-image/src/bootface_common.rs) 同；模块 //! 首句说职责与边界；unsafe 入口有 # Safety 或 SAFETY 说明不变量由谁建立。
- CE-08: PASS — evidence: 表：变异 test：loader.rs R-001/R-002/R-003/R-005/R-015/R-024 全部 exit=101（测试转红）；[normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) 的 caps_the_output_at_the_smaller_of_out_len_and_param_cap、drops_tail_records_whole_at_capacity 由注释逐条点名变异；[WireSourceRecord](os/libs/minix-boot/src/handoff_v1.rs) 的 wire_source_decode_rejects_noncanonical_images；[validate_view](os/libs/minix-boot/src/kernel_info.rs) 的每个 panic 臂都有 should_panic 反例；delta: 全量轮无上轮基线。
- [P3] §Ch3. 决策清单 — [AddressDomain](os/libs/minix-boot/src/memmap_source.rs) 的枚举文档写「v1 records are physical only」，但同枚举的 UefiMmioPortSpace（tag 2）会作为 UefiExcluded provenance 进入 v1 wire（ebs_map 生产、decode 接受），文档与实现不一致。 — 把该句收窄为「projected records are physical; non-physical records are provenance only」。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单、§Ch4. 衔接声明
- §Ch1. 核心抽象 OK — 依据: §01-design.v4、fact:fact#F1、fact:fact#F5、body-ch12:§1、body-ch12:§2.2
- §Ch2. 四条不变量 OK — 依据: fact:fact#F2、body-ch12:§1.2、body-ch12:§2.0、body-ch12:§2.1
- §Ch3. 决策清单 OK — 依据: fact:fact#F5、fact:fact#F4、body-ch12:§1.3、body-ch12:§2.2
- §Ch4. 衔接声明 OK — 依据: fact:fact#F3、fact:fact#F4、body-ch12:§1.0、body-ch12:§2.3

## Probes
- 机械层: 代码集 9 个 os/**/*.rs 文件；CE-01/CE-03/CE-04 failures: []；CE-02/CE-05/CE-06/CE-08 的 warning 已在 Findings 逐条作 AI 判定。
- 回读: 设计五节逐条对回代码落点：P-1..P-8 的符号都存在，D-I1..D-I4 的入口（validate_view、validate_before_tables、validate_requiring_sources、check_boot_postconditions、resume_boot_pt_alloc 前的校验）都对上。
- 未读懂处: 无；C add_memmap 的 roundup/rounddown 与 Rust push_span 的差异按设计原文核过（addr=0x1001,len=0x1000 时 C 投影 [0x2000,0x3000)，Rust 整段丢弃）。
- 结构判定: 五节与代码集一致；三条已豁免 finding（RamAuthority 薄 newtype、FileBytes 与 Cow 同构、AddressDomain::Virtual 无生产者）本轮未重报。

SUBAGENT WORK END
