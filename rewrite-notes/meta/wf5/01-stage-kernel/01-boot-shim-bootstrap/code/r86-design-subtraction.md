<!-- wf5 {"body_sha": "e61e33df9b8c2992a929e29a71623406ab322fa1c2e42982735a6b3a7cc56ca1", "commit": "611037f88a40bd8e8dcfa65e0b124cc67154dac6", "dispatch": "ses_wf501bootcode86design596d15460be6", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r86-1656fb13/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r86-1656fb13/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r86", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, fact:fact#F5, body-ch12:§1.2
- §Ch1. 核心抽象 OK — fact:fact#F1, fact:fact#F5, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §Ch1. 核心抽象, fact:fact#F5, body-ch12:§1.2
- §Ch3. 决策清单 OK — §Ch1. 核心抽象, §Ch2. 四条不变量, fact:fact#F3, body-ch12:§1.3
- §Ch4. 衔接声明 OK — §Ch3. 决策清单, fact:pre, body-ch12:§1.0, body-ch12:§2.0

## Probes
- 删法: 已核对本篇 9 个文件里的全部判定符号（loader 的 FileLoader/FileBytes 与三个装载函数、run_self_boot、getinfo_kinfo/kinfo_payload、normalize_param_buf/PARAM_BUF_CAP/ParamStats、BootStorage 与五个 fill_*、BootHandoffV1/WireSourceRecord 与两个 cap、KernelInfo/BootReport/MemoryRegion 与三个校验入口、SourceRecord 等来源层符号、KinfoStruct）：FileLoader 有 UEFI 与 U-Boot 两个生产实现，不能内联；FileBytes、RamAuthority、AddressDomain::Virtual 已由作者豁免；BootStorage 的提交前缀与 BootReport 借用视图有单一所有者，删掉会丢「未提交状态不可表示」；KernelInfo 的 report+authority 绑定删掉后每个消费者都要重新配对两个参数；wire 类型是 v1 协议唯一权威，删字段须升版本；KinfoStruct 已是最窄载荷。唯一看到的重复是 run_self_boot 入口的 audit_source_coverage 与末尾严格门同源，但前者在模块放置前失败，删它会把失败推后到 unsafe 拷贝之后，故不组成立。
- CE-01: PASS — evidence: 表：{"failures": [], "warnings": ["CE-02","CE-05","CE-06","CE-08"]}；CE-01 不在 warnings 中
- CE 警戒: 表里 CE-02/CE-05/CE-06/CE-08 是 REPORT 而非 FAIL；CE-06 的减法面由本角色的删法核对覆盖，CE-02/CE-05/CE-08 归对应角色，本报告不另判。
- 族级核对: 用 rg 在 code 集上查 impl/Deref/单行转发；未发现 Deref/DerefMut 转发族，单行转发只有 BootStorage::boot_modules（report() 唯一的活前缀视图）与 KernelInfo::validate_requiring_sources（把 report+authority 成对交给共享校验体），两处都有命名语义，不构成可删的整族。
- 设计意图轴: P-1..P-8 的当前落点逐项在代码中存在（KernelInfo/BootHandoffV1、RamAuthority、双表与 fill_map_tables、SourceRecord、BootStorage、FileLoader+run_self_boot+BootReport、FileBytes、AddressDomain 与 KinfoStruct/normalize_param_buf），代码集与 decision 表对应决策一致，未发现偏离。
- 教学概念账: 本篇引入的概念（交接载荷、wire/arena、来源记录、权威域、直核面）各有单一落点；KinfoStruct 收窄到五个有读者字段、BootReport 不携带可派生标量，是已完成的减法，未发现能用既有概念表达却另造新词的项目。

SUBAGENT WORK END
