<!-- wf5 {"body_sha": "609e43d46c39a6d29478625640b13195ce1212f3c4ac20c93fd10ded66ad5235", "commit": "7fa5bebb684d046ccd19f8fa64ddf4b3b211728c", "dispatch": "ses_wf501bootcode107design18d5f8ecbcce", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r107-1d3afb01/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r107-1d3afb01/inputs/body-ch12-7e755af2.md": 1.0}, "role": "design-subtraction", "round": "r107", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "7e755af20201ea88a5a4767162d4cd684c2d0cb767dc2847815022d63854e154", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 §01-design.v4, §Ch1. 核心抽象, fact:fact#F1, fact:fact#F5, body-ch12:§1.2, body-ch12:§2.2
- §Ch1. 核心抽象 OK — 对照 §01-design.v4, §Ch1. 核心抽象, fact:fact#F1, fact:fact#F5, body-ch12:§1.1, body-ch12:§2.2
- §Ch2. 四条不变量 OK — 对照 §01-design.v4, §Ch2. 四条不变量, fact:fact#F2, body-ch12:§1.2, body-ch12:§2.0, body-ch12:§2.1
- §Ch3. 决策清单 OK — 对照 §01-design.v4, §Ch3. 决策清单, fact:fact#F3, fact:fact#F4, body-ch12:§1.3
- §Ch4. 衔接声明 OK — 对照 §01-design.v4, §Ch4. 衔接声明, fact:fact#F3, body-ch12:§1.0, body-ch12:§2.3

## Probes
- CE-01: PASS — evidence: 表：failures 为空（warnings: CE-02, CE-05, CE-06, CE-08；CE-08 为 REPORT）
- 删法: §Ch1/§Ch3 + os/libs/minix-boot/src/{boot_storage,kernel_info,memmap_source,handoff_v1}.rs 与 os/boot-shim/src/loader.rs：逐层核过 FileBytes（as_slice/into_owned）、RamAuthority（input_object）、AddressDomain::Virtual（tag/from_tag）三族，均已由作者豁免；其余候选——KernelInfo/BootReport 双层、BootStorage 的六个 Option 提交位、ValidatedKernelImage 票证、WireSourceRecord 编解码、SourceRange 的 u128 末端、SegmentSpans 共享派生——删任一项都会失去借用视图/提交位/校验证据/128 位末端/单一派生，语义覆盖会减，故无新的删除。
- 概念账: 三件交接结构（KernelInfo 进程内按值 / BootReport 借用视图 / BootHandoffV1 固定宽度 wire）、两层所有权（BootStorage 所有者 / BootReport 视图）、权威域（RamAuthority）、来源层（SourceRecord / WireSourceRecord / SourceOrigin）各有独立语义，无法用既有概念合并表达。
- 减法表: 01-design.v4 无 SUBTRACTION-TABLE 段；新增抽象按 P-1..P-9 逐项对照代码集，无占位行可对账。
- ARCH 对账: 代码集内的 [ARCH] 标签（loader 的取件抽象与模块长度、bootface_common 的直核形态、boot_storage 的 memmap 保留与 BootStorage/BootReport、handoff_v1 的跨镜像 wire、memmap_source 的 /memory 内向取整、boot_params 的规约化、kinfo.rs 与 misc.rs 的 GET_KINFO 收窄）逐条对应 §01-design.v4 的 Ch1 §1/§3、D-I2、P-1、P-5、P-6、P-7、P-8、P-9，未见只在代码里标的偏离。
- 范围疑问: os/libs/minix-boot/src/handoff_v1_write.rs 的 Serializer::new 直接收 InputObjectId 并以其 tag 写 wire ram_authority（生产调用 uboot_main/uefi_helpers 分别传 DtbBootInput/UefiMemoryMap），KernelInfo.authority 在 write_envelope 中不参与；发送边界因此有两个权威来源，与 P-2「provenance 不能冒充权威」的意图有张力。该符号不在本篇范围，留给后续篇目核对。

SUBAGENT WORK END
