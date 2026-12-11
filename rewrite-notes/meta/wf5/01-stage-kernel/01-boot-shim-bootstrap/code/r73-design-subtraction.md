<!-- wf5 {"body_sha": "fa7bddd5b637df1822900d4beeb2dfc120b1e94049e7af410ef6b6d13ccbe147", "commit": "112b4f1b90439aa1dec14bcf6855af21355c633d", "dispatch": "ses_wf501bootcode73design64e0cd77eaa0", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r73-fd7fe240/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r73-fd7fe240/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r73", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: fact:fact#F1, fact:fact#F2, body-ch12:§1.2, body-ch12:§2.0
- §Ch1. 核心抽象 OK — 依据: §Ch2. 四条不变量, fact:fact#F1, fact:fact#F5, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §Ch1. 核心抽象, fact:fact#F2, fact:fact#F5, body-ch12:§1.2, body-ch12:§2.2
- §Ch3. 决策清单 RESOLVED — F-7eb8454549a5 — "差异在取件来源，不在载荷形状；文件路径共用 `FileLoader`"
- §Ch4. 衔接声明 OK — 依据: §Ch2. 四条不变量, fact:fact#F3, fact:fact#F4, body-ch12:§1.3, body-ch12:§2.3

## Probes
- CE-01: PASS — evidence: 表：failures=[]（代码集 9 个 os/**/*.rs；CE-02/05/06/08 为 warning，非 FAIL）
- 删法: §Ch3 P-6 — 已核 FileLoader → load_kernel_with_loader_gated → load_segments_into_phys_memory，以及 FileLoader → load_boot_modules_into 两条链：UEFI×2 与 U-Boot shim 共用同一装载路径后没有可整块删除的转发层；删掉 gated gate 只会把“先声明内核 LMA、再分配 root/bump”的顺序保证退回两个调用点。
- 结构判定: §Ch1 的 BootReport/KernelInfo 拆分与 §Ch2 的 validate_view 单校验体在代码里只有一份主体，Some/None 只决定严格/宽松；合并会让 authority_has_source_record 变成自洽检查，保留这层间接是必要的。
- 回读: §Ch2 D-I4 的四处时序对上 os/kernel/src/lib.rs 的 arch_boot_finish（validate_before_tables）、decode 后的 validate_requiring_sources、kmain 入口再验，以及 bootface_common.rs 的 run_self_boot（直核发送面）；§Ch4 的 pair_and_classify/cross_validate_config_dtb/assert_bootstrap_outside_memmap/enter_kernel_image_v1 对上 uefi_helpers.rs 的对应函数。
- 范围疑问: loader.rs 的 KernelImage/ValidatedKernelImage/SegmentSpans 与 uefi_helpers.rs 的 reserve_kernel_span/record_kernel_span 不在本篇符号表，未判；它们承载 gated loader 的 unsafe 前置证明与 UEFI 分配顺序，若后续篇目不认领建议并入。
- 落点核对: §Ch3 P-6 的“文件路径共用 FileLoader”现由 UEFI 的 prepare_and_enter_kernel_image 与 U-Boot 的 prepare_boot 两个生产调用点共同兑现；落点列未逐函数展开，不影响承诺成立。
- 未读懂处: 本轮必读材料全部读完，没有理解不了的设计断言。

SUBAGENT WORK END
