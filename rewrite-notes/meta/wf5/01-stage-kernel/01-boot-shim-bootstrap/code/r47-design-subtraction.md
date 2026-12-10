<!-- wf5 {"body_sha": "9dffa7d9af103c95bce0650c8d0e9adb0e765efd8c5bc8ca23b8ffedf2383ff9", "commit": "aa1bea8f830035f7c680e1cf4a37279c4836d28c", "dispatch": "ses_wf501bootcode47design5a6ca8387b06", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r47-5bac7fbd/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r47-5bac7fbd/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r47", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch3. 决策清单 — P-6-A 的「（作者裁决，见 §Ch3 决策清单）」是在 §Ch3 决策清单内部指向本节自身，读者得到的是零信息指路 — 改为「（作者裁决）」或删去该括注，裁决事实仍由 P-6-A 行承载，语义覆盖不减 — 依据: §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, §Ch3. 决策清单
- §Ch1. 核心抽象 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, §Ch2. 四条不变量, fact:fact#F1, fact:fact#F5
- §Ch2. 四条不变量 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量, §Ch3. 决策清单, fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch3. 决策清单, fact:fact#F5
- §Ch4. 衔接声明 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch4. 衔接声明, §Ch1. 核心抽象, body-ch12:§2.2

## Probes
- CE-01: PASS — evidence: 表：failures=[]（9 个 os/**/*.rs 文件；warnings=CE-02/CE-05/CE-06/CE-08，无 FAIL 行）
- 删法: 逐块核对 §Ch1.1–§Ch1.3 的 KernelInfo/BootReport/BootHandoffV1/BootStorage/SourceRecord/FileLoader 与 §Ch3 P-1..P-8 的抽象：RamAuthority、FileBytes、AddressDomain::Virtual 三项已按作者裁决写入 P-2/P-6-A/P-6-B 并豁免，其余均有 ≥2 个实现、真实调用点或封住可命名非法态，未找到可整块删除且语义覆盖不减的替代。
- 概念账: 设计引入的「直核面/直核辅助面」「发送侧/构造侧」「来源记录」「权威域」都能落到具体符号或通路，未发现重复新词需要另起替代写法。
- 范围裁决: 裁决文件列出的 kernel_info.rs 的 ValidationLevel/as_report 与 misc.rs 的 getinfo_kinfo_payload/kernel_virt_base_from 在当前代码中不存在；设计 §Ch2 D-I4 已改述为 Option<RamAuthority> 两级，本轮按全量审核对，未把范围外符号写成 finding。
- 结构判定: §Ch1–§Ch4 与代码的 D-I1..D-I4、P-1..P-8 逐条对齐；arch_boot_finish/kmain/跨镜像 decode→resume_boot_pt_alloc 的校验时序与 UEFI 的 EBS 落点均能在代码中复核，未发现设计-代码矛盾。
- 回读: 复核 C 的 add_memmap 截断与起点 roundup/长度独立 rounddown、pg_utils.c 的 LIMIT 0xFFFFF000，以及 pre_init.c 的 get_parameters/cut_memmap 调用，设计 §Ch2 D-I2 的 [ARCH] 与 Rust push_span 的取整相反语义一致。
- 未读懂处: 无（二十份必读材料均从头读到尾，没有读不懂的段落）。

SUBAGENT WORK END