<!-- wf5 {"body_sha": "b184dcd584d5324dc67ad6a480e97b0d43934c3743306f4930590ce2eabc754c", "commit": "2f8c3d27a03830e80fe34936e0fab4e10a10d188", "dispatch": "ses_wf501bootcode35design3894741d5017", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r35-eebf0f2f/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r35-eebf0f2f/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r35", "rules": "b384e408983c9ffe", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch3. 决策清单 — P-6 的直核面 `run_self_boot` 在 `dtb_bounded` 证明范围之前就用 `from_raw_parts(dtb_pa, 40)` 解引用 DTB 头部，SAFETY 注释只说「只读 magic/length」，没有建立这 40 字节可读的前提。 — 先用 `dtb_bounded(params.dtb_pa, 40, params.dram_base, params.kern_phys_base, params.kern_size)` 证明头部范围再读 magic/totalsize，或把头部读并入同一次已证明的有界切片。 — 依据: §Ch4. 衔接声明

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — 对照 §Ch2. 四条不变量, §Ch3. 决策清单
- §Ch2. 四条不变量 OK — 对照 §Ch1. 核心抽象, §Ch4. 衔接声明
- §Ch3. 决策清单 OPEN — 依据: §Ch4. 衔接声明
- §Ch4. 衔接声明 OK — 对照 §Ch1. 核心抽象, §Ch3. 决策清单

## Probes
- CE-01: PASS — evidence: 表：引擎机械层 failures=[]（代码集 9 个 os/**/*.rs）；`std::` 只出现在 loader.rs 的 `#[cfg(test)]` 测试模块，其余文件只用 core/alloc；涉及的库 crate 根为 `#![no_std]`（boot-shim 为 `cfg_attr(not(test), no_std)`）。
- CE-02: PASS — evidence: 表：EINVAL/EFAULT/E2BIG/ENOSYS/EBUSY 等全部取自 crate::errno（Minix errno 集合）；[copy_struct_to_caller](os/kernel/src/misc.rs) 的失败只回 EFAULT/E2BIG/VM 挂起；DtbMemMapError 与 ElfError 是启动期内部错误，不作为对外 errno；无自造错误码。
- CE-03: PASS — evidence: 表：引擎机械层 failures=[]；通用类型 handoff_v1/memmap_source/kernel_info/kinfo 不含 CR3/CR4/TSS/PTE/MSR/GIC/CSR/EFER/IDT/IOAPIC；bootface_common 的 DTB/物理地址操作属启动契约，架构机制留在 arch 面。
- CE-04: PASS — evidence: 表：本单元 9 个文件内 `Rc<`/`RefCell<` 无命中；misc.rs 的共享态用 Atomic/Mutex，unsafe 访问按 BKL held 说明；bootface 是单 hart 启动上下文，未把用户态单线程假设带进内核。
- CE-05: PASS — evidence: 表：[RamAuthority](os/libs/minix-boot/src/memmap_source.rs) | C anchor: Minix3 无此枚举 | 三档: 重设计 | reason: 权威域窄于输入对象域 | alternative: 直接复用 InputObjectId（已否决） | verdict: PASS | delta: 本轮全量复核未发现新的设计偏离。
- CE-06: PASS — evidence: 表：FileLoader→UEFI/U-Boot 两个固件实现 + MockLoader + 两个真实调用点；BootStorage→提交前缀封住「长度已写、未提交」半态；ValidatedKernelImage→私有构造只由 validate 产出；无 TODO/注释掉的代码/占位行；新增抽象均有教学概念账。
- CE-07: PASS — evidence: 表：五标签覆盖 BootStorage/BootReport/KernelInfo/FileLoader/run_self_boot；[validate_view](os/libs/minix-boot/src/kernel_info.rs) 的区间算术用 checked_add + expect 说明不变量；模块 `//!` 首句说明职责；注释全英文、无台账编号与修复史。
- CE-08: PASS — evidence: 表：gated_loader_runs_gate_before_any_segment_write（机制=门先于段写；断言=目的字节仍为 0xA5；变异=把 layout_gate 移到 load 之后即红）、test_buffer_and_phys_loaders_share_segment_spans（两加载器逐字节一致）、source_destination_overlap_stops_before_any_segment_write；boot_params/memmap_source/kernel_info/boot_storage/handoff_v1/KinfoStruct 均有模块测试；run_self_boot 由 os/qemu-tests 启动烟测覆盖；TEST-DELTA: 不适用（本轮不引入新符号，测试名对账归 step 10 的 Ch5）。
- 回读: 20 个必读文件全部读到末行（loader 1673、bootface_common 551、misc 5177、boot_params 422、boot_storage 550、handoff_v1 797、kernel_info 1506、memmap_source 4054、kinfo 71、design 51、fact 93、body-ch12 228、main.c 522、pre_init.c 243、brief 27、L0 24、code-review 107、code-excellence 44、prompt 137）。
- 未读懂处: 无实质未读懂；code-scope 列的 ValidationLevel、getinfo_kinfo_payload、kernel_virt_base 在代码中不存在，已按提示的全量审处理，不构成判定障碍。
- 结构判定: 五节设计契约与九文件逐一对照；除 P-6 头部范围一条 P2 外无 P0/P1，CE-01/03/04 的机械层 failures 为空。

SUBAGENT WORK END
