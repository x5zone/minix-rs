<!-- wf5 {"body_sha": "76cb74ca09115cdfcd87a9454477124e74adcc6c338236bae4dc2a11946eefe4", "commit": "7525e2d7047f4e5f4b9e017fb19b5fafc8a6cf20", "dispatch": "ses_wf501bootcode95design5b34e9765f06", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r95-ce2cde8d/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r95-ce2cde8d/inputs/body-ch12-ffb20015.md": 1.0}, "role": "design-subtraction", "round": "r95", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "ffb2001595ae187ca42afe35be4ef8b3af6038989db57bf5134cdb2295a31f3c", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §Ch3. 决策清单 — P-6 的「载荷形状同一」没有登记 `BootModule.len` 的裁剪：C 的 `image[].len` 是引导器交来的整段模块文件（`minix3/minix/kernel/main.c:kmain` 里 `mod_end - mod_start`），而 `load_boot_modules_into` 用 `elf_file_end` 裁到最后一个 `PT_LOAD` 的文件末端，U-Boot 表的 `staged_elf_used_len` 与两条直核辅助面复用同一值，该值随 `BootHandoffV1` 的 `boot_modules` 分区进入 `GET_IMAGE` 与 VM 的模块预留，属未标 `[ARCH]` 的可观察偏离。 — 在 P-6 增加子项（或新增 P-9），写明「模块长度取 ELF 最后一个 PT_LOAD 的文件末端，C 报整段模块文件」，并给设计与代码同一条 `[ARCH: ...]` 标签；正文 §4.3 的同一段也补该标签。 — 依据: §Ch3. 决策清单, §Ch1. 核心抽象
删法: loader.rs 的 FileLoader（两实现两调用点）、load_segments_into_phys_memory（单调用但被封在 ValidatedKernelImage 前置条件后）、bootface_common 的 PlacementPool/NAME_POOL（physical-view 下的参数防换序与字节表）、boot_storage 的五个 fill_*（一次提交）、kernel_info 的 validate_view 三入口、memmap_source 的 audit_source_coverage_for（单实现两入口）逐点核过；唯一能整块删的是 memmap_source.rs 的 DTB_SOURCE_MAX 与 boot_storage.rs 的 ZERO_RECORD 两个纯别名（分别等于 DTB_SOURCE_CAP / EMPTY_SOURCE_RECORD），删后语义覆盖不减，但它们不在本篇符号清单内，未记 finding。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch3. 决策清单
- §Ch1. 核心抽象 OK — §Ch1. 核心抽象, §Ch2. 四条不变量, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §Ch2. 四条不变量, §Ch1. 核心抽象, fact:fact#F2
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — §Ch4. 衔接声明, §Ch2. 四条不变量, §Ch3. 决策清单

## Probes
- CE-01: PASS — evidence: 表：9 个 os/**/*.rs 文件，failures 为空，warnings 只有 CE-02/CE-05/CE-06/CE-08（均 REPORT）
- CE-06 复核: 表状态 REPORT；本轮按 DS 判据逐项核了新增 trait/newtype/间接层的调用点与前置条件，无占位项
- 未读懂处: 无；D-I1–D-I4 与 §Ch1/§Ch3 的落点都能在判定范围内的代码指认
- 可删句: 无新增；三条历史减法 finding 已由作者裁决接受，不再重报（P-6-A FileBytes、P-6-B AddressDomain::Virtual、P-2 RamAuthority）
- 回读: §Ch1 第 3 条与 KernelInfo.report、BootReport.validate_before_tables/validate_requiring_sources 对照，未发现第二份 RAM 权威；D-I4 的四个校验点都能在 os/kernel/src/lib.rs 指认
- 结构判定: §Ch3 P-6 的发送面收敛成立；未登记的是 BootModule.len 的裁剪（见 Findings）

SUBAGENT WORK END
