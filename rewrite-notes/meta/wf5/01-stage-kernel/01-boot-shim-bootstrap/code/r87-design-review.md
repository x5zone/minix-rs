<!-- wf5 {"body_sha": "4a32003c9d7a5aa5f3b57460dd7449865524c81e873789a4ec74cff622f2ef17", "commit": "c480dd3aaaf5e0a062b882385f7ce648897305bb", "dispatch": "ses_wf501bootcode87designf4539679a3b1", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r87-a42a82b6/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r87-a42a82b6/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r87", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- CE-01: PASS — evidence: 表：failures 无 CE-01（warnings 仅 CE-02/05/06/08，freeze_failures 空）；5 个 crate 根均为 no_std（boot-shim 用 cfg_attr(not(test), no_std)），9 文件的 std 引用只在 cfg(test) 模块
- CE-02: PASS — evidence: 表：9 文件非测试代码无自造错误码；misc.rs 只用 crate::errno 现成常量（EINVAL/E2BIG/EFAULT/EBUSY/EPERM/ENOENT/ENOMEM/ENOSYS），loader 用 minix_elf::ElfError，memmap_source 用 DtbMemMapError，kernel_info/boot_storage 用 panic（内部不变量 fail-fast）；无新增 errno 映射
- CE-03: PASS — evidence: 表：failures 无 CE-03；9 文件只有 bootface_common.rs 的 satp 注释属启动契约，通用接口无硬件名
- CE-04: PASS — evidence: 表：failures 无 CE-04；misc.rs 内核共享态用 Atomic*，RefCell 仅在 cfg(test) 的 test_hooks
- CE-05: PASS — evidence: 表：P-1 BootHandoffV1（重设计，KernelInfo 跨镜像布局被否决）| P-2 RamAuthority（重设计，InputObjectId newtype 被否决）| P-5 BootStorage（[ARCH]，C 无所有者类型）| P-6-A FileBytes（保留，Cow 被否决）| P-6-B AddressDomain::Virtual（保留，升版本前不改接受集）| P-7 KinfoStruct（[ARCH]，整结构拷贝被否决）| P-8 normalize_param_buf（[ARCH]，C 的边写边删被否决）| delta：本轮无新设计决策（三项争议已由作者豁免）
- CE-06: PASS — evidence: 表：BootStorage | 5 族 fill_* 的生产者 + report 视图 | 封住「写未提交」半态 | 所有者/视图 | PASS；FileLoader | UEFI/U-Boot 两实现 + 测试替身 | 取件来源分叉 | 取件抽象 | PASS；ValidatedKernelImage | 唯一构造器 + 物理装载点 | 封住「未校验即装载」 | 类型态 | PASS；MapCounts | fill_map_tables 返回 | 封住两计数交换 | 字段名 | PASS；RamAuthority/FileBytes/AddressDomain::Virtual | 已由作者豁免 | 争议项 | PASS；SUBTRACTION-TABLE：数据行与上表条目一一对应，无占位行
- CE-07: PASS — evidence: 表：failures/warnings 无 CE-07；五标签齐备于 BootStorage/BootReport（boot_storage.rs）、FileLoader（loader.rs）、run_self_boot（bootface_common.rs）、KernelInfo（kernel_info.rs）的 @semantic/@c-anchor/@owner/@failure/@test；金样本：boot_storage.rs 的 @failure 写明二次 fill panic 与 fill_* 返回 ()
- CE-08: PASS — evidence: 表：normalize_param_buf 12 条规则测试 + 300 轮 LCG 属性测试（变异=去掉 .min 会越界，去掉 dropped 会写半条）| WireSourceRecord tag 钉住 + 128 位 end 往返 + 非规范映像逐项拒绝 | BootStorage 提交前缀/二次 fill/容量边界（变异=unwrap_or(容量) 会暴露整张占位表）| KernelInfo 每个校验分支有正负例（变异=去掉 authority 过滤被 mixed-input 测试抓到）| DtbMemoryMap 每个 DtbMemMapError 有夹具（去重/重叠/取整各有反例）| loader 段跨度/重叠门/BSS/ELF trim 均有夹具 | run_self_boot 是 bin（test=false）：按设计 Ch4 由 QEMU 三条负例 + dtb_magic_ok 宿主谓词 + fail-closed 审阅兜底

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — 依据: body-ch12:§1.1, body-ch12:§1.3, fact:fact#F1, fact:fact#F4
- §Ch2. 四条不变量 OK — 依据: body-ch12:§1.2, body-ch12:§2.0, fact:fact#F2, fact:fact#F5
- §Ch3. 决策清单 OK — 依据: fact:fact#F3, fact:fact#F4, body-ch12:§1.3
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.0, fact:pre, fact:fact#非主线

## Probes
- 未读懂处: 无；必读集 20 项全部读完，设计的每条声明都能落到代码集或上游条目
- 设计-代码对位: Ch1 三件结构对应 boot_storage.rs/kernel_info.rs/handoff_v1.rs；Ch2 D-I1..D-I4 对应 handoff 布局守卫、records_cover_mixed、fill_* 一次提交、validate_view 两级
- C 对照: add_memmap 的 4 GiB LIMIT 与独立 roundup/rounddown 已在 pg_utils.c 核实，与设计的两条 [ARCH] 说明一致
- 结构判定: 52 行设计的五个位置全部对得上代码集，无改设计或改代码的需求

SUBAGENT WORK END
