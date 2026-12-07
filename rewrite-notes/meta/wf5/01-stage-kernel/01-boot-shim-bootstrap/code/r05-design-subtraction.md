<!-- wf5 {"body_sha": "669b17bdb0302c32bfc5fa05ca17c74aba802729e163a194129b07b25992d1b0", "commit": "95bcae272fe8df5bbb191be37c21d0ab363d2acd", "dispatch": "ses_wf501bootcode05design523a8f5e8af7", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kerninfo.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r05-bc4dbdca/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r05-bc4dbdca/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r05", "rules": "266009b39ee5e73e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch3. 决策清单 — P-7 的 `[ARCH]` 写「五个 used 字段 + 两个 C 布局占位」，但落点 `KinfoStruct`（os/libs/minix-types/src/types/kinfo.rs:27-46）是 6 个有读者字段（user_sp / vir_kern_start / nr_procs / nr_tasks / release / version）+ `freepde_start` 占位 + `_padding` 对齐填充；把错数删掉、按代码口径改述后语义覆盖不减（wire 布局与 `test_kinfo_layout_frozen` 均不变） — 最小修法：P-7 的「五个」改为「六个」，「两个 C 布局占位」改为「freepde_start 占位与 _padding 对齐填充」 — 依据: §Ch3. 决策清单, §Ch1. 核心抽象
- [P2] §Ch3. 决策清单 — Ch3 末句声称落点代码注释「无台账编号/修复史」，但 misc.rs:222 / 279 / 1502 出现「P0 field-mapping bug」「P1 field-mapping bug」评审分级标签，读者没有账本即零信息；删掉标签只留结论「用错 union 成员会读到 request / val_len，返回值错位」后语义覆盖不减 — 最小修法：三处注释改为结论本身或 `[msg_trace](path)` 锚点，不写 P0/P1 — 依据: §Ch3. 决策清单
- [P2] §Ch1. 核心抽象 — `FileBytes::is_empty()`（os/boot-shim/src/loader.rs:118-121）是 `self.as_slice().is_empty()` 的纯转发，全仓无调用点（只在定义处出现；对照 `into_owned()` 在 uefi_helpers.rs:925 有真实调用，不属此类）；删掉该方法、需要处直接写 `as_slice().is_empty()` 后语义覆盖不减 — 最小修法：删除 `FileBytes::is_empty` 这一段及其文档注释 — 依据: §Ch1. 核心抽象, §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, §Ch4. 接缝声明
- §Ch1. 核心抽象 OPEN — 依据: §Ch1. 核心抽象, §Ch3. 决策清单
- §Ch2. 四条不变量 OK — §Ch2. 四条不变量, fact:fact#F2
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单, §Ch1. 核心抽象
- §Ch4. 接缝声明 OK — §Ch4. 接缝声明, fact:fact#F1

## Probes
- 删法: os/boot-shim/src/loader.rs:118 FileBytes::is_empty — 删掉无调用点的 as_slice().is_empty() 转发，需用时直接写 as_slice().is_empty()，语义覆盖不减；同查 KernelInfoView(2 实现)/FileLoader(2 实现+Mock)/MapCounts(封双表交换)/ValidationLevel(3 态 enum)/BootStorage(单所有者) 均有真实调用或封住非法态，保留
- CE-01: PASS — evidence: 表：CE 机械层 failures=[]、CE-01 不在 warnings（warnings 仅 CE-02/CE-05/CE-06/CE-08），代码集 10 个 os/**/*.rs
- SUBTRACTION-TABLE: 新增抽象对账 — FileLoader(2 实现+测试替身, 保留) / KernelInfoView(2 实现, 保留) / MapCounts(封双表交换, 保留) / ValidationLevel(3 态 enum, 保留) / BootStorage(单所有者, 保留)；可删 1 项：FileBytes::is_empty
- 未读懂处: 跨镜像面 ebs_pair::pair_and_classify / cross_validate_config_dtb / enter_kernel_image_v1 与 Rust kmain 不在本轮代码集，Ch4 这些落点只能按设计文字核对，未做源码对账

SUBAGENT WORK END
