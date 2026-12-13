<!-- wf5 {"body_sha": "a60d5b3b74e205ca7c5591d002e78879b42b74de8b86a120fb2c899283091716", "commit": "72975a2466768ea05d6999941dfcda69bbd4d090", "dispatch": "ses_wf501bootoutline12instruf11b8576179a", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r12-903012c3/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r12", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §3.3 — 讲什么与学会什么都要求讲 authority 来源、0/1 拒绝与 tag 1，但教学要点只安排两表→来源记录→覆盖审计，authority 没有教学落点，读者会在 §3.3 与 §3.7 之间来回找 — 在教学要点末尾补“最后讲 authority：三来源、0/1 拒绝、tag 1 与 BadRamAuthority”，并在 §3.7 教学要点注明“authority 来源分类回指 §3.3，本节只讲门序” — 依据: §3.3, §3.7
- [P3] §3.2 — §3.2.1 的类型嵌套论证只说“九个交接字段只存一份”，从未列出九个字段，读者无法核对“只存一份”的对象 — 列出九个字段，或写“九个字段见 `BootReport` 定义” — 依据: §3.2, code:§Ch1. 核心抽象
- [P3] §4.3A — 标题与讲什么用“失败覆盖”，构件声明 Ch4 行写“失败对照：无（失败对照只在 Ch3 设计章）”，两种说法容易被读成矛盾 — 改称“失败臂的验证覆盖”，并加一句“不是 Ch3.8 的不变量对照” — 依据: §4.3A, §构件声明

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — §本质 / 大纲原则, §构件声明, §审查
- §本质 / 大纲原则 OK — code:§Ch1. 核心抽象, code:§Ch2. 四条不变量, fact:fact#F1
- §构件声明 OK — §Ch3 大纲（设计决策）, §Ch4 大纲（实现）, §3.8
- §Ch3 大纲（设计决策） OK — code:§Ch3. 决策清单, §3.1, §3.8
- §3.1 OK — fact:fact#F4, code:§Ch4. 衔接声明, §3.6
- §3.2 OK — fact:fact#F1, code:§Ch3. 决策清单
- §3.3 OPEN — 依据: §3.3, §3.7
- §3.4 OK — §3.2, §4.6, code:§Ch3. 决策清单
- §3.5 OK — §3.6, §4.3, code:§Ch3. 决策清单
- §3.6 OK — §3.1, §4.1, fact:fact#F3
- §3.7 OK — §3.3, §3.8, code:§Ch2. 四条不变量
- §3.8 OK — §3.7, §构件声明, code:§Ch2. 四条不变量
- §Ch4 大纲（实现） OK — §4.1, §4.9, §构件声明
- §4.1 OK — §3.5, §3.6, §3.7
- §4.2 OK — §3.5, §4.3, code:§Ch4. 衔接声明
- §4.3 OK — §3.2, §3.5, §4.2
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — §4.1, §4.6, code:§Ch4. 衔接声明
- §4.4 OK — §3.2, §3.7, §4.6
- §4.5 OK — §3.8, §4.1, §4.4
- §4.6 OK — §3.4, §3.7, §4.1
- §4.7 OK — fact:fact#F2, code:§Ch4. 衔接声明, §4.9
- §4.8 OK — §4.1, §4.9, code:§Ch4. 衔接声明
- §4.9 OK — §4.5, §4.6, §4.7
- §审查 OK — §构件声明, §3.8, code:§Ch2. 四条不变量

## Probes
- 前置缺口: §4.2 表中 find_platform_sources_into/collect_param_buf_into 与 ⑥ 的 fill_platform/fill_param 未说明是否同一步，正文需先给一句关系。
- 最强结构风险: §3.2.1 一节同时承载四类型分工、字段台账、P-7 收窄、P-9 裁剪与用户态读取接口；仍成立的理由是讲什么按“类型角色→嵌套理由→台账→收窄”排列，学会什么每条可核对，教学要点给了反例入口与三列表，且 §3.2.1 → §3.2.2 已把参数规约拆出，没有依赖倒置。
- 三架构对照: §3.3 与 §3.6 两行都给了架构差异并收在“语义同一”，不是只并列三种机制。
- 构件声明: Ch3/Ch4 两行的首句、小结、术语候选逐项核对；Ch3 失败对照落 §3.8，Ch4 行声明“无”，§4.3A 的“失败覆盖”属测试覆盖，另见 P3。

SUBAGENT WORK END
