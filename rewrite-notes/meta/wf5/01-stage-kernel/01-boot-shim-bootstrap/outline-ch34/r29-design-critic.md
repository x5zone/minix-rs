<!-- wf5 {"body_sha": "43e6e50498b99fc3accc1952c9086f606f82c43dadaa660ffca92cbb5ddf15e9", "commit": "f92d8f96304d66d805ad527a320487c833d8c6e9", "dispatch": "ses_wf501bootoutline29designfb173959e11d", "reads": {"prompt/briefs/design-critic.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r29-dc73cdaa/design-critic.prompt.md": 1.0}, "role": "design-critic", "round": "r29", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §4.1 — 「表项路径与槽位越界均 fail-closed」与 `build_shim_table` 的实际处理不符：文件超出 staged 槽位时是 `used.min(slot)` 截断并打印告警，只有路径长度越界才 assert；若「槽位越界」指表项索引越界，则原文没有写明。 — 改为「表项路径越界 fail-closed；文件超出 staged 槽位时按槽位截断并告警」，或把「槽位越界」限定为表项索引。 — 依据: §4.1, §本质 / 大纲原则
- [P3] §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 — 「构件声明的『失败对照=无』只禁前者」按前句并列顺序「前者」指验证覆盖，与后半句「不禁这里的验证手段清单」自相矛盾。 — 改为「只禁后者」或直接写「只禁 §3.8 式的不变量对照」。 — 依据: §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, §构件声明

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — 对照 §本质 / 大纲原则、code:§Ch3. 决策清单、code:§Ch4. 衔接声明
- §本质 / 大纲原则 OK — 对照 code:§Ch1. 核心抽象、code:§Ch2. 四条不变量
- §构件声明 OK — 对照 code:§Ch3. 决策清单、code:§Ch4. 衔接声明
- §Ch3 大纲（设计决策） OK — 对照 code:§Ch3. 决策清单、§3.2
- §3.1 OK — 对照 fact:fact#F4、§3.6
- §3.2 OK — 对照 code:§Ch1. 核心抽象、fact:fact#F1
- §3.3 OK — 对照 code:§Ch2. 四条不变量、fact:fact#F5
- §3.4 OK — 对照 code:§Ch4. 衔接声明、§4.6
- §3.5 OK — 对照 code:§Ch3. 决策清单、§4.3
- §3.6 OK — 对照 code:§Ch3. 决策清单、fact:fact#F3
- §3.7 OK — 对照 code:§Ch2. 四条不变量、§3.2
- §3.8 OK — 对照 code:§Ch2. 四条不变量、§3.7
- §Ch4 大纲（实现） OK — 对照 code:§Ch4. 衔接声明、§4.1
- §4.1 OK — 对照 code:§Ch4. 衔接声明、§3.6
- §4.2 OK — 对照 code:§Ch4. 衔接声明、§3.7
- §4.3 OK — 对照 code:§Ch3. 决策清单、fact:fact#F3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 code:§Ch4. 衔接声明、§3.8
- §4.4 OK — 对照 code:§Ch1. 核心抽象、§3.2
- §4.5 OK — 对照 code:§Ch2. 四条不变量、§4.4
- §4.6 OK — 对照 code:§Ch4. 衔接声明、§3.4
- §4.7 OK — 对照 fact:fact#F1、fact:fact#F2、code:§Ch4. 衔接声明
- §4.8 OK — 对照 code:§Ch4. 衔接声明、§4.1
- §4.9 OK — 对照 code:§Ch4. 衔接声明、§4.7
- §审查 OK — 对照 §本质 / 大纲原则、§构件声明

## Probes
- 最强设计风险: §3.3 把「两张表语义」「来源审计」「权威过滤」压在一节，但每句都能落到 01-design.v4 的 D-I2/P-2/P-6-B 或 minix-boot 的实际符号，风险可控。
- 未读懂处: §4.1「槽位越界」的所指（表项索引还是 staged 槽位容量）；后者在 build_shim_table 是截断告警，已按 P3 记录。
- 回读: §3.2.1 的 D-I1–D-I4 与正文 §1.2 的 I1–I4 同号不同义，限定语与 01-design.v4 Ch2 的说明一致，没有混用。
- 三架构对照: §3.3 与 §3.6 都写明「实现各异、语义同一」，[ARCH] 标签与 design/code 的对应标签语义一致。
- 结构判定: Ch3 逐条给决策理由、Ch4 按五条路径给实现序列，未把决策章写成实现复述，也未把实现章写成决策重述。

SUBAGENT WORK END
