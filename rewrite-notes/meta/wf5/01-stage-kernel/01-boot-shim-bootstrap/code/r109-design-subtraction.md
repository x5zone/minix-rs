<!-- wf5 {"body_sha": "7c593c984c4c10890daf88abfd774e5e69b74b34f615536d6868c8655885de04", "commit": "cdd8af10b0bd44283d5085c0dfaf9ba313722259", "dispatch": "ses_wf501bootcode109designda2e95b97464", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r109-5a37e727/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r109-5a37e727/inputs/body-ch12-7e755af2.md": 1.0}, "role": "design-subtraction", "round": "r109", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "7e755af20201ea88a5a4767162d4cd684c2d0cb767dc2847815022d63854e154", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 OK — 对照 §01-design.v4、§Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单、§Ch4. 衔接声明、fact:fact#F1、fact:fact#F5、body-ch12:§1.0、body-ch12:§2.2：设计主张逐条落在代码锚点上，未发现未标注的外部行为偏离。
- §Ch1. 核心抽象 OK — 对照 fact:fact#F1、fact:fact#F5、body-ch12:§1.1：内存表、内核位置记录、交接结构三份数据与 C 的接收形状对应，BootReport、KernelInfo、BootHandoffV1 的落点一致。
- §Ch2. 四条不变量 OK — 对照 fact:fact#F2、body-ch12:§1.2、body-ch12:§2.0、body-ch12:§2.1：D-I1–D-I4 在 handoff_v1 的布局守卫、kernel_info 的覆盖审计与 arch_boot/kmain 的校验顺序里逐条可指认。
- §Ch3. 决策清单 OK — 对照 fact:fact#F1、fact:fact#F5、body-ch12:§2.2：P-1..P-9 的当前落点均存在，三处已豁免项按豁免处理不再重报。
- §Ch4. 衔接声明 OK — 对照 fact:fact#F3、fact:fact#F4、body-ch12:§1.3、body-ch12:§2.1：01/02 分界、UEFI EBS 后的配置与 bootstrap 校验、U-Boot shim 的覆盖审计路径均与代码一致。

## Probes
- CE-01: PASS — evidence: 表：failures 为空、freeze_failures 为空（代码集 9 个 os/**/*.rs 文件；warnings 仅 CE-02、CE-05、CE-06、CE-08 这几项需人判）
- 删法: 全量核对 9 个代码文件的本篇符号后，可整块删的只剩三处作者已豁免的形态（RamAuthority/FileBytes/AddressDomain::Virtual）；FileLoader 有 UEFI/U-Boot 两个真实实现与两处导入，ValidatedKernelImage 封住「未校验即装载」的非法态，均无「删除后语义覆盖不减」的替代。
- 减法棘轮: 新增 trait 1 个（FileLoader）、typestate 1 个（ValidatedKernelImage），wire/语义类型按 P-1..P-9 记账；三处豁免（F-cbb008bef456、F-a7e8dcc1f1a1、F-c94f91ec00f1）不计入新增，未见表外新增抽象。
- ARCH 三处: 设计里的 memmap 通路/4 GiB、BootReport、/memory 取整、wire、BootStorage、取件面、直核面、GET_KINFO、参数表、模块裁剪十处 [ARCH] 在代码里都有同口径英文标签，未发现只在代码侧标注的偏离。
- 范围疑问: C 的 kmessages 暂存到 .usermapped 全局的复制（fact:fact#F1、body-ch12:§1.1 的第二个接收对象）在 Rust 交接载荷里没有对应对象，kmess 环从 kmain 起才写入；kmess 归 04 篇范围，设计 Ch1 未提，是否有意为之或已有 [ARCH] 记录请主对话核对。
- 结构判定: 范围外两处可减法：loader.rs 的 ZERO_MODULE 只在测试里使用却未加 #[cfg(test)]；kernel_info.rs 的 union_covers 与 memmap_source.rs 的 dtb_covers_conventional 重复同一套贪心并集覆盖，可合并。两者均不在本篇判定范围。

SUBAGENT WORK END
