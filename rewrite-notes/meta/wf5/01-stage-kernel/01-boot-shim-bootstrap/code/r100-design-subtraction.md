<!-- wf5 {"body_sha": "1d6f552dc30c456dd1c495a268906d4f2cf93cc49cc1639bf3a1256e5148dc8c", "commit": "db35860717b2762ef7b46c3a5fc4d202a74f4188", "dispatch": "ses_wf501bootcode100designb3c50a1aea13", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r100-124222c4/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r100-124222c4/inputs/body-ch12-ffb20015.md": 1.0}, "role": "design-subtraction", "round": "r100", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "ffb2001595ae187ca42afe35be4ef8b3af6038989db57bf5134cdb2295a31f3c", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch3. 决策清单 — P-4 的落地注释与测试仍把 `id` 当语义身份：`SourceRecord.id` 注释引用仓库里不存在的 `LocalSourceId`，`dtb_firmware_prefix_links_to_its_memory_record` 用 `r.id == memory_id` 解析来源，与 P-4「语义身份只用 `(input_object, local_source)`」不一致 — 把注释改成 `(InputObjectId, u16 local_source)`，测试改用 `r.local_source == memory_id`，不新增类型 — 依据: §Ch3. 决策清单, §Ch1. 核心抽象

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, body-ch12:§1.3
- §Ch1. 核心抽象 OK — §Ch1. 核心抽象, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §Ch2. 四条不变量, fact:fact#F5
- §Ch3. 决策清单 OK — §Ch3. 决策清单, body-ch12:§1.2
- §Ch4. 衔接声明 OK — §Ch4. 衔接声明, body-ch12:§1.3

## Probes
- 删法: §Ch3 P-4 — SourceRecord.id 的“别名”叙述可删（只保留 `local_source` 作为语义身份，72 B wire 的 id 槽仍保留，覆盖审计与 ABI 不变）；全仓 os/ 调用点统计显示 FileLoader（2 个生产实现）、FileBytes、RamAuthority、AddressDomain、BootReport、KernelInfo、BootStorage、ParamStats 均有真实读者或封住非法态，除作者已豁免的三项外没有可整块删除的新增 trait/newtype/间接层。
- CE-01: PASS — evidence: 表：failures=[]、freeze_failures=[]，warnings 仅 CE-02/CE-05/CE-06/CE-08（REPORT），CE-01 不在其中。
- 设计-代码对照: Ch1 三份数据（BootReport/KernelInfo/BootHandoffV1）与 Ch3 P-1–P-9 的落点均能在代码集找到对应符号；D-I4 的四条时序（run_self_boot strict、arch_boot_finish pre-table+postcond、arch_boot_resume_v1 decode 后 strict+postcond、kmain 入口复跑）与 lib.rs 的调用顺序一致。
- 已核豁免: F-cbb008bef456（P-2）、F-a7e8dcc1f1a1（P-6-A）、F-c94f91ec00f1（P-6-B）在 design 与 memmap_source/boot_storage/loader 注释中的落地一致，按派发要求未重报。
- 结构判定: 五个位置均无阻断项；唯一 P3 落在 §Ch3 P-4 的落地命名，属记录级，不影响 Ch1/Ch2/Ch4 的契约。
- 回读: 必读清单全部按行读完（misc.rs、memmap_source.rs 分段），未读禁读集；报告只按本轮第 100 轮的全量位置判定。

SUBAGENT WORK END
