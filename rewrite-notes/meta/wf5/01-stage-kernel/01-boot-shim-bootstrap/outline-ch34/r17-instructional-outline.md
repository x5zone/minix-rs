<!-- wf5 {"body_sha": "2d68f4881a3e81ab03de0e02d2610ec28b67bdd1b47031bd86b00b4acb804acb", "commit": "1531d77d4a54f15924765681495f0271c630a5b6", "dispatch": "ses_wf501bootoutline17instrucb2d9af95e73", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r17-aa11f461/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r17", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §4.1 — `resume_additive` 的括注把 `establish_boot_dm`、`jump_to_kmain` 写进函数内部（“内部先 `store_kernel_info`，再 `establish_boot_dm` → `jump_to_kmain`”），与 §4.6“`resume_additive` 只按已落盘快照落 `store_kernel_info` 并做 DM 准备”矛盾，也与 Ch4 导语“在 DM 准备之后、`establish_boot_dm` 之前落盘 `store_kernel_info`”的先后不一致。 — 最小修法：括注只列 `resume_additive` 内部动作（`store_kernel_info` 与 DM 准备），`establish_boot_dm`、`jump_to_kmain` 移到函数外，并统一 `store_kernel_info` 与 DM 准备的先后。 — 依据: §4.1, §4.6, code:§Ch4. 衔接声明
- [P2] §4.2 — 同一准备步骤在 Ch4 导语表里写作 `find_platform_sources_into`/`collect_param_buf_into`、`load_boot_modules_into`，在 §4.2 的九动作里写作 `fill_platform`/`fill_param`、`fill_modules`，大纲未说明 `fill_*` 是 `BootStorage` 的提交方法而表里的 find/collect/loader 是取数函数，读者无法判断它们是同一步还是先后两层。 — 最小修法：在 §4.2 或表下补一句两层关系（先由 loader/collector 取数，再由 `fill_*` 提交进 `BootStorage`），并统一两处的动作命名。 — 依据: §4.2, §Ch4 大纲（实现）, §4.3A

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — 依据: §本质 / 大纲原则, §构件声明, §Ch3 大纲（设计决策）, §Ch4 大纲（实现）
- §本质 / 大纲原则 OK — 依据: code:§Ch1. 核心抽象, code:§Ch2. 四条不变量
- §构件声明 OK — 依据: §Ch3 大纲（设计决策）, §Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §Ch3 大纲（设计决策） OK — 依据: code:§Ch3. 决策清单, fact:fact#F5
- §3.1 OK — 依据: fact:fact#F1, fact:fact#F4, code:§Ch4. 衔接声明
- §3.2 OK — 依据: code:§Ch1. 核心抽象, code:§Ch3. 决策清单, fact:fact#F1
- §3.3 OK — 依据: code:§Ch2. 四条不变量, code:§Ch3. 决策清单, fact:fact#F5
- §3.4 OK — 依据: code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §3.5 OK — 依据: code:§Ch3. 决策清单, fact:fact#F4
- §3.6 OK — 依据: code:§Ch3. 决策清单, fact:fact#F4
- §3.7 OK — 依据: code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §3.8 OK — 依据: code:§Ch1. 核心抽象, code:§Ch2. 四条不变量
- §Ch4 大纲（实现） OK — 依据: code:§Ch4. 衔接声明, §4.1, §4.2
- §4.1 OPEN — 依据: §4.1, §4.6, code:§Ch4. 衔接声明
- §4.2 OPEN — 依据: §4.2, §Ch4 大纲（实现）, §4.3A
- §4.3 OK — 依据: code:§Ch3. 决策清单, fact:fact#F4
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 依据: code:§Ch4. 衔接声明, §3.8
- §4.4 OK — 依据: code:§Ch1. 核心抽象, code:§Ch2. 四条不变量
- §4.5 OK — 依据: code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §4.6 OK — 依据: code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §4.7 OK — 依据: fact:fact#F1, fact:fact#F2, code:§Ch4. 衔接声明
- §4.8 OK — 依据: code:§Ch4. 衔接声明
- §4.9 OK — 依据: code:§Ch4. 衔接声明
- §审查 OK — 依据: §本质 / 大纲原则, §构件声明, §3.3, §3.6

## Probes
- 前置缺口: §3.2.1 → §3.7 — `authority_has_source_record` 在类型分工的理由里先出现，门序与语义要到 §3.7 才讲；读者需先按函数名理解为“authority 是否有来源记录”。
- 最强结构风险: §3.3 一节同时承载两张内存表、来源审计与权威域，是全篇工作记忆负荷最高处；仍成立因为教学要点给出“表 → 审计 → 权威”三步顺序，且每一步都有可检查问法与失败形态。
- 结构判定: Ch3 的节序（协议 → 类型/台账 → 内存表 → 换手 → 取件 → 路径 → 门链 → 失败对照）与 Ch4 的发送/接收/边界顺序无倒置；§4.1 的两条接收链在 `kmain` 汇合，依赖边 §3.4 → §4.6、§3.7 → §4.1 都指向已讲概念。

SUBAGENT WORK END
