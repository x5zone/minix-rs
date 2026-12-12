<!-- wf5 {"body_sha": "3fa24bf2dd8b41ab6da84bd6613b2c7dd01afba9cc52db59ff087aa651fdadc7", "commit": "2af3c21311e04db9acd843d4bc30687926e22c7a", "dispatch": "ses_wf501bootcode90designa864dc9ba34a", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r90-8191bc25/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r90-8191bc25/inputs/body-ch12-ffb20015.md": 1.0}, "role": "design-subtraction", "round": "r90", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "ffb2001595ae187ca42afe35be4ef8b3af6038989db57bf5134cdb2295a31f3c", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

（无）

## Verdicts

- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §01-design.v4, §Ch1. 核心抽象, §Ch3. 决策清单
- §Ch1. 核心抽象 OK — 依据: §01-design.v4, §Ch1. 核心抽象, §Ch3. 决策清单
- §Ch2. 四条不变量 OK — 依据: §01-design.v4, §Ch2. 四条不变量, §Ch4. 衔接声明
- §Ch3. 决策清单 OK — 依据: §01-design.v4, §Ch3. 决策清单, §Ch2. 四条不变量
- §Ch4. 衔接声明 OK — 依据: §01-design.v4, §Ch4. 衔接声明, §Ch2. 四条不变量

## Probes

- CE-01: PASS — evidence: 表：机械层 failures 为空（warnings 仅 CE-02/CE-05/CE-06/CE-08），9 个 os/**/*.rs 未报 no_std 边界失败
- 删法: 逐一核对本篇认领符号的全仓调用点（FileLoader 有 UEFI/U-Boot 两个生产实现，BootStorage 六个 fill_* 各有生产调用，ParamStats/MapCounts 各有读者），没有“单实现 + 单导入者 trait”或“仅为对称而存在的 newtype”可整块删除；`RamAuthority`、`FileBytes`、`AddressDomain::Virtual` 三项已由作者裁决，不再重报
- 结构判定: 五个位置与代码落点一一对应；D-I1–D-I4 的入口和时序可在 `arch_boot_finish`、`handoff_v1_read::decode_envelope`、`run_self_boot` 中逐条指认，P-1–P-8 的落点文件与符号均存在且口径一致
- 概念账: 本篇引入的 FileLoader/FileBytes/BootStorage/BootReport/BootHandoffV1/SourceRecord 均有唯一生产落点；FileBytes 与 RamAuthority 的保留理由已写入 §Ch3 的 P-6-A/P-2，AddressDomain::Virtual 的保留值由 P-6-B 记录，未发现“用新词表达既有概念”的冗余抽象
- ARCH 对账: 代码集内的 `[ARCH: ...]` 逐条对到设计侧同一决策（P-1/P-5/P-6/P-7/P-8、Ch1.3、D-I2），没有只在代码里出现而设计/正文未记录的偏离
- 可删句: os/kernel/src/misc.rs:2500 的 `use minix_boot::BootReport;` 在 getinfo_kinfo/kinfo_payload 路径上没有读者，疑为旧版残留；该导入不在本篇认领符号内，按范围纪律只记 note，不写成 finding
- 回读: 复核 fact#F5 的 add_memmap/cut_memmap 与 D-I2 的页对齐取证（`addr=0x1001,len=0x1000`），C 的 roundup(起点)+rounddown(长度) 与 Rust 的 rounddown(addr+len) 差异与设计中 `[ARCH]` 文本一致；4 GiB 上限在 i386/earm 两处 pg_utils.c 的 `LIMIT 0xFFFFF000` 均可指认
- 范围疑问: `handoff_v1_write::Serializer::new` 以 `InputObjectId` 入参并把其 tag 写进 `ram_authority`，与 P-2 的“provenance 不能冒充权威”边界看似不同；该文件不在本篇代码集，且 P-2 已被作者裁决，按范围纪律只记 note，不写成 finding

SUBAGENT WORK END
