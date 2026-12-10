<!-- wf5 {"body_sha": "329cc29edc9bd2622e6f5ed447c0e53091b89f6120eba13b7c26c2833e247430", "commit": "f5dc367a3d1fd96228c26d533d1398226f8d7221", "dispatch": "ses_wf501bootcode70designe9df02c9ade6", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r70-02d44674/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r70-02d44674/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r70", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — fact:pre, body-ch12:§1.3
- §Ch1. 核心抽象 OK — fact:fact#F1, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — fact:fact#F2, body-ch12:§1.2, body-ch12:§2.1
- §Ch3. 决策清单 OK — fact:fact#F5, body-ch12:§2.2, body-ch12:§1.3
- §Ch4. 衔接声明 OK — fact:pre, fact:fact#F3, body-ch12:§1.3

## Probes
- 删法: §Ch1 第 3 项的 `KernelInfo` 无法整块删——删后 `authority` 只能落回 `BootReport`，发送侧被迫在取件时就声明 RAM 权威；§Ch3 P-5 的 `BootStorage` 也无法删——删后每条腿各自持有未提交前缀，`report()` 就不能只暴露已提交区间。`FileBytes`、`RamAuthority`、`AddressDomain::Virtual` 三条已有作者豁免，本轮不再重报。
- 核对范围: 九个代码文件与本篇四十二个认领符号全部读过；另对代码集跑 `rg 'impl.*Deref|fn [a-z_]+\(&self\)'`，命中的单行转发只在范围外的 `KernelImage::layout`、`ValidatedKernelImage::layout`（镜像布局归 02）与 `DtbMapOwned` 的四个访问器（memmap 收集器另篇）。
- 族级: `FileBytes` 一族已核到 `as_slice` 与 `into_owned` 两层，`into_owned` 在 aarch64 `uefi_helpers.rs` 有生产调用点；没有 `Deref`/`DerefMut`/`as_report` 残留。
- 结构判定: 设计文档没有 `## SUBTRACTION-TABLE` 小节；本轮模板只留 Findings/Verdicts/Probes 三节，故把新增 trait/newtype/间接层逐项对账放在本行：`FileLoader`（两实现）、`FileBytes`、`BootStorage`、`BootReport`/`KernelInfo` 分工、`BootHandoffV1`、`RamAuthority`、`AddressDomain` 均有调用点或契约；未发现应记未记的可删层。
- 回读: 设计 §Ch1–§Ch4 与代码的 D-I1–D-I4、P-1–P-8 逐条对照；`run_self_boot` 的 halt 臂、`WIRE_MEMMAP_CAP`/`WIRE_RESERVED_CAP`、`KinfoStruct` 的 32 B 布局均与设计一致。
- CE 机械层: 表 `failures` 为空；`CE-02`/`CE-05`/`CE-06`/`CE-08` 是 REPORT，不是 FAIL，故不另报 FATAL finding。
- 未读懂处: 无。

SUBAGENT WORK END
