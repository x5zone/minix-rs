<!-- wf5 {"body_sha": "dc2a141b49052ee694b4ea31e22f4a38059c05344f9deb9cbc3b0f4430e99c73", "commit": "545b26799ba669bbc05df940731fcdcef4e189f2", "dispatch": "ses_wf501bootcode72designbe860d247b3b", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r72-c8a1bea5/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r72-c8a1bea5/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r72", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch3. 决策清单 — P-6 的「文件路径共用 FileLoader」只兑现到模块装载：UEFI 腿把内核装载的读→算布局→`e_entry` 断言→段表验证→拷贝整段内联复制在 `os/boot-shim/src/uefi_helpers.rs` 的 `prepare_and_enter_kernel_image` 里，`load_kernel_with_loader_gated` 因此只剩 U-Boot 一个生产调用点，而 `os/boot-shim/src/loader.rs` 模块文档仍写「Both firmware paths invoke the exact same code path」 — 把 UEFI 腿换成一次 `load_kernel_with_loader_gated(&file_loader, gate)`：gate 内做 `reserve_kernel_span` / `record_kernel_span` / `alloc_root_page` / `alloc_bump_region`，结果经闭包外变量带回，删掉重复的 `e_entry` 断言与 `load_segments_into_phys_memory` 调用（约 30 行），缺件与解析提示并入共用 loader 的 panic 文本；闸仍在段表验证之后、首字节写入之前运行（现有测试 `gated_loader_runs_gate_before_any_segment_write` 已钉住该时序），阻塞/返回/错误路径不变 — 依据: §Ch3. 决策清单, §Ch4. 衔接声明
删法: §Ch3 P-6 / os/boot-shim/src/loader.rs:load_kernel_with_loader_gated — 让 UEFI 腿改走这个带闸 loader，闸内做 reserve/record/root+bump 分配，删掉 uefi_helpers 的内联读/校验/拷贝序列，内核装载逻辑真正只剩一份。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:fact#F1, body-ch12:§1.1
- §Ch1. 核心抽象 OK — 依据: §Ch1. 核心抽象, fact:fact#F5, body-ch12:§1.2, body-ch12:§1.3
- §Ch2. 四条不变量 OK — 依据: §Ch2. 四条不变量, fact:fact#F2, body-ch12:§2.0, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.3
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单（P-6 收敛承诺）, §Ch4. 衔接声明
- §Ch4. 衔接声明 OK — 依据: §Ch4. 衔接声明, fact:pre, body-ch12:§1.4

## Probes
- 阅读回执: 20/20 必读覆盖 100%（prompt、design-subtraction brief、L0、code-review、code-excellence ×2、01-design.v4、fact、body-ch12 input、main.c、i386/pre_init.c、loader.rs、bootface_common.rs、misc.rs、boot_params.rs、boot_storage.rs、handoff_v1.rs、kernel_info.rs、memmap_source.rs、kinfo.rs）
- CE-01: PASS — evidence: 表：failures 为空，CE-01 不在 warnings
- CE-02: PASS — evidence: 表：CE-02 REPORT（报告级警告，非 FAIL）
- CE-03: PASS — evidence: 表：failures 为空，CE-03 不在 warnings
- CE-04: PASS — evidence: 表：failures 为空，CE-04 不在 warnings
- CE-05: PASS — evidence: 表：CE-05 REPORT（报告级警告，非 FAIL）
- CE-06: PASS — evidence: 表：CE-06 REPORT（报告级警告，非 FAIL）
- CE-07: PASS — evidence: 表：failures 为空，CE-07 不在 warnings
- CE-08: PASS — evidence: 表：CE-08 REPORT（报告级警告，非 FAIL）
- 概念账: 本篇新增概念均有真实读者（FileLoader 两个生产实现 + MockLoader、FileBytes 两变体各一腿、BootStorage/BootReport 五腿、BootHandoffV1 跨镜像、KernelInfo 接收侧、MemoryRegion 双表元素、ParamStats 三条腿打印、KinfoStruct 五字段有 IS 读者）；RamAuthority、AddressDomain::Virtual、FileBytes 对 Cow 三项已由作者裁决（F-cbb008bef456 / F-c94f91ec00f1 / F-a7e8dcc1f1a1），不重报。
- 减法棘轮: 设计文档没有独立的 `## SUBTRACTION-TABLE` 段，P-1..P-8 的「当前落点」列承担记账；逐项核到 9 个文件里的新增 trait/newtype/间接层都被决策行覆盖（P-1 wire/KernelInfo、P-2 权威、P-3 双表、P-4 provenance、P-5 BootStorage、P-6 FileLoader/run_self_boot、P-6-A FileBytes、P-6-B 域 tag、P-7 GET_KINFO、P-8 参数规约），未发现只在代码里新增而决策表漏记的构件。
- 待删候选核对: `audit_source_coverage` 是 `_for(..., None)` 的单行转发，但 5 个单输入生产点用它表达「无过滤」契约；删掉会把 `None` 摊到每个调用点，覆盖不减而可读性下降，不构成减法。`load_boot_modules_into` 有 UEFI/UBoot 两个实现调用点，`run_self_boot` 有 riscv64/aarch64 两个面，均非单导入者。
- 回读: `FileBytes::into_owned` 在 aarch64 `uefi_helpers.rs` 有真实调用（非死码）；`FileLoader` 两个生产实现 + 测试替身满足 CE-06 的 ≥2 实现判据。
- 范围疑问: 仓库根正式文档 §4.3 引用 `load_kernel_with_loader`，仓库内无此符号（只有 `load_kernel_with_loader_gated`，且只有 U-Boot 腿调用）；这是正文侧的符号漂移，不在本篇五位置内，记作 note，不在本报告写 finding。
- 结构判定: 设计-代码一致性成立；唯一需要减的是 UEFI 内核装载的内联复制（见 Findings 的 P2），其余收敛点（run_self_boot、load_boot_modules_into、validate_view 两级、BootStorage 五族提交）与设计一致。

SUBAGENT WORK END
