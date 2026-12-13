<!-- wf5 {"body_sha": "c4c08296f461393d090645311b5223e92b159dc3790a722fca7fb534a926851c", "commit": "690b2b90da7d0fe97112446fea7bf11148727bd2", "dispatch": "ses_wf501bootoutline15instru5b404ab902d0", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r15-3c4122e2/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r15", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §构件声明 — Ch3/Ch4 的小结都标为「需要」，但两章大纲没有小结节或落点说明，正文后 40% 无处落小结标题，违反「需要→正文落地」的构件声明原则。最小修法：在 §3.8 末与 §4.9 末各指定一个小结落点，或把小结改为「不需要」并说明理由。依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则
- [P2] §3.8 — 「学会什么」要求把四类反例对位到 D-I1–D-I4，但 Ch3 没有一节成组引入这四条设计不变量（只在元数据「编号契约」里定义），且 §3.7 已先引用 D-I1，违反概念引入顺序。最小修法：在 §3.8 开头用四行表重述 D-I1–D-I4，或指定 §3.2.1 为引入点并在 §3.7 之前完成。依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch2. 四条不变量
- [P3] §3.7 — 「学会什么」要求说清每道门拦哪类失败，但「讲什么」只写明了 check_header 的检查对象，其余门只有名字与顺序，违反「学会什么必须有讲什么支撑」。最小修法：在门链后补一句每道门的检查对象，或把该条改为「能按名字说出每道门的职责」。依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则
- [P3] §4.1 — 「DM 准备」与 establish_boot_dm 是两个动作，DM 缩写又到 §4.8 才展开，读者会把两者混成一个，违反术语首现展开。最小修法：首次出现写「直接映射（DM）」，并用一句区分「DM 准备」与 establish_boot_dm。依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则
- [P3] §4.2 — 九个动作里用到 Serializer、preflight_dtb、cross_validate_config_dtb、assert_bootstrap_outside_memmap、report_memmap_source，但本节锚点只有三个符号，读者无法逐个核对，留下悬空概念。最小修法：至少补 Serializer 与 preflight_dtb 的锚点，或注明其余名字「点名即可」。依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则
前置缺口: §3.8 的 D-I1–D-I4 未在 Ch3 成组引入，§3.7 已先引用 D-I1。

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则, §审查
- §本质 / 大纲原则 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则
- §构件声明 OPEN — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则
- §Ch3 大纲（设计决策） OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch3. 决策清单
- §3.1 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则, fact:fact#F4
- §3.2 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch3. 决策清单
- §3.3 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch1. 核心抽象, fact:fact#F5
- §3.4 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch2. 四条不变量
- §3.5 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch3. 决策清单
- §3.6 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch3. 决策清单, fact:fact#F3
- §3.7 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch2. 四条不变量
- §3.8 OPEN — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch2. 四条不变量
- §Ch4 大纲（实现） OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch4. 衔接声明
- §4.1 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch4. 衔接声明
- §4.2 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch4. 衔接声明
- §4.3 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch4. 衔接声明
- §4.4 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch1. 核心抽象
- §4.5 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch1. 核心抽象
- §4.6 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch2. 四条不变量
- §4.7 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch4. 衔接声明, fact:fact#F2
- §4.8 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch4. 衔接声明
- §4.9 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch4. 衔接声明
- §审查 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则

## Probes
- 最强结构风险: §3.7 在 §3.8 之前引用 D-I1，而 D-I1–D-I4 没有成组教学段；仍判可收敛，因为 §3.3/§3.4/§3.7 在首次使用处都给了同义解释，§3.8 每条反例又带代码落点，补一张四行表即可闭合，不构成读不下去。
- 回读: §3.3 一段内并置两张表、SourceRecord 字段、审计取整、reg 长度拒绝、authority tag 与 P-6-B，需回读一次才能分出「投影、审计、权威」三层；建议正文按这三层分段。
- 可删句: 暂无可删句；§3.2.1 的 32 B/88 B 区分虽细，但服务于 P-7 的载荷收窄，保留即可。
- 未读懂处: §4.1 的「resume_additive 在 DM 准备之后、establish_boot_dm 之前落盘 store_kernel_info」与同节「内部先 store_kernel_info，再 establish_boot_dm」对「DM 准备」的归属不一致，需要一句区分。
- 结构判定: 依赖边 Ch3.2→Ch3.3→Ch3.7→Ch4.4→Ch4.5→Ch4.6 成立；Ch3.6 的五条路径与 Ch4.1 的三条入口不冲突（路径分组 vs 入口分组）。
- 三架构: §3.3 与 §3.6 两处都点明「实现各异、语义同一」，符合 L0 第 2 条。

SUBAGENT WORK END
