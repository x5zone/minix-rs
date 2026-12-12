<!-- wf5 {"body_sha": "f4cf4780a642ca1e6cf8938ef8f5ce3af71d0dd9a03998fa25c3970c91e48f7b", "commit": "912f2c791b3e739e48adc5292b6769b681e83efe", "dispatch": "ses_wf501bootcode94design246914d311b0", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r94-85ec7260/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r94-85ec7260/inputs/body-ch12-ffb20015.md": 1.0}, "role": "design-subtraction", "round": "r94", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "ffb2001595ae187ca42afe35be4ef8b3af6038989db57bf5134cdb2295a31f3c", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）
删法: §Ch3 P-6 —— 已核 `load_segments_into_buffer` 的 6 处调用点全部在 `os/boot-shim/src/loader.rs` 自身测试里，生产链只走 `load_segments_into_phys_memory`；删掉后的直接写法是把 BSS 清零与拷贝断言挂到物理装载器的堆夹具（`test_buffer_and_phys_loaders_share_segment_spans` 已是此形），包裹端点守卫由 `segment_spans_rejects_a_wrapping_span` 单独钉住，生产语义不减。因 P-6 已把该符号冻为「只在测试里编译」的面、且代码冻结下改它会重开下游，本轮只记录不升 finding。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch3. 决策清单, body-ch12:§1
- §Ch1. 核心抽象 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:fact#F1, fact:fact#F3, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §Ch1. 核心抽象, fact:fact#F2, fact:fact#F5, body-ch12:§1.2
- §Ch3. 决策清单 OK — §Ch1. 核心抽象, fact:fact#F4, fact:fact#F5, body-ch12:§2.2
- §Ch4. 衔接声明 OK — §Ch2. 四条不变量, fact:pre, fact:fact#非主线

## Probes
CE-01: PASS — evidence: 表：代码集 9 个 os/**/*.rs 文件，failures 空，warnings CE-02/CE-05/CE-06/CE-08。
- 减法棘轮: 判定范围内可数的 trait/newtype/间接层 17 项；设计落点直接点名 BootStorage/BootReport/KernelInfo/BootHandoffV1/SourceRecord/RamAuthority/FileLoader/FileBytes 八项，其余九项（MapCounts、ParamStats、WireSourceRecord、SourceRange、SourceKind、SourceOrigin、InputObjectId、AddressDomain、KinfoStruct）是它们的组成类型，不构成独立间接层；无占位行，FileBytes/RamAuthority/AddressDomain 按作者裁决不重开。
- 家族终态: loader 的取件族（FileLoader、FileBytes、read_required、load_kernel_with_loader_gated、load_boot_modules_into、load_segments_into_*）与审计族（audit_source_coverage → audit_source_coverage_for 单行转发）已逐层核对；唯一单行转发保留，因为调用方按「单输入、不过滤」命名，删掉只会把 `None` 参数摊到每个调用点。
- 概念账: KernelInfo（进程内按值）、BootReport（借用视图）、BootHandoffV1（跨镜像固定宽度）三者不是同义新词，各有读者与生命周期；「直核面」「取件面」只出现在 P-6 的 [ARCH] 说明里、代码标签是英文，属措辞级，不影响契约。
- 回读: 设计-代码逐条对照未发现缺 [ARCH] 标注的可观察行为变化（GET_KINFO 收窄、memmap 不裁 kernel/module、保留 4 GiB 以上 RAM、/memory 页对齐取整差异、参数表语义规约化、跨镜像 wire 与 BootStorage 所有权均已在设计与代码两处标注）。
- 未读懂处: 无（必读清单 20 项、去重 19 个文件全部读完；misc.rs 与 memmap_source.rs 分段读全）。

SUBAGENT WORK END
